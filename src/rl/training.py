"""Reproducible MAPPO training loop."""

from __future__ import annotations

import time
from typing import Dict, List
import numpy as np

from src.rl.environment import PrismSfcEnv
from src.rl.mappo import MAPPOAgent


def train_mappo_smoke(
    episodes: int = 5,
    max_steps: int = 8,
    seed: int = 42,
    config_path: str = "configs/default_scenario.yaml",
) -> tuple[MAPPOAgent, List[Dict[str, float]], float]:
    """Train MAPPO for a small number of reproducible smoke episodes."""
    t0 = time.perf_counter()
    env = PrismSfcEnv(config_path=config_path, max_steps=max_steps, seed=seed)
    agent = MAPPOAgent(
        obs_dim=env.obs_dim,
        global_state_dim=env.global_state_dim,
        num_agents=env.num_agents,
        num_actions=env.num_nodes,
        seed=seed,
    )

    history: List[Dict[str, float]] = []
    for ep in range(episodes):
        obs, info = env.reset(seed=seed + ep)
        traj: Dict[str, list] = {
            "obs": [],
            "global_state": [],
            "actions": [],
            "action_mask": [],
            "log_probs": [],
            "values": [],
            "rewards": [],
            "dones": [],
            "outcomes": [],
            "executed_assignments": [],
        }
        ep_reward = 0.0
        done = False
        while not done:
            gs = info["global_state"]
            mask = info["action_mask"]
            actions, lp, val = agent.select_action(obs, gs, mask, deterministic=False)
            next_obs, reward, terminated, truncated, next_info = env.step(actions)
            done = terminated or truncated

            traj["obs"].append(obs)
            traj["global_state"].append(gs)
            traj["actions"].append(actions)
            traj["action_mask"].append(mask)
            traj["log_probs"].append(lp)
            traj["values"].append(val)
            traj["rewards"].append(reward)
            traj["dones"].append(done)
            traj["outcomes"].append(next_info["outcome"])
            traj["executed_assignments"].append(next_info["executed_assignments"])

            obs = next_obs
            info = next_info
            ep_reward += reward

        losses = agent.update(traj)
        history.append(
            {
                "episode": float(ep),
                "episode_reward": float(ep_reward),
                "policy_loss": losses["policy_loss"],
                "value_loss": losses["value_loss"],
            }
        )

    training_time_s = time.perf_counter() - t0
    return agent, history, training_time_s
