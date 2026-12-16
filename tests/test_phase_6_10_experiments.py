from __future__ import annotations

import json
import pathlib

from experiments.phase_6_10.runners.run_all import paired_summary


def test_paired_summary_statistics() -> None:
    res = paired_summary([20.0, 22.0, 24.0, 26.0, 28.0], [18.0, 18.0, 18.0, 18.0, 18.0])
    assert res["n"] == 5.0
    assert res["mean_diff"] == 6.0
    assert res["ci95_low"] < res["mean_diff"] < res["ci95_high"]


def test_phase_6_10_config_exists() -> None:
    p = pathlib.Path("experiments/phase_6_10/configs/experiment_suite.yaml")
    assert p.exists()
