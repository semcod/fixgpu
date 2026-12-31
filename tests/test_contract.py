"""Fixed outputs that consumers such as apifit and CoTutorial can rely on.

``report.json`` is synthetic. ``seal-receipt.json`` is a CoTutorial 0.13.0
receipt for that file, with the actor and the signature removed.
"""

import json
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator

from fixgpu import receipt
from fixgpu.api import load_schema, review
from fixgpu.cli import collect

FIXTURES = Path(__file__).parent / "fixtures"
REPORT = (FIXTURES / "report.json").read_bytes()
RECEIPT = json.loads((FIXTURES / "seal-receipt.json").read_text())


def shape(value):
    """Keep the keys and drop the values."""
    if isinstance(value, dict):
        return {key: shape(item) for key, item in value.items()}
    return [shape(item) for item in value] if isinstance(value, list) else None


def test_report_matches_the_schemas():
    report = json.loads(REPORT)
    Draft202012Validator(load_schema("observation")).validate(report)
    for sample in report["samples"]:
        found = sample.pop("review")
        Draft202012Validator(load_schema("snapshot")).validate(sample)
        Draft202012Validator(load_schema("review")).validate(found)
        assert review(sample) == found


def test_current_output_has_the_shape_of_the_fixture(machine):
    assert shape(collect(1, 1)) == shape(json.loads(REPORT))


def test_receipt_covers_the_report():
    assert receipt.problems(REPORT, RECEIPT) == []


def test_changed_report_is_detected():
    changed = REPORT.replace(b'"busy_percent": 25', b'"busy_percent": 26')
    assert changed != REPORT
    assert receipt.problems(changed, RECEIPT) == [
        "the receipt is for a different report"
    ]


def test_changed_receipt_is_detected():
    changed = REPORT + b"\n"
    forged = {**RECEIPT, "planSha256": receipt.plan_sha256(receipt.seal(changed))}
    assert receipt.problems(changed, forged) == ["the receipt was changed"]


def test_failed_seal_is_not_accepted():
    failed = {**RECEIPT, "overallStatus": "blocked"}
    assert "the seal did not complete" in receipt.problems(REPORT, failed)


def test_command_line(tmp_path, capsys):
    report, plan = tmp_path / "gpu-report.json", tmp_path / "seal.json"
    report.write_bytes(REPORT)
    assert receipt.main(["seal", str(report), str(plan)]) == 0
    assert json.loads(plan.read_text()) == receipt.seal(REPORT)
    with pytest.raises(FileExistsError):
        receipt.main(["seal", str(report), str(plan)])
    signed = str(FIXTURES / "seal-receipt.json")
    assert receipt.main(["check", str(report), signed]) == 0
    report.write_bytes(REPORT + b"\n")
    assert receipt.main(["check", str(report), signed]) == 1
    assert "different report" in capsys.readouterr().out
