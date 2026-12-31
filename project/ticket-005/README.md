# Ticket 005: Release fixgpu 0.3.0

- **ID**: ticket-005
- **Owner**: agent:claude
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-31

## Goal and scope

Release the JSON Schemas, `load_schema` and the new module layout, which are on
`main` but not in 0.2.3. After the merge, `goal -a` on `main` publishes them.

## Acceptance criteria

- [ ] AC-01: All version sources say 0.3.0, the lock is valid and the tests pass.

## Authorization

`SESSION_EXECUTION_AUTHORIZATION`: the owner asked for publication with
`goal -a` and to continue on 2026-12-31.
