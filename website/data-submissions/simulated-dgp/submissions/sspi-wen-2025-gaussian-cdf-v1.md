# Marginal CDF inference with a sparse Gaussian signal

## Research question

- **Primary domain.** `semi_supervised`
- **Keywords.** Distribution function; Sparse signal; Gaussian response
- **Question and intended use.** Can unlabeled covariates improve inference for the marginal probability of a response at or below 1? This is a candidate for semi-supervised distribution evaluation.
- **Behavior under test.** Ten active covariates explain the response signal. The target is a marginal probability at a fixed threshold, while labels contain continuous outcomes.

## Study design and data source

- **Motivation and references.** Wen et al. (2025) describe the design in Section 3, Table 1 and Figure 1. Select the published 100-covariate setting with 1,000 labels and 10,000 additional covariate rows. The proposal evaluates the scalar CDF at 1, in the region considered in Figure 1. [Semi-supervised distribution learning](https://doi.org/10.1093/biomet/asae056)
- **Population and sampling.** Each row represents one independently sampled individual. The labeled sample contains complete outcome and covariate pairs. The independent unlabeled sample contains covariates from the same population. The reference table has 1,000 labeled rows and 10,000 unlabeled rows.

## DAG and identification

- **Variables and causal structure.** The covariate vector X is observed on every row. Y is the complete outcome. Fixed cohort indicator R and complete outcome Y determine the masked outcome Y_obs.
- **DAG edges.** `X -> Y, Y -> Y_obs, R -> Y_obs`
- **Assumptions.** The fixed labeling indices are assigned independently of generated values. The labeled joint law identifies the population target and the unlabeled observations identify the same marginal covariate law.

```mermaid
flowchart LR
    X["X (covariates)"] --> Y["Y (complete outcome)"]
    Y --> Y_obs["Y_obs (masked outcome)"]
    R["R (label indicator)"] --> Y_obs
```

## Variables and data-generating process

- **Variables and observed input.** The table has one row per individual. Each method receives `X1` through `X100`, `R` and `Y_obs`. A zero with $`R_i=0`$ denotes a missing label. The observed covariates and complete outcome are real-valued. Any fitted nuisance prediction uses labeled training rows and documents the training and validation split.
- **Draw order and scenarios.** Sample the covariates and complete outcome as specified below, independently for each individual. The first block supplies labels, and the second block supplies covariates with masked labels. Implementation may draw outcomes only for the rows where labels are revealed, which yields the same observed-data law.

### Structural equations

- **Structural parents.** `X -> Y, Y -> Y_obs, R -> Y_obs`

```math
\begin{aligned}
X_i&\sim\mathcal N_{100}(0,I_{100}),\\
\epsilon_{Y,i}&\sim\mathcal N(0,1),\qquad\epsilon_{Y,i}\perp X_i,\\
Y_i&=\frac{1}{\sqrt{10}}\sum_{j=1}^{10}X_{ij}+0.5\epsilon_{Y,i}.
\end{aligned}
```

```math
\begin{aligned}
(n_{\mathrm L}^0,n_{\mathrm U}^0)&=(1000,10000),\qquad n_0=n_{\mathrm L}^0+n_{\mathrm U}^0,\\
n_{\mathrm L}&=\max\left(1,\min\left(n-1,\left\lfloor \frac{n n_{\mathrm L}^0+\lfloor n_0/2\rfloor}{n_0}\right\rfloor\right)\right),\\
n_{\mathrm U}&=n-n_{\mathrm L},\qquad n\in\{2,3,\ldots\},\\
R_i&=\mathbf 1\{i\le n_{\mathrm L}\},\qquad Y_{\mathrm{obs},i}=R_iY_i.
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`i,j,k`$ | Individual and coordinate indices | $`i=1,\ldots,n`$. Coordinate indices run from 1 through 100 unless specified. |
| $`n,n_0,n_{\mathrm L}^0,n_{\mathrm U}^0`$ | Requested and reference row counts | Total row count $`n`$ has reference $`n_0=11000`$. The labeled and unlabeled reference counts are $`n_{\mathrm L}^0=1000`$ and $`n_{\mathrm U}^0=10000`$. |
| $`n_{\mathrm L},n_{\mathrm U},\mathbf 1`$ | Actual block sizes and indicator function | For nearest-integer allocation at other total sizes, use the displayed formula with both blocks nonempty. The indicator is one when its condition holds and zero otherwise. |
| $`X_i,X_{ij},I_{100}`$ | Observed vector, coordinate and identity covariance | 100 independent standard normal coordinates, observed for both blocks. |
| $`\epsilon_{Y,i}`$ | Outcome disturbance | Independent standard normal. Its scaling gives residual variance 0.25. |
| $`Y_i`$ | Complete continuous outcome | Conditional mean $`(\sum_{j=1}^{10}X_{ij})/\sqrt{10}`$ and conditional variance 0.25. |
| $`R_i,Y_{\mathrm{obs},i}`$ | Label indicator and masked response | Columns R and Y_obs. For $`R_i=1`$, the table stores $`Y_i`$. For $`R_i=0`$, it stores the zero placeholder. |

## Data-generating process and estimand

- **Estimand.** Marginal population cumulative distribution function. $`F_Y(1)=\Pr(Y\le1)`$ in the common population.
- **Truth check.** The normalized sum has standard normal law and is independent of the outcome disturbance. Thus $`Y\sim\mathcal N(0,1.25)`$ and $`F_Y(1)=\Phi(1/\sqrt{1.25})\approx0.8144533152`$, where $`\Phi`$ denotes the standard normal CDF.

## Benchmark comparison

- **Output and comparator.** Return the specified scalar estimand. Compare a semi-supervised method using the labeled and unlabeled blocks with the labeled empirical fraction at or below 1, computed from the identical supplied table using its labeled block.
- **Scoring and replication.** The proposed comparison attempts 1,000 independently seeded tables for the declared configuration, with paired inputs across methods and one preassigned seed per table. Report bias and RMSE per scenario over finite estimates. Report the number and frequency of failed or missing outputs over all attempted tables. Where a method supplies nominal 95% intervals, additionally report coverage and mean length among valid intervals and the number of missing or invalid intervals.

## Materials and access

- **Public materials.** The [generator](../../../../dgp-submissions/registry/generators/sspi-wen-2025-gaussian-cdf-v1.py) and [simulation package](../../../../dgp-submissions/incoming/sspi-mark8924-20261027-eight-mechanisms-v4.zip) are available in this repository.
- **Reproduction and protected materials.** Use the files in the `sspi-wen-2025-gaussian-cdf-v1/` folder of the simulation package and install the dependencies from `requirements.txt`. Load the default configuration in `config.json` and call `generate(config, 128, 1729)`. Check that 12 rows have labels and all unlabeled outcomes store zero. Compare `truth(config)` with the stated reference and run `verify(config)` for a separate check. Use a Python 3.12 environment. The example seed is for the reproducibility check.
