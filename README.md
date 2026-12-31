# fixgpu


## AI Cost Tracking

![PyPI](https://img.shields.io/badge/pypi-costs-blue) ![Version](https://img.shields.io/badge/version-0.4.0-blue) ![Python](https://img.shields.io/badge/python-3.9+-blue) ![License](https://img.shields.io/badge/license-Apache--2.0-green)
![AI Cost](https://img.shields.io/badge/AI%20Cost-$0.27-orange) ![Human Time](https://img.shields.io/badge/Human%20Time-1.0h-blue) ![Model](https://img.shields.io/badge/Model-openrouter%2Fqwen%2Fqwen3--coder--next-lightgrey)

- 🤖 **LLM usage:** $0.2697 (2 commits)
- 👤 **Human dev:** ~$100 (1.0h @ $100/h, 30min dedup)

Generated on 2026-12-31 using [openrouter/qwen/qwen3-coder-next](https://openrouter.ai/qwen/qwen3-coder-next)

---

Read-only local GPU observation for Linux. It samples NVIDIA cards through
`nvidia-smi` and other devices through DRM sysfs metadata. It has no runtime
dependencies, puts no load on the GPU and changes no settings.

## Install

```bash
pip install fixgpu
```

## Command line

```bash
fixgpu --samples 5 --interval 5 --out gpu-report.json
```

The output file must not exist yet. `--samples` accepts 1-12 and `--interval`
1-30 seconds.

## Python

```python
from fixgpu.api import observation, review

snapshot = observation()
print(review(snapshot)["findings"])
```

- Units are bytes, percent, Celsius and watts. Missing values are `None`.
- One card can appear as both an `nvidia-smi` and a `linux-drm` row. Match rows
  by `pci_address`; do not sum them.
- Findings are signals, not proof of a cause.
- A tool on `PATH` or an accessible render node does not prove that GPU
  inference works.

## Report format

`load_schema` returns the JSON Schema of the `snapshot`, `review` or
`observation` document (the last one is the file the command line writes).
`fixgpu.documents` has the matching Python types.

```python
from fixgpu.api import load_schema

schema = load_schema("observation")
```

## Privacy

Reports contain the GPU model, driver version, PCI address and metrics. They do
not contain GPU serials, UUIDs, process command lines, environment variables or
credentials.

## CoTutorial

`./start.sh` runs the same measurement through CoTutorial, if installed, and
packs the report with a receipt into a local ZIP. Nothing is sent. The receipt
includes your signing key ID.

A second receipt seals the SHA-256 of the report. Check that the two still
belong together:

```sh
python -m fixgpu.receipt check gpu-report.json seal-receipt.json
```

## Status

Alpha; schemas are drafts. Only NVIDIA on Linux has been run on real hardware.
AMD and Intel use generic DRM fields and are not validated. Windows and macOS
are not supported.

See [docs](docs/README.md).

## License

Licensed under Apache-2.0.
