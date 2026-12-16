# Placement Decision Variables (Phase 3.4)

**Phase:** Phase 3.4 — Decision Variables and Placement Model

---

## 1. Primary Placement Variables

For each microservice pod $i \in V$ (assuming one active pod instance per microservice in the initial model) and eligible edge worker node $n \in N_i \subseteq N$:

$$x_{i,n}(t) \in \{0, 1\}$$

where $x_{i,n}(t) = 1$ if microservice $i$ is assigned to node $n$ at step $t$, and $0$ otherwise.

- **Single-Node Assignment:** $\sum_{n \in N_i} x_{i,n}(t) = 1 \quad \forall i \in V$ (for admitted active pods).
- **Node Availability:** $x_{i,n}(t) \le a_n(t) \quad \forall i \in V, n \in N_i$.

---

## 2. Linearized Inter-Node Edge Placement Variables

For each dependency edge $(i, j) \in E$ and node pair $(u, v) \in N_i \times N_j$, let $z_{i,j,u,v}(t) \in \{0, 1\}$ indicate whether $i$ is on $u$ and $j$ is on $v$ ($z_{i,j,u,v}(t) = x_{i,u}(t) \cdot x_{j,v}(t)$), linearized as:

$$z_{i,j,u,v}(t) \le x_{i,u}(t), \quad z_{i,j,u,v}(t) \le x_{j,v}(t), \quad z_{i,j,u,v}(t) \ge x_{i,u}(t) + x_{j,v}(t) - 1$$

- **Link Bandwidth Consumption:** Edge $(i, j)$ consumes $b_{i,j}(t)$ on link $l$ iff $u \neq v$ and $l \in P(u, v)$. Total bandwidth used on link $l$ is:
  $$B_l^{\text{used}}(t) = \sum_{(i,j) \in E} \sum_{\substack{u \in N_i, v \in N_j \\ u \neq v,\; l \in P(u,v)}} b_{i,j}(t) \, z_{i,j,u,v}(t)$$

---

## 3. Stateless Migration Variables

Given previous placement $x_{i,n}^{\text{prev}}$, microservice $i$ migrates at step $t$ iff $m_i(t) = 1$, where:

$$m_i(t) = \frac{1}{2} \sum_{n \in N_i} \left| x_{i,n}(t) - x_{i,n}^{\text{prev}} \right| \in \{0, 1\}$$

- **Stateless-Migratable Assumption (`ASM-01`):** Only stateless/externalized-state pod re-instantiation overhead $c_i^{\text{mig}}$ (`ms` / `MB`) is modeled; stateful live memory migration is not claimed.
