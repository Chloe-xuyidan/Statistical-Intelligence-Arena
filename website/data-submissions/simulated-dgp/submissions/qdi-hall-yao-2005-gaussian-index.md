# The marginal upper quantile of a Gaussian single-index response

## Research question

- **Primary domain.** quantile
- **Keywords.**
- **Question and intended use.** How accurately can a method estimate the marginal population quantile at the query below from one simulated table? This proposal evaluates point estimation.
- **Behavior under test.** Integration over predictor variation adds a full unit of variance to the conditional noise variance.

## Study design and data source

- **Motivation and references.** Hall and Yao study conditional distributions in Section 4, Example 1. The marginal quantile here averages over their Gaussian predictors. [Approximating conditional distribution functions using dimension reduction](https://doi.org/10.1214/009053604000001282)
- **Population and sampling.** Each row represents an independent draw from the specified population. The study uses 200 and 400 observations. The proposed comparison uses 200, 400 rows per table.

## DAG and identification

- **Variables and causal structure.** The predictor columns precede the response. The edges describe sampling dependencies. X3 is observed and has coefficient zero.
- **DAG edges.** `X1 -> Y, X2 -> Y, X4 -> Y`
- **Assumptions.** The population quantile is identified from independent complete observations of the response.

```mermaid
flowchart LR
    X1["X1 (predictor)"]
    Y["Y (response)"]
    X2["X2 (predictor)"]
    X4["X4 (predictor)"]
    X3["X3 (inactive predictor)"]
    X1 --> Y
    X2 --> Y
    X4 --> Y
```

## Variables and data-generating process

- **Variables and observed input.** Supply one complete observation per row with columns `X1`, `X2`, `X3`, `X4`, `Y`. Provide the target query to every estimator. Random innovations and the reference value are reserved for scoring or generation.
- **Draw order and scenarios.** Apply the row law below independently, drawing predictors before conditional outcomes when present. The configuration keys, in the order used below, are `source_law_fixed_query`.

### Structural equations

- **Structural parents.** `X1 -> Y, X2 -> Y, X4 -> Y`

```math
X_1,\ldots,X_4,\epsilon\overset{\mathrm{iid}}{\sim}N(0,1),\quad L=(X_1+2X_2+3X_4)/\sqrt{14},\quad Y=L+\epsilon.
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`X_j,L`$ | Predictors and Gaussian index | The four weights are proportional to (1, 2, 0, 3). |
| $`\epsilon,Y`$ | Innovation and response | Draw a fresh standard normal innovation independently of the predictors in each row. |
| $`\Phi,z_\tau`$ | Normal CDF and quantile | $`z_\tau=\Phi^{-1}(\tau)`$ for the standard normal law. |

## Data-generating process and estimand

- **Estimand.** Marginal population quantile. $`Q_\tau=\inf\{y:F_Y(y)\ge\tau\}`$. Use $`\tau=0.9`$, integrating over the joint predictor law.
- **Truth check.** The independent index and innovation have unit variance each. Thus $`Y\sim N(0,2)`$ and the quantile is $`\sqrt2 z_{0.9}`$.

| Scenario | Population reference |
| --- | ---: |
| `source_law_fixed_query` | $`1.8123876048736471`$ |

## Benchmark comparison

- **Output and comparator.** Return one scalar per requested query. Use the empirical inverse CDF of all observed outcomes, selecting the smallest order statistic whose cumulative proportion reaches the requested level.
- **Scoring and replication.** Attempt 200 replicates per scenario and sample size (400 tables total). Number the 2 scenario–size combinations from zero in scenario order, then ascending sample size. For combination $`c`$ and replicate $`r=0,\ldots,199`$, use seed $`100000+1000c+r`$. Give all methods the same replicate data. For each scenario and size, report bias and RMSE over successful outputs and the failure count out of 200. Count missing or nonfinite outputs as failures. Leave error undefined when all attempts fail. Report each setting separately.

## Materials and access

- **Public materials.** [Simulation package 1](../../../../dgp-submissions/incoming/qdi-hall-yao-2005-gaussian-index-v1.zip) (directory `qdi-hall-yao-2005-gaussian-index-v1`). [Simulation package 2](../../../../dgp-submissions/incoming/qdi-8-mechanisms-submission-v2.zip) (directory `qdi-hall-yao-2005-gaussian-index-v2`).
- **Reproduction and protected materials.** In the package directory, use the supplied Python requirements and import `generate` from `generator.py` and `truth` from `truth.py`. Read `config.json`, select the parameter dictionary under `scenarios` for the desired key, then run `generate(config, n=128, seed=1729)` and `truth(config)`. Check the observed schema, row count and reference above. All settings needed for this check are public.
