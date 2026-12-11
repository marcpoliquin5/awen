"""Fixed-input preflight and mechanical checks for E-042 / E-043."""
from __future__ import annotations

import hashlib
import json
import math
import statistics
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SPEC_PATH = Path(__file__).with_name("registration-inputs.json")
SPEC = json.loads(SPEC_PATH.read_text())
T95_DF2 = 4.302652729911275


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inputs():
    checks = {}
    for pin in SPEC["pins"]:
        path = pin["path"]
        if pin["role"] == "historical algorithm reference":
            blob = subprocess.check_output(["git", "show", SPEC["base_commit"] + ":" + path], cwd=ROOT)
            digest = hashlib.sha256(blob).hexdigest()
        else:
            digest = sha(ROOT / path)
        require(digest == pin["sha256"], "input mismatch: " + path)
        checks[path] = {"role": pin["role"], "registered_sha256": digest, "current_sha256": sha(ROOT / path)}
    code = [p["path"] for p in SPEC["pins"]] + [str(Path(__file__).relative_to(ROOT)),
            str(Path(__file__).with_name("run.py").relative_to(ROOT)), str(SPEC_PATH.relative_to(ROOT))]
    dirty = subprocess.check_output(["git", "status", "--porcelain", "--", *code], cwd=ROOT, text=True)
    require(not dirty, "dirty experiment source/input")
    return checks


def contrast(gains):
    mean = statistics.mean(gains)
    sd = statistics.stdev(gains)
    half = T95_DF2 * sd / math.sqrt(3)
    return {"gains_by_seed": dict(zip(map(str, SPEC["seeds"]), gains)),
            "mean": mean, "sample_sd": sd, "ci95_t_df2": [mean - half, mean + half]}


def validate(report, anchor, registration):
    study = SPEC["experiments"][registration]
    names, seeds = study["variants"], SPEC["seeds"]
    require(report["harness"] == study["harness"], "harness")
    require(report["dataset"] == anchor["dataset"], "dataset anchor")
    require(report["steps"] == anchor["steps"] == SPEC["steps"], "training steps")
    require(report["batch_size"] == anchor["batch_size"] == SPEC["batch_size"], "batch size")
    require(report["seeds"] == seeds, "seed grid")
    require(report["hardware"]["device"].startswith("cuda"), "CUDA execution required")
    require(report["parameter_tolerance"] == anchor["parameter_tolerance"] == 0.03, "parameter budget")
    if registration == "e042":
        require(report["variants"] == anchor["variants"], "architecture anchor")
        require(report["checkpoint_rule"] == "last", "final checkpoint selection")
    parameter_key = "parameters" if registration == "e042" else "stored_parameters"
    require(len(report["runs"]) == len(names) * 3, "run count")
    indexed = {}
    for row in report["runs"]:
        name, seed = row["variant"], row["seed"]
        require(name in names and seed in seeds, "unexpected run")
        require((name, seed) not in indexed, "duplicate run")
        old = anchor["summary"][name]
        require(row[parameter_key] == old[parameter_key], "parameter anchor")
        require(abs(row[parameter_key] - anchor["summary"][study["baseline"]][parameter_key]) /
                anchor["summary"][study["baseline"]][parameter_key] <= 0.03, "parameter tolerance")
        for key in ("val_loss", "forward_latency_ms_b1", "train_wall_time_s"):
            require(math.isfinite(row[key]) and row[key] >= 0, "invalid " + key)
        if registration == "e042":
            require(math.isfinite(row["train_loss"]) and row["train_loss"] >= 0, "invalid train loss")
        if registration == "e043":
            require(row["macs_per_token_at_full_context"] == old["macs_per_token_at_full_context"], "MAC anchor")
            require(abs(row["weight_memory_kib"] - old["weight_memory_kib"]) <= 0.051, "packed-value memory anchor")
        else:
            require(math.isfinite(row["train_step_memory_mib_estimate"]) and
                    row["train_step_memory_mib_estimate"] >= 0, "memory estimate")
        indexed[name, seed] = row
    require(set(indexed) == {(name, seed) for name in names for seed in seeds}, "grid coverage")
    for name in names:
        rows = [indexed[name, seed] for seed in seeds]
        losses = [row["val_loss"] for row in rows]
        summary = report["summary"][name]
        for key, expected, tolerance in [
            ("val_loss_mean", statistics.mean(losses), 0.000051),
            ("val_loss_stdev", statistics.stdev(losses), 0.000051),
            ("forward_latency_ms_b1_mean", statistics.mean(r["forward_latency_ms_b1"] for r in rows), 0.00051),
        ]:
            require(math.isfinite(summary[key]) and abs(summary[key] - expected) <= tolerance, "summary " + key)
    contrasts = {name: contrast([indexed[study["baseline"], seed]["val_loss"] -
                                 indexed[name, seed]["val_loss"] for seed in seeds])
                 for name in names if name != study["baseline"]}
    primary = contrasts[study["primary"]]
    kept = all(g > 0 for g in primary["gains_by_seed"].values()) and primary["ci95_t_df2"][0] > 0
    return {"version": "awen.three-seed-ablation-verdict.v1", "registration": registration,
            "mechanical_verdict": "pass", "networks": len(indexed), "P1": "kept" if kept else "not kept",
            "primary_variant": study["primary"], "paired_loss_contrasts_nats_per_char": contrasts,
            "historical_loss_means": {name: anchor["summary"][name]["val_loss_mean"] for name in names}}
