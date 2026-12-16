# Candidate Placement Validation Algorithm (Phase 5.5)

1. **Completeness & Eligibility:** Verify every $i \in V$ is mapped to one node $n \in N_i$ with $a_n(t)=1$.
2. **Node Capacity:** Sum $d_i^{\text{cpu}}$ and $d_i^{\text{mem}}$ per node; record any `NODE_CPU_OVERFLOW` or `NODE_MEM_OVERFLOW`.
3. **Link Availability & Bandwidth:** Aggregate $B_l^{\text{used}}(t)$ across $P(n(i), n(j))$; record any `LINK_DOWN` or `LINK_BW_EXCEEDED`.
4. **Complete-Chain SLO:** Run `complete_chain_slo_validation_algorithm` for all $w \in W$; record any `CHAIN_SLO_VIOLATED`.
5. **Result:** Return `FeasibilityResult(feasible=(len(violations)==0), violations, diagnostics)` without mutating the candidate.

## Complexity (Precomputed Shortest Paths $P(u,v)$)
- Assignment & node resources: $O(|V| + |N|)$; shared-link aggregation: $O(|E||L|)$; workflow/chain SLOs: $O(|W|(|V| + |E|))$.
- **Total Validation Complexity:** $O(|V| + |N| + |E||L| + |W|(|V| + |E|))$.
