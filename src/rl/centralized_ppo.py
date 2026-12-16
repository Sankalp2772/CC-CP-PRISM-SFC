"""Centralized PPO agent with GAE, clipped objective, minibatches, and repair-aware pg_mask."""

from __future__ import annotations

from pathlib import Path
from typing import Dict, Tuple
import numpy as np
import torch
import torch.nn as nn

from src.rl.centralized_policy import CentralizedPolicy
from src.rl.mappo import compute_gae


class CentralizedPPOAgent:
    """Centralized PPO baseline making joint 9-microservice placement decisions."""

    def __init__(
        self,
        global_state_dim: int,
        num_agents: int = 9,
        num_actions: int = 5,
        hidden_dim: int = 128,
        lr: float = 3e-4,
        gamma: float = 0.99,
        gae_lambda: float = 0.95,
        clip_eps: float = 0.2,
        entropy_coef: float = 0.01,
        value_coef: float = 0.5,
        ppo_epochs: int = 4,
        minibatch_size: int = 4,
        seed: int = 42,
    ) -> None:
        torch.manual_seed(seed)
        self._rng = np.random.default_rng(seed)
        self.num_agents = num_agents
        self.gamma = gamma
        self.gae_lambda = gae_lambda
        self.clip_eps = clip_eps
        self.entropy_coef = entropy_coef
        self.value_coef = value_coef
        self.ppo_epochs = ppo_epochs
        self.minibatch_size = minibatch_size

        self.policy = CentralizedPolicy(global_state_dim, num_agents, num_actions, hidden_dim)
        self.optimizer = torch.optim.Adam(self.policy.parameters(), lr=lr)

    @torch.no_grad()
    def select_action(
        self,
        global_state: np.ndarray,
        action_mask: np.ndarray,
        deterministic: bool = False,
    ) -> Tuple[np.ndarray, float, float]:
        """Select joint action of shape (9,) and return (actions, joint_log_prob, value)."""
        gs_t = torch.as_tensor(global_state, dtype=torch.float32).unsqueeze(0)
        mask_t = torch.as_tensor(action_mask, dtype=torch.bool).unsqueeze(0)
        dist, value = self.policy(gs_t, mask_t)
        if deterministic:
            actions = torch.argmax(dist.probs, dim=-1).squeeze(0)
        else:
            actions = dist.sample().squeeze(0)
        joint_lp = float(dist.log_prob(actions.unsqueeze(0)).sum(dim=-1).item())
        return actions.cpu().numpy(), joint_lp, float(value.item())

    def update(self, trajectory: Dict[str, list]) -> Dict[str, float]:
        """Update centralized policy and value head; exclude REPAIRED_FEASIBLE/REJECTED from actor loss."""
        gs_b = torch.as_tensor(np.asarray(trajectory["global_state"]), dtype=torch.float32)
        act_b = torch.as_tensor(np.asarray(trajectory["actions"]), dtype=torch.long)
        mask_b = torch.as_tensor(np.asarray(trajectory["action_mask"]), dtype=torch.bool)
        old_lp_b = torch.as_tensor(np.asarray(trajectory["log_probs"]), dtype=torch.float32)

        adv_np, ret_np = compute_gae(
            rewards=trajectory["rewards"],
            values=trajectory["values"],
            dones=trajectory["dones"],
            next_value=0.0,
            gamma=self.gamma,
            gae_lambda=self.gae_lambda,
        )
        if len(adv_np) > 1 and np.std(adv_np) > 1e-8:
            adv_np = (adv_np - np.mean(adv_np)) / (np.std(adv_np) + 1e-8)
        adv_b = torch.as_tensor(adv_np, dtype=torch.float32)
        ret_b = torch.as_tensor(ret_np, dtype=torch.float32)

        T = gs_b.shape[0]
        outcomes = trajectory.get("outcomes", ["ORIGINAL_FEASIBLE"] * T)
        pg_mask_b = torch.as_tensor(
            [1.0 if o == "ORIGINAL_FEASIBLE" else 0.0 for o in outcomes],
            dtype=torch.float32,
        )

        last_pg_loss = 0.0
        last_v_loss = 0.0
        mb_size = max(1, min(self.minibatch_size, T))

        for _ in range(self.ppo_epochs):
            perm = self._rng.permutation(T)
            for start in range(0, T, mb_size):
                idx = perm[start : start + mb_size]
                dist, v_pred = self.policy(gs_b[idx], mask_b[idx])
                v_loss = self.value_coef * nn.functional.mse_loss(v_pred, ret_b[idx])

                mb_pg_mask = pg_mask_b[idx]
                mb_pg_count = float(mb_pg_mask.sum().item())
                if mb_pg_count > 0.0:
                    new_lp = dist.log_prob(act_b[idx]).sum(dim=-1)
                    entropy = (dist.entropy().mean(dim=-1) * mb_pg_mask).sum() / mb_pg_count
                    ratio = torch.exp(new_lp - old_lp_b[idx])
                    surr1 = ratio * adv_b[idx]
                    surr2 = torch.clamp(ratio, 1.0 - self.clip_eps, 1.0 + self.clip_eps) * adv_b[idx]
                    pg_obj = (torch.min(surr1, surr2) * mb_pg_mask).sum() / mb_pg_count
                    pg_loss = -pg_obj - self.entropy_coef * entropy
                else:
                    pg_loss = torch.tensor(0.0, dtype=torch.float32)

                total_loss = pg_loss + v_loss
                self.optimizer.zero_grad()
                total_loss.backward()
                nn.utils.clip_grad_norm_(self.policy.parameters(), 0.5)
                self.optimizer.step()

                last_pg_loss = float(pg_loss.item())
                last_v_loss = float(v_loss.item())

        return {"policy_loss": last_pg_loss, "value_loss": last_v_loss}

    def save_checkpoint(self, path: str | Path) -> None:
        p = Path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        torch.save({"policy_state_dict": self.policy.state_dict()}, p)

    def load_checkpoint(self, path: str | Path) -> None:
        ckpt = torch.load(path, map_location="cpu", weights_only=True)
        self.policy.load_state_dict(ckpt["policy_state_dict"])
