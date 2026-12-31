# fixgpu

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

## Privacy

Reports contain the GPU model, driver version, PCI address and metrics. They do
not contain GPU serials, UUIDs, process command lines, environment variables or
credentials.

## CoTutorial

`./start.sh` runs the same measurement through CoTutorial, if installed, and
packs the report with a receipt into a local ZIP. Nothing is sent. The receipt
includes your signing key ID.

## Status

Alpha; schemas are drafts. Only NVIDIA on Linux has been run on real hardware.
AMD and Intel use generic DRM fields and are not validated. Windows and macOS
are not supported.

See [docs](docs/README.md).

## License

Licensed under Apache-2.0.
