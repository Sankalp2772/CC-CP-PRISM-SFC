# PRISM-SFC Phase 6.5 — MAPPO Smoke Training & Evaluation Report

**Note:** These are short implementation smoke experiments (`5` training episodes, `3` evaluation episodes, `8` steps/episode, `seed=42`), not final research conclusions.

## Configuration
- `configs/mappo.yaml`: 9 microservice agents, 5 candidate nodes, `hidden_dim=64`, `ms_embedding_dim=16`, `lr=3e-4`, `gamma=0.99`, `gae_lambda=0.95`, `clip_eps=0.2`.
- **Training time:** `7.5667 s`
- **Final training episode reward:** `2.1071`

## Smoke Comparison (`eval_episodes=3`, `max_steps=8`, `seed=142`)
| Policy | Mean Episode Reward | Feasibility Rate | Repair Rate | Rejection Rate | Mean Workflow Latency (ms) | Mean Solver Time (ms) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Random (masked) | 2.4403 | 0.9583 | 0.2917 | 0.0417 | 54.7843 | 46.1746 |
| B4 Chain-Aware Greedy | 6.8108 | 1.0000 | 0.0000 | 0.0000 | 17.9630 | 0.1114 |
| MAPPO (5-ep smoke) | 2.7352 | 1.0000 | 1.0000 | 0.0000 | 63.4757 | 107.3848 |
