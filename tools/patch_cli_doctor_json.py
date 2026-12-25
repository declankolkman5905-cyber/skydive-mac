"""One-shot patch: wire doctor_json into cli.py."""

from pathlib import Path

path = Path("src/freefall/cli.py")
source = path.read_text(encoding="utf-8")

anchor = "from .platforms import THIS_COMPUTER\n"
assert anchor in source and "from .doctor_json import cmd_doctor_json" not in source
source = source.replace(anchor, anchor + "from .doctor_json import cmd_doctor_json\n", 1)

old = "def cmd_doctor(args) -> int:\n    cfg = _config_from_args(args)\n"
new = (
    "def cmd_doctor(args) -> int:\n   "
    " if getattr(args, \"json\", False):\n"
    "        return cmd_doctor_json(args)\n"
    "    cfg = _config_from_args(args)\n"
)
assert old in source
source = source.replace(old, new, 1)

old = '    d.add_argument("--stt-language", metavar="CODE", help=STT_LANGUAGE_HELP)\n    d.set_defaults(func=cmd_doctor)\n'
new = (
    '    d.add_argument("--stt-language", metavar="CODE", help=STT_LANGUAGE_HELP)\n'
    '    d.add_argument("--json", action="store_true", help="print one JSON report for scripts; exit 1 when a fix is needed")\n'
    "    d.set_defaults(func=cmd_doctor)\n"
)
assert old in source
source = source.replace(old, new, 1)
path.write_text(source, encoding="utf-8")
print("cli.py patched")
