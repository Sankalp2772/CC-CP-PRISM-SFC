# RL Reward and Constraint Design (Phase 5.4)

**CRITICAL REQUIREMENT:** Hard resource, availability, bandwidth, and SLO constraints are enforced **outside** the reward function via action masking and `OR-Tools` validation/repair—never via arbitrarily large negative reward penalties alone.

## 1. Reward Hierarchy & Approach Comparison
- **Priority 1:** Hard feasibility enforcement (handled by `ActionMask` + `OR-Tools`).
- **Priority 2:** Complete-chain SLO satisfaction (rewarded via positive SLO-compliance term / slack, never trading SLOs for acceptance ratio).
- **Priority 3:** Efficiency objectives (negative terms for normalized chain latency, node load imbalance, network congestion, and stateless migration overhead).
- **Comparison:** Compared Weighted Scalar Reward, Lexicographic Objective, and Constrained RL; **Recommended:** **Constrained-Gate + Normalized Scalar Efficiency Reward** (Priority 1 & 2 enforced by `OR-Tools` gate; Priority 3 optimized via normalized scalar reward without invented weights).
