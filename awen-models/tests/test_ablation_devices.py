"""Device placement and completed-work timing for the ablation harnesses."""
import math
import json
from pathlib import Path

import pytest
import torch

from awen_models import efficiency as ef
from awen_models import nonlinear as nl

TEXT = "".join(chr(i) for i in range(32, 97)) * 80
HISTORICAL = ["baseline", "untied-head", "low-rank", "tensor-train", "moe-top1",
              "sparse-50", "qat-int4", "ptq-int4", "distill", "recursive"]


def test_explicit_cuda_fails_before_training_when_unavailable(monkeypatch, tmp_path):
    monkeypatch.setattr(torch.cuda, "is_available", lambda: False)
    for harness in (nl.run, ef.run):
        with pytest.raises(RuntimeError, match="CUDA"):
            harness(steps=2, seeds=[1], out=tmp_path, text=TEXT, device="cuda")


def test_cpu_profiles_do_not_synchronize_cuda(monkeypatch):
    def unexpected(*args, **kwargs):
        raise AssertionError("CPU profiling tried to synchronize CUDA")
    monkeypatch.setattr(torch.cuda, "synchronize", unexpected)
    model = ef.build("baseline", 65)
    assert nl.measure_latency_ms(model, repeats=2) > 0
    assert nl.measure_training_peak_mib(model, batch_size=2) > 0


def test_saved_gpu_records_keep_their_original_hardware_when_merged(tmp_path, monkeypatch):
    original = json.loads((Path(__file__).parents[1] / "results/efficiency/results.json").read_text())
    hardware = {**original["hardware"], "device": "cuda", "gpu": "synthetic GPU metadata"}
    def unexpected(*args, **kwargs):
        raise AssertionError("merging records queried the current hardware")
    monkeypatch.setattr(ef, "hardware_record", unexpected)
    counts = {row["variant"]: row["stored_parameters"] for row in original["runs"]}
    merged = ef.summarize(original["runs"], 1500, [1, 2], counts, tmp_path, hardware=hardware)
    assert merged["hardware"] == hardware


@pytest.mark.skipif(not torch.cuda.is_available(), reason="CUDA not available")
@pytest.mark.parametrize("name", HISTORICAL)
def test_efficiency_variants_train_and_evaluate_on_cuda(name):
    teacher = ef.build("baseline", 65).eval() if name == "distill" else None
    model, info = ef.train_variant(name, TEXT, steps=3, seed=7, batch_size=2,
                                   eval_batches=2, teacher=teacher, device="cuda")
    assert next(model.parameters()).device.type == "cuda"
    assert math.isfinite(info["val_loss"])
    assert info["train_wall_time_s"] >= 0
    assert nl.measure_latency_ms(model, repeats=2) > 0
    if teacher is not None:
        assert next(teacher.parameters()).device.type == "cuda"
        assert all(p.grad is None for p in teacher.parameters())
    if name == "sparse-50":
        assert info["mlp_weight_sparsity"] >= 0.49


@pytest.mark.skipif(not torch.cuda.is_available(), reason="CUDA not available")
def test_nonlinear_cuda_run_profiles_final_checkpoint(tmp_path):
    result = nl.run(steps=2, seeds=[7], out=tmp_path, batch_size=2,
                    variants=["gated-multiplicative"], text=TEXT,
                    device="cuda", keep_best=False)
    assert result["hardware"]["device"].startswith("cuda")
    assert result["checkpoint_rule"] == "last"
    assert math.isfinite(result["runs"][0]["val_loss"])
    assert result["runs"][0]["train_step_memory_mib_estimate"] > 0
