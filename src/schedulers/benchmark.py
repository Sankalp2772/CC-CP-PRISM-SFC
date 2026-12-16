"""Reproducible comparative benchmark harness for B1-B5 heuristic schedulers."""

from __future__ import annotations

from typing import Dict, List
import numpy as np

from src.application_model.ecommerce_dag import build_ecommerce_dag
from src.forecasting.inference import NetworkForecastResult
from src.infrastructure.cluster_manager import ClusterManager
from src.infrastructure.models import NetworkTelemetry
from src.schedulers.heuristics import estimate_chain_latency_ms
from src.schedulers.interface import SchedulerContext
from src.schedulers.precheck import local_node_precheck
from src.schedulers.registry import create_scheduler


def run_scheduler_benchmark(
    config_path: str,
    scheduler_names: List[str] | None = None,
    arrival_rate_rps: float = 25.0,
    forecasts: Dict[str, NetworkForecastResult] | None = None,
    telemetry: Dict[str, NetworkTelemetry] | None = None,
) -> Dict[str, dict]:
    """Evaluate B1-B5 on identical immutable snapshot, DAG, telemetry, and forecasts."""
    names = scheduler_names or ["B1", "B2", "B3", "B4", "B5"]
    dag = build_ecommerce_dag()
    cluster = ClusterManager.from_yaml(config_path)
    snap = cluster.snapshot()
    prev_assignments = snap.placement.assignments

    ctx = SchedulerContext(
        dag=dag,
        snapshot=snap,
        telemetry=telemetry or {},
        forecasts=forecasts or {},
        arrival_rate_rps=arrival_rate_rps,
        current_time_s=0.0,
    )

    results: Dict[str, dict] = {}
    for name in names:
        sched = create_scheduler(name)
        cand = sched.schedule(ctx)
        pre = local_node_precheck(cand, dag, snap)

        # Compute node CPU/memory utilization and imbalance
        used_cpu = {nid: 0.0 for nid in snap.nodes}
        used_mem = {nid: 0 for nid in snap.nodes}
        for ms_id, nid in cand.assignments.items():
            if nid in used_cpu:
                used_cpu[nid] += dag.microservices[ms_id].demand.cpu_vcpu
                used_mem[nid] += dag.microservices[ms_id].demand.memory_mb

        cpu_utils = [used_cpu[nid] / snap.nodes[nid].cpu_capacity_vcpu for nid in snap.nodes]
        mem_utils = [used_mem[nid] / snap.nodes[nid].memory_capacity_mb for nid in snap.nodes]
        changed = sum(1 for ms_id, nid in cand.assignments.items() if prev_assignments.get(ms_id) != nid)

        results[name] = {
            "scheduler_id": cand.scheduler_id,
            "decision_time_ms": cand.decision_time_ms,
            "locally_feasible": pre.locally_feasible,
            "mean_cpu_utilization": float(np.mean(cpu_utils)),
            "mean_mem_utilization": float(np.mean(mem_utils)),
            "placement_imbalance_cpu_std": float(np.std(cpu_utils)),
            "predicted_chain_latency_ms": estimate_chain_latency_ms(cand.assignments, ctx, use_forecast=(name == "B5")),
            "changed_assignments": changed,
        }
    return results
