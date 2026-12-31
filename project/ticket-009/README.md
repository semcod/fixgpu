# Ticket 009: Add contract fixtures and bind the report to the CoTutorial receipt

- **ID**: ticket-009
- **Issue**: PLF-44454
- **Owner**: agent:claude
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-31

## Goal and scope

A CoTutorial receipt does not name the file that the run wrote, so a report
could be replaced afterwards. Seal the report hash in a second read-only run,
and add fixed outputs for consumers. Documentation belongs to ticket-008.

## Acceptance criteria

- [x] AC-01: The fixtures validate against the schemas.
- [x] AC-02: A changed report is detected against the receipt.

## Authorization

`SESSION_EXECUTION_AUTHORIZATION`: the user asked to continue the remaining
fixgpu tickets on 2026-12-31. The independent Validator decides on the merge.
