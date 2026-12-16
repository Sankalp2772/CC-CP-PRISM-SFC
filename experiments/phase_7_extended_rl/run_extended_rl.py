"""Extended 200-episode RL training for MAPPO and CentralizedPPO."""

from __future__ import annotations

import json
import pathlib

from src.rl.centralized_training import train_centralized_ppo
from src.rl.common_evaluation import evaluate_method
from src.rl.checkpoint import save_mappo_checkpoint
from src.rl.training import train_mappo_smoke


def main() -> None:
    out_dir = pathlib.Path("experiments/phase_7_extended_rl")
    ckpt_dir = out_dir / "checkpoints"
    ckpt_dir.mkdir(parents=True, exist_ok=True)

    episodes = 200
    max_steps = 8
    seed = 42
    eval_seed = 1042

    mappo, m_hist, m_time = train_mappo_smoke(episodes=episodes, max_steps=max_steps, seed=seed)
    cppo, c_hist, c_time = train_centralized_ppo(episodes=episodes, max_steps=max_steps, seed=seed)

    save_mappo_checkpoint(mappo, ckpt_dir / "mappo_200ep.pt")
    cppo.save_checkpoint(ckpt_dir / "cppo_200ep.pt")

    results = {
        "episodes": episodes,
        "seed": seed,
        "eval_seed": eval_seed,
        "mappo_train_time_s": m_time,
        "cppo_train_time_s": c_time,
        "mappo_final_train_reward": m_hist[-1]["episode_reward"],
        "cppo_final_train_reward": c_hist[-1]["episode_reward"],
        "B4": evaluate_method("B4", episodes=10, max_steps=max_steps, seed=eval_seed),
        "MAPPO_det": evaluate_method("MAPPO", agent=mappo, episodes=10, max_steps=max_steps, seed=eval_seed, deterministic=True),
        "CentralizedPPO_det": evaluate_method("CentralizedPPO", agent=cppo, episodes=10, max_steps=max_steps, seed=eval_seed, deterministic=True),
    }
    (out_dir / "results.json").write_text(json.dumps(results, indent=2))
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
