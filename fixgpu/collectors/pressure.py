"""CPU pressure stall information."""

import pathlib

PSI_CPU = pathlib.Path("/proc/pressure/cpu")


def cpu_psi(path=None):
    """Return the ``some avg10`` percentage, or None when unavailable."""
    try:
        line = (path or PSI_CPU).read_text().splitlines()[0]
        return float(dict(item.split("=") for item in line.split()[1:])["avg10"])
    except (OSError, ValueError, KeyError, IndexError):
        return None
