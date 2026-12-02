# Best linear slope under a quadratic Gaussian response

## Research question

- **Primary domain.** `semi_supervised`
- **Keywords.** Nonlinearity; Linear projection; Model misspecification
- **Question and intended use.** Can unlabeled covariates improve inference for the best linear slope when the Gaussian response mean is quadratic? This is a candidate for semi-supervised point and interval evaluation.
- **Behavior under test.** The quadratic term violates a linear conditional mean. The slope of the population projection is still identified by covariance.

## Study design and data source

- **Motivation and references.** Azriel et al. (2022) describe the design in Section 5.1, equation (27) and Figure 1. The proposal selects the published quadratic coefficient 0.5, linear coefficient 1, and labeled size 100 with twice as many unlabeled observations. [Semi-Supervised Linear Regression](https://doi.org/10.1080/01621459.2021.1915320)
- **Population and sampling.** Each row represents one independently sampled individual. The labeled sample contains complete outcome and covariate pairs. The independent unlabeled sample contains covariates from the same population. The reference table has 100 labeled rows and 200 unlabeled rows.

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

- **Variables and observed input.** The table has one row per individual. Each method receives `X1`, `R` and `Y_obs`. A zero with $`R_i=0`$ denotes a missing label. The observed covariate and complete outcome are real-valued. Any fitted nuisance prediction uses labeled training rows and documents the training and validation split.
- **Draw order and scenarios.** Sample the covariates and complete outcome as specified below, independently for each individual. The first block supplies labels, and the second block supplies covariates with masked labels. Implementation may draw outcomes only for the rows where labels are revealed, which yields the same observed-data law.

### Structural equations

- **Structural parents.** `X -> Y, Y -> Y_obs, R -> Y_obs`

```math
\begin{aligned}
X_{i1},\epsilon_{Y,i}&\overset{\mathrm{iid}}{\sim}\mathcal N(0,1),\\
Y_i&=0.5X_{i1}^2+X_{i1}+\epsilon_{Y,i}.
\end{aligned}
```

```math
\begin{aligned}
(n_{\mathrm L}^0,n_{\mathrm U}^0)&=(100,200),\qquad n_0=n_{\mathrm L}^0+n_{\mathrm U}^0,\\
n_{\mathrm L}&=\max\left(1,\min\left(n-1,\left\lfloor \frac{n n_{\mathrm L}^0+\lfloor n_0/2\rfloor}{n_0}\right\rfloor\right)\right),\\
n_{\mathrm U}&=n-n_{\mathrm L},\qquad n\in\{2,3,\ldots\},\\
R_i&=\mathbf 1\{i\le n_{\mathrm L}\},\qquad Y_{\mathrm{obs},i}=R_iY_i.
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`i`$ | Individual index | $`i=1,\ldots,n`$. |
| $`n,n_0,n_{\mathrm L}^0,n_{\mathrm U}^0`$ | Requested and reference row counts | Total row count $`n`$ has reference $`n_0=300`$. The labeled and unlabeled reference counts are $`n_{\mathrm L}^0=100`$ and $`n_{\mathrm U}^0=200`$. |
| $`n_{\mathrm L},n_{\mathrm U},\mathbf 1`$ | Actual block sizes and indicator function | For nearest-integer allocation at other total sizes, use the displayed formula with both blocks nonempty. The indicator is one when its condition holds and zero otherwise. |
| $`X_{i1}`$ | Observed Gaussian covariate | Standard normal, observed for both blocks. |
| $`\epsilon_{Y,i}`$ | Outcome disturbance | Standard normal, independent of the covariate. |
| $`Y_i`$ | Complete continuous outcome | Conditional mean $`0.5X_{i1}^2+X_{i1}`$ and conditional variance 1. |
| $`R_i,Y_{\mathrm{obs},i}`$ | Label indicator and masked response | Columns R and Y_obs. For $`R_i=1`$, the table stores $`Y_i`$. For $`R_i=0`$, it stores the zero placeholder. |

## Data-generating process and estimand

- **Estimand.** Population least-squares projection slope. $`\beta^*=\arg\min_\beta\min_\alpha\mathbb E[(Y-\alpha-\beta X_1)^2]`$ in the common population.
- **Truth check.** The standard normal third moment is zero and its variance is 1, so $`\beta^*=\mathrm{Cov}(X_1,Y)/\mathrm{Var}(X_1)=0.5\mathbb E[X_1^3]+\mathbb E[X_1^2]=1`$. The intercept is $`\mathbb E[Y]=0.5`$.

## Benchmark comparison

- **Output and comparator.** Return the specified scalar estimand. Compare a semi-supervised method using the labeled and unlabeled blocks with labeled ordinary least squares with an intercept, computed from the identical supplied table using its labeled block.
- **Scoring and replication.** The proposed comparison attempts 1,000 independently seeded tables for the declared configuration, with paired inputs across methods and one preassigned seed per table. Report bias and RMSE per scenario over finite estimates. Report the number and frequency of failed or missing outputs over all attempted tables. Where a method supplies nominal 95% intervals, additionally report coverage and mean length among valid intervals and the number of missing or invalid intervals.

## Materials and access

- **Public materials.** The [generator](../../../../dgp-submissions/registry/generators/sspi-azriel-2022-quadratic-projection-v1.py) and [simulation package](../../../../dgp-submissions/incoming/sspi-mark8924-20261027-eight-mechanisms-v4.zip) are available in this repository.
- **Reproduction and protected materials.** Use the files in the `sspi-azriel-2022-quadratic-projection-v1/` folder of the simulation package and install the dependencies from `requirements.txt`. Load the default configuration in `config.json` and call `generate(config, 128, 1729)`. Check that 43 rows have labels and all unlabeled outcomes store zero. Compare `truth(config)` with the stated reference and run `verify(config)` for a separate check. Use a Python 3.12 environment. The example seed is for the reproducibility check.
