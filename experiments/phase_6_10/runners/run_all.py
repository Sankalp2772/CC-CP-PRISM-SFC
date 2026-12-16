"""Reproducible Phase 6.10 experimental evaluation runner for PRISM-SFC."""

from __future__ import annotations

import json
import math
import pathlib
import platform
import sys
import time
from typing import Any, Dict, List
import numpy as np
import yaml

from src.application_model.ecommerce_dag import build_ecommerce_dag
from src.feasibility.bounded_repair import bounded_repair_placement
from src.feasibility.validator import validate_global_feasibility
from src.forecasting.telemetry_dataset import chronological_split, collect_dynamic_simulation_telemetry
from src.forecasting.evaluation import evaluate_forecaster, select_best_predictors
from src.forecasting.feature_engineering import build_supervised_dataset
from src.forecasting.training import train_xgboost_forecaster
from src.infrastructure.cluster_manager import ClusterManager
from src.infrastructure.models import EdgeNode, NetworkLink
from src.orchestration.orchestrator import IntegratedOrchestrator
from src.rl.centralized_training import train_centralized_ppo
from src.rl.common_evaluation import evaluate_method
from src.rl.training import train_mappo_smoke
from src.schedulers.benchmark import run_scheduler_benchmark
from src.schedulers.interface import SchedulerContext
from src.schedulers.pipeline import execute_with_feasibility_gate
from src.schedulers.registry import create_scheduler


def paired_summary(a: List[float], b: List[float]) -> Dict[str, float]:
    """Compute paired mean difference, std, and 95% t-interval (descriptive if n < 5)."""
    diffs = np.asarray(a, dtype=np.float64) - np.asarray(b, dtype=np.float64)
    n = len(diffs)
    mean_d = float(np.mean(diffs))
    std_d = float(np.std(diffs, ddof=1)) if n > 1 else 0.0
    se = std_d / math.sqrt(n) if n > 0 else 0.0
    t_crit = 2.776 if n == 5 else 2.0  # t_{0.975, df=4} = 2.776
    return {
        "n": float(n),
        "mean_diff": mean_d,
        "std_diff": std_d,
        "ci95_low": mean_d - t_crit * se,
        "ci95_high": mean_d + t_crit * se,
    }


def run_all_experiments(
    config_path: str = "experiments/phase_6_10/configs/experiment_suite.yaml",
    out_root: str = "experiments/phase_6_10",
) -> Dict[str, Any]:
    cfg = yaml.safe_load(pathlib.Path(config_path).read_text())
    root = pathlib.Path(out_root)
    for sub in ("raw", "processed", "plots", "reports"):
        (root / sub).mkdir(parents=True, exist_ok=True)

    seeds: List[int] = cfg["seeds"]
    es_off: int = cfg["eval_seed_offset"]

    # 1. Baseline & RL Comparison across 5 seeds
    baseline_raw: Dict[str, Any] = {}
    for s in seeds:
        es = s + es_off
        mappo, _, m_t = train_mappo_smoke(
            episodes=cfg["rl_train_episodes"], max_steps=cfg["rl_max_steps"], seed=s
        )
        cppo, _, c_t = train_centralized_ppo(
            episodes=cfg["rl_train_episodes"], max_steps=cfg["rl_max_steps"], seed=s
        )
        seed_res = {
            "mappo_train_time_s": m_t,
            "cppo_train_time_s": c_t,
            "random": evaluate_method("random", episodes=cfg["rl_eval_episodes"], max_steps=cfg["rl_max_steps"], seed=es),
            "B1": evaluate_method("B1", episodes=cfg["rl_eval_episodes"], max_steps=cfg["rl_max_steps"], seed=es),
            "B2": evaluate_method("B2", episodes=cfg["rl_eval_episodes"], max_steps=cfg["rl_max_steps"], seed=es),
            "B3": evaluate_method("B3", episodes=cfg["rl_eval_episodes"], max_steps=cfg["rl_max_steps"], seed=es),
            "B4": evaluate_method("B4", episodes=cfg["rl_eval_episodes"], max_steps=cfg["rl_max_steps"], seed=es),
            "B5": evaluate_method("B5", episodes=cfg["rl_eval_episodes"], max_steps=cfg["rl_max_steps"], seed=es),
            "MAPPO_det": evaluate_method("MAPPO", agent=mappo, episodes=cfg["rl_eval_episodes"], max_steps=cfg["rl_max_steps"], seed=es, deterministic=True),
            "CentralizedPPO_det": evaluate_method("CentralizedPPO", agent=cppo, episodes=cfg["rl_eval_episodes"], max_steps=cfg["rl_max_steps"], seed=es, deterministic=True),
        }
        baseline_raw[str(s)] = seed_res

    # 2. Workload-level sweep (B1-B5)
    workload_raw: Dict[str, Any] = {}
    for label, rps in cfg["workload_rates_rps"].items():
        workload_raw[label] = run_scheduler_benchmark("configs/default_scenario.yaml", arrival_rate_rps=rps)

    # 3. Forecasting evaluation (stationary vs bursty)
    forecast_raw: Dict[str, Any] = {}
    dag = build_ecommerce_dag()
    for mode in ("stationary", "bursty"):
        f_cluster = ClusterManager.from_yaml("configs/default_scenario.yaml")
        f_cluster.apply_placement({ms_id: "edge-node-04" for ms_id in dag.microservices}, dag)
        rate_fn = (lambda t: 25.0) if mode == "stationary" else (lambda t: 80.0 if 40.0 <= t <= 70.0 else 25.0)
        records = collect_dynamic_simulation_telemetry(
            cluster=f_cluster,
            arrival_rate_fn=rate_fn,
            duration_s=120.0,
            sampling_interval_s=1.0,
            workload_seed=42,
        )
        n_rec = len(records)
        train_rec, val_rec, test_rec = records[: int(0.6 * n_rec)], records[int(0.6 * n_rec) : int(0.8 * n_rec)], records[int(0.8 * n_rec) :]
        model, _ = train_xgboost_forecaster(train_rec, "configs/forecasting.yaml")
        val_sup = build_supervised_dataset(val_rec, lag_window=3, rolling_window=5, horizon_steps=5)
        test_sup = build_supervised_dataset(test_rec, lag_window=3, rolling_window=5, horizon_steps=5)
        forecast_raw[mode] = {
            "selected_predictors": select_best_predictors(model, val_sup),
            "test_metrics": evaluate_forecaster(model, test_sup),
        }

    # 4. Scalability evaluation (5, 10, 20 nodes)
    dag = build_ecommerce_dag()
    scalability_raw: Dict[str, Any] = {}
    for n_nodes in cfg["scalability_node_counts"]:
        base_cluster = ClusterManager.from_yaml("configs/default_scenario.yaml")
        snap = base_cluster.snapshot()
        nodes = dict(snap.nodes)
        links = dict(snap.links)
        for idx in range(6, n_nodes + 1):
            nid = f"edge-node-{idx:02d}"
            nodes[nid] = EdgeNode(
                node_id=nid,
                cpu_capacity_vcpu=8.0,
                memory_capacity_mb=16384,
                cpu_available_vcpu=8.0,
                memory_available_mb=16384,
                speed_factor=1.2,
                available=True,
            )
            prev_nid = f"edge-node-{idx-1:02d}"
            lid = f"link-{idx-1}-{idx}"
            links[lid] = NetworkLink(
                link_id=lid,
                source_node=prev_nid,
                target_node=nid,
                base_latency_ms=5.0,
                bandwidth_capacity_mbps=500.0,
                offered_traffic_mbps=0.0,
                queueing_delay_ms=0.0,
                available=True,
            )
        scaled_cluster = ClusterManager(nodes=list(nodes.values()), links=list(links.values()))
        s_snap = scaled_cluster.snapshot()
        ctx = SchedulerContext(dag=dag, snapshot=s_snap, telemetry={}, forecasts={}, arrival_rate_rps=25.0, current_time_s=0.0)
        adm = execute_with_feasibility_gate(create_scheduler("B4"), ctx, allow_repair=True)
        scalability_raw[str(n_nodes)] = {
            "num_nodes": n_nodes,
            "admitted": adm.admitted,
            "candidate_gen_time_ms": adm.candidate["decision_time_ms"],
            "validation_time_ms": adm.global_validation.validation_duration_ms,
        }

    # 5. Statistical summary (MAPPO_det vs B4, MAPPO_det vs CentralizedPPO_det)
    mappo_lats = [baseline_raw[str(s)]["MAPPO_det"]["mean_latency_ms"] for s in seeds]
    b4_lats = [baseline_raw[str(s)]["B4"]["mean_latency_ms"] for s in seeds]
    cppo_lats = [baseline_raw[str(s)]["CentralizedPPO_det"]["mean_latency_ms"] for s in seeds]
    stats_summary = {
        "MAPPO_det_vs_B4_latency_ms": paired_summary(mappo_lats, b4_lats),
        "MAPPO_det_vs_CentralizedPPO_det_latency_ms": paired_summary(mappo_lats, cppo_lats),
    }

    metadata = {
        "python_version": sys.version.split()[0],
        "platform": platform.platform(),
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "seeds": seeds,
    }

    (root / "raw" / "baseline_comparison.json").write_text(json.dumps(baseline_raw, indent=2))
    (root / "raw" / "workload_sweep.json").write_text(json.dumps(workload_raw, indent=2))
    (root / "raw" / "forecasting_eval.json").write_text(json.dumps(forecast_raw, indent=2))
    (root / "raw" / "scalability.json").write_text(json.dumps(scalability_raw, indent=2))
    (root / "processed" / "statistical_summary.json").write_text(json.dumps(stats_summary, indent=2))
    (root / "processed" / "metadata.json").write_text(json.dumps(metadata, indent=2))

    return {
        "baseline": baseline_raw,
        "workload": workload_raw,
        "forecast": forecast_raw,
        "scalability": scalability_raw,
        "stats": stats_summary,
    }


if __name__ == "__main__":
    run_all_experiments()
