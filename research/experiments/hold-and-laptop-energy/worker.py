"""Persistent CUDA worker. Stdout is NDJSON only; diagnostics go to stderr."""
from __future__ import annotations

import hashlib
import inspect
import json
import os
from pathlib import Path
import sys
import time
import subprocess

from protocol import CONDITIONS, completed_counts, condition_spec, gpu_uuid_sha256, provenance, relative_error


def emit(event, **fields):
    print(json.dumps(dict(event=event, **fields), allow_nan=False), flush=True)


def run_chunks(operation, synchronize, *, chunk, duration, clock=time.perf_counter):
    """Only completed, synchronized chunks count, including final overshoot."""
    synchronize()
    start = clock()
    completed = 0
    while clock() - start < duration:
        for _ in range(chunk):
            operation()
        synchronize()
        completed += chunk
    synchronize()
    return completed, clock() - start


class Workloads:
    def __init__(self):
        import torch
        from awen_models.checkpoint import bundled_checkpoint_dir, load_checkpoint
        from awen_models.data import TINY_SHAKESPEARE, download_tiny_shakespeare

        self.torch = torch
        if torch.cuda.device_count() != 1:
            raise ValueError("exactly one CUDA device required")
        torch.set_num_threads(2)
        torch.set_num_interop_threads(2)
        torch.set_float32_matmul_precision("highest")
        torch.backends.cuda.matmul.allow_tf32 = False
        torch.backends.cudnn.allow_tf32 = False
        torch.backends.cuda.matmul.allow_fp16_reduced_precision_reduction = False
        torch.backends.cuda.matmul.allow_bf16_reduced_precision_reduction = False
        torch.use_deterministic_algorithms(True, warn_only=True)
        if os.environ.get("NVIDIA_TF32_OVERRIDE") != "0" or os.environ.get("CUBLAS_WORKSPACE_CONFIG") != ":4096:8":
            raise ValueError("registered numerical environment is absent")
        self.model, self.tokenizer, metadata = load_checkpoint(bundled_checkpoint_dir(), device="cuda")
        self.ids = self.tokenizer.encode(download_tiny_shakespeare())
        # Verify installed algorithm/checkpoint bytes, not just the git checkout.
        proof = provenance()
        import awen_models
        installed = Path(inspect.getfile(awen_models)).parent
        checked = {}
        for p in proof["pins"]:
            prefix = "awen-models/awen_models/"
            if p["path"].startswith(prefix):
                actual = hashlib.sha256((installed / p["path"][len(prefix):]).read_bytes()).hexdigest()
                if actual != p["sha256"]:
                    raise ValueError("installed bytes differ: " + p["path"])
                checked[p["path"]] = actual
        props = torch.cuda.get_device_properties(0)
        uuid = str(getattr(props, "uuid", ""))
        self.inventory = {"provenance": proof, "installed_pins": checked,
                          "device_count": torch.cuda.device_count(), "device_name": props.name,
                          "uuid_sha256": gpu_uuid_sha256(uuid), "uuid_sha256_scheme": "canonical_16_UUID_bytes",
                          "torch": torch.__version__, "cuda": torch.version.cuda,
                          "pip_freeze": subprocess.check_output([sys.executable, "-m", "pip", "freeze"]).decode().splitlines(),
                          "numerics": {"matmul_precision": torch.get_float32_matmul_precision(),
                                       "allow_tf32": torch.backends.cuda.matmul.allow_tf32,
                                       "allow_fp16_reduced_precision_reduction": torch.backends.cuda.matmul.allow_fp16_reduced_precision_reduction,
                                       "allow_bf16_reduced_precision_reduction": torch.backends.cuda.matmul.allow_bf16_reduced_precision_reduction,
                                       "deterministic_algorithms": torch.are_deterministic_algorithms_enabled()},
                          "python": sys.version, "parameters": self.model.num_parameters(),
                          "dataset": TINY_SHAKESPEARE, "checkpoint_metadata": metadata,
                          "environment": {k: os.environ.get(k) for k in ("NVIDIA_TF32_OVERRIDE", "CUBLAS_WORKSPACE_CONFIG", "OMP_NUM_THREADS", "MKL_NUM_THREADS")}}

    def prepare(self, condition, repeat):
        torch = self.torch
        if condition not in CONDITIONS or repeat not in (1, 2, 3):
            raise ValueError("unregistered trial")
        self.condition = condition
        self.chunk = condition_spec(condition)["chunk"]
        if condition.startswith("gemm-"):
            _, n, dtype = condition.split("-")
            n = int(n)
            rng = torch.Generator(device="cpu").manual_seed(repeat)
            a = torch.randn((n, n), generator=rng).to(device="cuda", dtype=getattr(torch, dtype))
            b = torch.randn((n, n), generator=rng).to(device="cuda", dtype=getattr(torch, dtype))
            c = torch.empty((n, n), device="cuda", dtype=getattr(torch, dtype))
            self.operation = lambda: torch.mm(a, b, out=c)
            self.operation()
            torch.cuda.synchronize()
            ref = a[:16].cpu().double() @ b[:, :16].cpu().double()
            actual = c[:16, :16].cpu().double()
            error = relative_error(ref.flatten().tolist(), actual.flatten().tolist())
            tolerance = {"float32": 1e-4, "float16": .002, "bfloat16": .02}[dtype]
            sanity = {"relative_Frobenius_error": error, "tolerance": tolerance, "passed": error <= tolerance}
        elif condition.startswith("forward-"):
            batch = int(condition.split("-")[1])
            tokens = torch.tensor(self.ids[:batch * 128], device="cuda", dtype=torch.long).reshape(batch, 128)
            self.operation = lambda: self.model(tokens)
            logits, _ = self.operation()
            sanity = {"shape": list(logits.shape), "passed": list(logits.shape) == [batch, 128, self.tokenizer.vocab_size] and bool(torch.isfinite(logits).all())}
        else:
            tokens = torch.tensor([self.ids[:32]], device="cuda", dtype=torch.long)
            self.operation = lambda: self.model.generate(tokens, max_new_tokens=64, temperature=0)
            generated = self.operation()
            sanity = {"shape": list(generated.shape), "passed": list(generated.shape) == [1, 96]
                      and bool(torch.equal(generated[:, :32], tokens)) and int(generated.min()) >= 0
                      and int(generated.max()) < self.tokenizer.vocab_size}
        torch.cuda.synchronize()
        if not sanity["passed"]:
            raise ValueError("numerical sanity failed: " + json.dumps(sanity))
        return sanity

    def execute(self, duration):
        return run_chunks(self.operation, self.torch.cuda.synchronize, chunk=self.chunk, duration=duration)


def main():
    workload = Workloads()
    emit("hello", **workload.inventory)
    with workload.torch.inference_mode():
        for line in sys.stdin:
            request = json.loads(line)
            command = request.get("command")
            if command == "prepare":
                emit("prepared", sanity=workload.prepare(request["condition"], request["repeat"]))
            elif command == "warmup":
                operations, seconds = workload.execute(5.)
                emit("ready", operations=operations, worker_s=seconds)
            elif command == "go":
                operations, seconds = workload.execute(20.)
                emit("done", operations=operations, counts=completed_counts(workload.condition, operations), worker_s=seconds)
            elif command == "stop":
                emit("stopped")
                return
            else:
                raise ValueError("unknown command")


if __name__ == "__main__":
    main()
