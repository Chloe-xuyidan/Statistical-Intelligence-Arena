# Explained variance for dense decaying regression with AR covariance

## Research question

- **Primary domain.** `semi_supervised`
- **Keywords.** High dimensionality; Explained variance; Correlated covariates
- **Question and intended use.** How accurately can semi-supervised methods estimate the population variance explained by a dense, decaying linear signal? This is a candidate for high-dimensional inference evaluation.
- **Behavior under test.** The covariate dimension exceeds the labeled sample size, and correlated predictors with small but nonzero coefficients all contribute to the scalar target.

## Study design and data source

- **Motivation and references.** Cai and Guo (2020) describe the design in equation (1), Section 6.1 Setting 4 and Table 1. Select the setting with 800 covariates and 2,000 unlabeled observations. The explained-variance calculation keeps all 800 nonzero terms. [Semisupervised inference for explained variance in high dimensional linear regression and its applications](https://doi.org/10.1111/rssb.12357)
- **Population and sampling.** Each row represents one independently sampled individual. The labeled sample contains complete outcome and covariate pairs. The independent unlabeled sample contains covariates from the same population. The reference table has 400 labeled rows and 2,000 unlabeled rows.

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

- **Variables and observed input.** The table has one row per individual. Each method receives `X1` through `X800`, `R` and `Y_obs`. A zero with $`R_i=0`$ denotes a missing label. All 800 covariates and the complete outcome are real-valued. Any fitted nuisance prediction uses labeled training rows and documents the training and validation split.
- **Draw order and scenarios.** Sample the covariates and complete outcome as specified below, independently for each individual. The first block supplies labels, and the second block supplies covariates with masked labels. Implementation may draw outcomes only for the rows where labels are revealed, which yields the same observed-data law.

### Structural equations

- **Structural parents.** `X -> Y, Y -> Y_obs, R -> Y_obs`

```math
\begin{aligned}
X_i&\sim\mathcal N_{800}(0,\Sigma),\qquad \Sigma_{jk}=0.5^{\lvert j-k\rvert},\\
\epsilon_{Y,i}&\sim\mathcal N(0,1),\qquad \epsilon_{Y,i}\perp X_i,\\
\beta_j&=1.5(0.8)^j,\qquad Y_i=\sum_{j=1}^{800}\beta_j X_{ij}+\epsilon_{Y,i}.
\end{aligned}
```

```math
\begin{aligned}
(n_{\mathrm L}^0,n_{\mathrm U}^0)&=(400,2000),\qquad n_0=n_{\mathrm L}^0+n_{\mathrm U}^0,\\
n_{\mathrm L}&=\max\left(1,\min\left(n-1,\left\lfloor \frac{n n_{\mathrm L}^0+\lfloor n_0/2\rfloor}{n_0}\right\rfloor\right)\right),\\
n_{\mathrm U}&=n-n_{\mathrm L},\qquad n\in\{2,3,\ldots\},\\
R_i&=\mathbf 1\{i\le n_{\mathrm L}\},\qquad Y_{\mathrm{obs},i}=R_iY_i.
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`i,j,k`$ | Individual and coordinate indices | $`i=1,\ldots,n`$. Coordinate indices run from 1 through 800 unless specified. |
| $`n,n_0,n_{\mathrm L}^0,n_{\mathrm U}^0`$ | Requested and reference row counts | Total row count $`n`$ has reference $`n_0=2400`$. The labeled and unlabeled reference counts are $`n_{\mathrm L}^0=400`$ and $`n_{\mathrm U}^0=2000`$. |
| $`n_{\mathrm L},n_{\mathrm U},\mathbf 1`$ | Actual block sizes and indicator function | For nearest-integer allocation at other total sizes, use the displayed formula with both blocks nonempty. The indicator is one when its condition holds and zero otherwise. |
| $`X_i,X_{ij},\Sigma`$ | Observed Gaussian vector and covariance | Coordinate $`X_{ij}`$ is observed for both blocks. The AR(1) covariance is $`\Sigma_{jk}=0.5^{\lvert j-k\rvert}`$. |
| $`\epsilon_{Y,i}`$ | Outcome disturbance | Standard normal and independent of the covariate vector. |
| $`\beta_j`$ | Fixed dense coefficients | $`1.5(0.8)^j`$ for $`j=1,\ldots,800`$, shared across all rows and replications. |
| $`Y_i`$ | Complete continuous outcome | Conditional mean $`\sum_{j=1}^{800}1.5(0.8)^jX_{ij}`$ and conditional variance 1. |
| $`R_i,Y_{\mathrm{obs},i}`$ | Label indicator and masked response | Columns R and Y_obs. For $`R_i=1`$, the table stores $`Y_i`$. For $`R_i=0`$, it stores the zero placeholder. |

## Data-generating process and estimand

- **Estimand.** Population explained variance. $`\mathrm{Var}\{\mathbb E[Y\mid X]\}=\beta^\top\Sigma\beta`$ in the common population, on the squared response scale.
- **Truth check.** Sum all 640,000 pairs in $`\sum_{j,k=1}^{800}\{1.5(0.8)^j\}\{1.5(0.8)^k\}0.5^{\lvert j-k\rvert}\approx9.3333333333`$. An independent check can expand the signal in the independent Gaussian innovations of the stationary AR(1) generator and sum their squared weights.

## Benchmark comparison

- **Output and comparator.** Return the specified scalar estimand. Compare a semi-supervised method using the labeled and unlabeled blocks with a labeled-only regularized plug-in based on a cross-validated ridge fit and the labeled sample covariance, computed from the identical supplied table using its labeled block.
- **Scoring and replication.** The proposed comparison attempts 1,000 independently seeded tables for the declared configuration, with paired inputs across methods and one preassigned seed per table. Report bias and RMSE per scenario over finite estimates. Report the number and frequency of failed or missing outputs over all attempted tables. Where a method supplies nominal 95% intervals, additionally report coverage and mean length among valid intervals and the number of missing or invalid intervals.

## Materials and access

- **Public materials.** The [generator](../../../../dgp-submissions/registry/generators/sspi-cai-guo-2020-dense-explained-variance-v1.py) and [simulation package](../../../../dgp-submissions/incoming/sspi-mark8924-20261027-eight-mechanisms-v4.zip) are available in this repository.
- **Reproduction and protected materials.** Use the files in the `sspi-cai-guo-2020-dense-explained-variance-v1/` folder of the simulation package and install the dependencies from `requirements.txt`. Load the default configuration in `config.json` and call `generate(config, 128, 1729)`. Check that 21 rows have labels and all unlabeled outcomes store zero. Compare `truth(config)` with the stated reference and run `verify(config)` for a separate check. Use a Python 3.12 environment. The example seed is for the reproducibility check.
