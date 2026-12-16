"""Reproducible training loop for Centralized PPO."""

from __future__ import annotations

import time
from typing import Dict, List, Tuple

from src.rl.centralized_ppo import CentralizedPPOAgent
from src.rl.environment import PrismSfcEnv


def train_centralized_ppo(
    episodes: int = 15,
    max_steps: int = 8,
    seed: int = 42,
    config_path: str = "configs/default_scenario.yaml",
) -> Tuple[CentralizedPPOAgent, List[Dict[str, float]], float]:
    """Train CentralizedPPOAgent for a configured number of reproducible episodes."""
    t0 = time.perf_counter()
    env = PrismSfcEnv(config_path=config_path, max_steps=max_steps, seed=seed)
    agent = CentralizedPPOAgent(
        global_state_dim=env.global_state_dim,
        num_agents=env.num_agents,
        num_actions=env.num_nodes,
        seed=seed,
    )

    history: List[Dict[str, float]] = []
    for ep in range(episodes):
        _, info = env.reset(seed=seed + ep)
        traj: Dict[str, list] = {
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
            actions, lp, val = agent.select_action(gs, mask, deterministic=False)
            _, reward, terminated, truncated, next_info = env.step(actions)
            done = terminated or truncated

            traj["global_state"].append(gs)
            traj["actions"].append(actions)
            traj["action_mask"].append(mask)
            traj["log_probs"].append(lp)
            traj["values"].append(val)
            traj["rewards"].append(reward)
            traj["dones"].append(done)
            traj["outcomes"].append(next_info["outcome"])
            traj["executed_assignments"].append(next_info["executed_assignments"])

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

    return agent, history, time.perf_counter() - t0
