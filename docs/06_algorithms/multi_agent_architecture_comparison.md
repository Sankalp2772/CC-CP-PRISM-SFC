# Multi-Agent Architecture Comparison (Phase 5.3)

**Phase:** Phase 5.3 — Cooperative MAPPO Architecture

## 1. Candidate Agent Decompositions

| Design | Agent Mapping | Pros | Cons | Suitability for 5-Node, 9-MS Topology |
| :--- | :--- | :--- | :--- | :--- |
| **Design A: Per-Node** | 1 agent per edge worker node (5 agents) | Natural local resource view | Hard to coordinate ordered multi-hop microservice chains; conflicting bids for same pod. | Low–Moderate |
| **Design B: Per-Microservice (Recommended)** | 1 agent per microservice (9 agents) | Each agent selects an eligible node $n \in N_i$; directly models DAG/chain dependencies and scales cleanly with $V$. | Agents share node CPU/memory and link bandwidth, requiring centralized critic + `OR-Tools` feasibility gate. | **High (Most Defensible)** |
| **Design C: Hierarchical** | High-level workflow coordinator + low-level node agents | Separates chain vs. node decisions | Unnecessary coordination complexity for a 5-node single cluster. | Low (Over-engineered) |

**Recommendation:** **Design B (One Agent per Microservice, 9 agents)** under CTDE MAPPO.
- **Shared Microservices & DAG Ordering:** Shared services (`GW`, `AUTH`, `ORD`) are represented as single agents whose observations include aggregate workflow rates $\lambda_i(t)$ and chain memberships, avoiding duplicate placement.
- **Resource & Link Conflicts:** Simultaneous agent actions can still conflict on node CPU/memory or shared-link bandwidth; these are resolved globally by `OR-Tools` validation/bounded repair and penalized/attributed via the centralized critic.
- **Alternative Preserved:** Design A (5 per-node agents) is preserved as a conceptual alternative for empirical evaluation if needed.
