from __future__ import annotations

import numpy as np
import torch

from src.rl.centralized_ppo import CentralizedPPOAgent
from src.rl.centralized_training import train_centralized_ppo
from src.rl.common_evaluation import evaluate_method
from src.rl.environment import PrismSfcEnv


def test_centralized_policy_dimensions_and_masking() -> None:
    env = PrismSfcEnv(max_steps=4, seed=42)
    _, info = env.reset(seed=42)
    agent = CentralizedPPOAgent(global_state_dim=env.global_state_dim, seed=42)

    act, lp, val = agent.select_action(info["global_state"], info["action_mask"], deterministic=False)
    assert act.shape == (9,)
    assert all(0 <= int(a) < 5 for a in act)
    assert isinstance(lp, float) and lp <= 0.0
    assert isinstance(val, float)

    # Mask out node 0 for all agents
    mask = info["action_mask"].copy()
    mask[:, 0] = False
    act_m, _, _ = agent.select_action(info["global_state"], mask, deterministic=True)
    assert all(int(a) != 0 for a in act_m)


def test_centralized_ppo_update_and_repair_exclusion() -> None:
    env = PrismSfcEnv(max_steps=4, seed=42)
    _, info = env.reset(seed=42)
    agent = CentralizedPPOAgent(global_state_dim=env.global_state_dim, minibatch_size=2, seed=42)

    # 1. Repaired/rejected transitions must yield 0.0 policy_loss
    traj_rep = {
        "global_state": [info["global_state"], info["global_state"]],
        "actions": [np.array([1] * 9), np.array([2] * 9)],
        "action_mask": [info["action_mask"], info["action_mask"]],
        "log_probs": [-2.0, -2.0],
        "values": [0.5, 0.5],
        "rewards": [1.0, 0.0],
        "dones": [False, True],
        "outcomes": ["REPAIRED_FEASIBLE", "REJECTED"],
    }
    losses_rep = agent.update(traj_rep)
    assert losses_rep["policy_loss"] == 0.0

    # 2. Original feasible transitions update policy
    traj_ok = dict(traj_rep, outcomes=["ORIGINAL_FEASIBLE", "ORIGINAL_FEASIBLE"])
    losses_ok = agent.update(traj_ok)
    assert "policy_loss" in losses_ok and "value_loss" in losses_ok


def test_centralized_ppo_checkpoint_roundtrip(tmp_path) -> None:
    env = PrismSfcEnv(max_steps=4, seed=42)
    _, info = env.reset(seed=42)
    agent = CentralizedPPOAgent(global_state_dim=env.global_state_dim, seed=42)
    ckpt = tmp_path / "cppo.pt"
    agent.save_checkpoint(ckpt)

    agent2 = CentralizedPPOAgent(global_state_dim=env.global_state_dim, seed=99)
    agent2.load_checkpoint(ckpt)
    a1, _, _ = agent.select_action(info["global_state"], info["action_mask"], deterministic=True)
    a2, _, _ = agent2.select_action(info["global_state"], info["action_mask"], deterministic=True)
    assert np.array_equal(a1, a2)


def test_common_evaluation_interface_compatibility() -> None:
    cppo, _, _ = train_centralized_ppo(episodes=2, max_steps=3, seed=42)
    for name, ag in [("random", None), ("B4", None), ("CentralizedPPO", cppo)]:
        res = evaluate_method(name, agent=ag, episodes=2, max_steps=3, seed=100)
        assert res["method"] == name
        assert 0.0 <= res["final_feasibility_rate"] <= 1.0
        assert "p95_latency_ms" in res
