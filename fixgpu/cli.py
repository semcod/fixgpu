"""Command line: sample the GPU and write one JSON report."""

import argparse
import json
import time

from . import __version__
from .api import observation, review
from .documents import Observation

NOTE = (
    "No GPU load or changes introduced. Values are observations, "
    "not proof of speedup or compatibility."
)


def collect(samples: int, interval: float) -> Observation:
    rows = []
    for index in range(samples):
        if index:
            time.sleep(interval)
        snapshot = observation()
        rows.append({**snapshot, "review": review(snapshot)})
    return {
        "schema": "fixgpu.observation/v1-draft",
        "status": "OBSERVATION_ONLY",
        "samples": rows,
        "execution_authority": False,
        "production_gate": "HOLD",
        "causality": "UNKNOWN",
        "note": NOTE,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="fixgpu", description="Read-only GPU statistics"
    )
    parser.add_argument("--version", action="version", version=f"fixgpu {__version__}")
    parser.add_argument("--samples", type=int, default=5, help="1-12, default 5")
    parser.add_argument(
        "--interval", type=float, default=5, help="1-30 seconds, default 5"
    )
    parser.add_argument("--out", default="gpu-report.json", help="new file to create")
    args = parser.parse_args(argv)
    if not 1 <= args.samples <= 12 or not 1 <= args.interval <= 30:
        parser.error("samples 1..12 and interval 1..30")
    report = collect(args.samples, args.interval)
    with open(args.out, "x", encoding="utf-8") as out:
        json.dump(report, out, indent=2)
    summary = {
        "schema": report["schema"],
        "sample_count": len(report["samples"]),
        "status": report["status"],
    }
    print(json.dumps(summary))
