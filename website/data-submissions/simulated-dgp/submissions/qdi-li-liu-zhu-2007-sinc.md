# An upper conditional quantile on a sinc curve

## Research question

- **Primary domain.** quantile
- **Keywords.** Nonlinearity
- **Question and intended use.** How accurately can a method estimate the conditional quantile at the query below from one simulated table? This proposal evaluates point estimation.
- **Behavior under test.** The conditional mean oscillates and has a removable singularity at zero.

## Study design and data source

- **Motivation and references.** Li, Liu and Zhu introduce the sinc simulation in their Section 1 solution-path illustration. The benchmark uses a fixed upper quantile on this curve. [Quantile Regression in Reproducing Kernel Hilbert Spaces](https://doi.org/10.1198/016214506000000979)
- **Population and sampling.** Each row represents an independent draw from the specified population. The source illustration contains six observations. The proposed comparison uses 6 rows per table.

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
X\sim\mathrm{Uniform}(-2,2),\quad h(x)=\sin(\pi x)/(\pi x)\ (x\ne0),\quad h(0)=1,\quad Y=h(X)+0.2\epsilon.
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`X,h`$ | Predictor and normalized sinc function | The observed predictor is `X1`. The value at zero is defined by continuity. |
| $`\epsilon,Y`$ | Innovation and response | Draw a fresh standard normal innovation independently of the predictors in each row. |
| $`\Phi,z_\tau`$ | Normal CDF and quantile | $`z_\tau=\Phi^{-1}(\tau)`$ for the standard normal law. |

## Data-generating process and estimand

- **Estimand.** Conditional quantile. $`Q_\tau(x_0)=\inf\{y:\Pr(Y\le y\mid X=x_0)\ge\tau\}`$. Use $`x_0=0.5`$ and $`\tau=0.9`$.
- **Truth check.** The location is $`2/\pi`$. Add $`0.2z_{0.9}`$ for the upper quantile.

| Scenario | Population reference |
| --- | ---: |
| `source_law_fixed_query` | $`0.8929300854765015`$ |

## Benchmark comparison

- **Output and comparator.** Return one scalar per requested query. Estimate the quantile by the empirical inverse CDF of the neighboring responses at the requested level. Use the nearest $`k=\lceil\sqrt n\rceil`$ rows in Euclidean distance on the supplied predictor columns, breaking distance ties by input row order.
- **Scoring and replication.** Attempt 200 replicates per scenario and sample size (200 tables total). Number the 1 scenario–size combination from zero in scenario order, then ascending sample size. For combination $`c`$ and replicate $`r=0,\ldots,199`$, use seed $`100000+1000c+r`$. Give all methods the same replicate data. For each scenario and size, report bias and RMSE over successful outputs and the failure count out of 200. Count missing or nonfinite outputs as failures. Leave error undefined when all attempts fail. Report each setting separately.

## Materials and access

- **Public materials.** [Simulation package 1](../../../../dgp-submissions/incoming/qdi-li-liu-zhu-2007-sinc-v1.zip) (directory `qdi-li-liu-zhu-2007-sinc-v1`). [Simulation package 2](../../../../dgp-submissions/incoming/qdi-8-mechanisms-submission-v2.zip) (directory `qdi-li-liu-zhu-2007-sinc-v2`).
- **Reproduction and protected materials.** In the package directory, use the supplied Python requirements and import `generate` from `generator.py` and `truth` from `truth.py`. Read `config.json`, select the parameter dictionary under `scenarios` for the desired key, then run `generate(config, n=128, seed=1729)` and `truth(config)`. Check the observed schema, row count and reference above. All settings needed for this check are public.
