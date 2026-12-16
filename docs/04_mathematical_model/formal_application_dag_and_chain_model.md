# Formal Application DAG and Microservice-Chain Model (Phase 3.2)

**Phase:** Phase 3.2 — Formal Application DAG and Chain Model

---

## 1. Application DAG $G = (V, E)$

The E-commerce + Digital Payment application is modeled as a Directed Acyclic Graph $G = (V, E)$, where:
- **Vertices ($V$):** The 9 containerized microservices:
  $$V = \{\text{GW}, \text{AUTH}, \text{CAT}, \text{CART}, \text{ORD}, \text{INV}, \text{PAY}, \text{FRAUD}, \text{NOTIF}\}$$
  representing `API Gateway`, `Authentication`, `Product Catalogue`, `Shopping Cart`, `Order Management`, `Inventory`, `Payment Processing`, `Fraud Detection`, and `Notification`.
- **Directed Edges ($E$):** Each edge $(i, j) \in E$ denotes a synchronous or asynchronous invocation dependency from microservice $i$ to microservice $j$, carrying payload $s_{i,j}$ (`Mb`).

---

## 2. Ordered Microservice Chains and Workflows ($W$)

A workflow $w \in W$ is represented by a valid directed subgraph/path $C_w \subseteq G$ (not flattening the entire DAG into one linear chain):
1. **Product Browsing ($w_1$):** $\text{GW} \rightarrow (\text{AUTH} \parallel \text{CAT})$ — parallel authentication and catalogue lookup, synchronized at `GW`.
2. **Order Placement ($w_2$):** $\text{GW} \rightarrow \text{AUTH} \rightarrow \text{CART} \rightarrow \text{ORD} \rightarrow \text{INV}$ (plus async branch $\text{ORD} \dashrightarrow \text{NOTIF}$ off the synchronous critical path).
3. **Payment Processing ($w_3$):** $\text{GW} \rightarrow \text{AUTH} \rightarrow \text{ORD} \rightarrow \text{PAY} \rightarrow \text{FRAUD}$ (conditional on `INV` success, plus async $\text{PAY} \dashrightarrow \text{NOTIF}$).

- **Conditional Execution:** Each edge $(i, j)$ in workflow $w$ has conditional invocation probability $\pi_{i,j}^w \in [0, 1]$.
- **Parallel Branches:** When $i$ invokes $\{j_1, j_2\}$ in parallel and synchronizes before returning, the stage latency is $\max(L_{j_1}, L_{j_2})$ rather than $L_{j_1} + L_{j_2}$.
- **Shared Microservices:** `GW`, `AUTH`, `ORD`, and `NOTIF` are shared across workflows.

---

## 3. Workload Parameters (No Double-Counting)

At time $t$, external requests arrive at rate $\lambda(t)$ (`req/s`) with workflow probabilities $p_w(t)$ ($\sum_{w \in W} p_w(t) = 1$). The aggregate invocation rate on any edge $(i, j) \in E$ is:

$$\lambda_{i,j}(t) = \lambda(t) \sum_{w \in W} p_w(t) \, \pi_{i,j}^w$$

The resulting bandwidth demand on edge $(i, j)$ is $b_{i,j}(t) = \lambda_{i,j}(t) \cdot s_{i,j}$ (`Mbps`), ensuring shared edges are counted exactly once.
