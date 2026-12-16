# PRISM-SFC Research Gap Analysis (Revised)

This analysis evaluates the **29 verified studies** in [comparison_matrix.md](file:///d:/CC%20Course%20Project/PRISM-SFC/research/literature_review/comparison_matrix.md) against PRISM-SFC's revised focus: **network-aware formation, placement, and optimization of ordered application microservice chains across heterogeneous Kubernetes edge worker nodes**.

---

## 1. Key Findings from the Literature Comparison

1. **Kubernetes Network-Aware & Edge Scheduling (`NetMARKS`, `Marchese & Tomarchio`, `Diktyo`, `Centofanti et al.`, `CosmoSpan`):**
   - These works place individual microservice pods across Kubernetes nodes using reactive network metrics or heuristic scoring, reducing response latency over default `kube-scheduler`.
   - *Limitation:* They do not jointly optimize **ordered microservice chains** derived from an application DAG under **proactive network condition forecasting** and **migration-cost-aware RL**.
2. **Microservice Chain & Critical-Path SLO Works (`ChainsFormer`, `FIRM`, `Sinan`):**
   - These works identify critical microservice chains/paths in Kubernetes to meet tail-latency SLOs.
   - *Limitation:* They focus on **vertical/horizontal resource scaling** rather than **network-aware pod placement across heterogeneous edge worker nodes** and inter-node link bandwidth/congestion.
3. **Cooperative MARL & Edge Microservice Placement (`Agentic-Kube` [Preprint], `Lv et al. 2024`, `Chen et al. 2021`):**
   - Demonstrate GNN/RL and QMIX for microservice placement.
   - *Limitation:* `Agentic-Kube` (preprint) targets multi-objective single-cluster pod placement without end-to-end microservice-chain latency, network forecasting, or migration cost; `Lv et al.` and `Chen et al.` are single-agent DRL without Kubernetes or network forecasting.
4. **NFV / Middlebox SFC Works (`Liu et al.`, `He et al.`, `Tran et al.`, `Zhu et al.`, `SORA-MAPPO`, `W2HP`, `Addad et al.`, `Afrasiabi et al.`):**
   - Solve VNF placement and routing (including via MAPPO and migration-aware ILP/RL), but **do not** automatically apply to application microservice DAGs, Kubernetes pod/node constraints, or E-commerce request workflows.

---

## 2. Identified Research Gap

The literature reviewed did not identify a study that demonstrates the complete integration of:
1. **Application DAG & Ordered Microservice-Chain Formation** (extracting and optimizing complete request chains rather than isolated pods),
2. **Network-Aware Placement Across Heterogeneous Kubernetes Edge Worker Nodes** (accounting for node CPU/memory and inter-node latency, bandwidth, and congestion),
3. **Short-Horizon Network Condition Forecasting** (predicting inter-node latency and available bandwidth to inform proactive placement),
4. **End-to-End Chain Latency & Application SLO Enforcement** (with deterministic feasibility validation), and
5. **Migration-Aware Rescheduling** (avoiding unnecessary migrations and bounding migration overhead).

---

## 3. Epistemic Distinction

- **Verified Findings from Reviewed Papers:** Network-aware Kubernetes scheduling (`Diktyo`, `CosmoSpan`), critical-path SLO scaling (`FIRM`, `ChainsFormer`), and ML telemetry prediction (`Tartari et al.`) are individually effective in their respective scopes.
- **Gaps Identified:** Existing Kubernetes edge schedulers lack proactive network forecasting and complete-chain SLO/migration optimization; existing chain-aware SLO works (`FIRM`, `ChainsFormer`) scale resources rather than placing pods across network-constrained edge nodes.
- **Proposed Research Contribution:** An integrated, feasibility-validated, predictive orchestration model for **application microservice chains** across Kubernetes edge worker nodes, evaluated in a reproducible simulation benchmark.
- **Claims Requiring Further Investigation:** Quantifying the exact latency, SLO violation, and migration-stability gains of complete-chain predictive placement over chain-blind and reactive baselines.
