# A marginal upper quantile of a bounded cubic distribution

## Research question

- **Primary domain.** quantile
- **Keywords.** Nonlinearity
- **Question and intended use.** How accurately can a method estimate the marginal population quantile at the query below from one simulated table? This proposal evaluates point estimation.
- **Behavior under test.** Fifty and 500 observations from the same bounded asymmetric distribution isolate sample-size effects in the upper tail.

## Study design and data source

- **Motivation and references.** Fong and Yiu give the cubic quantile function in Section 7.1. Their script interpolates the function on an interior grid spaced by 0.005, extending the endpoint values into the tails. The analytic function here gives a continuous distribution across its full support. [Bayesian quantile estimation and regression with martingale posteriors](https://doi.org/10.1093/jrsssb/qkaf080)
- **Population and sampling.** Each row represents an independent draw from the specified population. Both sample sizes come from the paper. The author script uses nested samples at seed 2024. The comparison pairs sample sizes using the first 50 rows of each 500-row table. The proposed comparison uses 50 and 500 rows in the respective scenarios.

## DAG and identification

- **Variables and causal structure.** The response is the sole observed variable.
- **DAG edges.** `none`
- **Assumptions.** The population quantile is identified from independent complete observations of the response.

```mermaid
flowchart LR
    Y["Y (response)"]
```

## Variables and data-generating process

- **Variables and observed input.** Supply one complete observation per row with columns `Y`. Provide the target query to every estimator. Random innovations and the reference value are reserved for scoring or generation.
- **Draw order and scenarios.** Generate every response from the same cubic transform of a uniform rank. The two settings use the same reference quantile and differ in the number of rows.

### Structural equations

- **Structural parents.** `none`

```math
U\sim\mathrm{Uniform}(0,1),\quad Q(u)=4(u-0.4)^3+0.2u,\quad Y=Q(U),\qquad Q'(u)=12(u-0.4)^2+0.2.
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`U,Q`$ | Unobserved rank and quantile function | One independent uniform rank determines each response. |
| $`Y`$ | Observed response | Support closure $`[Q(0),Q(1)]=[-0.256,1.064]`$. |

## Data-generating process and estimand

- **Estimand.** Marginal population quantile. $`Q_\tau=\inf\{y:F_Y(y)\ge\tau\}`$. Use $`\tau=0.9`$ at both sample sizes.
- **Truth check.** Since $`Q'(u)\ge0.2`$, direct substitution of $`\tfrac9{10}`$ yields exactly $`17/25`$.

| Scenario | Rows per table | Population reference |
| --- | --- | ---: |
| `original_n50` | 50 | $`0.68`$ |
| `original_n500` | 500 | $`0.68`$ |

## Benchmark comparison

- **Output and comparator.** Return one scalar per requested query. Use the empirical inverse CDF of all observed outcomes, selecting the smallest order statistic whose cumulative proportion reaches the requested level.
- **Scoring and replication.** Attempt 200 replicate pairs (400 query evaluations). Use seed $`100000+r`$ for replicate $`r=0,\ldots,199`$. Generate 500 rows and score each method on both the full table and its 50-row prefix. Give all methods the same replicate data. For each scenario and size, report bias and RMSE over successful outputs and the failure count out of 200. Count missing or nonfinite outputs as failures. Leave error undefined when all attempts fail. Report each setting separately.

## Materials and access

- **Public materials.** [Simulation package](../../../../dgp-submissions/incoming/qdi-fong-yiu-2026-cubic-quantile-v1.zip) (directory `.`). [Author simulation script](https://github.com/edfong/qmp/blob/a779aef7ce40d6403e006c65b5177603cebd4758/run_scripts/7.1_sim_qmp.py).
- **Reproduction and protected materials.** In the package directory, use the supplied Python requirements and import `generate` from `generator.py` and `truth` from `truth.py`. Read `config.json`, select the parameter dictionary under `scenarios` for the desired key, then run `generate(config, n=128, seed=1729)` and `truth(config)`. Check the observed schema, row count and reference above. All settings needed for this check are public.
