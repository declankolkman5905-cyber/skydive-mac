from pathlib import Path

ROOT = Path(".")
UI = ROOT / "app" / "Sources" / "FreefallClient" / "UI"
TESTS = ROOT / "tests"
SWIFT_TESTS = ROOT / "app" / "Tests" / "FreefallClientTests"
NEW = ROOT / ".holo_new"
nl = chr(10)


def read(path):
    return Path(path).read_text(encoding="utf-8")


def write(path, text):
    if not text.endswith(nl):
        text = text + nl
    Path(path).write_text(text, encoding="utf-8")


def edit_buddy():
    path = UI / "BuddyViews.swift"
    text = read(path)
    orbs = read(NEW / "Buddy_orbs.swift").rstrip()
    marker = '/// Inner glyph: pause bars, check or "!.".replace("!.", "!"'
    marker = '/// Inner glyph: pause bars, check or "!".'
    if text.count(marker) != 1:
        raise SystemExit("BuddyViews: glyph marker missing")
    text = text.replace(marker, orbs + nl + nl + marker)
    start_marker = "            // Two stacked fills so state colour crossfades instead of interpolating gradients." + nl
    end_marker = "            BuddyGlyph(state: state)"
    start = text.find(start_marker)
    if start < 0:
        raise SystemExit("BuddyViews: old orb fill block missing")
    end = text.find(end_marker, start)
    if end < 0:
        raise SystemExit("BuddyViews: glyph line missing")
    end = end + len(end_marker)
    new_body = nl.join([
        "            GunterPenguin(state: state).frame(width: 28, height: 28)",
        "            if state == .thinking {",
        "                ShimmerBand(time: time).frame(width: 28, height: 28).clipped()",
        "                    .mask(Ellipse().frame(width: 16, height: 18))",
        "            }",
        "            BuddyGlyph(state: state)",
    ])
    text = text[:start] + new_body + text[end:]
    g_start = text.find("struct BuddyGlyph: View {")
    g_end = text.find(nl + "}" + nl, g_start)
    if g_start < 0 or g_end < 0:
        raise SystemExit("BuddyViews: BuddyGlyph bounds missing")
    g_end = g_end + 3
    glyph = text[g_start:g_end]
    glyph = glyph.replace(".foregroundStyle(.white)", ".foregroundStyle(glyphColor)")
    glyph = glyph.replace(".position(x: 16, y: 16)", ".position(x: 14, y: 17.2)")
    glyph_old = "    let state: BuddyState" + nl + "    var body: some View {"
    glyph_new = nl.join([
        "    let state: BuddyState",
        "",
        "    private var glyphColor: Color {",
        "        switch state {",
        "        case .error: return Theme.Palette.cutaway",
        "        case .done: return Theme.Palette.landed",
        "        case .waiting, .paused: return Theme.Palette.holdDeep",
        "        default: return GunterPalette.black",
        "        }",
        "    }",
        "",
        "    var body: some View {",
    ])
    if glyph.count(glyph_old) != 1:
        raise SystemExit("BuddyViews: glyph body marker missing")
    glyph = glyph.replace(glyph_old, glyph_new)
    text = text[:g_start] + glyph + text[g_end:]
    write(path, text)


def edit_hud():
    path = UI / "HoloHud.swift"
    text = read(path)
    start_marker = "private struct Mini" + "GremlinBadge: View {"
    end_marker = "private struct HoloProgressRail: View {"
    start = text.find(start_marker)
    end = text.find(end_marker, start) if start >= 0 else -1
    if start < 0 or end < 0:
        raise SystemExit("HoloHud: badge markers missing")
    badge = read(NEW / "MiniGunterBadge.swift").rstrip()
    text = text[:start] + badge + nl + nl + text[end:]
    old_call = "Mini" + "GremlinBadge(working:"
    if text.count(old_call) != 1:
        raise SystemExit("HoloHud: badge call missing")
    text = text.replace(old_call, "MiniGunterBadge(working:")
    write(path, text)


def edit_blueprint():
    path = UI / "HoloBlueprint.swift"
    text = read(path)
    text = text.replace("window, gremlin, generic", "window, gunter, generic")
    text = text.replace('lower.contains("gizmo")', 'lower.contains("penguin")')
    text = text.replace(
        '"gremlin", "gremlins", "gizmo", "gizmos", "mogwai", "mogwais"',
        '"gunter", "gunters", "penguin", "penguins", "wenk", "wenks"',
    )
    for old, new in [
        ('"gremlins"', '"gunters"'),
        ('"gremlin"', '"gunter"'),
        ('"gizmos"', '"gunters"'),
        ('"gizmo"', '"gunter"'),
        ('"mogwais"', '"wenks"'),
        ('"mogwai"', '"wenk"'),
        ('"GREMLIN DRIVE"', '"GUNTER DRIVE"'),
        (".gremlin", ".gunter"),
        ("case gremlin", "case gunter"),
    ]:
        text = text.replace(old, new)
    text = text.replace(
        '"gunter", "gunters", "gunter", "gunters"',
        '"gunter", "gunters", "penguin", "penguins"',
    )
    write(path, text)


def edit_engine():
    path = UI / "HoloEngine.swift"
    text = read(path)
    text = text.replace(
        '(words.contains("gizmo") || words.contains("gremlin"))',
        '(words.contains("gunter") || words.contains("penguin"))',
    )
    text = text.replace(
        '["gremlin", "gremlins", "gizmo", "gizmos", "mogwai", "mogwais"]',
        '["gunter", "gunters", "penguin", "penguins", "wenk", "wenks"]',
    )
    for old, new in [
        ('"gremlins"', '"gunters"'),
        ('"gremlin"', '"gunter"'),
        ('"gizmos"', '"gunters"'),
        ('"gizmo"', '"gunter"'),
        ('"mogwais"', '"wenks"'),
        ('"mogwai"', '"wenk"'),
        ('"GREMLIN DRIVE"', '"GUNTER DRIVE"'),
        ('"GIZMO DRIVE"', '"GUNTER DRIVE"'),
        ('"Gizmo"', '"Gunter"'),
        ('"Gremlin"', '"Gunter"'),
        (".gremlin", ".gunter"),
        ("buildGremlin", "buildGunter"),
        ("Gremlin", "Gunter"),
        ("Gizmo", "Gunter"),
        ("GREMLIN", "GUNTER"),
        ("GIZMO", "GUNTER"),
        ("gremlins", "gunters"),
        ("gremlin", "gunter"),
        ("gizmos", "gunters"),
        ("gizmo", "gunter"),
        ("mogwais", "wenks"),
        ("mogwai", "wenk"),
    ]:
        text = text.replace(old, new)
    text = text.replace(
        '["gunter", "gunters", "gunter", "gunters", "wenk", "wenks"]',
        '["gunter", "gunters", "penguin", "penguins", "wenk", "wenks"]',
    )
    text = text.replace(
        '(words.contains("gunter") || words.contains("gunter"))',
        '(words.contains("gunter") || words.contains("penguin"))',
    )
    title_old = nl.join([
        "        if kind == .gunter {",
        '            if spec.has("gunter") || spec.has("wenk") { return "GUNTER DRIVE" }',
        '            return "GUNTER DRIVE"',
        "        }",
    ])
    title_new = '        if kind == .gunter { return "GUNTER DRIVE" }'
    if title_old in text:
        text = text.replace(title_old, title_new)
    write(path, text)


def edit_view():
    path = UI / "HoloBlueprintView.swift"
    text = read(path)
    text = text.replace("HoloGremlinDriveCanvas", "HoloGunterDriveCanvas")
    text = text.replace(".gremlin", ".gunter")
    write(path, text)


def edit_docs():
    path = ROOT / "docs" / "JARVIS_HOLOGRAM.md"
    text = read(path)
    marker = "## Gremlin drive scene"
    index = text.find(marker)
    if index < 0:
        raise SystemExit("docs: scene heading missing")
    tail = read(NEW / "docs_tail.md")
    write(path, text[:index] + tail)


def write_new_files():
    write(UI / "HoloGunter.swift", read(NEW / "HoloGunter.swift"))
    write(UI / "HoloGunterDriveView.swift", read(NEW / "HoloGunterDriveView.swift"))
    write(SWIFT_TESTS / "HoloGunterTests.swift", read(NEW / "HoloGunterTests.swift"))
    write(TESTS / "test_jarvis_gunter.py", read(NEW / "test_jarvis_gunter.py"))


def delete_old_files():
    for path in [
        UI / ("Holo" + "Gremlin.swift"),
        UI / ("Holo" + "GremlinDriveView.swift"),
        SWIFT_TESTS / ("Holo" + "GremlinTests.swift"),
        TESTS / ("test_jarvis_" + "gremlin.py"),
        TESTS / ("test_jarvis_" + "gremlin_upgrade.py"),
        TESTS / ("test_jarvis_mini_" + "gremlin.py"),
    ]:
        if path.exists():
            path.unlink()


def scan_leftovers():
    banned = ["gre" + "mlin", "giz" + "mo", "mog" + "wai"]
    skip_dirs = {".git", ".holo_new"}
    skip_files = {".holo_patch_gunter.py", ".github/workflows/holo-gunter-patch.yml"}
    skip_suffix = {
        ".png", ".jpg", ".jpeg", ".gif", ".icns", ".pdf", ".zip", ".gz",
        ".woff", ".woff2", ".ico", ".mp3", ".mp4", ".bin", ".dmg", ".pkg",
    }
    hits = []
    for path in sorted(ROOT.rglob("*")):
        if not path.is_file():
            continue
        rel = path.as_posix()
        if any(part in skip_dirs for part in path.parts):
            continue
        if rel in skip_files or path.suffix.lower() in skip_suffix:
            continue
        try:
            text = path.read_text(encoding="utf-8").lower()
        except (UnicodeDecodeError, OSError):
            continue
        for word in banned:
            if word in text:
                hits.append(rel + ": " + word)
    if hits:
        print("Old names found:")
        for hit in hits:
            print("  " + hit)
        raise SystemExit(1)
    print("No old names left.")


def main():
    edit_buddy()
    edit_hud()
    edit_blueprint()
    edit_engine()
    edit_view()
    edit_docs()
    write_new_files()
    delete_old_files()
    scan_leftovers()
    print("Gunter conversion applied.")


if __name__ == "__main__":
    main()
