"""Run one fixed preregistered GPU ablation; fail preflight before training."""
from __future__ import annotations

import argparse
import datetime
import json
import os
import subprocess
from pathlib import Path

import torch

from validate import ROOT, SPEC, SPEC_PATH, inputs, require, sha, validate


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--registration", choices=["e042", "e043"], required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    require(torch.cuda.is_available(), "registered CUDA device unavailable")
    require(os.environ.get("NVIDIA_TF32_OVERRIDE") == "0", "TF32 override must be zero")
    require(os.environ.get("CUBLAS_WORKSPACE_CONFIG") == ":4096:8", "registered CUBLAS workspace")
    torch.set_num_threads(2)
    torch.set_float32_matmul_precision("highest")
    torch.use_deterministic_algorithms(True, warn_only=True)
    checks = inputs()
    from awen_models import efficiency, nonlinear
    from awen_models.data import TINY_SHAKESPEARE, download_tiny_shakespeare
    from awen_models.train import hardware_record
    study = SPEC["experiments"][args.registration]
    anchor = json.loads((ROOT / study["anchor"]).read_text())
    corpus = download_tiny_shakespeare()
    require(TINY_SHAKESPEARE["sha256"] == SPEC["dataset_sha256"], "dataset digest")
    require(len(corpus) == 1115394 and len(set(corpus)) == 65, "dataset shape")
    if args.registration == "e042":
        counts = nonlinear.check_parameter_budget(65)
    else:
        counts = efficiency.check_budget(65)
        efficiency.load_teacher(corpus)  # validates bundled tokenizer and split, before training
    parameter_key = "parameters" if args.registration == "e042" else "stored_parameters"
    for name in study["variants"]:
        require(counts[name] == anchor["summary"][name][parameter_key], "parameter preflight: " + name)
        if args.registration == "e043":
            require(efficiency.macs_per_token(efficiency.build(name, 65), 128) ==
                    anchor["summary"][name]["macs_per_token_at_full_context"], "MAC preflight: " + name)
    args.out.mkdir(parents=True, exist_ok=True)
    require(not (args.out / "results.json").exists(), "retain existing results; choose a new output directory")
    provenance = {
        "utc_before_training": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "run_commit": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
        "registration_commit": subprocess.check_output(["git", "log", "-1", "--format=%H", "--", str(SPEC_PATH)], cwd=ROOT, text=True).strip(),
        "registration_spec_sha256": sha(SPEC_PATH), "input_checks": checks,
        "runner_sha256": sha(Path(__file__)), "validator_sha256": sha(Path(__file__).with_name("validate.py")),
        "hardware": hardware_record(torch.device("cuda")), "cuda_runtime": torch.version.cuda,
        "capability": list(torch.cuda.get_device_capability()), "dataset_sha256": SPEC["dataset_sha256"],
        "matmul_precision": torch.get_float32_matmul_precision(),
        "deterministic_algorithms": torch.are_deterministic_algorithms_enabled(),
        "deterministic_warn_only": torch.is_deterministic_algorithms_warn_only_enabled(),
        "tf32_override": os.environ["NVIDIA_TF32_OVERRIDE"],
        "cublas_workspace_config": os.environ["CUBLAS_WORKSPACE_CONFIG"],
    }
    (args.out / "preflight.json").write_text(json.dumps(provenance, indent=2) + "\n")
    print(json.dumps({"registration": args.registration, "preflight": "pass", "networks": len(study["variants"]) * 3}), flush=True)
    if args.registration == "e042":
        report = nonlinear.run(1500, [1, 2, 3], args.out, batch_size=32,
                               variants=study["variants"], device="cuda", keep_best=False)
    else:
        report = efficiency.run(1500, [1, 2, 3], args.out,
                                variants=study["variants"], device="cuda")
    try:
        verdict = validate(report, anchor, args.registration)
    except (ValueError, KeyError, TypeError) as exc:
        verdict = {"version": "awen.three-seed-ablation-verdict.v1", "registration": args.registration,
                   "mechanical_verdict": "fail", "reason": str(exc)}
    verdict["provenance"] = provenance
    verdict["utc_after_training"] = datetime.datetime.now(datetime.timezone.utc).isoformat()
    (args.out / "verdict.json").write_text(json.dumps(verdict, indent=2) + "\n")
    print(json.dumps({k:v for k,v in verdict.items() if k != "provenance"}, indent=2), flush=True)
    require(verdict["mechanical_verdict"] == "pass", "mechanical verdict failed")


if __name__ == "__main__":
    main()
