# PRISM-SFC Microservice DAG and Chain Model

**Phase:** Phase 3.1 — System Model Definition

---

## 1. Core Modelling Distinctions

| Concept | Definition |
| :--- | :--- |
| **Application DAG** | The complete directed acyclic dependency graph $G_{\text{app}} = (V_{\text{ms}}, E_{\text{dep}})$ of all 9 E-commerce microservices and their possible call edges. Contains branches, shared nodes, and parallel paths. |
| **Ordered Microservice Chain (SFC)** | A specific ordered sequence of interdependent application microservices $(m_1 \rightarrow m_2 \rightarrow \dots \rightarrow m_k)$ derived from $G_{\text{app}}$ for a given request workflow. **Not** an NFV middlebox chain. |
| **Request Execution Path** | The runtime traversal of a specific request instance through an ordered chain (including conditional branches and async fan-out). |
| **Kubernetes Pod** | The atomic scheduling/deployment unit on an edge worker node encapsulating one microservice container. |
| **Microservice Instance** | A running pod replica of a microservice $m \in V_{\text{ms}}$ serving incoming invocations. |

---

## 2. E-Commerce + Digital Payment Application DAG

```mermaid
flowchart LR
    GW["API Gateway"] --> AUTH["Authentication"]
    GW --> CAT["Product Catalogue"]
    GW --> CART["Shopping Cart"]
    GW --> ORD["Order Management"]
    ORD --> INV["Inventory"]
    ORD --> PAY["Payment Processing"]
    PAY --> FRAUD["Fraud Detection"]
    ORD -.->|Async| NOTIF["Notification"]
    PAY -.->|Async| NOTIF
```

- **Branching & Shared Services:** `API Gateway` and `Authentication` fan out to multiple workflows. `Order Management` coordinates `Inventory` and `Payment Processing` conditionally.
- **Parallel Execution:** `Authentication` and `Product Catalogue` lookup may execute concurrently; `Notification` executes asynchronously off the synchronous critical path.

---

## 3. Representative E-Commerce Workflows (Derived Chains)

1. **Workflow 1 — Product Browsing:**
   - *Chain:* `API Gateway -> Authentication -> Product Catalogue`
   - *Characteristics:* Read-heavy, high arrival rate, tight user-facing latency SLO.
2. **Workflow 2 — Order Placement (with Conditional Stock Check):**
   - *Chain:* `API Gateway -> Authentication -> Shopping Cart -> Order Management -> Inventory` (with async branch `-> Notification`)
   - *Characteristics:* Moderate arrival rate, critical-path latency governed by synchronous `Order Management -> Inventory` hop.
3. **Workflow 3 — Payment Processing & Fraud Screening:**
   - *Chain:* `API Gateway -> Authentication -> Order Management -> Payment Processing -> Fraud Detection` (with async branch `-> Notification`)
   - *Characteristics:* Compute-intensive (`Fraud Detection`), strict end-to-end chain SLO, sensitive to inter-node communication latency.
