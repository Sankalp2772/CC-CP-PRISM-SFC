"""Centralized Value Critic for CTDE MAPPO."""

from __future__ import annotations

import torch
import torch.nn as nn


class CentralizedCritic(nn.Module):
    """Centralized state-value network V(s_global)."""

    def __init__(self, global_state_dim: int, hidden_dim: int = 64) -> None:
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(global_state_dim, hidden_dim),
            nn.Tanh(),
            nn.Linear(hidden_dim, hidden_dim),
            nn.Tanh(),
            nn.Linear(hidden_dim, 1),
        )

    def forward(self, global_state: torch.Tensor) -> torch.Tensor:
        return self.net(global_state).squeeze(-1)
