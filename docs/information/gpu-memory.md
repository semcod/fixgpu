---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "gpu-memory",
  "kind": "information",
  "version": 1,
  "title": "Compare GPU memory, RAM and swap",
  "status": "draft",
  "owner": "semcod/fixgpu",
  "scope": "repository",
  "created": "2026-12-31",
  "updated": "2026-12-31",
  "review_after": "2027-03-31",
  "source_revision": "1e1108efb5eb8d3963f7ef97122d85ace9f41a42",
  "affected_repositories": ["semcod/fixgpu"],
  "evidence": [
    "repo://semcod/fixgpu/fixgpu/api.py",
    "repo://semcod/fixgpu/docs/examples/fixgpu-030/overlap.snapshot.json",
    "https://github.com/semcod/fixmem/blob/747c5567efb51d844fdb35b2c7ea261a8bcb0413/src/fixmem/memory.py",
    "https://github.com/semcod/fixswap/blob/c6b2b2e598f832b4f13c826d49b27c397df5fa1b/src/fixswap/__init__.py"
  ]
}
---

# Compare GPU memory, RAM and swap

<!-- docs:section purpose -->
## Purpose

When a workload slows down, compare three readings side by side. Keep separate
totals for host RAM, swap and each GPU's memory. Adding the three can count
the same pages twice.

<!-- docs:section scope -->
## Scope

These rules are for consumers of Linux snapshots from FixGPU 0.3.0.
The collector exports source rows. Consumers choose how to correlate them.

<!-- docs:section evidence -->
## Metric owners

| Use this source | Read these fields | Count once |
| --- | --- | --- |
| [FixMem](https://github.com/semcod/fixmem/blob/747c5567efb51d844fdb35b2c7ea261a8bcb0413/src/fixmem/memory.py) · `capture_memory_snapshot()` | `ram_total_bytes`, `ram_available_bytes`, `ram_used_bytes` | Host RAM. Used is total less available, floored at zero. |
| [FixSwap](https://github.com/semcod/fixswap/blob/c6b2b2e598f832b4f13c826d49b27c397df5fa1b/src/fixswap/__init__.py) · `memory()` | `swap_used_kib`, `swap_total_kib` | Host swap occupancy. Multiply KiB by 1,024 for bytes. |
| [FixGPU](https://github.com/semcod/fixgpu/blob/1e1108efb5eb8d3963f7ef97122d85ace9f41a42/fixgpu/api.py) · `observation()` | `devices[].vram_used_bytes`, `vram_total_bytes` | One matched pair per device, from one source. |

FixMem also reports swap in bytes. Use that copy as a cross-check. FixSwap's
RAM fields serve its policy. A change in swap occupancy alone cannot tell you
the swap-in or swap-out rate.

<!-- docs:section content -->
## Match the readings

1. Use the same host, boot, workload phase and visibility scope. Record UTC
   start and finish around each call. The two host functions above omit
   timestamps. FixGPU sets `observed_utc` after collecting the device rows.
2. Choose the window before comparing. For a five-second sampling period,
   one possible rule is to accept reads contained in the same half-open UTC
   window, such as [12:00:00, 12:00:05). A read at 12:00:05 belongs to the
   next window. Leave a missing, straddling or untimed read unmatched.
3. Group rows by host and full normalized `pci_address` inside that window.
   Preserve `source` and `local_id` for tracing findings. If the PCI address
   is unknown, leave identity unresolved. For a known NVIDIA device, prefer
   a complete NVIDIA pair and use DRM as a cross-check. Flag disagreements.
4. Calculate occupancy only for a positive total and used bytes between
   zero and total. Treat `null` as unknown. Compare memory PSI
   `memory_pressure_full_avg10` and CPU PSI `cpu_psi_some_avg10` separately.
   Both describe recent pressure across a longer interval than this example.

### Worked example

In the [overlap sample](../examples/fixgpu-030/overlap.snapshot.json), two
sources report 7.5 GiB used out of 8 GiB on one PCI address. Display **93.75%**
once. The [four findings](../examples/fixgpu-030/overlap.review.json) describe
two conditions reported twice. With 12 GiB of RAM used and 524,288 KiB of
swap used in the same window, show **RAM 12 GiB · swap 0.5 GiB · GPU 7.5/8 GiB**.

<!-- docs:section limitations -->
## Shared memory and missing data

An integrated GPU may use host RAM. The draft schema cannot tell whether its
reported capacity is dedicated, reserved or shared. Mark the backing unknown
unless independently confirmed. Never add shared memory to host RAM.
A missing DRM counter can coexist with a visible device.
Check the underlying host counters too. FixMem defaults missing keys to zero.

<!-- docs:section next_actions -->
## Check a consumer

Replay the [three examples](../analysis/fixgpu-030.md#replay-the-examples).
Check the displayed device count, unknown values and window boundaries before
drawing conclusions about memory pressure.
