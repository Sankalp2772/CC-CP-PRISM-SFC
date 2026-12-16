"""Targeted Phase 6.10 evidence-completion runner (per-workflow, migration, robustness, ablations)."""

from __future__ import annotations

import json
import pathlib
from typing import Any, Dict, List
import numpy as np

from src.application_model.ecommerce_dag import build_ecommerce_dag
from src.feasibility.bounded_repair import bounded_repair_placement
from src.feasibility.validator import validate_global_feasibility
from src.forecasting.inference import NetworkForecastResult
from src.infrastructure.cluster_manager import ClusterManager
from src.orchestration.orchestrator import IntegratedOrchestrator
from src.rl.centralized_training import train_centralized_ppo
from src.rl.environment import PrismSfcEnv
from src.rl.training import train_mappo_smoke
from src.schedulers.interface import SchedulerContext
from src.schedulers.pipeline import execute_with_feasibility_gate
from src.schedulers.registry import create_scheduler


def run_per_workflow_eval(out_dir: pathlib.Path) -> Dict[str, Any]:
    """Evaluate B1, B3, B4, B5, MAPPO, CentralizedPPO per workflow (Browsing, Order, Payment)."""
    dag = build_ecommerce_dag()
    mappo, _, _ = train_mappo_smoke(episodes=5, max_steps=6, seed=42)
    cppo, _, _ = train_centralized_ppo(episodes=5, max_steps=6, seed=42)

    methods = ["B1", "B3", "B4", "B5", "MAPPO", "CentralizedPPO"]
    results: Dict[str, Any] = {}
    env = PrismSfcEnv(max_steps=10, seed=1042)

    for m in methods:
        wf_samples: Dict[str, List[float]] = {wf_id: [] for wf_id in dag.workflows}
        wf_viols: Dict[str, int] = {wf_id: 0 for wf_id in dag.workflows}
        for ep in range(2):
            obs, info = env.reset(seed=1042 + ep)
            done = False
            while not done:
                snap = env.cluster.snapshot()
                if m in ("B1", "B3", "B4", "B5"):
                    ctx = SchedulerContext(
                        dag=dag, snapshot=snap, telemetry={}, forecasts={},
                        arrival_rate_rps=env.arrival_rate_rps, current_time_s=float(env.step_count),
                    )
                    adm = execute_with_feasibility_gate(create_scheduler(m), ctx, allow_repair=True)
                    n_idx = {nid: idx for idx, nid in enumerate(sorted(snap.nodes.keys()))}
                    ms_ids = sorted(dag.microservices.keys())
                    assign = adm.final_assignments or adm.candidate["assignments"]
                    act = np.array([n_idx[assign[ms]] for ms in ms_ids], dtype=np.int64)
                elif m == "MAPPO":
                    act, _, _ = mappo.select_action(obs, info["global_state"], info["action_mask"], deterministic=True)
                else:
                    act, _, _ = cppo.select_action(info["global_state"], info["action_mask"], deterministic=True)
                obs, _, term, trunc, info = env.step(act)
                done = term or trunc
                for wf_id, lat in info["workflow_latencies_ms"].items():
                    wf_samples[wf_id].append(float(lat))
                    if lat > dag.workflows[wf_id].slo.slo_ms:
                        wf_viols[wf_id] += 1

        results[m] = {
            wf_id: {
                "slo_threshold_ms": dag.workflows[wf_id].slo.slo_ms,
                "sample_count": len(wf_samples[wf_id]),
                "mean_ms": float(np.mean(wf_samples[wf_id])) if wf_samples[wf_id] else 0.0,
                "p50_ms": float(np.percentile(wf_samples[wf_id], 50)) if wf_samples[wf_id] else 0.0,
                "p95_ms": float(np.percentile(wf_samples[wf_id], 95)) if len(wf_samples[wf_id]) >= 5 else None,
                "violation_count": wf_viols[wf_id],
                "violation_rate": wf_viols[wf_id] / max(1, len(wf_samples[wf_id])),
            }
            for wf_id in sorted(dag.workflows.keys())
        }

    (out_dir / "per_workflow_results.json").write_text(json.dumps(results, indent=2))
    return results


def run_migration_and_robustness(out_dir: pathlib.Path) -> None:
    """Run targeted migration and robustness scenarios from Phase 6.7 orchestrator."""
    dag = build_ecommerce_dag()

    # Migration scenarios
    orch = IntegratedOrchestrator(cluster=ClusterManager.from_yaml("configs/default_scenario.yaml"), dag=dag, scheduler_name="B4")
    ev_init = orch.initial_placement(arrival_rate_rps=25.0, current_time_s=0.0)
    ev_noop = orch.reschedule("PERIODIC_CHECK", arrival_rate_rps=25.0, current_time_s=15.0)
    ev_work = orch.reschedule("WORKLOAD_INCREASE", arrival_rate_rps=75.0, current_time_s=30.0)
    ev_rb = orch.reschedule("WORKLOAD_INCREASE", arrival_rate_rps=80.0, current_time_s=45.0, force=True, simulate_health_check_failure=True)

    mig_data = {
        "initial_placement": ev_init.model_dump(),
        "noop_suppression": ev_noop.model_dump(),
        "workload_reschedule": ev_work.model_dump(),
        "failed_migration_rollback": ev_rb.model_dump(),
    }
    (out_dir / "migration_results.json").write_text(json.dumps(mig_data, indent=2))

    # Robustness scenarios
    orch_rob = IntegratedOrchestrator(cluster=ClusterManager.from_yaml("configs/default_scenario.yaml"), dag=dag, scheduler_name="B4")
    orch_rob.initial_placement(arrival_rate_rps=25.0, current_time_s=0.0)
    orch_rob.cluster.set_node_availability("edge-node-04", False)
    ev_node_fail = orch_rob.reschedule("NODE_FAILURE", arrival_rate_rps=25.0, current_time_s=15.0)

    orch_infeas = IntegratedOrchestrator(
        cluster=ClusterManager.from_yaml("configs/default_scenario.yaml"),
        dag=dag, scheduler_name="B4", slo_safety_margin_ms=500.0,
    )
    ev_infeas = orch_infeas.initial_placement(arrival_rate_rps=25.0)

    rob_data = {
        "node_failure_recovery": ev_node_fail.model_dump(),
        "infeasible_safe_fallback": ev_infeas.model_dump(),
    }
    (out_dir / "robustness_results.json").write_text(json.dumps(rob_data, indent=2))


def run_ablations(out_dir: pathlib.Path) -> None:
    """Run forecasting scheduling ablation and repair/scheduler ablations."""
    dag = build_ecommerce_dag()
    snap = ClusterManager.from_yaml("configs/default_scenario.yaml").snapshot()

    # 1. Forecasting scheduling ablation (B4 no forecast vs B5 persistence)
    ctx_no_f = SchedulerContext(dag=dag, snapshot=snap, telemetry={}, forecasts={}, arrival_rate_rps=25.0, current_time_s=0.0)
    adm_b4 = execute_with_feasibility_gate(create_scheduler("B4"), ctx_no_f, allow_repair=True)
    adm_b5 = execute_with_feasibility_gate(create_scheduler("B5"), ctx_no_f, allow_repair=True)
    f_ablation = {
        "B4_forecasting_disabled": {
            "admitted": adm_b4.admitted,
            "mean_latency_ms": float(np.mean(list(adm_b4.global_validation.workflow_latencies_ms.values()))),
            "solver_time_ms": adm_b4.global_validation.validation_duration_ms,
        },
        "B5_validation_selected_persistence": {
            "admitted": adm_b5.admitted,
            "mean_latency_ms": float(np.mean(list(adm_b5.global_validation.workflow_latencies_ms.values()))),
            "solver_time_ms": adm_b5.global_validation.validation_duration_ms,
        },
    }
    (out_dir / "forecasting_scheduling_ablation.json").write_text(json.dumps(f_ablation, indent=2))

    # 2. Repair disabled vs enabled on infeasible candidate
    bad_assign = {ms_id: "edge-node-05" for ms_id in dag.microservices}
    val_only = validate_global_feasibility(bad_assign, dag, snap, arrival_rate_rps=25.0)
    rep_on = bounded_repair_placement(bad_assign, dag, snap, arrival_rate_rps=25.0)
    ablation = {
        "repair_disabled": {"feasible": val_only.feasible, "violations": len(val_only.violations)},
        "repair_enabled": {"repaired": rep_on.repaired, "hamming_distance": rep_on.hamming_distance, "solver_status": rep_on.solver_status},
    }
    (out_dir / "ablation_results.json").write_text(json.dumps(ablation, indent=2))


if __name__ == "__main__":
    raw_dir = pathlib.Path("experiments/phase_6_10/raw")
    raw_dir.mkdir(parents=True, exist_ok=True)
    run_per_workflow_eval(raw_dir)
    run_migration_and_robustness(raw_dir)
    run_ablations(raw_dir)
