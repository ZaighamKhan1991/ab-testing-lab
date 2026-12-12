# Evaluation specification — committed before the full run

## Decision and estimand
Should a fictional engagement intervention proceed to a larger validation experiment? The primary estimand is the intention-to-treat average difference in a continuous user-level engagement score at a fixed 4,000 assigned users. Each user is one independent randomization unit, with 50% Bernoulli assignment. There are no clusters, repeated users, ratio metrics, multiple primary metrics or network effects in this release.

## Frozen study
- Seed base 20261212, scenario offset 100000, world offset 0..999; 1,000 independent worlds per scenario.
- Scenarios: null (effect 0), positive (effect .12), logging_loss (effect 0, outcome-dependent loss among treated), weak_covariate (effect .12).
- Pre-period X is standard normal; outcome = 10 + beta*X + tau*T + independent standard-normal noise. Beta .8 except weak_covariate .1. Independent calibration sample has 4,000 users and the same untreated relationship; theta is estimated from this sample alone.
- Compare raw Welch difference with CUPED-adjusted Welch difference. Two-sided alpha .05 and 95% intervals. Independent calibration avoids using experiment outcomes to fit the adjustment; calibration uncertainty is assessed through repeated worlds.
- Exact binomial SRM check against .5; block interpretation at p < .001. Report assignment and recorded counts. Do not silently remove blocked worlds from estimator diagnostics.
- Under the null, additionally compare a fixed final test, naive rejection at any of ten looks, and Bonferroni alpha .005 per look. Looks are n=400,800,...,4000. No data-dependent choice of look schedule.
- Report bias, MC uncertainty, coverage, rejection rate/power, mean SE and SRM block rate. Rates include Wilson intervals. Report failure cases regardless of direction. Do not change seeds to improve results.

## Planning
Normal-approximation sample-size calculator for equal allocation and continuous independent observations. Specify SD, absolute MDE, alpha and power; return users per arm. No claim that an MDE is a guaranteed result or that statistical significance alone supports a launch.

## Sources and limitations
CUPED uses pre-treatment covariates: [Deng, Xu, Kohavi & Walker (2013)](https://ai.stanford.edu/~ronnyk/2013-02CUPEDImprovingSensitivityOfControlledExperiments.pdf). SRM is a diagnostic for assignment/recording integrity, not a bias correction: [Microsoft Research (2020)](https://www.microsoft.com/en-us/research/articles/diagnosing-sample-ratio-mismatch-in-a-b-testing/). References checked December 12, 2026; paper text/data are not redistributed.

The Bonferroni union bound protects only the specified finite family of looks. The naive-peeking path is deliberately invalid for fixed-horizon claims. This is a simulation baseline, not an experimentation platform, sequential-testing library or real product decision. Positive outcomes must also be evaluated against business thresholds, safety/quality guardrails and operational costs in a real experiment; these are not implemented here.
