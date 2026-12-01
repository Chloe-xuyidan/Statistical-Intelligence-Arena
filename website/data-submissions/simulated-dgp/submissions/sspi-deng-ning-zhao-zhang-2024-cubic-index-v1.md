# Folded Gaussian cubic-index interaction projection

## Research question

- **Primary domain.** `semi_supervised`
- **Keywords.** Interactions; High dimensionality; Folded Gaussian covariates
- **Question and intended use.** Can unlabeled covariates improve inference for coefficient 21 of the best linear projection on 500 covariates? This is a candidate for high-dimensional semi-supervised evaluation.
- **Behavior under test.** The cubic of a sum expands into cross-coordinate terms. The covariance within that index determines the target slope.

## Study design and data source

- **Motivation and references.** Deng et al. (2024) describe the design in Section 6.1, Model 3, and Section 6.2 of arXiv v2. Use 500 covariates, 200 labeled draws and an unlabeled-to-labeled size ratio of five. The table stores raw covariates and outcomes. The projection includes an intercept, giving the same slope as population centering. The source describes random supports of size five. This simulation conditions on the two fixed supports documented below for every individual and replicate. [Optimal and Safe Estimation for High-Dimensional Semi-Supervised Learning](https://doi.org/10.1080/01621459.2023.2277409) [arXiv v2](https://arxiv.org/abs/2011.14185v2)
- **Population and sampling.** Each row represents one independently sampled individual. The labeled sample contains complete outcome and covariate pairs. The independent unlabeled sample contains covariates from the same population. The reference table has 200 labeled rows and 1,000 unlabeled rows.

## DAG and identification

- **Variables and causal structure.** The latent Gaussian vector X_latent generates observed X by folding its first coordinate. X generates continuous outcome Y. Fixed cohort indicator R and complete outcome Y determine the masked outcome Y_obs.
- **DAG edges.** `X_latent -> X, X -> Y, Y -> Y_obs, R -> Y_obs`
- **Assumptions.** The fixed labeling indices are assigned independently of generated values. The labeled joint law identifies the population target and the unlabeled observations identify the same marginal covariate law.

```mermaid
flowchart LR
    X_latent["X_latent (unfolded Gaussian covariates)"] --> X["X (partly folded covariates)"]
    X --> Y["Y (complete outcome)"]
    Y --> Y_obs["Y_obs (masked outcome)"]
    R["R (label indicator)"] --> Y_obs
```

## Variables and data-generating process

- **Variables and observed input.** The table has one row per individual. Each method receives `X1` through `X500`, `R` and `Y_obs`. A zero with $`R_i=0`$ denotes a missing label. X1 is nonnegative, the remaining observed coordinates are real-valued, and the complete outcome is real-valued. Any fitted nuisance prediction uses labeled training rows and documents the training and validation split.
- **Draw order and scenarios.** Sample the covariates and complete outcome as specified below, independently for each individual. The first block supplies labels, and the second block supplies covariates with masked labels. Implementation may draw outcomes only for the rows where labels are revealed, which yields the same observed-data law.

### Structural equations

- **Structural parents.** `X_latent -> X, X -> Y, Y -> Y_obs, R -> Y_obs`

```math
\begin{aligned}
X_{\mathrm{latent},i}&\sim\mathcal N_{500}(0,\Sigma),\qquad \Sigma_{jk}=0.3^{\lvert j-k\rvert},\\
X_{i1}&=\lvert X_{\mathrm{latent},i1}\rvert,\qquad X_{ij}=X_{\mathrm{latent},ij}\quad(j=2,\ldots,500),\\
\epsilon_{Y,i}&\sim \mathcal N(0,1),\qquad \epsilon_{Y,i}\perp X_{\mathrm{latent},i},\\
S_1&=\{11,12,13,14,15\},\qquad S_2=\{21,22,23,24,25\},\\
Y_i&=0.5X_{i1}^2+0.8X_{i3}^3-(X_{i4}-2)^2+2(X_{i5}+1)^2+2X_{i6}\\
&\quad+2\sum_{k\in S_1}X_{ik}+0.05\left(\sum_{k\in S_2}X_{ik}\right)^3+\epsilon_{Y,i}.
\end{aligned}
```

```math
\begin{aligned}
(n_{\mathrm L}^0,n_{\mathrm U}^0)&=(200,1000),\qquad n_0=n_{\mathrm L}^0+n_{\mathrm U}^0,\\
n_{\mathrm L}&=\max\left(1,\min\left(n-1,\left\lfloor \frac{n n_{\mathrm L}^0}{n_0}\right\rfloor\right)\right),\\
n_{\mathrm U}&=n-n_{\mathrm L},\qquad n\in\{2,3,\ldots\},\\
R_i&=\mathbf 1\{i\le n_{\mathrm L}\},\qquad Y_{\mathrm{obs},i}=R_iY_i.
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`i,j,k`$ | Individual and coordinate indices | $`i=1,\ldots,n`$. Coordinate indices run from 1 through 500 unless specified. |
| $`n,n_0,n_{\mathrm L}^0,n_{\mathrm U}^0`$ | Requested and reference row counts | Total row count $`n`$ has reference $`n_0=1200`$. The labeled and unlabeled reference counts are $`n_{\mathrm L}^0=200`$ and $`n_{\mathrm U}^0=1000`$. |
| $`n_{\mathrm L},n_{\mathrm U},\mathbf 1`$ | Actual block sizes and indicator function | For floor allocation at other total sizes, use the displayed formula with both blocks nonempty. The indicator is one when its condition holds and zero otherwise. |
| $`X_{\mathrm{latent},i},\Sigma`$ | Latent Gaussian vector and covariance | Centered 500-dimensional Gaussian vector with covariance $`\Sigma_{jk}=0.3^{\lvert j-k\rvert}`$. |
| $`X_i,X_{ij}`$ | Observed partly folded vector | $`X_{i1}=\lvert X_{\mathrm{latent},i1}\rvert`$ and $`X_{ij}=X_{\mathrm{latent},ij}`$ for $`j=2,\ldots,500`$. |
| $`\epsilon_{Y,i}`$ | Outcome disturbance | Independent standard normal noise, drawn independently of the unfolded vector. |
| $`S_1,S_2`$ | Fixed one-based supports | $`S_1=\{11,12,13,14,15\}`$ and $`S_2=\{21,22,23,24,25\}`$ for all draws. These are chosen supports for this simulation. |
| $`Y_i`$ | Complete continuous outcome | Conditional mean $`0.5X_{i1}^2+0.8X_{i3}^3-(X_{i4}-2)^2+2(X_{i5}+1)^2+2X_{i6}+2\sum_{k\in S_1}X_{ik}+0.05\left(\sum_{k\in S_2}X_{ik}\right)^3`$ and conditional variance 1. |
| $`R_i,Y_{\mathrm{obs},i}`$ | Label indicator and masked response | Columns R and Y_obs. For $`R_i=1`$, the table stores $`Y_i`$. For $`R_i=0`$, it stores the zero placeholder. |

## Data-generating process and estimand

- **Estimand.** Population least-squares projection slope. The target is $`\beta^*_{21}`$, where $`(\alpha^*,\beta^*)=\arg\min_{\alpha,\beta}\mathbb E[(Y-\alpha-X^\top\beta)^2]`$ in the common population and the projection includes all observed covariates and an intercept.
- **Truth check.** The centered folded first coordinate is orthogonal to the centered unfolded Gaussian coordinates by symmetry. For a target index $`j\ge2`$, write $`W_j`$ for coordinate $`j-1`$ of $`\Sigma_{2:500,2:500}^{-1}X_{2:500}`$. At this proposal's target index $`j=21`$, this Gaussian score is orthogonal to the latent first coordinate and to each other Gaussian coordinate. It is independent of those coordinates by joint Gaussianity. Then $`\beta_j^*=\mathbb E[W_jY]`$. Gaussian integration by parts gives $`\beta_{21}^*=0.15\sum_{j,k\in S_2}0.3^{\lvert j-k\rvert}=1.20963`$ for the specified, correlated support.

## Benchmark comparison

- **Output and comparator.** Return the specified scalar estimand. Compare a semi-supervised method using the labeled and unlabeled blocks with a labeled-only debiased Lasso with an intercept and a documented tuning rule, computed from the identical supplied table using its labeled block.
- **Scoring and replication.** The proposed comparison attempts 1,000 independently seeded tables for the declared configuration, with paired inputs across methods and one preassigned seed per table. Report bias and RMSE per scenario over finite estimates. Report the number and frequency of failed or missing outputs over all attempted tables. Where a method supplies nominal 95% intervals, additionally report coverage and mean length among valid intervals and the number of missing or invalid intervals.

## Materials and access

- **Public materials.** The [generator](../../../../dgp-submissions/registry/generators/sspi-deng-ning-zhao-zhang-2024-cubic-index-v1.py) and [simulation package](../../../../dgp-submissions/incoming/SSPI_8_DGP_submission_20261028.zip) are available in this repository.
- **Reproduction and protected materials.** Use the files in the `sspi-deng-ning-zhao-zhang-2024-cubic-index-v1/` folder of the simulation package and install the dependencies from `requirements.txt`. Load the default configuration in `config.json` and call `generate(config, 128, 1729)`. Check that 21 rows have labels and all unlabeled outcomes store zero. Compare `truth(config)` with the stated reference and run `verify(config)` for a separate check. Use a Python 3.12 environment. The example seed is for the reproducibility check.
