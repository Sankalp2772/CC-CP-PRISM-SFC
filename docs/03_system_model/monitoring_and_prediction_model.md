# PRISM-SFC Monitoring and Prediction Model

**Phase:** Phase 3.1 — System Model Definition  
**Note:** Exact prediction horizon and feature-engineering window are deferred to Phase 3.2/Phase 4.

---

## 1. Telemetry Collected

| Telemetry Category | Metrics Collected | Target / Simulated Source |
| :--- | :--- | :--- |
| **Node Resource Metrics** | CPU utilization, memory utilization, node availability | **Prometheus** (node-exporter / kubelet metrics) |
| **Pod-Level Resource Metrics** | Per-pod CPU/memory usage, pod readiness, migration events | **Prometheus** (cAdvisor / kube-state-metrics) |
| **Inter-Node Network Metrics** | Link RTT/latency, available bandwidth, bandwidth utilization, packet loss, congestion | **Prometheus** + network probes |
| **Request & Chain Latency** | Per-hop communication latency, end-to-end microservice-chain latency, P95 latency | **OpenTelemetry** (distributed tracing spans) |
| **Workload Information** | Incoming request rate $\lambda(t)$, workflow mix $p_w(t)$, active concurrent requests | **OpenTelemetry** + API Gateway metrics |

---

## 2. Proposed Role of XGBoost Network Forecasting

- **Objective:** Forecast short-horizon inter-node link latency and available bandwidth from normalized historical telemetry windows.
- **Integration:** Predicted link states are supplied to the orchestration control loop so placement decisions proactively avoid links expected to congest or degrade, reducing reactive SLO violations and unnecessary migrations.
- **Fallback:** If telemetry is stale or missing, the predictor falls back to conservative baseline estimates.
