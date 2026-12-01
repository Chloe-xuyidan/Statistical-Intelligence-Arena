# Population mean with a miscalibrated three-level surrogate

## Research question

- **Primary domain.** `semi_supervised`
- **Keywords.** Surrogate prediction; Calibration; Finite mixture
- **Question and intended use.** Can a miscalibrated categorical prediction improve inference for the population outcome mean? This is a candidate for comparing surrogate recalibration methods.
- **Behavior under test.** The surrogate takes three values, with conditional outcome means $`(-2,0,4)`$. An estimator can learn the conditional means from labels and exploit the surrogate frequencies in the unlabeled sample.

## Study design and data source

- **Motivation and references.** Ji, Lei, and Zrnic (2026) describe the design in Section 4.3.1, Appendix E.1.3 and Figure 6. Use the plotted component mean 4 for level 3 along with the source component means for levels 1 and 2, unit noise variance and sample sizes. [Predictions as Surrogates: Revisiting Surrogate Outcomes in the Age of AI](https://doi.org/10.1093/biomet/asag053)
- **Population and sampling.** Each row represents one independently sampled individual. The labeled sample contains complete outcome and covariate pairs. The independent unlabeled sample contains covariates from the same population. The reference table has 1,000 labeled rows and 9,000 unlabeled rows.

## DAG and identification

- **Variables and causal structure.** X is the observed three-level surrogate, and its level indexes the conditional distribution of outcome Y. Fixed cohort indicator R and complete outcome Y determine the masked outcome Y_obs.
- **DAG edges.** `X -> Y, Y -> Y_obs, R -> Y_obs`
- **Assumptions.** The fixed labeling indices are assigned independently of generated values. The labeled joint law identifies the population target and the unlabeled observations identify the same marginal covariate law.

```mermaid
flowchart LR
    X["X (observed surrogate)"] --> Y["Y (complete outcome)"]
    Y --> Y_obs["Y_obs (masked outcome)"]
    R["R (label indicator)"] --> Y_obs
```

## Variables and data-generating process

- **Variables and observed input.** The table has one row per individual. Each method receives `X1`, `R` and `Y_obs`. A zero with $`R_i=0`$ denotes a missing label. X1 is the fixed stylized prediction supplied on every row, taking integer values 1, 2 and 3. The complete outcome is continuous. Any fitted recalibration uses labeled training rows and documents its splitting and validation rules.
- **Draw order and scenarios.** Sample the covariates and complete outcome as specified below, independently for each individual. The first block supplies labels, and the second block supplies covariates with masked labels. Implementation may draw outcomes only for the rows where labels are revealed, which yields the same observed-data law.

### Structural equations

- **Structural parents.** `X -> Y, Y -> Y_obs, R -> Y_obs`

```math
\begin{aligned}
X_{i1}&\sim\mathrm{Uniform}\{1,2,3\},\\
\mu_1&=-2,\qquad \mu_2=0,\qquad \mu_3=4,\\
\epsilon_{Y,i}&\sim \mathcal N(0,1),\qquad \epsilon_{Y,i}\perp X_{i1},\\
Y_i&=\mu_{X_{i1}}+\epsilon_{Y,i}.
\end{aligned}
```

```math
\begin{aligned}
(n_{\mathrm L}^0,n_{\mathrm U}^0)&=(1000,9000),\qquad n_0=n_{\mathrm L}^0+n_{\mathrm U}^0,\\
n_{\mathrm L}&=\max\left(1,\min\left(n-1,\left\lfloor \frac{n n_{\mathrm L}^0+\lfloor n_0/2\rfloor}{n_0}\right\rfloor\right)\right),\\
n_{\mathrm U}&=n-n_{\mathrm L},\qquad n\in\{2,3,\ldots\},\\
R_i&=\mathbf 1\{i\le n_{\mathrm L}\},\qquad Y_{\mathrm{obs},i}=R_iY_i.
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`i`$ | Individual index | $`i=1,\ldots,n`$. |
| $`n,n_0,n_{\mathrm L}^0,n_{\mathrm U}^0`$ | Requested and reference row counts | Total row count $`n`$ has reference $`n_0=10000`$. The labeled and unlabeled reference counts are $`n_{\mathrm L}^0=1000`$ and $`n_{\mathrm U}^0=9000`$. |
| $`n_{\mathrm L},n_{\mathrm U},\mathbf 1`$ | Actual block sizes and indicator function | For nearest-integer allocation at other total sizes, use the displayed formula with both blocks nonempty. The indicator is one when its condition holds and zero otherwise. |
| $`X_{i1}`$ | Observed surrogate prediction | Uniform categorically over levels 1, 2 and 3. Every unit receives its simulated surrogate before label masking. |
| $`\mu_1,\mu_2,\mu_3`$ | Fixed component means | $`(-2,0,4)`$ for levels 1, 2 and 3 respectively. |
| $`\epsilon_{Y,i}`$ | Outcome disturbance | Independent standard normal, independent of the surrogate. |
| $`Y_i`$ | Complete continuous outcome | Gaussian given the stratum, with mean $`\mu_{X_{i1}}`$ and variance 1. |
| $`R_i,Y_{\mathrm{obs},i}`$ | Label indicator and masked response | Columns R and Y_obs. For $`R_i=1`$, the table stores $`Y_i`$. For $`R_i=0`$, it stores the zero placeholder. |

## Data-generating process and estimand

- **Estimand.** Population outcome mean. $`\theta=\mathbb E[Y]`$ in the common labeled and unlabeled population.
- **Truth check.** Average the three equally likely conditional means to obtain $`\mathbb E[Y]=(-2+0+4)/3=2/3`$. An independent integration of the three normal densities gives the same value.

## Benchmark comparison

- **Output and comparator.** Return the specified scalar estimand. Compare a semi-supervised method using the labeled and unlabeled blocks with the labeled sample mean, computed from the identical supplied table using its labeled block.
- **Scoring and replication.** The proposed comparison attempts 1,000 independently seeded tables for the declared configuration, with paired inputs across methods and one preassigned seed per table. Report bias and RMSE per scenario over finite estimates. Report the number and frequency of failed or missing outputs over all attempted tables. Where a method supplies nominal 95% intervals, additionally report coverage and mean length among valid intervals and the number of missing or invalid intervals.

## Materials and access

- **Public materials.** The [generator](../../../../dgp-submissions/registry/generators/sspi-ji-2026-discrete-surrogate-mean-v1.py) and [simulation package](../../../../dgp-submissions/incoming/sspi-mark8924-20261027-eight-mechanisms-v4.zip) are available in this repository.
- **Reproduction and protected materials.** Use the files in the `sspi-ji-2026-discrete-surrogate-mean-v1/` folder of the simulation package and install the dependencies from `requirements.txt`. Load the default configuration in `config.json` and call `generate(config, 128, 1729)`. Check that 13 rows have labels and all unlabeled outcomes store zero. Compare `truth(config)` with the stated reference and run `verify(config)` for a separate check. Use a Python 3.12 environment. The example seed is for the reproducibility check.
