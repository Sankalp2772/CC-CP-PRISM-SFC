# PRISM-SFC Systematic Literature Review

**Revised Scope Note (2026-12-09):** Following the pre-Phase 3 research direction revision (`ADR-0004`, `ADR-0005`), PRISM-SFC centers on **network-aware formation, placement, and optimization of ordered application microservice chains across Kubernetes edge worker nodes**. Pure NFV middlebox SFC papers (`Liu et al. 2021`, `He et al. 2023`, `Tran et al. 2024`, `Zhu et al. 2022`, `SORA-MAPPO`, `W2HP`, `Addad et al. 2022`, `Afrasiabi et al. 2024`) are retained strictly as **methodological/algorithmic contrast** and are **not** assumed to transfer directly to application microservice chains.

**Scope:** Peer-reviewed journal and conference literature (primarily 2020–December 2026, plus foundational 2019 work).  
**Verification Standard:** Every included entry has been verified for exact title, authors, publication venue, year, and DOI or official URL. Published works are explicitly distinguished from preprints. Unverified candidate leads encountered during search are segregated in Section 11 (`UNVERIFIED`) and excluded from `references.bib` and research-gap claims.

**Corpus Summary:**
- **Verified Published Papers:** 28 (Journals & Conferences)
- **Verified Preprints:** 1 (`arXiv:2603.12031`)
- **Total Verified Papers Reviewed:** 29
- **Excluded / Unverified Candidate Leads:** 7 (listed in Section 11)

---

## Thematic Organization

1. [Area 1: DAG-Based Workflow and Microservice Scheduling in Distributed Clouds](#area-1-dag-based-workflow-and-microservice-scheduling-in-distributed-clouds)
2. [Area 2: Network-Aware Kubernetes Scheduling](#area-2-network-aware-kubernetes-scheduling)
3. [Area 3: Geo-Distributed and Multi-Cluster Kubernetes Orchestration](#area-3-geo-distributed-and-multi-cluster-kubernetes-orchestration)
4. [Areas 4 & 5: Service Function Chain Orchestration and Joint VNF/CNF Placement & Routing](#areas-4--5-service-function-chain-orchestration-and-joint-vnfcnf-placement--routing)
5. [Area 6: Network Condition and Workload Prediction for Cloud Scheduling](#area-6-network-condition-and-workload-prediction-for-cloud-scheduling)
6. [Areas 7 & 8: Reinforcement Learning and Cooperative MARL for Distributed Orchestration](#areas-7--8-reinforcement-learning-and-cooperative-marl-for-distributed-orchestration)
7. [Area 9: SLO-Aware Placement and Scheduling](#area-9-slo-aware-placement-and-scheduling)
8. [Area 10: Migration-Aware Microservice and Network-Function Orchestration](#area-10-migration-aware-microservice-and-network-function-orchestration)
9. [Excluded / Unverified Candidate References](#excluded--unverified-candidate-references)

---

## Area 1: DAG-Based Workflow and Microservice Scheduling in Distributed Clouds

### Paper 1: Decima
1. **Title:** Learning Scheduling Algorithms for Data Processing Clusters
2. **Authors:** Hongzi Mao, Malte Schwarzkopf, Shaileshh Bojja Venkatakrishnan, Zili Meng, and Mohammad Alizadeh
3. **Year:** 2019
4. **Publication Venue:** *Proceedings of the ACM Special Interest Group on Data Communication (SIGCOMM '19)* `[Peer-Reviewed Published Conference]`
5. **DOI / Official URL:** https://doi.org/10.1145/3341302.3342080
6. **Research Problem:** General-purpose cluster heuristics (FIFO, Fair Sharing) ignore DAG job structure and stage-level resource dependencies, leading to suboptimal job completion times (JCT) in shared data-processing clusters.
7. **Proposed Methodology:** Combines a Graph Neural Network (GNN) to encode arbitrary DAG structures without manual feature engineering with a policy-gradient RL agent that selects stage scheduling priorities and parallelism levels.
8. **Algorithms Used:** Graph Neural Networks (GNN) + Policy-Gradient Reinforcement Learning (REINFORCE with baseline/variance reduction).
9. **Experimental Environment:** Custom cluster simulator trained on workload traces (including Alibaba-derived traces) and prototype integration on a 25-node Apache Spark cluster.
10. **Key Findings:** Reduced average JCT by at least 21% over tuned heuristics and achieved 2x–3.1x improvements under heavy cluster load.
11. **Limitations:** Assumes single-cluster compute environment; incurs GNN inference overhead and suffers from workload drift if DAG distributions shift significantly.
12. **Relevance to PRISM-SFC:** Foundational demonstration of embedding DAG dependency structures for learned cluster scheduling.
13. **What the Paper Does Not Address:** Geo-distributed multi-cluster Kubernetes, Service Function Chains (SFCs), VNF/CNF placement, WAN bandwidth allocation, network forecasting, or migration costs.

### Paper 2: Chen et al. (2021)
1. **Title:** IoT Microservice Deployment in Edge-Cloud Hybrid Environment Using Reinforcement Learning
2. **Authors:** Lulu Chen, Yangchuan Xu, Zhihui Lu, Jie Wu, Keke Gai, Patrick C. K. Hung, and Meikang Qiu
3. **Year:** 2021 (Early Access 2020)
4. **Publication Venue:** *IEEE Internet of Things Journal* `[Peer-Reviewed Published Journal]`
5. **DOI / Official URL:** https://doi.org/10.1109/JIOT.2020.3014970
6. **Research Problem:** Placing interdependent IoT microservice DAGs across heterogeneous edge servers and cloud tiers under dynamic user/IoT request patterns.
7. **Proposed Methodology:** Formulates the Microservice-based Deployment Problem (MSDP) capturing edge resource heterogeneity, IoT mobility, and microservice dependency graphs, solved via a multi-buffer RL agent.
8. **Algorithms Used:** Multiple Buffer Deep Deterministic Policy Gradient (MBDDPG).
9. **Experimental Environment:** Simulation driven by real-world datasets and synthetic workloads compared against Genetic Algorithm (GA) and Random placement.
10. **Key Findings:** Reduced average request waiting time by 32% compared to GA and 44% compared to Random placement.
11. **Limitations:** Single-agent state-action space grows rapidly with scale; limited modeling of WAN jitter, packet loss, and cross-cluster link bandwidth contention.
12. **Relevance to PRISM-SFC:** Early edge-cloud RL baseline for dependency-aware microservice placement.
13. **What the Paper Does Not Address:** Kubernetes/Karmada orchestration, mandatory SFC ordering, VNF/CNF placement, network condition forecasting, cooperative MARL, or migration cost constraints.

### Paper 3: Lv et al. (2024)
1. **Title:** Graph-Reinforcement-Learning-Based Dependency-Aware Microservice Deployment in Edge Computing
2. **Authors:** Wenkai Lv, Pengfei Yang, Tianyang Zheng, Chengmin Lin, Zhenyi Wang, Minwen Deng, and Quan Wang
3. **Year:** 2024 (Early Access 2023)
4. **Publication Venue:** *IEEE Internet of Things Journal*, Vol. 11, No. 1, pp. 1604–1615 `[Peer-Reviewed Published Journal]`
5. **DOI / Official URL:** https://doi.org/10.1109/JIOT.2023.3289228
6. **Research Problem:** Deploying microservice applications with multi-call dependency graphs across resource-constrained edge servers while maintaining QoS/latency bounds.
7. **Proposed Methodology:** Uses Graph Convolutional Networks (GCNs) to extract structural features of microservice call graphs and edge topologies, feeding embeddings into a DRL decision engine for placement and request routing.
8. **Algorithms Used:** Graph Convolutional Network (GCN) + Deep Reinforcement Learning (Actor-Critic / DDPG-style continuous/discrete policy optimization).
9. **Experimental Environment:** Python/PyTorch simulation using synthetic topologies and real-world microservice trace benchmarks (e.g., Alibaba traces).
10. **Key Findings:** Lowered average and tail response times compared to non-graph DRL and greedy/heuristic baselines while balancing edge load.
11. **Limitations:** Centralized single-agent training assumption; lacks multi-cluster WAN dynamics and live Kubernetes verification.
12. **Relevance to PRISM-SFC:** Demonstrates graph-encoded microservice dependency modeling paired with DRL.
13. **What the Paper Does Not Address:** Multi-cluster Kubernetes federation, ordered SFCs/CNFs, predictive network forecasting, cooperative MARL across clusters, or migration overhead.

### Paper 4: ChainsFormer
1. **Title:** ChainsFormer: A Chain Latency-Aware Resource Provisioning Approach for Microservices Cluster
2. **Authors:** Chenghao Song, Minxian Xu, Kejiang Ye, Huaming Wu, Sukhpal Singh Gill, Rajkumar Buyya, and Chengzhong Xu
3. **Year:** 2023
4. **Publication Venue:** *International Conference on Service-Oriented Computing (ICSOC 2023)*, Springer LNCS `[Peer-Reviewed Published Conference]`
5. **DOI / Official URL:** https://doi.org/10.1007/978-3-031-48421-6_14
6. **Research Problem:** Traditional microservice autoscalers provision pods independently and miss end-to-end latency bottlenecks along critical dependency chains.
7. **Proposed Methodology:** Two-stage framework using lightweight ML to identify critical chains and critical microservice nodes, followed by an RL agent executing hybrid vertical and horizontal scaling.
8. **Algorithms Used:** Lightweight ML critical-path/node analyzer + Reinforcement Learning hybrid autoscaler.
9. **Experimental Environment:** Real Kubernetes cluster testbed running realistic microservice application benchmarks and workload traces.
10. **Key Findings:** Reduced end-to-end application response time by up to 26% and increased throughput (RPS) by up to 8% over baseline provisioning approaches.
11. **Limitations:** Focuses on resource scaling within a single cluster rather than initial placement across geo-distributed clusters or WAN routing.
12. **Relevance to PRISM-SFC:** Highlights chain-level critical-path awareness for microservice SLOs in Kubernetes.
13. **What the Paper Does Not Address:** Geo-distributed multi-cluster placement, VNF/CNF chaining (SFCs), bandwidth allocation, network forecasting, or MARL.

---

## Area 2: Network-Aware Kubernetes Scheduling

### Paper 5: NetMARKS
1. **Title:** NetMARKS: Network Metrics-AwaRe Kubernetes Scheduler Powered by Service Mesh
2. **Authors:** Łukasz Wojciechowski, Krzysztof Opasiak, Jakub Latusek, Maciej Wereski, Victor Morales, Taewan Kim, and Moonki Hong
3. **Year:** 2021
4. **Publication Venue:** *IEEE INFOCOM 2021 - IEEE Conference on Computer Communications* `[Peer-Reviewed Published Conference]`
5. **DOI / Official URL:** https://doi.org/10.1109/INFOCOM42981.2021.9488670
6. **Research Problem:** Vanilla Kubernetes ignores runtime inter-pod traffic volumes and network metrics, resulting in suboptimal cross-node traffic and higher latency.
7. **Proposed Methodology:** Backward-compatible Kubernetes scheduler plugin consuming dynamic traffic metrics from Istio/Envoy sidecars to score pod placement and co-locate heavily communicating pods.
8. **Algorithms Used:** Heuristic network-metric scoring function integrated with Kubernetes Scheduling Framework.
9. **Experimental Environment:** Live Kubernetes cluster with Istio service mesh running multi-tier chained microservice workloads.
10. **Key Findings:** Reduced application response time by up to 37% and saved up to 50% in inter-node network bandwidth.
11. **Limitations:** Heuristic co-location risks CPU/memory hot spots; relies on reactive mesh telemetry with sidecar resource overhead; single-cluster scope.
12. **Relevance to PRISM-SFC:** Key baseline for Kubernetes service-mesh-informed scheduling.
13. **What the Paper Does Not Address:** Geo-distributed multi-cluster WAN links, predictive network forecasting, ordered VNF/CNF SFCs, MARL, or migration cost optimization.

### Paper 6: Marchese & Tomarchio (2022a)
1. **Title:** Network-Aware Container Placement in Cloud-Edge Kubernetes Clusters
2. **Authors:** Angelo Marchese and Orazio Tomarchio
3. **Year:** 2022
4. **Publication Venue:** *22nd IEEE/ACM International Symposium on Cluster, Cloud and Internet Computing (CCGrid 2022)*, pp. 859–865 `[Peer-Reviewed Published Conference]`
5. **DOI / Official URL:** https://doi.org/10.1109/CCGrid54584.2022.00102
6. **Research Problem:** Default Kubernetes assumes flat, uniform cluster networking and degrades microservice latency in heterogeneous cloud-edge topologies.
7. **Proposed Methodology:** Models microservice applications with TOSCA dependency descriptors and adds a network-aware Kubernetes scoring plugin plus a complementary descheduler for runtime migration when network conditions shift.
8. **Algorithms Used:** Heuristic topology/latency-aware scoring plugin and threshold-based descheduling loop.
9. **Experimental Environment:** Cloud-edge Kubernetes testbed running multi-component microservice applications under varying link latencies.
10. **Key Findings:** Reduced average and minimum application response times by 30% and maximum response time spikes by 10% compared to vanilla Kubernetes.
11. **Limitations:** Reactive heuristic scoring without predictive forecasting, explicit bandwidth reservation, or multi-agent coordination.
12. **Relevance to PRISM-SFC:** Establishes Kubernetes custom scheduler + descheduler pattern for cloud-edge placement.
13. **What the Paper Does Not Address:** Ordered SFC/CNF orchestration, WAN bandwidth allocation, proactive ML forecasting, MARL, or formal migration-cost optimization.

### Paper 7: Marchese & Tomarchio (2022b)
1. **Title:** Extending the Kubernetes Platform with Network-Aware Scheduling Capabilities
2. **Authors:** Angelo Marchese and Orazio Tomarchio
3. **Year:** 2022
4. **Publication Venue:** *Service-Oriented Computing (ICSOC 2022)*, Springer LNCS `[Peer-Reviewed Published Conference]`
5. **DOI / Official URL:** https://doi.org/10.1007/978-3-031-20984-0_33
6. **Research Problem:** Need for modular, non-intrusive Kubernetes platform extensions capable of reacting to network topology and inter-service traffic dependencies.
7. **Proposed Methodology:** Extends the Kubernetes scheduler and descheduler plugins to dynamically score candidate nodes using real-time network latency and microservice traffic dependencies.
8. **Algorithms Used:** Heuristic network-cost scoring and reactive pod rescheduling.
9. **Experimental Environment:** Kubernetes cluster across heterogeneous cloud-edge nodes evaluating microservice response times.
10. **Key Findings:** Verified practical feasibility of backward-compatible network-aware scheduling and rescheduling extensions in Kubernetes.
11. **Limitations:** Single-cluster control plane assumption; lacks predictive modeling and joint routing/bandwidth optimization.
12. **Relevance to PRISM-SFC:** Informs Kubernetes control-plane integration patterns for PRISM-SFC's planned deployment architecture.
13. **What the Paper Does Not Address:** Geo-distributed multi-cluster orchestration, SFC/CNF chains, predictive forecasting, MARL, or mathematical optimization bounds.

### Paper 8: Diktyo
1. **Title:** Diktyo: Network-Aware Scheduling in Container-based Clouds
2. **Authors:** José Santos, Chen Wang, Tim Wauters, and Filip De Turck
3. **Year:** 2023
4. **Publication Venue:** *IEEE Transactions on Network and Service Management (TNSM)*, Vol. 20, No. 4, pp. 4461–4477 `[Peer-Reviewed Published Journal]`
5. **DOI / Official URL:** https://doi.org/10.1109/TNSM.2023.3271415
6. **Research Problem:** Vanilla Kubernetes ignores network topology, inter-service bandwidth constraints, and end-to-end latency across communicating microservices.
7. **Proposed Methodology:** Pluggable secondary Kubernetes scheduler framework modeling microservice dependency graphs (`AppGroup` CRDs) and network topology cost maps (`NetworkTopology` CRDs) to place dependent pods jointly with bandwidth reservations.
8. **Algorithms Used:** Dependency-aware and network-topology heuristic scheduling plugin (`NetMarks`-style extensions with topology graphs).
9. **Experimental Environment:** Large-scale simulations and physical Kubernetes testbed deployments across dense and sparse topologies using multi-tier microservice benchmarks.
10. **Key Findings:** Reduced application response latency by up to 45% and increased database throughput by up to 22% over default Kubernetes scheduling.
11. **Limitations:** Relies largely on static/batch traffic matrices and symmetry assumptions; lacks dynamic forecasting and multi-cluster WAN federation.
12. **Relevance to PRISM-SFC:** Primary Kubernetes network-aware scheduling benchmark for microservice dependency graphs.
13. **What the Paper Does Not Address:** Multi-cluster geo-distributed federation, ordered VNF/CNF SFCs, predictive network forecasting, MARL, or migration cost optimization.

### Paper 9: Centofanti et al. (2023)
1. **Title:** Latency-Aware Kubernetes Scheduling for Microservices Orchestration at the Edge
2. **Authors:** C. Centofanti, W. Tiberti, A. Marotta, F. Graziosi, and D. Cassioli
3. **Year:** 2023
4. **Publication Venue:** *2023 IEEE 9th International Conference on Network Softwarization (NetSoft)* `[Peer-Reviewed Published Conference]`
5. **DOI / Official URL:** https://doi.org/10.1109/NetSoft57336.2023.10175431
6. **Research Problem:** Standard Kubernetes scheduling fails to meet strict latency requirements for edge microservices under dynamic link delays.
7. **Proposed Methodology:** Integrates latency-monitoring mechanisms and custom Kubernetes controller/scheduler extensions to drive initial placement and dynamic rescheduling of edge microservices.
8. **Algorithms Used:** Latency-aware heuristic scheduling and threshold-triggered rescheduling.
9. **Experimental Environment:** Edge-oriented Kubernetes testbed measuring end-to-end microservice latency under link delay variations.
10. **Key Findings:** Improved microservice latency compliance relative to default Kubernetes placement.
11. **Limitations:** Focused on heuristic latency awareness within a single cluster; lacks joint SFC routing, bandwidth allocation, and learning-based prediction.
12. **Relevance to PRISM-SFC:** Confirms latency-driven Kubernetes scheduling patterns at the edge.
13. **What the Paper Does Not Address:** Geo-distributed multi-cluster scheduling, DAG+SFC co-orchestration, XGBoost/ML forecasting, MARL, or migration cost minimization.

### Paper 10: Ding, Wang, & Jiang (2023)
1. **Title:** Kubernetes-Oriented Microservice Placement With Dynamic Resource Allocation
2. **Authors:** Zhijun Ding, Song Wang, and Changjun Jiang
3. **Year:** 2023 (Early Access 2022)
4. **Publication Venue:** *IEEE Transactions on Cloud Computing (TCC)*, Vol. 11, No. 2, pp. 1777–1793 `[Peer-Reviewed Published Journal]`
5. **DOI / Official URL:** https://doi.org/10.1109/TCC.2022.3161900
6. **Research Problem:** Static Kubernetes placement ignores runtime resource contention, availability redundancy requirements, and storage overhead of shared dependency libraries.
7. **Proposed Methodology:** Formulates an integer nonlinear microservice placement model minimizing infrastructure cost while satisfying availability and shared-library constraints, solved via an improved genetic algorithm.
8. **Algorithms Used:** Improved Genetic Algorithm (GA) over an Integer Nonlinear Programming (INLP) model.
9. **Experimental Environment:** Live Kubernetes cluster running open-source microservice applications comparing dynamic vs. fixed resource allocation.
10. **Key Findings:** Achieved higher throughput for equal cost and lower operational cost for equal throughput compared to fixed-allocation baselines.
11. **Limitations:** Evolutionary search scales poorly for real-time online rescheduling; single-cluster focus without WAN SFC routing.
12. **Relevance to PRISM-SFC:** Illustrates mathematical formulation of Kubernetes microservice placement under dynamic resource competition.
13. **What the Paper Does Not Address:** Geo-distributed clusters, ordered SFCs/VNFs, network condition forecasting, MARL, or migration cost modeling.

---

## Area 3: Geo-Distributed and Multi-Cluster Kubernetes Orchestration

### Paper 11: mck8s
1. **Title:** mck8s: An orchestration platform for geo-distributed multi-cluster environments
2. **Authors:** Mulugeta Ayalew Tamiru, Guillaume Pierre, Johan Tordsson, and Erik Elmroth
3. **Year:** 2021
4. **Publication Venue:** *30th International Conference on Computer Communications and Networks (ICCCN 2021)* `[Peer-Reviewed Published Conference]`
5. **DOI / Official URL:** https://doi.org/10.1109/ICCCN52240.2021.9522318
6. **Research Problem:** KubeFed lacks automated multi-cluster placement, dynamic autoscaling, cloud bursting, and integrated cross-cluster networking, causing severe resource fragmentation.
7. **Proposed Methodology:** Extends Kubernetes federation using CRDs, Pythonic operators (`kopf`), Serf discovery, Cilium networking, Cluster API, and Prometheus to automate multi-cluster placement and cloud bursting.
8. **Algorithms Used:** Policy-based multi-cluster placement heuristics and threshold-triggered cloud bursting.
9. **Experimental Environment:** Geo-distributed multi-cluster testbed on Grid'5000 benchmarked against KubeFed.
10. **Key Findings:** Reduced pending pod rate from 65% (KubeFed) down to 6% under dynamic workloads while mitigating multi-cluster fragmentation.
11. **Limitations:** Uses heuristic policies rather than predictive or learning-based joint scheduling; does not optimize DAG dependencies or SFC routing.
12. **Relevance to PRISM-SFC:** Foundational multi-cluster Kubernetes orchestration baseline showing why naive federation fails.
13. **What the Paper Does Not Address:** DAG microservice dependency graphs, ordered SFC/CNF placement, network forecasting, MARL, or migration cost optimization.

### Paper 12: Santos et al. (2024)
1. **Title:** Efficient Microservice Deployment in Kubernetes Multi-Clusters through Reinforcement Learning
2. **Authors:** José Santos, Mattia Zaccarini, Filippo Poltronieri, Mauro Tortonesi, Cesare Stefanelli, Nicola Di Cicco, and Filip De Turck
3. **Year:** 2024
4. **Publication Venue:** *2024 IEEE/IFIP Network Operations and Management Symposium (NOMS 2024)* `[Peer-Reviewed Published Conference]`
5. **DOI / Official URL:** https://doi.org/10.1109/NOMS59830.2024.10575912
6. **Research Problem:** Traditional multi-cluster heuristics (including Karmada defaults) struggle to jointly optimize latency, cost, and load balance across variable numbers of Kubernetes clusters.
7. **Proposed Methodology:** Uses DeepSets neural architectures inside an RL agent to process variable-cardinality cluster sets without retraining when clusters join or leave.
8. **Algorithms Used:** DeepSets-augmented Reinforcement Learning (PPO / DQN variants).
9. **Experimental Environment:** Simulated multi-cluster Kubernetes environment (`gym-multi-k8s`) benchmarked against Karmada and heuristics.
10. **Key Findings:** Achieved substantially lower rejection rates, lower deployment costs, and lower response latencies than Karmada baselines with zero-shot cluster-count generalization.
11. **Limitations:** Single-agent RL formulation; treats microservice placement without mandatory ordered SFCs, traffic routing, or network forecasting.
12. **Relevance to PRISM-SFC:** Closest multi-cluster Kubernetes RL baseline (`Karmada` benchmarked!).
13. **What the Paper Does Not Address:** Mandatory ordered SFC/VNF orchestration, joint path routing and bandwidth allocation, XGBoost network forecasting, cooperative MARL, or migration costs.

### Paper 13: HephaestusForge
1. **Title:** HephaestusForge: Optimal Microservice Deployment across the Compute Continuum via Reinforcement Learning
2. **Authors:** José Santos, Mattia Zaccarini, Filippo Poltronieri, Mauro Tortonesi, Cesare Stefanelli, Nicola Di Cicco, and Filip De Turck
3. **Year:** 2025
4. **Publication Venue:** *Future Generation Computer Systems*, Vol. 166 `[Peer-Reviewed Published Journal]`
5. **DOI / Official URL:** https://doi.org/10.1016/j.future.2024.107680
6. **Research Problem:** Scaling multi-objective microservice placement across volatile edge-to-cloud Kubernetes multi-clusters under changing cluster counts and SLO/cost trade-offs.
7. **Proposed Methodology:** Journal extension of NOMS 2024 introducing the full HephaestusForge framework with DeepSets-based RL policies across latency-, cost-, and load-balance-oriented reward configurations.
8. **Algorithms Used:** DeepSets + PPO / DQN Reinforcement Learning.
9. **Experimental Environment:** OpenAI Gym-based `gym-multi-k8s` multi-cluster simulator benchmarked against Karmada and metaheuristics.
10. **Key Findings:** Achieved request rejection rates as low as 0.002% (~90x better than Karmada baseline) and 1.3x–1.5x lower response latencies (268–290 ms) than top heuristic baselines, with zero-shot cluster generalization.
11. **Limitations:** Single-agent centralized decision assumption; lacks explicit ordered SFC chaining, WAN bandwidth allocation, network forecasting, and migration overhead modeling.
12. **Relevance to PRISM-SFC:** State-of-the-art benchmark for RL-based multi-cluster Kubernetes microservice deployment.
13. **What the Paper Does Not Address:** Ordered VNF/CNF SFC orchestration, joint traffic routing/bandwidth allocation, predictive WAN forecasting, cooperative MARL, or stateful migration cost.

### Paper 14: CosmoSpan
1. **Title:** Toward adaptive workload scheduling in Kubernetes across the edge-cloud continuum
2. **Authors:** Vid Bregar and Matjaž B. Jurič
3. **Year:** 2026
4. **Publication Venue:** *Cluster Computing*, Vol. 29, Article 850 `[Peer-Reviewed Published Journal]`
5. **DOI / Official URL:** https://doi.org/10.1007/s10586-026-06669-7
6. **Research Problem:** Bridging disparate edge, fog, and cloud Kubernetes clusters for continuous workload scheduling and adaptive rescheduling under fluctuating network and node KPIs.
7. **Proposed Methodology:** Defines custom workload descriptors, a multi-factorial CosmoSpan scheduler (CPU, memory, uptime, bandwidth, latency, fault tolerance), and periodic KPI-monitoring deschedulers.
8. **Algorithms Used:** Multi-criteria heuristic scoring scheduler and KPI-triggered descheduler.
9. **Experimental Environment:** Large-scale simulations benchmarked against default Kubernetes and Diktyo.
10. **Key Findings:** Achieved an average Edge-Cloud Continuum Placement Score of 98.68, representing a 41% improvement over default Kubernetes and 27% over Diktyo without significant scheduling-time overhead.
11. **Limitations:** Heuristic scoring and reactive descheduling without ML-based network forecasting, MARL coordination, or explicit SFC routing.
12. **Relevance to PRISM-SFC:** Recent 2026 multi-cluster continuum benchmark extending Diktyo-style Kubernetes scheduling.
13. **What the Paper Does Not Address:** Ordered SFCs/CNFs, joint routing and bandwidth allocation, proactive network forecasting, cooperative MARL, or migration cost optimization.

---

## Areas 4 & 5: Service Function Chain Orchestration and Joint VNF/CNF Placement & Routing

### Paper 15: Liu et al. (2021)
1. **Title:** Joint Dynamical VNF Placement and SFC Routing in NFV-Enabled SDNs
2. **Authors:** Liang Liu, Songtao Guo, Guiyan Liu, and Yuanyuan Yang
3. **Year:** 2021
4. **Publication Venue:** *IEEE Transactions on Network and Service Management (TNSM)*, Vol. 18, No. 4, pp. 4263–4276 `[Peer-Reviewed Published Journal]`
5. **DOI / Official URL:** https://doi.org/10.1109/TNSM.2021.3091424
6. **Research Problem:** Jointly placing dynamic VNF instances and routing SFC requests in NFV-enabled SDNs under multi-QoS constraints (delay, packet loss, jitter) and resource limits.
7. **Proposed Methodology:** Formulates DVPRP and DLJA-DVPRP as Integer Linear Programs (ILPs), then constructs an auxiliary edge-weight graph solved via a Lagrange-relaxation shortest-path algorithm.
8. **Algorithms Used:** Integer Linear Programming (ILP), auxiliary edge-weight graph construction, and Lagrange relaxation shortest-path optimization.
9. **Experimental Environment:** Network simulation experiments evaluating acceptance ratio, throughput, load balance, and multi-QoS satisfaction.
10. **Key Findings:** Achieved higher SFC acceptance rates, improved throughput, better load balance, and lower resource costs while meeting delay, loss, and jitter bounds.
11. **Limitations:** Assumes known static/instantaneous request parameters at decision time; purely NFV-centric without application microservice DAGs or Kubernetes.
12. **Relevance to PRISM-SFC:** Provides rigorous mathematical formulation patterns for joint VNF placement and SFC routing under multi-QoS constraints.
13. **What the Paper Does Not Address:** DAG-based application microservices, Kubernetes/Karmada orchestration, ML network forecasting, MARL, or migration cost constraints.

### Paper 16: He et al. (2023)
1. **Title:** Leveraging Deep Reinforcement Learning With Attention Mechanism for Virtual Network Function Placement and Routing
2. **Authors:** Nan He, Song Yang, Fan Li, Stojan Trajanovski, Liehuang Zhu, Yu Wang, and Xiaoming Fu
3. **Year:** 2023
4. **Publication Venue:** *IEEE Transactions on Parallel and Distributed Systems (TPDS)*, Vol. 34, No. 4, pp. 1186–1201 `[Peer-Reviewed Published Journal]`
5. **DOI / Official URL:** https://doi.org/10.1109/TPDS.2023.3240404
6. **Research Problem:** Joint VNF placement and SFC routing under dynamic, time-varying traffic and strict network bandwidth/QoS limits where static ILPs fail to scale.
7. **Proposed Methodology:** Formulates dynamic network transitions as an MDP and designs an attention-enhanced DRL framework split into VNF placement and SFC routing modules within a network utility maximization (NUM) structure.
8. **Algorithms Used:** Attention-enhanced Deep Reinforcement Learning (DDPG-based actor-critic variant with attention).
9. **Experimental Environment:** Extensive network simulations benchmarked against heuristics and non-attention DRL baselines.
10. **Key Findings:** Achieved higher network utility, higher SFC acceptance ratios, and lower end-to-end latency and bandwidth cost with improved convergence stability.
11. **Limitations:** Single-agent centralized RL; models pure NFV chains without application microservice DAGs or Kubernetes multi-cluster integration.
12. **Relevance to PRISM-SFC:** Strong reference for coupling VNF placement and SFC routing in DRL under bandwidth constraints.
13. **What the Paper Does Not Address:** DAG microservice placement, geo-distributed Kubernetes clusters, predictive network forecasting, cooperative MARL, or migration cost.

### Paper 17: Tran et al. (2024)
1. **Title:** 5G Service Function Chain Provisioning: A Deep Reinforcement Learning-Based Framework
2. **Authors:** Thinh Duy Tran, Brigitte Jaumard, Quang Huy Duong, and Kim-Khoa Nguyen
3. **Year:** 2024
4. **Publication Venue:** *IEEE Transactions on Network and Service Management (TNSM)*, Vol. 21, No. 6, pp. 6614–6629 `[Peer-Reviewed Published Journal]`
5. **DOI / Official URL:** https://doi.org/10.1109/TNSM.2024.3438438
6. **Research Problem:** Online dynamic SFC provisioning (joint VNF placement and routing) in NFV-enabled edge-cloud networks maximizing Grade of Service (GoS) under delay and capacity bounds.
7. **Proposed Methodology:** Proposes a DRL provisioning framework evaluated with two distinct RL algorithms (DQL and A2C) compared against near-optimal optimization bounds.
8. **Algorithms Used:** Deep Q-Learning (DQL) and Advantage Actor-Critic (A2C).
9. **Experimental Environment:** Simulated real-world network topology with dynamic 5G SFC request generator benchmarked against optimization-based bounds.
10. **Key Findings:** Achieved over 95% of average GoS and throughput ratio relative to theoretical upper bounds while reducing execution time by 10x compared to optimization solvers.
11. **Limitations:** Single-agent DRL without multi-cluster Kubernetes orchestration, application DAGs, or proactive network forecasting.
12. **Relevance to PRISM-SFC:** Validates comparing DRL joint SFC provisioning directly against exact/near-optimal mathematical optimization upper bounds.
13. **What the Paper Does Not Address:** Application microservice DAGs, Kubernetes/Karmada/NSM orchestration, XGBoost forecasting, cooperative MARL, or migration costs.

---

## Area 6: Network Condition and Workload Prediction for Cloud Scheduling

### Paper 18: Vishesh et al. (2024)
1. **Title:** Optimized Placement of Service Function Chains in Edge Cloud with LSTM and ILP
2. **Authors:** P. Vishesh, K. Poorva, H. Akshata, B. Ritwik, D. G. Narayan, and Sadaf Savanur
3. **Year:** 2024
4. **Publication Venue:** *SN Computer Science*, Vol. 6, Article 44 `[Peer-Reviewed Published Journal]`
5. **DOI / Official URL:** https://doi.org/10.1007/s42979-024-03539-z
6. **Research Problem:** Reactive SFC schedulers suffer latency spikes when edge traffic and node resource loads fluctuate unpredictably.
7. **Proposed Methodology:** Two-stage hybrid pipeline where an LSTM network predicts dynamic traffic and edge resource demands, feeding predictions into an ILP model for optimal VNF/SFC placement across KubeEdge nodes.
8. **Algorithms Used:** Long Short-Term Memory (LSTM) forecasting + Integer Linear Programming (ILP).
9. **Experimental Environment:** Real-time KubeEdge cluster testbed (1 master node and 8 edge nodes).
10. **Key Findings:** Lowered response times and improved load balance by anticipating shifts and utilizing underloaded edge nodes proactively.
11. **Limitations:** Exact ILP stage does not scale to large geo-distributed clusters; does not model application DAGs, MARL, or migration costs.
12. **Relevance to PRISM-SFC:** Directly demonstrates combining ML forecasting with mathematical optimization for Kubernetes/KubeEdge SFC placement.
13. **What the Paper Does Not Address:** DAG-based application microservices, cooperative MARL (MAPPO), multi-cluster WAN routing/bandwidth allocation, or migration costs.

### Paper 19: Tartari, Daci, & Meçe (2026)
1. **Title:** Predicting the Power Impact of Scheduling Decisions in Kubernetes Using Fine-Grained Monitoring and XGBoost
2. **Authors:** Megi Tartari, Genti Daci, and Elinda Kajo Meçe
3. **Year:** 2026
4. **Publication Venue:** *International Journal of Innovative Technology and Interdisciplinary Sciences (IJITIS)*, Vol. 9, No. 3, pp. 1942–1971 `[Peer-Reviewed Published Journal]`
5. **DOI / Official URL:** https://doi.org/10.15157/IJITIS.2026.9.3.1942-1971
6. **Research Problem:** Kubernetes schedulers lack visibility into the non-linear impact of pod placement, microservice affinity, and interference on cluster power consumption prior to scheduling.
7. **Proposed Methodology:** Collects node-, shared-resource-, and container-level telemetry via Prometheus across controlled placement scenarios and trains an XGBoost regressor on pre-scheduling metrics.
8. **Algorithms Used:** XGBoost (Extreme Gradient Boosting) regression.
9. **Experimental Environment:** Instrumented Kubernetes cluster monitored via Prometheus.
10. **Key Findings:** Achieved an $R^2$ score of 93.2% predicting cluster power impact from pre-scheduling telemetry.
11. **Limitations:** Prediction model only—does not integrate into a closed-loop MARL scheduler, does not forecast WAN network conditions, and targets single-cluster power rather than SLOs/SFCs.
12. **Relevance to PRISM-SFC:** Validates XGBoost operating on fine-grained Prometheus telemetry for pre-scheduling prediction in Kubernetes.
13. **What the Paper Does Not Address:** Network condition forecasting (WAN latency/bandwidth), SFC/CNF orchestration, DAG microservice placement, MARL, or multi-cluster scheduling.

---

## Areas 7 & 8: Reinforcement Learning and Cooperative MARL for Distributed Orchestration

### Paper 20: MAPPO (Yu et al., 2022)
1. **Title:** The Surprising Effectiveness of PPO in Cooperative Multi-Agent Games
2. **Authors:** Chao Yu, Akash Velu, Eugene Vinitsky, Jiaxuan Gao, Yu Wang, Alexandre Bayen, and Yi Wu
3. **Year:** 2022
4. **Publication Venue:** *Advances in Neural Information Processing Systems (NeurIPS 2022)* `[Peer-Reviewed Published Conference]`
5. **DOI / Official URL:** https://doi.org/10.48550/arXiv.2103.01955
6. **Research Problem:** On-policy PPO was widely assumed inefficient in cooperative multi-agent reinforcement learning (MARL) compared to off-policy value-decomposition methods.
7. **Proposed Methodology:** Establishes Multi-Agent PPO (MAPPO) under Centralized Training with Decentralized Execution (CTDE) and systematically evaluates value normalization, critic input representation, clipping, and batching.
8. **Algorithms Used:** Multi-Agent Proximal Policy Optimization (MAPPO).
9. **Experimental Environment:** Standard cooperative MARL benchmarks (MPE, SMAC, Hanabi, GRF).
10. **Key Findings:** Properly configured MAPPO matches or exceeds strong off-policy MARL baselines in sample efficiency and asymptotic performance.
11. **Limitations:** General game benchmark study; contains no cloud, Kubernetes, or networking domain modeling.
12. **Relevance to PRISM-SFC:** Foundational algorithmic reference for PRISM-SFC's proposed cooperative MARL scheduler (`PROPOSED`).
13. **What the Paper Does Not Address:** Cloud/Kubernetes orchestration, DAGs, SFCs, SLOs, forecasting, or feasibility constraints.

### Paper 21: Zhu et al. (2022)
1. **Title:** Multiagent Reinforcement-Learning-Aided Service Function Chain Deployment for Internet of Things
2. **Authors:** Yuchao Zhu, Haipeng Yao, Tianle Mai, Wenji He, Ni Zhang, and Mohsen Guizani
3. **Year:** 2022
4. **Publication Venue:** *IEEE Internet of Things Journal*, Vol. 9, No. 17, pp. 15674–15684 `[Peer-Reviewed Published Journal]`
5. **DOI / Official URL:** https://doi.org/10.1109/JIOT.2022.3151134
6. **Research Problem:** Centralized SFC deployment struggles with scalability while uncoordinated distributed RL suffers from non-convergence when multiple IoT SFC requests compete for edge resources.
7. **Proposed Methodology:** Models multi-SFC deployment as a multi-user competition game solved via a CTDE actor-critic MARL framework.
8. **Algorithms Used:** Actor-Critic Multi-Agent Reinforcement Learning (CTDE).
9. **Experimental Environment:** Simulated IoT-NFV edge substrate network with dynamic multi-SFC requests.
10. **Key Findings:** Overcame non-convergence of independent learners and achieved higher SFC acceptance ratios, lower costs, and lower end-to-end latency than heuristic and uncoordinated baselines.
11. **Limitations:** No application DAG layer, no Kubernetes/multi-cluster integration, no predictive network forecasting, and no migration cost modeling.
12. **Relevance to PRISM-SFC:** Foundational demonstration of CTDE MARL for multi-SFC deployment.
13. **What the Paper Does Not Address:** DAG-based microservices, geo-distributed Kubernetes clusters, XGBoost forecasting, or migration-aware rescheduling.

### Paper 22: SORA-MAPPO
1. **Title:** Intelligent Service Chain Orchestration and Resource Allocation in End–Edge Collaborative IIoT Using Multi-Agent Proximal Policy Optimization
2. **Authors:** Tianzhen Zhao, Bingxin Tian, Lei Wang, Wanming Ma, and Bin Wei
3. **Year:** 2026
4. **Publication Venue:** *Sensors*, Vol. 26, No. 11, Article 3583 `[Peer-Reviewed Published Journal]`
5. **DOI / Official URL:** https://doi.org/10.3390/s26113583
6. **Research Problem:** Joint SFC orchestration and resource allocation in end–edge collaborative Industrial IoT under partial observability and strict QoS constraints.
7. **Proposed Methodology:** Formulates an MINLP minimizing end-to-end latency and energy consumption, solved via a cooperative CTDE MAPPO algorithm (`SORA-MAPPO`).
8. **Algorithms Used:** Multi-Agent Proximal Policy Optimization (MAPPO) under CTDE.
9. **Experimental Environment:** Simulated IIoT end–edge gateway networks varying gateway ($N_g$) and device ($N_d$) counts against DQN and basic MAPPO/heuristic baselines.
10. **Key Findings:** Reduced latency and energy consumption while maintaining stable convergence and scalability across increasing gateway and device counts.
11. **Limitations:** Simulation-only IIoT environment; lacks Kubernetes orchestration, application DAG modeling, predictive network forecasting, and migration overhead.
12. **Relevance to PRISM-SFC:** Directly demonstrates MAPPO applied to joint SFC orchestration and resource allocation.
13. **What the Paper Does Not Address:** DAG-based microservice placement, geo-distributed Kubernetes clusters, XGBoost network forecasting, or migration-aware rescheduling.

### Paper 23: W2HP
1. **Title:** W2HP: A Hierarchical Multi-Agent Reinforcement Learning Framework for Multi-Domain Service Function Chain Deployment
2. **Authors:** Peiying Zhang, Shengpeng Chen, Chunming Rong, Ching-Hsien Hsu, Neeraj Kumar, and Mohsen Guizani
3. **Year:** 2026
4. **Publication Venue:** *IEEE Transactions on Computers*, Vol. 75, No. 12, pp. 4235–4248 `[Peer-Reviewed Published Journal]`
5. **DOI / Official URL:** https://doi.org/10.1109/TC.2026.3732265
6. **Research Problem:** Multi-domain SFC placement (MD-SFCP) requires cross-domain optimization while preserving intra-domain state privacy and domain autonomy.
7. **Proposed Methodology:** Hierarchical CTDE MAPPO architecture ("Which-and-Where") with a dual-encoder network: a high-level central agent selects administrative domains using encoded abstractions, and low-level agents place VNFs within domains.
8. **Algorithms Used:** Hierarchical MAPPO with dual-encoder representation and centralized critic.
9. **Experimental Environment:** Simulations across three network scales evaluating acceptance ratio, revenue-to-cost ratio, and load balancing.
10. **Key Findings:** Improved SFC acceptance ratio by up to 8.3% in large-scale scenarios and revenue-to-cost ratio by up to 12.26% over baselines while protecting domain privacy.
11. **Limitations:** Pure NFV multi-domain model; lacks Kubernetes, application DAGs, network forecasting, and migration cost modeling.
12. **Relevance to PRISM-SFC:** Highly relevant hierarchical MAPPO design pattern for multi-domain / multi-cluster SFC placement.
13. **What the Paper Does Not Address:** Application microservice DAGs, Kubernetes/Karmada/NSM alignment, predictive WAN forecasting, or migration-aware rescheduling.

### Paper 24: Agentic-Kube (`Preprint`)
1. **Title:** Agentic-Kube: A Graph-Enhanced Multi-Agent Reinforcement Learning Framework for Multi-Objective Kubernetes Scheduling
2. **Authors:** Hamed Hamzeh
3. **Year:** 2026
4. **Publication Venue:** *arXiv Preprint* (`arXiv:2603.12031`) `[Preprint — Not Peer-Reviewed]`
5. **DOI / Official URL:** https://arxiv.org/abs/2603.12031
6. **Research Problem:** Single-agent RL Kubernetes schedulers suffer gradient interference and reward dilution when balancing conflicting cost, anti-affinity fault tolerance, and vector resource balancing objectives.
7. **Proposed Methodology:** Decomposes scheduling into three specialized cooperative agents (cost, anti-affinity, resource balancing) with a bipartite Graph Convolutional Network (GCN), two-stage monotonic QMIX value factorization, and plurality voting with feasibility masking.
8. **Algorithms Used:** Bipartite GCN + QMIX value-factorization MARL + feasibility action masking.
9. **Experimental Environment:** Live heterogeneous GKE clusters and 50–1,000 node simulations using Alibaba cluster traces, diurnal fluctuations, and flash crowds.
10. **Key Findings:** Reported 7.11% service collisions (53.0% relative reduction vs. default Kubernetes), 65.15% spot allocation on Alibaba traces, and <17 ms mean decision latency up to 1,000 nodes.
11. **Limitations:** Preprint status (unreviewed); single-cluster pod scheduling without geo-distributed WAN topology, ordered SFCs/CNFs, or network condition forecasting.
12. **Relevance to PRISM-SFC:** Important recent MARL + GNN + feasibility masking reference for Kubernetes scheduling.
13. **What the Paper Does Not Address:** Geo-distributed multi-cluster WAN links, ordered VNF/CNF SFC orchestration, bandwidth allocation, predictive network forecasting, or migration cost optimization.

---

## Area 9: SLO-Aware Placement and Scheduling

### Paper 25: FIRM
1. **Title:** FIRM: An Intelligent Fine-Grained Resource Management Framework for SLO-Oriented Microservices
2. **Authors:** Haoran Qiu, Subho S. Banerjee, Saurabh Jha, Zbigniew T. Kalbarczyk, and Ravishankar K. Iyer
3. **Year:** 2020
4. **Publication Venue:** *14th USENIX Symposium on Operating Systems Design and Implementation (OSDI 2020)* `[Peer-Reviewed Published Conference]`
5. **DOI / Official URL:** https://www.usenix.org/conference/osdi20/presentation/qiu (arXiv DOI: https://doi.org/10.48550/arXiv.2008.08509)
6. **Research Problem:** Microservice DAGs suffer unpredictable tail-latency SLO violations caused by low-level hardware contention and cascading inter-service delays.
7. **Proposed Methodology:** Two-level closed-loop architecture combining critical-path analysis + SVM root-cause localization with a single-agent RL reprovisioner adjusting CPU/resource limits and scaling dynamically.
8. **Algorithms Used:** Critical Path Analysis + Support Vector Machine (SVM) + Reinforcement Learning (DDPG-based reprovisioning).
9. **Experimental Environment:** Real Kubernetes clusters running four microservice benchmarks evaluated against default Kubernetes autoscaling and AIMD.
10. **Key Findings:** Reduced SLO violations by up to 16x vs. Kubernetes autoscaling, lowered p99 tail latency by up to 11x, cut requested CPU limits by up to 62%, and achieved 93% root-cause localization accuracy.
11. **Limitations:** Single-cluster resource reprovisioning rather than geo-distributed placement, WAN routing, or SFC orchestration.
12. **Relevance to PRISM-SFC:** Foundational SLO-oriented microservice RL paper grounding critical-path SLO tracking.
13. **What the Paper Does Not Address:** Geo-distributed multi-cluster placement, ordered SFCs/CNFs, network forecasting, cooperative MARL, or cross-cluster migration.

### Paper 26: Sinan
1. **Title:** Sinan: ML-Based and QoS-Aware Resource Management for Cloud Microservices
2. **Authors:** Yanqi Zhang, Weizhe Hua, Zhuangzhuang Zhou, G. Edward Suh, and Christina Delimitrou
3. **Year:** 2021
4. **Publication Venue:** *Proceedings of the 26th ACM International Conference on Architectural Support for Programming Languages and Operating Systems (ASPLOS '21)* `[Peer-Reviewed Published Conference]`
5. **DOI / Official URL:** https://doi.org/10.1145/3445814.3446693
6. **Research Problem:** Backpressure and cascading QoS violations across large microservice dependency graphs cause tail-latency SLO breaches when resource managers allocate tiers independently.
7. **Proposed Methodology:** Uses distributed tracing and explainable ML models (decision trees + regression/classification) to predict per-tier resource allocations needed to satisfy end-to-end tail-latency SLOs online.
8. **Algorithms Used:** Explainable Decision Trees / Boosted Tree & Regression models for online resource allocation.
9. **Experimental Environment:** Local clusters and Google Compute Engine (GCE) deployments running DeathStarBench (Social Network, Hotel Reservation).
10. **Key Findings:** Consistently met end-to-end tail-latency SLOs while maintaining high cluster utilization and exposing non-obvious caching/DB bottlenecks.
11. **Limitations:** Targets intra-cluster CPU/tier resource sizing rather than geo-distributed placement, SFC routing, or migration decisions.
12. **Relevance to PRISM-SFC:** Demonstrates fast, explainable tree-based ML models for microservice tail-latency SLO preservation.
13. **What the Paper Does Not Address:** Geo-distributed Kubernetes clusters, ordered SFCs/VNFs, WAN bandwidth allocation, MARL, or migration cost optimization.

---

## Area 10: Migration-Aware Microservice and Network-Function Orchestration

### Paper 27: Addad et al. (2022)
1. **Title:** AI-Based Network-Aware Service Function Chain Migration in 5G and Beyond Networks
2. **Authors:** Rami Akrem Addad, Diego Leonel Cadette Dutra, Tarik Taleb, and Hannu Flinck
3. **Year:** 2022
4. **Publication Venue:** *IEEE Transactions on Network and Service Management (TNSM)*, Vol. 19, No. 1, pp. 472–484 `[Peer-Reviewed Published Journal]`
5. **DOI / Official URL:** https://doi.org/10.1109/TNSM.2021.3074618
6. **Research Problem:** Migrating stateful microservice-based SFCs across multi-DC/edge domains under user mobility causes high migration traffic overhead and latency spikes.
7. **Proposed Methodology:** Formulates inter-DC migration bandwidth allocation as an MDP and compares discrete DQN and continuous DDPG agents to minimize migration overhead and preserve QoE/SLAs.
8. **Algorithms Used:** Deep Q-Network (DQN) and Deep Deterministic Policy Gradient (DDPG).
9. **Experimental Environment:** Simulation and cloud-native testbed evaluations under synthetic/trace-driven mobility triggering cross-domain SFC migrations.
10. **Key Findings:** Continuous DDPG outperformed discrete DQN, smoothing migration bandwidth allocation, reducing disruption, and improving end-user QoE.
11. **Limitations:** Focuses on post-trigger migration bandwidth allocation rather than joint DAG microservice + SFC initial placement and multi-agent scheduling.
12. **Relevance to PRISM-SFC:** Highlights continuous vs. discrete RL trade-offs for migration bandwidth and disruption control.
13. **What the Paper Does Not Address:** DAG application microservice placement, proactive XGBoost WAN forecasting, or cooperative MARL across clusters.

### Paper 28: Afrasiabi et al. (2024)
1. **Title:** Cost-Efficient Cluster Migration of VNFs for Service Function Chain Embedding
2. **Authors:** Seyedeh Negar Afrasiabi, Amin Ebrahimzadeh, Nattakorn Promwongsa, Carla Mouradian, Wubin Li, Ákos Recse, Róbert Szabó, and Roch H. Glitho
3. **Year:** 2024
4. **Publication Venue:** *IEEE Transactions on Network and Service Management (TNSM)*, Vol. 21, No. 1, pp. 979–993 `[Peer-Reviewed Published Journal]`
5. **DOI / Official URL:** https://doi.org/10.1109/TNSM.2023.3287757
6. **Research Problem:** Migrating individual VNFs independently can violate tight inter-VNF latency constraints within an SFC and inflate embedding/reconfiguration costs.
7. **Proposed Methodology:** Formulates VNF-cluster migration for SFC embedding as an Integer Linear Program (ILP) minimizing total embedding + migration cost under inter-VNF latency bounds, and proposes two scalable heuristic algorithms.
8. **Algorithms Used:** Integer Linear Programming (ILP) + two scalable cluster-migration heuristics.
9. **Experimental Environment:** Extensive simulations across varying network topologies and VNF/SFC request loads.
10. **Key Findings:** Reduced total embedding cost by up to 14% over baseline heuristics while preserving inter-VNF latency SLAs and achieving fast execution times.
11. **Limitations:** Static optimization/heuristic per trigger; lacks ML forecasting, MARL adaptability, and application microservice DAGs.
12. **Relevance to PRISM-SFC:** Directly informs migration-aware cluster/group cost modeling and inter-function latency preservation.
13. **What the Paper Does Not Address:** Application microservice DAGs, Kubernetes/Karmada orchestration, predictive network forecasting, or cooperative MARL.

### Paper 29: Zhang et al. (2023)
1. **Title:** A Trajectory Prediction-Based and Dependency-Aware Container Migration for Mobile Edge Computing
2. **Authors:** Weiwen Zhang, Jinzhou Luo, Lei Chen, and Jianqi Liu
3. **Year:** 2023
4. **Publication Venue:** *IEEE Transactions on Services Computing (TSC)*, Vol. 16, No. 5, pp. 3168–3181 `[Peer-Reviewed Published Journal]`
5. **DOI / Official URL:** https://doi.org/10.1109/TSC.2023.3290023
6. **Research Problem:** Reactive container migration in mobile edge computing ignores inter-container dependencies and user mobility trajectories, causing latency spikes and server load imbalance.
7. **Proposed Methodology:** Combines an RNN trajectory predictor with a dependency-aware 0-1 programming formulation minimizing service latency and maximizing edge server load balance, solved via Hunger Games Search (HGS).
8. **Algorithms Used:** Recurrent Neural Network (RNN) trajectory prediction + Hunger Games Search (HGS) metaheuristic.
9. **Experimental Environment:** Simulations combining real-world vehicle trajectory datasets and Alibaba cluster workload traces.
10. **Key Findings:** Reduced average service latency and improved edge server load distribution compared to dependency-blind or reactive migration baselines.
11. **Limitations:** Predicts user mobility trajectories rather than WAN network link conditions; metaheuristic solver lacks MARL online policy coordination and SFC routing.
12. **Relevance to PRISM-SFC:** Illustrates combining ML prediction with dependency-aware container migration.
13. **What the Paper Does Not Address:** Geo-distributed Kubernetes multi-clusters, ordered VNF/CNF SFCs, network condition forecasting, or cooperative MARL.

---

## Excluded / Unverified Candidate References

Per Phase 1 verification rules, the following candidate papers appeared in search summaries but lacked complete primary verification of all required bibliographic fields (authors, exact venue/volume/pages, or primary publisher DOI) during this session. They are marked **`UNVERIFIED`**, excluded from `references.bib`, and **not** used as evidence for research-gap claims:

1. **UNVERIFIED:** X. Niu et al. (2022), *"HARS: A High-Available and Resource-Saving Service Function Chain Placement Approach in Data Center Networks"* — IEEE TNSM (DOI not verified from primary publisher record).
2. **UNVERIFIED:** G. Sallam, Z. Zheng, and B. Ji (2023), *"Placement and Allocation of Virtual Network Functions: Multi-Dimensional Case"* — IEEE TMC (full bibliographic details and experimental metrics not verified).
3. **UNVERIFIED:** H. Yang et al. (2023), *"Space Information Network with Joint Virtual Network Function Deployment and Flow Routing Strategy with QoS constraints"* — IEEE JSAC (full author list and paper body details not verified).
4. **UNVERIFIED:** H. Cui, Z. Tang, J. Lou, W. Jia, and W. Zhao (2024), *"Latency-Aware Container Scheduling in Edge Cluster Upgrades: A Deep Reinforcement Learning Approach"* — IEEE TSC (abstract/results not independently inspected).
5. **UNVERIFIED:** J. Lou, H. Luo, Z. Tang, W. Jia, and W. Zhao (2023), *"Efficient Container Assignment and Layer Sequencing in Edge Computing"* — IEEE TSC (abstract/results not independently inspected).
6. **UNVERIFIED:** Z. Tang et al. (2024), *"Multi-user Layer-aware Online Container Migration in Edge-assisted Vehicular Networks"* — conflicting journal/DOI indexing in search snippets.
7. **UNVERIFIED:** *"Dynamic Autoscaling and Scheduling in Kubernetes Clusters with LSTM and ILP"* (2025) — authors and peer-reviewed venue/DOI not verified.
