# Outcome mean with Poisson covariates and a Poisson response

## Research question

- **Primary domain.** `semi_supervised`
- **Keywords.** Count outcome; Conditional Poisson variation
- **Question and intended use.** Can unlabeled count covariates improve inference for a marginal count mean when only one covariate determines the outcome rate? This is a candidate for semi-supervised mean evaluation.
- **Behavior under test.** The conditional outcome mean and variance both rise linearly with the first count covariate. Other measured counts offer no population-level predictive information.

## Study design and data source

- **Motivation and references.** Zhang, Brown, and Cai (2019) describe the design in Section 4, Setting 3, and Table 1 of arXiv v2. Select the ten-covariate setting with 100 labels and 1,000 additional covariate rows. [Semi-supervised inference: General theory and estimation of means](https://doi.org/10.1214/18-AOS1756) [arXiv v2](https://arxiv.org/abs/1606.07268v2)
- **Population and sampling.** Each row represents one independently sampled individual. The labeled sample contains complete outcome and covariate pairs. The independent unlabeled sample contains covariates from the same population. The reference table has 100 labeled rows and 1,000 unlabeled rows.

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

- **Variables and observed input.** The table has one row per individual. Each method receives `X1` through `X10`, `R` and `Y_obs`. A zero with $`R_i=0`$ denotes a missing label. The observed covariates and complete outcome are nonnegative integer counts. Any fitted nuisance prediction uses labeled training rows and documents the training and validation split.
- **Draw order and scenarios.** Sample the covariates and complete outcome as specified below, independently for each individual. The first block supplies labels, and the second block supplies covariates with masked labels. Implementation may draw outcomes only for the rows where labels are revealed, which yields the same observed-data law.

### Structural equations

- **Structural parents.** `X -> Y, Y -> Y_obs, R -> Y_obs`

```math
\begin{aligned}
X_{ij}&\overset{\mathrm{iid}}{\sim}\mathrm{Poisson}(10)\quad(j=1,\ldots,10),\\
Y_i\mid X_i&\sim\mathrm{Poisson}(10X_{i1}).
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
| $`i,j,k`$ | Individual and coordinate indices | $`i=1,\ldots,n`$. Coordinate indices run from 1 through 10 unless specified. |
| $`n,n_0,n_{\mathrm L}^0,n_{\mathrm U}^0`$ | Requested and reference row counts | Total row count $`n`$ has reference $`n_0=1100`$. The labeled and unlabeled reference counts are $`n_{\mathrm L}^0=100`$ and $`n_{\mathrm U}^0=1000`$. |
| $`n_{\mathrm L},n_{\mathrm U},\mathbf 1`$ | Actual block sizes and indicator function | For floor allocation at other total sizes, use the displayed formula with both blocks nonempty. The indicator is one when its condition holds and zero otherwise. |
| $`X_i,X_{ij}`$ | Observed count covariates | Ten independent Poisson draws per individual with rate 10. |
| $`Y_i`$ | Complete count outcome | Conditionally Poisson with rate $`10X_{i1}`$, independently drawn across rows conditional on their covariates. |
| $`R_i,Y_{\mathrm{obs},i}`$ | Label indicator and masked response | Columns R and Y_obs. For $`R_i=1`$, the table stores $`Y_i`$. For $`R_i=0`$, it stores the zero placeholder. |

## Data-generating process and estimand

- **Estimand.** Population outcome mean. $`\theta=\mathbb E[Y]`$ in the common labeled and unlabeled population.
- **Truth check.** Iterated expectation gives $`\mathbb E[Y]=\mathbb E[10X_1]=10\cdot10=100`$.

## Benchmark comparison

- **Output and comparator.** Return the specified scalar estimand. Compare a semi-supervised method using the labeled and unlabeled blocks with the labeled sample mean, computed from the identical supplied table using its labeled block.
- **Scoring and replication.** The proposed comparison attempts 1,000 independently seeded tables for the declared configuration, with paired inputs across methods and one preassigned seed per table. Report bias and RMSE per scenario over finite estimates. Report the number and frequency of failed or missing outputs over all attempted tables. Where a method supplies nominal 95% intervals, additionally report coverage and mean length among valid intervals and the number of missing or invalid intervals.

## Materials and access

- **Public materials.** The [generator](../../../../dgp-submissions/registry/generators/sspi-zhang-brown-cai-201910-poisson-v1.py) and [simulation package](../../../../dgp-submissions/incoming/SSPI_8_DGP_submission_20261028.zip) are available in this repository.
- **Reproduction and protected materials.** Use the files in the `sspi-zhang-brown-cai-201910-poisson-v1/` folder of the simulation package and install the dependencies from `requirements.txt`. Load the default configuration in `config.json` and call `generate(config, 128, 1729)`. Check that 11 rows have labels and all unlabeled outcomes store zero. Compare `truth(config)` with the stated reference and run `verify(config)` for a separate check. Use a Python 3.12 environment. The example seed is for the reproducibility check.
