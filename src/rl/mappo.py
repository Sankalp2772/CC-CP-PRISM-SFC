"""CTDE MAPPO agent with GAE, PPO clipped objective, and entropy regularization."""

from __future__ import annotations

from typing import Dict, List, Tuple
import numpy as np
import torch
import torch.nn as nn

from src.rl.actor import SharedActor
from src.rl.critic import CentralizedCritic


def compute_gae(
    rewards: List[float],
    values: List[float],
    dones: List[bool],
    next_value: float,
    gamma: float = 0.99,
    gae_lambda: float = 0.95,
) -> Tuple[np.ndarray, np.ndarray]:
    """Compute Generalized Advantage Estimation (GAE) and returns."""
    n = len(rewards)
    adv = np.zeros(n, dtype=np.float32)
    last_gae = 0.0
    for t in reversed(range(n)):
        next_non_terminal = 0.0 if dones[t] else 1.0
        next_val = next_value if t == n - 1 else values[t + 1]
        delta = rewards[t] + gamma * next_val * next_non_terminal - values[t]
        last_gae = delta + gamma * gae_lambda * next_non_terminal * last_gae
        adv[t] = last_gae
    returns = adv + np.asarray(values, dtype=np.float32)
    return adv, returns


class MAPPOAgent:
    """Cooperative Multi-Agent PPO with shared actor and centralized critic."""

    def __init__(
        self,
        obs_dim: int,
        global_state_dim: int,
        num_agents: int = 9,
        num_actions: int = 5,
        ms_embedding_dim: int = 16,
        hidden_dim: int = 64,
        lr: float = 3e-4,
        gamma: float = 0.99,
        gae_lambda: float = 0.95,
        clip_eps: float = 0.2,
        entropy_coef: float = 0.01,
        value_coef: float = 0.5,
        ppo_epochs: int = 4,
        seed: int = 42,
    ) -> None:
        torch.manual_seed(seed)
        self.num_agents = num_agents
        self.gamma = gamma
        self.gae_lambda = gae_lambda
        self.clip_eps = clip_eps
        self.entropy_coef = entropy_coef
        self.value_coef = value_coef
        self.ppo_epochs = ppo_epochs

        self.actor = SharedActor(obs_dim, num_agents, num_actions, ms_embedding_dim, hidden_dim)
        self.critic = CentralizedCritic(global_state_dim, hidden_dim)
        self.actor_opt = torch.optim.Adam(self.actor.parameters(), lr=lr)
        self.critic_opt = torch.optim.Adam(self.critic.parameters(), lr=lr)
        self.agent_ids = torch.arange(num_agents, dtype=torch.long)

    @torch.no_grad()
    def select_action(
        self,
        obs: np.ndarray,
        global_state: np.ndarray,
        action_mask: np.ndarray,
        deterministic: bool = False,
    ) -> Tuple[np.ndarray, float, float]:
        """Select joint action for all 9 agents and return (actions, joint_log_prob, value)."""
        obs_t = torch.as_tensor(obs, dtype=torch.float32)
        gs_t = torch.as_tensor(global_state, dtype=torch.float32).unsqueeze(0)
        mask_t = torch.as_tensor(action_mask, dtype=torch.bool)

        dist = self.actor(obs_t, self.agent_ids, mask_t)
        if deterministic:
            actions = torch.argmax(dist.probs, dim=-1)
        else:
            actions = dist.sample()
        joint_log_prob = float(dist.log_prob(actions).sum().item())
        value = float(self.critic(gs_t).item())
        return actions.cpu().numpy(), joint_log_prob, value

    def update(self, trajectory: Dict[str, list]) -> Dict[str, float]:
        """Run PPO clipped policy and critic updates on collected rollout."""
        obs_b = torch.as_tensor(np.asarray(trajectory["obs"]), dtype=torch.float32)  # (T, A, obs_dim)
        gs_b = torch.as_tensor(np.asarray(trajectory["global_state"]), dtype=torch.float32)  # (T, gs_dim)
        act_b = torch.as_tensor(np.asarray(trajectory["actions"]), dtype=torch.long)  # (T, A)
        mask_b = torch.as_tensor(np.asarray(trajectory["action_mask"]), dtype=torch.bool)  # (T, A, N)
        old_lp_b = torch.as_tensor(np.asarray(trajectory["log_probs"]), dtype=torch.float32)  # (T,)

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

        T = obs_b.shape[0]
        agent_ids_b = self.agent_ids.unsqueeze(0).expand(T, -1)

        outcomes = trajectory.get("outcomes", ["ORIGINAL_FEASIBLE"] * T)
        pg_mask = torch.as_tensor(
            [1.0 if o == "ORIGINAL_FEASIBLE" else 0.0 for o in outcomes],
            dtype=torch.float32,
        )
        pg_count = float(pg_mask.sum().item())

        last_policy_loss = 0.0
        last_value_loss = 0.0
        for _ in range(self.ppo_epochs):
            if pg_count > 0.0:
                dist = self.actor(
                    obs_b.reshape(-1, obs_b.shape[-1]),
                    agent_ids_b.reshape(-1),
                    mask_b.reshape(-1, mask_b.shape[-1]),
                )
                new_lp = dist.log_prob(act_b.reshape(-1)).reshape(T, self.num_agents).sum(dim=-1)
                entropy = (dist.entropy().reshape(T, self.num_agents).mean(dim=-1) * pg_mask).sum() / pg_count

                ratio = torch.exp(new_lp - old_lp_b)
                surr1 = ratio * adv_b
                surr2 = torch.clamp(ratio, 1.0 - self.clip_eps, 1.0 + self.clip_eps) * adv_b
                pg_obj = (torch.min(surr1, surr2) * pg_mask).sum() / pg_count
                policy_loss = -pg_obj - self.entropy_coef * entropy

                self.actor_opt.zero_grad()
                policy_loss.backward()
                nn.utils.clip_grad_norm_(self.actor.parameters(), 0.5)
                self.actor_opt.step()
                last_policy_loss = float(policy_loss.item())
            else:
                last_policy_loss = 0.0

            v_pred = self.critic(gs_b)
            value_loss = self.value_coef * nn.functional.mse_loss(v_pred, ret_b)

            self.critic_opt.zero_grad()
            value_loss.backward()
            nn.utils.clip_grad_norm_(self.critic.parameters(), 0.5)
            self.critic_opt.step()

            last_value_loss = float(value_loss.item())

        return {"policy_loss": last_policy_loss, "value_loss": last_value_loss}
