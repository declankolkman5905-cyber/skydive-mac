"""Named workflows with one literal value: saved, listed, run and deleted without a model."""

import pytest

from freefall.commands import Command, parse_line
from freefall.extras import voice, workflows
from freefall.extras.__main__ import main


def test_save_list_get_delete_round_trip(tmp_path):
    wf = workflows.save(tmp_path, "Email", ['open "Mail"', 'type "Hello {value}"'])
    assert wf.name == "Email" and wf.uses_value is True
    assert workflows.names(tmp_path) == ["Email"]
    assert workflows.get(tmp_path, "email") == wf
    # saving the same name in another case replaces it in place
    workflows.save(tmp_path, "email", ['open "Mail"'])
    assert workflows.names(tmp_path) == ["email"]
    assert workflows.get(tmp_path, "email").uses_value is False
    assert workflows.delete(tmp_path, "EMAIL") == "email"
    assert workflows.delete(tmp_path, "email") is None
    assert workflows.names(tmp_path) == []


def test_steps_are_checked_against_the_command_grammar(tmp_path):
    with pytest.raises(workflows.WorkflowError, match="inside double quotes"):
        workflows.save(tmp_path, "bad", ["press {value}"])
    with pytest.raises(workflows.WorkflowError, match="inside double quotes"):
        workflows.save(tmp_path, "bad", ['type \\"hi {value}\\"'])
    with pytest.raises(workflows.WorkflowError, match="cannot be saved"):
        workflows.save(tmp_path, "bad", ['done "finished"'])
    with pytest.raises(workflows.WorkflowError, match="not a command line"):
        workflows.save(tmp_path, "bad", ["click the button"])
    with pytest.raises(workflows.WorkflowError, match="printable line"):
        workflows.save(tmp_path, "bad", ['open "Mail"\ndone "x"'])
    with pytest.raises(workflows.WorkflowError, match="at most"):
        workflows.save(tmp_path, "bad", ["wait 10"] * (workflows.MAX_STEPS + 1))
    with pytest.raises(workflows.WorkflowError, match="one word"):
        workflows.save(tmp_path, "two words", ['open "Mail"'])
    with pytest.raises(workflows.WorkflowError, match="at least one"):
        workflows.save(tmp_path, "bad", [])
    assert workflows.names(tmp_path) == []


def test_the_value_is_filled_in_literally_and_cannot_add_a_command(tmp_path):
    wf = workflows.save(tmp_path, "mail", ['open "Mail"', 'type "Dear {value}, hello"', 'say "Done for {value}"'])
    nasty = 'Maya"; done "pwned"\nopen "Terminal"'
    lines = workflows.render(wf, nasty)
    assert len(lines) == 3
    assert lines[1] == 'type "Dear Maya\\"; done \\"pwned\\" open \\"Terminal\\", hello"'
    assert lines[2] == 'say "Done for Maya\\"; done \\"pwned\\" open \\"Terminal\\""'
    # every rendered line is one line and parses as the same verb as its template
    verbs = []
    for line in lines:
        assert "\n" not in line and "\r" not in line
        parsed = parse_line(line)
        assert isinstance(parsed, Command) and parsed.verb in workflows.ALLOWED_VERBS
        verbs.append(parsed.verb)
    assert verbs == ["open", "type", "say"]
    # the typed text really is the sentence with the quote characters inside it
    assert parse_line(lines[1]).args["text"] == 'Dear Maya"; done "pwned" open "Terminal", hello'


def test_a_value_with_backslashes_stays_inside_the_quotes():
    wf = workflows.Workflow("paths", ('type "Server {value}"',))
    (line,) = workflows.render(wf, r"C:\new\path")
    parsed = parse_line(line)
    assert isinstance(parsed, Command) and parsed.verb == "type"
    assert parsed.args["text"] == r"Server C:\new\path"


def test_render_needs_a_value_only_when_the_workflow_uses_one():
    with_value = workflows.Workflow("mail", ('type "Hi {value}"',))
    plain = workflows.Workflow("notes", ('open "Notes"',))
    assert workflows.render(with_value, "Maya") == ('type "Hi Maya"',)
    with pytest.raises(workflows.WorkflowError, match="needs a value"):
        workflows.render(with_value, "  ")
    assert workflows.render(plain) == ('open "Notes"',)
    with pytest.raises(workflows.WorkflowError, match="takes no value"):
        workflows.render(plain, "Maya")


def test_values_are_trimmed_to_one_line_and_capped(tmp_path):
    wf = workflows.save(tmp_path, "say", ['say "Hello {value}"'])
    (line,) = workflows.render(wf, "  Maya\tSmith  ")
    assert line == 'say "Hello Maya Smith"'
    (long,) = workflows.render(wf, "a" * 500)
    assert len(parse_line(long).args["text"]) == workflows.MAX_VALUE_CHARS + len("Hello ")


def test_parse_steps_reads_a_json_list_of_command_lines():
    assert workflows.parse_steps('["open \\"Mail\\"", "type \\"hi {value}\\""]') == (
        'open "Mail"',
        'type "hi {value}"',
    )
    with pytest.raises(workflows.WorkflowError, match="JSON list"):
        workflows.parse_steps('open "Mail"')
    with pytest.raises(workflows.WorkflowError, match="JSON list"):
        workflows.parse_steps("[1, 2]")


def test_a_damaged_file_is_reported_and_never_runs(tmp_path):
    (tmp_path / workflows.FILE_NAME).write_text('{"workflows": [{"name": "x", "steps": ["press {value}"]}]}', "utf-8")
    with pytest.raises(workflows.WorkflowError, match="inside double quotes"):
        workflows.load_all(tmp_path)
    (tmp_path / workflows.FILE_NAME).write_text("not json", "utf-8")
    with pytest.raises(workflows.WorkflowError, match="unreadable"):
        workflows.get(tmp_path, "x")


def test_voice_match_reads_save_list_delete_and_run(tmp_path):
    save = voice.match('save workflow mail ["open \\"Mail\\"", "type \\"Hi {value}\\""]')
    assert save is not None and save.kind == "brief"  # the session's call_reply hook
    packed = voice._unpack(save.name)
    assert packed is not None and (packed.kind, packed.op, packed.name) == ("workflow", "save", "mail")
    assert packed.steps == ('open "Mail"', 'type "Hi {value}"')
    listed = voice.match("list workflows")
    assert listed is not None and voice._unpack(listed.name).op == "list"
    deleted = voice.match("delete workflow mail")
    assert deleted is not None and (voice._unpack(deleted.name).op, voice._unpack(deleted.name).name) == (
        "delete",
        "mail",
    )
    run = voice.match("run workflow mail with Maya Smith")
    assert run is not None and (
        voice._unpack(run.name).op,
        voice._unpack(run.name).name,
        voice._unpack(run.name).value,
    ) == (
        "run",
        "mail",
        "Maya Smith",
    )
    plain = voice.match("run workflow mail")
    assert plain is not None and voice._unpack(plain.name).value == ""
    # a malformed save or an unusable name falls through to the planner instead of crashing
    assert voice.match("save workflow mail not-json") is None
    assert voice.match("run workflow two words") is None
    # a spoken call name that only looks like a packed request stays an ordinary call
    still_call = voice.match("call work~home")
    assert still_call is not None and still_call.kind == "call" and still_call.name == "work~home"
    say, lines = voice.call_reply("workflow~abc", tmp_path, brief_fn=lambda n, d: "")
    assert "Opening FaceTime for workflow~abc" in say and lines == ('open "FaceTime"',)


def test_voice_reply_saves_runs_lists_and_deletes(tmp_path):
    def reply(text):
        request = voice.match(text)
        assert request is not None
        return voice.call_reply(request.name, tmp_path)

    say, lines = reply('save workflow mail ["open \\"Mail\\"", "type \\"Hi {value}\\""]')
    assert "Saved workflow mail with 2 steps" in say and lines == ()
    say, lines = reply("run workflow mail with Maya")
    assert say == "Running workflow mail." and lines == ('open "Mail"', 'type "Hi Maya"')
    say, lines = reply("run workflow mail")
    assert "needs a value" in say and lines == ()
    say, lines = reply("list workflows")
    assert "mail" in say and lines == ()
    say, lines = reply("run workflow missing")
    assert say == "No workflow named missing." and lines == ()
    say, lines = reply("delete workflow mail")
    assert say == "Deleted workflow mail." and lines == ()
    say, lines = reply("list workflows")
    assert "No workflows saved yet" in say and lines == ()


def test_workflow_command_line(tmp_path, capsys):
    assert main(["workflow", "--data-dir", str(tmp_path), "list"]) == 0
    assert "No workflows saved yet" in capsys.readouterr().out
    assert main(["workflow", "--data-dir", str(tmp_path), "save", "mail", 'open "Mail"', 'type "Hi {value}"']) == 0
    assert "Saved workflow mail with 2 steps" in capsys.readouterr().out
    assert main(["workflow", "--data-dir", str(tmp_path), "list"]) == 0
    assert "mail: 2 steps (uses {value})" in capsys.readouterr().out
    assert main(["workflow", "--data-dir", str(tmp_path), "run", "mail", "--value", "Maya"]) == 0
    out = capsys.readouterr().out.splitlines()
    assert out == ['open "Mail"', 'type "Hi Maya"']
    assert main(["workflow", "--data-dir", str(tmp_path), "run", "mail"]) == 2
    assert "needs a value" in capsys.readouterr().err
    assert main(["workflow", "--data-dir", str(tmp_path), "run", "nope"]) == 1
    assert main(["workflow", "--data-dir", str(tmp_path), "save", "bad", "press {value}"]) == 2
    assert "inside double quotes" in capsys.readouterr().err
    assert main(["workflow", "--data-dir", str(tmp_path), "delete", "mail"]) == 0
    assert "Removed workflow mail" in capsys.readouterr().out
    assert main(["workflow", "--data-dir", str(tmp_path), "delete", "mail"]) == 1
