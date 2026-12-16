# Hybrid Feasibility Algorithm (Phase 5.4)

1. **Action Masking:** Exclude nodes $n$ where $a_n=0$ or $(A_n^{\text{cpu}} < d_i^{\text{cpu}} \lor A_n^{\text{mem}} < d_i^{\text{mem}})$.
2. **Hard & SLO Validation (`OR-Tools`):** Check node CPU/memory sums, link bandwidth $B_l^{\text{used}} \le \tilde{B}_l^{\text{avail}}$, and complete-chain SLOs $L_{C_w} + \delta_w \le D_w^{\text{SLO}}$.
3. **Bounded Repair:** If invalid, solve a local `OR-Tools` MILP/CP-SAT minimizing Hamming distance $\sum_{i,n} |x'_{i,n} - x_{i,n}|$ subject to Priority 1 & 2 constraints within timeout $\tau_{\text{repair}}$.
4. **Safe Rejection:** If unrepairable or timeout, return `REJECTED` and preserve running placements.
