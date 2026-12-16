"""Node-level action masks for each of the 9 microservice agents."""

from __future__ import annotations

import numpy as np

from src.application_model.models import ApplicationDAG
from src.infrastructure.models import InfrastructureSnapshot


def compute_action_masks(
    dag: ApplicationDAG,
    snapshot: InfrastructureSnapshot,
) -> np.ndarray:
    """Return boolean mask of shape (num_agents, num_nodes) where True means node is locally eligible."""
    ms_ids = sorted(dag.microservices.keys())
    node_ids = sorted(snapshot.nodes.keys())
    masks = np.zeros((len(ms_ids), len(node_ids)), dtype=bool)

    for i, ms_id in enumerate(ms_ids):
        ms = dag.microservices[ms_id]
        for j, nid in enumerate(node_ids):
            node = snapshot.nodes[nid]
            if not node.available:
                continue
            if ms.eligible_nodes is not None and nid not in ms.eligible_nodes:
                continue
            if node.cpu_capacity_vcpu + 1e-9 < ms.demand.cpu_vcpu:
                continue
            if node.memory_capacity_mb + 1e-9 < ms.demand.memory_mb:
                continue
            masks[i, j] = True

        # Fallback: if all nodes masked, allow available nodes so Categorical doesn't receive all-False
        if not masks[i].any():
            for j, nid in enumerate(node_ids):
                if snapshot.nodes[nid].available:
                    masks[i, j] = True
            if not masks[i].any():
                masks[i, :] = True

    return masks
