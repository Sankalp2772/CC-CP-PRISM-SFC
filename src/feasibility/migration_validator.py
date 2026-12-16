"""Migration feasibility validator (make-before-break headroom, bandwidth, hysteresis)."""

from __future__ import annotations

from typing import Dict, List

from src.application_model.models import ApplicationDAG
from src.feasibility.result_models import ConstraintViolation
from src.infrastructure.models import InfrastructureSnapshot


def validate_migration_feasibility(
    current_assignments: Dict[str, str],
    target_assignments: Dict[str, str],
    dag: ApplicationDAG,
    snapshot: InfrastructureSnapshot,
    current_chain_latency_ms: float,
    target_chain_latency_ms: float,
    hysteresis_min_improvement_ms: float = 5.0,
    migration_bandwidth_overhead_mbps: float = 20.0,
) -> tuple[bool, List[ConstraintViolation]]:
    """Validate make-before-break resource headroom, migration bandwidth, and hysteresis."""
    violations: List[ConstraintViolation] = []
    changed = [ms for ms in sorted(dag.microservices.keys()) if current_assignments.get(ms) != target_assignments.get(ms)]
    if not changed:
        return True, violations

    # Hysteresis check: prevent unnecessary rescheduling without sufficient latency gain
    if current_assignments and (current_chain_latency_ms - target_chain_latency_ms) < hysteresis_min_improvement_ms:
        violations.append(
            ConstraintViolation(
                category="MIGRATION_HEADROOM",
                entity_id="hysteresis",
                message=(
                    f"Latency improvement {current_chain_latency_ms - target_chain_latency_ms:.2f} ms "
                    f"< hysteresis threshold {hysteresis_min_improvement_ms:.2f} ms"
                ),
                observed_value=current_chain_latency_ms - target_chain_latency_ms,
                limit_value=hysteresis_min_improvement_ms,
            )
        )

    # Make-before-break: target node must have headroom for both existing + migrating pods
    cpu_peak: Dict[str, float] = {nid: 0.0 for nid in snapshot.nodes}
    mem_peak: Dict[str, float] = {nid: 0.0 for nid in snapshot.nodes}
    for ms_id, ms in dag.microservices.items():
        cur_n = current_assignments.get(ms_id)
        tgt_n = target_assignments.get(ms_id)
        if cur_n in cpu_peak:
            cpu_peak[cur_n] += ms.demand.cpu_vcpu
            mem_peak[cur_n] += ms.demand.memory_mb
        if tgt_n in cpu_peak and tgt_n != cur_n:
            cpu_peak[tgt_n] += ms.demand.cpu_vcpu
            mem_peak[tgt_n] += ms.demand.memory_mb

    for nid, node in sorted(snapshot.nodes.items()):
        if cpu_peak[nid] > node.cpu_capacity_vcpu + 1e-9:
            violations.append(
                ConstraintViolation(
                    category="MIGRATION_HEADROOM",
                    entity_id=nid,
                    message=f"Make-before-break CPU {cpu_peak[nid]:.2f} > {node.cpu_capacity_vcpu:.2f}",
                    observed_value=cpu_peak[nid],
                    limit_value=node.cpu_capacity_vcpu,
                )
            )
        if mem_peak[nid] > node.memory_capacity_mb + 1e-9:
            violations.append(
                ConstraintViolation(
                    category="MIGRATION_HEADROOM",
                    entity_id=nid,
                    message=f"Make-before-break memory {mem_peak[nid]:.2f} > {node.memory_capacity_mb:.2f}",
                    observed_value=mem_peak[nid],
                    limit_value=node.memory_capacity_mb,
                )
            )

    # Migration bandwidth check against available link capacity
    mig_bw = len(changed) * migration_bandwidth_overhead_mbps
    for lid, link in sorted(snapshot.links.items()):
        if link.available and (link.offered_traffic_mbps + mig_bw) > link.bandwidth_capacity_mbps + 1e-9:
            violations.append(
                ConstraintViolation(
                    category="MIGRATION_BANDWIDTH",
                    entity_id=lid,
                    message=f"Migration bandwidth {mig_bw:.2f} + existing {link.offered_traffic_mbps:.2f} > {link.bandwidth_capacity_mbps:.2f}",
                    observed_value=link.offered_traffic_mbps + mig_bw,
                    limit_value=link.bandwidth_capacity_mbps,
                )
            )

    return len(violations) == 0, violations
