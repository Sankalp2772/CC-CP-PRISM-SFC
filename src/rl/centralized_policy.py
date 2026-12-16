"""Genuine Centralized Actor-Critic policy for joint 9-microservice placement."""

from __future__ import annotations

from typing import Tuple
import torch
import torch.nn as nn
from torch.distributions import Categorical


class CentralizedPolicy(nn.Module):
    """Single centralized network mapping global_state -> 9 factored node distributions + V(s_global)."""

    def __init__(
        self,
        global_state_dim: int,
        num_agents: int = 9,
        num_actions: int = 5,
        hidden_dim: int = 128,
    ) -> None:
        super().__init__()
        self.num_agents = num_agents
        self.num_actions = num_actions

        self.backbone = nn.Sequential(
            nn.Linear(global_state_dim, hidden_dim),
            nn.Tanh(),
            nn.Linear(hidden_dim, hidden_dim),
            nn.Tanh(),
        )
        self.policy_head = nn.Linear(hidden_dim, num_agents * num_actions)
        self.value_head = nn.Linear(hidden_dim, 1)

    def forward(
        self,
        global_state: torch.Tensor,
        action_mask: torch.Tensor | None = None,
    ) -> Tuple[Categorical, torch.Tensor]:
        """Return (masked Categorical of shape (B, 9, 5), value of shape (B,))."""
        h = self.backbone(global_state)
        logits = self.policy_head(h).view(-1, self.num_agents, self.num_actions)
        if action_mask is not None:
            logits = logits.masked_fill(~action_mask, -1e9)
        dist = Categorical(logits=logits)
        value = self.value_head(h).squeeze(-1)
        return dist, value
