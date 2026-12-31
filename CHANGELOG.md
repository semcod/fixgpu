# Changelog

## [Unreleased]

## [0.4.0] - 2026-12-31

### Added
- `start.sh` seals the SHA-256 of the report in a second CoTutorial receipt, and `python -m fixgpu.receipt check` tells whether a report and a receipt belong together.

### Docs
- Guide to GPU memory next to RAM and swap, with example snapshots and reports.
- README installs from PyPI.

## [0.3.0] - 2026-12-31

### Added
- JSON Schemas for all report documents, `fixgpu.api.load_schema` and typed structures in `fixgpu.documents`.

### Changed
- Collectors moved to `fixgpu.collectors` and the command line to `fixgpu.cli`. `fixgpu.api` and the report format are unchanged.
- README installs from GitHub until the package is on PyPI.
- `goal` and `costs` are no longer development dependencies.

## [0.2.3] - 2026-12-31

### Docs
- Update README.md

## [0.2.2] - 2026-12-31

### Docs
- Update README.md

## [0.2.1] - 2026-12-31

### Docs
- Update CHANGELOG.md
- Update README.md
- Update docs/README.md
- Update docs/backlog.md
- Update docs/integration.md

### Test
- Update tests/test_api.py
- Update tests/test_fixgpu.py

### Other
- Update .env.example
- Update .gitignore
- Update LICENSE
- Update VERSION
- Update cotutorial.json
- Update fixgpu/__init__.py
- Update fixgpu/__main__.py
- Update fixgpu/api.py
- Update start.sh
- ... and 1 more files


### Added
- `--version` option.
- `pci_address` on every device row, so overlapping NVIDIA and DRM rows can be matched.

### Fixed
- NVIDIA `local_id` is now `"0"` instead of `"0.0"`.
