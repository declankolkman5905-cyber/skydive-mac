"""Call mode: local brief, FaceTime link and opt-in open."""

import subprocess

import pytest

from freefall.extras import callmode


def test_facetime_url_for_phone_email_or_unknown():
    assert callmode.facetime_url("+1 555 123 4567") == "facetime://+15551234567"
    assert callmode.facetime_url("maya@example.com") == "facetime://maya@example.com"
    assert callmode.facetime_url(None) == "facetime://"
    assert callmode.facetime_url("javascript:alert(1)") == "facetime://"


def test_prepare_uses_brief_and_contact_without_calling(tmp_path):
    card = callmode.prepare(
        "Maya",
        tmp_path,
        search_fn=lambda name: ["Maya likes tea", "Project meeting on Monday", "More"],
        contact_fn=lambda name: "+15551234567",
    )
    assert card["name"] == "Maya"
    assert card["url"] == "facetime://+15551234567"
    assert card["brief"] == "- Maya likes tea\n- Project meeting on Monday\n- More"
    assert card["say"] == "Calling Maya. Here is your brief."
    assert card["plan"] == ['say "Calling Maya. Here is your brief."', "open facetime://+15551234567"]
    assert card["transcript"] is False


def test_prepare_without_contact_opens_facetime_app(tmp_path):
    card = callmode.prepare("Maya", tmp_path, search_fn=lambda name: [], contact_fn=lambda name: None)
    assert card["url"] == "facetime://"
    assert card["brief"] == ""
    assert card["say"] == "Calling Maya."


def test_bad_name_is_refused(tmp_path):
    with pytest.raises(ValueError):
        callmode.prepare(" ", tmp_path)
    with pytest.raises(ValueError):
        callmode.prepare("x" * 81, tmp_path)
    with pytest.raises(ValueError):
        callmode.prepare("bad\nname", tmp_path)


def test_contact_lookup_and_open_use_injected_runner(monkeypatch):
    monkeypatch.setattr(callmode.sys, "platform", "darwin")

    asked = []

    def lookup(args, **kwargs):
        assert args[0] == "osascript" and "Contacts" in args[2]
        asked.append(args[3:])
        return subprocess.CompletedProcess(args, 0, "+1 (555) 123-4567\n", "")

    for name in ("Maya", "José", 'x" & (do shell script "id")'):
        assert callmode.contact_target(name, lookup) == "+15551234567"
    # The name is passed beside the script, never inside it.
    assert asked == [["--", "Maya"], ["--", "José"], ["--", 'x" & (do shell script "id")']]

    def bad(args, **kwargs):
        return subprocess.CompletedProcess(args, 0, "not a phone!", "")

    assert callmode.contact_target("Maya", bad) is None

    opened = []

    def runner(args, **kwargs):
        opened.append(args)
        return subprocess.CompletedProcess(args, 0, "", "")

    assert callmode.open_call("facetime://maya@example.com", runner) is True
    assert opened == [["open", "facetime://maya@example.com"]]


def test_open_call_is_false_off_macos(monkeypatch):
    monkeypatch.setattr(callmode.sys, "platform", "linux")
    assert callmode.open_call("facetime://", lambda *a, **k: None) is False
