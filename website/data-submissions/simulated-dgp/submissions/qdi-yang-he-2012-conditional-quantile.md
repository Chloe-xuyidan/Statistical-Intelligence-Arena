# Upper conditional quantiles with Gaussian and lognormal errors

## Research question

- **Primary domain.** quantile
- **Keywords.**
- **Question and intended use.** How accurately can a method estimate the conditional quantile at the query below from one simulated table? This proposal evaluates point estimation.
- **Behavior under test.** Crossing the error family with the scale function separates the effects of skewness and heteroskedasticity at a common predictor value.

## Study design and data source

- **Motivation and references.** Yang and He give these four models in Section 4.2. Their joint quantile levels are 0.9, 0.925 and 0.95. This design selects 0.95 and fixes the query at the population mean of X, with Z equal to zero. The original adjusted intercept uses the sample mean. [Bayesian Empirical Likelihood for Quantile Regression](https://doi.org/10.1214/12-AOS1005)
- **Population and sampling.** Each row represents an independent draw from the specified population. The study uses 500 samples of 100 observations. The proposed comparison uses 100 rows per table.

## DAG and identification

- **Variables and causal structure.** The predictor columns precede the response. The edges describe sampling dependencies.
- **DAG edges.** `X -> Y, Z -> Y`
- **Assumptions.** The query lies in the predictor support. The specified conditional law selects the pointwise version, with local observations identifying it through continuity in the continuous predictors near the query.

```mermaid
flowchart LR
    X["X (predictor)"]
    Y["Y (response)"]
    Z["Z (binary predictor)"]
    X --> Y
    Z --> Y
```

## Variables and data-generating process

- **Variables and observed input.** Supply one complete observation per row with columns `X`, `Z`, `Y`. Provide the target query to every estimator. Random innovations and the reference value are reserved for scoring or generation.
- **Draw order and scenarios.** Draw the independent predictors and standard-normal primitive U. Each setting fixes the transform of U and its multiplier in the response. Use the same query and quantile level for all four settings.

### Structural equations

- **Structural parents.** `X -> Y, Z -> Y`

```math
\begin{aligned}
X&\sim\chi^2_2,\quad B\sim\mathrm{Bernoulli}(1/2),\quad Z=2B,\quad U\sim N(0,1),\\
Y&=X+Z+h_s(X)E_s,\quad h_1=h_2=1,\quad h_3(x)=h_4(x)=1+x/2,\\
E_1&=E_3=2U,\qquad E_2=E_4=e^U.
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`X,B,Z`$ | Continuous and binary predictors | X and B are independent. Z takes values zero and two with equal probabilities. |
| $`U,E_s`$ | Innovation and scenario error | The standard normal U is independent of X and B. The lognormal error is uncentered. |
| $`h_s,Y`$ | Conditional noise scale and observed response | Models 1 and 2 have constant scale. Models 3 and 4 have scale two at the fixed query. |
| $`\Phi,z_\tau`$ | Normal CDF and quantile | $`z_\tau=\Phi^{-1}(\tau)`$ for the standard normal law. |

## Data-generating process and estimand

- **Estimand.** Conditional quantile. $`Q_\tau(x_0)=\inf\{y:\Pr(Y\le y\mid X=2,Z=0)\ge\tau\}`$. Use $`(X,Z)=(2,0)`$ and $`\tau=0.95`$.
- **Truth check.** Add two to the scenario scale times the error quantile. The Gaussian quantile is $`2z_{0.95}`$ and the lognormal quantile is $`\exp(z_{0.95})`$.

| Scenario | Error $`E_s`$ | Multiplier $`h_s(x)`$ | Population reference |
| --- | --- | --- | ---: |
| `model1_normal_homoscedastic` | $`2U`$ | $`1`$ | $`5.289707253902943`$ |
| `model2_lognormal_homoscedastic` | $`e^U`$ | $`1`$ | $`7.18025160223301`$ |
| `model3_normal_heteroscedastic` | $`2U`$ | $`1+x/2`$ | $`8.579414507805886`$ |
| `model4_lognormal_heteroscedastic` | $`e^U`$ | $`1+x/2`$ | $`12.36050320446602`$ |

## Benchmark comparison

- **Output and comparator.** Return one scalar per requested query. Estimate the quantile by the empirical inverse CDF of the neighboring responses at the requested level. Use the nearest $`k=\lceil\sqrt n\rceil`$ rows in Euclidean distance on the supplied predictor columns, breaking distance ties by input row order.
- **Scoring and replication.** Attempt 200 replicates per scenario and sample size (800 tables total). Number the 4 scenario–size combinations from zero in scenario order, then ascending sample size. For combination $`c`$ and replicate $`r=0,\ldots,199`$, use seed $`100000+1000c+r`$. Give all methods the same replicate data. For each scenario and size, report bias and RMSE over successful outputs and the failure count out of 200. Count missing or nonfinite outputs as failures. Leave error undefined when all attempts fail. Report each setting separately.

## Materials and access

- **Public materials.** [Simulation package](../../../../dgp-submissions/incoming/qdi-yang-he-2012-conditional-quantile-v1.zip) (directory `.`).
- **Reproduction and protected materials.** In the package directory, use the supplied Python requirements and import `generate` from `generator.py` and `truth` from `truth.py`. Read `config.json`, select the parameter dictionary under `scenarios` for the desired key, then run `generate(config, n=128, seed=1729)` and `truth(config)`. Check the observed schema, row count and reference above. All settings needed for this check are public.
