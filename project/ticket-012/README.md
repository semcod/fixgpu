# Ticket 012: Compare CPU and GPU on matched requests

- **ID**: ticket-012
- **Issue**: PLF-44455
- **Owner**: agent:claude
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-31

## Goal and scope

Measure one model on the CPU and on the GPU with the same requests. The issue
asks for an isolated host; none was available, and the analysis says so.

## Acceptance criteria

- [x] AC-01: The results name the exact model, backend, p50 and p95 latency and limitations.

## Authorization

`SESSION_EXECUTION_AUTHORIZATION`: asked for consent to load this machine, the
user replied on 2026-12-31 to run and test it. The independent Validator
decides on the merge.
