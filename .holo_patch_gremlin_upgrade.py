from pathlib import Path

root = Path(__file__).resolve().parent


def patch(rel, pairs):
    path = root / rel
    text = path.read_text(encoding="utf-8")
    for old, new in pairs:
        n = text.count(old)
        if n != 1:
            raise SystemExit(f"{rel}: expected 1 match, got {n}: {old[:70]}")
        text = text.replace(old, new)
    path.write_text(text, encoding="utf-8")
    print("patched", rel)


blueprint_pairs = [
    (
        '"escape", "escaping",',
        '"escape", "escaping", "chase", "chasing", "flee", "fleeing", "zoom", "zooming", "weave", "weaving", "dash", "dashing",',
    ),
    (
        '"gremlin", "gremlins", "gizmo", "mogwai", "store", "department", "aisle", "aisles",',
        '"gremlin", "gremlins", "gizmo", "gizmos", "mogwai", "mogwais", "store", "stores", "department", "aisle", "aisles", "shopping", "cart", "carts", "getaway", "runaway", "chase",',
    ),
    (
        'if lower.contains("gremlin") || lower.contains("gizmo") { return true }',
        'if lower.contains("gremlin") || lower.contains("gizmo") || lower.contains("mogwai") { return true }',
    ),
]
patch("app/Sources/FreefallClient/UI/HoloBlueprint.swift", blueprint_pairs)

old_cond = (
    'if (words.contains("drive") || words.contains("driving") || words.contains("drives")) && '
    '(words.contains("store") || words.contains("department") || words.contains("aisle")) { return .gremlin }'
)
new_cond = (
    'if (words.contains("drive") || words.contains("driving") || words.contains("drives") || '
    'words.contains("race") || words.contains("racing") || words.contains("chase") || '
    'words.contains("chasing") || words.contains("speed") || words.contains("speeding") || '
    'words.contains("getaway") || words.contains("runaway") || words.contains("zoom") || '
    'words.contains("zooming") || words.contains("flee") || words.contains("fleeing")) && '
    '(words.contains("store") || words.contains("stores") || words.contains("department") || '
    'words.contains("aisle") || words.contains("aisles") || words.contains("shopping") || '
    'words.contains("cart") || words.contains("carts") || words.contains("kart")) { return .gremlin }\n'
    '        if (words.contains("shopping") && words.contains("cart")) || '
    '((words.contains("gizmo") || words.contains("gremlin")) && words.contains("kart")) { return .gremlin }'
)
engine_pairs = [
    ('["gremlin", "gremlins", "gizmo", "mogwai"]', '["gremlin", "gremlins", "gizmo", "gizmos", "mogwai", "mogwais"]'),
    (old_cond, new_cond),
]
patch("app/Sources/FreefallClient/UI/HoloEngine.swift", engine_pairs)

docs_path = root / "docs/JARVIS_HOLOGRAM.md"
docs = docs_path.read_text(encoding="utf-8")
if "## Gremlin drive upgrades" not in docs:
    addition = (
        "\n\n## Gremlin drive upgrades\n\n"
        "The gremlin drive scene now shows more parts and more motion:\n\n"
        "- New blueprint parts: hanging aisle signs, ceiling strip lights, shelf product boxes with price tags, spilled goods and exhaust cones. The kart has a spoiler, headlights and a bumper.\n"
        "- The canvas draws scrolling aisle signs (TOYS, SPORT, HOME, PETS), scrolling product boxes with blinking tags, Gizmo with flapping ears and a moving mouth, exhaust puffs, a floor glow, a speed gauge and full speed streaks.\n"
        "- New trigger words: chase, flee, zoom, weave, dash, shopping cart, getaway and runaway. \"mogwai\" alone opens the scene.\n"
        "- Reduce Motion still shows a still frame with no scrolling, no streaks and no flicker.\n"
        "- Everything stays offline, free and local. No network, no api keys and no cost.\n"
    )
    docs_path.write_text(docs.rstrip() + addition, encoding="utf-8")
    print("patched docs")
