# PRISM-SFC Migration and Rescheduling Model

**Phase:** Phase 3.1 — System Model Definition

---

## 1. Triggers for Microservice Migration

- **Dynamic Network Degradation:** Predicted or observed inter-node link latency spikes or bandwidth congestion that threaten end-to-end microservice-chain SLOs.
- **Resource Pressure & Node Unavailability:** CPU/memory saturation or node failure on an edge worker node degrading pod processing times.

---

## 2. Stateless Migration Assumption

- **Initial Model Assumption:** All microservice pods are modeled as **stateless-migratable** (assuming any persistent state in `Shopping Cart`, `Order Management`, or `Inventory` is externalized to a backing store). **Stateful live memory/disk migration is not claimed or supported in the initial model.**
- **Migration Cost:** Each pod migration still incurs non-zero **migration overhead** (container startup/teardown delay, transient request-routing disruption, and control-plane/image overhead).

---

## 3. Placement Stability and Avoiding Unnecessary Migrations

- **Net-Benefit Criterion:** A pod is migrated only when the expected end-to-end chain latency or SLO improvement outweighs the configured migration overhead, or when hard resource/availability constraints require it.
- **Anti-Thrashing:** Oscillatory migrations across consecutive intervals are penalized via **Placement Stability** and **Unnecessary Rescheduling Rate** (`metric_dictionary.md`).
