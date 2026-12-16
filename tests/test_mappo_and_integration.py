from __future__ import annotations

import numpy as np

from src.application_model.ecommerce_dag import build_ecommerce_dag
from src.infrastructure.cluster_manager import ClusterManager
from src.rl.checkpoint import load_mappo_checkpoint, save_mappo_checkpoint
from src.rl.evaluation import run_smoke_comparison
from src.rl.environment import PrismSfcEnv
from src.rl.mappo import MAPPOAgent
from src.schedulers.interface import SchedulerContext
from src.schedulers.pipeline import execute_with_feasibility_gate
from src.schedulers.registry import create_scheduler


def test_gym_env_reset_step_and_masks() -> None:
    env = PrismSfcEnv(max_steps=4, seed=42)
    obs, info = env.reset(seed=42)
    assert obs.shape == (9, env.obs_dim)
    assert info["action_mask"].shape == (9, 5)
    assert info["global_state"].shape == (env.global_state_dim,)

    # Step with valid action
    action = np.array([3] * 9, dtype=np.int64)  # edge-node-04
    next_obs, reward, terminated, truncated, step_info = env.step(action)
    assert next_obs.shape == (9, env.obs_dim)
    assert isinstance(reward, float)
    assert step_info["outcome"] in ("ORIGINAL_FEASIBLE", "REPAIRED_FEASIBLE", "REJECTED")


def test_mappo_actor_critic_update_and_checkpoint(tmp_path) -> None:
    env = PrismSfcEnv(max_steps=4, seed=42)
    obs, info = env.reset(seed=42)
    agent = MAPPOAgent(obs_dim=env.obs_dim, global_state_dim=env.global_state_dim, seed=42)

    traj = {
        "obs": [],
        "global_state": [],
        "actions": [],
        "action_mask": [],
        "log_probs": [],
        "values": [],
        "rewards": [],
        "dones": [],
    }
    for _ in range(4):
        act, lp, val = agent.select_action(obs, info["global_state"], info["action_mask"])
        assert act.shape == (9,)
        n_obs, rew, term, trunc, n_info = env.step(act)
        traj["obs"].append(obs)
        traj["global_state"].append(info["global_state"])
        traj["actions"].append(act)
        traj["action_mask"].append(info["action_mask"])
        traj["log_probs"].append(lp)
        traj["values"].append(val)
        traj["rewards"].append(rew)
        traj["dones"].append(term or trunc)
        obs, info = n_obs, n_info

    losses = agent.update(traj)
    assert "policy_loss" in losses and "value_loss" in losses

    ckpt_path = tmp_path / "mappo_test.pt"
    save_mappo_checkpoint(agent, ckpt_path)
    agent2 = MAPPOAgent(obs_dim=env.obs_dim, global_state_dim=env.global_state_dim, seed=99)
    load_mappo_checkpoint(agent2, ckpt_path)
    a1, _, _ = agent.select_action(obs, info["global_state"], info["action_mask"], deterministic=True)
    a2, _, _ = agent2.select_action(obs, info["global_state"], info["action_mask"], deterministic=True)
    assert np.array_equal(a1, a2)


def test_b1_b5_global_feasibility_gate_integration() -> None:
    dag = build_ecommerce_dag()
    snap = ClusterManager.from_yaml("configs/default_scenario.yaml").snapshot()
    ctx = SchedulerContext(
        dag=dag,
        snapshot=snap,
        telemetry={},
        forecasts={},
        arrival_rate_rps=25.0,
        current_time_s=0.0,
    )
    for name in ["B1", "B2", "B3", "B4", "B5"]:
        adm = execute_with_feasibility_gate(create_scheduler(name), ctx, allow_repair=True)
        assert adm.admitted is True
        assert adm.final_assignments is not None


def test_smoke_comparison_runs_cleanly() -> None:
    res = run_smoke_comparison(train_episodes=2, eval_episodes=2, max_steps=4, seed=42)
    assert "random" in res and "B4" in res and "MAPPO" in res
    assert res["B4"]["feasibility_rate"] == 1.0


def test_ppo_excludes_repaired_and_rejected_from_actor_update() -> None:
    env = PrismSfcEnv(max_steps=2, seed=42)
    obs, info = env.reset(seed=42)
    agent = MAPPOAgent(obs_dim=env.obs_dim, global_state_dim=env.global_state_dim, seed=42)
    actor_before = [p.clone() for p in agent.actor.parameters()]

    traj = {
        "obs": [obs, obs],
        "global_state": [info["global_state"], info["global_state"]],
        "actions": [np.array([0] * 9), np.array([0] * 9)],
        "action_mask": [info["action_mask"], info["action_mask"]],
        "log_probs": [-1.0, -1.0],
        "values": [0.5, 0.5],
        "rewards": [1.0, 0.0],
        "dones": [False, True],
        "outcomes": ["REPAIRED_FEASIBLE", "REJECTED"],
    }
    losses = agent.update(traj)
    assert losses["policy_loss"] == 0.0
    for p_before, p_after in zip(actor_before, agent.actor.parameters()):
        assert np.allclose(p_before.detach().numpy(), p_after.detach().numpy())


def test_action_mask_blocks_unavailable_node() -> None:
    from src.rl.action_mask import compute_action_masks

    dag = build_ecommerce_dag()
    snap = ClusterManager.from_yaml("configs/default_scenario.yaml").snapshot()
    snap_u = snap.model_copy(
        update={
            "nodes": {
                **snap.nodes,
                "edge-node-01": snap.nodes["edge-node-01"].model_copy(update={"available": False}),
            }
        }
    )
    masks = compute_action_masks(dag, snap_u)
    assert masks.shape == (9, 5)
    assert not masks[:, 0].any()  # edge-node-01 is index 0
