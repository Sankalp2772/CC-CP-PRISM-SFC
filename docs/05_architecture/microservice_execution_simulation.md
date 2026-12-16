# Microservice Execution Simulation (Phase 4.4)

## 1. Per-Invocation Lifecycle
1. **Request Arrival:** `RequestContext` enters `API Gateway` (`GW`).
2. **Pod Queueing & Service:** Each microservice $i$ on node $n$ is modeled as a `SimPy` Resource/Store queue; request waits $q_i(t)$ then consumes CPU processing time $t_i^{\text{base}} / \mu_n$.
3. **Completion & Output Delivery:** On completion, `RequestContext` advances along outgoing DAG edges $(i, j) \in E$.

## 2. DAG & Chain Semantics
- **Sequential Stages:** Cumulative sum of stage processing, queueing, and inter-node communication delays.
- **Parallel Branches & Synchronization:** Parallel invocations (e.g., `AUTH || CAT`) spawn concurrent `SimPy` processes; the parent waits via `simpy.AllOf` ($\max$ completion time).
- **Conditional Execution:** Edges $(i, j)$ are sampled according to $\pi_{i,j}^w$.
- **Shared Microservices:** Concurrent requests share the same single pod queue for shared services (`GW`, `AUTH`, `ORD`).
- **Asynchronous Services:** `Notification` (`NOTIF`) is spawned as a detached `SimPy` process off the synchronous critical path.
