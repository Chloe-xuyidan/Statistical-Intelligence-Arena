# Location-scale quantile regression with Laplace disturbances and a level-specific target

## Research question

- **Primary domain.** `quantile`
- **Keywords.** Location-scale quantile regression; Laplace disturbances; Asymmetric tails; Bootstrap inference
- **Question and intended use.** Estimate the conditional 0.7-quantile at one fixed profile when both the location and the scale depend on covariates and the disturbance law is Laplace rather than Gaussian. Candidate for evaluation; scientific acceptance pending.
- **Behavior under test.** Recover an upper conditional quantile when the error law is peaked and heavy-tailed relative to the Gaussian. A method that plugs Gaussian quantiles into an estimated scale, or that ignores the scale model, misses the target. Because the level is above the median, the target also separates estimators that use symmetric residual spreads from ones that respect asymmetry.

## Study design and data source

- **Motivation and references.** [Feng, X., He, X. and Hu, J. (2011). Wild bootstrap for quantile regression. Biometrika 98(4), 995-999. DOI: 10.1093/biomet/asr052.](https://doi.org/10.1093/biomet/asr052), where quantile regression inference is studied for heteroskedastic error designs and resampling is used to build interval estimates. The source supports the mechanism (location-scale quantile regression with covariate-dependent error scale) and the inference problem. The Laplace law, the level, the coefficients and the query point are declared settings of this collection.
- **Population and sampling.** Independent individuals; i.i.d. rows with one continuous and one binary covariate. Proposed smoke-check size n = 128 and benchmark size n = 500 are editorial choices.

## DAG and identification

- **Variables and causal structure.** `X1` and `X2` are observed covariates; `Y` is the observed outcome. The disturbance scale is `1 + 0.8|X1|`, so the conditional quantile depends on `X1` through both location and scale.
- **DAG edges.** `X1 -> Y, X2 -> Y`
- **Assumptions.** (i) i.i.d. rows; (ii) a location-scale quantile model with a level-independent standardised error law; (iii) a continuous Laplace disturbance, so the conditional quantile is unique; (iv) the query point lies in the interior of the support and the scale is positive there. No causal assumption applies.

```mermaid
flowchart LR
  X1["X1 (continuous covariate)"]
  X2["X2 (binary covariate)"]
  Y["Y (outcome)"]
  X1 --> Y
  X2 --> Y
```

## Variables and data-generating process

- **Variables and observed input.** One row per individual; columns `X1`, `X2`, `Y`. The disturbance, the scale function and the quantile are not exported.
- **Draw order and scenarios.** Draw `X1` uniform, `X2` Bernoulli, then a standard Laplace disturbance by inverse transform, then `Y`. One scenario is registered.

### Structural equations

- **Structural parents.** `X1 -> Y, X2 -> Y`

```math
X_1 \sim \mathrm{Uniform}(0,1), \qquad X_2 \sim \mathrm{Bernoulli}(0.5), \qquad X_1 \perp X_2
```

```math
m(X) = 1.5 + 1.2X_1 - 0.6X_2, \qquad s(X) = 1.0 + 0.8\lvert X_1 \rvert
```

```math
\epsilon \sim \mathrm{Laplace}(0,1), \quad \epsilon \perp X, \qquad Y = m(X) + s(X)\,\epsilon
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $X_1, X_2$ | Observed covariates | Uniform(0,1) and Bernoulli(0.5), independent. |
| $Y$ | Observed outcome | $m(X) + s(X)\epsilon$. |
| $m(X)$ | Location function | $1.5 + 1.2X_1 - 0.6X_2$. |
| $s(X)$ | Scale function | $1.0 + 0.8\lvert X_1\rvert$, bounded below by 1 on the support. |
| $\epsilon$ | Standardised Laplace disturbance | Unit-scale Laplace with quantile function $F^{-1}(u) = -\operatorname{sign}(u - 1/2)\log(1 - 2\lvert u - 1/2\rvert)$. |
| $x_0$ | Query point | $(0.5, 1)$. |
| $\tau$ | Quantile level | $0.7$. |
| $n, i$ | Table size and row index | Public check $n = 128$; proposed benchmark $n = 500$. |

## Data-generating process and estimand

- **Estimand.** Conditional quantile. $\theta = Q_{0.7}(Y \mid X = x_0) = m(x_0) + s(x_0)F_\epsilon^{-1}(0.7) = 1.5 + 1.4(0.5108256238) = 2.2151558733$.
- **Truth check.** Analytic: $m(x_0) = 1.5 + 0.6 - 0.6 = 1.5$, $s(x_0) = 1.4$, and $F_\epsilon^{-1}(0.7) = -\log(0.6) = 0.5108256238$. The verifier inverts the Laplace CDF by bisection, confirms the median sits on the location value, confirms that a Gaussian standardisation with the same scale gives a different value, and checks monotonicity in the level.

## Benchmark comparison

- **Output and comparator.** Expected output: a scalar estimate and an interval at $x_0$. Proposed comparators: quantile regression at $\tau = 0.7$ with a wild-bootstrap interval; a location-scale fit with Gaussian standardisation, expected to be biased at this level; and an unweighted local quantile smoother.
- **Scoring and replication.** Attempt 1000 tables at $n = 500$, shared across methods. Report bias, RMSE, empirical coverage and interval length at the nominal 95% level, plus the bootstrap failure rate. Count failed replicates against total attempts. No performance result is claimed here.

## Materials and access

- **Public materials.** The proposal, generator, analytic truth and independent verification are released with this case file. The article is cited by DOI and is not redistributed.
- **Reproduction and protected materials.** Read `config.json` scenario `original`, call `generator.generate(config, n=128, seed=1729)`, and check three equal-length columns, `X1` inside [0, 1], `X2` binary and finite outcomes; then compare `truth.py` and run `verify.py`.
