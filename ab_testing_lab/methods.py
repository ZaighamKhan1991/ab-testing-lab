"""User-level, fixed-horizon experiment analysis; no repeated-peeking guarantee."""

from dataclasses import asdict, dataclass
import math

import numpy as np
from scipy import stats


@dataclass(frozen=True)
class Estimate:
    effect: float
    se: float
    low: float
    high: float
    pvalue: float

    def to_dict(self):
        return asdict(self)


def vector(values, minimum=2):
    values = np.asarray(values, dtype=float)
    if values.ndim != 1 or len(values) < minimum or not np.isfinite(values).all():
        raise ValueError("Expected a finite one-dimensional sample of sufficient size")
    return values


def difference(treated, control, alpha=0.05):
    """Welch difference in means with a two-sided Student-t interval."""
    treated, control = vector(treated), vector(control)
    if not 0 < alpha < 1:
        raise ValueError("alpha must be between zero and one")
    vt, vc = treated.var(ddof=1) / len(treated), control.var(ddof=1) / len(control)
    variance = vt + vc
    if variance <= 0:
        raise ValueError("Inference requires nonzero sampling variance")
    df = variance**2 / (vt**2 / (len(treated) - 1) + vc**2 / (len(control) - 1))
    effect = float(treated.mean() - control.mean())
    se = float(np.sqrt(variance))
    radius = float(stats.t.ppf(1 - alpha / 2, df) * se)
    return Estimate(
        effect,
        se,
        effect - radius,
        effect + radius,
        float(2 * stats.t.sf(abs(effect / se), df)),
    )


def cuped_theta(calibration_x, calibration_y):
    """Estimate theta only on an independent, treatment-free calibration sample."""
    x, y = vector(calibration_x), vector(calibration_y)
    if x.shape != y.shape or x.var(ddof=1) <= 0:
        raise ValueError("Calibration needs aligned samples and a varying covariate")
    return float(np.cov(x, y, ddof=1)[0, 1] / x.var(ddof=1))


def adjust(outcome, pre_period, theta, calibration_mean):
    y, x = vector(outcome), vector(pre_period)
    if x.shape != y.shape or not np.isfinite([theta, calibration_mean]).all():
        raise ValueError("Adjustment inputs must be aligned and finite")
    return y - theta * (x - calibration_mean)


def srm_pvalue(treated_count, total, expected=0.5):
    if (
        isinstance(total, bool)
        or not isinstance(total, (int, np.integer))
        or not isinstance(treated_count, (int, np.integer))
        or total <= 0
        or not 0 <= treated_count <= total
        or not 0 < expected < 1
    ):
        raise ValueError("Invalid assignment counts or allocation probability")
    return float(stats.binomtest(int(treated_count), int(total), expected).pvalue)


def required_per_arm(sd, mde, power=0.8, alpha=0.05):
    """Normal approximation, continuous outcome, equal allocation, two-sided test."""
    if not np.isfinite([sd, mde, power, alpha]).all() or sd <= 0 or mde <= 0:
        raise ValueError("sd and mde must be finite and positive")
    if not 0 < power < 1 or not 0 < alpha < 1:
        raise ValueError("Invalid power or alpha")
    return math.ceil(
        2
        * sd**2
        * (stats.norm.ppf(1 - alpha / 2) + stats.norm.ppf(power)) ** 2
        / mde**2
    )
