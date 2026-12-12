"""Fictional continuous engagement score; truth never enters the estimators."""

from dataclasses import dataclass

import numpy as np


SCENARIOS = ("null", "positive", "logging_loss", "weak_covariate")


@dataclass(frozen=True)
class Observed:
    assigned: np.ndarray
    pre: np.ndarray
    outcome: np.ndarray
    calibration_x: np.ndarray
    calibration_y: np.ndarray
    recorded: np.ndarray


def generate(seed, scenario, n=4000):
    if scenario not in SCENARIOS or n < 100:
        raise ValueError("Unknown scenario or insufficient users")
    rng = np.random.default_rng(seed)
    beta = 0.1 if scenario == "weak_covariate" else 0.8
    tau = 0.0 if scenario in ("null", "logging_loss") else 0.12
    cx = rng.normal(size=n)
    cy = 10 + beta * cx + rng.normal(size=n)
    x = rng.normal(size=n)
    assigned = rng.random(n) < 0.5
    y = 10 + beta * x + tau * assigned + rng.normal(size=n)
    recorded = np.ones(n, dtype=bool)
    if scenario == "logging_loss":
        # Biased telemetry: lose 35% of low-outcome treated users.
        recorded = ~(assigned & (y < 10) & (rng.random(n) < 0.35))
    return Observed(assigned, x, y, cx, cy, recorded), tau
