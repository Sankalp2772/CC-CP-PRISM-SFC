# Concurrent Workload and Resource Accounting Validation (Part D)

**Phase:** Phase 3.6–3.7 — Concurrency & Resource Validation

---

## 1. Validation Checklist

- **Pod-Level Memory & CPU:** Memory $d_i^{\text{mem}}$ and baseline CPU $d_i^{\text{cpu}}$ are accounted for per pod $i \in V$, summed across all pods co-located on node $n$ ($\sum_{i \in V} d_i^{\text{cpu}} x_{i,n}(t) \le C_n^{\text{cpu}}$).
- **Shared Microservices:** Because there is one active pod instance per microservice in the initial model, shared microservices (`GW`, `AUTH`, `ORD`, `NOTIF`) are **not** allocated duplicate pod footprints per workflow.
- **Aggregate Invocation Rate & Queueing:** Microservice $i$ experiences aggregate invocation rate $\lambda_i(t) = \lambda(t) \sum_{w \in W} p_w(t) \pi_i^w$ (`req/s`), which drives pod queueing delay $q_i(t)$ in `SimPy`.
- **Limitation of Static Average Demand:** If $d_i^{\text{cpu}}$ is treated as a static average, bursty $\lambda_i(t)$ spikes can cause CPU saturation and queueing not captured by static capacity alone.
- **Proposed Extension (No Autoscaling/Replicas Required):** Model dynamic CPU utilization as $d_i^{\text{cpu}}(\lambda_i(t)) = d_i^{\text{base}} + \gamma_i \lambda_i(t)$ (capped by node capacity) while keeping single-pod-per-microservice placement.
