---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "fixgpu-030",
  "kind": "analysis",
  "version": 1,
  "title": "FixGPU 0.3.0 release and report verification",
  "status": "draft",
  "owner": "semcod/fixgpu",
  "scope": "repository",
  "created": "2026-12-31",
  "updated": "2026-12-31",
  "review_after": "2027-03-31",
  "source_revision": "1e1108efb5eb8d3963f7ef97122d85ace9f41a42",
  "affected_repositories": ["semcod/fixgpu"],
  "evidence": [
    "https://pypi.org/pypi/fixgpu/0.3.0/json",
    "repo://semcod/fixgpu/docs/examples/fixgpu-030/verification.json",
    "repo://semcod/fixgpu/docs/examples/fixgpu-030/SHA256SUMS",
    "repo://semcod/fixgpu/start.sh",
    "repo://semcod/fixgpu/cotutorial.json"
  ]
}
---

# FixGPU 0.3.0 release and report verification

<!-- docs:section question -->
## Question

Can a new user install the release, reproduce the API findings and detect
a changed report?

<!-- docs:section scope -->
## Scope

Linux, [PyPI 0.3.0](https://pypi.org/project/fixgpu/0.3.0/), the tagged
package and three synthetic cases. The separate receipt check used a prior
local CoTutorial 0.13.0 run. No production authorization follows from these checks.

<!-- docs:section method -->
## Method

On 2026-12-31, an empty Python 3.13.12 virtual environment ran `pip install fixgpu`
against the public index without a cache or version pin. The downloaded wheel's
digest matched PyPI. Both local archives matched the [published hashes](https://pypi.org/pypi/fixgpu/0.3.0/json).
Their 13 package modules and schemas matched the tag. All 18 wheel records
with hashes verified.

<!-- docs:section evidence -->
## Replay the examples

Use the [verification results](../examples/fixgpu-030/verification.json)
for versions and expected outcomes. In `docs/examples/fixgpu-030/`,
run `sha256sum --check SHA256SUMS` against a trusted copy of the manifest.
Both reports have their own expected digest.

For each row, validate the input with `load_schema("snapshot")` from
`fixgpu.api`. Compare `review(input)` with the paired JSON and validate it
with `load_schema("review")`.

| Snapshot | Expected review | Interpretation |
| --- | --- | --- |
| [overlap](../examples/fixgpu-030/overlap.snapshot.json) | [4 findings](../examples/fixgpu-030/overlap.review.json) | Two sources describe one PCI device. |
| [missing](../examples/fixgpu-030/missing.snapshot.json) | [0 findings](../examples/fixgpu-030/missing.review.json) | DRM sees a card. Occupancy is unknown. |
| [unavailable](../examples/fixgpu-030/unavailable.snapshot.json) | [1 unknown](../examples/fixgpu-030/unavailable.review.json) | A read failure and no visible DRM leave no rows. |

The [CLI report](../examples/fixgpu-030/report.json) came from `cli.main`
with those fixed snapshots and simulated waits. Its `samples` array contains
each input plus its review in table order. Compare the SHA-256 of the
[changed report](../examples/fixgpu-030/changed-report.json) to the digest
for **report.json**. Expect a mismatch. The first busy reading changes
from 95% to 96%. Both satisfy the observation schema returned by
`load_schema("observation")` and yield identical findings.

<!-- docs:section facts -->
## Results

- Both `fixgpu --version` and `python -m fixgpu --version` returned 0.3.0.
  `pip check` passed. The installed wheel passed 47 tests on Python 3.13.12.
- Python 3.9 through 3.14 each replayed 15 prior Linux observations with
  matching reviews. Only NVIDIA supplied used VRAM in these paired rows.
- All eight synthetic documents passed Draft 2020-12 validation. Simulated
  NVIDIA timeout and malformed CSV both yielded `UNKNOWN_READ_FAILED`.
- Replaying the saved snapshots reproduced the CLI report byte for byte.
  ApiFit 0.4.1 preserved all eight JSON values offline. For each file, run
  `apifit prepare` with `--operation wrap` on JSON, then `--operation jsonl`
  on that array and `--operation json` on JSONL. Compare the first object
  of the resulting array with the input. This checks values across formats.

<!-- docs:section hypotheses -->
## Interpretation

Two source rows can inflate a consumer's alert count. The overlap case
demonstrates that possibility. The 15 observations establish row overlap only.

<!-- docs:section limitations -->
## Receipt and hardware limits

Appending a space to a copy of the earlier report left receipt verification
successful. Only the separate `run-status.json` checksum detected it.
Neither checksum file authenticates itself. Physical AMD and Intel readings
and live transport integration remain unverified.

<!-- docs:section recommendations -->
## Next checks

Use the [memory guide](../information/gpu-memory.md) for attribution.
The receipt gap applies to 0.3.0. After that release, ticket-009 added a
second receipt that seals the SHA-256 of the report, and
`python -m fixgpu.receipt check` rejects a substituted file.
