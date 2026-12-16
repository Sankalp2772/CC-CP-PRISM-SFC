# PRISM-SFC Phase 6.5 — Cooperative MAPPO Implementation

## 1. Gymnasium Environment (`src/rl/environment.py`)
- `PrismSfcEnv`: 9-agent CTDE environment (`MultiDiscrete([5] * 9)`).
- `observation.py`: Builds causal global state and per-agent observations from immutable snapshots (no future-information leakage).
- `action_mask.py`: Node-level eligibility and capacity masks per microservice agent.
- `feedback.py`: Distinguishes `ORIGINAL_FEASIBLE`, `REPAIRED_FEASIBLE`, `REJECTED`, and `FAILED_MIGRATION`. Efficiency-only reward; hard constraints are enforced by OR-Tools, not large negative penalties.

## 2. Actor-Critic & Training (`actor.py`, `critic.py`, `mappo.py`, `checkpoint.py`, `training.py`)
- `SharedActor`: Parameter-shared MLP with microservice ID embeddings (`nn.Embedding(9, 16)`) and masked `Categorical` distribution.
- `CentralizedCritic`: State-value network `V(s_global)`.
- `MAPPOAgent`: GAE, PPO clipped objective, entropy regularization, gradient clipping, and PyTorch checkpoint save/load.

## 3. PPO Learning-Feedback Correction
- Transitions whose candidate action was altered by OR-Tools repair (`REPAIRED_FEASIBLE`) or rejected (`REJECTED`) are **excluded from the PPO actor policy-gradient update** (`pg_mask = 0.0`) so the policy is never trained as though a repaired placement was sampled from its own policy.
- The centralized critic `V(s_global)` continues to update on the actual observed return of the executed outcome.
