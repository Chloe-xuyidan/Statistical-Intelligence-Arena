# Median and upper quantile with correlated active predictors and mixture noise

## Research question

- **Primary domain.** quantile
- **Keywords.**
- **Question and intended use.** How accurately can a method estimate the conditional quantile at the query below from one simulated table? This proposal evaluates point estimation.
- **Behavior under test.** A symmetric mixture leaves the conditional median at the linear signal while increasing the upper-tail distance. Both queries use exactly the same active-coordinate law.

## Study design and data source

- **Motivation and references.** Tan, Wang and Zhou use a 1,000-dimensional Gaussian design in Section 5 of the September 2021 preprint. Marginalizing 990 null coordinates preserves the ten active coefficients and their joint covariance. This design evaluates conditional prediction with the active coordinates supplied. [High-Dimensional Quantile Regression: Convolution Smoothing and Concave Regularization](https://doi.org/10.1111/rssb.12485)
- **Population and sampling.** Each row represents an independent draw from the specified population. The source uses 500 observations across 100 replicates. The proposal specifies independent noise and predictors. The proposed comparison uses 500 rows per table.

## DAG and identification

- **Variables and causal structure.** The predictor columns precede the response. The edges describe sampling dependencies. W denotes the joint draw of ten correlated coordinates.
- **DAG edges.** `W -> Y`
- **Assumptions.** The query lies in the predictor support. The specified conditional law selects the pointwise version, with local observations identifying it through continuity in the continuous predictors near the query.

```mermaid
flowchart LR
    W["W (correlated predictors)"]
    Y["Y (response)"]
    W --> Y
```

## Variables and data-generating process

- **Variables and observed input.** Supply one complete observation per row with columns `W1` through `W10`, and `Y`. Provide the target query to every estimator. Random innovations and the reference value are reserved for scoring or generation.
- **Draw order and scenarios.** Draw the correlated predictors and an independent mixture innovation for each row, then add the linear predictor. The two settings use the same data law and conditioning vector. They ask for different quantile levels.

### Structural equations

- **Structural parents.** `W -> Y`

```math
\begin{aligned}
A_j&=2j-1,\quad j=1,\ldots,10,\qquad W\sim N_{10}(0,\Sigma),\quad \Sigma_{jk}=0.7^{\lvert A_j-A_k\rvert}=0.49^{\lvert j-k\rvert},\\
b&=(1.8,1.6,1.4,1.2,1,-1,-1.2,-1.4,-1.6,-1.8),\\
B&\sim\mathrm{Bernoulli}(0.7),\quad U\sim N(0,1),\quad E=(B+5(1-B))U,\qquad Y=b^\top W+E .
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`A_j,W,\Sigma`$ | Parent indices, retained predictors and covariance | Columns `W1` through `W10` correspond to odd parent indices 1 through 19. |
| $`B,U,E`$ | Latent selector, standard normal and mixture error | B, U and W are mutually independent. The mixture component variances are 1 and 25. |
| $`b,Y`$ | Coefficients and response | The intercept is zero. Each coefficient multiplies its corresponding retained predictor. |

## Data-generating process and estimand

- **Estimand.** Conditional quantile. $`Q_\tau(x_0)=\inf\{y:\Pr(Y\le y\mid W=w_0)\ge\tau\}`$. Use $`w_0=(1,0,\ldots,0)`$ as the conditioning vector at $`\tau\in\{0.5,0.9\}`$.
- **Truth check.** Solve $`0.7\Phi(q)+0.3\Phi(q/5)=\tau`$ and add $`b^\top w_0=1.8`$. Symmetry makes the median exactly 1.8. The numerical references below include the root solver’s roundoff.

| Scenario | Quantile level $`\tau`$ | Population reference |
| --- | --- | ---: |
| `q50-active10-mixture` | 0.5 | $`1.7999999999997158`$ |
| `q90-active10-mixture` | 0.9 | $`4.2114834571051345`$ |

## Benchmark comparison

- **Output and comparator.** Return one scalar per requested query. Estimate the quantile by the empirical inverse CDF of the neighboring responses at the requested level. Use the nearest $`k=\lceil\sqrt n\rceil`$ rows in Euclidean distance on the supplied predictor columns, breaking distance ties by input row order.
- **Scoring and replication.** Attempt 200 replicate pairs (400 query evaluations). Use seed $`100000+r`$ for replicate $`r=0,\ldots,199`$. Evaluate the median and 90th percentile on the same 500-row table. Give all methods the same replicate data. For each scenario and size, report bias and RMSE over successful outputs and the failure count out of 200. Count missing or nonfinite outputs as failures. Leave error undefined when all attempts fail. Report each setting separately.

## Materials and access

- **Public materials.** [Simulation package](../../../../dgp-submissions/incoming/qdi-tan-wang-zhou-20220201-gaussian-mixture-v1-20261027.zip) (directory `.`). [Section 5 of the source preprint](https://arxiv.org/abs/2109.05640v1).
- **Reproduction and protected materials.** In the package directory, use the supplied Python requirements and import `generate` from `generator.py` and `truth` from `truth.py`. Read `config.json`, select the parameter dictionary under `scenarios` for the desired key, then run `generate(config, n=128, seed=1729)` and `truth(config)`. Check the observed schema, row count and reference above. All settings needed for this check are public.
