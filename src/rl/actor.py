"""Shared-parameter MAPPO Actor with microservice ID embeddings and masked categorical distribution."""

from __future__ import annotations

import torch
import torch.nn as nn
from torch.distributions import Categorical


class SharedActor(nn.Module):
    """Parameter-shared policy network for 9 microservice agents."""

    def __init__(
        self,
        obs_dim: int,
        num_agents: int = 9,
        num_actions: int = 5,
        ms_embedding_dim: int = 16,
        hidden_dim: int = 64,
    ) -> None:
        super().__init__()
        self.ms_emb = nn.Embedding(num_agents, ms_embedding_dim)
        self.net = nn.Sequential(
            nn.Linear(obs_dim + ms_embedding_dim, hidden_dim),
            nn.Tanh(),
            nn.Linear(hidden_dim, hidden_dim),
            nn.Tanh(),
            nn.Linear(hidden_dim, num_actions),
        )

    def forward(
        self,
        obs: torch.Tensor,
        agent_ids: torch.Tensor,
        action_mask: torch.Tensor | None = None,
    ) -> Categorical:
        """Return masked Categorical distribution over candidate nodes."""
        emb = self.ms_emb(agent_ids)
        logits = self.net(torch.cat([obs, emb], dim=-1))
        if action_mask is not None:
            logits = logits.masked_fill(~action_mask, -1e9)
        return Categorical(logits=logits)
