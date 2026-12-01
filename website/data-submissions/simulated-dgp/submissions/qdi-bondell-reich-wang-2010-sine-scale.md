# A sinusoidal scale in Gaussian quantile regression

## Research question

- **Primary domain.** quantile
- **Keywords.** Nonlinearity; Heteroskedasticity
- **Question and intended use.** How accurately can a method estimate the conditional quantile at the query below from one simulated table? This proposal evaluates point estimation.
- **Behavior under test.** The sine term changes conditional dispersion around a linear mean, bending the upper quantile.

## Study design and data source

- **Motivation and references.** Bondell, Reich and Wang define the location–scale equation in Section 4.2, Example 5. Its noise multiplier is the conditional standard deviation. The point query is specified here. [Noncrossing quantile regression curve estimation](https://doi.org/10.1093/biomet/asq048)
- **Population and sampling.** Each row represents an independent draw from the specified population. The example uses 100 observations. The proposed comparison uses 100 rows per table.

## DAG and identification

- **Variables and causal structure.** The predictor columns precede the response. The edges describe sampling dependencies.
- **DAG edges.** `X1 -> Y`
- **Assumptions.** The query lies in the predictor support. The specified conditional law selects the pointwise version, with local observations identifying it through continuity in the continuous predictors near the query.

```mermaid
flowchart LR
    X1["X1 (predictor)"]
    Y["Y (response)"]
    X1 --> Y
```

## Variables and data-generating process

- **Variables and observed input.** Supply one complete observation per row with columns `X1`, `Y`. Provide the target query to every estimator. Random innovations and the reference value are reserved for scoring or generation.
- **Draw order and scenarios.** Apply the row law below independently, drawing predictors before conditional outcomes when present. The configuration keys, in the order used below, are `source_law_fixed_query`.

### Structural equations

- **Structural parents.** `X1 -> Y`

```math
X\sim\mathrm{Uniform}(0,1),\quad h(x)=0.5+2x+\sin(2\pi x-0.5),\qquad Y=3X+h(X)\epsilon.
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`X,h`$ | Predictor and sinusoidal function | X is the column `X1`. The phase shift is −0.5 radians. |
| $`\epsilon,Y`$ | Innovation and response | Draw a fresh standard normal innovation independently of the predictors in each row. |
| $`\Phi,z_\tau`$ | Normal CDF and quantile | $`z_\tau=\Phi^{-1}(\tau)`$ for the standard normal law. |

## Data-generating process and estimand

- **Estimand.** Conditional quantile. $`Q_\tau(x_0)=\inf\{y:\Pr(Y\le y\mid X=x_0)\ge\tau\}`$. Use $`x_0=0.5`$ and $`\tau=0.9`$.
- **Truth check.** At the query $`h(0.5)=1.5+\sin(0.5)`$. The quantile equals $`1.5+h(0.5)z_{0.9}`$.

| Scenario | Population reference |
| --- | ---: |
| `source_law_fixed_query` | $`4.036735897877181`$ |

## Benchmark comparison

- **Output and comparator.** Return one scalar per requested query. Estimate the quantile by the empirical inverse CDF of the neighboring responses at the requested level. Use the nearest $`k=\lceil\sqrt n\rceil`$ rows in Euclidean distance on the supplied predictor columns, breaking distance ties by input row order.
- **Scoring and replication.** Attempt 200 replicates per scenario and sample size (200 tables total). Number the 1 scenario–size combination from zero in scenario order, then ascending sample size. For combination $`c`$ and replicate $`r=0,\ldots,199`$, use seed $`100000+1000c+r`$. Give all methods the same replicate data. For each scenario and size, report bias and RMSE over successful outputs and the failure count out of 200. Count missing or nonfinite outputs as failures. Leave error undefined when all attempts fail. Report each setting separately.

## Materials and access

- **Public materials.** [Simulation package 1](../../../../dgp-submissions/incoming/qdi-bondell-reich-wang-2010-sine-scale-v1.zip) (directory `qdi-bondell-reich-wang-2010-sine-scale-v1`). [Simulation package 2](../../../../dgp-submissions/incoming/qdi-8-mechanisms-submission-v2.zip) (directory `qdi-bondell-reich-wang-2010-sine-scale-v2`).
- **Reproduction and protected materials.** In the package directory, use the supplied Python requirements and import `generate` from `generator.py` and `truth` from `truth.py`. Read `config.json`, select the parameter dictionary under `scenarios` for the desired key, then run `generate(config, n=128, seed=1729)` and `truth(config)`. Check the observed schema, row count and reference above. All settings needed for this check are public.
