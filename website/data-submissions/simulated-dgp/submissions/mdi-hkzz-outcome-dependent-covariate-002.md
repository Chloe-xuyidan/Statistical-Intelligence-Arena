# Missing covariate selected using the observed response

## Research question

- **Primary domain.** missing_data
- **Keywords.** Interactions; Nonlinearity; MAR; Covariate missingness
- **Question and intended use.** Estimate the coefficient of $X_1$ in the full-data conditional quantile regression at the registered quantile $\tau$ in a candidate StatArena evaluation design.
- **Behavior under test.** Assess quantitative inference when larger outcomes and baseline values affect whether a second predictor is recorded.

## Study design and data source

- **Motivation and references.** Peisong Han, Linglong Kong, Jiwei Zhao and Xingcai Zhou (2019). [A general framework for quantile estimation with incomplete data](https://doi.org/10.1111/rssb.12309). Journal of the Royal Statistical Society Series B 81(2), 305–333. Checked in the published article on the author’s website. Section 4.2, journal p. 318 and supplementary Table 4. [Journal article](https://doi.org/10.1111/rssb.12309) · [Version used](https://sites.ualberta.ca/~lkong/document/JRSSB2019.pdf)
- **Population and sampling.** Rows are i.i.d. and the mask is drawn conditionally as given below. Under the stated MAR or MCAR law and positivity on the relevant support, the full-data target is identified from observed-data conditional laws. The proposed reference table has 500 units. The private configuration fixes the run settings.
- **Adaptations.** Select the source n=500 and one published quantile level. Keep the fully observed outcome visible to every method.

## DAG and identification

- **Variables and causal structure.** The arrows encode the sampling and measurement process. O denotes the masked output field(s).
- **DAG edges.** `X1 -> Y, X2 -> Y, X1 -> R, Y -> R, X2 -> O, R -> O`
- **Assumptions.** Recording depends only on the always-observed information named in the recording equation. The observation probability is positive almost surely on that support.

## Variables and data-generating process

- **Variables and observed input.** The estimator receives `X1`, `X2_obs`, `Y`, `R`. An unavailable value in X2 is encoded as zero alongside R=0. Always apply R when interpreting the masked field. The paper reports approximately 38% missing X2 values.
- **Draw order and scenarios.** Draw the variables in the equation order. There is one registered scenario with fixed settings. The run seed is a deterministic function of the replicate index.

### Structural equations

- **Structural parents.** `X1 -> Y, X2 -> Y, X1 -> R, Y -> R, X2 -> O, R -> O`

```math
\begin{aligned}
X_{i1}\sim\operatorname{Exp}(0.2),\quad X_{i2},e_i\overset{\mathrm{ind}}{\sim}N(0,1) ,\\
Y_i=1+X_{i1}+X_{i2}+(1+X_{i1})e_i ,\\
R_i\mid X_{i1},Y_i\sim\operatorname{Bernoulli}(\operatorname{expit}(-2+0.5X_{i1}+0.25Y_i)) ,\\
X2_{i,\mathrm{obs}}=R_i X2_i.
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $i,n$ | Row index and number of rows | One row per independent unit. n counts all units. |
| $X_{i1},X_{i2},Y_i,e_i$ | Covariates, observed response and noise | Exponential rate is 0.2. The two variables and the independent noise enter the response. |
| $R_i$ | Observation flag | One means measured, zero means missing. |
| $\operatorname{expit}$ | Inverse logit | Inverse of the log odds transformation. |
| $\tau$ | Regression quantile level | One source quantile level is recorded in the review configuration. |
| $O$ | Output node in the diagram | Collects the masked fields listed below. |
| $X2_{i,\mathrm{obs}}$ | Masked measurement | Column `X2_obs` contains the measured value when R=1. The zero at R=0 is a placeholder. |

## Data-generating process and estimand

- **Estimand.** Conditional quantile slope. $\theta=\beta_{1}(\tau)$, where $Q_\tau(Y_i\mid X_i)=\beta_0(\tau)+\beta(\tau)^\top X_i$. The registered quantile level is shared with each method.
- **Truth check.** The full-data slope is $1+\Phi^{-1}(\tau)$. Independently solve the conditional quantile equation at two values of the exponential covariate. Exact case-specific reference values and any fixed query are supplied in the private archive.

## Benchmark comparison

- **Output and comparator.** Report a scalar estimate and a 95% interval where supported. Use the X1 coefficient from ordinary linear quantile regression on the full set of regression covariates, using complete rows only as the baseline. A comparison using inverse estimated observation probabilities weights the same complete-case estimating equation. Fit the propensity using the always-observed selection variables and R. Unconditional MCAR weights cancel when normalized. Share the same observed tables and query parameters across methods.
- **Scoring and replication.** Use 1,000 independent attempted tables at the fixed reference settings. Report signed bias and RMSE among valid estimates. Summarize valid intervals by coverage and mean length. Divide the number of covering intervals by all attempts to report coverage accounting for failures. Include counts of failed point estimates and of invalid or missing intervals.

## Materials and access

- **Public materials.** [Journal article](https://doi.org/10.1111/rssb.12309) · [Version used](https://sites.ualberta.ca/~lkong/document/JRSSB2019.pdf). Linked papers remain under their publishers' or authors' terms.
- **Reproduction and protected materials.** The maintainer can extract `mdi-hkzz-outcome-dependent-covariate-002.zip`, install `requirements.txt` on Python 3.12, and replay the archived `collect.py check --run` using the recorded smoke settings. The full generator, scenario configuration, run seed schedule, observed smoke sample, reference calculation and manifest accompany the private review package.
