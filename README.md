<div align="center">

# PRISM-SFC

### *Predictive and SLO-Constrained SFC Orchestration of DAG-Based Microservice Chains Across Kubernetes Edge Worker Nodes*

[![Status](https://img.shields.io/badge/Status-Phase%207%20Complete-2e5bff?style=for-the-badge)]()
[![Python](https://img.shields.io/badge/Python-3.14-3776ab?style=for-the-badge&logo=python&logoColor=white)]()
[![Tests](https://img.shields.io/badge/Pytest-66%20Passed-16a34a?style=for-the-badge)]()
[![Frontend](https://img.shields.io/badge/React%20%2B%20Vite-Built-61dafb?style=for-the-badge&logo=react&logoColor=black)]()

</div>

---

## 1. What is PRISM-SFC? (Plain-English Guide)

Imagine you are shopping online on an **E-commerce app**. When you click **"Buy Now"**, your request does not go to just one program—it travels through a **chain of small, specialized programs (microservices)**, such as:

> **API Gateway** $\rightarrow$ **Authentication** $\rightarrow$ **Order Management** $\rightarrow$ **Payment Processing** $\rightarrow$ **Fraud Detection**

In modern cloud-edge systems (like **Kubernetes**), each of these microservices runs inside its own isolated container (**Pod**), and those Pods are spread across **different edge servers (worker nodes)** that have different CPU speeds, memory sizes, and network cables connecting them.

**The Problem:**  
Standard schedulers only check *"Does this server have enough CPU and RAM?"* They ignore **network delay** and **bandwidth congestion** between servers. If `Order Management` is placed on a server in one city and `Payment Processing` on a slow, congested server in another, the **entire chain** becomes too slow and breaks its **Service Level Objective (SLO)** (e.g., completing payment in under `140 ms`).

**What PRISM-SFC Does:**  
PRISM-SFC is an intelligent orchestrator that:
1. **Forms ordered microservice chains (SFCs)** from the application's dependency graph (DAG).
2. **Forecasts network conditions** (latency and available bandwidth).
3. **Places & reschedules Pods** across heterogeneous edge nodes using heuristics (`B1`–`B5`) and Reinforcement Learning (`MAPPO`, `CentralizedPPO`).
4. **Guarantees safety** using **OR-Tools CP-SAT** mathematical validation and bounded repair so **no invalid or SLO-violating placement is ever committed**.

---

## 2. How the E-Commerce Microservice Chains (SFCs) Work

PRISM-SFC models **9 microservices** connected as a Directed Acyclic Graph (DAG), forming **3 synchronous ordered chains** plus **1 detached asynchronous service** (`notification`):

```mermaid
flowchart LR
    GW["API Gateway<br/>(0.5 vCPU)"] --> AUTH["Authentication<br/>(0.5 vCPU)"]
    AUTH --> CAT["Product Catalogue<br/>(1.0 vCPU)"]
    AUTH --> CART["Shopping Cart<br/>(0.5 vCPU)"]
    CART --> ORD["Order Management<br/>(1.0 vCPU)"]
    ORD --> INV["Inventory<br/>(1.0 vCPU)"]
    ORD --> PAY["Payment Processing<br/>(1.0 vCPU)"]
    PAY --> FRAUD["Fraud Detection<br/>(1.0 vCPU)"]
    PAY -. "Async (Excluded from Sync SLO)" .-> NOTIF["Notification<br/>(0.25 vCPU)"]
```

<details>
<summary><strong>Click to view the 3 Synchronous Workflows &amp; SLO Thresholds</strong></summary>

| Workflow (SFC) | Ordered Microservice Chain | SLO Threshold |
| :--- | :--- | :---: |
| **Product Browsing** | `api-gateway` $\rightarrow$ `authentication` $\rightarrow$ `product-catalogue` | **80 ms** |
| **Order Placement** | `api-gateway` $\rightarrow$ `authentication` $\rightarrow$ `shopping-cart` $\rightarrow$ `order-management` $\rightarrow$ `inventory` | **120 ms** |
| **Payment Processing** | `api-gateway` $\rightarrow$ `authentication` $\rightarrow$ `order-management` $\rightarrow$ `payment-processing` $\rightarrow$ `fraud-detection` | **140 ms** |

</details>

---

## 3. System Architecture (7 Modular Layers)

```mermaid
flowchart TB
    L1["1. Application & Workload Layer (src/application_model/)<br/>9-Microservice DAG, 3 Sync SFCs, Detached Async notification"]
    L2["2. Infrastructure & SimPy Simulation (src/infrastructure/, simulation/)<br/>5 Heterogeneous Edge Nodes (4-16 vCPU), 5 Capacitated Links (200-1000 Mbps)"]
    L3["3. Network Forecasting (src/forecasting/)<br/>Causal Lag/Rolling Features -> XGBoost & Persistence Selection"]
    L4["4. Intelligent Schedulers (src/schedulers/, src/rl/)<br/>B1-B5 Heuristics, 9-Agent CTDE MAPPO, Centralized PPO"]
    L5["5. Global Feasibility & CP-SAT Repair (src/feasibility/)<br/>Node CPU/Mem, B_existing+B_cand<=B_cap, Chain SLO, Min-Hamming Repair"]
    L6["6. Integrated Orchestration (src/orchestration/)<br/>IntegratedOrchestrator, Cooldown/No-Op Control, Transactional Rollback"]
    L7["7. Monitoring & Kubernetes Adapter (src/api/, frontend/, src/kubernetes_adapter/)<br/>FastAPI + WebSocket + React Dashboard + Opt-In K8s nodeSelector Patching"]

    L1 --> L6
    L2 --> L3 --> L4 --> L5 --> L6 --> L7
```

---

## 4. Algorithms & Technologies Explained

<details>
<summary><strong>Click to explore the Schedulers, AI Models, and Feasibility Gate</strong></summary>

- **Heuristic Baselines (`src/schedulers/heuristics.py`):**
  - `B1_FirstFit`: Places each microservice on the first eligible node.
  - `B2_BestFit`: Packs microservices to minimize residual CPU/memory fragmentation.
  - `B3_NetworkAwareGreedy`: Minimizes inter-node communication latency.
  - `B4_ChainAwareGreedy`: Optimizes **complete-chain weighted latency** across all 3 workflows.
  - `B5_PredictiveNetworkAware`: `B4` enhanced with validation-selected network forecasts.
- **Reinforcement Learning (`src/rl/`):**
  - **9-Agent CTDE `MAPPO`:** Parameter-shared Actor (with microservice ID embeddings) + Centralized Critic $V(s_{\text{global}})$ + repair-aware policy-gradient masking (`pg_mask`).
  - **`CentralizedPPO`:** Single centralized policy outputting $9 \times 5$ masked categorical distributions.
- **External Safety Gate (`src/feasibility/`):**
  - **OR-Tools CP-SAT:** Validates every candidate placement and, if infeasible, finds the closest valid placement (minimum Hamming distance) and independently revalidates it before commit.

</details>

---

## 5. Key Experimental Results

All experiments are reproducible under `experiments/phase_6_10/` and `experiments/phase_7_extended_rl/`.

### 200-Episode Extended RL vs. `B4` Baseline (`eval_seed=1042`, 10 episodes)
| Method | Pre-Repair Feasibility | Mean Latency (ms) | Mean Episode Reward | Candidate Gen Time (ms) |
| :--- | :---: | :---: | :---: | :---: |
| **`B4_ChainAware`** | **100%** | **17.96** | **6.8108** | 4.08 |
| **`MAPPO_det` (200 ep)** | **100%** | **17.96** | 6.7354 | **1.26** *(3.2× faster)* |
| **`CentralizedPPO_det` (200 ep)** | **100%** | 43.89 | 5.5339 | 1.21 |

---

## 6. Quick Start (Run Everything Locally)

### Option A: One-Click Windows Launcher
Double-click **`start_prism_sfc.bat`** in the project root. It automatically starts:
- FastAPI Backend on `http://127.0.0.1:8001` (Swagger docs at `/docs`)
- React Dashboard on `http://localhost:5173`
- Opens both in your browser.

### Option B: Manual Commands
```powershell
# 1. Run full Python test suite (66 tests)
.\.venv\Scripts\python.exe -m pytest -v

# 2. Run frontend tests & production build
cd frontend && npm test && npm run build

# 3. Start Backend & Frontend manually
.\.venv\Scripts\python.exe -m uvicorn src.api.app:app --host 127.0.0.1 --port 8001
cd frontend && npm run dev
```

### Option C: Optional Live Kubernetes (KIND) Validation
Simulation mode is the **default** (`configs/kubernetes_adapter.yaml`). Once Docker Desktop / KIND is running, you can test the opt-in `KubernetesAdapter` safely in `prism-sfc-test`:
```powershell
.\.venv\Scripts\python.exe -m scripts.validate_live_kind_cluster
```

---

## 7. Documentation & Deliverables

- **Final Research Report:** [PRISM_SFC_Final_Research_Report.md](docs/final/PRISM_SFC_Final_Research_Report.md)
- **Formatted Reports:** [HTML Report (Aptos)](docs/final/PRISM_SFC_Project_Report.html) | [Word Report (.docx)](docs/final/PRISM_SFC_Project_Report.docx) | [Presentation (.pptx)](docs/final/PRISM_SFC_Presentation_v2.pptx)
- **Architecture Diagram:** [PNG Diagram](architecture/diagrams/prism_sfc_architecture.png) | [Mermaid Source](architecture/diagrams/prism_sfc_detailed_architecture.md)
- **Guides:** [Architecture](docs/final/architecture.md) | [Implementation](docs/final/implementation_guide.md) | [Reproducibility](docs/final/reproducibility_guide.md) | [Limitations](docs/final/limitations_and_future_work.md)
