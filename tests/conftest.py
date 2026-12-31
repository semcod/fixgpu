import pytest

NVIDIA_ROW = "0, 00000000:01:00.0, NVIDIA RTX, 580.0, 8192, 1024, 25, 10, 55, [N/A]\n"


@pytest.fixture
def drm_root(tmp_path):
    """A fake /sys/class/drm: an AMD card, a sparse Intel card and a connector."""
    root = tmp_path / "drm"
    cards = {
        "card0": (
            "0000:0a:00.0",
            {
                "vendor": "0x1002",
                "device": "0x73bf",
                "mem_info_vram_total": "1000",
                "mem_info_vram_used": "950",
                "gpu_busy_percent": "95",
            },
        ),
        "card1": (
            "0000:00:02.0",
            {"vendor": "0x8086", "device": "0x4680", "gpu_busy_percent": "bad"},
        ),
        "card1-HDMI-A-1": ("0000:00:02.1", {"vendor": "0x8086"}),
        "card2": ("simple-framebuffer.0", {}),
    }
    for name, (address, attributes) in cards.items():
        device = tmp_path / "devices" / address
        device.mkdir(parents=True)
        for key, value in attributes.items():
            (device / key).write_text(value + "\n")
        (root / name).mkdir(parents=True)
        (root / name / "device").symlink_to(device)
    return root


@pytest.fixture
def machine(monkeypatch, tmp_path, drm_root):
    """Replace every hardware source, so tests do not depend on the host."""
    from fixgpu import api
    from fixgpu.collectors import drm, nvidia, pressure

    psi = tmp_path / "cpu"
    psi.write_text("some avg10=12.50 avg60=1.00 avg300=0.50 total=1\n")
    dri = tmp_path / "dri"
    dri.mkdir()
    (dri / "renderD128").touch()
    monkeypatch.setattr(drm, "SYSFS_ROOT", drm_root)
    monkeypatch.setattr(drm, "RENDER_ROOT", dri)
    monkeypatch.setattr(pressure, "PSI_CPU", psi)
    rows = nvidia.parse_rows(NVIDIA_ROW)
    monkeypatch.setattr(api, "nvidia", lambda: {"status": "OBSERVED", "devices": rows})
