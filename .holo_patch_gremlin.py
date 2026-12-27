from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
UI = ROOT / "app/Sources/FreefallClient/UI"


def patch(path, old, new):
    text = path.read_text(encoding="utf-8")
    count = text.count(old)
    if count != 1:
        print(f"PATCH FAIL {path.name}: found {count} for {old[:70]!r}")
        sys.exit(1)
    path.write_text(text.replace(old, new, 1), encoding="utf-8")
    print(f"patched {path.name}")


bp = UI / "HoloBlueprint.swift"
patch(
    bp,
    "    case desk, shelf, chair, cabinet, bed, room, suit, robot, drone, lamp, box, stand, folder, file, window, generic",
    "    case desk, shelf, chair, cabinet, bed, room, suit, robot, drone, lamp, box, stand, folder, file, window, gremlin, generic",
)
patch(
    bp,
    '        case .window: return "WINDOW"\n        case .generic: return "CONCEPT OBJECT"',
    '        case .window: return "WINDOW"\n        case .gremlin: return "GREMLIN DRIVE"\n        case .generic: return "CONCEPT OBJECT"',
)
patch(
    bp,
    '        "saving", "visualize", "visualizing", "visualise", "visualising", "display", "displaying",',
    '        "saving", "drive", "driving", "drives", "race", "racing", "speed", "speeding", "escape", "escaping",\n        "visualize", "visualizing", "visualise", "visualising", "display", "displaying",',
)
patch(
    bp,
    '"chart", "diagram", "map", "something", "thing",',
    '"chart", "diagram", "map", "gremlin", "gremlins", "gizmo", "mogwai", "store", "department", "aisle", "aisles",\n        "something", "thing",',
)
patch(
    bp,
    '        if lower.contains("hologram") { return true }',
    '        if lower.contains("hologram") { return true }\n        if lower.contains("gremlin") || lower.contains("gizmo") { return true }',
)

eng = UI / "HoloEngine.swift"
suit = 'if !words.isDisjoint(with: ["suit", "armor", "armour", "helmet", "gauntlet", "costume", "exosuit"]) || (words.contains("iron") && words.contains("man")) { return .suit }'
patch(
    eng,
    suit,
    'if !words.isDisjoint(with: ["gremlin", "gremlins", "gizmo", "mogwai"]) { return .gremlin }\n'
    '        if (words.contains("drive") || words.contains("driving") || words.contains("drives")) && (words.contains("store") || words.contains("department") || words.contains("aisle")) { return .gremlin }\n'
    '        ' + suit,
)
patch(
    eng,
    '        case .window: return (90, 4, 56)\n        case .generic: return (80, 50, 80)',
    '        case .window: return (90, 4, 56)\n        case .gremlin: return (140, 72, 58)\n        case .generic: return (80, 50, 80)',
)
patch(
    eng,
    '.box, .generic: buildBox(spec, &draft, &features)',
    '.gremlin: buildGremlin(spec, &draft, &features)\n        case .box, .generic: buildBox(spec, &draft, &features)',
)
patch(
    eng,
    '        if kind == .folder { return spec.has("new") ? "NEW FOLDER" : "FOLDER" }',
    '        if kind == .gremlin {\n            if spec.has("gizmo") || spec.has("mogwai") { return "GIZMO DRIVE" }\n            return "GREMLIN DRIVE"\n        }\n        if kind == .folder { return spec.has("new") ? "NEW FOLDER" : "FOLDER" }',
)
patch(
    eng,
    '        case .folder: preferred = ["Tab", "Front", "Label", "Papers"]',
    '        case .gremlin: preferred = ["Car", "Gizmo", "Wheels", "Shelves"]\n        case .folder: preferred = ["Tab", "Front", "Label", "Papers"]',
)

view = UI / "HoloBlueprintView.swift"
stage = "HoloStageCanvas(blueprint: blueprint, frame: frame, reduceMotion: reduceMotion)"
patch(
    view,
    stage,
    "if blueprint.kind == .gremlin {\n                    HoloGremlinDriveCanvas(blueprint: blueprint, frame: frame, reduceMotion: reduceMotion)\n                } else {\n                    " + stage + "\n                }",
)

for t in ["tests/test_jarvis_hologram.py", "tests/test_jarvis_hologram_activity.py", "tests/test_jarvis_gremlin.py"]:
    r = subprocess.run([sys.executable, t, "-v"])
    if r.returncode != 0:
        sys.exit(1)

swift_files = [
    "app/Sources/FreefallClient/UI/HoloBlueprint.swift",
    "app/Sources/FreefallClient/UI/HoloEngine.swift",
    "app/Sources/FreefallClient/UI/HoloEngineActions.swift",
    "app/Sources/FreefallClient/UI/HoloGremlin.swift",
    "app/Sources/FreefallClient/UI/HoloBlueprintView.swift",
    "app/Sources/FreefallClient/UI/HoloGremlinDriveView.swift",
    "app/Sources/FreefallClient/UI/HoloController.swift",
    "app/Sources/FreefallClient/UI/HoloHud.swift",
    "app/Sources/FreefallClient/UI/HoloTimeline.swift",
    "app/Tests/FreefallClientTests/HoloActivityTests.swift",
    "app/Tests/FreefallClientTests/HoloGremlinTests.swift",
    "app/Sources/FreefallClient/ClientSession.swift",
]
parse = subprocess.run(["swiftc", "-parse"] + swift_files)
if parse.returncode != 0:
    print("SWIFT PARSE FAILED")
    sys.exit(1)
print("swiftc -parse OK")

subprocess.run(["git", "rm", "-q", ".holo_patch_gremlin.py", ".github/workflows/holo-gremlin-patch.yml"], check=True)
subprocess.run(["git", "add", "-A"], check=True)
subprocess.run(["git", "commit", "-m", "Wire gremlin drive hologram into engine and view"], check=True)
subprocess.run(["git", "push", "origin", "HEAD:feat/freecode-jarvis-extras"], check=True)
