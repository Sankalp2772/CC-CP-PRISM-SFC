# MAPPO vs. Centralized RL Comparison (Phase 5.3)

| Criterion | Centralized RL (Single-Agent PPO) | Cooperative MAPPO (CTDE) |
| :--- | :--- | :--- |
| **Coordination** | Implicit in single joint policy | Explicit via centralized critic + shared global reward |
| **Observation Structure** | Single monolithic global vector | Per-agent local/chain obs + global critic state |
| **Action Space** | Single joint action over $|N|^{|V|}$ combinations | Factored per-agent policies ($\prod_i \pi_\theta(a_i|o_i)$); **joint action space remains $|N|^{|V|}$ ($5^9$)**, managed via masking, shared obs, centralized critic, and `OR-Tools` validation |
| **Training Complexity** | Lower implementation complexity; slower on large joint action spaces | Moderate (CTDE actor-critic) |
| **Scalability** | Degrades as $|V|, |N|$ grow | Scales linearly in per-agent action dimension |
| **Feasibility Handling** | Action masking + `OR-Tools` validation | Action masking + `OR-Tools` validation |
| **Suitability for PRISM-SFC** | Strong comparison baseline | **Primary RL candidate** (experimental until validated) |
