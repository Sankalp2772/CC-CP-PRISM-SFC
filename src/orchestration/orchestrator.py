"""Central Integrated Scheduling Orchestrator for PRISM-SFC."""

from __future__ import annotations

import threading
import time
import uuid
from typing import Dict, List, Optional
import numpy as np

from src.application_model.models import ApplicationDAG
from src.feasibility.bounded_repair import bounded_repair_placement
from src.feasibility.validator import validate_global_feasibility
from src.forecasting.inference import NetworkForecastResult
from src.infrastructure.cluster_manager import ClusterManager
from src.infrastructure.models import NetworkTelemetry
from src.orchestration.events import OrchestrationEvent
from src.orchestration.migration_manager import TransactionalMigrationManager
from src.orchestration.rescheduling import ReschedulingController
from src.rl.action_mask import compute_action_masks
from src.rl.action_space import decode_joint_action
from src.rl.centralized_ppo import CentralizedPPOAgent
from src.rl.mappo import MAPPOAgent
from src.rl.observation import build_agent_observations, build_global_state
from src.schedulers.interface import SchedulerContext
from src.schedulers.registry import create_scheduler


class IntegratedOrchestrator:
    """End-to-end orchestrator unifying B1-B5, MAPPO, CentralizedPPO, CP-SAT repair, and transactional commit."""

    def __init__(
        self,
        cluster: ClusterManager,
        dag: ApplicationDAG,
        scheduler_name: str = "B4",
        rl_agent: MAPPOAgent | CentralizedPPOAgent | None = None,
        slo_safety_margin_ms: float = 5.0,
        repair_timeout_s: float = 2.0,
        cooldown_s: float = 10.0,
        hysteresis_min_improvement_ms: float = 5.0,
        migration_bandwidth_overhead_mbps: float = 20.0,
    ) -> None:
        self.cluster = cluster
        self.dag = dag
        self.scheduler_name = scheduler_name
        self.rl_agent = rl_agent
        self.slo_safety_margin_ms = slo_safety_margin_ms
        self.repair_timeout_s = repair_timeout_s

        self._orch_lock = threading.RLock()
        self.migration_manager = TransactionalMigrationManager(
            hysteresis_min_improvement_ms=hysteresis_min_improvement_ms,
            migration_bandwidth_overhead_mbps=migration_bandwidth_overhead_mbps,
        )
        self.rescheduling_controller = ReschedulingController(
            cooldown_s=cooldown_s,
            hysteresis_min_improvement_ms=hysteresis_min_improvement_ms,
        )
        self.events: List[OrchestrationEvent] = []

    def _generate_candidate(
        self,
        snapshot,
        telemetry: Dict[str, NetworkTelemetry],
        forecasts: Dict[str, NetworkForecastResult],
        arrival_rate_rps: float,
        current_time_s: float,
    ) -> tuple[Dict[str, str], float]:
        t0 = time.perf_counter()
        if self.scheduler_name in {"B1", "B2", "B3", "B4", "B5"}:
            sched = create_scheduler(self.scheduler_name)
            ctx = SchedulerContext(
                dag=self.dag,
                snapshot=snapshot,
                telemetry=telemetry,
                forecasts=forecasts,
                arrival_rate_rps=arrival_rate_rps,
                current_time_s=current_time_s,
            )
            cand = sched.schedule(ctx)
            return cand.assignments, (time.perf_counter() - t0) * 1000.0

        gs = build_global_state(self.dag, snapshot, telemetry, forecasts, arrival_rate_rps, current_time_s)
        mask = compute_action_masks(self.dag, snapshot)
        if self.scheduler_name == "MAPPO" and isinstance(self.rl_agent, MAPPOAgent):
            obs = build_agent_observations(gs, self.dag, snapshot)
            act, _, _ = self.rl_agent.select_action(obs, gs, mask, deterministic=True)
            return decode_joint_action(act, self.dag, snapshot), (time.perf_counter() - t0) * 1000.0

        if self.scheduler_name == "CentralizedPPO" and isinstance(self.rl_agent, CentralizedPPOAgent):
            act, _, _ = self.rl_agent.select_action(gs, mask, deterministic=True)
            return decode_joint_action(act, self.dag, snapshot), (time.perf_counter() - t0) * 1000.0

        raise ValueError(f"Unsupported scheduler_name={self.scheduler_name} or missing rl_agent")

    def initial_placement(
        self,
        telemetry: Optional[Dict[str, NetworkTelemetry]] = None,
        forecasts: Optional[Dict[str, NetworkForecastResult]] = None,
        arrival_rate_rps: float = 25.0,
        current_time_s: float = 0.0,
        allow_repair: bool = True,
        expected_version: Optional[int] = None,
    ) -> OrchestrationEvent:
        """Atomically place all 9 microservices on initial deployment."""
        return self._run_cycle(
            trigger="INITIAL_DEPLOYMENT",
            trigger_reason="Initial application DAG placement",
            telemetry=telemetry or {},
            forecasts=forecasts or {},
            arrival_rate_rps=arrival_rate_rps,
            current_time_s=current_time_s,
            is_initial=True,
            allow_repair=allow_repair,
            expected_version=expected_version,
            force=True,
        )

    def reschedule(
        self,
        trigger: str,
        telemetry: Optional[Dict[str, NetworkTelemetry]] = None,
        forecasts: Optional[Dict[str, NetworkForecastResult]] = None,
        arrival_rate_rps: float = 25.0,
        current_time_s: float = 15.0,
        allow_repair: bool = True,
        expected_version: Optional[int] = None,
        force: bool = False,
        simulate_health_check_failure: bool = False,
    ) -> OrchestrationEvent:
        """Evaluate trigger and execute transactional rescheduling if warranted."""
        return self._run_cycle(
            trigger=trigger,
            trigger_reason=f"Triggered by {trigger}",
            telemetry=telemetry or {},
            forecasts=forecasts or {},
            arrival_rate_rps=arrival_rate_rps,
            current_time_s=current_time_s,
            is_initial=False,
            allow_repair=allow_repair,
            expected_version=expected_version,
            force=force,
            simulate_health_check_failure=simulate_health_check_failure,
        )

    def _run_cycle(
        self,
        trigger: str,
        trigger_reason: str,
        telemetry: Dict[str, NetworkTelemetry],
        forecasts: Dict[str, NetworkForecastResult],
        arrival_rate_rps: float,
        current_time_s: float,
        is_initial: bool,
        allow_repair: bool,
        expected_version: Optional[int],
        force: bool,
        simulate_health_check_failure: bool = False,
    ) -> OrchestrationEvent:
        with self._orch_lock:
            snap = self.cluster.snapshot()
            ver_before = snap.placement.version.version
            exp_ver = ver_before if expected_version is None else expected_version
            req_id = str(uuid.uuid4())[:8]

            if not is_initial:
                should, reason = self.rescheduling_controller.should_reschedule(
                    trigger=trigger,
                    current_time_s=current_time_s,
                    dag=self.dag,
                    snapshot=snap,
                    telemetry=telemetry,
                    arrival_rate_rps=arrival_rate_rps,
                    slo_safety_margin_ms=self.slo_safety_margin_ms,
                    force=force,
                )
                if not should:
                    ev = OrchestrationEvent(
                        request_id=req_id,
                        trigger=trigger,
                        trigger_reason=reason,
                        scheduler_used=self.scheduler_name,
                        current_assignments=dict(snap.placement.assignments),
                        final_assignments=dict(snap.placement.assignments),
                        final_feasible=True,
                        rejection_or_fallback_reason=reason,
                        version_before=ver_before,
                        version_after=ver_before,
                    )
                    self.events.append(ev)
                    return ev

            proposed, gen_ms = self._generate_candidate(
                snap, telemetry, forecasts, arrival_rate_rps, current_time_s
            )
            val = validate_global_feasibility(
                assignments=proposed,
                dag=self.dag,
                snapshot=snap,
                telemetry=telemetry,
                arrival_rate_rps=arrival_rate_rps,
                slo_safety_margin_ms=self.slo_safety_margin_ms,
            )

            solver_ms = val.validation_duration_ms
            repair_status = "NOT_NEEDED"
            repair_dist = 0
            final_cand = proposed
            final_lat_ms = float(np.mean(list(val.workflow_latencies_ms.values()))) if val.workflow_latencies_ms else 0.0
            fallback_reason = ""

            if not val.feasible:
                if not allow_repair:
                    ev = OrchestrationEvent(
                        request_id=req_id,
                        trigger=trigger,
                        trigger_reason=trigger_reason,
                        scheduler_used=self.scheduler_name,
                        current_assignments=dict(snap.placement.assignments),
                        proposed_assignments=proposed,
                        final_assignments=dict(snap.placement.assignments) if snap.placement.assignments else None,
                        pre_repair_feasible=False,
                        repair_status="DISABLED",
                        rejection_or_fallback_reason=val.violations[0].message if val.violations else "Infeasible",
                        final_feasible=bool(snap.placement.assignments),
                        candidate_gen_time_ms=gen_ms,
                        solver_time_ms=solver_ms,
                        version_before=ver_before,
                        version_after=ver_before,
                    )
                    self.events.append(ev)
                    return ev

                rep = bounded_repair_placement(
                    candidate_assignments=proposed,
                    dag=self.dag,
                    snapshot=snap,
                    telemetry=telemetry,
                    arrival_rate_rps=arrival_rate_rps,
                    slo_safety_margin_ms=self.slo_safety_margin_ms,
                    timeout_s=self.repair_timeout_s,
                    existing_assignments=dict(snap.placement.assignments) if snap.placement.assignments else None,
                )
                solver_ms += rep.repair_duration_ms
                repair_status = rep.solver_status
                repair_dist = rep.hamming_distance
                if not rep.repaired or rep.repaired_assignments is None:
                    ev = OrchestrationEvent(
                        request_id=req_id,
                        trigger=trigger,
                        trigger_reason=trigger_reason,
                        scheduler_used=self.scheduler_name,
                        current_assignments=dict(snap.placement.assignments),
                        proposed_assignments=proposed,
                        final_assignments=rep.repaired_assignments,
                        pre_repair_feasible=False,
                        repair_status=rep.solver_status,
                        repair_distance=repair_dist,
                        rejection_or_fallback_reason=rep.reason,
                        final_feasible=bool(rep.repaired_assignments),
                        candidate_gen_time_ms=gen_ms,
                        solver_time_ms=solver_ms,
                        version_before=ver_before,
                        version_after=ver_before,
                    )
                    self.events.append(ev)
                    return ev

                final_cand = rep.repaired_assignments
                if rep.revalidation and rep.revalidation.workflow_latencies_ms:
                    final_lat_ms = float(np.mean(list(rep.revalidation.workflow_latencies_ms.values())))

            # Current chain latency for hysteresis check (bypass hysteresis when recovering from infeasible state)
            cur_lat_ms = 0.0
            is_recovery = False
            if snap.placement.assignments:
                cur_val = validate_global_feasibility(
                    assignments=snap.placement.assignments,
                    dag=self.dag,
                    snapshot=snap,
                    telemetry=telemetry,
                    arrival_rate_rps=arrival_rate_rps,
                    slo_safety_margin_ms=self.slo_safety_margin_ms,
                )
                is_recovery = not cur_val.feasible
                if cur_val.workflow_latencies_ms:
                    cur_lat_ms = float(np.mean(list(cur_val.workflow_latencies_ms.values())))

            mig_rec = self.migration_manager.execute_transaction(
                cluster=self.cluster,
                dag=self.dag,
                target_assignments=final_cand,
                expected_version=exp_ver,
                current_chain_latency_ms=cur_lat_ms,
                target_chain_latency_ms=final_lat_ms,
                is_initial=is_initial or is_recovery,
                simulate_health_check_failure=simulate_health_check_failure,
            )

            snap_after = self.cluster.snapshot()
            if mig_rec.success:
                self.rescheduling_controller.record_reschedule(current_time_s)

            ev = OrchestrationEvent(
                request_id=req_id,
                trigger=trigger,
                trigger_reason=trigger_reason,
                scheduler_used=self.scheduler_name,
                current_assignments=dict(snap.placement.assignments),
                proposed_assignments=proposed,
                final_assignments=dict(snap_after.placement.assignments) if snap_after.placement.assignments else None,
                pre_repair_feasible=val.feasible,
                repair_status=repair_status,
                repair_distance=repair_dist,
                rejection_or_fallback_reason=mig_rec.reason if not mig_rec.success else fallback_reason,
                final_feasible=mig_rec.success or bool(snap_after.placement.assignments),
                predicted_latency_ms=final_lat_ms,
                candidate_gen_time_ms=gen_ms,
                solver_time_ms=solver_ms,
                migration=mig_rec,
                version_before=ver_before,
                version_after=snap_after.placement.version.version,
            )
            self.events.append(ev)
            return ev
