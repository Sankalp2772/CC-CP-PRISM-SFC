"""Preliminary deterministic node-level eligibility and resource precheck."""

from __future__ import annotations

from typing import Dict

from src.application_model.models import ApplicationDAG
from src.infrastructure.models import InfrastructureSnapshot
from src.schedulers.interface import CandidatePlacement, LocalPrecheckResult


def local_node_precheck(
    candidate: CandidatePlacement,
    dag: ApplicationDAG,
    snapshot: InfrastructureSnapshot,
) -> LocalPrecheckResult:
    """Check assignment completeness, node availability, and node CPU/memory capacity.

    Note: Does NOT check global shared-link bandwidth or complete-chain SLOs
    (handled by OR-Tools CP-SAT in Phase 6.4).
    """
    violations = []
    if not candidate.complete or set(candidate.assignments.keys()) != set(dag.microservices.keys()):
        violations.append("INCOMPLETE_ASSIGNMENT")

    used_cpu: Dict[str, float] = {nid: 0.0 for nid in snapshot.nodes}
    used_mem: Dict[str, int] = {nid: 0 for nid in snapshot.nodes}

    for ms_id, node_id in candidate.assignments.items():
        if ms_id not in dag.microservices:
            violations.append(f"UNKNOWN_MS:{ms_id}")
            continue
        if node_id not in snapshot.nodes:
            violations.append(f"UNKNOWN_NODE:{node_id}")
            continue
        node = snapshot.nodes[node_id]
        if not node.available:
            violations.append(f"NODE_UNAVAILABLE:{node_id}")
        eligible = dag.microservices[ms_id].eligible_nodes
        if eligible is not None and node_id not in eligible:
            violations.append(f"NODE_INELIGIBLE:{ms_id}->{node_id}")
        demand = dag.microservices[ms_id].demand
        used_cpu[node_id] += demand.cpu_vcpu
        used_mem[node_id] += demand.memory_mb

    for nid, node in snapshot.nodes.items():
        if used_cpu[nid] > node.cpu_capacity_vcpu + 1e-9:
            violations.append(f"NODE_CPU_OVERFLOW:{nid}")
        if used_mem[nid] > node.memory_capacity_mb:
            violations.append(f"NODE_MEM_OVERFLOW:{nid}")

    return LocalPrecheckResult(locally_feasible=(len(violations) == 0), violations=violations)
