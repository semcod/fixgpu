# Ticket 003: Test every supported Python version

- **ID**: ticket-003
- **Issue**: https://github.com/semcod/fixgpu/issues/3 (`PLF-44447`)
- **Owner**: agent:claude
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-31

## Goal and scope

`requires-python` says 3.9 or newer, but no automated check ran on 3.9. Test the
installed package on Python 3.9 to 3.14 for every pull request.

## Acceptance criteria

- [ ] AC-01: The `Tests` workflow passes on all six versions.

## Authorization

`SESSION_EXECUTION_AUTHORIZATION`: the owner asked to continue with this ticket
on 2026-12-31.
