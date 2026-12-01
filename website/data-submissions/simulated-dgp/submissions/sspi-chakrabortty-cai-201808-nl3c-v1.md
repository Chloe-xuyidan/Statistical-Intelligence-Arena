# Three-component quadratic projection intercept

## Research question

- **Primary domain.** `semi_supervised`
- **Keywords.** Interactions; Quadratic index; Truncated covariates
- **Question and intended use.** Can an unlabeled covariate sample improve estimation of the population linear projection intercept under a nonlinear response? This is a candidate for semi-supervised inference evaluation.
- **Behavior under test.** An interaction and a squared index combine to set the population intercept. The two signal vectors change how many of their coordinates overlap with the interaction index.

## Study design and data source

- **Motivation and references.** Chakrabortty and Cai (2018) describe the design in Section 6.1, model (iv). Use the two source coefficient vectors at covariate dimension 10. The source restricts the covariates to a bounded cube. This implementation defines the restriction by conditional truncation via rejection. [Efficient and adaptive linear regression in semi-supervised settings](https://doi.org/10.1214/17-AOS1594)
- **Population and sampling.** Each row represents one independently sampled individual. The labeled sample contains complete outcome and covariate pairs. The independent unlabeled sample contains covariates from the same population. The reference table has 500 labeled rows and 10,000 unlabeled rows.

## DAG and identification

- **Variables and causal structure.** The covariate vector X is observed on every row. Y is the complete outcome. Fixed cohort indicator R and complete outcome Y determine the masked outcome Y_obs. The graph applies to both scenarios.
- **DAG edges.** `X -> Y, Y -> Y_obs, R -> Y_obs`
- **Assumptions.** The fixed labeling indices are assigned independently of generated values. The labeled joint law identifies the population target and the unlabeled observations identify the same marginal covariate law.

```mermaid
flowchart LR
    X["X (covariates)"] --> Y["Y (complete outcome)"]
    Y --> Y_obs["Y_obs (masked outcome)"]
    R["R (label indicator)"] --> Y_obs
```

## Variables and data-generating process

- **Variables and observed input.** The table has one row per individual. Each method receives `X1` through `X10`, `R` and `Y_obs`. A zero with $`R_i=0`$ denotes a missing label. The ten covariates lie in $`[-5,5]^{10}`$ and the complete outcome is real-valued. Any fitted nuisance prediction uses labeled training rows and documents the training and validation split.
- **Draw order and scenarios.** Draw the ten covariates independently from the stated truncated normal law. In the labeled block, use the outcome equation below with the configuration-specific signal vector and independent outcome noise. Both configurations use 500 labeled rows and 10,000 covariate-only rows. Store the zero placeholder in the unlabeled block.

### Structural equations

- **Structural parents.** `X -> Y, Y -> Y_obs, R -> Y_obs`

```math
\begin{aligned}
X_{ij}&\overset{\mathrm{iid}}{\sim}\mathcal N(0,1)\mid -5\le X_{ij}\le5,\quad j=1,\ldots,10,\\
\epsilon_{Y,i}&\sim\mathcal N(0,1),\qquad\epsilon_{Y,i}\perp X_i,\\
b_1&=(1,1,1,1,1,0,0,0,0,0)^\top,\quad b_2=(1,1,1,1,1,1,1,1,1,1)^\top,\\
\delta&=(0,0,0,0,0,1,1,1,1,1)^\top,\quad \omega=(1,0,1,0,1,0,1,0,1,0)^\top,\\
Y_i&=(X_i^\top b)(1+X_i^\top\delta)+(X_i^\top\omega)^2+\epsilon_{Y,i},\quad b\in\{b_1,b_2\}.
\end{aligned}
```

```math
\begin{aligned}
(n_{\mathrm L}^0,n_{\mathrm U}^0)&=(500,10000),\qquad n_0=n_{\mathrm L}^0+n_{\mathrm U}^0,\\
n_{\mathrm L}&=\max\left(1,\min\left(n-1,\left\lfloor \frac{n n_{\mathrm L}^0}{n_0}\right\rfloor\right)\right),\\
n_{\mathrm U}&=n-n_{\mathrm L},\qquad n\in\{2,3,\ldots\},\\
R_i&=\mathbf 1\{i\le n_{\mathrm L}\},\qquad Y_{\mathrm{obs},i}=R_iY_i.
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`i,j,k`$ | Individual and coordinate indices | $`i=1,\ldots,n`$. Coordinate indices run from 1 through 10 unless specified. |
| $`n,n_0,n_{\mathrm L}^0,n_{\mathrm U}^0`$ | Requested and reference row counts | Total row count $`n`$ has reference $`n_0=10500`$. The labeled and unlabeled reference counts are $`n_{\mathrm L}^0=500`$ and $`n_{\mathrm U}^0=10000`$. |
| $`n_{\mathrm L},n_{\mathrm U},\mathbf 1`$ | Actual block sizes and indicator function | For floor allocation at other total sizes, use the displayed formula with both blocks nonempty. The indicator is one when its condition holds and zero otherwise. |
| $`X_i,X_{ij}`$ | Observed vector and coordinate | $`X_{ij}`$ is a standard normal truncated symmetrically to $`[-5,5]`$; coordinates are independent. |
| $`\epsilon_{Y,i}`$ | Outcome disturbance | Independent standard normal noise. |
| $`b,b_1,b_2,\delta`$ | Fixed coefficient vectors | $`b=b_1=(1,1,1,1,1,0,0,0,0,0)^\top`$ in the `source_b1_conditional_truncation` configuration. $`b=b_2=(1,1,1,1,1,1,1,1,1,1)^\top`$ in the `source_b2_conditional_truncation` configuration. $`\delta=(0,0,0,0,0,1,1,1,1,1)^\top`$ in both. |
| $`\omega`$ | Fixed squared-index coefficients | $`(1,0,1,0,1,0,1,0,1,0)^\top`$ in both scenarios. |
| $`Y_i`$ | Complete continuous outcome | Conditional mean $`(X_i^\top b)(1+X_i^\top\delta)+(X_i^\top\omega)^2`$ and conditional variance 1. |
| $`R_i,Y_{\mathrm{obs},i}`$ | Label indicator and masked response | Columns R and Y_obs. For $`R_i=1`$, the table stores $`Y_i`$. For $`R_i=0`$, it stores the zero placeholder. |

## Data-generating process and estimand

- **Estimand.** Population least-squares projection intercept. The scalar target is $`\alpha^*`$ in $`(\alpha^*,\beta^*)=\arg\min_{\alpha,\beta}\mathbb E[(Y-\alpha-X^\top\beta)^2]`$ over the common population.
- **Truth check.** Let $`\phi`$ and $`\Phi`$ be the standard normal density and CDF. The variance of a single truncated coordinate is $`v=1-10\phi(5)/(2\Phi(5)-1)`$. All coordinates have mean zero and are independent, which gives $`\alpha^*=\mathbb E[Y]=v(b^\top\delta+\omega^\top\omega)`$.

| Configuration | Signal vector | Labeled rows | Unlabeled rows | Reference intercept |
| --- | --- | ---: | ---: | ---: |
| `source_b1_conditional_truncation` | $`b_1`$ | 500 | 10,000 | 4.9999256640 |
| `source_b2_conditional_truncation` | $`b_2`$ | 500 | 10,000 | 9.9998513280 |

## Benchmark comparison

- **Output and comparator.** Return the specified scalar estimand. Compare a semi-supervised method using the labeled and unlabeled blocks with the labeled sample mean or, for a regression baseline, the labeled ordinary least-squares intercept, computed from the identical supplied table using its labeled block.
- **Scoring and replication.** The proposed comparison attempts 1,000 independently seeded tables for each of the two coefficient configurations, with paired inputs across methods and one preassigned seed per table. Report bias and RMSE per scenario over finite estimates. Report the number and frequency of failed or missing outputs over all attempted tables. Where a method supplies nominal 95% intervals, additionally report coverage and mean length among valid intervals and the number of missing or invalid intervals. Give both settings equal weight in any overall summary.

## Materials and access

- **Public materials.** The [generator](../../../../dgp-submissions/registry/generators/sspi-chakrabortty-cai-201808-nl3c-v1.py) and [simulation package](../../../../dgp-submissions/incoming/SSPI_8_DGP_submission_20261028.zip) are available in this repository.
- **Reproduction and protected materials.** Use the files in the `sspi-chakrabortty-cai-201808-nl3c-v1/` folder of the simulation package and install the dependencies from `requirements.txt`. Load both configurations in `config.json` and call `generate(config, 128, 1729)`. Check that 6 rows have labels and all unlabeled outcomes store zero. Compare `truth(config)` with the stated reference and run `verify(config)` for a separate check. Use a Python 3.12 environment. The example seed is for the reproducibility check.
