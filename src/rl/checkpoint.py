"""Checkpoint save and load utilities for MAPPO."""

from __future__ import annotations

from pathlib import Path
import torch

from src.rl.mappo import MAPPOAgent


def save_mappo_checkpoint(agent: MAPPOAgent, path: str | Path) -> None:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    torch.save(
        {
            "actor_state_dict": agent.actor.state_dict(),
            "critic_state_dict": agent.critic.state_dict(),
        },
        p,
    )


def load_mappo_checkpoint(agent: MAPPOAgent, path: str | Path) -> None:
    ckpt = torch.load(path, map_location="cpu", weights_only=True)
    agent.actor.load_state_dict(ckpt["actor_state_dict"])
    agent.critic.load_state_dict(ckpt["critic_state_dict"])
