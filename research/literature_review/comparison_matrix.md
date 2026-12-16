# PRISM-SFC Comparative Research Matrix (Revised)

This matrix compares the **29 verified studies** from [literature_review.md](file:///d:/CC%20Course%20Project/PRISM-SFC/research/literature_review/literature_review.md) against the revised **PRISM-SFC** dimensions: **network-aware formation, placement, and optimization of application microservice chains across Kubernetes edge worker nodes**.

### Legend
- **Domain Type:** `App MS` (Application Microservices), `NFV SFC` (Traditional NFV Middlebox Chains), `General` (Foundational RL/Workflow).
- **Yes / Partial / No / Unclear:** Strictly supported by verified paper summaries.

---

| Paper (Year) | Domain Type | DAG App Model | App Microservice Chain | Edge Node Placement | K8s Impl. | Network Forecast | BW / Congestion | E2E Chain Latency / SLO | Cooperative MARL | Migration Cost | Exp. Valid. |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Decima** (Mao et al., 2019) | General | Yes | No | No | No | No | No | Partial | No | No | Yes |
| **Chen et al.** (2021) | App MS | Partial | Partial | Yes | No | No | No | Partial | No | No | Yes |
| **Lv et al.** (2024) | App MS | Yes | Partial | Yes | No | No | Partial | Partial | No | No | Yes |
| **ChainsFormer** (Song et al., 2023) | App MS | Yes | Yes | No | Yes | No | No | Yes | No | No | Yes |
| **NetMARKS** (Wojciechowski et al., 2021) | App MS | Partial | Partial | Yes | Yes | No | Partial | Partial | No | No | Yes |
| **Marchese & Tomarchio** (2022a) | App MS | Yes | Partial | Yes | Yes | No | No | Partial | No | Partial | Yes |
| **Marchese & Tomarchio** (2022b) | App MS | Partial | Partial | Yes | Yes | No | No | Partial | No | Partial | Yes |
| **Diktyo** (Santos et al., 2023) | App MS | Yes | Partial | Yes | Yes | No | Partial | Partial | No | No | Yes |
| **Centofanti et al.** (2023) | App MS | Partial | No | Yes | Yes | No | No | Yes | No | Partial | Yes |
| **Ding et al.** (2023) | App MS | Partial | No | Yes | Yes | No | No | Partial | No | No | Yes |
| **mck8s** (Tamiru et al., 2021) | App MS | No | No | Partial | Yes | No | No | No | No | No | Yes |
| **Santos et al.** (2024) | App MS | Unclear | No | Partial | Yes | No | No | Partial | No | No | Yes |
| **HephaestusForge** (Santos et al., 2025) | App MS | Unclear | No | Partial | Yes | No | No | Partial | No | No | Yes |
| **CosmoSpan** (Bregar & Jurič, 2026) | App MS | Unclear | No | Yes | Yes | No | Partial | Partial | No | Partial | Yes |
| **Tartari et al.** (2026) | App MS | No | No | Partial | Yes | No | No | No | No | No | Yes |
| **Agentic-Kube** (Hamzeh, 2026, Preprint) | App MS | Partial | No | Yes | Yes | No | No | Partial | Yes | No | Yes |
| **FIRM** (Qiu et al., 2020) | App MS | Yes | Yes | No | Yes | No | No | Yes | No | No | Yes |
| **Sinan** (Zhang et al., 2021) | App MS | Yes | Partial | No | Partial | No | No | Yes | No | No | Yes |
| **Zhang et al.** (2023) | App MS | Yes | Partial | Yes | No | No | Partial | Partial | No | Yes | Yes |
| **Liu et al.** (2021) | NFV SFC | No | No | No | No | No | Yes | Yes | No | No | Yes |
| **He et al.** (2023) | NFV SFC | No | No | No | No | No | Yes | Partial | No | No | Yes |
| **Tran et al.** (2024) | NFV SFC | No | No | No | No | No | Yes | Yes | No | No | Yes |
| **Vishesh et al.** (2024) | NFV SFC | No | No | Partial | Yes | Partial | Yes | Partial | No | No | Yes |
| **Zhu et al.** (2022) | NFV SFC | No | No | No | No | No | Yes | Partial | Yes | No | Yes |
| **SORA-MAPPO** (Zhao et al., 2026) | NFV SFC | No | No | Partial | No | No | Partial | Yes | Yes | No | Yes |
| **W2HP** (Zhang et al., 2026) | NFV SFC | No | No | No | No | No | Yes | Partial | Yes | No | Yes |
| **Addad et al.** (2022) | NFV SFC | No | No | Partial | Partial | No | Yes | Yes | No | Yes | Yes |
| **Afrasiabi et al.** (2024) | NFV SFC | No | No | No | No | No | Yes | Yes | No | Yes | Yes |
| **MAPPO** (Yu et al., 2022) | General | No | No | No | No | No | No | No | Yes | No | Yes |
