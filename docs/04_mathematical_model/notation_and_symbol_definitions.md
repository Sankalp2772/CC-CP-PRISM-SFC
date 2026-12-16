# PRISM-SFC Notation and Symbol Definitions

**Phase:** Phase 3.2–3.5 — Mathematical System Formulation  
**Status:** `DRAFT — AWAITING HUMAN REVIEW`

---

## 1. Sets and Indices

| Symbol | Definition |
| :--- | :--- |
| $V$ | Set of all 9 application microservices in the E-commerce + Digital Payment DAG ($i, j \in V$). |
| $E$ | Set of directed dependency/communication edges $(i, j) \in E$ in the application DAG. |
| $W$ | Set of request workflows $w \in W$ (e.g., Product Browsing, Order Placement, Payment Processing). |
| $C_w$ | Ordered microservice chain (or DAG subgraph with parallel/conditional branches) for workflow $w \in W$. |
| $N$ | Set of heterogeneous Kubernetes edge worker nodes ($n, u, v \in N$). |
| $N_i \subseteq N$ | Subset of eligible worker nodes for microservice $i \in V$. |
| $L$ | Set of directed/undirected communication links $l \in L$ in the network graph $H = (N, L)$. |
| $P(u, v) \subseteq L$ | Fixed shortest/routing path of links between worker nodes $u, v \in N$ ($P(u, u) = \emptyset$). |
| $T$ | Discrete orchestration time steps $t \in T$. |

---

## 2. Application & Workload Parameters

| Symbol | Unit | Definition |
| :--- | :---: | :--- |
| $d_i^{\text{cpu}}$ | `vCPU` | CPU demand of microservice pod $i \in V$. |
| $d_i^{\text{mem}}$ | `MB` | Memory demand of microservice pod $i \in V$. |
| $t_i^{\text{proc}}(n)$ | `ms` | Processing time of microservice $i$ on node $n$ ($t_i^{\text{base}} / \mu_n$). |
| $q_i(t)$ | `ms` | Pod-level queueing delay at microservice $i$ at time $t$. |
| $s_{i,j}$ | `MB` / `Mb` | Average payload size per invocation on edge $(i, j) \in E$. |
| $\lambda(t)$ | `req/s` | Total external request arrival rate at time $t$. |
| $p_w(t)$ | `ratio` | Selection probability of workflow $w \in W$ ($\sum_{w \in W} p_w(t) = 1$). |
| $\pi_{i,j}^w$ | `ratio` | Conditional invocation probability of edge $(i, j)$ given workflow $w$. |
| $\lambda_{i,j}(t)$ | `req/s` | Aggregate invocation rate on edge $(i, j)$ across all workflows at time $t$. |
| $b_{i,j}(t)$ | `Mbps` | Bandwidth demand of edge $(i, j)$ at time $t$ ($\lambda_{i,j}(t) \cdot s_{i,j}$). |
| $D_w^{\text{SLO}}$ | `ms` | End-to-end latency SLO deadline for workflow $w \in W$ (configurable parameter). |

---

## 3. Infrastructure, Network & Forecasting Parameters

| Symbol | Unit | Definition |
| :--- | :---: | :--- |
| $C_n^{\text{cpu}}, C_n^{\text{mem}}$ | `vCPU`, `MB` | Total CPU and memory capacity of edge worker node $n \in N$. |
| $A_n^{\text{cpu}}(t), A_n^{\text{mem}}(t)$ | `vCPU`, `MB` | Available CPU and memory on node $n$ at time $t$. |
| $a_n(t) \in \{0,1\}$ | `binary` | Availability of node $n$ at time $t$ ($1$ if active). |
| $\mu_n$ | `factor` | Relative processing speed factor of node $n$ ($\mu_n > 0$). |
| $d_l^{\text{base}}$ | `ms` | Base propagation latency of link $l \in L$. |
| $B_l^{\text{cap}}, B_l^{\text{avail}}(t)$ | `Mbps` | Total and available bandwidth capacity of link $l$ at time $t$. |
| $\hat{d}_l(t), \hat{B}_l^{\text{avail}}(t)$ | `ms`, `Mbps` | Forecasted link latency and available bandwidth (from `XGBoost`, proposed). |
| $\tilde{d}_l(t), \tilde{B}_l^{\text{avail}}(t)$ | `ms`, `Mbps` | Effective link latency and bandwidth used by scheduler (forecast or stale fallback). |
| $a_l(t) \in \{0,1\}$ | `binary` | Availability of link $l$ at time $t$. |

---

## 4. Decision & State Variables

| Symbol | Domain | Definition |
| :--- | :---: | :--- |
| $x_{i,n}(t)$ | $\{0, 1\}$ | $1$ if microservice pod $i \in V$ is placed on worker node $n \in N$ at time $t$; $0$ otherwise. |
| $x_{i,n}^{\text{prev}}$ | $\{0, 1\}$ | Previous placement of microservice $i$ on node $n$ at $t - 1$. |
| $z_{i,j,u,v}(t)$ | $\{0, 1\}$ | $1$ if $x_{i,n}(t)=1$ (with $n=u$) and $x_{j,v}(t)=1$ for edge $(i,j) \in E$. |
| $m_i(t)$ | $\{0, 1\}$ | Migration indicator: $1$ if microservice $i$ changed node between $t-1$ and $t$. |
| $y_w(t)$ | $\{0, 1\}$ | Admission / SLO feasibility indicator for workflow $w$ at time $t$. |
