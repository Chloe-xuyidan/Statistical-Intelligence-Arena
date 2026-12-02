# Two-phase covariate measurement in outcome-defined strata

## Research question

- **Primary domain.** missing_data
- **Keywords.** Nonlinearity; MAR; Covariate missingness
- **Question and intended use.** Estimate the coefficient of the partially measured $X$ in the full-data linear regression of $Y$ on $(X,V)$ in a candidate StatArena evaluation design.
- **Behavior under test.** Assess regression when expensive covariates are measured in only a small stratified subset and outcome extremes are oversampled.

## Study design and data source

- **Motivation and references.** Zhiqiang Tan (2011). [Efficient restricted estimators for conditional mean models with missing data](https://doi.org/10.1093/biomet/asr007). Biometrika 98(3), 663–684. Checked in the published article hosted by the author. Section 6, journal p. 677, expensive-covariate and nonnormal-disturbance specification. [Journal article](https://doi.org/10.1093/biomet/asr007) · [Version used](https://statweb.rutgers.edu/ztan/Publication/missing-Sept2011.pdf)
- **Population and sampling.** Rows are i.i.d. and the mask is drawn conditionally as given below. Under the stated MAR or MCAR law and positivity on the relevant support, the full-data target is identified from observed-data conditional laws. The proposed reference table has 20,000 units. The private configuration fixes the run settings.
- **Adaptations.** Use the source expensive-covariate, nonnull, nonnormal specification. Compute population quantile thresholds by quadrature. Implement the given stratum probabilities as independent conditional Bernoulli draws, so realized phase-two counts vary across tables.

## DAG and identification

- **Variables and causal structure.** The arrows encode the sampling and measurement process. O denotes the masked output field(s).
- **DAG edges.** `G -> X, G -> V, X -> Y, V -> Y, Y -> R, X -> O, R -> O`
- **Assumptions.** Recording depends only on the always-observed information named in the recording equation. The observation probability is positive almost surely on that support.

## Variables and data-generating process

- **Variables and observed input.** The estimator receives `X_obs`, `V`, `Y`, `R`. An unavailable value in X is encoded as zero alongside R=0. Always apply R when interpreting the masked field. The source stratum fractions and probabilities imply 3.76% measured X values.
- **Draw order and scenarios.** Draw the variables in the equation order. There is one registered scenario with fixed settings. The run seed is a deterministic function of the replicate index.

### Structural equations

- **Structural parents.** `G -> X, G -> V, X -> Y, V -> Y, Y -> R, X -> O, R -> O`

```math
G_i=(X_i,V_i)^\top\sim N_2(0,\Sigma)
```

```math
\Sigma_{11}=\Sigma_{22}=1,\quad\Sigma_{12}=\Sigma_{21}=0.3
```

```math
e_i\sim0.9\,U(-\sqrt{3},\sqrt{3})+0.1\,N(0,1),\quad Y_i=1+X_i+0.5V_i+e_i
```

```math
a_{j}=F_Y^{-1}(j),\quad j\in\{0.05,0.95\}
```

```math
\pi_i=0.25\{\mathbf{1}\{Y_i\le a_{0.05}\}+\mathbf{1}\{Y_i\gt a_{0.95}\}\}+0.014\,\mathbf{1}\{a_{0.05}\lt Y_i\le a_{0.95}\}
```

```math
R_i\mid Y_i\sim\mathrm{Bernoulli}(\pi_i)
```

```math
X_{i,\mathrm{obs}}=R_i X_i
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $i,n$ | Row index and number of rows | One row per independent unit. n counts all units. |
| $G_i,X_i,V_i$ | Correlated pair of covariates | X is recorded only after outcome-stratified second-phase selection. V is always recorded. |
| $\Sigma$ | Covariate covariance matrix | The two diagonal variances are one and the off-diagonal covariances are 0.3. |
| $e_i,Y_i,F_Y,a_j$ | Mixture innovation, response distribution and stratum cutpoints | The cutpoints are the population response quantiles. The mixture innovation is independent of the covariates. |
| $\pi_i$ | Phase-two observation probability | Equals 0.25 in the two outcome tails and 0.014 in the central stratum. |
| $R_i$ | Observation flag | One means measured, zero means missing. |
| $O$ | Output node in the diagram | Collects the masked fields listed below. |
| $X_{i,\mathrm{obs}}$ | Masked measurement | Column `X_obs` contains the measured value when R=1. The zero at R=0 is a placeholder. |

## Data-generating process and estimand

- **Estimand.** Linear regression slope. $\theta=\beta_X$ in the full-data conditional mean $E[Y\mid X,V]=\beta_0+\beta_X X+\beta_V V$.
- **Truth check.** The conditional slope follows from the linear mean with independent centered noise. Solve the full-data covariance normal equations as a separate check. Exact case-specific reference values and any fixed query are supplied in the private archive.

## Benchmark comparison

- **Output and comparator.** Report a scalar estimate and a 95% interval where supported. Use the coefficient on X_obs in complete-case ordinary least squares adjusting for V as the baseline. A comparison using inverse estimated observation probabilities weights the same complete-case estimating equation. Fit the propensity using the always-observed selection variables and R. Unconditional MCAR weights cancel when normalized. Share the same observed tables and query parameters across methods.
- **Scoring and replication.** Use 1,000 independent attempted tables at the fixed reference settings. Report signed bias and RMSE among valid estimates. Summarize valid intervals by coverage and mean length. Divide the number of covering intervals by all attempts to report coverage accounting for failures. Include counts of failed point estimates and of invalid or missing intervals.

## Materials and access

- **Public materials.** [Journal article](https://doi.org/10.1093/biomet/asr007) · [Version used](https://statweb.rutgers.edu/ztan/Publication/missing-Sept2011.pdf). Linked papers remain under their publishers' or authors' terms.
- **Reproduction and protected materials.** The maintainer can extract `mdi-tan-outcome-strata-covariate-009.zip`, install `requirements.txt` on Python 3.12, and replay the archived `collect.py check --run` using the recorded smoke settings. The full generator, scenario configuration, run seed schedule, observed smoke sample, reference calculation and manifest accompany the private review package.
