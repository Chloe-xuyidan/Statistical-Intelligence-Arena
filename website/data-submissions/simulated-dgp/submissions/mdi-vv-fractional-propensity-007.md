# MAR mean with a fractional-power observation law

## Research question

- **Primary domain.** missing_data
- **Keywords.** Nonlinearity; MAR; Response missingness
- **Question and intended use.** Estimate the full-data mean $E[Y]$ in a candidate StatArena evaluation design.
- **Behavior under test.** Assess robustness to a severely nonlinear observation propensity and rare observation near the center of the covariate distribution.

## Study design and data source

- **Motivation and references.** Karel Vermeulen and Stijn Vansteelandt (2015). [Bias-reduced doubly robust estimation](https://doi.org/10.1080/01621459.2014.958155). Journal of the American Statistical Association 110(511), 1024–1036. Checked in the published article. Section 4.1, journal pp. 1029–1030, correct outcome working model and misspecified propensity working model. [Journal article](https://doi.org/10.1080/01621459.2014.958155) · [Version used](https://peiyaow.github.io/paper/Bias-Reduced%20Doubly%20Robust%20Estimati.pdf)
- **Population and sampling.** Rows are i.i.d. and the mask is drawn conditionally as given below. Under the stated MAR or MCAR law and positivity on the relevant support, the full-data target is identified from observed-data conditional laws. The proposed reference table has 1,000 units. The private configuration fixes the run settings.
- **Adaptations.** Select the source n=1000. Preserve the actual nonlinear propensity rather than the fitted working model.

## DAG and identification

- **Variables and causal structure.** The arrows encode the sampling and measurement process. O denotes the masked output field(s).
- **DAG edges.** `X -> Y, X -> R, Y -> O, R -> O`
- **Assumptions.** Recording depends only on the always-observed information named in the recording equation. The observation probability is positive almost surely on that support.

## Variables and data-generating process

- **Variables and observed input.** The estimator receives `X`, `Y_obs`, `R`. An unavailable value in Y is encoded as zero alongside R=0. Always apply R when interpreting the masked field. Response observation is particularly rare near X=0.
- **Draw order and scenarios.** Draw the variables in the equation order. There is one registered scenario with fixed settings. The run seed is a deterministic function of the replicate index.

### Structural equations

- **Structural parents.** `X -> Y, X -> R, Y -> O, R -> O`

```math
\begin{aligned}
X_i,e_i\overset{\mathrm{ind}}{\sim}N(0,1),\quad Y_i=1+X_i+e_i ,\\
R_i\mid X_i\sim\operatorname{Bernoulli}\left(\operatorname{expit}(-4+1.5|X_i|^{1/2}+0.75X_i+0.5|X_i|^{3/2})\right) ,\\
Y_{i,\mathrm{obs}}=R_i Y_i.
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $i,n$ | Row index and number of rows | One row per independent unit. n counts all units. |
| $X_i,Y_i,e_i$ | Feature, full response and response noise | The independent unit Gaussian noise and the Gaussian covariate give an exact marginal mean. |
| $R_i$ | Observation flag | One means measured, zero means missing. |
| $\operatorname{expit}$ | Inverse logit | Inverse of the log odds transformation. |
| $O$ | Output node in the diagram | Collects the masked fields listed below. |
| $Y_{i,\mathrm{obs}}$ | Masked measurement | Column `Y_obs` contains the measured value when R=1. The zero at R=0 is a placeholder. |

## Data-generating process and estimand

- **Estimand.** Population mean. $\theta=E[Y]$ under the specified full-data population.
- **Truth check.** Average the linear conditional mean using symmetry and check by adaptive integration over the reference normal density. Exact case-specific reference values and any fixed query are supplied in the private archive.

## Benchmark comparison

- **Output and comparator.** Report a scalar estimate and a 95% interval where supported. Use the complete-case response mean as the baseline. A comparison using inverse estimated observation probabilities weights the same complete-case estimating equation. Fit the propensity using the always-observed selection variables and R. Unconditional MCAR weights cancel when normalized. Share the same observed tables and query parameters across methods.
- **Scoring and replication.** Use 1,000 independent attempted tables at the fixed reference settings. Report signed bias and RMSE among valid estimates. Summarize valid intervals by coverage and mean length. Divide the number of covering intervals by all attempts to report coverage accounting for failures. Include counts of failed point estimates and of invalid or missing intervals.

## Materials and access

- **Public materials.** [Journal article](https://doi.org/10.1080/01621459.2014.958155) · [Version used](https://peiyaow.github.io/paper/Bias-Reduced%20Doubly%20Robust%20Estimati.pdf). Linked papers remain under their publishers' or authors' terms.
- **Reproduction and protected materials.** The maintainer can extract `mdi-vv-fractional-propensity-007.zip`, install `requirements.txt` on Python 3.12, and replay the archived `collect.py check --run` using the recorded smoke settings. The full generator, scenario configuration, run seed schedule, observed smoke sample, reference calculation and manifest accompany the private review package.
