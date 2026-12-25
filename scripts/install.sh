#!/bin/sh
# From a fresh clone to a working Freefall.app in one command.
#
#   scripts/install.sh            Python brain in .venv + Freefall.app (release build)
#   scripts/install.sh --debug    faster debug build of the app
#   scripts/install.sh --brain    only the Python brain (no Swift build)
#   scripts/install.sh --open     open Freefall.app when done
#   FREEFALL_SIGNING=adhoc scripts/install.sh
#                                 ad-hoc signature (make app-adhoc)
#
# The app is signed with a stable identity by default, so macOS keeps its
# permissions when you rebuild (public #831; see app/scripts/bundle.sh for
# which identity, and the build output for how to undo it).
#
# Needs macOS 14+ and the Command Line Tools (Swift 6). Python 3.12 or 3.13 is
# used if you have it (or uv). A Mac without one, and that is every new Mac,
# gets the same pinned, checksum-verified Python the DMG ships, in .tools/python
# inside this folder. Installs pinned dependencies only, into .venv inside this
# folder. Writes one small file that tells the app where its brain lives:
# ~/Library/Application Support/Freefall/brain.json.
# Nothing is installed system-wide and no key is asked for here.
set -eu
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

APP_BUILD=1
OPEN=0
for arg in "$@"; do
  case "$arg" in
    --debug) FREEFALL_CONFIG=debug; export FREEFALL_CONFIG ;;
    --brain) APP_BUILD=0 ;;
    --open) OPEN=1 ;;
    -h|--help) sed -n '2,21p' "$0"; exit 0 ;;
    *) echo "unknown option: $arg (see --help)"; exit 2 ;;
  esac
done

step() { printf '\n==> %s\n' "$1"; }
fail() { printf '\nerror: %s\n' "$1" >&2; exit 1; }
START=$(date +%s)

[ "$(uname -s)" = Darwin ] || fail "Freefall runs on macOS only."
MACOS_MAJOR=$(sw_vers -productVersion | cut -d. -f1)
[ "$MACOS_MAJOR" -ge 14 ] || fail "Freefall needs macOS 14 or newer (this Mac has $(sw_vers -productVersion))."
if [ "$APP_BUILD" = 1 ]; then  # before the slow part, so a missing tool says so at once
  command -v swift >/dev/null 2>&1 || fail "Swift is missing. Install the Command Line Tools: xcode-select --install"
  SWIFT_VERSION=$(swift --version 2>/dev/null | sed -n 's/.*Swift version \([0-9]*\)\..*/\1/p' | head -1)
  [ "${SWIFT_VERSION:-0}" -ge 6 ] || fail "Swift 6 or newer is needed (found: $(swift --version 2>&1 | head -1)). Update the Command Line Tools."
fi

# ---------------------------------------------------------------- Python brain
step "Python brain (.venv)"
VENV="$ROOT/.venv"
UV="$(command -v uv || true)"
RUNTIME="$ROOT/.tools/python"
py_ok() { "$1" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)' 2>/dev/null; }
# On-device speech (free, no key) has wheels for 3.12 and 3.13 only.
speech_ok() { "$1" -c 'import sys; sys.exit(0 if (3, 12) <= sys.version_info[:2] < (3, 14) else 1)' 2>/dev/null; }
pick_python() {  # $1: py_ok or speech_ok
  for name in python3.13 python3.12 python3.11 python3; do
    p="$(command -v "$name" || true)"
    if [ -n "$p" ] && "$1" "$p"; then echo "$p"; return 0; fi
  done
  return 1
}
# The runtime's pin lives in one place, RUNTIME in scripts/dmg_brain.py.
pin() { sed -n "s/^    \"$1\": \"\([^\"]*\)\",\$/\1/p" "$ROOT/scripts/dmg_brain.py" | head -1; }
# Unpack that Python into .tools/python. Returns 1 (with the reason) when it cannot.
fetch_python() {
  if [ -x "$RUNTIME/bin/python3" ] && speech_ok "$RUNTIME/bin/python3"; then return 0; fi
  if [ "$(sysctl -n hw.optional.arm64 2>/dev/null || echo 0)" != 1 ]; then
    echo "    no ready-made Python for this Mac: it is built for Apple silicon only" >&2; return 1
  fi
  asset="$(pin asset)"; sha="$(pin sha256)"; release="$(pin release)"
  if [ -z "$asset" ] || [ "${#sha}" -ne 64 ] || [ -z "$release" ]; then
    echo "    cannot read the Python pin in scripts/dmg_brain.py" >&2; return 1
  fi
  echo "    no Python 3.12 or 3.13 here: downloading Python $(pin python) into .tools/python (once)"
  part="$ROOT/.tools/python.part"
  rm -rf "$part"; mkdir -p "$part"
  url="https://github.com/astral-sh/python-build-standalone/releases/download/$release/$(printf '%s' "$asset" | sed 's/+/%2B/g')"
  if ! curl -fsSL --proto =https --proto-redir =https --retry 2 -o "$part/runtime.tar.gz" "$url"; then
    rm -rf "$part"; echo "    the download failed; check your connection" >&2; return 1
  fi
  got="$(shasum -a 256 "$part/runtime.tar.gz" | cut -d' ' -f1)"
  if [ "$got" != "$sha" ]; then
    rm -rf "$part"; fail "the downloaded Python has SHA-256 $got, expected $sha. Deleted it and installed nothing."
  fi
  if ! tar -xzf "$part/runtime.tar.gz" -C "$part" || ! speech_ok "$part/python/bin/python3"; then
    rm -rf "$part"; echo "    the downloaded Python does not run here" >&2; return 1
  fi
  rm -rf "$RUNTIME" && mv "$part/python" "$RUNTIME" && rm -rf "$part"
}
if [ ! -x "$VENV/bin/python" ] || ! py_ok "$VENV/bin/python"; then
  rm -rf "$VENV"
  if [ -n "$UV" ]; then
    # 3.12 or 3.13 if it is here or uv can fetch it, else anything new enough.
    "$UV" venv --quiet --python ">=3.12,<3.14" "$VENV" 2>/dev/null \
      || "$UV" venv --quiet --python ">=3.11" "$VENV"
  else
    if ! PY="$(pick_python speech_ok)"; then
      if fetch_python; then PY="$RUNTIME/bin/python3"
      elif ! PY="$(pick_python py_ok)"; then
        fail "Python 3.11 or newer is missing. Install uv (https://docs.astral.sh/uv/) or Python from python.org, then run this again."
      fi
    fi
    "$PY" -m venv "$VENV"
  fi
fi
echo "    $("$VENV/bin/python" --version) at $VENV"
# On-device speech (the local-stt extra, pinned in pyproject.toml) is installed
# here when this Python has its wheels (3.12 or 3.13). Nothing installs Python
# packages later: Settings > Voice only downloads the model files.
TARGET="$ROOT"
if speech_ok "$VENV/bin/python"; then
  TARGET="$ROOT[local-stt]"
else
  echo "    note: on-device speech needs Python 3.12 or 3.13, so voice will need a provider here"
fi
echo "    installing the pinned dependencies (the first time takes a few minutes)"
if [ -n "$UV" ]; then
  "$UV" pip install --quiet --python "$VENV/bin/python" -e "$TARGET"
else
  "$VENV/bin/python" -m pip install --quiet --disable-pip-version-check -e "$TARGET"
fi
"$VENV/bin/python" -m freefall.cli --version >/dev/null || fail "the brain did not import; see the pip output above"
echo "    brain installed (pinned dependencies)"

# Tell the app where its brain is. Paths only, never keys.
SUPPORT="$HOME/Library/Application Support/Freefall"
mkdir -p "$SUPPORT"
"$VENV/bin/python" -c 'import json, sys; json.dump({"python": sys.argv[1], "root": sys.argv[2]}, open(sys.argv[3], "w"), indent=2)' \
  "$VENV/bin/python" "$ROOT" "$SUPPORT/brain.json"
echo "    recorded in $SUPPORT/brain.json"

# ---------------------------------------------------------------- Swift app
if [ "$APP_BUILD" = 1 ]; then
  step "Freefall.app (Swift)"
  # A source build keeps its permissions across rebuilds unless told otherwise.
  FREEFALL_SIGNING="${FREEFALL_SIGNING:-stable}" "$ROOT/app/scripts/bundle.sh"
fi

# ---------------------------------------------------------------- done
END=$(date +%s)
step "Ready in $((END - START)) s"
if [ "$APP_BUILD" = 1 ]; then
  echo "    open app/build/Freefall.app     the app starts its brain by itself"
fi
echo "    make doctor                     check permissions and keys, with fixes in plain words"
echo "    make brain                      run the brain by hand (for the CLI or another client)"
if [ "$OPEN" = 1 ] && [ "$APP_BUILD" = 1 ]; then
  open "$ROOT/app/build/Freefall.app"
fi
