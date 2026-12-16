# Migration Execution Workflow (Phase 4.3)

**Assumption:** Stateless-migratable pods (`ASM-01`).

1. **Detect Beneficial Opportunity:** Dynamic rescheduling trigger identifies candidate improvement.
2. **Generate Candidate Destination:** Scheduler proposes target node $v \neq u$ for pod $i$.
3. **Verify Destination Resources:** Confirm $A_v^{\text{cpu}} \ge d_i^{\text{cpu}}$ and $A_v^{\text{mem}} \ge d_i^{\text{mem}}$.
4. **Verify Make-Before-Break Headroom:** Reserve temporary target resources *before* terminating source pod $u$ so active requests continue uninterrupted.
5. **Verify Migration Bandwidth:** Confirm $B_l^{\text{used}} + b_i^{\text{mig}} \le \tilde{B}_l^{\text{avail}}$ along $P(u,v)$.
6. **Estimate Migration Overhead:** Compute $c_i^{\text{mig}}$ and duration $\tau_i^{\text{mig}}$.
7. **Compare Benefit vs. Cost + Hysteresis:** Check $\Delta L > \sum_i c_i^{\text{mig}} m_i(t) + \Delta_{\text{hyst}}$.
8. **Approve or Abort:** If false, abort (`m_i(t)=0`) and preserve $x^{\text{prev}}$.
9. **Execute Migration in SimPy:** Instantiate pod on $v$ over $\tau_i^{\text{mig}}$.
10. **Verify Destination Readiness:** Confirm pod on $v$ is active.
11. **Switch Service Placement:** Route new requests to $v$; drain in-flight requests on $u$.
12. **Update System State:** Release resources on $u$; commit $x_{i,v}(t)$.
13. **Rollback on Failure:** If readiness or headroom fails, terminate $v$, retain $u$, and emit `rolled_back=true`.
14. **Record Migration Metrics:** Log `Microservice Migration Overhead`, `Placement Stability`, and `Unnecessary Rescheduling Rate`.
