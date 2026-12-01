# A conditional upper quantile at the centroid of a triangular predictor space

## Research question

- **Primary domain.** quantile
- **Keywords.**
- **Question and intended use.** How accurately can a method estimate the conditional quantile at the query below from one simulated table? This proposal evaluates point estimation.
- **Behavior under test.** The predictors occupy a triangle, and the conditional response interpolates between two normal quantiles using a common random rank. Independent endpoint draws would change its variance.

## Study design and data source

- **Motivation and references.** Yang and Tokdar specify the triangular predictor domain and endpoint quantile planes in their published Figure 1. This fixed centroid query selects one point from the figure. [Joint Estimation of Quantile Planes Over Arbitrary Predictor Spaces](https://doi.org/10.1080/01621459.2016.1192545)
- **Population and sampling.** Each row represents an independent draw from the specified population. Their illustration has 1,000 observations. The proposed comparison uses 1000 rows per table.

## DAG and identification

- **Variables and causal structure.** The predictor columns precede the response. The edges describe sampling dependencies. The vector X denotes one jointly sampled pair of coordinates.
- **DAG edges.** `X -> Y`
- **Assumptions.** The query lies in the predictor support. The specified conditional law selects the pointwise version, with local observations identifying it through continuity in the continuous predictors near the query.

```mermaid
flowchart LR
    X["X (joint predictors)"]
    Y["Y (response)"]
    X --> Y
```

## Variables and data-generating process

- **Variables and observed input.** Supply one complete observation per row with columns `X1`, `X2`, `Y`. Provide the target query to every estimator. Random innovations and the reference value are reserved for scoring or generation.
- **Draw order and scenarios.** Apply the row law below independently, drawing predictors before conditional outcomes when present. The configuration keys, in the order used below, are `published_triangle_centroid`.

### Structural equations

- **Structural parents.** `X -> Y`

```math
\begin{aligned}
X&\sim\mathrm{Uniform}_{\mathrm{area}}\bigl(\mathrm{conv}\{(-1,1),(-1,2),(2,-1)\}\bigr),\qquad Z\sim N(0,1),\quad Z\perp X,\\
s&=X_1+X_2,\quad a=(1-s)/3,\quad b=(2+s)/3,\qquad Y=aZ+b(1+Z/5).
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`X`$ | Joint predictor | Sample two independent uniforms u,v on (0,1). When u+v exceeds 1, replace them by 1−u,1−v. Return (−1+3v,1+u−2v). |
| $`s,a,b`$ | Index and interpolation weights | The index ranges from 0 to 1. The weights sum to one. |
| $`Z,Y`$ | Shared Gaussian rank and response | Conditional mean is $`b`$ and standard deviation $`a+b/5`$. |
| $`\Phi,z_\tau`$ | Normal CDF and quantile | $`z_\tau=\Phi^{-1}(\tau)`$ for the standard normal law. |

## Data-generating process and estimand

- **Estimand.** Conditional quantile. $`Q_\tau(x_0)=\inf\{y:\Pr(Y\le y\mid X=x_0)\ge\tau\}`$. Use $`x_0=(0,2/3)`$ and $`\tau=19/20`$.
- **Truth check.** At the centroid the mean and standard deviation are $`8/9`$ and $`13/45`$. The quantile is $`8/9+(13/45)z_{0.95}`$.

| Scenario | Population reference |
| --- | ---: |
| `published_triangle_centroid` | $`1.3640688255637583`$ |

## Benchmark comparison

- **Output and comparator.** Return one scalar per requested query. Estimate the quantile by the empirical inverse CDF of the neighboring responses at the requested level. Use the nearest $`k=\lceil\sqrt n\rceil`$ rows in Euclidean distance on the supplied predictor columns, breaking distance ties by input row order.
- **Scoring and replication.** Attempt 200 replicates per scenario and sample size (200 tables total). Number the 1 scenario–size combination from zero in scenario order, then ascending sample size. For combination $`c`$ and replicate $`r=0,\ldots,199`$, use seed $`100000+1000c+r`$. Give all methods the same replicate data. For each scenario and size, report bias and RMSE over successful outputs and the failure count out of 200. Count missing or nonfinite outputs as failures. Leave error undefined when all attempts fail. Report each setting separately.

## Materials and access

- **Public materials.** [Simulation package](../../../../dgp-submissions/incoming/qdi-yang-tokdar-2017-triangular-quantile-v1.zip) (directory `.`).
- **Reproduction and protected materials.** In the package directory, use the supplied Python requirements and import `generate` from `generator.py` and `truth` from `truth.py`. Read `config.json`, select the parameter dictionary under `scenarios` for the desired key, then run `generate(config, n=128, seed=1729)` and `truth(config)`. Check the observed schema, row count and reference above. All settings needed for this check are public.
