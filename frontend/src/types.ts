export interface SystemStatus {
  sim_state: "RUNNING" | "PAUSED" | "STOPPED";
  simulation_time_s: number;
  wall_clock_time_s: number;
  placement_version: number;
  selected_scheduler: string;
  arrival_rate_rps: number;
  active_node_count: number;
  total_node_count: number;
  active_microservice_count: number;
  last_outcome: string;
}

export interface NodeStatus {
  node_id: string;
  cpu_capacity_vcpu: number;
  cpu_used_vcpu: number;
  memory_capacity_mb: number;
  memory_used_mb: number;
  speed_factor: number;
  available: boolean;
  hosted_microservices: string[];
}

export interface LinkStatus {
  link_id: string;
  source_node: string;
  target_node: string;
  capacity_mbps: number;
  used_bandwidth_mbps: number;
  available_bandwidth_mbps: number;
  utilization: number;
  queueing_delay_ms: number;
  base_latency_ms: number;
  available: boolean;
}

export interface MicroservicePlacementInfo {
  ms_id: string;
  name: string;
  assigned_node: string | null;
  cpu_demand_vcpu: number;
  memory_demand_mb: number;
  stateless: boolean;
  dependencies: string[];
  is_async_detached: boolean;
}

export interface WorkflowSLOStatus {
  workflow_id: string;
  name: string;
  slo_threshold_ms: number;
  current_latency_ms: number | null;
  p50_latency_ms: number | null;
  p95_latency_ms: number | null;
  sample_count: number;
  compliant: boolean | null;
}

export interface LinkForecastInfo {
  link_id: string;
  observed_latency_ms: number;
  forecast_latency_ms: number | null;
  observed_available_bandwidth_mbps: number;
  forecast_available_bandwidth_mbps: number | null;
  utilization: number;
  queueing_delay_ms: number;
  latency_model_selected: string;
  bandwidth_model_selected: string;
  forecast_horizon_s: number;
  forecast_timestamp_s: number | null;
  status: string;
}

export interface DashboardSnapshot {
  status: SystemStatus;
  infrastructure: {
    simulation_time_s: number;
    placement_version: number;
    nodes: NodeStatus[];
    links: LinkStatus[];
  };
  application: {
    placement_version: number;
    microservices: MicroservicePlacementInfo[];
    edges: { source: string; target: string; comm_mode: string }[];
    workflows: WorkflowSLOStatus[];
  };
  forecasts: {
    simulation_time_s: number;
    links: LinkForecastInfo[];
  };
  events: Array<{
    request_id: string;
    trigger: string;
    trigger_reason: string;
    scheduler_used: string;
    pre_repair_feasible: boolean;
    repair_status: string;
    repair_distance: number;
    final_feasible: boolean;
    predicted_latency_ms: number;
    candidate_gen_time_ms: number;
    solver_time_ms: number;
    version_before: number;
    version_after: number;
    rejection_or_fallback_reason: string;
    migration?: {
      success: boolean;
      rolled_back: boolean;
      moved_microservices: string[];
      migration_duration_ms: number;
      outcome: string;
    } | null;
  }>;
  performance: Array<{
    simulation_time_s: number;
    mean_cpu_utilization: number;
    mean_mem_utilization: number;
    mean_link_utilization: number;
  }>;
}
