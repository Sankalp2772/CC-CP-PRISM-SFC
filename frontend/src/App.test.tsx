import { render, screen, fireEvent } from "@testing-library/react";
import { describe, it, expect, beforeEach, vi } from "vitest";
import App from "./App";
import { DashboardSnapshot } from "./types";

const mockSnapshot: DashboardSnapshot = {
  status: {
    sim_state: "RUNNING",
    simulation_time_s: 10.0,
    wall_clock_time_s: 1.2,
    placement_version: 1,
    selected_scheduler: "B4",
    arrival_rate_rps: 25.0,
    active_node_count: 5,
    total_node_count: 5,
    active_microservice_count: 9,
    last_outcome: "COMMITTED",
  },
  infrastructure: {
    simulation_time_s: 10.0,
    placement_version: 1,
    nodes: [
      {
        node_id: "edge-node-01",
        cpu_capacity_vcpu: 4,
        cpu_used_vcpu: 0.5,
        memory_capacity_mb: 8192,
        memory_used_mb: 256,
        speed_factor: 1.0,
        available: true,
        hosted_microservices: ["notification"],
      },
    ],
    links: [
      {
        link_id: "link-1-2",
        source_node: "edge-node-01",
        target_node: "edge-node-02",
        capacity_mbps: 500,
        used_bandwidth_mbps: 0,
        available_bandwidth_mbps: 500,
        utilization: 0,
        queueing_delay_ms: 0,
        base_latency_ms: 4,
        available: true,
      },
    ],
  },
  application: {
    placement_version: 1,
    microservices: [
      {
        ms_id: "notification",
        name: "Notification",
        assigned_node: "edge-node-01",
        cpu_demand_vcpu: 0.25,
        memory_demand_mb: 128,
        stateless: true,
        dependencies: [],
        is_async_detached: true,
      },
    ],
    edges: [],
    workflows: [
      {
        workflow_id: "wf-browsing",
        name: "Product Browsing",
        slo_threshold_ms: 80,
        current_latency_ms: 12.5,
        p50_latency_ms: 12.5,
        p95_latency_ms: null,
        sample_count: 1,
        compliant: true,
      },
    ],
  },
  forecasts: {
    simulation_time_s: 10.0,
    links: [
      {
        link_id: "link-1-2",
        observed_latency_ms: 4.0,
        forecast_latency_ms: null,
        observed_available_bandwidth_mbps: 500,
        forecast_available_bandwidth_mbps: null,
        utilization: 0,
        queueing_delay_ms: 0,
        latency_model_selected: "persistence_fallback",
        bandwidth_model_selected: "persistence_fallback",
        forecast_horizon_s: 5,
        forecast_timestamp_s: 10,
        status: "TELEMETRY_ONLY",
      },
    ],
  },
  events: [],
  performance: [],
};

describe("PRISM-SFC Dashboard", () => {
  beforeEach(() => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue({
        ok: true,
        json: async () => mockSnapshot,
      })
    );
  });

  it("renders SFC chains, topology, DAG, forecasting, and SLOs", async () => {
    render(<App />);
    expect(await screen.findByText(/5 \/ 5/)).toBeInTheDocument();
    expect(screen.getByText("COMPLIANT")).toBeInTheDocument();

    fireEvent.click(screen.getByText("Edge Topology"));
    expect(screen.getByText("edge-node-01")).toBeInTheDocument();

    fireEvent.click(screen.getByText("DAG & Pods"));
    expect(screen.getByText(/Detached Async/i)).toBeInTheDocument();

    fireEvent.click(screen.getByText("Forecasting"));
    expect(screen.getByText("persistence_fallback")).toBeInTheDocument();
  });
});
