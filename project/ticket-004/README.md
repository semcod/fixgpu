# Ticket 004: Let integration own the release files

- **ID**: ticket-004
- **Owner**: agent:claude
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-31

## Goal and scope

A release changes `VERSION`, `pyproject.toml`, `uv.lock`, `fixgpu/__init__.py`,
`CHANGELOG.md` and the version badge in `README.md`. They belong to three
workstreams, so no single ticket could make a release.

## Acceptance criteria

- [ ] AC-01: The integration workstream owns all six files and the gate passes.

## Authorization

`SESSION_EXECUTION_AUTHORIZATION`: the owner asked for publication with
`goal -a` and to continue on 2026-12-31.
