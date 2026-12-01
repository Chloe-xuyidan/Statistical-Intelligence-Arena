# MCAR covariate with skewed predictors and heteroskedastic quantiles

## Research question

- **Primary domain.** missing_data
- **Keywords.** Interactions; Nonlinearity; MCAR; Covariate missingness
- **Question and intended use.** Estimate the coefficient of the partially measured $X$ in full-data linear quantile regression at the registered $\tau$ in a candidate StatArena evaluation design.
- **Behavior under test.** Assess quantile inference when a predictor is MCAR and a Gaussian joint covariate model would miss the true skewness.

## Study design and data source

- **Motivation and references.** Ying Wei, Yanyuan Ma and Raymond J. Carroll (2012). [Multiple imputation in quantile regression](https://doi.org/10.1093/biomet/ass007). Biometrika 99(2), 423–438. Checked in the published article on the author’s website. Section 4, journal pp. 428–429, Table 2 design, using equation (5). [Journal article](https://doi.org/10.1093/biomet/ass007) · [Version used](https://people.stat.sc.edu/yanyuanma/papers/weimc.pdf)
- **Population and sampling.** Rows are i.i.d. and the mask is drawn conditionally as given below. Under the stated MAR or MCAR law and positivity on the relevant support, the full-data target is identified from observed-data conditional laws. The proposed reference table has 200 units. The private configuration fixes the run settings.
- **Adaptations.** Use the skewed covariate experiment behind Table 2. Its prose refers to model (2), while the immediately preceding heteroskedastic data model is equation (5) and Table 2 labels the experiment model (2). Use equation (5). Keep one reported quantile and implement independent Bernoulli deletion with the published MCAR probability.

## DAG and identification

- **Variables and causal structure.** The arrows encode the sampling and measurement process. O denotes the masked output field(s).
- **DAG edges.** `U -> X, U -> Z, X -> Y, Z -> Y, X -> O, R -> O`
- **Assumptions.** Recording depends only on the always-observed information named in the recording equation. The observation probability is positive almost surely on that support.

## Variables and data-generating process

- **Variables and observed input.** The estimator receives `X_obs`, `Z`, `Y`, `R`. An unavailable value in X is encoded as zero alongside R=0. Always apply R when interpreting the masked field. The source MCAR design masks 25% in expectation.
- **Draw order and scenarios.** Draw the variables in the equation order. There is one registered scenario with fixed settings. The run seed is a deterministic function of the replicate index.

### Structural equations

- **Structural parents.** `U -> X, U -> Z, X -> Y, Z -> Y, X -> O, R -> O`

```math
\begin{aligned}
U_{i1},U_{i2}\overset{\mathrm{ind}}{\sim}\chi_1^2,\quad e_i\sim N(0,1) ,\\
X_i=3.14+0.18U_{i1}+0.68U_{i2},\quad Z_i=3.14+0.68U_{i1}+0.18U_{i2} ,\\
Y_i=1+X_i+Z_i+0.5(X_i+Z_i)e_i,\quad R_i\sim\operatorname{Bernoulli}(0.75) ,\\
X_{i,\mathrm{obs}}=R_i X_i.
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $i,n$ | Row index and number of rows | One row per independent unit. n counts all units. |
| $U_{i1},U_{i2},e_i$ | Independent innovations | Two chi-square draws create dependence and skewness, and independent Gaussian noise generates the outcome. |
| $X_i,Z_i,Y_i$ | Covariates and outcome | Only X is missing. Z and Y are measured for every row. |
| $R_i$ | Observation flag | One means measured, zero means missing. |
| $\tau$ | Regression quantile level | One source quantile level is recorded in the review configuration. |
| $O$ | Output node in the diagram | Collects the masked fields listed below. |
| $X_{i,\mathrm{obs}}$ | Masked measurement | Column `X_obs` contains the measured value when R=1. The zero at R=0 is a placeholder. |

## Data-generating process and estimand

- **Estimand.** Conditional quantile slope. $\theta=\beta_X(\tau)$, where $Q_\tau(Y_i\mid X_i,Z_i)=\beta_0(\tau)+\beta_X(\tau)X_i+\beta_Z(\tau)Z_i$. The registered quantile level is shared with each method.
- **Truth check.** Positive covariate sums make the conditional quantile linear, with slope $1+0.5\Phi^{-1}(\tau)$. Independently invert the Gaussian conditional CDF and compare the two covariate slopes. Exact case-specific reference values and any fixed query are supplied in the private archive.

## Benchmark comparison

- **Output and comparator.** Report a scalar estimate and a 95% interval where supported. Use the X coefficient from complete-case linear quantile regression of Y on X and Z as the baseline. A comparison using inverse estimated observation probabilities weights the same complete-case estimating equation. Fit the propensity using the always-observed selection variables and R. Unconditional MCAR weights cancel when normalized. Share the same observed tables and query parameters across methods.
- **Scoring and replication.** Use 1,000 independent attempted tables at the fixed reference settings. Report signed bias and RMSE among valid estimates. Summarize valid intervals by coverage and mean length. Divide the number of covering intervals by all attempts to report coverage accounting for failures. Include counts of failed point estimates and of invalid or missing intervals.

## Materials and access

- **Public materials.** [Journal article](https://doi.org/10.1093/biomet/ass007) · [Version used](https://people.stat.sc.edu/yanyuanma/papers/weimc.pdf). Linked papers remain under their publishers' or authors' terms.
- **Reproduction and protected materials.** The maintainer can extract `mdi-wmc-skewed-covariate-mcar-003.zip`, install `requirements.txt` on Python 3.12, and replay the archived `collect.py check --run` using the recorded smoke settings. The full generator, scenario configuration, run seed schedule, observed smoke sample, reference calculation and manifest accompany the private review package.
