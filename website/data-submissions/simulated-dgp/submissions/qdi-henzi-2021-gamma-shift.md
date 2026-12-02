# Conditional Gamma probabilities under smooth and threshold-shifted responses

## Research question

- **Primary domain.** quantile
- **Keywords.** Nonlinearity
- **Question and intended use.** How accurately can a method estimate the conditional cumulative distribution function at the query below from one simulated table? This proposal evaluates point estimation.
- **Behavior under test.** A positive shift moves the query threshold to the lower endpoint of the conditional support. A later downward shift breaks global stochastic ordering yet leaves the query probability unchanged.

## Study design and data source

- **Motivation and references.** Henzi, Ziegel and Gneiting specify these laws in Section 4, equations (23)–(25). The paper defines the downward shift at and above 7. The R script uses a strict threshold and adds small independent uniform jitter to training predictors and outcomes. This comparison uses the unjittered paper laws. [Isotonic distributional regression](https://doi.org/10.1111/rssb.12450)
- **Population and sampling.** Each row represents an independent draw from the specified population. The paper evaluates distributional predictions with 500 replicates at sizes 500, 1,000, 2,000 and 4,000, using 5,000 validation observations. Here each scenario has one probability query. The proposed comparison uses 500, 1000, 2000, 4000 rows per table.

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
- **Draw order and scenarios.** Draw a uniform predictor, then draw the common conditional Gamma variable. Apply the shift for the selected setting to every row. Evaluate the same probability at $`X=5.5`$ in each setting.

### Structural equations

- **Structural parents.** `X -> Y`

```math
\begin{aligned}
X&\sim\mathrm{Uniform}(0,10),\qquad G\mid X=x\sim\mathrm{Gamma}\bigl(\sqrt{x},\min(6,\max(1,x))\bigr),\\
Y&=G+d_s(X),\qquad d_1(x)=0,\quad d_2(x)=10\mathbf1\{x\ge5\},\quad d_3(x)=-2\mathbf1\{x\ge7\}.
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`X,G`$ | Predictor and latent positive response | Gamma arguments give shape and scale in that order. Redraw the zero-probability endpoint $`X=0`$. |
| $`d_s,Y`$ | Shift and observed response | In scenario order the conditional support closures are $`[d_s(x),\infty)`$. |

## Data-generating process and estimand

- **Estimand.** Conditional cumulative distribution function. $`F(y_0\mid x_0)=\Pr(Y\le y_0\mid X=x_0)`$. Use $`x_0=5.5`$ and $`y_0=10`$.
- **Truth check.** For a positive residual threshold, evaluate the regularized lower incomplete gamma function at shape $`\sqrt{5.5}`$ and argument $`(10-d_s(5.5))/5.5`$. At residual threshold zero the probability is exactly zero.

| Scenario | Response shift $`d_s(x)`$ | Shift at $`x=5.5`$ | Population reference |
| --- | --- | --- | ---: |
| `smooth_gamma` | $`0`$ | 0 | $`0.44022759069779993`$ |
| `discontinuous_gamma` | $`10\mathbf1\{x\ge5\}`$ | 10 | $`0.0`$ |
| `non_isotonic_gamma` | $`-2\mathbf1\{x\ge7\}`$ | 0 | $`0.44022759069779993`$ |

## Benchmark comparison

- **Output and comparator.** Return one scalar per requested query. Estimate the CDF by the fraction of neighboring responses at or below the threshold. Use the nearest $`k=\lceil\sqrt n\rceil`$ rows in Euclidean distance on the supplied predictor columns, breaking distance ties by input row order.
- **Scoring and replication.** Attempt 200 replicates per scenario and sample size (2,400 tables total). Number the 12 scenario–size combinations from zero in scenario order, then ascending sample size. For combination $`c`$ and replicate $`r=0,\ldots,199`$, use seed $`100000+1000c+r`$. Give all methods the same replicate data. For each scenario and size, report bias and RMSE over successful outputs and the failure count out of 200. Count missing or nonfinite outputs and probabilities outside $`[0,1]`$ as failures. Leave error undefined when all attempts fail. Report each setting separately.

## Materials and access

- **Public materials.** [Simulation package](../../../../dgp-submissions/incoming/qdi-henzi-2021-gamma-shift-v1.zip) (directory `.`). [Author R simulation](https://github.com/AlexanderHenzi/isodistrreg/blob/c339ffa652ca24111f183ed833aa7bd5fa43acfd/simulation_example.R).
- **Reproduction and protected materials.** In the package directory, use the supplied Python requirements and import `generate` from `generator.py` and `truth` from `truth.py`. Read `config.json`, select the parameter dictionary under `scenarios` for the desired key, then run `generate(config, n=128, seed=1729)` and `truth(config)`. Check the observed schema, row count and reference above. All settings needed for this check are public.
