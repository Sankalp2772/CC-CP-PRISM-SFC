# PRISM-SFC Input and Output Data Contracts (Revised)

**Phase:** Phase 2 — System Requirements Engineering  
**Domain:** E-commerce + Digital Payment Ecosystem  
**Convention:** Input specifications are strictly separated from calculated/predicted data and scheduler outputs.

---

## A. Application DAG Specification (`Input`)

```json
{
  "app_id": "ecommerce-checkout-01",
  "priority": 1,
  "deadline_ms": 150.0,
  "microservices": [
    { "ms_id": "api-gateway", "cpu_demand": 0.5, "memory_mb": 256, "processing_time_ms": 4.0 },
    { "ms_id": "authentication", "cpu_demand": 0.5, "memory_mb": 256, "processing_time_ms": 6.0 },
    { "ms_id": "order-management", "cpu_demand": 1.0, "memory_mb": 512, "processing_time_ms": 10.0 },
    { "ms_id": "inventory", "cpu_demand": 1.0, "memory_mb": 512, "processing_time_ms": 8.0 },
    { "ms_id": "payment-processing", "cpu_demand": 1.5, "memory_mb": 1024, "processing_time_ms": 15.0 },
    { "ms_id": "fraud-detection", "cpu_demand": 2.0, "memory_mb": 2048, "processing_time_ms": 20.0 },
    { "ms_id": "notification", "cpu_demand": 0.5, "memory_mb": 256, "processing_time_ms": 5.0 }
  ],
  "dependencies": [
    { "edge_id": "e1", "source_ms": "api-gateway", "target_ms": "authentication", "traffic_rate_mbps": 12.0 },
    { "edge_id": "e2", "source_ms": "api-gateway", "target_ms": "order-management", "traffic_rate_mbps": 20.0 },
    { "edge_id": "e3", "source_ms": "order-management", "target_ms": "inventory", "traffic_rate_mbps": 15.0 },
    { "edge_id": "e4", "source_ms": "inventory", "target_ms": "payment-processing", "traffic_rate_mbps": 15.0 },
    { "edge_id": "e5", "source_ms": "payment-processing", "target_ms": "fraud-detection", "traffic_rate_mbps": 10.0 },
    { "edge_id": "e6", "source_ms": "payment-processing", "target_ms": "notification", "traffic_rate_mbps": 5.0 }
  ]
}
```

---

## B. Microservice Chain (SFC) Specification (`Input / Derived from DAG`)

```json
{
  "chain_id": "chain-checkout-payment",
  "app_id": "ecommerce-checkout-01",
  "ordered_microservices": [
    "api-gateway",
    "order-management",
    "inventory",
    "payment-processing",
    "fraud-detection"
  ],
  "chain_slo_ms": 120.0
}
```

---

## C. Kubernetes Edge Infrastructure Specification (`Input`)

```json
{
  "cluster_id": "k8s-edge-cluster-01",
  "worker_nodes": [
    {
      "node_id": "edge-node-01",
      "cpu_capacity": 8.0,
      "memory_capacity_mb": 16384,
      "cpu_available": 6.5,
      "memory_available_mb": 12288
    },
    {
      "node_id": "edge-node-02",
      "cpu_capacity": 16.0,
      "memory_capacity_mb": 32768,
      "cpu_available": 14.0,
      "memory_available_mb": 28672
    }
  ],
  "network_links": [
    {
      "link_id": "link-n1-n2",
      "source_node": "edge-node-01",
      "target_node": "edge-node-02",
      "base_latency_ms": 12.0,
      "bandwidth_capacity_mbps": 500.0,
      "available_bandwidth_mbps": 380.0
    }
  ]
}
```

---

## D. Telemetry Specification (`Input / Observed`)

```json
{
  "timestamp": "2026-12-09T23:50:00Z",
  "source": "simpy-edge-probe",
  "link_metrics": [
    {
      "link_id": "link-n1-n2",
      "rtt_ms": 26.4,
      "available_bandwidth_mbps": 350.0,
      "packet_loss_rate": 0.001,
      "congestion_indicator": 0.30
    }
  ],
  "node_metrics": [
    { "node_id": "edge-node-01", "cpu_utilization": 0.19, "memory_utilization": 0.25 }
  ]
}
```

---

## E. Prediction Output Specification (`Calculated / Predicted`)

```json
{
  "prediction_timestamp": "2026-12-09T23:50:00Z",
  "forecast_horizon_s": 30,
  "fallback_used": false,
  "link_forecasts": [
    {
      "link_id": "link-n1-n2",
      "predicted_latency_ms": 15.8,
      "predicted_available_bandwidth_mbps": 310.0,
      "predicted_congestion": 0.38
    }
  ]
}
```

---

## F. Scheduler Output Specification (`Calculated / Decision`)

```json
{
  "app_id": "ecommerce-checkout-01",
  "admission_decision": "ADMITTED",
  "slo_feasible": true,
  "rejection_reason": null,
  "pod_placements": {
    "api-gateway": "edge-node-01",
    "authentication": "edge-node-01",
    "order-management": "edge-node-01",
    "inventory": "edge-node-02",
    "payment-processing": "edge-node-02",
    "fraud-detection": "edge-node-02",
    "notification": "edge-node-01"
  },
  "bandwidth_allocations": [
    { "edge_id": "e3", "link_id": "link-n1-n2", "allocated_mbps": 15.0 }
  ],
  "migration_plan": {
    "migrations_required": false,
    "actions": []
  }
}
```
