# Prometheus and OpenTelemetry Integration (Phase 4.4)

- **Prometheus:** Scrapes node CPU/memory (`node-exporter`), pod resource usage (`cAdvisor`), and available network interface metrics into historical time-series.
- **OpenTelemetry:** Injects `trace_id` / `span_id` across the 9 E-commerce microservices to capture per-hop communication timing, workflow execution paths, and empirical end-to-end / P95 latencies.
- **Simulation vs. Real Telemetry:** `SimPy` emits exact synthetic metrics/traces; real Kubernetes telemetry is subject to scrape intervals, sampling, and clock skew.
