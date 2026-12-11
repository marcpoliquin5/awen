"""Descriptive plots with separate accounting and telemetry boundaries."""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def heater(folder):
    result = json.loads((folder / "results.json").read_text())
    points = [p for p in result["points"] if p["id"]["d"] == 1024 and p["id"]["tile_k"] == 64
              and p["id"]["phase_pi"] == .5 and p["id"]["power_corner"] == "typical"]
    fig, ax = plt.subplots(figsize=(8, 5), layout="constrained")
    corrected = "corrected" in result["version"]
    for label, selected in (("Hold: fixed residence 1 ms", [p for p in points if p["id"]["schedule"] == {"kind": "fixed_residence", "residence_s": .001}]),
                             ("Hold: fixed rate 1e6 positions/s, duty 1", [p for p in points if p["id"]["schedule"].get("q_positions_per_s") == 1e6 and p["id"]["schedule"].get("duty") == 1])):
        selected.sort(key=lambda p: p["id"]["positions"])
        ax.loglog([p["id"]["positions"] for p in selected], [p["continuous_heater_hold"]["J_per_MAC"] for p in selected], "o-", label=label)
    for tx in ("dml_laser", "modulator_eo"):
        baselines = sorted((p for p in result["baselines"] if p["d"] == 1024 and p["tile_k"] == 64), key=lambda p: p["positions"])
        ax.loglog([p["positions"] for p in baselines], [p["by_transmitter"][tx]["max_J_per_mac"] for p in baselines], "x--", label=("Corrected legacy upper: " if corrected else "Legacy upper: ") + tx)
    ax.set(xlabel="Positions per weight load", ylabel="J per MAC (scenario)",
           title="Hypothetical resident scalar-heater bank, d=1024, tile=64\nH=M; mean phase 0.5 pi; existing typical P_pi")
    ax.grid(alpha=.2)
    ax.legend(fontsize=8)
    fig.savefig(folder / "hold-scenarios.png", dpi=160)
    plt.close(fig)


def laptop(folder):
    result = json.loads((folder / "results.json").read_text())
    from protocol import CONDITIONS
    groups = [(CONDITIONS[:9], "gross_J_per_MAC", "NVML counter J/MAC"),
              (CONDITIONS[9:11], "gross_J_per_input_position", "NVML counter J/input-position"),
              (CONDITIONS[11:], "gross_J_per_new_token", "NVML counter J/new-token")]
    fig, axes = plt.subplots(1, 3, figsize=(14, 5), layout="constrained", gridspec_kw={"width_ratios": [3, 1.3, 1]})
    for ax, (conditions, metric, label) in zip(axes, groups):
        for i, condition in enumerate(conditions):
            stats = result["by_condition"][condition][metric]
            ax.scatter([i] * 3, stats["values"], s=20, alpha=.7)
            ax.scatter([i], [stats["mean"]], marker="_", s=180, c="black")
        ax.set_xticks(range(len(conditions)), [c.removeprefix("gemm-") for c in conditions], rotation=70, ha="right")
        ax.set_ylabel(label)
        ax.set_yscale("log")
        ax.grid(axis="y", alpha=.2)
    fig.suptitle("E-045: cumulative-counter readouts; absolute energy UNVALIDATED\nCounter and power telemetry disagree, especially early windows; all data retained\nThree time windows per condition; black marks = means; no independent calibration", fontsize=10)
    fig.savefig(folder / "gpu-device-energy.png", dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--heater", type=Path)
    parser.add_argument("--laptop", type=Path)
    args = parser.parse_args()
    if args.heater:
        heater(args.heater)
    if args.laptop:
        laptop(args.laptop)
