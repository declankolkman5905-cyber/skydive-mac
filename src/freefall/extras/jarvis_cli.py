"""CLI handlers for the Jarvis-style local extras (language, talkback, wake,
smart home, drafts, research dossiers, free web search, recommendations and
system diagnostics).
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Callable

from . import comms, conversation, diagnostics, language, research, smarthome, wakeword, websearch

DataDirFn = Callable[[argparse.Namespace], Path]
PrintJsonFn = Callable[[dict], None]


def _cmd_lang(args: argparse.Namespace, data_dir: DataDirFn, print_json: PrintJsonFn) -> int:
    folder = data_dir(args)
    try:
        if args.choice:
            chosen = language.save(folder, args.choice)
        else:
            chosen = language.current(folder)
        if args.list:
            items = [{"code": item.code, "name": item.name} for item in language.load_catalog()]
            if args.json:
                print_json({"current": {"code": chosen.code, "name": chosen.name}, "languages": items})
            else:
                for item in items:
                    print(f"{item['code']:6} {item['name']}")
                print(f"current: {chosen.code} ({chosen.name})")
            return 0
        if args.json:
            print_json({"code": chosen.code, "name": chosen.name})
        else:
            print(f"{chosen.code}: {chosen.name}")
        return 0
    except language.LanguageError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


def _cmd_talkback(args: argparse.Namespace, data_dir: DataDirFn, print_json: PrintJsonFn) -> int:
    folder = data_dir(args)
    chosen = args.lang or language.current(folder).code
    try:
        plan = language.talk_back(
            " ".join(args.text),
            lang=chosen,
            voice=args.voice or "",
            rate=args.rate,
            speak=bool(args.speak),
        )
    except language.LanguageError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if args.json:
        print_json(plan.as_dict())
    else:
        status = "Spoke" if plan.spoken else "Planned"
        print(f"{status} ({plan.code} / {plan.name}, voice {plan.voice}): {plan.text}")
    return 0


def _cmd_wake(args: argparse.Namespace, data_dir: DataDirFn, print_json: PrintJsonFn) -> int:
    folder = data_dir(args)
    action = args.wake_cmd or "status"
    try:
        cfg = wakeword.load_config(folder)
        if action == "status":
            if args.json:
                print_json(cfg.as_dict())
            else:
                state = "on" if cfg.enabled else "off"
                print(f"Wake word ({state}, cooldown {cfg.cooldown_seconds:.1f}s): {', '.join(cfg.phrases)}")
            return 0
        if action == "set":
            updated = wakeword.save_config(
                folder,
                wakeword.WakeConfig(
                    enabled=cfg.enabled if not args.disable else False,
                    phrases=tuple(args.phrases) if args.phrases else cfg.phrases,
                    cooldown_seconds=args.cooldown if args.cooldown is not None else cfg.cooldown_seconds,
                ),
            )
            if args.enable:
                updated = wakeword.save_config(
                    folder,
                    wakeword.WakeConfig(
                        enabled=True, phrases=updated.phrases, cooldown_seconds=updated.cooldown_seconds
                    ),
                )
            if args.json:
                print_json(updated.as_dict())
            else:
                print(f"Saved wake phrases: {', '.join(updated.phrases)}")
            return 0
        if action == "check":
            hit = wakeword.match(" ".join(args.text), phrases=cfg.phrases)
            payload = {
                "matched": hit is not None,
                "phrase": hit.phrase if hit else None,
                "command": hit.command if hit else None,
            }
            if args.json:
                print_json(payload)
            elif hit:
                print(f"Matched '{hit.phrase}' -> {hit.command or '(listening)'}")
            else:
                print("No wake phrase matched.")
            return 0
        raise wakeword.WakeWordError(f"unknown wake command: {action}")
    except wakeword.WakeWordError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


def _cmd_home(args: argparse.Namespace, data_dir: DataDirFn, print_json: PrintJsonFn) -> int:
    folder = data_dir(args)
    action = args.home_cmd or "list"
    try:
        if action == "list":
            items = [a.as_dict() for a in smarthome.list_actions(folder)]
            if args.json:
                print_json({"actions": items})
            elif not items:
                print("No smart-home shortcuts allowlisted yet.")
            else:
                for item in items:
                    print(f"{item['alias']}: {item['shortcut']}")
            return 0
        if action == "add":
            item = smarthome.register(folder, args.alias, args.shortcut, args.description or "")
            if args.json:
                print_json(item.as_dict())
            else:
                print(f"Allowlisted '{item.alias}' -> '{item.shortcut}'")
            return 0
        if action == "remove":
            removed = smarthome.remove(folder, args.alias)
            if removed is None:
                print(f"error: no smart-home alias {args.alias!r}", file=sys.stderr)
                return 1
            print(f"Removed '{removed.alias}'")
            return 0
        if action == "run":
            result = smarthome.run_action(folder, args.alias, value=args.value or "", confirm=bool(args.confirm))
            if args.json:
                print_json(result)
            else:
                label = "Ran" if result["executed"] else "Dry run"
                print(f"{label}: {' '.join(result['command'])}")
            return 0
        raise smarthome.SmartHomeError(f"unknown home command: {action}")
    except smarthome.SmartHomeError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


def _cmd_draft(args: argparse.Namespace, data_dir: DataDirFn, print_json: PrintJsonFn) -> int:
    folder = data_dir(args)
    action = args.draft_cmd or "list"
    try:
        if action == "list":
            items = comms.list_drafts(folder)
            if args.json:
                print_json({"drafts": items})
            elif not items:
                print("No drafts saved yet.")
            else:
                for item in items:
                    print(f"{item['kind']:6} {item['name']}")
            return 0
        if action == "email":
            res = comms.draft_email(args.to, args.subject, " ".join(args.body), data_dir=folder)
            if args.json:
                print_json(res.as_dict())
            else:
                print(f"{res.summary} ({res.path})")
            return 0
        if action == "event":
            res = comms.draft_event(
                args.title,
                args.start,
                duration_minutes=args.minutes,
                location=args.location or "",
                notes=args.notes or "",
                data_dir=folder,
            )
            if args.json:
                print_json(res.as_dict())
            else:
                print(f"{res.summary} ({res.path})")
            return 0
        raise comms.CommsError(f"unknown draft command: {action}")
    except comms.CommsError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


def _cmd_research(args: argparse.Namespace, data_dir: DataDirFn, print_json: PrintJsonFn) -> int:
    folder = data_dir(args)
    try:
        sources: list[research.Source] = []
        if args.files:
            sources.extend(research.load_file_sources(args.files))
        if args.note:
            for idx, note in enumerate(args.note, start=1):
                sources.append(research.Source(title=f"Note {idx}", content=note, origin="cli"))
        if args.web:
            try:
                limit = max(1, min(10, int(args.web)))
                for item in websearch.search(args.topic, limit=limit):
                    sources.append(
                        research.Source(
                            title=item.title, content=f"{item.snippet}\n{item.url}".strip(), origin=item.url
                        )
                    )
            except websearch.WebSearchError as exc:
                if not any(item.content.strip() for item in sources):
                    print(f"error: web search failed: {exc}", file=sys.stderr)
                    return 2
                print(
                    f"warning: web search failed: {exc}; saved the local dossier without web results.",
                    file=sys.stderr,
                )
        dossier = research.build_dossier(args.topic, sources, data_dir=folder, max_highlights=args.highlights)
    except research.ResearchError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if args.json:
        print_json(dossier.as_dict())
    else:
        print(f"Saved dossier: {dossier.path} ({dossier.source_count} sources)")
    return 0


def _cmd_search(args: argparse.Namespace, _data_dir: DataDirFn, print_json: PrintJsonFn) -> int:
    try:
        query = websearch.clean_query(" ".join(args.query))
        results = websearch.search(query, limit=args.limit)
    except websearch.WebSearchError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if args.json:
        print_json({"query": query, "results": [item.as_dict() for item in results]})
    else:
        for n, item in enumerate(results, 1):
            print(f"{n}. {item.title}")
            print(f"   {item.url}")
            if item.snippet:
                print(f"   {item.snippet}")
    return 0


def _cmd_recommend(args: argparse.Namespace, _data_dir: DataDirFn, print_json: PrintJsonFn) -> int:
    try:
        topic = websearch.clean_query(" ".join(args.topic))
        ask = websearch.recommend_query(topic)
        results = websearch.search(ask, limit=args.limit)
    except websearch.WebSearchError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if args.json:
        print_json({"topic": topic, "query": ask, "recommendations": [item.as_dict() for item in results]})
    else:
        print(f"Recommendations for {topic}:")
        for n, item in enumerate(results, 1):
            print(f"{n}. {item.title}")
            print(f"   {item.url}")
            if item.snippet:
                print(f"   {item.snippet}")
    return 0


def _cmd_diag(args: argparse.Namespace, _data_dir: DataDirFn, print_json: PrintJsonFn) -> int:
    report = diagnostics.evaluate(diagnostics.collect(args.path))
    if args.json:
        print_json(report.as_dict())
    else:
        print(f"[{report.status}] {report.summary}")
    return 0


def _cmd_converse(args: argparse.Namespace, data_dir: DataDirFn, print_json: PrintJsonFn) -> int:
    folder = data_dir(args)
    session = conversation.HandsFreeSession(folder, followup_seconds=args.followup)
    try:
        result = session.handle(
            " ".join(args.text),
            require_wake=not args.no_wake,
            speak=bool(args.speak),
            confirm_risky=bool(args.confirm),
            now=args.now,
        )
    except language.LanguageError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if args.json:
        print_json(result.as_dict())
    else:
        print(f"[{result.intent}] {result.reply}")
    return 0


def register(sub: argparse._SubParsersAction, data_dir: DataDirFn, print_json: PrintJsonFn) -> None:
    lang = sub.add_parser("lang", help="pick or show the spoken language")
    lang.add_argument("choice", nargs="?", help="language code, name, or auto")
    lang.add_argument("--list", action="store_true", help="list all supported languages")
    lang.add_argument("--data-dir")
    lang.add_argument("--json", action="store_true")
    lang.set_defaults(func=lambda a: _cmd_lang(a, data_dir, print_json))

    tb = sub.add_parser("talkback", help="plan or speak a local talk-back reply")
    tb.add_argument("text", nargs="+")
    tb.add_argument("--lang", help="language code, name, or auto")
    tb.add_argument("--voice", help="macOS voice override")
    tb.add_argument("--rate", type=int, default=180)
    tb.add_argument("--speak", action="store_true", help="speak via macOS say now")
    tb.add_argument("--data-dir")
    tb.add_argument("--json", action="store_true")
    tb.set_defaults(func=lambda a: _cmd_talkback(a, data_dir, print_json))

    wake = sub.add_parser("wake", help="configure or test local wake phrases")
    wake.add_argument("--data-dir")
    wake.add_argument("--json", action="store_true")
    ws = wake.add_subparsers(dest="wake_cmd")
    ws.add_parser("status", help="show wake-word settings")
    wset = ws.add_parser("set", help="update wake phrases or cooldown")
    wset.add_argument("--phrases", nargs="+")
    wset.add_argument("--cooldown", type=float)
    wset.add_argument("--enable", action="store_true")
    wset.add_argument("--disable", action="store_true")
    wchk = ws.add_parser("check", help="check a transcript for a wake phrase")
    wchk.add_argument("text", nargs="+")
    wake.set_defaults(func=lambda a: _cmd_wake(a, data_dir, print_json))

    home = sub.add_parser("home", help="allowlisted smart-home Shortcuts bridge")
    home.add_argument("--data-dir")
    home.add_argument("--json", action="store_true")
    hs = home.add_subparsers(dest="home_cmd")
    hs.add_parser("list", help="list allowlisted smart-home actions")
    hadd = hs.add_parser("add", help="allowlist a shortcut")
    hadd.add_argument("alias")
    hadd.add_argument("shortcut")
    hadd.add_argument("--description")
    hrm = hs.add_parser("remove", help="remove an allowlisted shortcut")
    hrm.add_argument("alias")
    hrun = hs.add_parser("run", help="plan or run an allowlisted shortcut")
    hrun.add_argument("alias")
    hrun.add_argument("--value", default="")
    hrun.add_argument("--confirm", action="store_true", help="execute on macOS (default is dry-run)")
    home.set_defaults(func=lambda a: _cmd_home(a, data_dir, print_json))

    dr = sub.add_parser("draft", help="create safe local email or .ics event drafts")
    dr.add_argument("--data-dir")
    dr.add_argument("--json", action="store_true")
    ds = dr.add_subparsers(dest="draft_cmd")
    ds.add_parser("list", help="list saved drafts")
    de = ds.add_parser("email", help="save a draft email reply")
    de.add_argument("to")
    de.add_argument("subject")
    de.add_argument("body", nargs="+")
    dev = ds.add_parser("event", help="save a draft .ics calendar event")
    dev.add_argument("title")
    dev.add_argument("start", help="ISO timestamp, e.g. 2026-12-26T14:00:00Z")
    dev.add_argument("--minutes", type=int, default=30)
    dev.add_argument("--location")
    dev.add_argument("--notes")
    dr.set_defaults(func=lambda a: _cmd_draft(a, data_dir, print_json))

    res = sub.add_parser("research", help="build an offline Markdown research dossier")
    res.add_argument("topic")
    res.add_argument("--file", dest="files", action="append", default=[])
    res.add_argument("--note", action="append", default=[])
    res.add_argument("--highlights", type=int, default=5)
    res.add_argument(
        "--web",
        nargs="?",
        type=int,
        const=5,
        default=0,
        metavar="N",
        help="also search the web and add up to N results",
    )
    res.add_argument("--data-dir")
    res.add_argument("--json", action="store_true")
    res.set_defaults(func=lambda a: _cmd_research(a, data_dir, print_json))

    srch = sub.add_parser(
        "search", aliases=["websearch"], help="search the web for free (no key; DuckDuckGo, then Wikipedia)"
    )
    srch.add_argument("query", nargs="+")
    srch.add_argument("--limit", type=int, default=5)
    srch.add_argument("--json", action="store_true")
    srch.set_defaults(func=lambda a: _cmd_search(a, data_dir, print_json))

    rec = sub.add_parser("recommend", help="ask the web for recommendations on a topic")
    rec.add_argument("topic", nargs="+")
    rec.add_argument("--limit", type=int, default=3)
    rec.add_argument("--json", action="store_true")
    rec.set_defaults(func=lambda a: _cmd_recommend(a, data_dir, print_json))

    diag = sub.add_parser("diag", help="local system health diagnostics")
    diag.add_argument("--path", help="disk path to inspect (default: home)")
    diag.add_argument("--data-dir")
    diag.add_argument("--json", action="store_true")
    diag.set_defaults(func=lambda a: _cmd_diag(a, data_dir, print_json))

    conv = sub.add_parser("converse", help="run one hands-free conversation turn")
    conv.add_argument("text", nargs="+")
    conv.add_argument("--no-wake", action="store_true", help="do not require a wake phrase")
    conv.add_argument("--followup", type=float, default=12.0, help="follow-up window in seconds")
    conv.add_argument("--confirm", action="store_true", help="allow smart-home shortcuts to run")
    conv.add_argument("--speak", action="store_true", help="speak the reply with macOS say")
    conv.add_argument("--now", type=float, default=None, help=argparse.SUPPRESS)
    conv.add_argument("--data-dir")
    conv.add_argument("--json", action="store_true")
    conv.set_defaults(func=lambda a: _cmd_converse(a, data_dir, print_json))
