import { useEffect, useState } from "react";
import { DashboardSnapshot } from "./types";

const TABS = [
  "E-Commerce Live Demo",
  "SFC Chains & SLOs",
  "Edge Topology",
  "DAG & Pods",
  "Forecasting",
  "Feasibility & Repair",
  "Migrations",
] as const;

type Tab = (typeof TABS)[number];

const WORKFLOW_CHAINS: Record<string, string[]> = {
  "wf-browsing": ["api-gateway", "authentication", "product-catalogue"],
  "wf-order": ["api-gateway", "authentication", "shopping-cart", "order-management", "inventory"],
  "wf-payment": ["api-gateway", "authentication", "order-management", "payment-processing", "fraud-detection"],
};

export function App() {
  const [snapshot, setSnapshot] = useState<DashboardSnapshot | null>(null);
  const [activeTab, setActiveTab] = useState<Tab>("E-Commerce Live Demo");
  const [activeDemoWf, setActiveDemoWf] = useState<string>("wf-browsing");
  const [cartCount, setCartCount] = useState<number>(1);
  const [wsStatus, setWsStatus] = useState<"CONNECTED" | "DISCONNECTED" | "RECONNECTING">("DISCONNECTED");
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [controlMsg, setControlMsg] = useState<string | null>(null);

  const fetchSnapshot = async () => {
    try {
      const res = await fetch("/api/snapshot");
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data: DashboardSnapshot = await res.json();
      setSnapshot(data);
      setErrorMsg(null);
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : "Failed to fetch snapshot");
    }
  };

  useEffect(() => {
    fetchSnapshot();
    const proto = window.location.protocol === "https:" ? "wss:" : "ws:";
    const wsUrl = `${proto}//${window.location.host}/ws/telemetry`;
    let ws: WebSocket | null = null;
    let timer: number | undefined;

    const connect = () => {
      try {
        ws = new WebSocket(wsUrl);
        ws.onopen = () => setWsStatus("CONNECTED");
        ws.onmessage = (ev) => {
          try {
            setSnapshot(JSON.parse(ev.data));
          } catch {
            // ignore malformed frame
          }
        };
        ws.onclose = () => {
          setWsStatus("RECONNECTING");
          timer = window.setTimeout(connect, 2000);
        };
        ws.onerror = () => setWsStatus("DISCONNECTED");
      } catch {
        setWsStatus("DISCONNECTED");
      }
    };
    connect();
    return () => {
      if (timer) window.clearTimeout(timer);
      ws?.close();
    };
  }, []);

  const postControl = async (path: string, body?: object) => {
    try {
      const res = await fetch(path, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: body ? JSON.stringify(body) : undefined,
      });
      if (!res.ok) throw new Error(`Control failed: HTTP ${res.status}`);
      setControlMsg(`Executed ${path}`);
      await fetchSnapshot();
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : "Control error");
    }
  };

  if (!snapshot) {
    return (
      <div className="container">
        <h1>PRISM-SFC</h1>
        <p data-testid="loading-state">{errorMsg ? `Error: ${errorMsg}` : "Loading simulation snapshot..."}</p>
        <button className="primary" onClick={fetchSnapshot}>Retry Snapshot</button>
      </div>
    );
  }

  const { status, infrastructure, application, forecasts, events } = snapshot;
  const nodeByMs = Object.fromEntries(application.microservices.map((m) => [m.ms_id, m.assigned_node]));

  return (
    <div className="container">
      <header className="header">
        <div className="brand">
          <h1>PRISM-SFC — SFC Orchestration &amp; Edge Placement</h1>
          <div className="badges">
            <span className="badge">{status.sim_state}</span>
            <span className="badge">t = {status.simulation_time_s.toFixed(1)} s</span>
            <span className="badge">v{status.placement_version}</span>
            <span className="badge">Scheduler: {status.selected_scheduler}</span>
            <span className="badge" data-testid="ws-status">WS: {wsStatus}</span>
          </div>
        </div>
        <div className="controls">
          <button className="primary" onClick={() => postControl("/api/control/initial-placement")}>Initial Placement</button>
          <button onClick={() => postControl("/api/control/start")}>Start</button>
          <button onClick={() => postControl("/api/control/pause")}>Pause</button>
          <button onClick={() => postControl("/api/control/resume")}>Resume</button>
          <button onClick={() => postControl("/api/control/step", { dt_s: 5.0 })}>Step +5s</button>
          <select
            aria-label="Select Scheduler"
            value={status.selected_scheduler}
            onChange={(e) => postControl("/api/control/scheduler", { scheduler_name: e.target.value })}
          >
            {["B1", "B2", "B3", "B4", "B5", "MAPPO", "CentralizedPPO"].map((s) => (
              <option key={s} value={s}>{s}</option>
            ))}
          </select>
          <button onClick={() => postControl("/api/control/reschedule", { trigger: "MANUAL_RESCHEDULE", force: true })}>
            Reschedule
          </button>
          <button
            onClick={() => {
              if (window.confirm("Reset simulation state?")) postControl("/api/control/reset");
            }}
          >
            Reset
          </button>
        </div>
      </header>

      {errorMsg && <div className="alert error">{errorMsg}</div>}
      {controlMsg && <div className="alert info">{controlMsg}</div>}

      <section className="hero-grid">
        <div className="stat-card">
          <div className="label">Active Edge Nodes</div>
          <div className="value">{status.active_node_count} / {status.total_node_count}</div>
        </div>
        <div className="stat-card">
          <div className="label">Placed Microservice Pods</div>
          <div className="value">{status.active_microservice_count} / 9</div>
        </div>
        <div className="stat-card">
          <div className="label">Workload Arrival Rate</div>
          <div className="value">{status.arrival_rate_rps.toFixed(1)} rps</div>
        </div>
        <div className="stat-card">
          <div className="label">Last Orchestration</div>
          <div className="value">{status.last_outcome}</div>
        </div>
      </section>

      <nav className="tabs">
        {TABS.map((t) => (
          <button key={t} className={activeTab === t ? "active" : ""} onClick={() => setActiveTab(t)}>
            {t}
          </button>
        ))}
      </nav>

      <main>
        {activeTab === "E-Commerce Live Demo" && (
          <section className="demo-split">
            <div className="sfc-card">
              <div className="sfc-header">
                <strong>ShopPRISM — E-Commerce Storefront</strong>
                <span className="badge">Cart: {cartCount} item(s)</span>
              </div>
              <p style={{ fontSize: 13, color: "var(--text-secondary)", marginTop: 0 }}>
                Click any customer action below to trigger its live microservice chain (SFC) on the PRISM-SFC backend:
              </p>
              <div className="controls" style={{ marginBottom: 14 }}>
                <button
                  className="primary"
                  onClick={async () => {
                    setActiveDemoWf("wf-browsing");
                    if (status.active_microservice_count === 0) await postControl("/api/control/initial-placement");
                    await postControl("/api/control/step", { dt_s: 2.0 });
                  }}
                >
                  1. Browse Products (Browsing SFC)
                </button>
                <button
                  className="primary"
                  onClick={async () => {
                    setCartCount((c) => c + 1);
                    setActiveDemoWf("wf-order");
                    if (status.active_microservice_count === 0) await postControl("/api/control/initial-placement");
                    await postControl("/api/control/step", { dt_s: 2.0 });
                  }}
                >
                  2. Place Order (Order SFC)
                </button>
                <button
                  className="primary"
                  onClick={async () => {
                    setActiveDemoWf("wf-payment");
                    if (status.active_microservice_count === 0) await postControl("/api/control/initial-placement");
                    await postControl("/api/control/step", { dt_s: 2.0 });
                  }}
                >
                  3. Pay Now (Payment SFC)
                </button>
              </div>
              <div className="controls">
                <button
                  onClick={() =>
                    postControl("/api/control/reschedule", {
                      trigger: "WORKLOAD_INCREASE",
                      arrival_rate_rps: 75.0,
                      force: true,
                    })
                  }
                >
                  Simulate Flash Sale (75 rps)
                </button>
                <button
                  onClick={async () => {
                    await postControl("/api/control/fault/node", { entity_id: "edge-node-04", available: false });
                    await postControl("/api/control/reschedule", { trigger: "NODE_FAILURE", force: true });
                  }}
                >
                  Simulate Node-04 Crash &amp; Auto-Recover
                </button>
              </div>
            </div>

            <div className="sfc-card">
              {(() => {
                const wf = application.workflows.find((w) => w.workflow_id === activeDemoWf) ?? application.workflows[0];
                const chain = WORKFLOW_CHAINS[wf?.workflow_id ?? "wf-browsing"] ?? [];
                return (
                  <>
                    <div className="sfc-header">
                      <strong>Backend SFC Trace: {wf?.name}</strong>
                      <span className={`pill ${wf?.compliant === null ? "warn" : wf?.compliant ? "ok" : "err"}`}>
                        {wf?.current_latency_ms !== null && wf?.current_latency_ms !== undefined
                          ? `${wf.current_latency_ms.toFixed(2)} ms / ${wf.slo_threshold_ms} ms SLO`
                          : "Click an action to run"}
                      </span>
                    </div>
                    <div className="sfc-chain">
                      {chain.map((ms, idx) => {
                        const prevNode = idx > 0 ? nodeByMs[chain[idx - 1]] : null;
                        const curNode = nodeByMs[ms];
                        const sameNode = prevNode && curNode && prevNode === curNode;
                        return (
                          <span key={ms} style={{ display: "inline-flex", alignItems: "center", gap: 6 }}>
                            {idx > 0 && (
                              <span className="badge" style={{ fontSize: 11 }}>
                                {sameNode ? "Co-located" : "Net Hop"}
                              </span>
                            )}
                            <div className="pod-chip">
                              <span className="svc">{ms}</span>
                              <span className="node">{curNode ?? "UNPLACED"}</span>
                            </div>
                          </span>
                        );
                      })}
                    </div>
                  </>
                );
              })()}
            </div>
          </section>
        )}

        {activeTab === "SFC Chains & SLOs" && (
          <section>
            {application.workflows.map((wf) => {
              const chain = WORKFLOW_CHAINS[wf.workflow_id] ?? [];
              return (
                <div className="sfc-card" key={wf.workflow_id}>
                  <div className="sfc-header">
                    <div>
                      <strong>{wf.name}</strong> ({wf.workflow_id}) — SLO &le; {wf.slo_threshold_ms.toFixed(0)} ms
                    </div>
                    <div>
                      {wf.current_latency_ms !== null && (
                        <span style={{ marginRight: 10 }}>Current: <strong>{wf.current_latency_ms.toFixed(2)} ms</strong></span>
                      )}
                      <span className={`pill ${wf.compliant === null ? "warn" : wf.compliant ? "ok" : "err"}`}>
                        {wf.compliant === null ? "PENDING" : wf.compliant ? "COMPLIANT" : "VIOLATED"}
                      </span>
                    </div>
                  </div>
                  <div className="sfc-chain">
                    {chain.map((ms, idx) => (
                      <span key={ms} style={{ display: "inline-flex", alignItems: "center", gap: 8 }}>
                        <div className="pod-chip">
                          <span className="svc">{ms}</span>
                          <span className="node">{nodeByMs[ms] ?? "UNPLACED"}</span>
                        </div>
                        {idx < chain.length - 1 && <span className="arrow">&rarr;</span>}
                      </span>
                    ))}
                  </div>
                </div>
              );
            })}
            <div className="sfc-card">
              <div className="sfc-header">
                <strong>Detached Asynchronous Branch (Excluded from Sync SLO)</strong>
                <span className="pill ok">ASYNC</span>
              </div>
              <div className="sfc-chain">
                <div className="pod-chip">
                  <span className="svc">payment-processing</span>
                  <span className="node">{nodeByMs["payment-processing"] ?? "UNPLACED"}</span>
                </div>
                <span className="arrow">-. async .-&gt;</span>
                <div className="pod-chip">
                  <span className="svc">notification</span>
                  <span className="node">{nodeByMs["notification"] ?? "UNPLACED"}</span>
                </div>
              </div>
            </div>
          </section>
        )}

        {activeTab === "Edge Topology" && (
          <section>
            <h2>Heterogeneous Edge Worker Nodes (5)</h2>
            <table>
              <thead><tr><th>Node</th><th>CPU (vCPU)</th><th>Memory (MiB)</th><th>Status</th><th>Hosted Pods</th><th>Fault</th></tr></thead>
              <tbody>
                {infrastructure.nodes.map((n) => (
                  <tr key={n.node_id}>
                    <td><strong>{n.node_id}</strong></td>
                    <td>
                      {n.cpu_used_vcpu.toFixed(2)} / {n.cpu_capacity_vcpu.toFixed(2)}
                      <div className="bar-bg"><div className="bar-fill" style={{ width: `${Math.min(100, (n.cpu_used_vcpu / n.cpu_capacity_vcpu) * 100)}%` }} /></div>
                    </td>
                    <td>
                      {n.memory_used_mb.toFixed(0)} / {n.memory_capacity_mb.toFixed(0)}
                      <div className="bar-bg"><div className="bar-fill" style={{ width: `${Math.min(100, (n.memory_used_mb / n.memory_capacity_mb) * 100)}%` }} /></div>
                    </td>
                    <td><span className={`pill ${n.available ? "ok" : "err"}`}>{n.available ? "HEALTHY" : "FAILED"}</span></td>
                    <td>{n.hosted_microservices.join(", ") || "None"}</td>
                    <td>
                      <button
                        onClick={() => {
                          if (window.confirm(`Toggle ${n.node_id} availability?`)) {
                            postControl("/api/control/fault/node", { entity_id: n.node_id, available: !n.available });
                          }
                        }}
                      >
                        {n.available ? "Fail Node" : "Recover Node"}
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
            <h2>Network Links (5)</h2>
            <table>
              <thead><tr><th>Link</th><th>Endpoints</th><th>Used / Cap (Mbps)</th><th>Avail (Mbps)</th><th>Util</th><th>Q-Delay (ms)</th></tr></thead>
              <tbody>
                {infrastructure.links.map((l) => (
                  <tr key={l.link_id}>
                    <td><strong>{l.link_id}</strong></td>
                    <td>{l.source_node} &harr; {l.target_node}</td>
                    <td>{l.used_bandwidth_mbps.toFixed(1)} / {l.capacity_mbps.toFixed(1)}</td>
                    <td>{l.available_bandwidth_mbps.toFixed(1)}</td>
                    <td>{(l.utilization * 100).toFixed(1)}%</td>
                    <td>{l.queueing_delay_ms.toFixed(2)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </section>
        )}

        {activeTab === "DAG & Pods" && (
          <section>
            <h2>Microservices (9) &amp; DAG Dependencies</h2>
            <table>
              <thead><tr><th>Microservice</th><th>Assigned Node</th><th>CPU / Mem</th><th>Dependencies</th><th>Path Role</th></tr></thead>
              <tbody>
                {application.microservices.map((m) => (
                  <tr key={m.ms_id}>
                    <td><strong>{m.name}</strong> ({m.ms_id})</td>
                    <td>{m.assigned_node ?? "UNPLACED"}</td>
                    <td>{m.cpu_demand_vcpu} vCPU / {m.memory_demand_mb} MiB</td>
                    <td>{m.dependencies.join(", ") || "Leaf"}</td>
                    <td>{m.is_async_detached ? "Detached Async (Excluded from Sync SLO)" : "Synchronous DAG"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </section>
        )}

        {activeTab === "Forecasting" && (
          <section>
            <h2>Network Telemetry &amp; Forecasting</h2>
            <table>
              <thead><tr><th>Link</th><th>Obs Latency (ms)</th><th>Pred Latency (ms)</th><th>Obs Avail BW (Mbps)</th><th>Model</th><th>Status</th></tr></thead>
              <tbody>
                {forecasts.links.map((f) => (
                  <tr key={f.link_id}>
                    <td><strong>{f.link_id}</strong></td>
                    <td>{f.observed_latency_ms.toFixed(2)}</td>
                    <td>{f.forecast_latency_ms !== null ? f.forecast_latency_ms.toFixed(2) : "N/A (Telemetry Only)"}</td>
                    <td>{f.observed_available_bandwidth_mbps.toFixed(1)}</td>
                    <td>{f.latency_model_selected}</td>
                    <td>{f.status}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </section>
        )}

        {activeTab === "Feasibility & Repair" && (
          <section>
            <h2>Scheduler &amp; OR-Tools CP-SAT Feasibility Monitor</h2>
            <table>
              <thead><tr><th>Req ID</th><th>Scheduler</th><th>Pre-Repair Feasible</th><th>CP-SAT Status</th><th>Repair Dist</th><th>Final Feasible</th><th>Solver (ms)</th></tr></thead>
              <tbody>
                {events.map((e) => (
                  <tr key={e.request_id}>
                    <td>{e.request_id}</td>
                    <td>{e.scheduler_used}</td>
                    <td>{String(e.pre_repair_feasible)}</td>
                    <td>{e.repair_status}</td>
                    <td>{e.repair_distance}</td>
                    <td>{String(e.final_feasible)}</td>
                    <td>{e.solver_time_ms.toFixed(2)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </section>
        )}

        {activeTab === "Migrations" && (
          <section>
            <h2>Migration &amp; Event History</h2>
            <table>
              <thead><tr><th>Req ID</th><th>Trigger</th><th>Outcome</th><th>Moved Services</th><th>Duration (ms)</th><th>Version</th></tr></thead>
              <tbody>
                {events.map((e) => (
                  <tr key={e.request_id}>
                    <td>{e.request_id}</td>
                    <td>{e.trigger}</td>
                    <td>{e.migration?.outcome ?? e.repair_status}</td>
                    <td>{e.migration?.moved_microservices.join(", ") || "None"}</td>
                    <td>{e.migration ? e.migration.migration_duration_ms.toFixed(2) : "0.00"}</td>
                    <td>v{e.version_before} &rarr; v{e.version_after}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </section>
        )}
      </main>
    </div>
  );
}

export default App;
