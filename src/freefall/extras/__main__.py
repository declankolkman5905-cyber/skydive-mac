"""Command line for the free extras: `freefall-extras <command> ...`."""

from __future__ import annotations

import argparse
import json
import sys
import time
from datetime import datetime
from pathlib import Path

from . import callmode, failure, heartbeat, homework, memory, modes, ollama, watchme, workflows


def _data_dir(args: argparse.Namespace) -> Path:
    value = getattr(args, "data_dir", None)
    return Path(value).expanduser() if value else Path.home() / ".freefall"


def _print_json(data: dict) -> None:
    print(json.dumps(data, ensure_ascii=True))


def cmd_mode(args: argparse.Namespace) -> int:
    if not args.name or args.name.casefold() == "list":
        if args.json:
            _print_json({k: modes.plan(m) for k, m in modes.MODES.items()})
        else:
            for key, mode in modes.MODES.items():
                print(f"{key:10} {mode.title}: {mode.say}")
            print(f"current: {modes.current(_data_dir(args)).title}")
        return 0
    mode = modes.match(args.name)
    if mode is None:
        print(f"error: no mode named {args.name!r}; try suit, study, red alert or normal", file=sys.stderr)
        return 2
    modes.save(mode, _data_dir(args))
    info = modes.plan(mode)
    if args.json:
        _print_json(info)
    else:
        print(f"{mode.title} ({mode.hud_color})")
        for line in info["actions"]:
            print(f"  {line}")
    return 0


def cmd_heartbeat(args: argparse.Namespace) -> int:
    folder = _data_dir(args)
    saved = heartbeat.load_rules(folder)
    try:
        only = tuple(part.strip() for part in args.allow.split(",") if part.strip()) if args.allow else saved.only
        quiet_start, quiet_end = saved.quiet_start, saved.quiet_end
        if args.quiet:
            a, _, b = args.quiet.partition("-")
            quiet_start, quiet_end = a.strip(), b.strip()
        rules = heartbeat.Rules(quiet_start=quiet_start, quiet_end=quiet_end, only=() if args.off else only)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if args.save or args.off:
        heartbeat.save_rules(rules, folder)
        if not rules.only:
            print("Heartbeat is off. Turn it on again with: heartbeat --allow battery --save")
            return 0
        print(f"Freefall may now speak about: {', '.join(rules.only)} (quiet {quiet_start} to {quiet_end}).")
        if set(rules.only) & {"meetings", "mail", "all"}:
            print(
                "macOS asks once if Freefall may control Calendar or Mail. Keep that app open; Freefall never opens it."
            )
        return 0
    beater = heartbeat.Heartbeat(rules, folder / heartbeat.FILE_NAME)
    if args.watch:
        if args.watch < 5:
            print("error: --watch needs at least 5 seconds", file=sys.stderr)
            return 2
        try:
            while True:
                message = beater.check(heartbeat.collect(rules.only), datetime.now())
                if message:
                    print(message, flush=True)
                time.sleep(args.watch)
        except KeyboardInterrupt:
            return 0
    snapshot = heartbeat.collect(rules.only)
    message = beater.check(snapshot, datetime.now())
    if args.json:
        _print_json(
            {
                "message": message,
                "battery_percent": snapshot.battery_percent,
                "charging": snapshot.charging,
                "next_event": snapshot.next_event_title or None,
                "next_event_minutes": snapshot.next_event_minutes,
                "unread_mail": snapshot.unread_mail,
                "rules": {"only": list(rules.only), "quiet": [rules.quiet_start, rules.quiet_end]},
            }
        )
    else:
        print(message or "Nothing worth interrupting for.")
    return 0


def cmd_homework(args: argparse.Namespace) -> int:
    try:
        result = homework.run(
            " ".join(args.topic),
            model=args.model or "",
            base_url=args.base_url,
            out_dir=args.out_dir,
            now=None,
        )
    except (ValueError, ollama.OllamaError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if args.json:
        _print_json(result.summary())
    else:
        print(f"Saved {result.path}")
        print(result.final)
        print("\nTeacher's notes:\n" + result.notes)
    return 0


def cmd_memory(args: argparse.Namespace) -> int:
    folder = _data_dir(args)
    try:
        action = args.memory_cmd or "status"
        if action == "status":
            info = memory.status(folder)
            if args.json:
                _print_json(info)
            elif info["indexed"]:
                print(f"{info['count']} chunks in {info['path']} (model {info.get('model')}, {info.get('built_at')})")
                for source, count in sorted(info["sources"].items()):
                    print(f"  {source}: {count}")
            else:
                print("No memory index yet. Run 'freefall-extras memory index' once.")
            return 0
        if action == "clear":
            memory.index_path(folder).unlink(missing_ok=True)
            print("Memory index removed.")
            return 0
        if action == "index":
            include = tuple(part.strip() for part in args.include.split(",") if part.strip())
            unknown = set(include) - {"documents", "notes", "mail", "safari", "obsidian"}
            if unknown:
                raise ValueError(f"unknown memory source: {', '.join(sorted(unknown))}")
            docs = memory.collect(include, docs_root=args.docs_root, obsidian_vault=args.obsidian_vault)
            if not docs:
                raise ValueError("no text was found to index")
            index = memory.build_index(docs, model=args.model, base_url=args.base_url, data_dir=folder)
            sources: dict[str, int] = {}
            for item in index["items"]:
                sources[item["source"]] = sources.get(item["source"], 0) + 1
            info = {
                "documents": len(docs),
                "chunks": index["count"],
                "sources": sources,
                "path": str(memory.index_path(folder)),
            }
            if args.json:
                _print_json(info)
            else:
                print(f"Indexed {len(docs)} documents into {index['count']} chunks at {info['path']}")
                for source, count in sorted(sources.items()):
                    print(f"  {source}: {count}")
                empty = [source for source in include if source not in sources]
                if empty:
                    print(f"Nothing came from: {', '.join(empty)}. macOS may be blocking it: in System Settings >")
                    print("Privacy & Security, allow this terminal under Full Disk Access (mail, safari) or")
                    print("Automation (notes), then index again.")
            return 0
        if action == "recall":
            query = " ".join(args.query)
            hints = memory.recall(query, folder, base_url=args.base_url)
            if args.json:
                _print_json({"query": query, "hints": hints})
            elif not hints:
                print("No local memory hints (no index, nothing relevant, or local Ollama is not running).")
            else:
                for hint in hints:
                    print(f"- {hint}")
            return 0
        if action == "search":
            index = memory.load_index(folder)
            hits = memory.search(index, " ".join(args.query), base_url=args.base_url, k=args.k)
            if args.json:
                _print_json({"query": " ".join(args.query), "hits": [h.summary() for h in hits]})
            elif not hits:
                print("Nothing relevant in the local memory index.")
            else:
                for n, hit in enumerate(hits, 1):
                    print(f"{n}. [{hit.score:.2f}] {hit.title} ({hit.source})")
                    print(f"   {' '.join(hit.text.split())[:220]}")
            return 0
        raise ValueError(f"unknown memory command: {action}")
    except (ValueError, ollama.OllamaError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


def cmd_routine(args: argparse.Namespace) -> int:
    folder = _data_dir(args)
    action = args.routine_cmd or "list"
    try:
        if action == "list":
            saved = watchme.load_all(folder)
            if args.json:
                _print_json({"routines": sorted(name for name, _ in saved.values())})
            elif not saved:
                print("No taught routines yet. Use: freefall-extras routine teach NAME --seconds 20")
            else:
                for name, routine in sorted(saved.values(), key=lambda row: row[0].casefold()):
                    print(f"{name}: {len(routine.steps)} steps")
            return 0
        if action == "show":
            saved = watchme.load_all(folder)
            key = " ".join(args.name.split()).casefold()
            if key not in saved:
                print(f"error: no routine named {args.name!r}", file=sys.stderr)
                return 1
            name, routine = saved[key]
            if args.json:
                _print_json({"name": name, "plan": routine.payload()})
            else:
                print(f"{name}: {routine.request}")
                for n, step in enumerate(routine.steps, 1):
                    print(f"  {n}. {step.action} {step.role} {step.label}".rstrip())
            return 0
        if action == "delete":
            removed = watchme.delete(folder, args.name)
            if removed is None:
                print(f"error: no routine named {args.name!r}", file=sys.stderr)
                return 1
            print(f"Removed routine {removed}")
            return 0
        if action == "teach":
            print(f"Watching clicks for {args.seconds:g} seconds. Switch to the app and show me.", file=sys.stderr)
            events, target = watchme.record(args.seconds)
            if events and not (args.target or target):
                raise watchme.WatchError("could not tell which app you clicked in; add --target 'App name'")
            routine = watchme.routine_from_events(
                events, args.name, request=args.request or "", target=args.target or target
            )
            name = watchme.save(folder, args.name, routine)
            if args.json:
                _print_json({"name": name, "plan": routine.payload()})
            else:
                print(f"Saved routine {name} with {len(routine.steps)} steps")
            return 0
        raise ValueError(f"unknown routine command: {action}")
    except watchme.WatchError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


def cmd_call(args: argparse.Namespace) -> int:
    name = " ".join(args.name)
    try:
        card = callmode.prepare(name, _data_dir(args))
        opened = False
        if args.call:
            opened = callmode.open_call(card["url"])
            if not opened:
                print("error: macOS could not open FaceTime", file=sys.stderr)
                return 2
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if args.json:
        _print_json(dict(card, opened=opened))
    else:
        print(f"Call {card['name']} -> {card['url']}")
        print(card["brief"] or "No brief in local memory for this person yet.")
        if args.call:
            print("FaceTime opened." if opened else "Pass --call to open FaceTime.")
        else:
            print("Pass --call to open FaceTime.")
    return 0


def cmd_control(args: argparse.Namespace) -> int:
    memory_store = failure.ClickMemory(_data_dir(args))
    known = memory_store.suggest(args.app, args.label)
    info = {
        "safe_to_retry_once": failure.retry_once("stale_target", 0),
        "known_control": known,
    }
    if args.json:
        _print_json(info)
    elif known:
        print(f"{known['label']} -> {known['role']} ({known['wins']} wins)")
    else:
        print("No known control for that label yet.")
    return 0


def cmd_workflow(args: argparse.Namespace) -> int:
    folder = _data_dir(args)
    action = args.workflow_cmd or "list"
    try:
        if action == "list":
            names = workflows.names(folder)
            if args.json:
                _print_json({"workflows": [workflows.get(folder, name).as_dict() for name in names]})
            elif not names:
                print("No workflows saved yet. Use: freefall-extras workflow save NAME 'open \"Mail\"' ...")
            else:
                for name in names:
                    wf = workflows.get(folder, name)
                    uses = " (uses {value})" if wf.uses_value else ""
                    print(f"{wf.name}: {len(wf.steps)} steps{uses}")
            return 0
        if action == "show":
            wf = workflows.get(folder, args.name)
            if wf is None:
                print(f"error: no workflow named {args.name!r}", file=sys.stderr)
                return 1
            if args.json:
                _print_json(wf.as_dict())
            else:
                print(wf.name + (" (uses {value})" if wf.uses_value else ""))
                for n, step in enumerate(wf.steps, 1):
                    print(f"  {n}. {step}")
            return 0
        if action == "delete":
            removed = workflows.delete(folder, args.name)
            if removed is None:
                print(f"error: no workflow named {args.name!r}", file=sys.stderr)
                return 1
            print(f"Removed workflow {removed}")
            return 0
        if action == "save":
            wf = workflows.save(folder, args.name, args.steps)
            if args.json:
                _print_json(wf.as_dict())
            else:
                print(f"Saved workflow {wf.name} with {len(wf.steps)} steps")
            return 0
        if action == "run":
            wf = workflows.get(folder, args.name)
            if wf is None:
                print(f"error: no workflow named {args.name!r}", file=sys.stderr)
                return 1
            lines = workflows.render(wf, args.value or "")
            if args.json:
                _print_json({"name": wf.name, "lines": list(lines)})
            else:
                for line in lines:
                    print(line)
            return 0
        raise ValueError(f"unknown workflow command: {action}")
    except workflows.WorkflowError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="freefall-extras", description="Free extras for Freefall: local-only, no paid services."
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    mode = sub.add_parser("mode", help="switch mode: suit up, study, red alert or normal")
    mode.add_argument("name", nargs="?", help="mode phrase or name (omit to list)")
    mode.add_argument("--data-dir")
    mode.add_argument("--json", action="store_true")
    mode.set_defaults(func=cmd_mode)

    beat = sub.add_parser("heartbeat", help="proactive check: battery, and meetings or unread mail if you allow them")
    beat.add_argument(
        "--allow", help="comma list of battery,meetings,mail or all (default: what you saved, or battery)"
    )
    beat.add_argument("--quiet", metavar="HH:MM-HH:MM", help="quiet hours (default 22:00-08:00)")
    beat.add_argument(
        "--save", action="store_true", help="keep --allow and --quiet for the app instead of checking now"
    )
    beat.add_argument("--off", action="store_true", help="the app says nothing on its own")
    beat.add_argument("--watch", type=int, metavar="SECONDS", help="keep checking every SECONDS")
    beat.add_argument("--data-dir")
    beat.add_argument("--json", action="store_true")
    beat.set_defaults(func=cmd_heartbeat)

    hw = sub.add_parser("homework", help="outline, draft, self-critique and revise with local Ollama")
    hw.add_argument("topic", nargs="+")
    hw.add_argument("--model", help="local Ollama model (default: first pulled model)")
    hw.add_argument("--out-dir")
    hw.add_argument("--base-url", help="local Ollama URL (localhost only)")
    hw.add_argument("--json", action="store_true")
    hw.set_defaults(func=cmd_homework)

    mem = sub.add_parser("memory", help="local memory search with Ollama embeddings")
    mem.add_argument("--data-dir")
    mem.add_argument("--json", action="store_true")
    ms = mem.add_subparsers(dest="memory_cmd")
    mi = ms.add_parser("index", help="index local Documents, Notes, Mail, Safari and an optional Obsidian vault")
    mi.add_argument("--include", default="documents,notes,mail,safari")
    mi.add_argument("--docs-root", help="folder for Documents (default ~/Documents)")
    mi.add_argument(
        "--obsidian-vault",
        help="explicit path to an Obsidian vault; indexed only when --include contains obsidian",
    )
    mi.add_argument("--model", default=ollama.DEFAULT_EMBED_MODEL)
    mi.add_argument("--base-url", help="local Ollama URL (localhost only)")
    ms.add_parser("status", help="show what the index holds")
    ms.add_parser("clear", help="delete the local index")
    mser = ms.add_parser("search", help="find notes about a topic")
    mser.add_argument("query", nargs="+")
    mser.add_argument("-k", type=int, default=5, help="number of hits (default 5)")
    mser.add_argument("--base-url", help="local Ollama URL (localhost only)")
    mrec = ms.add_parser("recall", help="preview the local memory excerpts a task planner would get")
    mrec.add_argument("query", nargs="+")
    mrec.add_argument("--base-url", help="local Ollama URL (localhost only)")
    mem.set_defaults(func=cmd_memory)

    rt = sub.add_parser("routine", help="watch me once: record clicks into a named routine")
    rt.add_argument("--data-dir")
    rt.add_argument("--json", action="store_true")
    rts = rt.add_subparsers(dest="routine_cmd")
    rts.add_parser("list", help="show taught routines")
    rs = rts.add_parser("show", help="show one routine")
    rs.add_argument("name")
    rd = rts.add_parser("delete", help="delete one routine")
    rd.add_argument("name")
    rteach = rts.add_parser("teach", help="watch your clicks for a few seconds and save them")
    rteach.add_argument("name")
    rteach.add_argument("--seconds", type=float, default=20.0)
    rteach.add_argument("--request", help="what to say to run it (default: run my NAME routine)")
    rteach.add_argument("--target", help="target app name (default: the app in front)")
    rt.set_defaults(func=cmd_routine)

    call = sub.add_parser("call", help="brief you on a person and open FaceTime")
    call.add_argument("name", nargs="+")
    call.add_argument("--call", action="store_true", help="open FaceTime now")
    call.add_argument("--data-dir")
    call.add_argument("--json", action="store_true")
    call.set_defaults(func=cmd_call)

    ctrl = sub.add_parser("control", help="remembered pilot control for a failed click")
    ctrl.add_argument("label")
    ctrl.add_argument("--app", default="")
    ctrl.add_argument("--data-dir")
    ctrl.add_argument("--json", action="store_true")
    ctrl.set_defaults(func=cmd_control)

    wf = sub.add_parser("workflow", help="save a named list of commands and run it with one value")
    wf.add_argument("--data-dir")
    wf.add_argument("--json", action="store_true")
    wfs = wf.add_subparsers(dest="workflow_cmd")
    wfs.add_parser("list", help="show saved workflows")
    ws = wfs.add_parser("show", help="show one workflow")
    ws.add_argument("name")
    wd = wfs.add_parser("delete", help="delete one workflow")
    wd.add_argument("name")
    wsv = wfs.add_parser("save", help="save a workflow from one or more command lines")
    wsv.add_argument("name")
    wsv.add_argument("steps", nargs="+", help="command lines, e.g. 'open \"Mail\"' 'type \"Hi {value}\"'")
    wr = wfs.add_parser("run", help="print the lines a workflow would run; nothing is run here")
    wr.add_argument("name")
    wr.add_argument("--value", default="", help="text to put in place of {value}")
    wf.set_defaults(func=cmd_workflow)

    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return int(args.func(args) or 0)


if __name__ == "__main__":
    sys.exit(main())
