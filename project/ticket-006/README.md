# Ticket 006: Declare the goal delivery policy

- **ID**: ticket-006
- **Owner**: agent:claude
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-31

## Goal and scope

`goal -a` refused to publish the merged 0.3.0 with GOV-AGENT-HOST-001, because
`goal.yaml` had no `governance.delivery` section. Declare the pull-request mode.

## Acceptance criteria

- [ ] AC-01: `goal -a` on merged `main` completes the 0.3.0 publication.

## Authorization

`SESSION_EXECUTION_AUTHORIZATION`: the owner asked for publication with
`goal -a` and to continue on 2026-12-31.
