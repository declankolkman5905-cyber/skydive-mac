"""Voice routes for modes, memory search and call briefs stay local and exact."""

from freefall.extras import voice


def test_mode_phrases_route_to_mode_requests():
    for phrase, key in [
        ("suit up", "suit"),
        ("Hey Freefall, study mode.", "study"),
        ("red alert!", "red_alert"),
        ("stand down", "normal"),
    ]:
        req = voice.match(phrase)
        assert req is not None and req.kind == "mode" and req.mode.key == key
    assert voice.match("open the settings and turn on dark mode") is None


def test_memory_phrases_route_and_clean_the_question():
    assert voice.match("search my memory for the budget file").query == "the budget file"
    assert voice.match("what was that file about the trip to Rome?").query == "the trip to Rome"
    assert voice.match("what do you remember about Maya").query == "Maya"
    assert voice.match("memory search quarterly plan.").query == "quarterly plan"
    assert voice.match("search memory for") is None
    for phrase in ("check memory usage", "find memory leaks", "look up memory foam mattresses"):
        assert voice.match(phrase) is None  # about the computer or the web, not saved notes


def test_call_and_brief_phrases_route_without_a_model():
    brief = voice.match("brief me on Maya")
    assert brief is not None and brief.kind == "brief" and brief.name == "Maya"
    for phrase in ("call Maya", "call Maya please", "call Maya right now", "please call Maya"):
        call = voice.match(phrase)
        assert call is not None and call.kind == "call" and call.name == "Maya"
    assert voice.match("call José García").name == "José García"
    assert voice.match("facetime maya@example.com").name == "maya@example.com"
    assert voice.match("call brief for Maya").kind == "brief"
    assert voice.match("facetime +15551234567").kind == "call"
    assert voice.match("call " + "x" * 81) is None


def test_ordinary_requests_that_start_like_a_call_or_brief_go_to_the_planner():
    for phrase in (
        "call it a day",
        "call me later",
        "call an uber",
        "ring the restaurant",
        "phone cases on amazon",
        "what do you know about black holes",
        "brief me on the news",
        "prepare a brief on climate change",
    ):
        assert voice.match(phrase) is None, phrase


def test_an_emergency_number_is_never_answered_with_a_call_that_does_not_happen():
    say, lines = voice.call_reply("911", "/tmp/unused", brief_fn=lambda n, d: "")
    assert "cannot make emergency calls" in say and lines == ()


def test_memory_answer_uses_the_local_index_and_handles_missing_parts():
    index = {"items": [{"title": "Trip", "source": "notes", "text": "Pack the tent", "vector": [1.0], "id": "1"}]}
    hit = voice.memory.Hit(0.9, "Trip", "notes", "Pack the tent and map", "1")
    answer = voice.answer_memory("Rome", "/tmp/unused", load_index=lambda _: index, search=lambda i, q, k=3: [hit])
    assert 'Local memory for "Rome"' in answer and "Trip (notes)" in answer and "Pack the tent" in answer
    assert voice.answer_memory("Rome", "/tmp/unused", load_index=lambda _: {}, search=lambda *a, **k: []) == (
        'No local memory matches for "Rome".'
    )

    def missing(_):
        raise ValueError("no memory index")

    assert "freefall-extras memory index" in voice.answer_memory("Rome", "/tmp/unused", load_index=missing)

    def offline(_):
        raise voice.ollama.OllamaError("down")

    assert "Ollama" in voice.answer_memory("Rome", "/tmp/unused", load_index=offline)


def test_call_reply_speaks_the_brief_and_opens_only_facetime():
    say, lines = voice.call_reply(
        "Maya", "/tmp/unused", dial=True, brief_fn=lambda n, d: "- Maya likes tea\n- Call Friday"
    )
    assert "Opening FaceTime for Maya. Here is your brief." in say and "Maya likes tea" in say and "Call Friday" in say
    assert lines == ('open "FaceTime"',)
    brief, lines = voice.call_reply("Maya", "/tmp/unused", dial=False, brief_fn=lambda n, d: "")
    assert brief == "No local notes about Maya yet." and lines == ()


def test_mode_actions_leave_out_the_speech_line():
    assert voice.mode_actions(voice.modes.MODES["suit"]) == ('open "Calendar"', 'open "Mail"')
    assert voice.mode_actions(voice.modes.MODES["normal"]) == ()
