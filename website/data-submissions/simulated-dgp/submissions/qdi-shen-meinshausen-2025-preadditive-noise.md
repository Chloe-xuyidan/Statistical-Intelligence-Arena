# Interior conditional medians under pre-additive Gaussian noise

## Research question

- **Primary domain.** quantile
- **Keywords.** Nonlinearity
- **Question and intended use.** How accurately can a method estimate the conditional quantile at the query below from one simulated table? This proposal evaluates point estimation.
- **Behavior under test.** Gaussian noise enters before the response transformation. The positive-part square has an atom at zero, and the printed log transformation jumps down at its breakpoint.

## Study design and data source

- **Motivation and references.** Shen and Meinshausen specify these four training laws in supplementary Table C.1. The printed log branch uses log(u) above 2. Their Python simulator uses log(1+u) there, which makes that implementation continuous. The target here is an interior median of the printed law. [Engression: extrapolation through the lens of distributional regression](https://doi.org/10.1093/jrsssb/qkae108)
- **Population and sampling.** Each row represents an independent draw from the specified population. The supplementary training sizes are 50,000 for softplus and square, and 100,000 for cubic and log. The proposed comparison uses 50,000 rows for softplus and square and 100,000 for cubic and log.

## DAG and identification

- **Variables and causal structure.** The predictor columns precede the response. The edges describe sampling dependencies.
- **DAG edges.** `X -> Y`
- **Assumptions.** The query lies in the predictor support. The specified conditional law selects the pointwise version, with local observations identifying it through continuity in the continuous predictors near the query. The generalized inverse also accommodates a point mass in the square scenario.

```mermaid
flowchart LR
    X["X (predictor)"]
    Y["Y (response)"]
    X --> Y
```

## Variables and data-generating process

- **Variables and observed input.** Supply one complete observation per row with columns `X`, `Y`. Provide the target query to every estimator. Random innovations and the reference value are reserved for scoring or generation.
- **Draw order and scenarios.** For each table use the predictor support, noise SD and transformation for the selected setting. Draw each predictor and its independent Gaussian innovation before applying the transformation to their sum.

### Structural equations

- **Structural parents.** `X -> Y`

```math
\begin{aligned}
V&=X+\eta_s,\qquad \eta_s\sim N(0,\sigma_s^2),\quad \eta_s\perp X,\qquad Y=g_s(V),\\
g_1(v)&=\log(1+e^v),\quad g_2(v)=\max(v,0)^2/2,\quad g_3(v)=v^3/3,\\
g_4(v)&=\begin{cases}(v-2)/3+\log 3&v\le2,\\ \log v&v\gt2.\end{cases}
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`X`$ | Training predictor | Uniform on $`[-2,2]`$ for softplus and cubic, and $`[0,2]`$ for square and log. |
| $`\eta_s,\sigma_s`$ | Independent Gaussian innovation | Standard deviations in scenario order are 1, 1, 1.1 and 1. |
| $`V,g_s,Y`$ | Perturbed predictor, transformation and response | The scalar predictor loading is one and the additive linear term is zero. |

## Data-generating process and estimand

- **Estimand.** Conditional quantile. $`Q_\tau(x_0)=\inf\{y:\Pr(Y\le y\mid X=x_0)\ge\tau\}`$. Use $`x_0=0.5`$ and $`\tau=0.5`$.
- **Truth check.** Softplus and cubic preserve order. The square has positive median $`1/8`$ because the zero atom has probability below $`\tfrac12`$ there. For the printed log law, $`q=\log 3-1/2\lt\log 2`$. Only the left branch contributes at q and its preimage is $`V\le0.5`$, with probability one half.

| Scenario | Training predictor support | Noise SD | Response transformation | Population reference |
| --- | --- | --- | --- | ---: |
| `softplus` | $`[-2,2]`$ | 1 | $`g_1(v)=\log(1+e^v)`$ | $`0.9740769841801067`$ |
| `square` | $`[0,2]`$ | 1 | $`g_2(v)=\max(v,0)^2/2`$ | $`0.125`$ |
| `cubic` | $`[-2,2]`$ | 1.1 | $`g_3(v)=v^3/3`$ | $`0.041666666666666664`$ |
| `log` | $`[0,2]`$ | 1 | $`g_4(v)`$ (two branches above) | $`0.5986122886681097`$ |

## Benchmark comparison

- **Output and comparator.** Return one scalar per requested query. Estimate the quantile by the empirical inverse CDF of the neighboring responses at the requested level. Use the nearest $`k=\lceil\sqrt n\rceil`$ rows in Euclidean distance on the supplied predictor columns, breaking distance ties by input row order.
- **Scoring and replication.** Attempt 200 replicates per scenario and sample size (800 tables total). Number the 4 scenario–size combinations from zero in scenario order, then ascending sample size. For combination $`c`$ and replicate $`r=0,\ldots,199`$, use seed $`100000+1000c+r`$. Give all methods the same replicate data. For each scenario and size, report bias and RMSE over successful outputs and the failure count out of 200. Count missing or nonfinite outputs as failures. Leave error undefined when all attempts fail. Report each setting separately.

## Materials and access

- **Public materials.** [Simulation package](../../../../dgp-submissions/incoming/qdi-shen-meinshausen-2025-preadditive-noise-v1.zip) (directory `.`). [Pinned author simulator](https://github.com/xwshen51/engression/blob/eb6b83b1613458b5b3547e4e44a81da4712ab581/engression-python/engression/data/simulator.py).
- **Reproduction and protected materials.** In the package directory, use the supplied Python requirements and import `generate` from `generator.py` and `truth` from `truth.py`. Read `config.json`, select the parameter dictionary under `scenarios` for the desired key, then run `generate(config, n=128, seed=1729)` and `truth(config)`. Check the observed schema, row count and reference above. All settings needed for this check are public.
