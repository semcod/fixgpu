import subprocess

import pytest
from conftest import NVIDIA_ROW

from fixgpu.collectors import drm, nvidia, pressure
from fixgpu.collectors.pci import pci_address


@pytest.fixture
def smi(monkeypatch):
    """Install a fake nvidia-smi with the given result or exception."""

    def install(stdout="", returncode=0, error=None):
        def run(command, **options):
            assert options["timeout"] == nvidia.TIMEOUT_SECONDS
            if error:
                raise error
            return subprocess.CompletedProcess(command, returncode, stdout, "")

        monkeypatch.setattr(nvidia.shutil, "which", lambda name: "/bin/" + name)
        monkeypatch.setattr(nvidia.subprocess, "run", run)

    return install


def test_parse_rows():
    row = nvidia.parse_rows(NVIDIA_ROW)[0]
    assert row["index"] == "0"
    assert row["pci.bus_id"] == "0000:01:00.0"
    assert row["memory.used"] == 1024
    assert row["power.draw"] is None


def test_parse_rows_rejects_wrong_column_count():
    with pytest.raises(ValueError):
        nvidia.parse_rows("0,wrong")


def test_nvidia_observed(smi):
    smi(NVIDIA_ROW)
    assert nvidia.nvidia()["status"] == "OBSERVED"


def test_nvidia_absent(monkeypatch):
    monkeypatch.setattr(nvidia.shutil, "which", lambda name: None)
    expected = {"status": "UNKNOWN_TOOL_UNAVAILABLE", "devices": []}
    assert nvidia.nvidia() == expected


@pytest.mark.parametrize(
    "result, status",
    [
        ({"returncode": 9}, "UNKNOWN_TOOL_FAILED"),
        ({"stdout": ""}, "UNKNOWN_EMPTY"),
        ({"stdout": "0,wrong"}, "UNKNOWN_READ_FAILED"),
        ({"error": subprocess.TimeoutExpired("smi", 5)}, "UNKNOWN_READ_FAILED"),
        ({"error": PermissionError()}, "UNKNOWN_READ_FAILED"),
    ],
)
def test_nvidia_failures(smi, result, status):
    smi(**result)
    observed = nvidia.nvidia()
    assert observed["status"] == status
    assert observed["devices"] == []


@pytest.mark.parametrize(
    "value, expected",
    [
        ("00000000:0A:00.0", "0000:0a:00.0"),
        ("0000:0a:00.0", "0000:0a:00.0"),
        ("", None),
        ("[N/A]", None),
        ("simple-framebuffer", None),
    ],
)
def test_pci_address(value, expected):
    assert pci_address(value) == expected


def test_sysfs(drm_root):
    result = drm.sysfs(drm_root)
    assert result["status"] == "OBSERVED"
    amd, intel = result["devices"]
    assert (amd["card"], amd["pci_address"]) == ("card0", "0000:0a:00.0")
    assert amd["mem_info_vram_used"] == 950
    assert intel["card"] == "card1"
    assert intel["mem_info_vram_total"] is None
    assert intel["gpu_busy_percent"] is None


def test_sysfs_missing(tmp_path):
    expected = {"status": "UNKNOWN_NO_VISIBLE_DRM", "devices": []}
    assert drm.sysfs(tmp_path / "none") == expected


def test_render_access(tmp_path):
    assert drm.render_access(tmp_path)["status"] == "UNKNOWN_NO_VISIBLE_RENDER_NODE"
    (tmp_path / "renderD128").touch()
    assert drm.render_access(tmp_path) == {
        "visible": 1,
        "read_write_permitted": 1,
        "status": "OBSERVED",
    }


@pytest.mark.parametrize(
    "text, expected",
    [
        ("some avg10=12.50 avg60=1.00 avg300=0.50 total=1\n", 12.5),
        ("", None),
        ("some avg60=1.00\n", None),
        ("some avg10=bad\n", None),
        ("some avg10\n", None),
    ],
)
def test_cpu_psi(tmp_path, text, expected):
    path = tmp_path / "cpu"
    path.write_text(text)
    assert pressure.cpu_psi(path) == expected


def test_cpu_psi_missing(tmp_path):
    assert pressure.cpu_psi(tmp_path / "none") is None
