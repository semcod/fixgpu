# Draft backlog for semcod/fixgpu
- GPU-01: read-only GPU statistics, driver/capability UNKNOWN semantics; NVIDIA, AMD/Intel DRM validation on physical fixtures.
- GPU-02: HostGuard/Bottlenecks observation contract, URI Bus redacted metric metadata; compare sample time and coverage.
- GPU-03: Twin Bench CPU/GPU matched model tests in separately authorized isolated environments; no workload dispatch from collector. Report exact model, backend, p50/p95, CPU PSI/VRAM, output parity and limitations.
- GPU-04: ApiFit/CoTutorial test parity, unsupported devices, timeout, malformed data and receipt/output hash integrity.
- GPU-05: Documentation for separately approved remediation proposals, independent validation. No auto-driver/power/service changes.
Proposal only; repository creation not performed here. No import or execution authority.

## 0.2 integration backlog (review-only)
- GPU-06 / semcod/fixos: compatibility adapter for three graphics fields from hardware.py with before/after fixture, fallback explicit unavailable; retain non-GPU checks. No actual source changes yet.
- GPU-07 / wellmanifest/hostguard: verify local contract, optional observation method, stale/error telemetry and units; no duplicate measurement and no inferred intervention.
- GPU-08 / semcod/fixmem + semcod/fixswap: normalize RAM/VRAM distinction, correlate time windows and source; no duplicate workload discovery.
- GPU-09 / semcod/bottlenecks: baseline, trend and bottleneck correlations on fixed exported observations, with unsupported metrics explicit.
- GPU-10 / subactor/twin-bench: compare backend compatibility and exact workload on isolated approved test host, no automatic dispatch. Nondeterminism or unknown identity -> inconclusive.
- GPU-11 / semcod/apifit + cotutorial/cotutorial: API/CLI normalized contract fixtures and receipt-file binding; no external publishing. Actual native consumer tests pending.
