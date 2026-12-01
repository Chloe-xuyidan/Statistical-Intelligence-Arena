# Logistic regression with a missing binary predictor and an observed binary auxiliary response

## Research question

- **Primary domain.** missing_data
- **Keywords.** MAR; Covariate missingness
- **Question and intended use.** Estimate the coefficient of the partially measured $Y$ in the full-data logistic regression of $X_3$ on $(X_1,X_2,Y)$ in a candidate StatArena evaluation design.
- **Behavior under test.** Assess logistic regression when a binary predictor is MAR because measurement depends on the always-observed response and baseline features.

## Study design and data source

- **Motivation and references.** Dong Wang and Song Xi Chen (2009). [Empirical likelihood for estimating equations with missing values](https://doi.org/10.1214/07-AOS585). Annals of Statistics 37(1), 490–517. Checked in the arXiv:0903.0726v1 journal reprint. Section 5.2, reprint p. 14 and Table 2. [Journal article](https://doi.org/10.1214/07-AOS585) · [Version used](https://arxiv.org/pdf/0903.0726v1)
- **Population and sampling.** Rows are i.i.d. and the mask is drawn conditionally as given below. Under the stated MAR or MCAR law and positivity on the relevant support, the full-data target is identified from observed-data conditional laws. The proposed reference table has 250 units. The private configuration fixes the run settings.
- **Adaptations.** Use a published sample size and the paper’s logistic slope target. Specify independent Gaussian baselines, since their joint law is given via marginals in the text. Convert the source missingness log odds to observation log odds.

## DAG and identification

- **Variables and causal structure.** The arrows encode the sampling and measurement process. O denotes the masked output field(s).
- **DAG edges.** `X -> Y, X -> X3, Y -> X3, X -> R, X3 -> R, Y -> O, R -> O`
- **Assumptions.** Recording depends only on the always-observed information named in the recording equation. The observation probability is positive almost surely on that support.

## Variables and data-generating process

- **Variables and observed input.** The estimator receives `X1`, `X2`, `Y_obs`, `X3`, `R`. An unavailable value in Y is encoded as zero alongside R=0. Always apply R when interpreting the masked field. MAR observation selection depends on X1, X2 and X3.
- **Draw order and scenarios.** Draw the variables in the equation order. There is one registered scenario with fixed settings. The run seed is a deterministic function of the replicate index.

### Structural equations

- **Structural parents.** `X -> Y, X -> X3, Y -> X3, X -> R, X3 -> R, Y -> O, R -> O`

```math
\begin{aligned}
X_{i1}\sim N(0,0.5^2),\quad X_{i2}\sim N(3,0.5^2) ,\\
Y_i\mid X_i\sim \operatorname{Bernoulli}(\operatorname{expit}(-1+X_{i1}+0.5X_{i2})) ,\\
X_{i3}\mid X_i,Y_i\sim\operatorname{Bernoulli}(\operatorname{expit}(-1+X_{i1}+X_{i2}-1.5Y_i)) ,\\
R_i\mid X_i,X_{i3}\sim\operatorname{Bernoulli}(\operatorname{expit}(-0.5-2X_{i1}-X_{i2}+3X_{i3})) ,\\
Y_{i,\mathrm{obs}}=R_i Y_i.
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $i,n$ | Row index and number of rows | One row per independent unit. n counts all units. |
| $X_i=(X_{i1},X_{i2})$ | Gaussian baseline | Always observed. Choose independent marginal normals. |
| $Y_i,X_{i3}$ | Binary predictor and binary response | X3 is always observed and responds to the partly measured Y. Selection conditions on X and X3. |
| $R_i$ | Observation flag | One means measured, zero means missing. |
| $\operatorname{expit}$ | Inverse logit | Inverse of the log odds transformation. |
| $O$ | Output node in the diagram | Collects the masked fields listed below. |
| $Y_{i,\mathrm{obs}}$ | Masked measurement | Column `Y_obs` contains the measured value when R=1. The zero at R=0 is a placeholder. |

## Data-generating process and estimand

- **Estimand.** Logistic regression slope. $\theta=\beta_Y$ in $\operatorname{logit}\{P(X_3=1\mid X_1,X_2,Y)\}=\beta_0+\beta_1X_1+\beta_2X_2+\beta_Y Y$.
- **Truth check.** The target is the conditional log odds ratio of X3 across Y=1 and Y=0. Check it at multiple baseline points. Exact case-specific reference values and any fixed query are supplied in the private archive.

## Benchmark comparison

- **Output and comparator.** Report a scalar estimate and a 95% interval where supported. Use the coefficient on Y_obs in complete-case logistic regression of X3 on X1, X2 and Y_obs as the baseline. A comparison using inverse estimated observation probabilities weights the same complete-case estimating equation. Fit the propensity using the always-observed selection variables and R. Unconditional MCAR weights cancel when normalized. Share the same observed tables and query parameters across methods.
- **Scoring and replication.** Use 1,000 independent attempted tables at the fixed reference settings. Report signed bias and RMSE among valid estimates. Summarize valid intervals by coverage and mean length. Divide the number of covering intervals by all attempts to report coverage accounting for failures. Include counts of failed point estimates and of invalid or missing intervals.

## Materials and access

- **Public materials.** [Journal article](https://doi.org/10.1214/07-AOS585) · [Version used](https://arxiv.org/pdf/0903.0726v1). Linked papers remain under their publishers' or authors' terms.
- **Reproduction and protected materials.** The maintainer can extract `mdi-wc-binary-auxiliary-logistic-005.zip`, install `requirements.txt` on Python 3.12, and replay the archived `collect.py check --run` using the recorded smoke settings. The full generator, scenario configuration, run seed schedule, observed smoke sample, reference calculation and manifest accompany the private review package.
