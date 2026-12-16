"""Common evaluation interface for Random, B1-B5 heuristics, MAPPO, and Centralized PPO."""

from __future__ import annotations

import time
from typing import Any, Dict, List
import numpy as np

from src.rl.centralized_ppo import CentralizedPPOAgent
from src.rl.environment import PrismSfcEnv
from src.rl.mappo import MAPPOAgent
from src.schedulers.interface import SchedulerContext
from src.schedulers.pipeline import execute_with_feasibility_gate
from src.schedulers.registry import create_scheduler


def evaluate_method(
    method_name: str,
    agent: MAPPOAgent | CentralizedPPOAgent | None = None,
    episodes: int = 5,
    max_steps: int = 8,
    seed: int = 1042,
    deterministic: bool = True,
    config_path: str = "configs/default_scenario.yaml",
) -> Dict[str, Any]:
    """Evaluate any scheduling method on identical seeded episodes and global feasibility gate."""
    env = PrismSfcEnv(config_path=config_path, max_steps=max_steps, seed=seed)
    rng = np.random.default_rng(seed)

    ep_rewards: List[float] = []
    pre_repair_feasible = 0
    final_feasible = 0
    repaired_count = 0
    rejected_count = 0
    slo_violations = 0
    total_steps = 0
    latencies_ms: List[float] = []
    solver_times_ms: List[float] = []
    gen_times_ms: List[float] = []
    cpu_utils: List[float] = []
    mem_utils: List[float] = []

    heuristic = create_scheduler(method_name) if method_name in {"B1", "B2", "B3", "B4", "B5"} else None

    for ep in range(episodes):
        obs, info = env.reset(seed=seed + ep)
        ep_reward = 0.0
        done = False
        while not done:
            mask = info["action_mask"]
            t_gen = time.perf_counter()
            if method_name == "random":
                actions = np.array(
                    [int(rng.choice(np.where(mask[i])[0])) for i in range(env.num_agents)],
                    dtype=np.int64,
                )
            elif method_name == "MAPPO" and isinstance(agent, MAPPOAgent):
                actions, _, _ = agent.select_action(obs, info["global_state"], mask, deterministic=deterministic)
            elif method_name == "CentralizedPPO" and isinstance(agent, CentralizedPPOAgent):
                actions, _, _ = agent.select_action(info["global_state"], mask, deterministic=deterministic)
            elif heuristic is not None:
                snap = env.cluster.snapshot()
                ctx = SchedulerContext(
                    dag=env.dag,
                    snapshot=snap,
                    telemetry={},
                    forecasts={},
                    arrival_rate_rps=env.arrival_rate_rps,
                    current_time_s=float(env.step_count),
                )
                adm = execute_with_feasibility_gate(heuristic, ctx, allow_repair=True)
                node_ids = sorted(snap.nodes.keys())
                n_idx = {nid: idx for idx, nid in enumerate(node_ids)}
                ms_ids = sorted(env.dag.microservices.keys())
                assign = adm.final_assignments or adm.candidate["assignments"]
                actions = np.array([n_idx[assign[m]] for m in ms_ids], dtype=np.int64)
            else:
                raise ValueError(f"Unsupported method_name={method_name}")
            gen_times_ms.append((time.perf_counter() - t_gen) * 1000.0)

            obs, reward, terminated, truncated, info = env.step(actions)
            done = terminated or truncated
            ep_reward += reward
            total_steps += 1

            outcome = info["outcome"]
            if outcome == "ORIGINAL_FEASIBLE":
                pre_repair_feasible += 1
                final_feasible += 1
            elif outcome == "REPAIRED_FEASIBLE":
                final_feasible += 1
                repaired_count += 1
            else:
                rejected_count += 1
                slo_violations += 1

            if info["workflow_latencies_ms"]:
                latencies_ms.append(float(np.mean(list(info["workflow_latencies_ms"].values()))))
            solver_times_ms.append(float(info["solver_time_ms"]))

            executed = info.get("executed_assignments")
            if executed:
                snap = env.cluster.snapshot()
                c_used = {nid: 0.0 for nid in snap.nodes}
                m_used = {nid: 0.0 for nid in snap.nodes}
                for ms_id, nid in executed.items():
                    c_used[nid] += env.dag.microservices[ms_id].demand.cpu_vcpu
                    m_used[nid] += env.dag.microservices[ms_id].demand.memory_mb
                cpu_utils.append(float(np.mean([c_used[n] / snap.nodes[n].cpu_capacity_vcpu for n in snap.nodes])))
                mem_utils.append(float(np.mean([m_used[n] / snap.nodes[n].memory_capacity_mb for n in snap.nodes])))

        ep_rewards.append(ep_reward)

    lat_arr = np.asarray(latencies_ms, dtype=np.float64) if latencies_ms else np.array([0.0])
    return {
        "method": method_name,
        "mean_episode_reward": float(np.mean(ep_rewards)),
        "pre_repair_feasibility_rate": pre_repair_feasible / max(1, total_steps),
        "final_feasibility_rate": final_feasible / max(1, total_steps),
        "repair_rate": repaired_count / max(1, total_steps),
        "rejection_rate": rejected_count / max(1, total_steps),
        "slo_violation_rate": slo_violations / max(1, total_steps),
        "mean_latency_ms": float(np.mean(lat_arr)),
        "p50_latency_ms": float(np.percentile(lat_arr, 50)),
        "p95_latency_ms": float(np.percentile(lat_arr, 95)),
        "mean_cpu_utilization": float(np.mean(cpu_utils)) if cpu_utils else 0.0,
        "mean_mem_utilization": float(np.mean(mem_utils)) if mem_utils else 0.0,
        "mean_gen_time_ms": float(np.mean(gen_times_ms)) if gen_times_ms else 0.0,
        "mean_solver_time_ms": float(np.mean(solver_times_ms)) if solver_times_ms else 0.0,
    }
