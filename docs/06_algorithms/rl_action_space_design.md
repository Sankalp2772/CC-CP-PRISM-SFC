# RL Action Space Design (Phase 5.4)

## 1. Comparison of Action Representations
- **One Action per Microservice-Node Assignment (Factored Multi-Discrete — Recommended for MAPPO):** Each of the 9 microservice agents outputs a 5-choice node selection $a_i \in \{1, \dots, 5\}$. **Important:** Policy factorization ($\prod_i \pi_\theta(a_i|o_i)$) does **not** eliminate the combinatorial joint action space, which still contains $5^9$ combinations. Tractability is achieved through shared observations, node-level action masking, centralized critic credit assignment, and global `OR-Tools` validation/repair.
- **Sequential Placement:** Places one microservice at a time; avoids simultaneous conflicts but increases episode horizon by $|V|$.
- **Joint Combinatorial Action:** $|N|^{|V|}$ space; intractable for large topologies.
- **Hierarchical Action:** Unnecessarily complex for 5 nodes.

## 2. Action Masking
Before sampling $a_i$, binary mask $M_{i,n}(t) \in \{0,1\}$ zeroes out logits for unavailable nodes ($a_n=0$) or nodes lacking individual pod capacity ($A_n^{\text{cpu}} < d_i^{\text{cpu}}$ or $A_n^{\text{mem}} < d_i^{\text{mem}}$). **Action masking alone does not guarantee complete-chain SLO or shared-link bandwidth feasibility**, which is enforced downstream by `OR-Tools`.
