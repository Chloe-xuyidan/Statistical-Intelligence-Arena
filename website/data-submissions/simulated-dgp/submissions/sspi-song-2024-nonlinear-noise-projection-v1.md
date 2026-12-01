# Linear projection with nonlinear shared outcome noise

## Research question

- **Primary domain.** `semi_supervised`
- **Keywords.** Nonlinearity; Heteroskedasticity; Shared outcome noise; Correlated covariates
- **Question and intended use.** Can unlabeled covariates improve inference for the first projection slope when the response combines nonlinear signal and covariate-dependent noise? This is a candidate for semi-supervised regression inference.
- **Behavior under test.** One disturbance enters the response both additively and inside every exponential term. The nonlinear terms amplify or dampen its influence across different covariate vectors.

## Study design and data source

- **Motivation and references.** Song, Lin, and Zhou (2024) describe the design in official supplement Section 3.2, Setting S1, and Figure 11(b). Use the four-covariate setting with 250 labeled and 1,000 unlabeled rows. The target is the first coordinate of the source population least-squares projection. [A General M-estimation Theory in Semi-Supervised Framework](https://doi.org/10.1080/01621459.2023.2169699) [Official supplement](https://tandf.figshare.com/articles/dataset/22191384/1)
- **Population and sampling.** Each row represents one independently sampled individual. The labeled sample contains complete outcome and covariate pairs. The independent unlabeled sample contains covariates from the same population. The reference table has 250 labeled rows and 1,000 unlabeled rows.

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

- **Variables and observed input.** The table has one row per individual. Each method receives `X1` through `X4`, `R` and `Y_obs`. A zero with $`R_i=0`$ denotes a missing label. The observed covariates and complete outcome are real-valued. Any fitted nuisance prediction uses labeled training rows and documents the training and validation split.
- **Draw order and scenarios.** Sample the covariates and complete outcome as specified below, independently for each individual. The first block supplies labels, and the second block supplies covariates with masked labels. Implementation may draw outcomes only for the rows where labels are revealed, which yields the same observed-data law.

### Structural equations

- **Structural parents.** `X -> Y, Y -> Y_obs, R -> Y_obs`

```math
\begin{aligned}
X_i&\sim\mathcal N_4(0,\Sigma),\qquad \Sigma_{jk}=0.5^{\lvert j-k\rvert},\\
\epsilon_{Y,i}&\sim \mathcal N(0,1),\qquad \epsilon_{Y,i}\perp X_i,\\
Y_i&=\frac14\sum_{j=1}^4\{\exp(X_{ij}+2\cos X_{ij}-0.3\epsilon_{Y,i})\\
&\hspace{45pt}+0.1\exp(X_{ij}+\sin X_{ij})+2.5X_{ij}^3\}+\epsilon_{Y,i}.
\end{aligned}
```

```math
\begin{aligned}
(n_{\mathrm L}^0,n_{\mathrm U}^0)&=(250,1000),\qquad n_0=n_{\mathrm L}^0+n_{\mathrm U}^0,\\
n_{\mathrm L}&=\max\left(1,\min\left(n-1,\left\lfloor \frac{n n_{\mathrm L}^0+\lfloor n_0/2\rfloor}{n_0}\right\rfloor\right)\right),\\
n_{\mathrm U}&=n-n_{\mathrm L},\qquad n\in\{2,3,\ldots\},\\
R_i&=\mathbf 1\{i\le n_{\mathrm L}\},\qquad Y_{\mathrm{obs},i}=R_iY_i.
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`i,j,k`$ | Individual and coordinate indices | $`i=1,\ldots,n`$. Coordinate indices run from 1 through 4 unless specified. |
| $`n,n_0,n_{\mathrm L}^0,n_{\mathrm U}^0`$ | Requested and reference row counts | Total row count $`n`$ has reference $`n_0=1250`$. The labeled and unlabeled reference counts are $`n_{\mathrm L}^0=250`$ and $`n_{\mathrm U}^0=1000`$. |
| $`n_{\mathrm L},n_{\mathrm U},\mathbf 1`$ | Actual block sizes and indicator function | For nearest-integer allocation at other total sizes, use the displayed formula with both blocks nonempty. The indicator is one when its condition holds and zero otherwise. |
| $`X_i,X_{ij},\Sigma`$ | Observed vector, coordinate and covariance | Centered Gaussian with $`\Sigma_{jk}=0.5^{\lvert j-k\rvert}`$, observed for both blocks. |
| $`\epsilon_{Y,i}`$ | Shared outcome disturbance | Independent standard normal for the individual, used in all four exponential terms and the additive residual. |
| $`Y_i`$ | Complete continuous outcome | Conditional mean $`\tfrac14\sum_{j=1}^4\{\exp(0.045+X_{ij}+2\cos X_{ij})+0.1\exp(X_{ij}+\sin X_{ij})+2.5X_{ij}^3\}`$. |
| $`R_i,Y_{\mathrm{obs},i}`$ | Label indicator and masked response | Columns R and Y_obs. For $`R_i=1`$, the table stores $`Y_i`$. For $`R_i=0`$, it stores the zero placeholder. |

## Data-generating process and estimand

- **Estimand.** Population least-squares projection slope. The target is $`\beta^*_{1}`$, where $`(\alpha^*,\beta^*)=\arg\min_{\alpha,\beta}\mathbb E[(Y-\alpha-X^\top\beta)^2]`$ in the common population and the projection includes all observed covariates and an intercept.
- **Truth check.** Define $`h(z)=\exp(0.045+z+2\cos z)+0.1\exp(z+\sin z)+2.5z^3`$ by integrating out the shared Gaussian disturbance. For $`Z\sim\mathcal N(0,1)`$, Gaussian conditional moments give $`\mathrm{Cov}(X_j,h(X_k))=\Sigma_{jk}\mathbb E[Zh(Z)]`$, so $`\beta_1^*=\mathbb E[Zh(Z)]/4\approx2.5194516102`$. Integrate against the standard normal density over $`[-12,12]`$ and check with an independent Simpson quadrature of $`\mathbb E[h'(Z)]/4`$ over $`[-14,14]`$. The verification uses 28,000 subintervals for the latter check and an agreement tolerance of $`10^{-8}`$.

## Benchmark comparison

- **Output and comparator.** Return the specified scalar estimand. Compare a semi-supervised method using the labeled and unlabeled blocks with labeled ordinary least squares with an intercept, computed from the identical supplied table using its labeled block.
- **Scoring and replication.** The proposed comparison attempts 1,000 independently seeded tables for the declared configuration, with paired inputs across methods and one preassigned seed per table. Report bias and RMSE per scenario over finite estimates. Report the number and frequency of failed or missing outputs over all attempted tables. Where a method supplies nominal 95% intervals, additionally report coverage and mean length among valid intervals and the number of missing or invalid intervals.

## Materials and access

- **Public materials.** The [generator](../../../../dgp-submissions/registry/generators/sspi-song-2024-nonlinear-noise-projection-v1.py) and [simulation package](../../../../dgp-submissions/incoming/sspi-mark8924-20261027-eight-mechanisms-v4.zip) are available in this repository.
- **Reproduction and protected materials.** Use the files in the `sspi-song-2024-nonlinear-noise-projection-v1/` folder of the simulation package and install the dependencies from `requirements.txt`. Load the default configuration in `config.json` and call `generate(config, 128, 1729)`. Check that 26 rows have labels and all unlabeled outcomes store zero. Compare `truth(config)` with the stated reference and run `verify(config)` for a separate check. Use a Python 3.12 environment. The example seed is for the reproducibility check.
