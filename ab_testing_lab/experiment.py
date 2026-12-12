"""Run the preregistered Monte Carlo study and write machine-readable evidence."""

import argparse
import csv
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from .methods import adjust, cuped_theta, difference, required_per_arm, srm_pvalue
from .reporting import environment, rate, mean_interval
from .simulation import SCENARIOS, generate


def evaluate(seed, scenario):
    data, truth = generate(seed, scenario)
    keep = data.recorded
    treatment = data.assigned[keep]
    theta = cuped_theta(data.calibration_x, data.calibration_y)
    adjusted = adjust(
        data.outcome[keep], data.pre[keep], theta, data.calibration_x.mean()
    )
    observed = data.outcome[keep]
    raw = difference(observed[treatment], observed[~treatment])
    cuped = difference(adjusted[treatment], adjusted[~treatment])
    srm = srm_pvalue(int(treatment.sum()), len(treatment))
    row = {
        "seed": seed,
        "scenario": scenario,
        "truth": truth,
        "n_assigned": len(data.assigned),
        "n_recorded": int(keep.sum()),
        "srm_pvalue": srm,
        "blocked": srm < 0.001,
        "theta": theta,
        "raw": raw.to_dict(),
        "cuped": cuped.to_dict(),
    }
    if scenario == "null":
        # Exactly ten planned looks, 10% to 100%; Bonferroni uses alpha/10.
        pvalues = []
        for stop in np.linspace(400, 4000, 10, dtype=int):
            t = data.assigned[:stop]
            y = data.outcome[:stop]
            pvalues.append(difference(y[t], y[~t]).pvalue)
        row["naive_any_look"] = min(pvalues) < 0.05
        row["bonferroni_any_look"] = min(pvalues) < 0.005
    return row


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--worlds", type=int, default=1000)
    parser.add_argument("--output", type=Path, default=Path("outputs/latest"))
    args = parser.parse_args()
    if args.worlds < 2:
        parser.error("At least two independent worlds are required")
    args.output.mkdir(parents=True, exist_ok=True)
    rows = [
        evaluate(20261212 + 100000 * s + i, scenario)
        for s, scenario in enumerate(SCENARIOS)
        for i in range(args.worlds)
    ]
    summary = {}
    lines = [
        "# Executed A/B testing results",
        "",
        "All outcomes are synthetic continuous engagement scores.",
        f"Executed {len(rows):,} worlds ({args.worlds:,} per scenario), 4,000 assigned users each.",
        "",
        "| Scenario | Estimator | Bias [95% MC interval] | 95% CI coverage | Rejection rate | Mean SE | SRM block rate |",
        "|---|---|---:|---:|---:|---:|---:|",
    ]
    for scenario in SCENARIOS:
        part = [r for r in rows if r["scenario"] == scenario]
        summary[scenario] = {}
        for method in ("raw", "cuped"):
            bias = mean_interval([r[method]["effect"] - r["truth"] for r in part])
            coverage = rate(
                [r[method]["low"] <= r["truth"] <= r[method]["high"] for r in part]
            )
            rejection = rate([r[method]["pvalue"] < 0.05 for r in part])
            blocked = rate([r["blocked"] for r in part])
            se = float(np.mean([r[method]["se"] for r in part]))
            summary[scenario][method] = dict(
                bias=bias,
                coverage=coverage,
                rejection=rejection,
                mean_se=se,
                srm_block=blocked,
            )
            lines.append(
                f"| {scenario} | {method} | {bias['mean']:.3f} [{bias['low']:.3f}, {bias['high']:.3f}] | {coverage['rate']:.1%} | {rejection['rate']:.1%} | {se:.3f} | {blocked['rate']:.1%} |"
            )
    null = [r for r in rows if r["scenario"] == "null"]
    peeking = {
        "fixed_horizon": rate([r["raw"]["pvalue"] < 0.05 for r in null]),
        "naive_ten_looks": rate([r["naive_any_look"] for r in null]),
        "bonferroni_ten_looks": rate([r["bonferroni_any_look"] for r in null]),
    }
    lines += [
        "",
        "## Optional stopping stress test",
        "",
        "| Rule | Null rejection [95% Wilson MC interval] |",
        "|---|---:|",
    ]
    for name, r in peeking.items():
        lines.append(f"| {name} | {r['rate']:.1%} [{r['low']:.1%}, {r['high']:.1%}] |")
    nplan = required_per_arm(np.sqrt(1.64), 0.12)
    lines += [
        "",
        f"Normal-approximation plan: **{nplan:,} users per arm** for MDE 0.12, SD sqrt(1.64), 80% power, two-sided alpha .05.",
        "",
        "Rejection is type-I error in null/logging-loss scenarios and power in positive/weak-covariate scenarios. All rows are unconditional, including blocked runs, to expose failure rather than hide it. A blocked run is diagnostic only and must not support a rollout. SRM passing does not establish absence of logging bias.",
        "",
        "Coverage concerns per-experiment Welch intervals. MC intervals describe finite-simulation uncertainty; Wilson intervals for all rates and per-world outputs are in results.json. CUPED theta uses independent calibration data; no post-treatment covariate is used. The Bonferroni rule applies only to the ten specified looks; this is not an anytime-valid test.",
        "",
        "![Calibration and power](summary.png)",
        "",
        "See [methodology](../docs/METHODOLOGY.md) for assumptions and limitations.",
    ]
    payload = dict(
        environment=environment(),
        worlds_per_scenario=args.worlds,
        summary=summary,
        peeking=peeking,
        planned_users_per_arm=nplan,
        worlds=rows,
    )
    (args.output / "results.json").write_text(
        json.dumps(payload, indent=2, allow_nan=False) + "\n"
    )
    (args.output / "REPORT.md").write_text("\n".join(lines) + "\n")
    data, _ = generate(20261212, "positive")
    with (args.output / "example_observations.csv").open("w") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(
            ["user_id", "assigned_treatment", "pre_score", "outcome", "recorded"]
        )
        writer.writerows(
            (i, int(t), x, y, int(k))
            for i, (t, x, y, k) in enumerate(
                zip(data.assigned, data.pre, data.outcome, data.recorded)
            )
        )
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.3), constrained_layout=True)
    for j, method in enumerate(("raw", "cuped")):
        vals = [
            summary[s][method]["rejection"]["rate"]
            for s in ("null", "positive", "weak_covariate")
        ]
        axes[0].bar(
            np.arange(3) + j * 0.34,
            vals,
            0.34,
            label=method,
            color=("#64748b", "#2563eb")[j],
        )
    axes[0].set(
        xticks=np.arange(3) + 0.17,
        xticklabels=["Null", "Positive", "Weak covariate"],
        ylabel="Rejection rate",
        ylim=(0, 1),
        title="Fixed-horizon rejection / power",
    )
    axes[0].axhline(0.05, color="#ef4444", linestyle="--", linewidth=1)
    axes[0].legend(frameon=False)
    vals = list(peeking.values())
    axes[1].bar(
        ["Fixed horizon", "Naive peeking", "Bonferroni"],
        [v["rate"] for v in vals],
        color=["#64748b", "#ef4444", "#2563eb"],
    )
    axes[1].set(
        ylabel="False-positive rate", title="Ten looks at the same null experiment"
    )
    axes[1].axhline(0.05, color="#111827", linestyle="--", linewidth=1)
    fig.suptitle(
        "Synthetic A/B testing • measurement quality before rollout", fontsize=14
    )
    fig.savefig(args.output / "summary.png", dpi=160)
    plt.close(fig)
    print(f"Wrote {len(rows)} executed worlds to {args.output}")


if __name__ == "__main__":
    main()
