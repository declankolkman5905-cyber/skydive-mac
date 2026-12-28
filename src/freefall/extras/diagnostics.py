"""Local system diagnostics (CPU load, memory, disk, battery, uptime).

Uses Python's standard library plus read-only OS status files/commands when
available. Never modifies system state or sends telemetry anywhere.
"""

from __future__ import annotations

import os
import platform
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Snapshot:
    platform_name: str
    python_version: str
    cpu_count: int
    load_1m: float | None
    load_5m: float | None
    load_15m: float | None
    disk_total_gb: float
    disk_free_gb: float
    disk_free_percent: float
    memory_total_gb: float | None = None
    memory_free_percent: float | None = None
    battery_percent: int | None = None
    charging: bool | None = None

    def as_dict(self) -> dict[str, object]:
        return {
            "platform": self.platform_name,
            "python": self.python_version,
            "cpu_count": self.cpu_count,
            "load": [self.load_1m, self.load_5m, self.load_15m],
            "disk_total_gb": round(self.disk_total_gb, 2),
            "disk_free_gb": round(self.disk_free_gb, 2),
            "disk_free_percent": round(self.disk_free_percent, 1),
            "memory_total_gb": round(self.memory_total_gb, 2) if self.memory_total_gb is not None else None,
            "memory_free_percent": round(self.memory_free_percent, 1) if self.memory_free_percent is not None else None,
            "battery_percent": self.battery_percent,
            "charging": self.charging,
        }


@dataclass(frozen=True)
class HealthReport:
    status: str  # healthy | warn | critical
    alerts: tuple[str, ...]
    summary: str
    snapshot: Snapshot

    def as_dict(self) -> dict[str, object]:
        return {
            "status": self.status,
            "alerts": list(self.alerts),
            "summary": self.summary,
            "snapshot": self.snapshot.as_dict(),
        }


def _linux_memory() -> tuple[float | None, float | None]:
    meminfo = Path("/proc/meminfo")
    if not meminfo.is_file():
        return None, None
    values: dict[str, int] = {}
    for line in meminfo.read_text(encoding="utf-8", errors="ignore").splitlines():
        parts = line.split()
        if len(parts) >= 2 and parts[0].endswith(":"):
            try:
                values[parts[0][:-1]] = int(parts[1])
            except ValueError:
                continue
    total_kb = values.get("MemTotal")
    avail_kb = values.get("MemAvailable", values.get("MemFree"))
    if not total_kb or avail_kb is None:
        return None, None
    return total_kb / (1024 * 1024), (avail_kb / total_kb) * 100.0


def _darwin_memory() -> tuple[float | None, float | None]:
    try:
        total_raw = subprocess.check_output(["sysctl", "-n", "hw.memsize"], text=True, timeout=2).strip()
        total_bytes = int(total_raw)
    except (OSError, ValueError, subprocess.SubprocessError):
        return None, None
    total_gb = total_bytes / (1024**3)
    try:
        vm = subprocess.check_output(["vm_stat"], text=True, timeout=2)
    except (OSError, subprocess.SubprocessError):
        return total_gb, None
    page_size = 4096
    free_pages = 0
    for line in vm.splitlines():
        if "page size of" in line:
            for token in line.split():
                if token.isdigit():
                    page_size = int(token)
                    break
        elif line.startswith(("Pages free:", "Pages inactive:", "Pages speculative:")):
            digits = "".join(ch for ch in line if ch.isdigit())
            if digits:
                free_pages += int(digits)
    free_bytes = free_pages * page_size
    pct = max(0.0, min(100.0, (free_bytes / total_bytes) * 100.0)) if total_bytes > 0 else None
    return total_gb, pct


def _darwin_battery() -> tuple[int | None, bool | None]:
    if sys.platform != "darwin":
        return None, None
    try:
        out = subprocess.check_output(["pmset", "-g", "batt"], text=True, timeout=2)
    except (OSError, subprocess.SubprocessError):
        return None, None
    pct: int | None = None
    charging: bool | None = None
    for token in out.replace(";", " ").split():
        if token.endswith("%") and token[:-1].isdigit():
            pct = int(token[:-1])
            break
    lower = out.casefold()
    if "charging" in lower and "discharging" not in lower:
        charging = True
    elif "discharging" in lower:
        charging = False
    elif "charged" in lower:
        charging = True
    return pct, charging


def collect(path: str | Path | None = None) -> Snapshot:
    target = Path(path) if path is not None else Path.home()
    if path is not None and not target.exists():
        raise ValueError(f"Path does not exist: {target}")
    usage = shutil.disk_usage(target)
    gb = 1024**3
    disk_total = usage.total / gb
    disk_free = usage.free / gb
    disk_pct = (usage.free / usage.total * 100.0) if usage.total > 0 else 0.0
    try:
        load_1m, load_5m, load_15m = os.getloadavg()
    except (AttributeError, OSError):
        load_1m = load_5m = load_15m = None
    if sys.platform == "darwin":
        mem_total, mem_free_pct = _darwin_memory()
    elif sys.platform.startswith("linux"):
        mem_total, mem_free_pct = _linux_memory()
    else:
        mem_total = mem_free_pct = None
    batt_pct, charging = _darwin_battery()
    return Snapshot(
        platform_name=platform.platform(),
        python_version=platform.python_version(),
        cpu_count=max(1, os.cpu_count() or 1),
        load_1m=load_1m,
        load_5m=load_5m,
        load_15m=load_15m,
        disk_total_gb=disk_total,
        disk_free_gb=disk_free,
        disk_free_percent=disk_pct,
        memory_total_gb=mem_total,
        memory_free_percent=mem_free_pct,
        battery_percent=batt_pct,
        charging=charging,
    )


def evaluate(snapshot: Snapshot) -> HealthReport:
    alerts: list[str] = []
    level = "healthy"

    def bump(new_level: str) -> None:
        nonlocal level
        order = {"healthy": 0, "warn": 1, "critical": 2}
        if order[new_level] > order[level]:
            level = new_level

    if snapshot.disk_free_percent < 5.0:
        alerts.append(f"Disk critically low ({snapshot.disk_free_gb:.1f} GB free, {snapshot.disk_free_percent:.1f}%).")
        bump("critical")
    elif snapshot.disk_free_percent < 12.0:
        alerts.append(f"Disk running low ({snapshot.disk_free_gb:.1f} GB free, {snapshot.disk_free_percent:.1f}%).")
        bump("warn")

    if snapshot.memory_free_percent is not None:
        if snapshot.memory_free_percent < 8.0:
            alerts.append(f"Memory critically low ({snapshot.memory_free_percent:.1f}% available).")
            bump("critical")
        elif snapshot.memory_free_percent < 15.0:
            alerts.append(f"Memory running low ({snapshot.memory_free_percent:.1f}% available).")
            bump("warn")

    if snapshot.load_1m is not None:
        ratio = snapshot.load_1m / snapshot.cpu_count
        if ratio >= 2.0:
            alerts.append(f"CPU load very high ({snapshot.load_1m:.2f} across {snapshot.cpu_count} cores).")
            bump("critical")
        elif ratio >= 1.25:
            alerts.append(f"CPU load elevated ({snapshot.load_1m:.2f} across {snapshot.cpu_count} cores).")
            bump("warn")

    if snapshot.battery_percent is not None and snapshot.charging is False:
        if snapshot.battery_percent <= 10:
            alerts.append(f"Battery critically low ({snapshot.battery_percent}%).")
            bump("critical")
        elif snapshot.battery_percent <= 20:
            alerts.append(f"Battery low ({snapshot.battery_percent}%).")
            bump("warn")

    if alerts:
        summary = " ".join(alerts)
    else:
        parts = [f"Disk {snapshot.disk_free_gb:.1f} GB free ({snapshot.disk_free_percent:.0f}%)"]
        if snapshot.memory_free_percent is not None:
            parts.append(f"RAM {snapshot.memory_free_percent:.0f}% free")
        if snapshot.load_1m is not None:
            parts.append(f"load {snapshot.load_1m:.2f}")
        if snapshot.battery_percent is not None:
            parts.append(f"battery {snapshot.battery_percent}%")
        summary = "All systems nominal: " + ", ".join(parts) + "."

    return HealthReport(status=level, alerts=tuple(alerts), summary=summary, snapshot=snapshot)
