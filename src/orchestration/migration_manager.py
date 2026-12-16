"""Simulation-level transactional migration manager with locking, versioning, and rollback."""

from __future__ import annotations

import threading
import time
from typing import Dict, Optional

from src.application_model.models import ApplicationDAG
from src.feasibility.migration_validator import validate_migration_feasibility
from src.infrastructure.cluster_manager import ClusterManager
from src.orchestration.events import MigrationRecord


class TransactionalMigrationManager:
    """Thread-safe, version-checked make-before-break placement commit and rollback."""

    def __init__(
        self,
        hysteresis_min_improvement_ms: float = 5.0,
        migration_bandwidth_overhead_mbps: float = 20.0,
    ) -> None:
        self._lock = threading.RLock()
        self.hysteresis_min_improvement_ms = hysteresis_min_improvement_ms
        self.migration_bandwidth_overhead_mbps = migration_bandwidth_overhead_mbps

    def execute_transaction(
        self,
        cluster: ClusterManager,
        dag: ApplicationDAG,
        target_assignments: Dict[str, str],
        expected_version: int,
        current_chain_latency_ms: float = 0.0,
        target_chain_latency_ms: float = 0.0,
        is_initial: bool = False,
        simulate_health_check_failure: bool = False,
    ) -> MigrationRecord:
        """Atomically commit target_assignments if version matches and checks pass; else rollback."""
        t0 = time.perf_counter()
        with self._lock:
            snap = cluster.snapshot()
            if snap.placement.version.version != expected_version:
                return MigrationRecord(
                    success=False,
                    rolled_back=True,
                    outcome="STALE_SNAPSHOT_REJECTED",
                    reason=(
                        f"Stale placement version {expected_version} != current "
                        f"{snap.placement.version.version}"
                    ),
                    migration_duration_ms=(time.perf_counter() - t0) * 1000.0,
                )

            current_assign = dict(snap.placement.assignments)
            moved = [
                ms for ms in sorted(dag.microservices.keys()) if current_assign.get(ms) != target_assignments.get(ms)
            ]

            if not is_initial and not moved:
                return MigrationRecord(
                    success=True,
                    rolled_back=False,
                    moved_microservices=[],
                    migration_count=0,
                    outcome="NO_OP",
                    reason="Target placement identical to current placement.",
                    migration_duration_ms=(time.perf_counter() - t0) * 1000.0,
                )

            if not is_initial:
                mig_ok, mig_viols = validate_migration_feasibility(
                    current_assignments=current_assign,
                    target_assignments=target_assignments,
                    dag=dag,
                    snapshot=snap,
                    current_chain_latency_ms=current_chain_latency_ms,
                    target_chain_latency_ms=target_chain_latency_ms,
                    hysteresis_min_improvement_ms=self.hysteresis_min_improvement_ms,
                    migration_bandwidth_overhead_mbps=self.migration_bandwidth_overhead_mbps,
                )
                if not mig_ok:
                    return MigrationRecord(
                        success=False,
                        rolled_back=True,
                        moved_microservices=moved,
                        migration_count=0,
                        outcome="MIGRATION_INFEASIBLE_ROLLBACK",
                        reason="; ".join(v.message for v in mig_viols),
                        migration_duration_ms=(time.perf_counter() - t0) * 1000.0,
                    )

            if simulate_health_check_failure:
                return MigrationRecord(
                    success=False,
                    rolled_back=True,
                    moved_microservices=moved,
                    migration_count=0,
                    outcome="HEALTH_CHECK_FAILED_ROLLBACK",
                    reason="Simulated destination readiness/health check failed; original placement preserved.",
                    migration_duration_ms=(time.perf_counter() - t0) * 1000.0,
                )

            # Atomic commit via ClusterManager.apply_placement
            try:
                cluster.apply_placement(target_assignments, dag)
            except Exception as exc:
                return MigrationRecord(
                    success=False,
                    rolled_back=True,
                    moved_microservices=moved,
                    migration_count=0,
                    outcome="COMMIT_FAILED_ROLLBACK",
                    reason=f"ClusterManager.apply_placement rejected commit: {exc}; original placement preserved.",
                    migration_duration_ms=(time.perf_counter() - t0) * 1000.0,
                )

            return MigrationRecord(
                success=True,
                rolled_back=False,
                moved_microservices=moved,
                migration_count=len(moved),
                migration_duration_ms=(time.perf_counter() - t0) * 1000.0,
                migration_overhead_mbps=len(moved) * self.migration_bandwidth_overhead_mbps if not is_initial else 0.0,
                outcome="COMMITTED",
                reason="Placement committed atomically.",
            )
