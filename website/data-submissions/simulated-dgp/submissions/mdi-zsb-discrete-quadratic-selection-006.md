# Binary prevalence on a discrete design with weak MAR overlap

## Research question

- **Primary domain.** missing_data
- **Keywords.** Nonlinearity; MAR; Response missingness
- **Question and intended use.** Estimate the full-data prevalence $P(Y=1)$ in a candidate StatArena evaluation design.
- **Behavior under test.** Assess binary prevalence when the observed design allows weak overlap and selection changes the outcome prevalence among the measured rows.

## Study design and data source

- **Motivation and references.** Qingyuan Zhao, Dylan S. Small and Bhaswar B. Bhattacharya (2019). [Sensitivity analysis for inverse probability weighting estimators via the percentile bootstrap](https://doi.org/10.1111/rssb.12327). Journal of the Royal Statistical Society Series B 81(4), 735–761. Checked in author preprint arXiv:1711.11286v2. Section 8.1, preprint pp. 18–19, strongest source slopes. [Journal article](https://doi.org/10.1111/rssb.12327) · [Version used](https://arxiv.org/pdf/1711.11286v2)
- **Population and sampling.** Rows are i.i.d. and the mask is drawn conditionally as given below. Under the stated MAR or MCAR law and positivity on the relevant support, the full-data target is identified from observed-data conditional laws. The proposed reference table has 200 units. The private configuration fixes the run settings.
- **Adaptations.** Use the symmetric support described by the source’s stated mean calculation. The preprint rendering drops minus signs from four of the listed negative support values. Register one source grid setting and evaluate the point-identified MAR prevalence. The original study also reported sensitivity intervals outside MAR.

## DAG and identification

- **Variables and causal structure.** The arrows encode the sampling and measurement process. O denotes the masked output field(s).
- **DAG edges.** `X -> Y, X -> R, Y -> O, R -> O`
- **Assumptions.** Recording depends only on the always-observed information named in the recording equation. The observation probability is positive almost surely on that support.

## Variables and data-generating process

- **Variables and observed input.** The estimator receives `X`, `Y_obs`, `R`. An unavailable value in Y is encoded as zero alongside R=0. Always apply R when interpreting the masked field. Finite observation probabilities, with small values among the extreme negative design points.
- **Draw order and scenarios.** Draw the variables in the equation order. There is one registered scenario with fixed settings. The run seed is a deterministic function of the replicate index.

### Structural equations

- **Structural parents.** `X -> Y, X -> R, Y -> O, R -> O`

```math
\begin{aligned}
X_i\sim\operatorname{DiscreteUniform}(\mathcal X),\quad \mathcal X=\{0,\pm0.02,\pm0.16,\pm0.54,\pm1.28,\pm2.5\} ,\\
Y_i\mid X_i\sim\operatorname{Bernoulli}(\operatorname{expit}(-b_Y X_i)) ,\\
R_i\mid X_i\sim\operatorname{Bernoulli}(\operatorname{expit}(b_R X_i+0.1X_i^2)) ,\\
Y_{i,\mathrm{obs}}=R_i Y_i.
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $i,n$ | Row index and number of rows | One row per independent unit. n counts all units. |
| $X_i,\mathcal X,Y_i$ | Feature support and binary response | Each of the eleven design levels is equally likely. |
| $b_Y,b_R$ | Outcome and observation slopes | Use one configuration from the source slope grid. |
| $R_i$ | Observation flag | One means measured, zero means missing. |
| $\operatorname{expit}$ | Inverse logit | Inverse of the log odds transformation. |
| $O$ | Output node in the diagram | Collects the masked fields listed below. |
| $Y_{i,\mathrm{obs}}$ | Masked measurement | Column `Y_obs` contains the measured value when R=1. The zero at R=0 is a placeholder. |

## Data-generating process and estimand

- **Estimand.** Population prevalence. $\theta=P(Y=1)$, a probability on the unit scale.
- **Truth check.** The feature support is symmetric and the Bernoulli probabilities at opposite design points sum to one. Verify by finite support enumeration. Exact case-specific reference values and any fixed query are supplied in the private archive.

## Benchmark comparison

- **Output and comparator.** Report a scalar estimate and a 95% interval where supported. Use the fraction of observed responses equal to one as the baseline. A comparison using inverse estimated observation probabilities weights the same complete-case estimating equation. Fit the propensity using the always-observed selection variables and R. Unconditional MCAR weights cancel when normalized. Share the same observed tables and query parameters across methods.
- **Scoring and replication.** Use 1,000 independent attempted tables at the fixed reference settings. Report signed bias and RMSE among valid estimates. Summarize valid intervals by coverage and mean length. Divide the number of covering intervals by all attempts to report coverage accounting for failures. Include counts of failed point estimates and of invalid or missing intervals.

## Materials and access

- **Public materials.** [Journal article](https://doi.org/10.1111/rssb.12327) · [Version used](https://arxiv.org/pdf/1711.11286v2). Linked papers remain under their publishers' or authors' terms.
- **Reproduction and protected materials.** The maintainer can extract `mdi-zsb-discrete-quadratic-selection-006.zip`, install `requirements.txt` on Python 3.12, and replay the archived `collect.py check --run` using the recorded smoke settings. The full generator, scenario configuration, run seed schedule, observed smoke sample, reference calculation and manifest accompany the private review package.
