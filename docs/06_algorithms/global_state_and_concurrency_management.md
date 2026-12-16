# Global State and Concurrency Management (Phase 5.6)

- **Recommended Concurrency Model:** **Serialized Orchestration Queue + Optimistic Version Checks (`state_version`)** over immutable `InfrastructureState` snapshots.
- **Handling Concurrent Arrivals & Rescheduling:** Requests enter a serialized scheduling queue; each cycle reads an immutable snapshot tagged with `state_version` and `telemetry_ts`.
- **Stale Candidate Revalidation:** Before commit, the Orchestrator verifies `current_state_version == candidate.state_version`. If a node failure or concurrent commit incremented `state_version`, the candidate is **revalidated** against the latest state (or aborted/re-scheduled), preventing conflicting transactions.
