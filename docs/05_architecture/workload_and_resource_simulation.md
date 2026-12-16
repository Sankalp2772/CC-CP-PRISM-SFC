# Workload and Resource Simulation (Phase 4.4)

**Note:** Configurable workload parameters are strictly separated from measured system outputs; numerical values remain symbolic/illustrative until Phase 5/6 experimental design.

## 1. Configurable Workload Inputs
- **Arrival Distributions & Time-Varying Rates:** $\lambda(t)$ (e.g., Poisson/diurnal curves) and workflow selection probabilities $p_w(t)$.
- **Workload Bursts:** Configurable burst multipliers and durations (e.g., flash-sale spikes).

## 2. Simulated Resource & Output Dynamics
- **CPU & Memory Allocation:** Pod memory $d_i^{\text{mem}}$ is reserved upon placement; CPU consumption scales with active invocation rate $\lambda_i(t)$ (`concurrent_workload_and_resource_validation.md`).
- **Queue Lengths & Network Traffic:** Pod queue lengths $q_i(t)$ and link traffic $B_l^{\text{used}}(t)$ emerge dynamically from concurrent `RequestContext` execution.
