# A Gaussian scale shift among 40 predictors

## Research question

- **Primary domain.** quantile
- **Keywords.** Nonlinearity; Heteroskedasticity
- **Question and intended use.** How accurately can a method estimate the conditional quantile at the query below from one simulated table? This proposal evaluates point estimation.
- **Behavior under test.** Only one of 40 predictors locates the discontinuity. The conditional median is zero on both sides, but the upper tail doubles in scale.

## Study design and data source

- **Motivation and references.** Athey, Tibshirani and Wager use this law in the right panel of Figure 2, Section 5. The fixed positive-side query selects one of their three probability levels (0.1, 0.5 and 0.9). [Generalized random forests](https://arxiv.org/abs/1610.01271v4)
- **Population and sampling.** Each row represents an independent draw from the specified population. The figure uses 2,000 observations with 39 irrelevant predictors. The proposed comparison uses 2000 rows per table.

## DAG and identification

- **Variables and causal structure.** The predictor columns precede the response. The edges describe sampling dependencies. Only X1 enters the response equation.
- **DAG edges.** `X1 -> Y`
- **Assumptions.** The query lies in the predictor support. The specified conditional law selects the pointwise version, with local observations identifying it through continuity in the continuous predictors near the query.

```mermaid
flowchart LR
    X1["X1 (predictor)"]
    Y["Y (response)"]
    X1 --> Y
```

## Variables and data-generating process

- **Variables and observed input.** Supply one complete observation per row with columns `X1` through `X40`, and `Y`. Provide the target query to every estimator. Random innovations and the reference value are reserved for scoring or generation.
- **Draw order and scenarios.** Apply the row law below independently, drawing predictors before conditional outcomes when present. The configuration keys, in the order used below, are `source_p40_q90_positive_query`.

### Structural equations

- **Structural parents.** `X1 -> Y`

```math
X_j\overset{\mathrm{iid}}{\sim}\mathrm{Uniform}(-1,1),\quad j=1,\ldots,40,\qquad \epsilon\sim N(0,1),\quad \epsilon\perp X,\qquad Y=(1+\mathbf{1}\{X_1\gt0\})\epsilon.
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`X_j`$ | Predictor | Independent uniform coordinates. Only $`X_1`$ enters the indicator. |
| $`\epsilon,Y`$ | Innovation and response | The row-specific standard normal innovation is independent of every predictor. |
| $`\Phi,z_\tau`$ | Normal CDF and quantile | $`z_\tau=\Phi^{-1}(\tau)`$ for the standard normal law. |

## Data-generating process and estimand

- **Estimand.** Conditional quantile. $`Q_\tau(x_0)=\inf\{y:\Pr(Y\le y\mid X=x_0)\ge\tau\}`$. Use $`\tau=0.9`$ and $`x_0=(0.5,0,\ldots,0)`$.
- **Truth check.** Double the standard normal 90th percentile $`z_{0.9}`$.

| Scenario | Population reference |
| --- | ---: |
| `source_p40_q90_positive_query` | $`2.5631031310892016`$ |

## Benchmark comparison

- **Output and comparator.** Return one scalar per requested query. Estimate the quantile by the empirical inverse CDF of the neighboring responses at the requested level. Use the nearest $`k=\lceil\sqrt n\rceil`$ rows in Euclidean distance on the supplied predictor columns, breaking distance ties by input row order.
- **Scoring and replication.** Attempt 200 replicates per scenario and sample size (200 tables total). Number the 1 scenario–size combination from zero in scenario order, then ascending sample size. For combination $`c`$ and replicate $`r=0,\ldots,199`$, use seed $`100000+1000c+r`$. Give all methods the same replicate data. For each scenario and size, report bias and RMSE over successful outputs and the failure count out of 200. Count missing or nonfinite outputs as failures. Leave error undefined when all attempts fail. Report each setting separately.

## Materials and access

- **Public materials.** [Simulation package](../../../../dgp-submissions/incoming/contributions.zip) (directory `contributions/qr-athey-tibshirani-wager-2019-scale-v1`).
- **Reproduction and protected materials.** In the package directory, use the supplied Python requirements and import `generate` from `generator.py` and `truth` from `truth.py`. Read `config.json`, select the parameter dictionary under `scenarios` for the desired key, then run `generate(config, n=128, seed=1729)` and `truth(config)`. Check the observed schema, row count and reference above. All settings needed for this check are public.
