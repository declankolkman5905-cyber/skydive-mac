"""scripts/install.sh on a Mac without Python 3.12 or 3.13, which is every new Mac.

Runs the real script in a copy of the repo's `scripts` folder with stand-ins
for macOS, curl and Python. No network, and nothing outside tmp_path."""

import hashlib
import importlib.util
import io
import os
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
TOOLS = "sh sed head cut tar shasum rm mkdir mv cp dirname date cat gzip touch chmod env perl".split()

if sys.platform == "win32" or not all(shutil.which(t) for t in TOOLS):
    pytest.skip("needs a POSIX shell and its tools", allow_module_level=True)

spec = importlib.util.spec_from_file_location("dmg_brain_for_install", ROOT / "scripts" / "dmg_brain.py")
dmg_brain = importlib.util.module_from_spec(spec)
spec.loader.exec_module(dmg_brain)

# Answers as Python %s: any -c check passes when the version it stands for is
# new enough, `-m venv DIR` copies itself, and pip's arguments are written down.
FAKE_PYTHON = """#!/bin/sh
case "$1" in
  --version) echo "Python {version}"; exit 0 ;;
  -c) case "$2" in
        *"(3, 12) <="*) exit {speech} ;;
        *"(3, 11)"*) exit {enough} ;;
        *) printf '%s\\n' "$3" > "$5"; exit 0 ;;
      esac ;;
esac
if [ "$1 $2" = "-m venv" ]; then mkdir -p "$3/bin"; cp "$0" "$3/bin/python"; fi
if [ "$1 $2" = "-m pip" ]; then printf '%s\\n' "$*" >> "$LOG/pip"; fi
exit 0
"""


def fake_python(version: str) -> str:
    minor = int(version.split(".")[1])
    return FAKE_PYTHON.format(version=version, speech=int(minor not in (12, 13)), enough=int(minor < 11))


class Mac:
    def __init__(self, tmp: Path, arm: bool = True, pythons: dict[str, str] | None = None):
        self.root, self.bin, self.log, self.home = (tmp / n for n in ("repo", "bin", "log", "home"))
        for folder in (self.root / "scripts", self.bin, self.log, self.home):
            folder.mkdir(parents=True)
        for tool in TOOLS:
            (self.bin / tool).symlink_to(shutil.which(tool))
        shutil.copy(ROOT / "scripts" / "install.sh", self.root / "scripts" / "install.sh")
        self.tarball = tmp / "runtime.tar.gz"
        with tarfile.open(self.tarball, "w:gz") as tar:
            data = fake_python("3.13.18").encode()
            info = tarfile.TarInfo("python/bin/python3")
            info.size, info.mode = len(data), 0o755
            tar.addfile(info, io.BytesIO(data))
        self.pin(hashlib.sha256(self.tarball.read_bytes()).hexdigest())
        self.command("uname", "echo Darwin")
        self.command("sw_vers", "echo 15.1")
        self.command("sysctl", f"echo {int(arm)}")
        self.command(
            "curl",
            'printf "%s\\n" "$*" >> "$LOG/curl"; while [ "$1" != -o ]; do shift; done; cp "$TARBALL" "$2"',
        )
        for name, version in (pythons or {"python3": "3.9.6"}).items():
            self.command(name, fake_python(version).split("\n", 1)[1])

    def pin(self, sha: str) -> None:
        text = (ROOT / "scripts" / "dmg_brain.py").read_text(encoding="utf-8")
        assert text.count(dmg_brain.RUNTIME["sha256"]) == 1
        text = text.replace(dmg_brain.RUNTIME["sha256"], sha)
        (self.root / "scripts" / "dmg_brain.py").write_text(text, encoding="utf-8")

    def command(self, name: str, body: str) -> None:
        path = self.bin / name
        path.write_text("#!/bin/sh\n" + body + "\n", encoding="utf-8")
        path.chmod(0o755)

    def install(self) -> subprocess.CompletedProcess:
        env = {"PATH": str(self.bin), "HOME": str(self.home), "LOG": str(self.log), "TARBALL": str(self.tarball)}
        script = str(self.root / "scripts" / "install.sh")
        return subprocess.run(
            [str(self.bin / "sh"), script, "--brain"], env=env, capture_output=True, text=True, timeout=60
        )

    def lines(self, name: str) -> list[str]:
        path = self.log / name
        return path.read_text(encoding="utf-8").splitlines() if path.exists() else []


def test_a_new_mac_gets_the_pinned_python_once_with_on_device_speech(tmp_path):
    mac = Mac(tmp_path)
    first = mac.install()
    assert first.returncode == 0, first.stderr
    assert "Python 3.13.18 at " in first.stdout
    assert (mac.root / ".tools/python/bin/python3").exists() and not (mac.root / ".tools/python.part").exists()
    [download] = mac.lines("curl")
    assert download.endswith(dmg_brain.RUNTIME_URL)  # the pin is read from dmg_brain.py, not copied
    assert "--proto =https --proto-redir =https" in download
    assert mac.lines("pip")[-1].endswith("[local-stt]")
    assert (mac.home / "Library/Application Support/Freefall/brain.json").exists()

    shutil.rmtree(mac.root / ".venv")  # make clean, then make app
    again = mac.install()
    assert again.returncode == 0, again.stderr
    assert len(mac.lines("curl")) == 1


def test_a_wrong_checksum_installs_nothing(tmp_path):
    mac = Mac(tmp_path)
    mac.pin("0" * 64)
    out = mac.install()
    assert out.returncode == 1
    assert "expected " + "0" * 64 in out.stderr and "installed nothing" in out.stderr
    assert not (mac.root / ".tools/python").exists() and not (mac.root / ".tools/python.part").exists()
    assert not (mac.root / ".venv").exists() and mac.lines("pip") == []


def test_a_mac_that_has_python_downloads_nothing(tmp_path):
    mac = Mac(tmp_path, pythons={"python3": "3.9.6", "python3.12": "3.12.4"})
    out = mac.install()
    assert out.returncode == 0, out.stderr
    assert "Python 3.12.4 at " in out.stdout and mac.lines("curl") == []


def test_python_3_14_alone_gets_the_pinned_one_so_free_speech_works(tmp_path):
    mac = Mac(tmp_path, pythons={"python3": "3.14.1"})
    out = mac.install()
    assert out.returncode == 0, out.stderr
    assert "Python 3.13.18 at " in out.stdout and mac.lines("pip")[-1].endswith("[local-stt]")


def test_offline_with_python_3_14_still_installs_and_says_what_is_missing(tmp_path):
    mac = Mac(tmp_path, pythons={"python3": "3.14.1"})
    mac.command("curl", "exit 6")
    out = mac.install()
    assert out.returncode == 0, out.stderr
    assert "Python 3.14.1 at " in out.stdout and "on-device speech needs Python 3.12 or 3.13" in out.stdout
    assert not mac.lines("pip")[-1].endswith("[local-stt]")


def test_an_intel_mac_is_told_what_to_install(tmp_path):
    mac = Mac(tmp_path, arm=False)
    out = mac.install()
    assert out.returncode == 1 and mac.lines("curl") == []
    assert "Apple silicon only" in out.stderr and "Python 3.11 or newer is missing" in out.stderr


def test_the_script_can_be_run_directly():
    assert os.access(ROOT / "scripts" / "install.sh", os.X_OK)
    assert os.access(ROOT / "app" / "scripts" / "bundle.sh", os.X_OK)
