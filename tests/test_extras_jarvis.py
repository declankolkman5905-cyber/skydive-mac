"""Offline tests for the Jarvis-style local extras on feat/freecode-jarvis-extras."""

from __future__ import annotations

import argparse
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from freefall.extras import comms, diagnostics, jarvis_cli, language, research, smarthome, wakeword


class TestLanguageAndTalkBack(unittest.TestCase):
    def test_pick_detect_and_persist(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            picked = language.save(tmp, "French")
            self.assertEqual(picked.code, "fr")
            self.assertEqual(language.current(tmp).code, "fr")
            self.assertEqual(language.pick("auto").code, "auto")
            self.assertEqual(language.detect("Bonjour et merci pour votre aide"), "fr")
            self.assertEqual(language.detect("こんにちは世界"), "ja")
            self.assertEqual(language.detect("The quick brown fox and the hound"), "en")
            self.assertGreaterEqual(len(language.load_catalog()), 99)

    def test_talk_back_plan_and_runner(self) -> None:
        calls: list[list[str]] = []

        def fake_runner(cmd: list[str], check: bool = False) -> None:
            calls.append(cmd)

        dry = language.talk_back("Hello sir", lang="en", speak=False)
        self.assertFalse(dry.spoken)
        self.assertEqual(dry.command[0], "say")
        self.assertEqual(calls, [])

        live = language.talk_back("Hola gracias por la ayuda", lang="auto", speak=True, runner=fake_runner)
        self.assertTrue(live.spoken)
        self.assertEqual(live.code, "es")
        self.assertEqual(len(calls), 1)
        self.assertEqual(calls[0][0:3], ["say", "-v", language.DEFAULT_VOICES["es"]])

    def test_invalid_language_or_rate(self) -> None:
        with self.assertRaises(language.LanguageError):
            language.pick("klingon-999")
        with self.assertRaises(language.LanguageError):
            language.talk_back("Hello", rate=900)


class TestWakeWord(unittest.TestCase):
    def test_match_and_cooldown(self) -> None:
        hit = wakeword.match("Hey Jarvis, open Mail!")
        self.assertIsNotNone(hit)
        assert hit is not None
        self.assertEqual(hit.phrase, "jarvis")
        self.assertEqual(hit.command, "open Mail")

        hit2 = wakeword.match("alfred sip your tea")
        self.assertIsNotNone(hit2)
        assert hit2 is not None
        self.assertEqual(hit2.phrase, "alfred")
        self.assertEqual(hit2.command, "sip your tea")

        self.assertIsNone(wakeword.match("Just chatting about nothing"))

        cd = wakeword.Cooldown(seconds=2.0)
        self.assertTrue(cd.allow(now=10.0))
        self.assertFalse(cd.allow(now=11.0))
        self.assertTrue(cd.allow(now=12.1))

    def test_config_round_trip(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            cfg = wakeword.save_config(
                tmp, wakeword.WakeConfig(enabled=True, phrases=("Jarvis", "Computer"), cooldown_seconds=1.5)
            )
            loaded = wakeword.load_config(tmp)
            self.assertEqual(loaded, cfg)
            self.assertEqual(loaded.phrases, ("jarvis", "computer"))


class TestSmartHome(unittest.TestCase):
    def test_allowlist_and_dry_run(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(smarthome.SmartHomeError):
                smarthome.run_action(tmp, "lights")
            smarthome.register(tmp, "lights", "Living Room Lights", "Toggle main lights")
            self.assertEqual(len(smarthome.list_actions(tmp)), 1)
            dry = smarthome.run_action(tmp, "lights", confirm=False)
            self.assertTrue(dry["dry_run"])
            self.assertFalse(dry["executed"])

            ran: list[list[str]] = []

            def fake_run(cmd: list[str], input=None, text=True, check=False) -> None:
                ran.append(cmd)

            live = smarthome.run_action(tmp, "lights", confirm=True, runner=fake_run)
            self.assertTrue(live["executed"])
            self.assertEqual(ran, [["shortcuts", "run", "Living Room Lights"]])


class TestCommsDrafts(unittest.TestCase):
    def test_email_and_event_drafts(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            fixed = datetime(2026, 12, 26, 14, 0, tzinfo=timezone.utc)
            mail = comms.draft_email("maya@example.com", "Project Sync", "See you at 2pm.", data_dir=tmp, now=fixed)
            self.assertTrue(mail.path.is_file())
            self.assertIn("status: draft (not sent)", mail.path.read_text(encoding="utf-8"))

            with self.assertRaises(comms.CommsError):
                comms.draft_email("bad@example.com\nBcc: evil@example.com", "Hi", "Body", data_dir=tmp)

            event = comms.draft_event(
                "Design Review", "2026-12-27T15:00:00Z", duration_minutes=45, location="Studio", data_dir=tmp, now=fixed
            )
            ics = event.path.read_text(encoding="utf-8")
            self.assertIn("BEGIN:VCALENDAR", ics)
            self.assertIn("SUMMARY:Design Review", ics)
            self.assertEqual(len(comms.list_drafts(tmp)), 2)


class TestResearchAndDiagnostics(unittest.TestCase):
    def test_dossier_builder(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            src = research.Source(
                title="Notes",
                content="Local voice agents keep private data on device. Voice agents respond quickly with cached models.",
            )
            dossier = research.build_dossier("Local Voice Agents", [src], data_dir=tmp)
            self.assertTrue(dossier.path.is_file())
            self.assertGreaterEqual(dossier.source_count, 1)
            text = dossier.path.read_text(encoding="utf-8")
            self.assertIn("# Research Dossier: Local Voice Agents", text)
            self.assertIn("voice", dossier.key_terms)

    def test_diagnostics_thresholds(self) -> None:
        healthy = diagnostics.Snapshot(
            platform_name="TestOS",
            python_version="3.11.0",
            cpu_count=8,
            load_1m=1.0,
            load_5m=1.0,
            load_15m=1.0,
            disk_total_gb=500.0,
            disk_free_gb=300.0,
            disk_free_percent=60.0,
            memory_total_gb=16.0,
            memory_free_percent=40.0,
            battery_percent=85,
            charging=True,
        )
        self.assertEqual(diagnostics.evaluate(healthy).status, "healthy")

        warn = diagnostics.Snapshot(
            platform_name="TestOS",
            python_version="3.11.0",
            cpu_count=4,
            load_1m=6.0,
            load_5m=4.0,
            load_15m=3.0,
            disk_total_gb=100.0,
            disk_free_gb=8.0,
            disk_free_percent=8.0,
            memory_total_gb=8.0,
            memory_free_percent=10.0,
            battery_percent=15,
            charging=False,
        )
        report = diagnostics.evaluate(warn)
        self.assertEqual(report.status, "warn")
        self.assertEqual(len(report.alerts), 4)

    def test_cli_parser_registers_all_new_commands(self) -> None:
        parser = argparse.ArgumentParser()
        sub = parser.add_subparsers(dest="cmd", required=True)
        jarvis_cli.register(sub, lambda a: Path("/tmp"), lambda d: None)
        for argv in (
            ["lang", "fr"],
            ["talkback", "hello"],
            ["wake", "check", "jarvis", "open", "notes"],
            ["home", "list"],
            ["draft", "list"],
            ["research", "topic", "--note", "abc"],
            ["research", "topic", "--web", "2"],
            ["search", "local", "voice", "agents"],
            ["websearch", "pizza"],
            ["recommend", "a", "movie"],
            ["diag"],
        ):
            args = parser.parse_args(argv)
            self.assertIsNotNone(args.func)


if __name__ == "__main__":
    unittest.main()
