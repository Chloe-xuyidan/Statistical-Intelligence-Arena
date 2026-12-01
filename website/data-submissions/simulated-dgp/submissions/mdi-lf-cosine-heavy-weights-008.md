# MAR mean with a cosine propensity response and heavy inverse weights

## Research question

- **Primary domain.** missing_data
- **Keywords.** Nonlinearity; MAR; Response missingness
- **Question and intended use.** Estimate the full-data mean $E[Y]$ in a candidate StatArena evaluation design.
- **Behavior under test.** Assess mean inference under limited overlap, with finite response variance and an infinite mean inverse propensity.

## Study design and data source

- **Motivation and references.** Yukun Liu and Yan Fan (2023). [Biased-sample empirical likelihood weighting for missing data problems: an alternative to inverse probability weighting](https://doi.org/10.1093/jrsssb/qkac006). Journal of the Royal Statistical Society Series B 85(1), 67–83. Checked in arXiv:2111.12955v1 Section 4 and in the published article Section 3. Published Section 3 Example 1 Model 1, journal pp. 76–77. Preprint Section 4, pp. 18–19. [Journal article](https://doi.org/10.1093/jrsssb/qkac006) · [Version used](https://arxiv.org/pdf/2111.12955v1)
- **Population and sampling.** Rows are i.i.d. and the mask is drawn conditionally as given below. Under the stated MAR or MCAR law and positivity on the relevant support, the full-data target is identified from observed-data conditional laws. The proposed reference table has 2,000 units. The private configuration fixes the run settings.
- **Adaptations.** Choose the source Model 1 heavy inverse weight configuration with the published larger noise scale. Use the centered chi-square fluctuation explicitly identified as eta in the preprint. Preserve the marginal propensity covariate.

## DAG and identification

- **Variables and causal structure.** The arrows encode the sampling and measurement process. O denotes the masked output field(s).
- **DAG edges.** `P -> Y, P -> R, Y -> O, R -> O`
- **Assumptions.** Recording depends only on the always-observed information named in the recording equation. The observation probability is positive almost surely on that support.

## Variables and data-generating process

- **Variables and observed input.** The estimator receives `P`, `Y_obs`, `R`. An unavailable value in Y is encoded as zero alongside R=0. Always apply R when interpreting the masked field. The beta propensity has mean one third, so two thirds of responses are missing in expectation.
- **Draw order and scenarios.** Draw the variables in the equation order. There is one registered scenario with fixed settings. The run seed is a deterministic function of the replicate index.

### Structural equations

- **Structural parents.** `P -> Y, P -> R, Y -> O, R -> O`

```math
\begin{aligned}
P_i=U_i^{1/(\gamma-1)},\quad U_i\sim U(0,1),\quad \eta_i\sim\chi_4^2 ,\\
Y_i=\cos(2\pi P_i)+(\eta_i-4)/\sqrt8,\quad R_i\mid P_i\sim\operatorname{Bernoulli}(P_i) ,\\
Y_{i,\mathrm{obs}}=R_i Y_i.
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $i,n$ | Row index and number of rows | One row per independent unit. n counts all units. |
| $P_i,U_i,\gamma$ | Observed propensity and power-law driver | The hidden uniform maps to a beta law concentrated near zero in the selected grid setting. |
| $Y_i,\eta_i$ | Outcome with centered chi-square noise | The innovation is independent of the propensity and of measurement conditional on the propensity. |
| $R_i$ | Observation flag | One means measured, zero means missing. |
| $O$ | Output node in the diagram | Collects the masked fields listed below. |
| $Y_{i,\mathrm{obs}}$ | Masked measurement | Column `Y_obs` contains the measured value when R=1. The zero at R=0 is a placeholder. |

## Data-generating process and estimand

- **Estimand.** Population mean. $\theta=E[Y]$ under the specified full-data population.
- **Truth check.** Integrate the conditional cosine mean over the uniform driver. A separately summed convergent cosine series gives a second reference for the selected exponent. Exact case-specific reference values and any fixed query are supplied in the private archive.

## Benchmark comparison

- **Output and comparator.** Report a scalar estimate and a 95% interval where supported. Use the complete-case response mean as the baseline. A comparison using inverse estimated observation probabilities weights the same complete-case estimating equation. Fit the propensity using the always-observed selection variables and R. Unconditional MCAR weights cancel when normalized. Share the same observed tables and query parameters across methods.
- **Scoring and replication.** Use 1,000 independent attempted tables at the fixed reference settings. Report signed bias and RMSE among valid estimates. Summarize valid intervals by coverage and mean length. Divide the number of covering intervals by all attempts to report coverage accounting for failures. Include counts of failed point estimates and of invalid or missing intervals.

## Materials and access

- **Public materials.** [Journal article](https://doi.org/10.1093/jrsssb/qkac006) · [Version used](https://arxiv.org/pdf/2111.12955v1). Linked papers remain under their publishers' or authors' terms.
- **Reproduction and protected materials.** The maintainer can extract `mdi-lf-cosine-heavy-weights-008.zip`, install `requirements.txt` on Python 3.12, and replay the archived `collect.py check --run` using the recorded smoke settings. The full generator, scenario configuration, run seed schedule, observed smoke sample, reference calculation and manifest accompany the private review package.
