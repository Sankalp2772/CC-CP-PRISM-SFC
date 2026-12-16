# PRISM-SFC — Limitations and Future Work

1. **RL Training Budget:** 15 training episodes and `n = 5` seeds are insufficient to claim statistical significance or RL convergence over `B4`.
2. **Live Kubernetes Cluster:** `KubernetesAdapter` is unit- and mock-tested only; live-cluster execution remains outstanding.
3. **Stateful Migration:** Transparent live migration of stateful containers is not supported or claimed.
4. **Future Work:** Multi-hundred-episode RL training, live KIND cluster validation, and Prometheus network telemetry integration.
