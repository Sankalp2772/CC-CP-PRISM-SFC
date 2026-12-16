# End-to-End Chain Latency Formulation (Phase 3.5)

**Phase:** Phase 3.5 — Objective Functions and Constraints

---

## 1. Per-Microservice and Per-Edge Delay

- **Microservice Stage Delay ($D_i(t)$):** Processing time on assigned node plus pod queueing delay:
  $$D_i(t) = \sum_{n \in N_i} x_{i,n}(t) \frac{t_i^{\text{base}}}{\mu_n} + q_i(t)$$
- **Edge Communication Delay ($D_{i,j}^{\text{comm}}(t)$):**
  $$D_{i,j}^{\text{comm}}(t) = \sum_{u \in N_i} \sum_{v \in N_j} z_{i,j,u,v}(t) \, d_{i,j}^{\text{comm}}(u, v, t)$$

---

## 2. Sequential, Parallel, and Conditional Workflow Latency

- **Sequential Chain:** For a purely sequential chain $C_w = (m_1 \rightarrow m_2 \rightarrow \dots \rightarrow m_k)$:
  $$L_{C_w}(t) = \sum_{r=1}^{k} D_{m_r}(t) + \sum_{r=1}^{k-1} D_{m_r, m_{r+1}}^{\text{comm}}(t)$$
- **Parallel Branches with Synchronization:** When stage $i$ invokes parallel branches $B_1, B_2$ that synchronize at $i$, the combined branch latency is $\max(L_{B_1}(t), L_{B_2}(t))$, **not** $L_{B_1}(t) + L_{B_2}(t)$.
- **Conditional Branches & Asynchronous Services:** Conditional edges contribute only when traversed ($\pi_{i,j}^w$); asynchronous edges (e.g., `Notification`) execute off the synchronous critical path and are excluded from synchronous user-facing $L_{C_w}(t)$.

---

## 3. Application P95 Latency Estimation

Application P95 latency **cannot** be computed by summing average stage latencies. Instead, over an evaluation window of admitted requests $R_{\text{adm}}$, each request $r \in R_{\text{adm}}$ experiences a realized end-to-end critical-path latency $L_{\text{DAG}}(r)$ reflecting instantaneous queueing and link congestion. The P95 latency is the empirical 95th percentile of $\{L_{\text{DAG}}(r)\}_{r \in R_{\text{adm}}}$:

$$L_{\text{app}}^{P95} = \inf \left\{ \ell \in \mathbb{R}_{\ge 0} \;\middle|\; \frac{1}{|R_{\text{adm}}|} \sum_{r \in R_{\text{adm}}} \mathbb{I}(L_{\text{DAG}}(r) \le \ell) \ge 0.95 \right\}$$
