"""Bind a report to a CoTutorial receipt.

A receipt keeps the hash of the plan that ran, but not of the files it wrote.
The seal is a second, read-only plan that contains the SHA-256 of the report.
Its receipt therefore belongs to exactly one report.

    python -m fixgpu.receipt seal gpu-report.json seal.json
    python -m fixgpu.receipt check gpu-report.json seal-receipt.json

``check`` does not prove who made the receipt. ``cotutorial receipt verify``
checks the signature, on the machine that holds the key.
"""

import argparse
import hashlib
import json
from pathlib import Path

REPORT = "gpu-report.json"
# The fields that CoTutorial 0.13 hashes into ``planSha256``.
STEP_FIELDS = ("id", "actor", "kind", "depends_on", "probe", "requires_grant")


def _sha256(document) -> str:
    text = json.dumps(
        document, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    )
    return hashlib.sha256(text.encode()).hexdigest()


def seal(report: bytes) -> dict:
    """Return the CoTutorial plan that confirms the hash of this report."""
    return {
        "schema": "cotutorial.tutorial/v1",
        "id": "fixgpu-report-seal",
        "generator": "fixgpu",
        "title": "FixGPU report seal",
        "summary": "Confirm the SHA-256 of the report",
        "steps": [
            {
                "id": "seal",
                "title": "Compare the report hash",
                "actor": "machine",
                "kind": "read",
                "depends_on": [],
                "requires_grant": False,
                "description": "Reads the report; changes nothing.",
                "probe": {
                    "type": "shell",
                    "command": f"sha256sum {REPORT}",
                    "expect": {
                        "exit": 0,
                        "stdout_contains": hashlib.sha256(report).hexdigest(),
                    },
                },
                "actions": [],
                "bang_links": [],
                "bang_commands": [],
                "status": "pending",
            }
        ],
    }


def plan_sha256(plan: dict) -> str:
    """Hash a plan the way CoTutorial does for ``planSha256``."""
    steps = [{key: step[key] for key in STEP_FIELDS} for step in plan["steps"]]
    return _sha256(
        {**{key: plan[key] for key in ("schema", "id", "title")}, "steps": steps}
    )


def problems(report: bytes, receipt: dict) -> list:
    """Say why this receipt does not cover this report; empty if it does."""
    found = []
    body = {key: value for key, value in receipt.items() if key != "digest"}
    if "signature" in body:
        body["signature"] = None
    if receipt.get("digest") != "sha256:" + _sha256(body):
        found.append("the receipt was changed")
    if receipt.get("planSha256") != plan_sha256(seal(report)):
        found.append("the receipt is for a different report")
    if receipt.get("overallStatus") != "completed":
        found.append("the seal did not complete")
    return found


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="python -m fixgpu.receipt")
    commands = parser.add_subparsers(dest="command", required=True)
    make = commands.add_parser("seal", help="write the seal plan of a report")
    make.add_argument("report", type=Path)
    make.add_argument("plan", type=Path, help="new file to create")
    check = commands.add_parser("check", help="compare a report with its receipt")
    check.add_argument("report", type=Path)
    check.add_argument("receipt", type=Path)
    args = parser.parse_args(argv)
    report = args.report.read_bytes()
    if args.command == "seal":
        with open(args.plan, "x", encoding="utf-8") as out:
            json.dump(seal(report), out, indent=2)
        return 0
    found = problems(report, json.loads(args.receipt.read_text(encoding="utf-8")))
    print("\n".join(found) or "OK: the receipt covers this report")
    return 1 if found else 0


if __name__ == "__main__":
    raise SystemExit(main())
