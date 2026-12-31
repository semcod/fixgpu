import json

import pytest
from jsonschema import Draft202012Validator

from fixgpu import __version__, cli
from fixgpu.api import load_schema


def test_report(machine, monkeypatch, tmp_path, capsys):
    pauses = []
    monkeypatch.setattr(cli.time, "sleep", pauses.append)
    out = tmp_path / "report.json"
    cli.main(["--samples", "3", "--interval", "2", "--out", str(out)])
    report = json.loads(out.read_text())
    Draft202012Validator(load_schema("observation")).validate(report)
    assert len(report["samples"]) == 3
    assert pauses == [2, 2]
    assert json.loads(capsys.readouterr().out) == {
        "schema": "fixgpu.observation/v1-draft",
        "sample_count": 3,
        "status": "OBSERVATION_ONLY",
    }


def test_existing_report_is_kept(machine, tmp_path):
    out = tmp_path / "report.json"
    out.write_text("mine")
    with pytest.raises(FileExistsError):
        cli.main(["--samples", "1", "--out", str(out)])
    assert out.read_text() == "mine"


@pytest.mark.parametrize(
    "arguments",
    [
        ["--samples", "0"],
        ["--samples", "13"],
        ["--interval", "0.5"],
        ["--interval", "31"],
        ["--interval", "nan"],
    ],
)
def test_limits(arguments, capsys):
    with pytest.raises(SystemExit) as error:
        cli.main(arguments)
    assert error.value.code == 2


def test_version(capsys):
    with pytest.raises(SystemExit):
        cli.main(["--version"])
    assert capsys.readouterr().out.strip() == f"fixgpu {__version__}"
