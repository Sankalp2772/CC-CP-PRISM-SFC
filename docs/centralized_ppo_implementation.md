# PRISM-SFC Phase 6.6 — Centralized PPO Implementation

**Status:** `PHASE 6.6 — APPROVED`

## 1. Architecture (`src/rl/centralized_policy.py`, `src/rl/centralized_ppo.py`)
- **`CentralizedPolicy`**: Single centralized actor-critic network mapping `global_state` (1D cluster/network/workload vector) through a 2-layer `Tanh` MLP (`hidden_dim=128`) to:
  - **Policy head**: `9 x 5` logits representing joint placement of all 9 microservices across 5 edge nodes, masked by `action_mask` (`-1e9` for ineligible/unavailable nodes).
  - **Value head**: Scalar state-value estimate `V(s_global)`.
- **`CentralizedPPOAgent`**:
  - GAE (`gamma=0.99`, `gae_lambda=0.95`), PPO clipped objective (`clip_eps=0.2`), entropy regularization (`0.01`), minibatch updates (`minibatch_size=4`, `ppo_epochs=4`), gradient clipping (`0.5`).
  - **Repair-aware PG treatment**: Transitions with `outcome in ("REPAIRED_FEASIBLE", "REJECTED")` are excluded from the actor policy-gradient loss (`pg_mask = 0.0`), while the value head updates on the actual observed return.
  - Checkpoint save/load via `save_checkpoint()` / `load_checkpoint()`.
