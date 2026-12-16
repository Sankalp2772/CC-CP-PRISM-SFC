"""Gymnasium-compatible multi-agent scheduling environment with OR-Tools global feasibility gate."""

from __future__ import annotations

from typing import Any, Dict, Optional, Tuple
import gymnasium as gym
from gymnasium import spaces
import numpy as np

from src.application_model.ecommerce_dag import build_ecommerce_dag
from src.feasibility.bounded_repair import bounded_repair_placement
from src.feasibility.validator import validate_global_feasibility
from src.forecasting.inference import NetworkForecastResult
from src.infrastructure.cluster_manager import ClusterManager
from src.infrastructure.models import NetworkTelemetry
from src.rl.action_mask import compute_action_masks
from src.rl.action_space import decode_joint_action
from src.rl.feedback import ExecutionOutcome, compute_efficiency_reward
from src.rl.observation import build_agent_observations, build_global_state


class PrismSfcEnv(gym.Env):
    """CTDE Gymnasium environment for 9-agent microservice placement on 5 edge nodes."""

    metadata = {"render_modes": []}

    def __init__(
        self,
        config_path: str = "configs/default_scenario.yaml",
        allow_repair: bool = True,
        slo_safety_margin_ms: float = 5.0,
        repair_timeout_s: float = 2.0,
        max_steps: int = 8,
        seed: int = 42,
    ) -> None:
        super().__init__()
        self.config_path = config_path
        self.allow_repair = allow_repair
        self.slo_safety_margin_ms = slo_safety_margin_ms
        self.repair_timeout_s = repair_timeout_s
        self.max_steps = max_steps
        self._rng = np.random.default_rng(seed)

        self.dag = build_ecommerce_dag()
        self.cluster = ClusterManager.from_yaml(config_path)
        self.num_agents = len(self.dag.microservices)
        self.num_nodes = len(self.cluster.nodes)

        snap = self.cluster.snapshot()
        gs = build_global_state(self.dag, snap, {}, {}, 25.0, 0.0)
        obs_mat = build_agent_observations(gs, self.dag, snap)

        self.global_state_dim = gs.shape[0]
        self.obs_dim = obs_mat.shape[1]

        self.observation_space = spaces.Box(
            low=-np.inf, high=np.inf, shape=(self.num_agents, self.obs_dim), dtype=np.float32
        )
        self.action_space = spaces.MultiDiscrete([self.num_nodes] * self.num_agents)

        self.step_count = 0
        self.arrival_rate_rps = 25.0
        self.current_assignments: Optional[Dict[str, str]] = None

    def _build_obs_and_mask(self) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        snap = self.cluster.snapshot()
        telem: Dict[str, NetworkTelemetry] = {
            lid: NetworkTelemetry(
                link_id=lid,
                timestamp_s=float(self.step_count),
                observed_latency_ms=link.base_latency_ms,
                available_bandwidth_mbps=link.bandwidth_capacity_mbps - link.offered_traffic_mbps,
                utilization=link.offered_traffic_mbps / max(1e-6, link.bandwidth_capacity_mbps),
                queueing_delay_ms=link.queueing_delay_ms,
                is_available=link.available,
                telemetry_version=self.step_count + 1,
            )
            for lid, link in snap.links.items()
        }
        forecasts: Dict[str, NetworkForecastResult] = {}
        gs = build_global_state(self.dag, snap, telem, forecasts, self.arrival_rate_rps, float(self.step_count))
        obs = build_agent_observations(gs, self.dag, snap)
        mask = compute_action_masks(self.dag, snap)
        return obs, gs, mask

    def reset(self, *, seed: Optional[int] = None, options: Optional[dict] = None) -> Tuple[np.ndarray, Dict[str, Any]]:
        if seed is not None:
            self._rng = np.random.default_rng(seed)
        self.cluster = ClusterManager.from_yaml(self.config_path)
        self.step_count = 0
        self.arrival_rate_rps = float(self._rng.uniform(20.0, 60.0))
        self.current_assignments = None
        obs, gs, mask = self._build_obs_and_mask()
        return obs, {"global_state": gs, "action_mask": mask}

    def step(self, action: np.ndarray) -> Tuple[np.ndarray, float, bool, bool, Dict[str, Any]]:
        snap = self.cluster.snapshot()
        candidate = decode_joint_action(action, self.dag, snap)

        val = validate_global_feasibility(
            assignments=candidate,
            dag=self.dag,
            snapshot=snap,
            telemetry={},
            arrival_rate_rps=self.arrival_rate_rps,
            slo_safety_margin_ms=self.slo_safety_margin_ms,
        )

        outcome: ExecutionOutcome
        executed: Optional[Dict[str, str]] = None
        wf_latencies = val.workflow_latencies_ms
        solver_time_ms = val.validation_duration_ms

        if val.feasible:
            outcome = "ORIGINAL_FEASIBLE"
            executed = candidate
        elif self.allow_repair:
            rep = bounded_repair_placement(
                candidate_assignments=candidate,
                dag=self.dag,
                snapshot=snap,
                telemetry={},
                arrival_rate_rps=self.arrival_rate_rps,
                slo_safety_margin_ms=self.slo_safety_margin_ms,
                timeout_s=self.repair_timeout_s,
                existing_assignments=self.current_assignments,
            )
            solver_time_ms += rep.repair_duration_ms
            if rep.repaired and rep.repaired_assignments is not None:
                outcome = "REPAIRED_FEASIBLE"
                executed = rep.repaired_assignments
                if rep.revalidation is not None:
                    wf_latencies = rep.revalidation.workflow_latencies_ms
            else:
                outcome = "REJECTED"
                executed = self.current_assignments
        else:
            outcome = "REJECTED"
            executed = self.current_assignments

        reward = compute_efficiency_reward(
            outcome=outcome,
            executed_assignments=executed,
            previous_assignments=self.current_assignments,
            workflow_latencies_ms=wf_latencies,
            dag=self.dag,
            snapshot=snap,
        )

        if outcome in ("ORIGINAL_FEASIBLE", "REPAIRED_FEASIBLE") and executed is not None:
            self.current_assignments = executed

        self.step_count += 1
        self.arrival_rate_rps = float(self._rng.uniform(20.0, 60.0))
        truncated = self.step_count >= self.max_steps
        obs, gs, mask = self._build_obs_and_mask()

        info = {
            "global_state": gs,
            "action_mask": mask,
            "outcome": outcome,
            "executed_assignments": executed,
            "workflow_latencies_ms": wf_latencies,
            "solver_time_ms": solver_time_ms,
        }
        return obs, reward, False, truncated, info
