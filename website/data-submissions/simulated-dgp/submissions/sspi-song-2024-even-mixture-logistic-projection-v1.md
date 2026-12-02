# Logistic projection under an even nonlinear Gaussian-mixture response

## Research question

- **Primary domain.** `semi_supervised`
- **Keywords.** Logistic projection; Nonlinearity; Gaussian mixture; Symmetry
- **Question and intended use.** Can a semi-supervised method estimate a logistic projection slope when the true probabilities vary nonlinearly but the best linear logit slopes vanish? This is a candidate for semi-supervised inference evaluation.
- **Behavior under test.** Both the population covariate law and the probability surface are symmetric under sign reversal. Predictable outcome variation can remain even when the linear logit slopes are zero.

## Study design and data source

- **Motivation and references.** Song, Lin, and Zhou (2024) describe the design in official supplement Section 3.2, Setting S2, and Figure 12(b). Use the four-covariate setting with 250 labeled and 1,000 unlabeled rows. The target is the first coordinate of the source population logistic projection. [A General M-estimation Theory in Semi-Supervised Framework](https://doi.org/10.1080/01621459.2023.2169699) [Official supplement](https://tandf.figshare.com/articles/dataset/22191384/1)
- **Population and sampling.** Each row represents one independently sampled individual. The labeled sample contains complete outcome and covariate pairs. The independent unlabeled sample contains covariates from the same population. The reference table has 250 labeled rows and 1,000 unlabeled rows.

## DAG and identification

- **Variables and causal structure.** The latent mixture sign X_latent shifts all four observed covariates. The observed covariates determine the Bernoulli probability of outcome Y. Fixed cohort indicator R and complete outcome Y determine the masked outcome Y_obs.
- **DAG edges.** `X_latent -> X, X -> Y, Y -> Y_obs, R -> Y_obs`
- **Assumptions.** The fixed labeling indices are assigned independently of generated values. The labeled joint law identifies the population target and the unlabeled observations identify the same marginal covariate law.

```mermaid
flowchart LR
    X_latent["X_latent (mixture component)"] --> X["X (covariates)"]
    X --> Y["Y (complete outcome)"]
    Y --> Y_obs["Y_obs (masked outcome)"]
    R["R (label indicator)"] --> Y_obs
```

## Variables and data-generating process

- **Variables and observed input.** The table has one row per individual. Each method receives `X1` through `X4`, `R` and `Y_obs`. A zero with $`R_i=0`$ denotes a missing label. The covariates are real-valued and the complete outcome is binary. Any fitted nuisance prediction uses labeled training rows and documents the training and validation split.
- **Draw order and scenarios.** Sample the covariates and complete outcome as specified below, independently for each individual. The first block supplies labels, and the second block supplies covariates with masked labels. Implementation may draw outcomes only for the rows where labels are revealed, which yields the same observed-data law.

### Structural equations

- **Structural parents.** `X_latent -> X, X -> Y, Y -> Y_obs, R -> Y_obs`

```math
\begin{aligned}
\Pr(X_{\mathrm{latent},i}=1)&=\Pr(X_{\mathrm{latent},i}=-1)=1/2,\\
\epsilon_{X,i}&\sim\mathcal N_4(0,\Sigma),\qquad \Sigma_{jk}=0.8^{\lvert j-k\rvert},\qquad \epsilon_{X,i}\perp X_{\mathrm{latent},i},\\
X_i&=X_{\mathrm{latent},i}\mathbf 1_4+\epsilon_{X,i},\\
q(x)&=\mathrm{expit}\!\left(\sum_{j=1}^4\{0.9 x_j^4\sin^6(x_j)-2x_j^2+2.2\}\right),\\
Y_i\mid X_i&\sim\mathrm{Bernoulli}\{q(X_i)\}.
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
| $`X_{\mathrm{latent},i},\mathbf 1_4`$ | Latent mixture sign and component direction | Equiprobable sign $`-1`$ or $`+1`$, shared across the four coordinates of the row. The direction is a length-four vector of ones. |
| $`\epsilon_{X,i},\Sigma`$ | Gaussian covariate disturbance and covariance | Centered four-variate Gaussian independent of the mixture sign, with $`\Sigma_{jk}=0.8^{\lvert j-k\rvert}`$. |
| $`X_i,x_j`$ | Observed vector and generic coordinate | $`X_i=X_{\mathrm{latent},i}\mathbf 1_4+\epsilon_{X,i}`$. The argument $`x_j`$ is coordinate $`j`$ of a candidate covariate vector. |
| $`q,\mathrm{expit}`$ | Conditional probability and inverse logit | $`\mathrm{expit}(v)=(1+e^{-v})^{-1}`$ and $`q(x)=\mathrm{expit}\{\sum_{j=1}^4(0.9x_j^4\sin^6(x_j)-2x_j^2+2.2)\}`$. |
| $`Y_i`$ | Complete binary outcome | Bernoulli with success probability $`q(X_i)`$, independently sampled across rows conditional on their covariates. |
| $`R_i,Y_{\mathrm{obs},i}`$ | Label indicator and masked response | Columns R and Y_obs. For $`R_i=1`$, the table stores $`Y_i`$. For $`R_i=0`$, it stores the zero placeholder. |

## Data-generating process and estimand

- **Estimand.** Population logistic-loss projection slope. The target is $`\beta_1^*`$ from $`(\alpha^*,\beta^*)=\arg\min_{\alpha,\beta}\mathbb E[\log\{1+\exp(\alpha+X^\top\beta)\}-Y(\alpha+X^\top\beta)]`$ in the common population.
- **Truth check.** The law of $`X`$ is centrally symmetric and $`q(-X)=q(X)`$, so $`\mathbb E[X]=\mathbb E[Xq(X)]=0`$. At zero slopes and the intercept $`\log\{\mathbb E[q(X)]/(1-\mathbb E[q(X)])\}`$, the entire population score is zero. With full support in four dimensions the logistic loss is strictly convex, yielding $`\beta_1^*=0`$.

## Benchmark comparison

- **Output and comparator.** Return the specified scalar estimand. Compare a semi-supervised method using the labeled and unlabeled blocks with the labeled logistic regression slope with an intercept, computed from the identical supplied table using its labeled block. An undefined logistic fit due to separation is a failed baseline run.
- **Scoring and replication.** The proposed comparison attempts 1,000 independently seeded tables for the declared configuration, with paired inputs across methods and one preassigned seed per table. Report bias and RMSE per scenario over finite estimates. Report the number and frequency of failed or missing outputs over all attempted tables. Where a method supplies nominal 95% intervals, additionally report coverage and mean length among valid intervals and the number of missing or invalid intervals.

## Materials and access

- **Public materials.** The [generator](../../../../dgp-submissions/registry/generators/sspi-song-2024-even-mixture-logistic-projection-v1.py) and [simulation package](../../../../dgp-submissions/incoming/sspi-mark8924-20261027-eight-mechanisms-v4.zip) are available in this repository.
- **Reproduction and protected materials.** Use the files in the `sspi-song-2024-even-mixture-logistic-projection-v1/` folder of the simulation package and install the dependencies from `requirements.txt`. Load the default configuration in `config.json` and call `generate(config, 128, 1729)`. Check that 26 rows have labels and all unlabeled outcomes store zero. Compare `truth(config)` with the stated reference and run `verify(config)` for a separate check. Use a Python 3.12 environment. The example seed is for the reproducibility check.
