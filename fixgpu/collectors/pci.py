"""PCI address normalization shared by the collectors."""

import re
from typing import Optional

_PCI = re.compile(r"([0-9a-fA-F]{4,8}):([0-9a-fA-F]{2}):([0-9a-fA-F]{2})\.([0-7])")


def pci_address(value: str) -> Optional[str]:
    """Return the sysfs form, such as ``0000:01:00.0``, or None.

    nvidia-smi prints an 8-digit domain and sysfs a 4-digit one.
    """
    match = _PCI.fullmatch(value.strip())
    if not match:
        return None
    domain, bus, device, function = match.groups()
    return f"{int(domain, 16):04x}:{bus}:{device}.{function}".lower()
