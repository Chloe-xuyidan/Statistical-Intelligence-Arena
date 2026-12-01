# Equicorrelated high-dimensional additive sine mean

## Research question

- **Primary domain.** `semi_supervised`
- **Keywords.** Nonlinearity; High dimensionality; Equicorrelated covariates
- **Question and intended use.** Can semi-supervised methods estimate the population response mean with many weak and nonlinear covariate contributions? This is a candidate for high-dimensional mean inference.
- **Behavior under test.** All 1,000 observed covariates enter through separate odd sine terms with geometrically decaying weights. Symmetry makes the population mean exactly zero.

## Study design and data source

- **Motivation and references.** Zhang and Bradic (2022) describe the design in Section 5.1, Model 3. Use the Model 3 covariance, 1,000 stochastic covariates, 100 labels and 1,000 additional covariate rows. The source dimension of 1,001 includes the intercept. [High-dimensional semi-supervised learning: in search of optimal inference of the mean](https://doi.org/10.1093/biomet/asab042)
- **Population and sampling.** Each row represents one independently sampled individual. The labeled sample contains complete outcome and covariate pairs. The independent unlabeled sample contains covariates from the same population. The reference table has 100 labeled rows and 1,000 unlabeled rows.

## DAG and identification

- **Variables and causal structure.** X_latent is a shared row-level Gaussian factor inducing equicorrelation among the observed covariates. X generates the complete outcome. Fixed cohort indicator R and complete outcome Y determine the masked outcome Y_obs.
- **DAG edges.** `X_latent -> X, X -> Y, Y -> Y_obs, R -> Y_obs`
- **Assumptions.** The fixed labeling indices are assigned independently of generated values. The labeled joint law identifies the population target and the unlabeled observations identify the same marginal covariate law.

```mermaid
flowchart LR
    X_latent["X_latent (shared Gaussian factor)"] --> X["X (covariates)"]
    X --> Y["Y (complete outcome)"]
    Y --> Y_obs["Y_obs (masked outcome)"]
    R["R (label indicator)"] --> Y_obs
```

## Variables and data-generating process

- **Variables and observed input.** The table has one row per individual. Each method receives `X1` through `X1000`, `R` and `Y_obs`. A zero with $`R_i=0`$ denotes a missing label. The observed covariates and complete outcome are real-valued. Any fitted nuisance prediction uses labeled training rows and documents the training and validation split.
- **Draw order and scenarios.** Sample the covariates and complete outcome as specified below, independently for each individual. The first block supplies labels, and the second block supplies covariates with masked labels. Implementation may draw outcomes only for the rows where labels are revealed, which yields the same observed-data law.

### Structural equations

- **Structural parents.** `X_latent -> X, X -> Y, Y -> Y_obs, R -> Y_obs`

```math
\begin{aligned}
p&=1001,\\
X_{\mathrm{latent},i},\epsilon_{X,i1},\ldots,\epsilon_{X,i,1000}&\overset{\mathrm{iid}}{\sim}\mathcal N(0,1),\\
X_{ij}&=\sqrt{1-1/p}\,\epsilon_{X,ij}+\sqrt{1/(2p)}\,X_{\mathrm{latent},i}\quad (j=1,\ldots,1000),\\
\epsilon_{Y,i}&\sim\mathcal N(0,0.25),\qquad \epsilon_{Y,i}\perp (X_{\mathrm{latent},i},\epsilon_{X,i1},\ldots,\epsilon_{X,i,1000}),\\
Y_i&=\sum_{j=1}^{1000}0.7^{j-1}\sin(X_{ij})+\epsilon_{Y,i}.
\end{aligned}
```

```math
\begin{aligned}
(n_{\mathrm L}^0,n_{\mathrm U}^0)&=(100,1000),\qquad n_0=n_{\mathrm L}^0+n_{\mathrm U}^0,\\
n_{\mathrm L}&=\max\left(1,\min\left(n-1,\left\lfloor \frac{n n_{\mathrm L}^0}{n_0}\right\rfloor\right)\right),\\
n_{\mathrm U}&=n-n_{\mathrm L},\qquad n\in\{2,3,\ldots\},\\
R_i&=\mathbf 1\{i\le n_{\mathrm L}\},\qquad Y_{\mathrm{obs},i}=R_iY_i.
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`i,j,k`$ | Individual and coordinate indices | $`i=1,\ldots,n`$. Coordinate indices run from 1 through 1000 unless specified. |
| $`n,n_0,n_{\mathrm L}^0,n_{\mathrm U}^0`$ | Requested and reference row counts | Total row count $`n`$ has reference $`n_0=1100`$. The labeled and unlabeled reference counts are $`n_{\mathrm L}^0=100`$ and $`n_{\mathrm U}^0=1000`$. |
| $`n_{\mathrm L},n_{\mathrm U},\mathbf 1`$ | Actual block sizes and indicator function | For floor allocation at other total sizes, use the displayed formula with both blocks nonempty. The indicator is one when its condition holds and zero otherwise. |
| $`p`$ | Source dimension including the intercept | 1,001, with 1,000 stochastic covariates. |
| $`X_{\mathrm{latent},i},\epsilon_{X,ij}`$ | Gaussian factor and coordinate disturbances | Independent standard normals. A single factor is shared across the coordinates of an individual. |
| $`X_i,X_{ij}`$ | Observed vector and coordinate | The variance of a coordinate is $`1-1/(2p)`$ and the covariance of distinct coordinates is $`1/(2p)`$. |
| $`\epsilon_{Y,i}`$ | Outcome disturbance | Independent Gaussian with standard deviation 0.5. |
| $`Y_i`$ | Complete continuous outcome | Conditional mean $`\sum_{j=1}^{1000}0.7^{j-1}\sin(X_{ij})`$ and conditional variance 0.25. |
| $`R_i,Y_{\mathrm{obs},i}`$ | Label indicator and masked response | Columns R and Y_obs. For $`R_i=1`$, the table stores $`Y_i`$. For $`R_i=0`$, it stores the zero placeholder. |

## Data-generating process and estimand

- **Estimand.** Population outcome mean. $`\theta=\mathbb E[Y]`$ in the common labeled and unlabeled population.
- **Truth check.** Each marginal covariate distribution is centered and symmetric, with $`\mathbb E[\sin(X_j)]=0`$. Sum these expectations and add the zero-mean disturbance to obtain $`\mathbb E[Y]=0`$.

## Benchmark comparison

- **Output and comparator.** Return the specified scalar estimand. Compare a semi-supervised method using the labeled and unlabeled blocks with the labeled sample mean, computed from the identical supplied table using its labeled block.
- **Scoring and replication.** The proposed comparison attempts 1,000 independently seeded tables for the declared configuration, with paired inputs across methods and one preassigned seed per table. Report bias and RMSE per scenario over finite estimates. Report the number and frequency of failed or missing outputs over all attempted tables. Where a method supplies nominal 95% intervals, additionally report coverage and mean length among valid intervals and the number of missing or invalid intervals.

## Materials and access

- **Public materials.** The [generator](../../../../dgp-submissions/registry/generators/sspi-zhang-bradic-202206-additive-sine-v1.py) and [simulation package](../../../../dgp-submissions/incoming/SSPI_8_DGP_submission_20261028.zip) are available in this repository.
- **Reproduction and protected materials.** Use the files in the `sspi-zhang-bradic-202206-additive-sine-v1/` folder of the simulation package and install the dependencies from `requirements.txt`. Load the default configuration in `config.json` and call `generate(config, 128, 1729)`. Check that 11 rows have labels and all unlabeled outcomes store zero. Compare `truth(config)` with the stated reference and run `verify(config)` for a separate check. Use a Python 3.12 environment. The example seed is for the reproducibility check.
