"""FastAPI monitoring & control application for PRISM-SFC."""

from __future__ import annotations

import asyncio
from typing import Dict, List
from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

from src.api.schemas import (
    ApplicationPlacementResponse,
    ControlStepRequest,
    FaultInjectionRequest,
    ForecastResponse,
    InfrastructureResponse,
    RescheduleRequest,
    SchedulerSelectRequest,
    SystemStatusResponse,
)
from src.api.state import SimulationController
from src.kubernetes_adapter.adapter import KubernetesAdapter

app = FastAPI(
    title="PRISM-SFC Monitoring & Orchestration API",
    version="0.6.8",
    description="Simulation-first monitoring backend for PRISM-SFC.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

controller = SimulationController()
k8s_adapter = KubernetesAdapter()


@app.get("/health")
def health() -> Dict[str, str]:
    return {"status": "ok"}


@app.get("/api/status", response_model=SystemStatusResponse)
def get_status() -> SystemStatusResponse:
    return controller.get_status()


@app.get("/api/infrastructure", response_model=InfrastructureResponse)
def get_infrastructure() -> InfrastructureResponse:
    return controller.get_infrastructure()


@app.get("/api/application", response_model=ApplicationPlacementResponse)
def get_application() -> ApplicationPlacementResponse:
    return controller.get_application()


@app.get("/api/forecasts", response_model=ForecastResponse)
def get_forecasts() -> ForecastResponse:
    return controller.get_forecasts()


@app.get("/api/scheduling/history")
def get_scheduling_history() -> List[Dict]:
    return [e.model_dump() for e in controller.orchestrator.events[-50:]]


@app.get("/api/migrations")
def get_migrations() -> List[Dict]:
    return [
        e.migration.model_dump() | {"request_id": e.request_id, "trigger": e.trigger}
        for e in controller.orchestrator.events[-50:]
        if e.migration is not None
    ]


@app.get("/api/performance")
def get_performance() -> List[Dict]:
    return list(controller.perf_history)


@app.get("/api/snapshot")
def get_snapshot() -> Dict:
    return controller.get_snapshot()


@app.post("/api/control/start", response_model=SystemStatusResponse)
def control_start() -> SystemStatusResponse:
    return controller.start()


@app.post("/api/control/pause", response_model=SystemStatusResponse)
def control_pause() -> SystemStatusResponse:
    return controller.pause()


@app.post("/api/control/resume", response_model=SystemStatusResponse)
def control_resume() -> SystemStatusResponse:
    return controller.resume()


@app.post("/api/control/reset", response_model=SystemStatusResponse)
def control_reset() -> SystemStatusResponse:
    return controller.reset()


@app.post("/api/control/step")
def control_step(req: ControlStepRequest) -> Dict:
    return controller.step(req.dt_s)


@app.post("/api/control/scheduler", response_model=SystemStatusResponse)
def control_scheduler(req: SchedulerSelectRequest) -> SystemStatusResponse:
    return controller.select_scheduler(req.scheduler_name)


@app.post("/api/control/initial-placement")
def control_initial_placement() -> Dict:
    return controller.trigger_initial_placement().model_dump()


@app.post("/api/control/reschedule")
def control_reschedule(req: RescheduleRequest) -> Dict:
    return controller.trigger_reschedule(
        trigger=req.trigger,
        arrival_rate_rps=req.arrival_rate_rps,
        force=req.force,
    ).model_dump()


@app.post("/api/control/fault/node", response_model=InfrastructureResponse)
def control_node_fault(req: FaultInjectionRequest) -> InfrastructureResponse:
    try:
        return controller.inject_node_fault(req.entity_id, req.available)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.websocket("/ws/telemetry")
async def websocket_telemetry(ws: WebSocket) -> None:
    await ws.accept()
    try:
        while True:
            await ws.send_json(controller.get_snapshot())
            await asyncio.sleep(1.0)
    except WebSocketDisconnect:
        return


@app.get("/api/k8s/status")
def get_k8s_status() -> Dict:
    return k8s_adapter.status()


@app.get("/api/k8s/telemetry-availability")
def get_k8s_telemetry_availability() -> Dict:
    return k8s_adapter.network_telemetry_status().model_dump()


@app.get("/api/k8s/history")
def get_k8s_history() -> List[Dict]:
    return [r.model_dump() for r in k8s_adapter.history[-50:]]
