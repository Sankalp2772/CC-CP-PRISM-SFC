"""Smoke evaluation comparing Random valid policy, B4 Chain-Aware Greedy, and MAPPO."""

from __future__ import annotations

from typing import Dict
import numpy as np

from src.rl.environment import PrismSfcEnv
from src.rl.mappo import MAPPOAgent
from src.rl.training import train_mappo_smoke
from src.schedulers.interface import SchedulerContext
from src.schedulers.pipeline import execute_with_feasibility_gate
from src.schedulers.registry import create_scheduler


def evaluate_policy_smoke(
    policy_name: str,
    agent: MAPPOAgent | None = None,
    episodes: int = 3,
    max_steps: int = 8,
    seed: int = 100,
    config_path: str = "configs/default_scenario.yaml",
) -> Dict[str, float]:
    """Evaluate a policy over reproducible episodes."""
    env = PrismSfcEnv(config_path=config_path, max_steps=max_steps, seed=seed)
    rng = np.random.default_rng(seed)

    total_rewards = []
    feasible_count = 0
    repair_count = 0
    reject_count = 0
    total_steps = 0
    latencies = []
    solver_times = []

    b4 = create_scheduler("B4") if policy_name == "B4" else None

    for ep in range(episodes):
        obs, info = env.reset(seed=seed + ep)
        ep_reward = 0.0
        done = False
        while not done:
            mask = info["action_mask"]
            if policy_name == "random":
                actions = np.array(
                    [int(rng.choice(np.where(mask[i])[0])) for i in range(env.num_agents)],
                    dtype=np.int64,
                )
                obs, reward, terminated, truncated, info = env.step(actions)
            elif policy_name == "MAPPO" and agent is not None:
                actions, _, _ = agent.select_action(obs, info["global_state"], mask, deterministic=True)
                obs, reward, terminated, truncated, info = env.step(actions)
            elif policy_name == "B4" and b4 is not None:
                snap = env.cluster.snapshot()
                ctx = SchedulerContext(
                    dag=env.dag,
                    snapshot=snap,
                    telemetry={},
                    forecasts={},
                    arrival_rate_rps=env.arrival_rate_rps,
                    current_time_s=float(env.step_count),
                )
                adm = execute_with_feasibility_gate(b4, ctx, allow_repair=True)
                node_ids = sorted(snap.nodes.keys())
                n_idx = {nid: idx for idx, nid in enumerate(node_ids)}
                ms_ids = sorted(env.dag.microservices.keys())
                assign = adm.final_assignments or adm.candidate["assignments"]
                actions = np.array([n_idx[assign[m]] for m in ms_ids], dtype=np.int64)
                obs, reward, terminated, truncated, info = env.step(actions)
            else:
                raise ValueError(f"Unknown policy_name: {policy_name}")

            done = terminated or truncated
            ep_reward += reward
            total_steps += 1
            outcome = info["outcome"]
            if outcome == "ORIGINAL_FEASIBLE":
                feasible_count += 1
            elif outcome == "REPAIRED_FEASIBLE":
                feasible_count += 1
                repair_count += 1
            else:
                reject_count += 1

            if info["workflow_latencies_ms"]:
                latencies.append(float(np.mean(list(info["workflow_latencies_ms"].values()))))
            solver_times.append(float(info["solver_time_ms"]))

        total_rewards.append(ep_reward)

    return {
        "mean_episode_reward": float(np.mean(total_rewards)),
        "feasibility_rate": feasible_count / max(1, total_steps),
        "repair_rate": repair_count / max(1, total_steps),
        "rejection_rate": reject_count / max(1, total_steps),
        "mean_workflow_latency_ms": float(np.mean(latencies)) if latencies else 0.0,
        "mean_solver_time_ms": float(np.mean(solver_times)) if solver_times else 0.0,
    }


def run_smoke_comparison(
    train_episodes: int = 5,
    eval_episodes: int = 3,
    max_steps: int = 8,
    seed: int = 42,
) -> Dict[str, Dict[str, float] | float]:
    """Train MAPPO briefly and compare Random, B4, and MAPPO on identical seeded episodes."""
    agent, history, train_time_s = train_mappo_smoke(
        episodes=train_episodes, max_steps=max_steps, seed=seed
    )
    return {
        "training_time_s": train_time_s,
        "final_train_reward": history[-1]["episode_reward"] if history else 0.0,
        "random": evaluate_policy_smoke("random", episodes=eval_episodes, max_steps=max_steps, seed=seed + 100),
        "B4": evaluate_policy_smoke("B4", episodes=eval_episodes, max_steps=max_steps, seed=seed + 100),
        "MAPPO": evaluate_policy_smoke("MAPPO", agent=agent, episodes=eval_episodes, max_steps=max_steps, seed=seed + 100),
    }
