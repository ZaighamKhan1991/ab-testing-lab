# A/B Testing Lab

[![Reproducibility checks](https://github.com/ZaighamKhan1991/ab-testing-lab/actions/workflows/checks.yml/badge.svg)](https://github.com/ZaighamKhan1991/ab-testing-lab/actions/workflows/checks.yml)

**Would this experiment survive a measurement-quality review?**

A reproducible synthetic study of fixed-horizon experiment design and analysis. Compares raw difference-in-means with CUPED, measures calibration and power, and exposes how telemetry loss and repeated peeking can produce misleading wins.

[Executed results](docs/RESULTS.md) · [Evaluation specification](docs/METHODOLOGY.md) · [Contribution boundaries](docs/CONTRIBUTIONS.md)

![Study results](docs/summary.png)

## What the executed study found

Across 4,000 synthetic worlds, CUPED raised rejection power in the positive-effect scenario from **84.7% to 96.4%**. Under the null, ten naive looks produced **19.1%** false positives versus **5.3%** at the fixed horizon; the finite Bonferroni rule produced **3.3%**. Outcome-dependent logging loss created severe bias even with CUPED, and the SRM diagnostic blocked **99.4%** of those corrupted runs.

## What is implemented

- Sample-size planning for an absolute minimum detectable effect on a continuous user-level metric.
- Independent calibration data for CUPED; pre-treatment covariates only.
- Welch confidence intervals and exact binomial sample-ratio-mismatch checks.
- Four scenarios: null, positive effect, biased logging loss and a weak covariate.
- Ten planned interim looks compare naive peeking with a finite Bonferroni correction.

## Run locally

Python 3.11+; no API keys, external data, cloud service or paid tooling.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-lock.txt
python -m pip install .
python -m unittest discover -s tests -v
python -m ab_testing_lab.experiment
```

Read `outputs/latest/REPORT.md`. The same directory contains all per-world results, a chart and an example observation table. For a quick execution check use `--worlds 5`; this is not the committed full benchmark. Full run configuration and versions are recorded in [results.json](docs/results.json); [worlds.json.gz](docs/worlds.json.gz) retains every executed world. Example [observations](docs/example_observations.csv) are wholly fictional.

The evaluation specification was committed before the full run. Reproduce with the recorded dependency versions; minor numerical differences across platforms are possible. CI checks lint, formatting and methods, then runs a five-world-per-scenario smoke experiment on Linux. A Dockerfile is supplied; local Docker execution has not been verified.

## Design

```mermaid
flowchart LR
  A[Independent calibration sample] --> B[Fit CUPED theta]
  C[Randomized synthetic users] --> D[Assignment / logging checks]
  D --> E[Raw and adjusted fixed-horizon tests]
  B --> E
  E --> F[Bias, coverage, power, SRM]
  C --> G[Ten-look optional stopping stress test]
```

`simulation.py` defines observations and truth. `methods.py` receives only estimator inputs. `experiment.py` evaluates results against truth and writes the report. Tests include independent reference or hand calculations, input contracts, reproducibility and temporal/assignment boundaries.

## Interpretation and limits

The example uses independent users and a continuous score. It does not implement ratio metrics, cluster randomization, business guardrails or an anytime-valid test. SRM is a diagnostic, not a correction. Blocked runs remain in the simulation report to show the failure, and must not support a launch.

All numbers are **executed synthetic results**, not evidence of realized employer or business impact. This independent implementation was developed with Codex assistance. It does not imply sole manual authorship or production deployment. Original project code is MIT licensed; dependencies and cited sources retain their own rights. No employer data, documents or code are included.

## Interview walkthrough

Explain the randomization unit and ITT estimand; how CUPED reduces variance without changing the target; why a p-value below .05 after repeated peeking is misleading; and why missing telemetry can invalidate an otherwise correct test.

Start with the decision, define the estimand, justify the assumptions, inspect the failure scenario, and describe the next real-world validation step. The goal is a defensible measurement decision.
