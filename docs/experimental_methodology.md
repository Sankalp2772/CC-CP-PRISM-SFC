# PRISM-SFC Phase 6.10 — Experimental Methodology

**Status:** `PHASE 6.10 — APPROVED`

## 1. Scope & Configuration
- **Configuration:** `experiments/phase_6_10/configs/experiment_suite.yaml`
- **Seeds:** `seeds = [42, 43, 44, 45, 46]`, `eval_seed_offset = 1000` (strict train/eval separation).
- **RL Budget:** `15` training episodes, `5` evaluation episodes per seed, `8` steps/episode.
- **Workload Levels:** `light (15 rps)`, `moderate (25 rps)`, `high (55 rps)`, `near_capacity (85 rps)`.
- **Scalability Topologies:** `5`, `10`, and `20` heterogeneous edge worker nodes.
- **Reproducibility:** `python -m experiments.phase_6_10.runners.run_all` and `python -m experiments.phase_6_10.runners.regenerate_plots`.
