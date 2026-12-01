# An upper quantile under exponentially shrinking skewed noise

## Research question

- **Primary domain.** quantile
- **Keywords.** Nonlinearity; Heteroskedasticity
- **Question and intended use.** How accurately can a method estimate the conditional quantile at the query below from one simulated table? This proposal evaluates point estimation.
- **Behavior under test.** The upper-tail distance from the linear trend shrinks exponentially with the predictor.

## Study design and data source

- **Motivation and references.** Model 4 in equation (4.5) of the May 2007 discussion paper by Dette and Volgushev gives the response law and credits Yu and Jones. The linked article is the subsequent journal publication. [Non-crossing non-parametric estimates of quantile curves](https://doi.org/10.1111/j.1467-9868.2008.00651.x)
- **Population and sampling.** Each row represents an independent draw from the specified population. [Section 4.1 of the discussion paper](https://www.econstor.eu/bitstream/10419/25003/1/53475869X.PDF) uses 100 rows for a separate comparison. The model 4 description in Section 4.2 leaves its sample size unspecified. The proposed comparison uses 128 rows per table.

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
X\sim\mathrm{Uniform}(0,5),\quad E\sim\mathrm{Exp}(1),\quad E\perp X,\quad Y=2+X+e^{-X}(E-\log 2.6).
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`X,Y`$ | Predictor and response | The column `X1` spans zero to five. The unit slope and intercept 2 specify the linear trend. |
| $`E`$ | Exponential innovation | Unit rate. Subtract the natural logarithm of 2.6 before scaling. |

## Data-generating process and estimand

- **Estimand.** Conditional quantile. $`Q_\tau(x_0)=\inf\{y:\Pr(Y\le y\mid X=x_0)\ge\tau\}`$. Use $`x_0=2`$ and $`\tau=0.9`$.
- **Truth check.** The innovation quantile is $`-\log(1-\tau)`$. Substitute it for E to obtain $`4+e^{-2}\log(10/2.6)`$.

| Scenario | Population reference |
| --- | ---: |
| `source_law_fixed_query` | $`4.182306593688138`$ |

## Benchmark comparison

- **Output and comparator.** Return one scalar per requested query. Estimate the quantile by the empirical inverse CDF of the neighboring responses at the requested level. Use the nearest $`k=\lceil\sqrt n\rceil`$ rows in Euclidean distance on the supplied predictor columns, breaking distance ties by input row order.
- **Scoring and replication.** Attempt 200 replicates per scenario and sample size (200 tables total). Number the 1 scenario–size combination from zero in scenario order, then ascending sample size. For combination $`c`$ and replicate $`r=0,\ldots,199`$, use seed $`100000+1000c+r`$. Give all methods the same replicate data. For each scenario and size, report bias and RMSE over successful outputs and the failure count out of 200. Count missing or nonfinite outputs as failures. Leave error undefined when all attempts fail. Report each setting separately.

## Materials and access

- **Public materials.** [Simulation package 1](../../../../dgp-submissions/incoming/qdi-dette-volgushev-2008-exponential-scale-v1.zip) (directory `qdi-dette-volgushev-2008-exponential-scale-v1`). [Simulation package 2](../../../../dgp-submissions/incoming/qdi-8-mechanisms-submission-v2.zip) (directory `qdi-dette-volgushev-2008-exponential-scale-v2`).
- **Reproduction and protected materials.** In the package directory, use the supplied Python requirements and import `generate` from `generator.py` and `truth` from `truth.py`. Read `config.json`, select the parameter dictionary under `scenarios` for the desired key, then run `generate(config, n=128, seed=1729)` and `truth(config)`. Check the observed schema, row count and reference above. All settings needed for this check are public.
