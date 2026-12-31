# Changelog

## [Unreleased]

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
