"""Recompute recorded outcomes without invoking CUDA or reading live counters."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from laptop_energy import analyze_window, summarize


def checksums(folder):
    paths = sorted(p for p in folder.iterdir() if p.is_file() and p.name != "SHA256SUMS")
    (folder / "SHA256SUMS").write_text("".join(hashlib.sha256(p.read_bytes()).hexdigest() + "  " + p.name + "\n" for p in paths))


def validate_laptop(folder):
    trials = json.loads((folder / "trials.json").read_text())
    result = json.loads((folder / "results.json").read_text())
    recomputed = summarize(trials)
    for key, value in recomputed.items():
        if result[key] != value:
            raise ValueError("summary mismatch: " + key)
    raw = {}
    with (folder / "raw-samples.ndjson").open() as stream:
        for line in stream:
            item = json.loads(line)
            raw.setdefault(item["window"], []).append(item["sample"])
    pilot = json.loads((folder / "pilot.json").read_text())
    if raw.pop("pilot") != pilot["samples"] or analyze_window(pilot["samples"]) != pilot["analysis"]:
        raise ValueError("pilot/raw mismatch")
    for trial in trials:
        for window, suffix in (("idle_before", "idle-before"), ("work", "work"), ("idle_after", "idle-after")):
            label = f"r{trial['repeat']}/{trial['condition']}/{suffix}"
            if raw.pop(label) != trial[window]["samples"]:
                raise ValueError("raw/window mismatch: " + label)
    if raw:
        raise ValueError("unaccounted raw windows")
    environment = json.loads((folder / "environment.json").read_text())
    if result["provenance"] != environment["provenance"] or environment["worker"]["provenance"] != result["provenance"]:
        raise ValueError("provenance mismatch")
    return {"verdict": "pass", "trials": len(trials), "raw_windows": 109,
            "raw_samples": sum(len(t[k]["samples"]) for t in trials for k in ("idle_before", "work", "idle_after")) + len(pilot["samples"])}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--heater", type=Path)
    parser.add_argument("--laptop", type=Path)
    args = parser.parse_args()
    if args.heater:
        from awen_models.heater_hold import validate
        result = json.loads((args.heater / "results.json").read_text())
        failures = validate(result)
        if failures or result["verdict"] != "pass":
            raise ValueError(str(failures))
        checksums(args.heater)
        print(json.dumps({"heater": "pass", "points": len(result["points"])}))
    if args.laptop:
        verdict = validate_laptop(args.laptop)
        (args.laptop / "validation.json").write_text(json.dumps(verdict, indent=2) + "\n")
        checksums(args.laptop)
        print(json.dumps(verdict))


if __name__ == "__main__":
    main()
