# PRISM-SFC — Final Experimental Methodology

- **Master Config:** `experiments/phase_6_10/configs/experiment_suite.yaml`
- **Seeds:** `seeds = [42, 43, 44, 45, 46]`, `eval_seed_offset = 1000` (strict train/eval separation).
- **RL Budget:** `15` training episodes, `5` evaluation episodes/seed, `8` steps/episode.
- **Paired Statistics:** `n = 5` seeds, $t_{0.975, df=4} = 2.776$ 95% confidence intervals.
- **Raw & Processed Outputs:** `experiments/phase_6_10/raw/` and `experiments/phase_6_10/processed/`.
