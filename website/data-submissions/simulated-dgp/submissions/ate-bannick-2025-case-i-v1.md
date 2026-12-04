# Binary ATE with a quadratic control-arm logit under randomization

## Research question

- **Primary domain.** `ate`
- **Keywords.** Nonlinearity; effect heterogeneity.
- **Question and intended use.** Recover a marginal binary risk difference where a main-effects logistic model is correct for one arm and misspecified for the other.

## Study design and data source

Bannick,M.S.; Shao,J.; Liu,J.; Du,Y.; Yi,Y.; Ye,T.(2025). A general form of covariate adjustment in clinical trials under covariate-adaptive randomization. Biometrika112(3),asaf029, https://doi.org/10.1093/biomet/asaf029 . Actual source version https://arxiv.org/pdf/2306.10213 v2 25Mar2024 (cover27Mar2024), section6 CaseI PDFp12; n1000 p13. This uses the source simple-randomization option, retaining all risk coefficients and baseline laws. No CAR block or minimization claim is made.

## DAG and identification

- **DAG edges.** `X -> Y, A -> Y`

X denotes both baseline covariates. Treatment is independently randomized with probability one half, giving exchangeability and positivity. Consistency and no interference apply. Disturbances remain in the response sampling law.

## Variables and data-generating process

Rows are independent people. Draw continuous Xc and binary Xb independently, treatment independently, then binary response with the assigned-arm risk. Inputs are Xc,Xb,A,Y only. Source arm1 is encoded A0, source arm2 A1. The cross-world coupling is not specified by the paper and is not needed for population ATE; only the observed response is simulated.

### Structural equations

- **Structural parents.** `X -> Y, A -> Y`

```math
\begin{aligned}
X_{c,i}&\sim\operatorname{Uniform}(-5,5),\quad X_{b,i}\sim\operatorname{Bernoulli}(0.5),\quad X_{c,i}\perp X_{b,i},\\
\mu_0(x_c,x_b)&=\operatorname{expit}(0.5+0.5x_c+0.5x_b-0.2x_c^2),\\
\mu_1(x_c,x_b)&=\operatorname{expit}(0.2+0.5x_c+0.5x_b),\\
A_i&\sim\operatorname{Bernoulli}(0.5),\quad A_i\perp X_i,\\
Y_i\mid X_i,A_i&\sim\operatorname{Bernoulli}\{\mu_{A_i}(X_{c,i},X_{b,i})\}.
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| i,n | Individual and sample size | n1000, independent rows and tables |
| Xc,Xb,X | Observed baseline covariates and their vector | Independent uniform−5to5 and Bernoulli.5 |
| xc,xb | Covariate arguments | xc in−5to5,xb0or1 |
| mu0,mu1 | Source arm1 and arm2 response risks | Explicit logits above; constants.5,.2,−.2 fixed by source |
| expit(t) | Inverse logit | 1/(1+exp(−t)) |
| A | Encoded binary treatment | A0 sourcearm1,A1 sourcearm2; independent fair Bernoulli |
| Y | Observed binary response | Bernoulli conditional assigned risk |

## Data-generating process and estimand

- **Estimand.** ATE. Population E[Y(1)−Y(0)]=theta2−theta1, a marginal risk difference on the binary outcome scale.
- **Truth check.** Integrate the explicit arm-risk difference over uniform Xc and average the two Xb states. truth.py uses Simpson integration; verify.py independently uses Gauss–Legendre. Separate reviewer independent_verify.py uses midpoint integration with Richardson extrapolation and obtains.16707260004189606. Table1 source value.167 is rounded, not a replacement for full precision.

## Benchmark comparison

Compare unadjusted risk difference and an observed-input regression-adjusted estimator using identical datasets. Report bias/RMSE and all attempted runs, failures and exclusions. If intervals are compared specify95% nominal level, coverage and average length. No full5000-replicate source benchmark or interval coverage result is claimed.

## Materials and access

New Python/NumPy implementation; run python verify.py and python independent_verify.py. generate(1000,1729) returns observed columns. Population potential means are specified without assuming a joint cross-world law. Local and independent implementation checks passed; human maintainer inclusion pending. Source PDF is linked, not redistributed. SOURCE_REVIEW.md and INDEPENDENT_REVIEW.md identify source version and distinctness from current CaseII.
