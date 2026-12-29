"""Offline tests for the Jarvis hands-free conversation engine."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest import mock

from freefall.extras import comms, language, smarthome, websearch
from freefall.extras.conversation import HandsFreeSession, humanize_for_speech


class TestHumanizeForSpeech(unittest.TestCase):
    def test_humanize_strips_markdown_and_links(self) -> None:
        self.assertEqual(
            humanize_for_speech("**Hello** [friend](https://example.com) `#ready`"),
            "Hello friend ready",
        )


class TestLanguageDetection(unittest.TestCase):
    def test_emails_and_urls_do_not_flip_language(self) -> None:
        self.assertEqual(language.detect("check https://example.com now"), "en")
        self.assertEqual(language.detect("send an email to maya@example.com now"), "en")
        self.assertEqual(language.detect("hola, ¿cómo estás?"), "es")


class TestWakeAndFollowUp(unittest.TestCase):
    def test_wake_then_follow_up_then_stop(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            session = HandsFreeSession(tmp, followup_seconds=12.0)
            first = session.handle("Jarvis, what can you do?", now=100.0)
            self.assertTrue(first.woke)
            self.assertEqual(first.intent, "capabilities")
            self.assertTrue(first.followup_open)

            follow = session.handle("thanks", now=105.0)
            self.assertTrue(follow.woke)
            self.assertEqual(follow.intent, "thanks")
            self.assertTrue(follow.followup_open)

            stopped = session.handle("stop", now=106.0)
            self.assertTrue(stopped.woke)
            self.assertEqual(stopped.intent, "stop")
            self.assertFalse(stopped.followup_open)

            ignored = session.handle("thanks", now=107.0)
            self.assertFalse(ignored.woke)
            self.assertEqual(ignored.intent, "ignored")

    def test_rapid_distinct_wake_commands_pass_but_identical_deduped(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            session = HandsFreeSession(tmp, followup_seconds=12.0)
            first = session.handle("Jarvis, what can you do?", now=200.0)
            self.assertEqual(first.intent, "capabilities")

            second = session.handle("Jarvis, thanks", now=200.2)
            self.assertEqual(second.intent, "thanks")
            self.assertTrue(second.woke)

            duplicate = session.handle("Jarvis, thanks", now=200.4)
            self.assertEqual(duplicate.intent, "cooldown")
            self.assertEqual(duplicate.reply, "")
            self.assertFalse(duplicate.woke)


class TestSmartHomeConversation(unittest.TestCase):
    def test_do_it_again_repeats_last_shortcut(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            smarthome.register(tmp, "lights", "Living Room Lights", "Toggle main lights")
            calls: list[list[str]] = []

            def fake_run(cmd: list[str], input=None, text=True, check=False) -> None:
                calls.append(cmd)

            session = HandsFreeSession(tmp)
            first = session.handle("Jarvis, turn on lights", now=10.0, confirm_risky=True, runner=fake_run)
            self.assertEqual(first.intent, "home")
            self.assertTrue(first.executed)
            again = session.handle("do it again", now=14.0, confirm_risky=True, runner=fake_run)
            self.assertEqual(again.intent, "home")
            self.assertTrue(again.woke)
            self.assertTrue(again.executed)
            self.assertEqual(len(calls), 2)

    def test_pending_confirmation_and_cancel(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            smarthome.register(tmp, "lights", "Living Room Lights", "Toggle main lights")
            calls: list[list[str]] = []

            def fake_run(cmd: list[str], input=None, text=True, check=False) -> None:
                calls.append(cmd)

            session = HandsFreeSession(tmp)
            pending = session.handle("Jarvis, turn on lights", now=10.0, runner=fake_run)
            self.assertEqual(pending.intent, "home")
            self.assertFalse(pending.executed)
            self.assertIn("confirmation", pending.reply.lower())
            self.assertEqual(session.memory.pending, "home_confirm")

            confirmed = session.handle("confirm", now=11.0, runner=fake_run)
            self.assertEqual(confirmed.intent, "home")
            self.assertTrue(confirmed.executed)
            self.assertEqual(len(calls), 1)
            self.assertEqual(session.memory.pending, "")

            pending_again = session.handle("Jarvis, turn off lights", now=20.0, runner=fake_run)
            self.assertFalse(pending_again.executed)
            self.assertEqual(session.memory.pending, "home_confirm")

            declined = session.handle("no", now=21.0, runner=fake_run)
            self.assertEqual(declined.intent, "cancel")
            self.assertFalse(declined.executed)
            self.assertEqual(session.memory.pending, "")
            self.assertEqual(len(calls), 1)
            self.assertIn("cancelled", declined.reply.lower())

            after_no = session.handle("confirm", now=22.0, runner=fake_run)
            self.assertFalse(after_no.executed)
            self.assertEqual(len(calls), 1)

            session.handle("Jarvis, turn on lights", now=30.0, runner=fake_run)
            self.assertEqual(session.memory.pending, "home_confirm")
            cancelled = session.handle("cancel", now=31.0, runner=fake_run)
            self.assertEqual(session.memory.pending, "")
            self.assertFalse(cancelled.executed)
            self.assertEqual(len(calls), 1)


class TestEmailConversation(unittest.TestCase):
    def test_pending_email_flow_and_invalid_address(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            session = HandsFreeSession(tmp)
            ask_subject = session.handle("Jarvis, draft an email to maya@example.com", now=10.0)
            self.assertEqual(ask_subject.intent, "draft_email")
            self.assertEqual(session.memory.pending, "email_subject")
            self.assertIn("subject", ask_subject.reply.lower())

            ask_body = session.handle("Project sync", now=11.0)
            self.assertEqual(ask_body.intent, "draft_email")
            self.assertEqual(session.memory.pending, "email_body")
            self.assertIn("say", ask_body.reply.lower())

            drafted = session.handle("See you at two", now=12.0)
            self.assertEqual(drafted.intent, "draft_email")
            self.assertEqual(drafted.lang, "en")
            self.assertTrue(drafted.executed)
            self.assertEqual(session.memory.pending, "")
            self.assertIn("maya@example.com", drafted.reply)
            self.assertIn("Saved a draft", drafted.reply)
            self.assertEqual(len(comms.list_drafts(tmp)), 1)

            bare = session.handle("Jarvis, draft an email", now=20.0)
            self.assertEqual(bare.intent, "draft_email")
            self.assertEqual(bare.reply, "Who should I email?")
            self.assertEqual(session.memory.pending, "email_to")

            invalid = session.handle("not-an-address", now=21.0)
            self.assertEqual(invalid.intent, "error")
            self.assertIn("email address", invalid.reply.lower())
            self.assertEqual(session.memory.pending, "email_to")

            retry = session.handle("maya@example.com", now=22.0)
            self.assertEqual(retry.intent, "draft_email")
            self.assertEqual(retry.reply, "What's the subject?")
            self.assertEqual(session.memory.pending, "email_subject")


class TestResearchConversation(unittest.TestCase):
    def test_pending_research_flow_and_invalid_email_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            session = HandsFreeSession(tmp)
            ask_topic = session.handle("Jarvis, research", now=10.0)
            self.assertEqual(ask_topic.intent, "research")
            self.assertEqual(session.memory.pending, "research_topic")
            self.assertIn("topic", ask_topic.reply.lower())

            done = session.handle("local voice agents", now=11.0)
            self.assertEqual(done.intent, "research")
            self.assertTrue(done.executed)
            self.assertEqual(session.memory.pending, "")
            self.assertIn("local voice agents", done.reply)
            dossiers = list((Path(tmp) / "research").glob("*.md"))
            self.assertEqual(len(dossiers), 1)

            bad = session.handle("Jarvis, draft an email to bad-address about Hi: Body", now=20.0)
            self.assertEqual(bad.intent, "error")
            self.assertFalse(bad.executed)
            self.assertIn("email address", bad.reply.lower())
            with self.assertRaises(comms.CommsError):
                comms.draft_email("bad-address", "Hi", "Body", data_dir=tmp)


class TestWebSearchConversation(unittest.TestCase):
    def test_wake_prefixed_web_search_and_recommend_do_not_fall_back_to_chat(self) -> None:
        calls: list[tuple[str, int]] = []

        def fake_search(query: str, *, limit: int = 5, opener=None) -> list[websearch.Result]:
            calls.append((query, limit))
            if "movie" in query:
                return [websearch.Result("Dune: Part Two", "https://www.imdb.com/title/tt15239678/", "A sci-fi epic.")]
            return [websearch.Result("Pizza Guide", "https://pizza.example/guide", "Crisp crust.")]

        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(websearch, "search", fake_search):
            session = HandsFreeSession(tmp)
            rec = session.handle("Jarvis, recommend a movie", now=100.0)
            self.assertEqual(rec.intent, "recommend")
            self.assertTrue(rec.woke)
            self.assertNotEqual(rec.intent, "chat")
            self.assertIn("Recommendations for a movie", rec.reply)
            self.assertIn("Dune: Part Two", rec.reply)
            self.assertEqual(calls[-1][0], "best movie recommendations")

            lookup = session.handle("Jarvis, look up free maps online", now=105.0)
            self.assertEqual(lookup.intent, "websearch")
            self.assertIn('Web results for "free maps"', lookup.reply)
            self.assertIn("Pizza Guide", lookup.reply)
            self.assertEqual(calls[-1][0], "free maps")

            diagnostics = session.handle("Jarvis, look up diagnostics online", now=105.5)
            self.assertEqual(diagnostics.intent, "websearch")
            self.assertEqual(calls[-1][0], "diagnostics")

            books = session.handle("Jarvis, recommendations for books", now=106.0)
            self.assertEqual(books.intent, "recommend")
            self.assertEqual(calls[-1][0], "best books recommendations")
            self.assertIn("Recommendations for books", books.reply)

            dinner = session.handle("Alfred, what do you recommend for dinner?", now=107.0)
            self.assertEqual(dinner.intent, "recommend")
            self.assertEqual(calls[-1][0], "best dinner recommendations")

    def test_web_search_failure_is_a_clear_reply_not_chat_or_a_crash(self) -> None:
        def offline(*args, **kwargs):
            raise websearch.WebSearchError("the search service could not be reached (offline).")

        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(websearch, "search", offline):
            session = HandsFreeSession(tmp)
            failed = session.handle("Jarvis, search the web for best pizza", now=10.0)
            self.assertEqual(failed.intent, "websearch")
            self.assertIn("I could not search the web", failed.reply)
            self.assertIn("offline", failed.reply)
            self.assertNotIn("I heard you say", failed.reply)

    def test_pending_flow_is_dropped_when_a_web_command_arrives(self) -> None:
        def fake_search(query: str, *, limit: int = 5, opener=None) -> list[websearch.Result]:
            return [websearch.Result("Dune", "https://example.org/dune", "A film.")]

        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(websearch, "search", fake_search):
            session = HandsFreeSession(tmp)
            pending = session.handle("Jarvis, draft an email", now=10.0)
            self.assertEqual(pending.intent, "draft_email")
            self.assertEqual(session.memory.pending, "email_to")
            rec = session.handle("Jarvis, recommend a movie", now=11.0)
            self.assertEqual(rec.intent, "recommend")
            self.assertEqual(session.memory.pending, "")
            self.assertIn("Recommendations for a movie", rec.reply)


class TestLanguageConversation(unittest.TestCase):
    def test_switch_language_rerender_and_unknown_language(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            session = HandsFreeSession(tmp)
            base = session.handle("Jarvis, what can you do?", now=10.0)
            self.assertEqual(base.intent, "capabilities")

            french = session.handle("say that in French", now=11.0)
            self.assertEqual(french.intent, "repeat_lang")
            self.assertEqual(french.lang, "fr")
            self.assertIn("Je peux", french.reply)

            german = session.handle("say that in German", now=12.0)
            self.assertEqual(german.intent, "repeat_lang")
            self.assertEqual(german.lang, "de")
            self.assertIn("Ich kann", german.reply)

            switched = session.handle("Jarvis, switch language to French", now=20.0)
            self.assertEqual(switched.intent, "language_switch")
            self.assertEqual(switched.lang, "fr")
            self.assertTrue(switched.executed)
            self.assertIn("français", switched.reply)
            self.assertNotIn("Switching", switched.reply)
            self.assertEqual(language.current(tmp).code, "fr")

            rerendered = session.handle("say that in German", now=21.0)
            self.assertEqual(rerendered.intent, "repeat_lang")
            self.assertEqual(rerendered.lang, "de")
            self.assertIn("Französisch", rerendered.reply)
            self.assertNotIn("French", rerendered.reply)

            saved = session.handle("Jarvis, thanks", now=25.0)
            self.assertEqual(saved.lang, "fr")
            self.assertEqual(saved.reply, "Avec plaisir.")

            unknown = session.handle("Jarvis, switch language to Klingon", now=30.0)
            self.assertEqual(unknown.intent, "error")
            self.assertFalse(unknown.executed)
            self.assertEqual(unknown.lang, "fr")
            self.assertIn("Klingon", unknown.reply)
            self.assertEqual(language.current(tmp).code, "fr")


class TestWeirdAsks(unittest.TestCase):
    def test_bare_punctuation_digits_unknown_shortcut_and_multilingual(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            session = HandsFreeSession(tmp)
            bare = session.handle("Jarvis", now=1.0)
            self.assertEqual(bare.intent, "listening")
            self.assertTrue(bare.woke)
            self.assertTrue(bare.followup_open)

            comma = session.handle("jarvis,", now=10.0)
            self.assertEqual(comma.intent, "listening")
            self.assertTrue(comma.woke)

            greeting = session.handle("what's up?", now=11.0)
            self.assertEqual(greeting.intent, "greeting")
            self.assertTrue(greeting.woke)

            punctuation = session.handle("?!", require_wake=False, now=20.0)
            self.assertEqual(punctuation.intent, "chat")
            self.assertFalse(punctuation.executed)

            digits = session.handle("12345", require_wake=False, now=21.0)
            self.assertEqual(digits.intent, "chat")
            self.assertFalse(digits.executed)

            unknown = session.handle("turn on the disco ball", require_wake=False, now=22.0)
            self.assertEqual(unknown.intent, "home_unknown")
            self.assertFalse(unknown.executed)

            never_mind = session.handle("never mind", require_wake=False, now=23.0)
            self.assertEqual(never_mind.intent, "stop")

            spanish_caps = session.handle("🔥¿qué puedes hacer?", require_wake=False, now=24.0)
            self.assertEqual(spanish_caps.intent, "capabilities")
            self.assertEqual(spanish_caps.lang, "es")

            battery = session.handle("Battery?", require_wake=False, now=25.0)
            self.assertEqual(battery.intent, "diag")
            self.assertTrue(battery.executed)
            self.assertTrue(battery.reply)

            spanish_greeting = session.handle("Jarvis, hola, ¿cómo estás?", now=40.0)
            self.assertEqual(spanish_greeting.intent, "greeting")
            self.assertEqual(spanish_greeting.lang, "es")
            self.assertTrue(spanish_greeting.woke)
            self.assertTrue(spanish_greeting.reply.startswith("Hola"))


class TestSmalltalk(unittest.TestCase):
    def test_greeting_thanks_and_capabilities(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            session = HandsFreeSession(tmp)
            greeting = session.handle("hello", require_wake=False, now=1.0)
            self.assertEqual(greeting.intent, "greeting")
            self.assertEqual(greeting.lang, "en")
            self.assertEqual(greeting.reply, "Hello. I'm here and ready.")

            thanks = session.handle("thanks", require_wake=False, now=2.0)
            self.assertEqual(thanks.intent, "thanks")
            self.assertEqual(thanks.reply, "Any time.")

            caps = session.handle("what can you do", require_wake=False, now=3.0)
            self.assertEqual(caps.intent, "capabilities")
            self.assertIn("shortcuts", caps.reply.lower())
            self.assertIn("draft emails", caps.reply.lower())


if __name__ == "__main__":
    unittest.main()
