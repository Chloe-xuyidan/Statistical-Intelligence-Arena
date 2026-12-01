# Conditional probability below a threshold in additive sine regression

## Research question

- **Primary domain.** quantile
- **Keywords.** Nonlinearity
- **Question and intended use.** How accurately can a method estimate the conditional cumulative distribution function at the query below from one simulated table? This proposal evaluates point estimation.
- **Behavior under test.** The conditional center adds four nonlinear contributions. Estimating a single linear index can discard information about the threshold probability.

## Study design and data source

- **Motivation and references.** Hall and Yao use this model in Section 4, Example 2 to study dimension reduction. Here the conditional CDF uses all four predictors. [Approximating conditional distribution functions using dimension reduction](https://doi.org/10.1214/009053604000001282)
- **Population and sampling.** Each row represents an independent draw from the specified population. Their study includes samples of 200 and 400 rows. The proposed comparison uses 200, 400 rows per table.

## DAG and identification

- **Variables and causal structure.** The predictor columns precede the response. The edges describe sampling dependencies.
- **DAG edges.** `X1 -> Y, X2 -> Y, X3 -> Y, X4 -> Y`
- **Assumptions.** The query lies in the predictor support. The specified conditional law selects the pointwise version, with local observations identifying it through continuity in the continuous predictors near the query.

```mermaid
flowchart LR
    X1["X1 (predictor)"]
    Y["Y (response)"]
    X2["X2 (predictor)"]
    X3["X3 (predictor)"]
    X4["X4 (predictor)"]
    X1 --> Y
    X2 --> Y
    X3 --> Y
    X4 --> Y
```

## Variables and data-generating process

- **Variables and observed input.** Supply one complete observation per row with columns `X1`, `X2`, `X3`, `X4`, `Y`. Provide the target query to every estimator. Random innovations and the reference value are reserved for scoring or generation.
- **Draw order and scenarios.** Apply the row law below independently, drawing predictors before conditional outcomes when present. The configuration keys, in the order used below, are `source_law_fixed_query`.

### Structural equations

- **Structural parents.** `X1 -> Y, X2 -> Y, X3 -> Y, X4 -> Y`

```math
X_1,\ldots,X_4,\epsilon\overset{\mathrm{iid}}{\sim}N(0,1),\qquad m(x)=\tfrac12\sum_{j=1}^4\sin(x_j),\qquad Y=m(X)+\epsilon.
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`X_j,m`$ | Predictors and conditional mean | Each of the four sine terms has weight 0.5. |
| $`\epsilon,Y`$ | Innovation and response | Draw a fresh standard normal innovation independently of the predictors in each row. |
| $`\Phi,z_\tau`$ | Normal CDF and quantile | $`z_\tau=\Phi^{-1}(\tau)`$ for the standard normal law. |

## Data-generating process and estimand

- **Estimand.** Conditional cumulative distribution function. $`F(y_0\mid x_0)=\Pr(Y\le y_0\mid X=x_0)`$. Use $`x_0=(0.5,0.25,-0.5,1)`$ and $`y_0=0.5`$.
- **Truth check.** Evaluate $`\Phi(0.5-m(x_0))`$. The first and third sine terms cancel.

| Scenario | Population reference |
| --- | ---: |
| `source_law_fixed_query` | $`0.4822778463878529`$ |

## Benchmark comparison

- **Output and comparator.** Return one scalar per requested query. Estimate the CDF by the fraction of neighboring responses at or below the threshold. Use the nearest $`k=\lceil\sqrt n\rceil`$ rows in Euclidean distance on the supplied predictor columns, breaking distance ties by input row order.
- **Scoring and replication.** Attempt 200 replicates per scenario and sample size (400 tables total). Number the 2 scenario–size combinations from zero in scenario order, then ascending sample size. For combination $`c`$ and replicate $`r=0,\ldots,199`$, use seed $`100000+1000c+r`$. Give all methods the same replicate data. For each scenario and size, report bias and RMSE over successful outputs and the failure count out of 200. Count missing or nonfinite outputs and probabilities outside [0, 1] as failures. Leave error undefined when all attempts fail. Report each setting separately.

## Materials and access

- **Public materials.** [Simulation package 1](../../../../dgp-submissions/incoming/qdi-hall-yao-2005-additive-sine-v1.zip) (directory `qdi-hall-yao-2005-additive-sine-v1`). [Simulation package 2](../../../../dgp-submissions/incoming/qdi-8-mechanisms-submission-v2.zip) (directory `qdi-hall-yao-2005-additive-sine-v2`).
- **Reproduction and protected materials.** In the package directory, use the supplied Python requirements and import `generate` from `generator.py` and `truth` from `truth.py`. Read `config.json`, select the parameter dictionary under `scenarios` for the desired key, then run `generate(config, n=128, seed=1729)` and `truth(config)`. Check the observed schema, row count and reference above. All settings needed for this check are public.
