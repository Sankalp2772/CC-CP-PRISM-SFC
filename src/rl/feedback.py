"""Execution feedback and efficiency-only reward calculation (hard constraints enforced by OR-Tools)."""

from __future__ import annotations

from typing import Dict, Literal
import numpy as np

from src.application_model.models import ApplicationDAG
from src.infrastructure.models import InfrastructureSnapshot

ExecutionOutcome = Literal[
    "ORIGINAL_FEASIBLE",
    "REPAIRED_FEASIBLE",
    "REJECTED",
    "FAILED_MIGRATION",
]


def compute_efficiency_reward(
    outcome: ExecutionOutcome,
    executed_assignments: Dict[str, str] | None,
    previous_assignments: Dict[str, str] | None,
    workflow_latencies_ms: Dict[str, float],
    dag: ApplicationDAG,
    snapshot: InfrastructureSnapshot,
    weights: Dict[str, float] | None = None,
) -> float:
    """Compute efficiency reward for executed placement; rejected candidates receive 0.0."""
    if outcome in ("REJECTED", "FAILED_MIGRATION") or not executed_assignments:
        return 0.0

    w = weights or {
        "latency": 1.0,
        "imbalance": 0.5,
        "congestion": 0.5,
        "migration": 0.2,
        "stability": 0.1,
    }

    # Weighted workflow latency normalized by SLO
    lat_ratios = []
    for wf_id, wf in dag.workflows.items():
        lat = workflow_latencies_ms.get(wf_id, wf.slo.slo_ms)
        lat_ratios.append(wf.selection_probability * (lat / max(1e-6, wf.slo.slo_ms)))
    mean_lat_ratio = float(sum(lat_ratios))

    # CPU imbalance std across available nodes
    cpu_used = {nid: 0.0 for nid in snapshot.nodes}
    for ms_id, nid in executed_assignments.items():
        if nid in cpu_used:
            cpu_used[nid] += dag.microservices[ms_id].demand.cpu_vcpu
    utils = [
        cpu_used[nid] / max(1e-6, n.cpu_capacity_vcpu)
        for nid, n in snapshot.nodes.items()
        if n.available
    ]
    imbalance = float(np.std(utils)) if utils else 0.0

    # Mean link utilization
    link_utils = [
        l.offered_traffic_mbps / max(1e-6, l.bandwidth_capacity_mbps)
        for l in snapshot.links.values()
        if l.available
    ]
    congestion = float(np.mean(link_utils)) if link_utils else 0.0

    # Migration & stability
    if previous_assignments:
        changed = sum(
            1 for ms_id in dag.microservices if previous_assignments.get(ms_id) != executed_assignments.get(ms_id)
        )
        mig_frac = changed / float(len(dag.microservices))
    else:
        mig_frac = 0.0
    stability = 1.0 - mig_frac

    reward = (
        1.0
        - w["latency"] * mean_lat_ratio
        - w["imbalance"] * imbalance
        - w["congestion"] * congestion
        - w["migration"] * mig_frac
        + w["stability"] * stability
    )
    return float(reward)
