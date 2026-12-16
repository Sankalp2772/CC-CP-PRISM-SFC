"""Factored multi-discrete action space decoding for 9 microservice agents x 5 candidate nodes."""

from __future__ import annotations

from typing import Dict, Sequence
import numpy as np

from src.application_model.models import ApplicationDAG
from src.infrastructure.models import InfrastructureSnapshot


def decode_joint_action(
    actions: Sequence[int] | np.ndarray,
    dag: ApplicationDAG,
    snapshot: InfrastructureSnapshot,
) -> Dict[str, str]:
    """Map factored action vector of length 9 to {ms_id: node_id}."""
    ms_ids = sorted(dag.microservices.keys())
    node_ids = sorted(snapshot.nodes.keys())
    if len(actions) != len(ms_ids):
        raise ValueError(f"Expected {len(ms_ids)} agent actions, got {len(actions)}")
    return {ms_ids[i]: node_ids[int(actions[i])] for i in range(len(ms_ids))}
