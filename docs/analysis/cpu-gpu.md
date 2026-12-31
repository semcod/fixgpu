---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "cpu-gpu",
  "kind": "analysis",
  "version": 1,
  "title": "One model on the CPU and on the GPU",
  "status": "draft",
  "owner": "semcod/fixgpu",
  "scope": "repository",
  "created": "2026-12-31",
  "updated": "2026-12-31",
  "review_after": "2027-03-31",
  "source_revision": "234267a39ad49b6737091e49855396e368e957f1",
  "affected_repositories": ["semcod/fixgpu"],
  "evidence": [
    "repo://semcod/fixgpu/docs/examples/cpu-gpu/qwen3-4b.json",
    "repo://semcod/fixgpu/docs/examples/cpu-gpu/benchmark.py"
  ]
}
---

# One model on the CPU and on the GPU

<!-- docs:section question -->
## Question

How do latency, throughput, GPU memory and answers differ when only the
processor changes?

<!-- docs:section scope -->
## Scope

One workstation on 2026-12-31: Intel i7-11700B (8 cores, 16 threads) and
NVIDIA RTX 4060 8 GB, driver 580.159.03. It was **not isolated**: other programs
kept the load average between 89 and 115 during the run.

<!-- docs:section method -->
## Method

- Model: `qwen3:4b`, Q4_K_M, SHA-256 `3e4cb14174460404e7a233e531675303b2fbf7749c02f91864fe311ab6344e4f`.
- Backend: the `llama-server` shipped with Ollama, llama.cpp 0.7.0-dev
  `5320c87ff`. CPU: 0 layers on the GPU, 4 threads. GPU: all layers, CUDA 12.
- Eight questions, three rounds: 24 requests per backend, 48 output tokens
  each, temperature 0, no prompt cache.
- Requests ran one at a time and alternated between the two servers, so both
  met the same load. The benchmark had a higher CPU priority than other user
  programs.

[The script](../examples/cpu-gpu/benchmark.py) needs only Python and fixgpu.

<!-- docs:section evidence -->
## Measurements

| | CPU, 4 threads | GPU |
| --- | --- | --- |
| p50 latency | 7.93 s | 0.70 s |
| p95 latency | 10.75 s | 0.92 s |
| Output, median | 6.7 tokens/s | 71.3 tokens/s |
| Prompt, median | 22.6 tokens/s | 684 tokens/s |
| CPU cores used, median | 3.6 | 1.7 |

All requests are in [the result file](../examples/cpu-gpu/qwen3-4b.json).

<!-- docs:section facts -->
## Results

- For the same question the GPU was 8 to 19 times faster, median 11.
- fixgpu saw GPU memory rise by 3.0 GB (2.8 GiB) when the GPU server loaded.
  After both servers stopped it was back at the starting level.
- Each backend repeated its own answers exactly. Only 2 of 8 answers were the
  same on both. The others split after 1 to 75 characters.
- A second run with 8 CPU threads was stopped as too slow. Its seven finished
  CPU requests gave 1.6 to 6.0 tokens/s, so more threads did not help here.

<!-- docs:section hypotheses -->
## Interpretation

Different answers at temperature 0 fit small rounding differences between the
backends. This was not tested. Answer quality was not scored, so the results
do not show that one backend answers better.

<!-- docs:section limitations -->
## Limits

- On an idle machine the CPU would probably do better, so do not reuse the
  factor of 11 elsewhere.
- With 24 requests, p95 is the second slowest one.
- Short prompts and answers, one user, one model, one card. AMD and Intel GPUs
  were not measured.

<!-- docs:section recommendations -->
## Next checks

Repeat the script on an idle or isolated machine, with 4 and 8 threads, before
using the numbers to choose hardware or a backend.
