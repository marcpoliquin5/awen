"""Render registered paired contrasts from saved verdicts, without retraining."""
import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    verdict = json.loads((args.out / "verdict.json").read_text())
    contrasts = verdict["paired_loss_contrasts_nats_per_char"]
    fig, ax = plt.subplots(figsize=(9, max(3.3, len(contrasts) * 0.5 + 1.5)), dpi=150)
    labels = []
    for y, (name, row) in enumerate(contrasts.items()):
        labels.append(name + (" (primary)" if name == verdict["primary_variant"] else ""))
        gains = list(row["gains_by_seed"].values())
        ax.scatter(gains, [y - 0.10, y, y + 0.10], color="#64748b", alpha=0.65, s=18, zorder=3)
        mean = row["mean"]
        lo, hi = row["ci95_t_df2"]
        ax.errorbar(mean, y, xerr=[[mean - lo], [hi - mean]], fmt="o", color="#2563eb",
                    capsize=4, markersize=5, linewidth=1.6, zorder=4)
    ax.axvline(0, color="#334155", linewidth=1)
    ax.set_yticks(range(len(labels)), labels)
    ax.invert_yaxis()
    ax.set_xlabel("baseline loss minus variant loss (nats/character); positive = lower loss")
    ax.set_title(verdict["registration"].upper().replace("E", "E-") + ": three-seed GPU ablation contrasts")
    ax.grid(axis="x", alpha=0.2)
    fig.text(0.5, 0.012, "Dots: individual seed pairs. Bars: paired Student t 95% interval, df=2. Secondary contrasts are descriptive.",
             ha="center", fontsize=8)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(args.out / "paired_loss.png")
    plt.close(fig)


if __name__ == "__main__":
    main()
