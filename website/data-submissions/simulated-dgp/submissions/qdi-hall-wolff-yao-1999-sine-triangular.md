# Conditional probability under sine regression with triangular noise

## Research question

- **Primary domain.** quantile
- **Keywords.** Nonlinearity
- **Question and intended use.** How accurately can a method estimate the conditional cumulative distribution function at the query below from one simulated table? This proposal evaluates point estimation.
- **Behavior under test.** Both predictor density and conditional response density decrease toward their support boundaries. A Gaussian approximation misses the finite residual support.

## Study design and data source

- **Motivation and references.** Hall, Wolff and Yao specify this design in Section 3.1, Example 1. Their frequency is the decimal 3.1416. The threshold 1 selects a scalar from their conditional distribution at 0.1. [Methods for Estimating a Conditional Distribution Function](https://doi.org/10.1080/01621459.1999.10473832)
- **Population and sampling.** Each row represents an independent draw from the specified population. The published simulation uses 600 observations per table. The proposed comparison uses 600 rows per table.

## DAG and identification

- **Variables and causal structure.** The predictor columns precede the response. The edges describe sampling dependencies.
- **DAG edges.** `X -> Y`
- **Assumptions.** The query lies in the predictor support. The specified conditional law selects the pointwise version, with local observations identifying it through continuity in the continuous predictors near the query.

```mermaid
flowchart LR
    X["X (predictor)"]
    Y["Y (response)"]
    X --> Y
```

## Variables and data-generating process

- **Variables and observed input.** Supply one complete observation per row with columns `X`, `Y`. Provide the target query to every estimator. Random innovations and the reference value are reserved for scoring or generation.
- **Draw order and scenarios.** Apply the row law below independently, drawing predictors before conditional outcomes when present. The configuration keys, in the order used below, are `original_mechanism_fixed_cdf`.

### Structural equations

- **Structural parents.** `X -> Y`

```math
U_1,\ldots,U_4\overset{\mathrm{iid}}{\sim}\mathrm{Uniform}(0,1),\quad X=U_1-U_2,\quad E=U_3-U_4,\quad Y=2\sin(3.1416X)+E.
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`U_j,X,E`$ | Latent uniform draws, predictor and innovation | The two differences are independent with density $`1-\lvert u\rvert`$ on $`[-1,1]`$. |
| $`Y`$ | Response | Amplitude 2 and unit noise scale are fixed. |

## Data-generating process and estimand

- **Estimand.** Conditional cumulative distribution function. $`F(y_0\mid x_0)=\Pr(Y\le y_0\mid X=x_0)`$. Use $`x_0=0.1`$ and $`y_0=1`$.
- **Truth check.** The residual threshold $`t=1-2\sin(0.31416)`$ lies between zero and one. Integrating the triangular density gives $`1-(1-t)^2/2`$.

| Scenario | Population reference |
| --- | ---: |
| `original_mechanism_fixed_cdf` | $`0.8090161307517588`$ |

## Benchmark comparison

- **Output and comparator.** Return one scalar per requested query. Estimate the CDF by the fraction of neighboring responses at or below the threshold. Use the nearest $`k=\lceil\sqrt n\rceil`$ rows in Euclidean distance on the supplied predictor columns, breaking distance ties by input row order.
- **Scoring and replication.** Attempt 200 replicates per scenario and sample size (200 tables total). Number the 1 scenario–size combination from zero in scenario order, then ascending sample size. For combination $`c`$ and replicate $`r=0,\ldots,199`$, use seed $`100000+1000c+r`$. Give all methods the same replicate data. For each scenario and size, report bias and RMSE over successful outputs and the failure count out of 200. Count missing or nonfinite outputs and probabilities outside [0, 1] as failures. Leave error undefined when all attempts fail. Report each setting separately.

## Materials and access

- **Public materials.** [Simulation package](../../../../dgp-submissions/incoming/qdi-hall-wolff-yao-1999-sine-triangular-v1.zip) (directory `.`).
- **Reproduction and protected materials.** In the package directory, use the supplied Python requirements and import `generate` from `generator.py` and `truth` from `truth.py`. Read `config.json`, select the parameter dictionary under `scenarios` for the desired key, then run `generate(config, n=128, seed=1729)` and `truth(config)`. Check the observed schema, row count and reference above. All settings needed for this check are public.
