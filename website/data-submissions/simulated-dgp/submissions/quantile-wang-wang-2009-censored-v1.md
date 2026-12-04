# Conditional quantile of a randomly right-censored response at a fixed profile

## Research question

- **Primary domain.** `quantile`
- **Keywords.** Censored quantile regression; Random right censoring; Identifiability of the survival quantile
- **Question and intended use.** Estimate the conditional 0.3-quantile of the latent failure time at one fixed profile when the response is observed only up to an independent random censoring time. Candidate for evaluation; scientific acceptance pending.
- **Behavior under test.** Recover a latent-response conditional quantile from a table that contains the observed minimum and a censoring indicator, without treating censored rows as uncensored. Ignoring the indicator, or imputing the censoring time as the event time, biases the target downward at every level. The case therefore separates estimators that respect the censoring mechanism from naive quantile regression on the observed response.

## Study design and data source

- **Motivation and references.** [Wang, H. J. and Wang, L. (2009). Locally weighted censored quantile regression. Journal of the American Statistical Association 104(487), 1117-1128. DOI: 10.1198/jasa.2009.tm08230.](https://doi.org/10.1198/jasa.2009.tm08230), simulation designs for censored quantile regression with covariate-dependent survival quantiles and independent censoring. The source supports the mechanism and the identification condition. The coefficient grid, the censoring rate, the level and the query point are declared settings of this collection.
- **Population and sampling.** Independent individuals; i.i.d. rows. The failure time follows a linear location model with Gaussian disturbances and the censoring time is exponential and independent of the failure time and covariates. Proposed smoke-check size n = 128 and benchmark size n = 500 are editorial choices.

## DAG and identification

- **Variables and causal structure.** `X1`, `X2` and `X3` are observed covariates; `T` is the latent failure time; `C` is the latent censoring time; `Y = min(T, C)` and `Delta = 1{T <= C}` are observed. The target refers to the latent `T`, which is not a column and must not be exported.
- **DAG edges.** `X1 -> T, X2 -> T, X3 -> T, T -> Y, C -> Y`
- **Assumptions.** (i) i.i.d. rows; (ii) `C` is independent of `T` and of the covariates; (iii) a continuous error law, so the latent conditional quantile is unique; (iv) the registered level is identifiable, i.e. `P(C >= Q_tau(T | x0)) > 1 - tau`, which the verifier checks numerically. Assumption (iv) is a real restriction: at high levels with heavy censoring the target would not be identified and the case would have to be withdrawn, not patched.

```mermaid
flowchart LR
  X1["X1 (continuous covariate)"]
  X2["X2 (binary covariate)"]
  X3["X3 (continuous covariate)"]
  T["T (latent failure time)"]
  C["C (latent censoring time)"]
  Y["Y (observed minimum)"]
  X1 --> T
  X2 --> T
  X3 --> T
  T --> Y
  C --> Y
```

## Variables and data-generating process

- **Variables and observed input.** One row per individual; columns `X1`, `X2`, `X3`, `Y`, `Delta`. The failure time, the censoring time and the quantile are never exported. `Delta` is integer-valued and binary.
- **Draw order and scenarios.** Draw the covariates, then the failure time from the location model, then an independent exponential censoring time, then take the observed minimum and the indicator. One scenario is registered.

### Structural equations

- **Structural parents.** `X1 -> T, X2 -> T, X3 -> T, T -> Y, C -> Y`

```math
X_1 \sim \mathrm{Uniform}(0,1), \quad X_2 \sim \mathrm{Bernoulli}(0.5), \quad X_3 \sim \mathrm{Normal}(0,1)
```

```math
T = m(X) + \sigma\,\epsilon, \qquad m(X) = 2.0 + 1.5X_1 - 0.8X_2 + 0.5X_3, \quad \epsilon \sim \mathrm{Normal}(0,1)
```

```math
C \sim \mathrm{Exponential}(\lambda), \quad C \perp (T, X), \qquad Y = \min(T, C), \qquad \Delta = \mathbf{1}\{T \le C\}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $X_1, X_2, X_3$ | Observed covariates | Uniform(0,1); Bernoulli(0.5); Normal(0,1); mutually independent. |
| $T$ | Latent failure time | $m(X) + \sigma\epsilon$; never exported. |
| $C$ | Latent censoring time | Exponential with rate $\lambda = 0.1$; independent of $T$ and $X$; never exported. |
| $Y$ | Observed response | $\min(T, C)$; exported as `Y`. |
| $\Delta$ | Censoring indicator | $\mathbf{1}\{T \le C\}$; exported as `Delta` in {0, 1}. |
| $m(X)$ | Conditional location | $2.0 + 1.5X_1 - 0.8X_2 + 0.5X_3$. |
| $\sigma$ | Disturbance scale | $1.0$; declared calibration. |
| $\lambda$ | Censoring rate | $0.1$, giving roughly 13 percent censored rows at the registered profile; declared calibration. |
| $x_0$ | Query point | $(0.5, 1, 0)$. |
| $\tau$ | Quantile level | $0.3$, below the censoring threshold that makes the target identifiable. |
| $n, i$ | Table size and row index | Public check $n = 128$; proposed benchmark $n = 500$. |

## Data-generating process and estimand

- **Estimand.** Conditional quantile of the latent response. $\theta = Q_{0.3}(T \mid X = x_0) = m(x_0) + \sigma\Phi^{-1}(0.3) = 1.4255994873$; this is the survival-time quantile, not the quantile of the observed minimum.
- **Truth check.** Analytic from the latent location model: $m(x_0) = 2.0 + 0.75 - 0.8 + 0 = 1.95$, so $\theta = 1.95 - 0.5244005127 = 1.4255994873$ with $\sigma = 1$. The verifier (i) inverts the Gaussian conditional CDF by erf bisection, (ii) confirms the target is unchanged when the censoring rate is driven towards zero, which shows the target is the latent quantile rather than the observed one, (iii) checks the median case, and (iv) checks the identification inequality $\exp(-\lambda\theta) > 1 - \tau$.

## Benchmark comparison

- **Output and comparator.** Expected output: a scalar estimate of the latent conditional quantile at $x_0$, optionally with a 95% interval. Proposed comparators on identical columns: censored quantile regression using the `Delta` indicator; naive quantile regression of `Y` on `X` ignoring `Delta`, which is expected to be biased; and inverse-probability-of-censoring weighted quantile regression as a third route.
- **Scoring and replication.** Attempt 1000 tables at $n = 500$, shared across methods. Report bias, RMSE, empirical coverage and interval length at the nominal 95% level, plus the realised censoring fraction. Count failed or non-converged fits against total attempts. No performance result is claimed here.

## Materials and access

- **Public materials.** The proposal, generator, analytic truth and independent verification are released with this case file. The article is cited by DOI and is not redistributed.
- **Reproduction and protected materials.** Read `config.json` scenario `original`, call `generator.generate(config, n=128, seed=1729)`, and check five equal-length columns, `Delta` binary, `Y` never below the latent failure time on rows with `Delta = 1`, and a realised censoring fraction between 0.05 and 0.3; then compare `truth.py` and run `verify.py`.
