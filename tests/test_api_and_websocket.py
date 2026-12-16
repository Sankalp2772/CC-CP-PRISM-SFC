from __future__ import annotations

from fastapi.testclient import TestClient

from src.api.app import app, controller


def test_health_and_status_endpoints() -> None:
    controller.reset()
    client = TestClient(app)
    r_h = client.get("/health")
    assert r_h.status_code == 200
    assert r_h.json() == {"status": "ok"}

    r_s = client.get("/api/status")
    assert r_s.status_code == 200
    data = r_s.json()
    assert data["sim_state"] == "STOPPED"
    assert data["total_node_count"] == 5
    assert data["selected_scheduler"] == "B4"


def test_e2e_simulation_controls_and_orchestration() -> None:
    controller.reset()
    client = TestClient(app)

    assert client.post("/api/control/start").json()["sim_state"] == "RUNNING"
    assert client.post("/api/control/pause").json()["sim_state"] == "PAUSED"
    assert client.post("/api/control/resume").json()["sim_state"] == "RUNNING"

    r_sched = client.post("/api/control/scheduler", json={"scheduler_name": "B5"})
    assert r_sched.status_code == 200
    assert r_sched.json()["selected_scheduler"] == "B5"

    r_init = client.post("/api/control/initial-placement")
    assert r_init.status_code == 200
    assert r_init.json()["final_feasible"] is True
    assert r_init.json()["version_after"] == 1

    r_step = client.post("/api/control/step", json={"dt_s": 5.0})
    assert r_step.status_code == 200
    assert r_step.json()["status"]["simulation_time_s"] == 5.0

    r_resched = client.post(
        "/api/control/reschedule",
        json={"trigger": "WORKLOAD_INCREASE", "arrival_rate_rps": 60.0, "force": True},
    )
    assert r_resched.status_code == 200
    assert r_resched.json()["final_feasible"] is True

    assert len(client.get("/api/scheduling/history").json()) >= 2
    assert len(client.get("/api/migrations").json()) >= 2
    assert len(client.get("/api/performance").json()) >= 2


def test_invalid_control_requests_and_fault_injection() -> None:
    controller.reset()
    client = TestClient(app)

    r_bad_sched = client.post("/api/control/scheduler", json={"scheduler_name": "INVALID"})
    assert r_bad_sched.status_code == 422

    r_bad_node = client.post("/api/control/fault/node", json={"entity_id": "non-existent", "available": False})
    assert r_bad_node.status_code == 404

    r_fault = client.post("/api/control/fault/node", json={"entity_id": "edge-node-05", "available": False})
    assert r_fault.status_code == 200
    nodes = {n["node_id"]: n for n in r_fault.json()["nodes"]}
    assert nodes["edge-node-05"]["available"] is False


def test_websocket_telemetry_and_snapshot_recovery() -> None:
    controller.reset()
    client = TestClient(app)
    with client.websocket_connect("/ws/telemetry") as ws:
        msg = ws.receive_json()
        assert "status" in msg
        assert "infrastructure" in msg
        assert "application" in msg
        assert "forecasts" in msg

    snap = client.get("/api/snapshot").json()
    assert snap["status"]["total_node_count"] == 5
