# Missing response with an outcome-derived observed auxiliary

## Research question

- **Primary domain.** missing_data
- **Keywords.** Interactions; Nonlinearity; MAR; Response missingness
- **Question and intended use.** Estimate the coefficient of $X_1$ in the full-data conditional quantile regression at the registered quantile $\tau$ in a candidate StatArena evaluation design.
- **Behavior under test.** Assess quantile inference when the fully observed auxiliary is an outcome-dependent predictor of response availability.

## Study design and data source

- **Motivation and references.** Peisong Han, Linglong Kong, Jiwei Zhao and Xingcai Zhou (2019). [A general framework for quantile estimation with incomplete data](https://doi.org/10.1111/rssb.12309). Journal of the Royal Statistical Society Series B 81(2), 305–333. Checked in the published article on the author’s website. Section 4.1, journal p. 317 and supplementary Table 3. [Journal article](https://doi.org/10.1111/rssb.12309) · [Version used](https://sites.ualberta.ca/~lkong/document/JRSSB2019.pdf)
- **Population and sampling.** Rows are i.i.d. and the mask is drawn conditionally as given below. Under the stated MAR or MCAR law and positivity on the relevant support, the full-data target is identified from observed-data conditional laws. The proposed reference table has 500 units. The private configuration fixes the run settings.
- **Adaptations.** Use the source n=500 and one of its quantile levels. Retain the response selection law conditional on the observed auxiliary.

## DAG and identification

- **Variables and causal structure.** The arrows encode the sampling and measurement process. O denotes the masked output field(s).
- **DAG edges.** `X -> Y, X -> S, Y -> S, X -> R, S -> R, Y -> O, R -> O`
- **Assumptions.** Recording depends only on the always-observed information named in the recording equation. The observation probability is positive almost surely on that support.

## Variables and data-generating process

- **Variables and observed input.** The estimator receives `X1`, `X2`, `X3`, `S`, `Y_obs`, `R`. An unavailable value in Y is encoded as zero alongside R=0. Always apply R when interpreting the masked field. The paper reports approximately 33% missing responses.
- **Draw order and scenarios.** Draw the variables in the equation order. There is one registered scenario with fixed settings. The run seed is a deterministic function of the replicate index.

### Structural equations

- **Structural parents.** `X -> Y, X -> S, Y -> S, X -> R, S -> R, Y -> O, R -> O`

```math
\begin{aligned}
X_{i1}\sim\operatorname{Exp}(1),\quad X_{i2}\sim N(0,1),\quad X_{i3}\sim\operatorname{Bernoulli}(0.5) ,\\
m_i=-1+X_{i1}+X_{i2}+X_{i3},\quad a_i=1+X_{i1} ,\\
Y_i=m_i+a_i e_{Yi},\quad S_i=m_i-Y_i+a_i e_{Si},\quad (e_{Yi},e_{Si})\sim N_2(0,I_2) ,\\
R_i\mid X_i,S_i\sim\operatorname{Bernoulli}(\operatorname{expit}(0.5+0.25X_{i1}+0.5X_{i2}+0.25X_{i3}+0.25S_i)) ,\\
Y_{i,\mathrm{obs}}=R_i Y_i.
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $i,n$ | Row index and number of rows | One row per independent unit. n counts all units. |
| $X_i,m_i,a_i$ | Baseline features and conditional response location and scale | Exponential distribution uses rate. Baseline coordinates and Gaussian innovations are mutually independent. |
| $Y_i,S_i,e_{Yi},e_{Si}$ | Response, always-observed auxiliary and innovations | Missingness is MAR conditional on X and S. The target conditions on X only. |
| $R_i$ | Observation flag | One means measured, zero means missing. |
| $\operatorname{expit}$ | Inverse logit | Inverse of the log odds transformation. |
| $\tau$ | Regression quantile level | One source quantile level is recorded in the review configuration. |
| $O$ | Output node in the diagram | Collects the masked fields listed below. |
| $Y_{i,\mathrm{obs}}$ | Masked measurement | Column `Y_obs` contains the measured value when R=1. The zero at R=0 is a placeholder. |

## Data-generating process and estimand

- **Estimand.** Conditional quantile slope. $\theta=\beta_{1}(\tau)$, where $Q_\tau(Y_i\mid X_i)=\beta_0(\tau)+\beta(\tau)^\top X_i$. The registered quantile level is shared with each method.
- **Truth check.** The location-scale conditional quantile has slope $1+\Phi^{-1}(\tau)$ in $X_1$. Separately invert two conditional CDFs and take their finite difference. Exact case-specific reference values and any fixed query are supplied in the private archive.

## Benchmark comparison

- **Output and comparator.** Report a scalar estimate and a 95% interval where supported. Use the X1 coefficient from ordinary linear quantile regression on the full set of regression covariates, using complete rows only as the baseline. A comparison using inverse estimated observation probabilities weights the same complete-case estimating equation. Fit the propensity using the always-observed selection variables and R. Unconditional MCAR weights cancel when normalized. Share the same observed tables and query parameters across methods.
- **Scoring and replication.** Use 1,000 independent attempted tables at the fixed reference settings. Report signed bias and RMSE among valid estimates. Summarize valid intervals by coverage and mean length. Divide the number of covering intervals by all attempts to report coverage accounting for failures. Include counts of failed point estimates and of invalid or missing intervals.

## Materials and access

- **Public materials.** [Journal article](https://doi.org/10.1111/rssb.12309) · [Version used](https://sites.ualberta.ca/~lkong/document/JRSSB2019.pdf). Linked papers remain under their publishers' or authors' terms.
- **Reproduction and protected materials.** The maintainer can extract `mdi-hkzz-auxiliary-response-001.zip`, install `requirements.txt` on Python 3.12, and replay the archived `collect.py check --run` using the recorded smoke settings. The full generator, scenario configuration, run seed schedule, observed smoke sample, reference calculation and manifest accompany the private review package.
