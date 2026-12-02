# Lower-tail quantiles on a bivariate exponential surface

## Research question

- **Primary domain.** quantile
- **Keywords.** Interactions; Nonlinearity
- **Question and intended use.** How accurately can a method estimate the conditional quantile at the query below from one simulated table? This proposal evaluates point estimation.
- **Behavior under test.** A curved surface is held fixed while Gaussian, heavy-tailed and contaminated errors change the lower tail.

## Study design and data source

- **Motivation and references.** Li, Liu and Zhu specify the surface in Section 5.1, equation (40). The three error distributions here have fully specified scales. The source also mentions a double-exponential error without specifying its scale. [Quantile Regression in Reproducing Kernel Hilbert Spaces](https://doi.org/10.1198/016214506000000979)
- **Population and sampling.** Each row represents an independent draw from the specified population. The paper considers 50, 100, 200 and 400 observations. Predictor and noise draws are independent in this design. The proposed comparison uses 50, 100, 200, 400 rows per table.

## DAG and identification

- **Variables and causal structure.** The predictor columns precede the response. The edges describe sampling dependencies.
- **DAG edges.** `X1 -> Y, X2 -> Y`
- **Assumptions.** The query lies in the predictor support. The specified conditional law selects the pointwise version, with local observations identifying it through continuity in the continuous predictors near the query.

```mermaid
flowchart LR
    X1["X1 (predictor)"]
    Y["Y (response)"]
    X2["X2 (predictor)"]
    X1 --> Y
    X2 --> Y
```

## Variables and data-generating process

- **Variables and observed input.** Supply one complete observation per row with columns `X1`, `X2`, `Y`. Provide the target query to every estimator. Random innovations and the reference value are reserved for scoring or generation.
- **Draw order and scenarios.** Draw two independent uniform predictors and compute their common location surface. The scenario fixes the error distribution for the table. Draw fresh errors independently of the predictors and across rows.

### Structural equations

- **Structural parents.** `X1 -> Y, X2 -> Y`

```math
\begin{aligned}
X_1,X_2&\overset{\mathrm{iid}}{\sim}\mathrm{Uniform}(0,1),\quad h_{ab}(x)=\exp\{8[(x_1-a)^2+(x_2-b)^2]\},\\
m(x)&=40h_{0.5,0.5}(x)/(h_{0.2,0.7}(x)+h_{0.7,0.2}(x)),\qquad Y=m(X)+E,\\
E&\sim N(0,1),\quad t_3,\quad\text{or}\quad 0.1N(0,25)+0.9N(0,1).
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`X,h_{ab},m`$ | Predictors and location surface | All three squared-distance exponents are positive. The pairs of subscripts give their centers. |
| $`E,Y`$ | Independent innovation and response | The t distribution has three degrees of freedom and unit scale. The normal parameters 25 and 1 are variances. |

## Data-generating process and estimand

- **Estimand.** Conditional quantile. $`Q_\tau(x_0)=\inf\{y:\Pr(Y\le y\mid X=x_0)\ge\tau\}`$. Use $`x_0=(0.5,0.5)`$ and $`\tau=0.1`$.
- **Truth check.** Add the 10th percentile of each error to $`m(x_0)=20e^{-1.04}`$. For the mixture, solve $`0.1\Phi(q/5)+0.9\Phi(q)=0.1`$.

| Scenario | Independent error law | Population reference |
| --- | --- | ---: |
| `source_normal` | $`N(0,1)`$ | $`5.787542073631004`$ |
| `source_t3` | Student t with 3 degrees of freedom and unit scale | $`5.431349285479395`$ |
| `source_normal_mixture` | $`0.1\,N(0,25)+0.9\,N(0,1)`$ | $`5.582372494783503`$ |

## Benchmark comparison

- **Output and comparator.** Return one scalar per requested query. Estimate the quantile by the empirical inverse CDF of the neighboring responses at the requested level. Use the nearest $`k=\lceil\sqrt n\rceil`$ rows in Euclidean distance on the supplied predictor columns, breaking distance ties by input row order.
- **Scoring and replication.** Attempt 200 replicates per scenario and sample size (2,400 tables total). Number the 12 scenario–size combinations from zero in scenario order, then ascending sample size. For combination $`c`$ and replicate $`r=0,\ldots,199`$, use seed $`100000+1000c+r`$. Give all methods the same replicate data. For each scenario and size, report bias and RMSE over successful outputs and the failure count out of 200. Count missing or nonfinite outputs as failures. Leave error undefined when all attempts fail. Report each setting separately.

## Materials and access

- **Public materials.** [Simulation package 1](../../../../dgp-submissions/incoming/qdi-li-liu-zhu-2007-exponential-surface-v1.zip) (directory `qdi-li-liu-zhu-2007-exponential-surface-v1`). [Simulation package 2](../../../../dgp-submissions/incoming/qdi-8-mechanisms-submission-v2.zip) (directory `qdi-li-liu-zhu-2007-exponential-surface-v2`).
- **Reproduction and protected materials.** In the package directory, use the supplied Python requirements and import `generate` from `generator.py` and `truth` from `truth.py`. Read `config.json`, select the parameter dictionary under `scenarios` for the desired key, then run `generate(config, n=128, seed=1729)` and `truth(config)`. Check the observed schema, row count and reference above. All settings needed for this check are public.
