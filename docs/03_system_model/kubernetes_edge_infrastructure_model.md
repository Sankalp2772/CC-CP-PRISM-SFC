# PRISM-SFC Kubernetes Edge Infrastructure Model

**Phase:** Phase 3.1 — System Model Definition  
**Scope:** Single Kubernetes cluster containing multiple heterogeneous edge worker nodes (`ADR-0005`).

---

## 1. Cluster Architecture

- **Kubernetes Control Plane:** Manages cluster state, pod scheduling bindings, and telemetry/orchestration interfaces (`kube-apiserver`, custom PRISM-SFC scheduler/controller). Control-plane nodes do not host application microservice pods.
- **Edge Worker Nodes ($N$):** Heterogeneous physical or virtual edge nodes hosting containerized microservice pods.
- **Pods & Microservice-to-Pod Mapping:** Each microservice $m \in V_{\text{ms}}$ runs in its own Kubernetes pod. A pod is assigned to exactly one eligible worker node $n \in N$ at any time.
- **Resource & Eligibility Attributes:** Each node $n$ has total CPU capacity $C_n^{\text{cpu}}$, total memory capacity $C_n^{\text{mem}}$, currently available resources $(A_n^{\text{cpu}}, A_n^{\text{mem}})$, node availability status $a_n \in \{0, 1\}$, and processing speed/capacity factor $\mu_n$.
- **Pod Placement Eligibility:** A node $n$ is eligible for pod $p$ iff $a_n = 1$, $A_n^{\text{cpu}} \ge d_p^{\text{cpu}}$, $A_n^{\text{mem}} \ge d_p^{\text{mem}}$, and any node-selector/affinity constraints are satisfied.

---

## 2. Illustrative Heterogeneous Edge Topology (5 Worker Nodes)

> **Note:** All numerical values below are **illustrative symbolic parameters** for modelling clarity, **not** measured hardware specifications.

| Node ID | Edge Tier (Illustrative) | CPU Capacity (vCPU) | Memory Capacity (GB) | Relative Processing Factor | Availability |
| :--- | :--- | :---: | :---: | :---: | :---: |
| `edge-node-01` | Near-Edge Gateway | 4 | 8 | $1.0\times$ | Active |
| `edge-node-02` | Near-Edge Compute | 8 | 16 | $1.2\times$ | Active |
| `edge-node-03` | Regional Edge Server | 16 | 32 | $1.5\times$ | Active |
| `edge-node-04` | AI/Inference Edge Node | 16 | 64 | $1.8\times$ | Active |
| `edge-node-05` | Constrained Far-Edge | 4 | 4 | $0.8\times$ | Active |
