# Worked Placement Example (Part G)

**Phase:** Phase 3.2–3.5 — Model Validation and Example  
**Disclaimer:** All numerical values below are **clearly labeled hypothetical values** for mathematical illustration, **not** experimental results.

---

## 1. Hypothetical Setup

- **Microservice Chain ($C_w$):** `Order Management (ORD)` $\rightarrow$ `Inventory (INV)` $\rightarrow$ `Payment Processing (PAY)`
  - Demands: $d_{\text{ORD}}^{\text{cpu}}=2, d_{\text{INV}}^{\text{cpu}}=2, d_{\text{PAY}}^{\text{cpu}}=2$ vCPU; $d^{\text{mem}}=512$ MB each.
  - Base processing times: $t_{\text{ORD}}^{\text{base}}=10\text{ ms}$, $t_{\text{INV}}^{\text{base}}=10\text{ ms}$, $t_{\text{PAY}}^{\text{base}}=15\text{ ms}$.
  - Workflow SLO: $D_w^{\text{SLO}} = 50\text{ ms}$.
- **Edge Worker Nodes:**
  - $n_1$: $C_{n_1}^{\text{cpu}}=4$ vCPU, $\mu_{n_1}=1.0$
  - $n_2$: $C_{n_2}^{\text{cpu}}=6$ vCPU, $\mu_{n_2}=1.5$ (fastest node, but capacity allows at most 3 pods or 2 pods if shared)
  - $n_3$: $C_{n_3}^{\text{cpu}}=4$ vCPU, $\mu_{n_3}=1.25$
- **Inter-Node Link Latencies (including transmission):**
  - $d^{\text{comm}}(n_1, n_2) = 25\text{ ms}$ (congested WAN/edge link), $d^{\text{comm}}(n_1, n_3) = 5\text{ ms}$, $d^{\text{comm}}(n_2, n_3) = 22\text{ ms}$, intra-node $= 0\text{ ms}$.

---

## 2. Candidate Placements

### Placement A: Greedy Individually-Fastest Node Placement
- `ORD` $\rightarrow n_1$ ($10\text{ ms}$), `INV` $\rightarrow n_2$ ($10/1.5 = 6.7\text{ ms}$), `PAY` $\rightarrow n_3$ ($15/1.25 = 12\text{ ms}$).
- **Processing Latency:** $10 + 6.7 + 12 = 28.7\text{ ms}$.
- **Communication Latency:** $d^{\text{comm}}(n_1, n_2) + d^{\text{comm}}(n_2, n_3) = 25 + 22 = 47\text{ ms}$.
- **End-to-End Chain Latency:** $28.7 + 47 = \mathbf{75.7\text{ ms}} > 50\text{ ms}$ (**SLO INFEASIBLE**).

### Placement B: Network-Aware Complete-Chain Placement
- `ORD` $\rightarrow n_1$ ($10\text{ ms}$), `INV` $\rightarrow n_1$ ($10\text{ ms}$), `PAY` $\rightarrow n_3$ ($12\text{ ms}$).
- **Resource Feasibility:** $n_1$ uses $2+2=4 \le 4$ vCPU; $n_3$ uses $2 \le 4$ vCPU (**FEASIBLE**).
- **Processing Latency:** $10 + 10 + 12 = 32.0\text{ ms}$.
- **Communication Latency:** $d^{\text{comm}}(n_1, n_1) + d^{\text{comm}}(n_1, n_3) = 0 + 5 = 5\text{ ms}$.
- **End-to-End Chain Latency:** $32.0 + 5 = \mathbf{37.0\text{ ms}} \le 50\text{ ms}$ (**SLO FEASIBLE**).

**Conclusion:** Independently placing microservices on faster nodes (Placement A) incurs $47\text{ ms}$ of inter-node delay and violates the $50\text{ ms}$ SLO, whereas complete-chain placement (Placement B) achieves $37.0\text{ ms}$ and satisfies all constraints.
