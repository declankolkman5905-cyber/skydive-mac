"""Mode switches are free, fixed bundles of existing command lines."""

import pytest

from freefall.extras import modes


def test_spoken_phrases_match_the_expected_mode():
    assert modes.match("Suit up!").key == "suit"
    assert modes.match("study mode").key == "study"
    assert modes.match("Red Alert").key == "red_alert"
    assert modes.match("stand down").key == "normal"
    assert modes.match("open the settings and turn on dark mode") is None


def test_plan_has_hud_colour_and_valid_command_lines():
    plan = modes.plan(modes.MODES["suit"])
    assert plan["hud_color"] == "#E6B422"
    assert plan["actions"][0].startswith('say "Suiting up')
    assert 'open "Calendar"' in plan["actions"]
    assert all(line.startswith(("say ", "open ")) for line in plan["actions"])
    study = modes.plan(modes.MODES["study"])
    assert study["quiet_hours"] == ["00:00", "23:59"]  # "until you say stand down" holds at night too
    red = modes.plan(modes.MODES["red_alert"])
    assert red["hud_color"] == "#FF3B30"


def test_current_mode_is_saved_in_data_dir(tmp_path):
    assert modes.current(tmp_path).key == "normal"
    modes.save(modes.MODES["study"], tmp_path)
    assert modes.current(tmp_path).key == "study"
    assert (tmp_path / modes.FILE_NAME).exists()


def test_bad_mode_files_fall_back_to_normal(tmp_path):
    (tmp_path / modes.FILE_NAME).write_text("{not json", encoding="utf-8")
    assert modes.current(tmp_path).key == "normal"
    (tmp_path / modes.FILE_NAME).write_text('{"mode": "unknown"}', encoding="utf-8")
    assert modes.current(tmp_path).key == "normal"


def test_every_mode_plan_is_valid():
    for mode in modes.MODES.values():
        plan = modes.plan(mode)
        assert plan["mode"] == mode.key
        assert [line for line in plan["actions"] if line.startswith("say ")] == plan["actions"][:1]  # said once
        assert plan["say"]
        with pytest.raises(ValueError):
            modes.plan(modes.Mode("bad", "Bad", (), 'say "x" bad', "#000000", ("not a command !!!",)))
