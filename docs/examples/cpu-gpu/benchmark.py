"""Compare one GGUF model on the CPU and on the GPU with matched requests.

Starts two private llama-server processes that differ only in ``-ngl`` and
sends every request to both, one at a time and in alternating order. Existing
servers are not touched. Python standard library and fixgpu only.

    python benchmark.py LLAMA_SERVER MODEL.gguf OUT.json [--rounds 3]
"""

import argparse
import hashlib
import json
import os
import signal
import socket
import statistics
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

from fixgpu.api import observation

PROMPTS = (
    "List three uses of a thermometer.",
    "Explain in two sentences why the sky is blue.",
    "Write a short definition of the word 'latency'.",
    "What is 17 multiplied by 6? Show the steps.",
    "Name the planets of the solar system in order.",
    "Describe how to boil an egg.",
    "Give one advantage and one drawback of electric cars.",
    "Translate 'good morning' into French, Spanish and Polish.",
)
LAYERS = {"cpu": 0, "gpu": 99}


def free_port():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def call(port, path, body=None, timeout=120):
    data = None if body is None else json.dumps(body).encode()
    request = urllib.request.Request(
        f"http://127.0.0.1:{port}{path}", data, {"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.load(response)


def start(binary, model, layers, threads, log):
    port = free_port()
    cuda = binary.resolve().parent / "cuda_v12"
    env = dict(os.environ)
    if cuda.is_dir():  # the layout that Ollama ships
        env["GGML_BACKEND_PATH"] = str(cuda / "libggml-cuda.so")
        env["LD_LIBRARY_PATH"] = f"{cuda}:{binary.resolve().parent}"
    command = [str(binary), "-m", str(model), "--host", "127.0.0.1"]
    command += ["--port", str(port), "-ngl", str(layers), "-t", str(threads)]
    command += ["-c", "2048", "-np", "1"]
    process = subprocess.Popen(command, env=env, stdout=log, stderr=log)
    deadline = time.monotonic() + 90
    while time.monotonic() < deadline and process.poll() is None:
        try:
            call(port, "/health", timeout=2)
            return process, port
        except OSError:
            time.sleep(0.5)
    process.kill()
    raise RuntimeError(f"llama-server did not start; see {log.name}")


def gpu():
    rows = observation()["devices"]
    row = next((row for row in rows if row["source"] == "nvidia-smi"), {})
    return {k: row.get(k) for k in ("vram_used_bytes", "busy_percent", "temperature_c")}


def cpu_seconds(process):
    fields = Path(f"/proc/{process.pid}/stat").read_text().rpartition(")")[2].split()
    return (int(fields[11]) + int(fields[12])) / os.sysconf("SC_CLK_TCK")


def ask(server, prompt, tokens):
    process, port = server
    body = {"prompt": f"Question: {prompt}\nAnswer:", "n_predict": tokens}
    body.update(temperature=0, seed=1, cache_prompt=False, ignore_eos=True)
    used, begin = cpu_seconds(process), time.monotonic()
    reply = call(port, "/completion", body)
    seconds, used = time.monotonic() - begin, cpu_seconds(process) - used
    timings = reply["timings"]
    return {
        "seconds": round(seconds, 4),
        "cpu_seconds": round(used, 2),
        "prompt_tokens": timings["prompt_n"],
        "output_tokens": timings["predicted_n"],
        "prompt_tokens_per_second": round(timings["prompt_per_second"], 2),
        "output_tokens_per_second": round(timings["predicted_per_second"], 2),
        "output_sha256": hashlib.sha256(reply["content"].encode()).hexdigest(),
        "text": reply["content"],
    }


def quantile(values, share):
    """Nearest rank, so the result is a measured value."""
    ordered = sorted(values)
    return ordered[max(0, -(-len(ordered) * share // 100) - 1)]


def summary(rows):
    seconds = [row["seconds"] for row in rows]
    return {
        "requests": len(rows),
        "median_cores_used": round(
            statistics.median(row["cpu_seconds"] / row["seconds"] for row in rows), 2
        ),
        "p50_seconds": quantile(seconds, 50),
        "p95_seconds": quantile(seconds, 95),
        "median_output_tokens_per_second": statistics.median(
            row["output_tokens_per_second"] for row in rows
        ),
        "median_prompt_tokens_per_second": statistics.median(
            row["prompt_tokens_per_second"] for row in rows
        ),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("binary", type=Path)
    parser.add_argument("model", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--name", help="model name to record; default: file name")
    parser.add_argument("--rounds", type=int, default=3)
    parser.add_argument("--tokens", type=int, default=48)
    parser.add_argument("--threads", type=int, default=4)
    args = parser.parse_args()
    version = subprocess.run(
        [args.binary, "--version"], capture_output=True, text=True, check=True
    )
    with open(args.model, "rb") as stream:
        digest = hashlib.sha256()
        while block := stream.read(1 << 20):
            digest.update(block)
    result = {
        "schema": "fixgpu.benchmark-example/v1-draft",
        "model": args.name or args.model.name,
        "model_sha256": digest.hexdigest(),
        "backend": (version.stdout + version.stderr).strip().splitlines(),
        "settings": {
            "context": 2048,
            "output_tokens": args.tokens,
            "cpu_threads": args.threads,
            "gpu_layers": LAYERS,
            "temperature": 0,
        },
        "gpu_before": gpu(),
    }
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(1))  # stop the servers too
    servers, rows = {}, []
    log = tempfile.NamedTemporaryFile("w", suffix=".log", delete=False)
    try:
        for name, layers in LAYERS.items():
            servers[name] = start(args.binary, args.model, layers, args.threads, log)
            result[f"gpu_after_loading_{name}"] = gpu()
            ask(servers[name], "Warm up.", 8)  # not counted
        for index in range(args.rounds * len(PROMPTS)):
            order = list(LAYERS) if index % 2 else list(LAYERS)[::-1]
            for name in order:
                load = os.getloadavg()[0]
                row = ask(servers[name], PROMPTS[index % len(PROMPTS)], args.tokens)
                rows.append(
                    {
                        "backend": name,
                        "prompt": index % len(PROMPTS),
                        "load_1m": load,
                        **row,
                    }
                )
        result["gpu_after_requests"] = gpu()
    finally:
        for process, _ in servers.values():
            process.terminate()
        for process, _ in servers.values():
            process.wait(timeout=20)
        log.close()
    result["gpu_after_stopping"] = gpu()
    first = {
        (row["backend"], row["prompt"]): row["output_sha256"] for row in rows[::-1]
    }
    result["summary"] = {
        n: summary([r for r in rows if r["backend"] == n]) for n in LAYERS
    }
    result["identical_outputs"] = {
        "prompts": len(PROMPTS),
        "cpu_equals_gpu": sum(
            first["cpu", i] == first["gpu", i] for i in range(len(PROMPTS))
        ),
        "repeatable": all(
            first[r["backend"], r["prompt"]] == r["output_sha256"] for r in rows
        ),
    }
    result["requests"] = rows
    with open(args.out, "x", encoding="utf-8") as out:
        json.dump(result, out, indent=1)
        out.write("\n")
    print(json.dumps({k: v for k, v in result.items() if k != "requests"}, indent=1))
    print("server log:", log.name)


if __name__ == "__main__":
    main()
