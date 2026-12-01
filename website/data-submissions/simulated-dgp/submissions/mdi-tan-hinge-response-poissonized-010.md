# MAR hinge response with propensity driven by a skewed design variable

## Research question

- **Primary domain.** missing_data
- **Keywords.** Nonlinearity; MAR; Response missingness
- **Question and intended use.** Estimate the superpopulation mean $E[Y]$ in a candidate StatArena evaluation design.
- **Behavior under test.** Assess population mean inference when selection follows a skewed observed design variable and the response curve has a squared hinge.

## Study design and data source

- **Motivation and references.** Zhiqiang Tan (2013). [Simple design-efficient calibration estimators for rejective and high-entropy sampling](https://doi.org/10.1093/biomet/ass090). Biometrika 100(2), 399–415. Checked in the published article hosted by the author. Section 5, journal p. 412, equations (14)–(15), linear calibration population. [Journal article](https://doi.org/10.1093/biomet/ass090) · [Version used](https://statweb.rutgers.edu/ztan/Publication/eff-calibration-Jun2013.pdf)
- **Population and sampling.** Rows are i.i.d. and the mask is drawn conditionally as given below. Under the stated MAR or MCAR law and positivity on the relevant support, the full-data target is identified from observed-data conditional laws. The proposed reference table has 1,000 units. The private configuration fixes the run settings.
- **Adaptations.** Preserve equations (14)–(15). The article repeatedly selects a fixed-size rejective sample from a fixed finite population. Adapt that design to independently sampled units with capped probabilities proportional to W and 10% expected observed responses. The target is the corresponding superpopulation mean.

## DAG and identification

- **Variables and causal structure.** The arrows encode the sampling and measurement process. O denotes the masked output field(s).
- **DAG edges.** `W -> Z, Z -> Y, W -> R, Y -> O, R -> O`
- **Assumptions.** Recording depends only on the always-observed information named in the recording equation. The observation probability is positive almost surely on that support.

## Variables and data-generating process

- **Variables and observed input.** The estimator receives `W`, `Z`, `Y_obs`, `R`. An unavailable value in Y is encoded as zero alongside R=0. Always apply R when interpreting the masked field. The Bernoulli observation rate is 10% by construction.
- **Draw order and scenarios.** Draw the variables in the equation order. There is one registered scenario with fixed settings. The run seed is a deterministic function of the replicate index.

### Structural equations

- **Structural parents.** `W -> Z, Z -> Y, W -> R, Y -> O, R -> O`

```math
\begin{aligned}
W_i\sim\chi^2_2,\quad (\delta_i,e_i)\sim N_2(0,I_2),\quad Z_i=2+0.5W_i+\delta_i ,\\
Y_i=1+Z_i+(Z_i-3)_+^2+e_i ,\\
R_i\mid W_i\sim\operatorname{Bernoulli}(\min\{1,kW_i\}),\quad E[\min\{1,kW\}]=0.10 ,\\
Y_{i,\mathrm{obs}}=R_i Y_i.
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $i,n$ | Row index and number of rows | One row per independent unit. n counts all units. |
| $W_i,Z_i,\delta_i,e_i,Y_i$ | Design auxiliary, outcome auxiliary and innovations | W is fully observed. The two unit Gaussian innovations are independent of W. |
| $(\cdot)_+,k$ | Positive part and calibration constant | The independent measurement law is calibrated to a 10% expected observation fraction. |
| $R_i$ | Observation flag | One means measured, zero means missing. |
| $O$ | Output node in the diagram | Collects the masked fields listed below. |
| $Y_{i,\mathrm{obs}}$ | Masked measurement | Column `Y_obs` contains the measured value when R=1. The zero at R=0 is a placeholder. |

## Data-generating process and estimand

- **Estimand.** Population mean. $\theta=E[Y]$ under the specified full-data population.
- **Truth check.** Integrate the conditional squared positive part over the exponential design driver. Check with the density of an exponential plus independent Gaussian and independently integrate the calibrated observation law. Exact case-specific reference values and any fixed query are supplied in the private archive.

## Benchmark comparison

- **Output and comparator.** Report a scalar estimate and a 95% interval where supported. Use the complete-case response mean as the baseline. A comparison using inverse estimated observation probabilities weights the same complete-case estimating equation. Fit the propensity using the always-observed selection variables and R. Unconditional MCAR weights cancel when normalized. Share the same observed tables and query parameters across methods.
- **Scoring and replication.** Use 1,000 independent attempted tables at the fixed reference settings. Report signed bias and RMSE among valid estimates. Summarize valid intervals by coverage and mean length. Divide the number of covering intervals by all attempts to report coverage accounting for failures. Include counts of failed point estimates and of invalid or missing intervals.

## Materials and access

- **Public materials.** [Journal article](https://doi.org/10.1093/biomet/ass090) · [Version used](https://statweb.rutgers.edu/ztan/Publication/eff-calibration-Jun2013.pdf). Linked papers remain under their publishers' or authors' terms.
- **Reproduction and protected materials.** The maintainer can extract `mdi-tan-hinge-response-poissonized-010.zip`, install `requirements.txt` on Python 3.12, and replay the archived `collect.py check --run` using the recorded smoke settings. The full generator, scenario configuration, run seed schedule, observed smoke sample, reference calculation and manifest accompany the private review package.
