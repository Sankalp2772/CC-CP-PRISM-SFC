# Kubernetes Adapter Detailed Design (Phase 4.4)

**Scope:** Single Kubernetes cluster with heterogeneous edge worker nodes (`ADR-0005`), standard pod & Service networking (`ADR-0002`). No Karmada or NSM.

- **Kubernetes API Interaction:** Reads `Node` (`status.allocatable`, `Ready` condition) and `Pod` (`spec.nodeName`, `status.phase`, `Ready`) objects; uses `ClusterIP` Services for microservice-to-microservice routing.
- **Simulation vs. Real Cluster:** `SimPy` models idealized discrete-event delays; real Kubernetes introduces container image pulls, CNI routing overhead, and API-server latency.
