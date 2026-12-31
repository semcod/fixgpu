"""Vendor-neutral metadata from Linux DRM sysfs.

Reads no serials, UUIDs, command lines or process data.
"""

import os
import pathlib

from .pci import pci_address

SYSFS_ROOT = pathlib.Path("/sys/class/drm")
RENDER_ROOT = pathlib.Path("/dev/dri")
TEXT = ("vendor", "device")
NUMBERS = ("mem_info_vram_total", "mem_info_vram_used", "gpu_busy_percent")


def _read(path, convert):
    try:
        return convert(path.read_text().strip())
    except (OSError, ValueError):
        return None


def _address(device):
    try:
        return pci_address(device.resolve().name)
    except (OSError, RuntimeError):
        return None


def sysfs(root=None):
    """List DRM cards; attributes a driver does not expose are None."""
    cards = []
    for path in sorted((root or SYSFS_ROOT).glob("card[0-9]*")):
        if not path.name[4:].isdigit():  # connectors such as card1-HDMI-A-1
            continue
        device = path / "device"
        row = {"card": path.name, "pci_address": _address(device)}
        row.update({name: _read(device / name, str) for name in TEXT})
        row.update({name: _read(device / name, int) for name in NUMBERS})
        if row["vendor"]:
            cards.append(row)
    return {
        "status": "OBSERVED" if cards else "UNKNOWN_NO_VISIBLE_DRM",
        "devices": cards,
    }


def render_access(root=None):
    """Report the current user's access to render nodes without opening them."""
    try:
        nodes = sorted((root or RENDER_ROOT).glob("renderD*"))
        permitted = sum(os.access(node, os.R_OK | os.W_OK) for node in nodes)
    except OSError:
        return {
            "status": "UNKNOWN_READ_FAILED",
            "visible": None,
            "read_write_permitted": None,
        }
    return {
        "visible": len(nodes),
        "read_write_permitted": permitted,
        "status": "OBSERVED" if nodes else "UNKNOWN_NO_VISIBLE_RENDER_NODE",
    }
