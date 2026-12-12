"""Monte Carlo summaries; intervals describe simulation error, not business certainty."""

import platform
from importlib.metadata import version
import numpy as np
from scipy import stats


def environment():
    return {
        "python": platform.python_version(),
        **{p: version(p) for p in ("numpy", "scipy", "matplotlib")},
    }


def mean_interval(values):
    x = np.asarray(values, dtype=float)
    if len(x) < 2 or not np.isfinite(x).all():
        raise ValueError("Need at least two finite independent worlds")
    mean, se = float(x.mean()), float(x.std(ddof=1) / np.sqrt(len(x)))
    radius = float(stats.t.ppf(0.975, len(x) - 1) * se)
    return dict(mean=mean, se=se, low=mean - radius, high=mean + radius, n=len(x))


def rate(flags):
    n, count = len(flags), int(np.sum(flags))
    if n < 1:
        raise ValueError("Empty simulation")
    p, z = count / n, float(stats.norm.ppf(0.975))
    denominator = 1 + z * z / n
    center = (p + z * z / (2 * n)) / denominator
    radius = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denominator
    return dict(
        rate=p,
        low=float(center - radius),
        high=float(center + radius),
        count=count,
        n=n,
    )
