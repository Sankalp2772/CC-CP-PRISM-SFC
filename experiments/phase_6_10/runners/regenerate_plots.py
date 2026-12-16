"""Regenerate aggregate tables and figures from saved Phase 6.10 raw JSON outputs."""

from __future__ import annotations

import json
import pathlib
import numpy as np


def regenerate_from_raw(out_root: str = "experiments/phase_6_10") -> dict:
    root = pathlib.Path(out_root)
    baseline = json.loads((root / "raw" / "baseline_comparison.json").read_text())
    scalability = json.loads((root / "raw" / "scalability.json").read_text())

    seeds = sorted(baseline.keys())
    methods = ["random", "B1", "B2", "B3", "B4", "B5", "MAPPO_det", "CentralizedPPO_det"]
    agg = {}
    for m in methods:
        lats = [baseline[s][m]["mean_latency_ms"] for s in seeds]
        rews = [baseline[s][m]["mean_episode_reward"] for s in seeds]
        feas = [baseline[s][m]["pre_repair_feasibility_rate"] for s in seeds]
        reps = [baseline[s][m]["repair_rate"] for s in seeds]
        agg[m] = {
            "mean_latency_ms": float(np.mean(lats)),
            "std_latency_ms": float(np.std(lats, ddof=1)) if len(lats) > 1 else 0.0,
            "mean_reward": float(np.mean(rews)),
            "std_reward": float(np.std(rews, ddof=1)) if len(rews) > 1 else 0.0,
            "mean_pre_repair_feasibility": float(np.mean(feas)),
            "mean_repair_rate": float(np.mean(reps)),
        }

    (root / "processed" / "aggregated_baselines.json").write_text(json.dumps(agg, indent=2))

    # Generate matplotlib figures if matplotlib is available
    try:
        import matplotlib.pyplot as plt

        plots_dir = root / "plots"
        plots_dir.mkdir(parents=True, exist_ok=True)

        # 1. Mean Latency Comparison
        fig, ax = plt.subplots(figsize=(9, 4.5))
        means = [agg[m]["mean_latency_ms"] for m in methods]
        stds = [agg[m]["std_latency_ms"] for m in methods]
        ax.bar(methods, means, yerr=stds, capsize=4, color="#2563eb")
        ax.set_ylabel("Mean Workflow Latency (ms)")
        ax.set_title("PRISM-SFC: Mean Workflow Latency Across 5 Seeds (42-46)")
        plt.xticks(rotation=25, ha="right")
        plt.tight_layout()
        fig.savefig(plots_dir / "baseline_latency_comparison.png", dpi=150)
        plt.close(fig)

        # 2. Scalability Curve
        fig, ax = plt.subplots(figsize=(7, 4))
        n_vals = [int(k) for k in sorted(scalability.keys(), key=int)]
        val_ms = [scalability[str(k)]["validation_time_ms"] for k in n_vals]
        ax.plot(n_vals, val_ms, marker="o", color="#16a34a", label="Global Validation (ms)")
        ax.set_xlabel("Number of Edge Worker Nodes")
        ax.set_ylabel("Time (ms)")
        ax.set_title("PRISM-SFC: Global Feasibility Validation Scalability")
        ax.legend()
        plt.tight_layout()
        fig.savefig(plots_dir / "scalability_validation_time.png", dpi=150)
        plt.close(fig)
    except ImportError:
        pass

    return agg


if __name__ == "__main__":
    regenerate_from_raw()
