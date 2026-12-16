# Application and Workload Component Design (Phase 4.2)

## 1. Application & DAG Management Component
- **Application Model Loader:** Reads `ApplicationDAGSpec` JSON/YAML configs for the E-commerce + Digital Payment Ecosystem.
- **Microservice Registry:** Stores the 9 microservices (`GW`, `AUTH`, `CAT`, `CART`, `ORD`, `INV`, `PAY`, `FRAUD`, `NOTIF`) with $d_i^{\text{cpu}}, d_i^{\text{mem}}, t_i^{\text{base}}$, sync/async flags, and stateless-migratable metadata.
- **DAG Manager:** Builds `NetworkX` directed graph $G=(V,E)$, validates acyclicity (`FR-01`), and prevents duplicate counting of shared services.
- **Workflow Definition Manager:** Registers workflows $W=\{w_1, w_2, w_3\}$ with selection probabilities $p_w(t)$ and conditional edge probabilities $\pi_{i,j}^w$.
- **Ordered Microservice-Chain Generator:** Extracts valid ordered chains $C_w$ from $G$ (`FR-02`), preserving parallel branch synchronization ($\max$) and excluding async `Notification` from synchronous critical-path latency.
- **Inputs/Outputs:** `ApplicationDAGSpec` $\rightarrow$ Validated `NetworkX` DAG + `MicroserviceChain` list. **Deps:** `NetworkX`.

## 2. Workload Generator Component
- **Request Arrival Generator:** Emits external arrivals at $\lambda(t)$ (`req/s`) using seeded stochastic processes.
- **Workflow Selection Mechanism:** Samples workflow $w \in W$ according to $p_w(t)$.
- **Request Payload & Invocation-Rate Generator:** Attaches payload sizes $s_{i,j}$ and computes aggregate $\lambda_{i,j}(t) = \lambda(t)\sum_w p_w(t)\pi_{i,j}^w$.
- **Burst Workload Generator & Concurrent Request Tracker:** Injects configurable flash-sale bursts and tracks active in-flight `RequestContext` instances.
- **Inputs/Outputs:** Workload config + seed $\rightarrow$ `WorkloadState` + `RequestContext` events. **Deps:** `SimPy` (simulation clock).
