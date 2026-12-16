# Complete-Chain SLO Validation Algorithm (Phase 5.5)

## 1. Workflow Latency Evaluation
For each workflow $w \in W$:
1. Compute per-stage delay $D_i(t) = t_i^{\text{base}}/\mu_{n(i)} + q_i(t)$.
2. Compute per-edge communication delay $d_{i,j}^{\text{comm}}(n(i), n(j), t)$ (`0` if $n(i) = n(j)$).
3. Traverse $C_w$ in topological order:
   - **Sequential edges:** Accumulate $D_i + d_{i,j}^{\text{comm}}$.
   - **Parallel branches:** Take $\max$ across synchronized branches.
   - **Conditional edges:** Include weighted/worst-case branch per $\pi_{i,j}^w$.
   - **Async `Notification`:** Detached off critical path (excluded from synchronous $L_{C_w}$).
4. **SLO Gate:** Verify $L_{C_w}(t) + \delta_w \le D_w^{\text{SLO}}$ for all $w \in W$.
