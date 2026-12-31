"""Read-only API for consumers; no driver changes or workload scheduling."""

import datetime
import json
import math
import shutil
from importlib import resources
from typing import Optional

from .collectors.drm import render_access, sysfs
from .collectors.nvidia import nvidia
from .collectors.pressure import cpu_psi
from .documents import Device, Finding, Review, Snapshot

__all__ = [
    "SCHEMAS",
    "load_schema",
    "memory_fraction",
    "number",
    "observation",
    "render_access",
    "review",
    "tool_presence",
]

SCHEMAS = ("snapshot", "review", "observation")
BACKEND_TOOLS = (
    "nvidia-smi",
    "rocminfo",
    "rocm-smi",
    "amd-smi",
    "vulkaninfo",
    "vainfo",
    "clinfo",
)
MIB = 1024 * 1024
HIGH_VRAM_FRACTION = 0.9
HIGH_BUSY_PERCENT = 90


def number(value):
    """Return a finite, non-negative number, or None."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return value if math.isfinite(value) and value >= 0 else None


def memory_fraction(used, total) -> Optional[float]:
    used, total = number(used), number(total)
    return used / total if used is not None and total and used <= total else None


def tool_presence(names=BACKEND_TOOLS):
    return {
        name: "PRESENT_NOT_VALIDATED" if shutil.which(name) else "NOT_FOUND_ON_PATH"
        for name in names
    }


def load_schema(name: str) -> dict:
    """Return the JSON Schema of a report document; see ``SCHEMAS``."""
    if name not in SCHEMAS:
        raise ValueError(f"unknown schema: {name}")
    path = resources.files("fixgpu") / "schemas" / f"{name}.json"
    return json.loads(path.read_text(encoding="utf-8"))


def _mib_to_bytes(value) -> Optional[int]:
    value = number(value)
    return None if value is None else int(value * MIB)


def _nvidia_device(row) -> Device:
    return {
        "source": "nvidia-smi",
        "local_id": row["index"],
        "pci_address": row["pci.bus_id"],
        "model": row["name"],
        "driver": row["driver_version"],
        "vram_total_bytes": _mib_to_bytes(row["memory.total"]),
        "vram_used_bytes": _mib_to_bytes(row["memory.used"]),
        "busy_percent": number(row["utilization.gpu"]),
        "temperature_c": number(row["temperature.gpu"]),
        "power_w": number(row["power.draw"]),
    }


def _drm_device(row) -> Device:
    return {
        "source": "linux-drm",
        "local_id": row["card"],
        "pci_address": row["pci_address"],
        "vendor": row["vendor"],
        "device": row["device"],
        "vram_total_bytes": number(row["mem_info_vram_total"]),
        "vram_used_bytes": number(row["mem_info_vram_used"]),
        "busy_percent": number(row["gpu_busy_percent"]),
        "temperature_c": None,
        "power_w": None,
    }


def observation() -> Snapshot:
    """Take one snapshot of all sources."""
    nvidia_result, drm_result = nvidia(), sysfs()
    devices = [_nvidia_device(row) for row in nvidia_result["devices"]]
    devices += [_drm_device(row) for row in drm_result["devices"]]
    return {
        "schema": "fixgpu.snapshot/v1-draft",
        "observed_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "status": "OBSERVATION_ONLY",
        "source_status": {
            "nvidia": nvidia_result["status"],
            "drm": drm_result["status"],
        },
        "devices": devices,
        "device_rows_may_overlap": True,
        "backend_tools": tool_presence(),
        "render_access": render_access(),
        "cpu_psi_some_avg10": cpu_psi(),
        "authority": False,
        "production_gate": "HOLD",
    }


def _signal(code, device) -> Finding:
    return {
        "code": code,
        "source": device["source"],
        "local_id": device["local_id"],
        "classification": "SIGNAL_NOT_CAUSE",
    }


def review(snapshot: Snapshot) -> Review:
    """List signals worth a look; they do not identify a cause."""
    findings = []
    for device in snapshot["devices"]:
        fraction = memory_fraction(
            device["vram_used_bytes"], device["vram_total_bytes"]
        )
        if fraction is not None and fraction >= HIGH_VRAM_FRACTION:
            findings.append(_signal("HIGH_VRAM_OCCUPANCY", device))
        busy = device["busy_percent"]
        if busy is not None and HIGH_BUSY_PERCENT <= busy <= 100:
            findings.append(_signal("GPU_BUSY", device))
    if not snapshot["devices"]:
        findings.append({"code": "NO_GPU_OBSERVATION", "classification": "UNKNOWN"})
    return {
        "schema": "fixgpu.review/v1-draft",
        "findings": findings,
        "no_automatic_action": True,
        "qualification": "NOT_RUN",
        "authority": False,
    }
