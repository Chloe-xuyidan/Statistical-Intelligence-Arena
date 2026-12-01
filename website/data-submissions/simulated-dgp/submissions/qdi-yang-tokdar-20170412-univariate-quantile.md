# A conditional upper quantile on a family of univariate quantile planes

## Research question

- **Primary domain.** quantile
- **Keywords.**
- **Question and intended use.** How accurately can a method estimate the conditional quantile at the query below from one simulated table? This proposal evaluates point estimation.
- **Behavior under test.** The predictor slope changes with probability level. A single location shift cannot reproduce the full quantile curve.

## Study design and data source

- **Motivation and references.** Yang and Tokdar give this predictor and quantile function in the published Section 5.1, page 1113. Here the fixed query selects an upper quantile from that family. [Joint Estimation of Quantile Planes Over Arbitrary Predictor Spaces](https://doi.org/10.1080/01621459.2016.1192545)
- **Population and sampling.** Each row represents an independent draw from the specified population. The experiment uses 100 data sets of 1,000 rows. The proposed comparison uses 1000 rows per table.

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
- **Draw order and scenarios.** Apply the row law below independently, drawing predictors before conditional outcomes when present. The configuration keys, in the order used below, are `original_law_x05_tau09`.

### Structural equations

- **Structural parents.** `X -> Y`

```math
\begin{aligned}
X&\sim\mathrm{Uniform}(-1,1),\quad U\sim\mathrm{Uniform}(0,1),\quad U\perp X,\\
L(u)&=\log\{1/[u(1-u)]\},\quad t=u-1/2,\quad Q(u,x)=(3t+4t^2x)L(u),\quad Y=Q(U,X).
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`U,X,Y`$ | Latent rank, observed predictor and response | Evaluate the quantile function at an open-interval uniform rank, independently for each predictor. |
| $`L,t,Q`$ | Log factor, centered rank and conditional quantile | The intercept coefficient is 3 and the slope coefficient is 4. |

## Data-generating process and estimand

- **Estimand.** Conditional quantile. $`Q_\tau(x_0)=\inf\{y:\Pr(Y\le y\mid X=x_0)\ge\tau\}`$. Use $`x_0=0.5`$ and $`\tau=0.9`$.
- **Truth check.** Substituting $`t=0.4`$ gives $`Q(0.9,0.5)=(38/25)\log(100/9)`$.

| Scenario | Population reference |
| --- | ---: |
| `original_law_x05_tau09` | $`3.6600773251508456`$ |

## Benchmark comparison

- **Output and comparator.** Return one scalar per requested query. Estimate the quantile by the empirical inverse CDF of the neighboring responses at the requested level. Use the nearest $`k=\lceil\sqrt n\rceil`$ rows in Euclidean distance on the supplied predictor columns, breaking distance ties by input row order.
- **Scoring and replication.** Attempt 200 replicates per scenario and sample size (200 tables total). Number the 1 scenario–size combination from zero in scenario order, then ascending sample size. For combination $`c`$ and replicate $`r=0,\ldots,199`$, use seed $`100000+1000c+r`$. Give all methods the same replicate data. For each scenario and size, report bias and RMSE over successful outputs and the failure count out of 200. Count missing or nonfinite outputs as failures. Leave error undefined when all attempts fail. Report each setting separately.

## Materials and access

- **Public materials.** [Simulation package](../../../../dgp-submissions/incoming/qdi-yang-tokdar-20170412-univariate-quantile-v1.zip) (directory `.`).
- **Reproduction and protected materials.** In the package directory, use the supplied Python requirements and import `generate` from `generator.py` and `truth` from `truth.py`. Read `config.json`, select the parameter dictionary under `scenarios` for the desired key, then run `generate(config, n=128, seed=1729)` and `truth(config)`. Check the observed schema, row count and reference above. All settings needed for this check are public.
