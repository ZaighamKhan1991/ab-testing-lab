# Executed A/B testing results

All outcomes are synthetic continuous engagement scores.
Executed 4,000 worlds (1,000 per scenario), 4,000 assigned users each.

| Scenario | Estimator | Bias [95% MC interval] | 95% CI coverage | Rejection rate | Mean SE | SRM block rate |
|---|---|---:|---:|---:|---:|---:|
| null | raw | 0.000 [-0.002, 0.003] | 94.7% | 5.3% | 0.040 | 0.0% |
| null | cuped | 0.000 [-0.002, 0.002] | 95.0% | 5.0% | 0.032 | 0.0% |
| positive | raw | 0.000 [-0.002, 0.003] | 94.3% | 84.7% | 0.041 | 0.2% |
| positive | cuped | 0.000 [-0.002, 0.002] | 94.6% | 96.4% | 0.032 | 0.2% |
| logging_loss | raw | 0.215 [0.213, 0.218] | 0.1% | 99.9% | 0.042 | 99.4% |
| logging_loss | cuped | 0.131 [0.128, 0.133] | 3.3% | 96.7% | 0.033 | 99.4% |
| weak_covariate | raw | 0.002 [-0.000, 0.004] | 95.1% | 96.9% | 0.032 | 0.0% |
| weak_covariate | cuped | 0.002 [-0.000, 0.004] | 95.0% | 96.6% | 0.032 | 0.0% |

## Optional stopping stress test

| Rule | Null rejection [95% Wilson MC interval] |
|---|---:|
| fixed_horizon | 5.3% [4.1%, 6.9%] |
| naive_ten_looks | 19.1% [16.8%, 21.7%] |
| bonferroni_ten_looks | 3.3% [2.4%, 4.6%] |

Normal-approximation plan: **1,788 users per arm** for MDE 0.12, SD sqrt(1.64), 80% power, two-sided alpha .05.

Rejection is type-I error in null/logging-loss scenarios and power in positive/weak-covariate scenarios. All rows are unconditional, including blocked runs, to expose failure rather than hide it. A blocked run is diagnostic only and must not support a rollout. SRM passing does not establish absence of logging bias.

Coverage concerns per-experiment Welch intervals. MC intervals describe finite-simulation uncertainty; Wilson intervals for all rates are in results.json; per-world outputs are in worlds.json.gz. CUPED theta uses independent calibration data; no post-treatment covariate is used. The Bonferroni rule applies only to the ten specified looks; this is not an anytime-valid test.

![Calibration and power](summary.png)

See [methodology](../docs/METHODOLOGY.md) for assumptions and limitations.

Full-run source commit: `97961eeb93308055eb2ea339a7798c299b517a44`. Subsequent formatting and documentation changes do not alter the statistical procedure. Per-world archive and runtime versions: [results.json](results.json).
