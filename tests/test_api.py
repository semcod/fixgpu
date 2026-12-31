import pytest
from jsonschema import Draft202012Validator, ValidationError

from fixgpu import api, documents


def validator(name):
    schema = api.load_schema(name)
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema)


@pytest.mark.parametrize("value", [None, True, "1", float("nan"), float("inf"), -1])
def test_number_rejects(value):
    assert api.number(value) is None


def test_memory_fraction():
    assert api.memory_fraction(90, 100) == 0.9
    assert api.memory_fraction(110, 100) is None
    assert api.memory_fraction(0, 0) is None


def test_snapshot(machine):
    snapshot = api.observation()
    validator("snapshot").validate(snapshot)
    card = snapshot["devices"][0]
    assert card["local_id"] == "0"
    assert card["vram_total_bytes"] == 8192 * 1024 * 1024
    assert card["power_w"] is None
    assert snapshot["cpu_psi_some_avg10"] == 12.5
    assert snapshot["authority"] is False


def test_overlapping_rows_share_pci_address(machine, monkeypatch):
    drm = api.sysfs()["devices"][0]
    drm["pci_address"] = "0000:01:00.0"
    monkeypatch.setattr(api, "sysfs", lambda: {"status": "OBSERVED", "devices": [drm]})
    first, second = api.observation()["devices"]
    assert first["pci_address"] == second["pci_address"] == "0000:01:00.0"


def test_review_signals(machine):
    result = api.review(api.observation())
    validator("review").validate(result)
    assert [(f["code"], f["local_id"]) for f in result["findings"]] == [
        ("HIGH_VRAM_OCCUPANCY", "card0"),
        ("GPU_BUSY", "card0"),
    ]
    assert {f["classification"] for f in result["findings"]} == {"SIGNAL_NOT_CAUSE"}


def test_no_devices(machine, monkeypatch):
    for name in ("nvidia", "sysfs"):
        empty = {"status": "UNKNOWN", "devices": []}
        monkeypatch.setattr(api, name, lambda empty=empty: empty)
    snapshot = api.observation()
    validator("snapshot").validate(snapshot)
    result = api.review(snapshot)
    validator("review").validate(result)
    assert result["findings"][0]["code"] == "NO_GPU_OBSERVATION"


def test_schema_rejects_unknown_fields(machine):
    snapshot = {**api.observation(), "serial": "secret"}
    with pytest.raises(ValidationError):
        validator("snapshot").validate(snapshot)


def test_unknown_schema_name():
    with pytest.raises(ValueError):
        api.load_schema("../snapshot")


@pytest.mark.parametrize(
    "name, document",
    [
        ("snapshot", documents.Snapshot),
        ("review", documents.Review),
        ("observation", documents.Observation),
    ],
)
def test_types_match_schemas(name, document):
    assert set(api.load_schema(name)["properties"]) == set(document.__annotations__)
