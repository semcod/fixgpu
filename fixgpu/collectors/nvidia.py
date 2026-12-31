"""NVIDIA metrics from nvidia-smi."""

import csv
import shutil
import subprocess

from .pci import pci_address

FIELDS = (
    "index",
    "pci.bus_id",
    "name",
    "driver_version",
    "memory.total",
    "memory.used",
    "utilization.gpu",
    "utilization.memory",
    "temperature.gpu",
    "power.draw",
)
TEXT = {"index", "name", "driver_version"}
TIMEOUT_SECONDS = 5


def _convert(key, value):
    value = value.strip()
    if key == "pci.bus_id":
        return pci_address(value)
    if key in TEXT:
        return value[:150]
    try:
        return float(value)
    except ValueError:
        return None


def parse_rows(text):
    """Parse nvidia-smi CSV output; unsupported numbers become None."""
    rows = []
    for row in csv.reader(text.splitlines(), skipinitialspace=True):
        if len(row) != len(FIELDS):
            raise ValueError("column count")
        rows.append({key: _convert(key, value) for key, value in zip(FIELDS, row)})
    return rows


def nvidia():
    """Query nvidia-smi once; failures are reported in ``status``."""
    executable = shutil.which("nvidia-smi")
    if not executable:
        return {"status": "UNKNOWN_TOOL_UNAVAILABLE", "devices": []}
    command = [
        executable,
        "--query-gpu=" + ",".join(FIELDS),
        "--format=csv,noheader,nounits",
    ]
    try:
        result = subprocess.run(
            command,
            capture_output=True,
            encoding="utf-8",
            errors="replace",
            timeout=TIMEOUT_SECONDS,
            check=False,
        )
        if result.returncode:
            return {
                "status": "UNKNOWN_TOOL_FAILED",
                "devices": [],
                "exit_code": result.returncode,
            }
        rows = parse_rows(result.stdout)
    except (OSError, ValueError, subprocess.TimeoutExpired):
        return {"status": "UNKNOWN_READ_FAILED", "devices": []}
    return {"status": "OBSERVED" if rows else "UNKNOWN_EMPTY", "devices": rows}
