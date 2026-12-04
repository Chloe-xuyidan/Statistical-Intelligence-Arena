# Approximately sparse quantile regression with a polynomially decaying coefficient profile

## Research question

- **Primary domain.** `quantile`
- **Keywords.** Approximately sparse quantile regression; Post-selection inference; Slowly decaying coefficients
- **Question and intended use.** Estimate the conditional 0.8-quantile at one fixed profile when no coefficient is exactly zero but the slopes decay like j^{-2}. Candidate for evaluation; scientific acceptance pending.
- **Behavior under test.** Recover an upper conditional quantile when the coefficient vector is approximately, not exactly, sparse. Selection that keeps only the leading covariates is biased by a small but non-vanishing amount, and the case quantifies how much truncation costs at the registered profile. This separates methods built for exact sparsity from ones whose guarantee is approximate.

## Study design and data source

- **Motivation and references.** [Belloni, A., Chernozhukov, V. and Kato, K. (2019). Valid post-selection inference in high-dimensional approximately sparse quantile regression models. Journal of the American Statistical Association 114(526), 749-758. DOI: 10.1080/01621459.2018.1442339.](https://doi.org/10.1080/01621459.2018.1442339), whose analysis is built on approximately sparse quantile regression. The source supports the mechanism class and the post-selection inference problem. The decay constant, the dimension, the level and the query point are declared settings of this collection.
- **Population and sampling.** Independent individuals; i.i.d. rows with ten independent standard-normal covariates. Proposed smoke-check size n = 128 and benchmark size n = 500 are editorial choices.

## DAG and identification

- **Variables and causal structure.** `X1` to `X10` are observed covariates, all active with decaying slopes; `Y` is the observed outcome. Because every slope is nonzero, no exact active set exists and support recovery is not the target.
- **DAG edges.** `X1 -> Y, X2 -> Y, X3 -> Y, X4 -> Y, X5 -> Y, X6 -> Y, X7 -> Y, X8 -> Y, X9 -> Y, X10 -> Y`
- **Assumptions.** (i) i.i.d. rows; (ii) an approximately sparse linear conditional quantile with slopes decaying as j^{-2}; (iii) a continuous Gaussian disturbance of unit scale; (iv) independent covariates. No causal assumption applies.

```mermaid
flowchart LR
  X1["X1 (observed covariate)"]
  X2["X2 (observed covariate)"]
  X3["X3 (observed covariate)"]
  X4["X4 (observed covariate)"]
  X5["X5 (observed covariate)"]
  X6["X6 (observed covariate)"]
  X7["X7 (observed covariate)"]
  X8["X8 (observed covariate)"]
  X9["X9 (observed covariate)"]
  X10["X10 (observed covariate)"]
  Y["Y (outcome)"]
  X1 --> Y
  X2 --> Y
  X3 --> Y
  X4 --> Y
  X5 --> Y
  X6 --> Y
  X7 --> Y
  X8 --> Y
  X9 --> Y
  X10 --> Y
```

## Variables and data-generating process

- **Variables and observed input.** One row per individual; columns `X1` to `X10` and `Y`. The coefficient profile and the disturbance are not exported.
- **Draw order and scenarios.** Draw ten independent standard-normal covariates, then the standard-normal disturbance, then `Y`. One scenario is registered.

### Structural equations

- **Structural parents.** `X1 -> Y, X2 -> Y, X3 -> Y, X4 -> Y, X5 -> Y, X6 -> Y, X7 -> Y, X8 -> Y, X9 -> Y, X10 -> Y`

```math
X_j \overset{\mathrm{iid}}{\sim} \mathrm{Normal}(0,1), \quad j = 1, \ldots, 10, \qquad \beta_0 = 0.3, \quad \beta_j = 0.8\, j^{-2}
```

```math
m(X) = \beta_0 + \sum_{j=1}^{10} \beta_j X_j, \qquad \epsilon \sim \mathrm{Normal}(0,1), \quad \epsilon \perp X
```

```math
Y = m(X) + 1.0\,\epsilon
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $X_j, j$ | Observed covariates | Independent standard normal; $j = 1, \ldots, 10$. |
| $Y$ | Observed outcome | $m(X) + \epsilon$. |
| $m(X)$ | Conditional mean | $0.3 + \sum_{j=1}^{10} 0.8 j^{-2} X_j$. |
| $\beta_0$ | Intercept | $0.3$. |
| $\beta_j$ | Decaying slopes | $0.8 j^{-2}$: 0.8, 0.2, 0.0889, 0.05, 0.032, 0.0222, 0.0163, 0.0125, 0.00988, 0.008. |
| $\epsilon$ | Disturbance | Independent standard normal per row; never exported. |
| $x_0$ | Query point | $(1, 1, 1, 0.5, 0, \ldots, 0)$. |
| $\tau$ | Quantile level | $0.8$. |
| $n, i$ | Table size and row index | Public check $n = 128$; proposed benchmark $n = 500$. |

## Data-generating process and estimand

- **Estimand.** Conditional quantile. $\theta = Q_{0.8}(Y \mid X = x_0) = 0.3 + 0.8 + 0.2 + 0.088889 + 0.025 + \Phi^{-1}(0.8) \approx 2.2555101$, evaluated with the full ten-term sum rather than a truncated one.
- **Truth check.** Analytic with the complete ten-term sum; truncating after the third covariate changes the value by exactly 0.025, which the verifier reports so that the cost of truncation is explicit. The verifier also checks the exact decay ratio $\beta_{j+1}/\beta_j = (j/(j+1))^2$, inverts the Gaussian CDF by erf bisection and checks the median case.

## Benchmark comparison

- **Output and comparator.** Expected output: a scalar estimate at $x_0$ and, where available, a post-selection interval. Proposed comparators: l1-penalized quantile regression with a post-selection interval; a hard-thresholded fit keeping the five largest slopes; and unpenalized quantile regression on all ten covariates as a low-bias, high-variance reference.
- **Scoring and replication.** Attempt 500 tables at $n = 500$, shared across methods. Report bias, RMSE, empirical coverage of post-selection intervals and the average number of retained covariates, with Monte Carlo uncertainty. Count failed selections against total attempts. No performance result is claimed here.

## Materials and access

- **Public materials.** The proposal, generator, analytic truth and independent verification are released with this case file. The article is cited by DOI and is not redistributed.
- **Reproduction and protected materials.** Read `config.json` scenario `original`, call `generator.generate(config, n=128, seed=1729)`, and check eleven equal-length columns with finite values; then compare `truth.py` and run `verify.py`.
