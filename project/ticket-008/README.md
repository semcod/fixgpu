# Ticket 008: Document GPU memory and verify fixgpu 0.3.0 with JSON examples

- **ID**: ticket-008
- **Issue**: PLF-44452
- **Owner**: agent:claude (idle takeover from agent:codex, who wrote the content)
- **Status**: IN_PROGRESS
- **Workflow state**: VALIDATION
- **Created**: 2026-12-31

## Goal and scope

Document [memory ownership](../../docs/information/gpu-memory.md) for PLF-44452.
Record [release evidence](../../docs/analysis/fixgpu-030.md) for PLF-44444
and supply synthetic API and CLI examples for PLF-44454. Name the receipt
binding gap of 0.3.0 and its later fix. Leave all runtime and test code intact.

## Acceptance criteria

- [x] AC-01: Verify PyPI files and a fresh unpinned install, both entry points and tests.
- [x] AC-02: Name owners, units, shared memory limits and time matching rules.
- [x] AC-03: Validate the fixed API and CLI data against the three release schemas and distinguish a modified report using an independent checksum.

## Authorization

`SESSION_EXECUTION_AUTHORIZATION` from the 2026-12-31 user request covers
local verification, documentation and test data only. No publication,
runtime changes, automatic import, issue updates or formal acceptance.

On 2026-12-31 the user approved the publication of this branch. The
independent Validator decides on the merge.
