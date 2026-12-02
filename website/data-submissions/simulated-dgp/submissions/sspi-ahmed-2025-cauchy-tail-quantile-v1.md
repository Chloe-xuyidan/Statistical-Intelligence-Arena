# Extreme quantile with a tail-dependent Cauchy auxiliary variable

## Research question

- **Primary domain.** `semi_supervised`
- **Keywords.** Extreme quantile; Tail dependence; Shared latent scale
- **Question and intended use.** Can an auxiliary observed on unlabeled individuals improve estimation of the 99.8th percentile of the response? This is a candidate for extreme-quantile evaluation.
- **Behavior under test.** Extreme responses and extreme auxiliary values can share a small random denominator. The labeled sample contains only one expected observation above the target quantile.

## Study design and data source

- **Motivation and references.** Ahmed, Einmahl, and Zhou (2025) describe the design in Section 4, equation (16) and the quantile setting preceding Table 3. Use the selected zero off-diagonal scale and zero shape setting with tail probability 0.002. The response and auxiliary are named Y and X1, respectively. [Extreme Value Statistics in Semi-Supervised Models](https://doi.org/10.1080/01621459.2024.2333582)
- **Population and sampling.** Each row represents one independently sampled individual. The labeled sample contains complete outcome and covariate pairs. The independent unlabeled sample contains covariates from the same population. The reference table has 500 labeled rows and 1,000 unlabeled rows.

## DAG and identification

- **Variables and causal structure.** A latent positive Gaussian magnitude X_latent is shared by the complete outcome Y and the observed tail auxiliary X. Fixed cohort indicator R and complete outcome Y determine the masked outcome Y_obs.
- **DAG edges.** `X_latent -> X, X_latent -> Y, Y -> Y_obs, R -> Y_obs`
- **Assumptions.** The fixed labeling indices are assigned independently of generated values. The labeled joint law identifies the population target and the unlabeled observations identify the same marginal covariate law.

```mermaid
flowchart LR
    X_latent["X_latent (shared denominator)"] --> X["X (tail auxiliary)"]
    X_latent --> Y["Y (complete outcome)"]
    Y --> Y_obs["Y_obs (masked outcome)"]
    R["R (label indicator)"] --> Y_obs
```

## Variables and data-generating process

- **Variables and observed input.** The table has one row per individual. Each method receives `X1`, `R` and `Y_obs`. A zero with $`R_i=0`$ denotes a missing label. The auxiliary and complete outcome are positive and continuous. Any fitted nuisance prediction uses labeled training rows and documents the training and validation split.
- **Draw order and scenarios.** Sample the covariates and complete outcome as specified below, independently for each individual. The first block supplies labels, and the second block supplies covariates with masked labels. Implementation may draw outcomes only for the rows where labels are revealed, which yields the same observed-data law.

### Structural equations

- **Structural parents.** `X_latent -> X, X_latent -> Y, Y -> Y_obs, R -> Y_obs`

```math
\begin{aligned}
\epsilon_{0,i},\epsilon_{1,i},\epsilon_{2,i}&\overset{\mathrm{iid}}{\sim}\mathcal N(0,1),\\
X_{\mathrm{latent},i}&=\lvert\epsilon_{0,i}\rvert,\quad V_i=\frac{\lvert\epsilon_{1,i}\rvert}{X_{\mathrm{latent},i}},\quad X_{i1}=\frac{\lvert\epsilon_{2,i}\rvert}{X_{\mathrm{latent},i}},\\
F_0(v)&=\frac{2\arctan(v)}{\pi}\quad (v\ge0),\qquad Y_i=-\log\{1-F_0(V_i)\}.
\end{aligned}
```

```math
\begin{aligned}
(n_{\mathrm L}^0,n_{\mathrm U}^0)&=(500,1000),\qquad n_0=n_{\mathrm L}^0+n_{\mathrm U}^0,\\
n_{\mathrm L}&=\max\left(1,\min\left(n-1,\left\lfloor \frac{n n_{\mathrm L}^0+\lfloor n_0/2\rfloor}{n_0}\right\rfloor\right)\right),\\
n_{\mathrm U}&=n-n_{\mathrm L},\qquad n\in\{2,3,\ldots\},\\
R_i&=\mathbf 1\{i\le n_{\mathrm L}\},\qquad Y_{\mathrm{obs},i}=R_iY_i.
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`i`$ | Individual index | $`i=1,\ldots,n`$. |
| $`n,n_0,n_{\mathrm L}^0,n_{\mathrm U}^0`$ | Requested and reference row counts | Total row count $`n`$ has reference $`n_0=1500`$. The labeled and unlabeled reference counts are $`n_{\mathrm L}^0=500`$ and $`n_{\mathrm U}^0=1000`$. |
| $`n_{\mathrm L},n_{\mathrm U},\mathbf 1`$ | Actual block sizes and indicator function | For nearest-integer allocation at other total sizes, use the displayed formula with both blocks nonempty. The indicator is one when its condition holds and zero otherwise. |
| $`\epsilon_{0,i},\epsilon_{1,i},\epsilon_{2,i}`$ | Independent Gaussian draws | Three mutually independent standard normal draws per individual. |
| $`X_{\mathrm{latent},i},V_i`$ | Shared denominator and outcome precursor | Latent denominator $`\lvert\epsilon_{0,i}\rvert`$ and latent half-Cauchy precursor $`\lvert\epsilon_{1,i}\rvert/X_{\mathrm{latent},i}`$. |
| $`X_{i1}`$ | Observed half-Cauchy auxiliary | $`\lvert\epsilon_{2,i}\rvert/X_{\mathrm{latent},i}`$, observed for both blocks. |
| $`F_0,\pi,Y_i`$ | Half-Cauchy CDF, circle constant and outcome | $`F_0(v)=2\arctan(v)/\pi`$ on the nonnegative domain. The outcome is $`-\log\{1-F_0(V_i)\}`$. This implements the source shape-zero transform. |
| $`R_i,Y_{\mathrm{obs},i}`$ | Label indicator and masked response | Columns R and Y_obs. For $`R_i=1`$, the table stores $`Y_i`$. For $`R_i=0`$, it stores the zero placeholder. |

## Data-generating process and estimand

- **Estimand.** Marginal population quantile. $`Q_Y(0.998)=\inf\{y:\Pr(Y\le y)\ge0.998\}`$ in the common population, on the response scale.
- **Truth check.** The half-Cauchy CDF is continuous, so $`F_0(V)`$ is uniform on $`(0,1)`$ and $`Y\sim\mathrm{Exponential}(1)`$. Inverting the survival function gives $`Q_Y(0.998)=-\log(0.002)\approx6.2146080984`$. For stable generation compute the survival of V as $`2\arctan(X_{\mathrm{latent}}/\lvert\epsilon_1\rvert)/\pi`$.

## Benchmark comparison

- **Output and comparator.** Return the specified scalar estimand. Compare a semi-supervised method using the labeled and unlabeled blocks with the labeled empirical quantile defined by the inverse empirical CDF, computed from the identical supplied table using its labeled block.
- **Scoring and replication.** The proposed comparison attempts 1,000 independently seeded tables for the declared configuration, with paired inputs across methods and one preassigned seed per table. Report bias and RMSE per scenario over finite estimates. Report the number and frequency of failed or missing outputs over all attempted tables. Where a method supplies nominal 95% intervals, additionally report coverage and mean length among valid intervals and the number of missing or invalid intervals.

## Materials and access

- **Public materials.** The [generator](../../../../dgp-submissions/registry/generators/sspi-ahmed-2025-cauchy-tail-quantile-v1.py) and [simulation package](../../../../dgp-submissions/incoming/sspi-mark8924-20261027-eight-mechanisms-v4.zip) are available in this repository.
- **Reproduction and protected materials.** Use the files in the `sspi-ahmed-2025-cauchy-tail-quantile-v1/` folder of the simulation package and install the dependencies from `requirements.txt`. Load the default configuration in `config.json` and call `generate(config, 128, 1729)`. Check that 43 rows have labels and all unlabeled outcomes store zero. Compare `truth(config)` with the stated reference and run `verify(config)` for a separate check. Use a Python 3.12 environment. The example seed is for the reproducibility check.
