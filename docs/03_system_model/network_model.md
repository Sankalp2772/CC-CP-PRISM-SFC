# PRISM-SFC Network Model

**Phase:** Phase 3.1 — System Model Definition

---

## 1. Communication Modes

- **Intra-Node Communication:** When two consecutive microservices $(m_i, m_{i+1})$ in a chain are placed on the **same** edge worker node, communication occurs via local loopback/in-memory CNI paths with negligible inter-node WAN delay and zero inter-node link bandwidth consumption.
- **Inter-Node Communication:** When $(m_i, m_{i+1})$ are placed on **different** edge worker nodes $(u, v)$, traffic traverses an inter-node network path $P(u, v)$ consisting of one or more physical/logical links $e \in E_{\text{net}}$. Different microservice edges in the same DAG may traverse different network paths.

---

## 2. Link Attributes and Dynamic Conditions

Each network link $e \in E_{\text{net}}$ is characterized by:
- **Base Propagation Latency ($d_e^{\text{base}}$):** Minimum physical link delay.
- **Bandwidth Capacity ($B_e^{\text{cap}}$) and Available Bandwidth ($B_e^{\text{avail}}$):** Total and remaining usable throughput.
- **Bandwidth Utilization ($\rho_e$):** Ratio of allocated/active traffic to $B_e^{\text{cap}}$.
- **Congestion ($\kappa_e$):** Queuing/saturation delay induced as $\rho_e$ approaches link capacity.
- **Link Availability ($a_e \in \{0, 1\}$):** Operational status of the link.
- **Dynamic Network Conditions:** Link latency, available bandwidth, and congestion vary over time due to background traffic, concurrent microservice flows, and link degradation.

---

## 3. Processing vs. Communication Latency in Complete Chains

For an ordered microservice chain $C = (m_1 \rightarrow m_2 \rightarrow \dots \rightarrow m_k)$:
- **Processing Latency:** Time spent executing inside each microservice pod (compute + local pod queuing).
- **Communication Latency:** Sum of propagation, transmission ($\text{payload} / B_e^{\text{avail}}$), and link queuing delays across all inter-node hops between consecutive microservices.
- **Complete-Chain Impact:** Placing $m_i$ and $m_{i+1}$ on distant or congested nodes inflates inter-microservice communication latency, directly increasing end-to-end chain latency even if individual node CPU utilization is low.
