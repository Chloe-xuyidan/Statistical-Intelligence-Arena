# Conditional count probability with a clipped Poisson rate

## Research question

- **Primary domain.** quantile
- **Keywords.** Nonlinearity
- **Question and intended use.** How accurately can a method estimate the conditional cumulative distribution function at the query below from one simulated table? This proposal evaluates point estimation.
- **Behavior under test.** Clipping produces flat conditional distributions at both ends of the predictor range. The response remains integer-valued at the evaluation threshold.

## Study design and data source

- **Motivation and references.** Henzi, Ziegel and Gneiting specify the count model in Section 4, equation (26). This case follows the published unjittered count law. The author R script jitters training predictors and outcomes by independent uniforms of half-width one millionth. [Isotonic Distributional Regression](https://doi.org/10.1111/rssb.12450)
- **Population and sampling.** Each row represents an independent draw from the specified population. The source uses 500 replications and training sizes 500, 1,000, 2,000 and 4,000, with validation samples of 5,000. The proposed comparison uses 500, 1000, 2000, 4000 rows per table.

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
- **Draw order and scenarios.** Apply the row law below independently, drawing predictors before conditional outcomes when present. The configuration keys, in the order used below, are `original_poisson_qdi`.

### Structural equations

- **Structural parents.** `X -> Y`

```math
X\sim\mathrm{Uniform}(0,10),\quad \lambda(x)=\min(6,\max(1,x)),\qquad Y\mid X=x\sim\mathrm{Poisson}(\lambda(x)).
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`X,\lambda`$ | Predictor and count rate | Rate equals the predictor between 1 and 6, with plateaus outside. |
| $`Y`$ | Count | Observed nonnegative integer outcome. |

## Data-generating process and estimand

- **Estimand.** Conditional cumulative distribution function. $`F(y_0\mid x_0)=\Pr(Y\le y_0\mid X=x_0)`$. Use $`x_0=5`$ and $`y_0=3`$.
- **Truth check.** Sum the four Poisson masses, $`e^{-5}\sum_{j=0}^3 5^j/j!`$. The outcome equal to three counts toward the event.

| Scenario | Population reference |
| --- | ---: |
| `original_poisson_qdi` | $`0.2650259152973617`$ |

## Benchmark comparison

- **Output and comparator.** Return one scalar per requested query. Estimate the CDF by the fraction of neighboring responses at or below the threshold. Use the nearest $`k=\lceil\sqrt n\rceil`$ rows in Euclidean distance on the supplied predictor columns, breaking distance ties by input row order.
- **Scoring and replication.** Attempt 200 replicates per scenario and sample size (800 tables total). Number the 4 scenario–size combinations from zero in scenario order, then ascending sample size. For combination $`c`$ and replicate $`r=0,\ldots,199`$, use seed $`100000+1000c+r`$. Give all methods the same replicate data. For each scenario and size, report bias and RMSE over successful outputs and the failure count out of 200. Count missing or nonfinite outputs and probabilities outside [0, 1] as failures. Leave error undefined when all attempts fail. Report each setting separately.

## Materials and access

- **Public materials.** [Simulation package](../../../../dgp-submissions/incoming/qdi-henzi-2021-poisson-clipped-rate-v1.zip) (directory `.`). [Author R simulation](https://github.com/AlexanderHenzi/isodistrreg/blob/c339ffa652ca24111f183ed833aa7bd5fa43acfd/simulation_example.R).
- **Reproduction and protected materials.** In the package directory, use the supplied Python requirements and import `generate` from `generator.py` and `truth` from `truth.py`. Read `config.json`, select the parameter dictionary under `scenarios` for the desired key, then run `generate(config, n=128, seed=1729)` and `truth(config)`. Check the observed schema, row count and reference above. All settings needed for this check are public.
