"""Scheduler registry and factory."""

from __future__ import annotations

from typing import Dict, Type

from src.schedulers.heuristics import (
    BestFitScheduler,
    ChainAwareGreedyScheduler,
    FirstFitScheduler,
    NetworkAwareGreedyScheduler,
    PredictiveNetworkAwareScheduler,
)
from src.schedulers.interface import BaseScheduler

SCHEDULER_REGISTRY: Dict[str, Type[BaseScheduler]] = {
    "B1": FirstFitScheduler,
    "B2": BestFitScheduler,
    "B3": NetworkAwareGreedyScheduler,
    "B4": ChainAwareGreedyScheduler,
    "B5": PredictiveNetworkAwareScheduler,
}


def create_scheduler(name: str) -> BaseScheduler:
    """Instantiate a registered scheduler by key (B1-B5)."""
    if name not in SCHEDULER_REGISTRY:
        raise ValueError(f"Unknown scheduler '{name}'. Available: {list(SCHEDULER_REGISTRY.keys())}")
    return SCHEDULER_REGISTRY[name]()
