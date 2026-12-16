# Core Data Models (Phase 6.1)

Implemented with **Pydantic v2** (`BaseModel`) for strict runtime validation:
- `src/application_model/models.py`: `ResourceDemand`, `Microservice`, `DependencyEdge`, `SLOSpecification`, `Workflow`, `ApplicationDAG`.
- `src/infrastructure/models.py`: `EdgeNode`, `NetworkLink` (exposing `used_bandwidth_mbps`, `available_bandwidth_mbps`, `utilization` $\rho_l$), `NetworkTelemetry`, `PlacementVersion`, `Placement`, `InfrastructureSnapshot`.
