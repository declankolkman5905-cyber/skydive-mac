"""JSON report for `freefall doctor --json`.

One object with `healthy`, `checks` (name, status, text, fix), `fixes` and
`notes`. Key values are never printed, only env var names and sources. Exits
1 when a fix is needed and 0 when healthy, same as the text report.
"""

from __future__ import annotations

import asyncio
import json
import sys

_JSON_PERM_NAMES = {
    "Screen Recording": "screen_recording_permission",
    "Accessibility": "accessibility_permission",
    "Input Monitoring": "input_monitoring_permission",
    "Post events": "post_events_permission",
    "Microphone": "microphone_permission",
    "Quartz": "permissions",
}


def _json_permission_status(status: str) -> str:
    """Map a text doctor permission status to ok, missing or warn."""
    word = status.strip().lower()
    if word == "ok":
        return "ok"
    if word in {"missing", "denied", "restricted", "unavailable", "not granted"}:
        return "missing"
    return "warn"


def cmd_doctor_json(args) -> int:
    """One JSON object with healthy, checks (name, status, text, fix) and fixes.

    Never prints key values, only environment variable names and sources.
    Exits 1 when a fix is needed, 0 when healthy, same as the text report.
    """
    from . import cli

    cfg = cli._config_from_args(args)
    host_app = cli._host_app()
    perms = cli._perm_checks()
    app_lines, app_fixes, has_app = ([], [], False) if sys.platform != "darwin" else cli.app_status.check()
    term_fixes = [] if has_app else cli.terminal_permission_fixes(perms, host_app)

    display_lines: list[str] = []
    display_error = ""
    try:
        from .capture.displays import cursor_position, list_displays

        unit = "px" if sys.platform == "win32" else "pt"
        for d in list_displays():
            main = " main" if d.is_main else ""
            display_lines.append(
                f"id {d.display_id}{main}: origin ({d.x:.0f},{d.y:.0f}) {d.width_pt:.0f}x{d.height_pt:.0f} {unit} @{d.scale:g}x"
            )
        cx, cy = cursor_position()
        display_lines.append(f"cursor at ({cx:.0f},{cy:.0f})")
    except Exception as exc:
        display_error = f"error {exc}"

    key_found: list[str] = []
    for vendor in (
        "openai",
        "anthropic",
        "gemini",
        "openrouter",
        "deepseek",
        "vercel",
        "openai-compatible",
        "typesafe",
        "deepgram",
    ):
        src = cfg.api_key_source(vendor)
        if src:
            key_found.append(f"{vendor} ({src})")

    local = asyncio.run(cli._local_servers(cfg))
    from .datadir import report as data_folder_report

    data_lines = data_folder_report(cfg.data_dir)
    selection = (None, None) if sys.platform == "win32" else cli.app_selection()
    selected_lines = cli.selected_key_report(cfg, *selection)
    brain_up = cli._port_open("127.0.0.1", 8765)
    point_line, point_fix = cli.pointer_check(cfg)
    voice_line, voice_fix = cli.voice_check(cfg)
    plan_line, plan_fix = cli.chatgpt_plan_check(cfg)
    agent_lines = cli.agent_accounts_check()
    keys = {v for v in cli.KEY_ENV_FOR if cfg.api_key(v)}
    up = cli._local_up(local)
    if "signed in with ChatGPT" in plan_line:
        up.add("chatgpt")

    fixes = app_fixes + cli.doctor_fixes(perms, keys, up, cfg, host_app, selection, app_installed=has_app)
    failed_pings: list[str] = []
    ping_text = ""
    if args.ping:
        specs = args.ping_spec or cli._ping_specs(cfg)
        results = []
        for spec in specs:
            ok, message = asyncio.run(cli._ping(spec, cfg))
            results.append(f"{spec}: {message}")
            if not ok:
                failed_pings.append(spec)
        ping_text = " | ".join(results) if results else "No provider with a key to ping."
        if failed_pings:
            fixes.append(f"Check the ping results for {', '.join(failed_pings)}. Verify the model name and access.")
    if dict(local).get("ollama", "").endswith(cli.OLLAMA_MODEL_NOT_LISTED):
        fixes.append(
            f"Ollama did not list the configured model {cfg.provider}. "
            "Run ollama list to check the name and tag. Select a listed model or pull the one you want."
        )
    for extra in (point_fix, voice_fix, plan_fix):
        if extra:
            fixes.append(extra)

    def first_fix(*prefixes: str) -> str | None:
        for item in fixes:
            if any(item.startswith(prefix) for prefix in prefixes):
                return item
        return None

    checks: list[dict[str, object]] = []

    def add(name: str, status: str, text: str, fix: str | None = None) -> None:
        checks.append({"name": name, "status": status, "text": text, "fix": fix})

    for name, status, why in perms:
        state = _json_permission_status(status)
        check_name = _JSON_PERM_NAMES.get(name, "permission_" + "_".join(name.lower().split()))
        perm_fix = next((f for f in term_fixes if f.startswith(name)), None) if state != "ok" else None
        add(check_name, state, f"{name}: {status}" + (f" ({why})" if why else ""), perm_fix)
    if app_lines:
        app_text = " ".join(line.strip() for line in app_lines if line.strip())
        add(
            "app_permissions",
            "missing" if app_fixes else "ok",
            app_text,
            " ".join(app_fixes) if app_fixes else None,
        )

    add(
        "provider_keys",
        "ok" if key_found else "warn",
        "Keys found: " + ", ".join(key_found) if key_found else "No provider keys found in the environment.",
    )
    add("model", "ok", selected_lines[0] if selected_lines else cfg.provider)
    model_text = " ".join(line.strip() for line in selected_lines)
    model_fix = first_fix(f"The configured model {cfg.provider}", "No model is reachable", "Freefall.app uses")
    selected_vendor = cli._key_vendor(cfg.provider)
    model_status = "ok"
    if model_fix or (selected_vendor is not None and cfg.api_key(selected_vendor) is None):
        model_status = "missing"
    elif "could not check" in model_text:
        model_status = "warn"
    add("model_key", model_status, model_text, model_fix)

    local_vendor = cli.split_spec(cfg.provider)[0]
    for vendor, status in local:
        good = status.startswith("reachable") and not status.endswith("(0 models)")
        local_fix = model_fix if vendor == local_vendor and not good else None
        add(f"local_server_{vendor}", "ok" if good else "warn", f"{vendor}: {status}", local_fix)

    data_text = " ".join(line.strip() for line in data_lines if line.strip())
    data_bad = "shared" in data_text or "not writable" in data_text or "cannot" in data_text
    add("data_folder", "warn" if data_bad else "ok", data_text)

    how = (
        "start with freefall serve"
        if sys.platform == "win32"
        else "Freefall.app starts one by itself; by hand: freefall serve"
    )
    add(
        "brain",
        "ok" if brain_up else "warn",
        "Brain on 127.0.0.1:8765: " + ("running" if brain_up else f"not running ({how})"),
    )

    if display_error:
        add("displays", "warn", f"Displays: {display_error}")
    elif display_lines:
        add("displays", "ok", " | ".join(display_lines))
    else:
        add("displays", "warn", "Displays: none found")

    add(
        "pointer",
        "missing" if point_fix else ("warn" if "WARNING" in point_line else "ok"),
        f"Pointer lane: {point_line}",
        point_fix,
    )
    add("voice", "missing" if voice_fix else "ok", f"Voice (speech-to-text): {voice_line}", voice_fix)
    plan_status = "missing" if plan_fix else ("warn" if "not found" in plan_line else "ok")
    add("chatgpt_plan", plan_status, f"ChatGPT plan: {plan_line}", plan_fix)
    if agent_lines:
        add("agent_clis", "ok", " | ".join(line.strip() for line in agent_lines))
    if args.ping:
        add(
            "model_reply",
            "missing" if failed_pings else "ok",
            ping_text,
            f"Check the ping result for {', '.join(failed_pings)}. Verify the model name and access."
            if failed_pings
            else None,
        )

    notes = cli.doctor_notes(cfg)
    payload = {"healthy": not fixes, "checks": checks, "fixes": fixes, "notes": notes}
    print(json.dumps(payload, indent=2))
    return 0 if not fixes else 1
