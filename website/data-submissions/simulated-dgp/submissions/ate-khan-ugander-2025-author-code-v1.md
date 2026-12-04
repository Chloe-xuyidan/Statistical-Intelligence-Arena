# Sample-global heteroscedastic author-code observational ATE

## Research question

- **Primary domain.** `ate`
- **Keywords.** Heteroskedasticity; dependence; effect heterogeneity.
- **Question and intended use.** Estimate full untrimmed ATE under a pinned author-code law with clipped propensity and sample-global noise scale. Compare methods that account for table-level covariate dependence.

## Study design and data source

Khan,S. and Ugander,J.(2025), Doubly robust and heteroscedasticity-aware sample trimming for causal inference. Biometrika112(2),asae053, https://doi.org/10.1093/biomet/asae053 . Primary generating source is author code coverage/hetero_coverage.R at commit d2d90dab6ff61fb7fdc83b838a9651e2e9f3edad, https://github.com/skhan1998/heteroscedsatic_trimming/blob/d2d90dab6ff61fb7fdc83b838a9651e2e9f3edad/coverage/hetero_coverage.R lines12–34. Source uses n500,1000,2000,4000,8000. This code version differs from article unit-level noise and unclipped propensity; the contribution preserves actual code, including the scalar whole-sample max.

## DAG and identification

- **DAG edges.** `X -> A, X -> Y, A -> Y`

Nodes denote full tables, not independent rows. Assignment is independent of outcome disturbances conditional on the entire observed X table. Positivity is enforced by clipping. Consistency and no treatment interference apply; cross-row covariate-driven outcome dependence remains present through the shared noise scale. No iid-observation assumption is made.

## Variables and data-generating process

Draw all n Gaussian covariate rows, compute the scalar maximum scale, draw independent Normal and Student disturbances per row, form both potential outcomes, independently assign treatment conditional on X, and select observed outcome. Inputs only X1,X2,X3,A,Y; no oracle propensity, noise, arm responses or truth is exported.

### Structural equations

- **Structural parents.** `X -> A, X -> Y, A -> Y`

```math
\begin{aligned}
X_{ij}&\overset{\mathrm{iid}}{\sim}\mathcal N(0,1),\quad j=1,2,3,\\
s_n&=1+\max(0,X_{12},\ldots,X_{n2}),\\
E_i&\overset{\mathrm{iid}}{\sim}\mathcal N(0,1),\quad T_i\overset{\mathrm{iid}}{\sim}t_5,\\
Y_i(0)&=2X_{i1}-X_{i2}+s_nE_i+T_i,\\
Y_i(1)&=Y_i(0)+2\mathbf1(X_{i3}<0)+\mathbf1(X_{i3}>0)+5X_{i2},\\
p_i&=\min\{0.95,\max[0.05,\{1+2\exp(X_{i2}-X_{i1})\}^{-1}]\},\\
A_i\mid X&\overset{\mathrm{ind}}{\sim}\operatorname{Bernoulli}(p_i),\quad Y_i=A_iY_i(1)+(1-A_i)Y_i(0).
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| i,j,n | Unit, coordinate, table size | i1–n,j1–3; n500/1000/2000/4000/8000 |
| X | Entire observed covariate table | Independent standard Gaussian entries |
| sn | Common normal noise standard deviation | Published R code scalar maximum, not pointwise variance |
| E,T | Independent disturbances | Standard normal and Student t with5df; independent ofX and assignment uniforms |
| Y(0),Y(1),Y | Potential and observed outcome | Full explicit arm forms above; same disturbances shared across arms |
| p,A | Propensity and treatment | Inverse1+2exp expression, clip to[.05,.95], independent assignment conditional on completeX |
| indicator | Sign conditions | Value1 when condition true,0 otherwise; X3=0 has probability0 |
| 2,1,5,.05,.95 | Source constants | Fixed code coefficients, degrees of freedom and clipping thresholds as above |

## Data-generating process and estimand

- **Estimand.** ATE. Full untrimmed population per-unit E[Y_i(1)-Y_i(0)] at fixedn, treatment1 minus0, equals1.5 by symmetry and EX2=0. This explicitly adapts the original trimmed target; no finite-sample effect is called1.5.
- **Truth check.** Independent Gaussian sign integration gives2*.5+1*.5+5*0. Shared outcome disturbances cancel exactly. Independent reviewer replay checks generator observations separately from truth.py.

## Benchmark comparison

Use shared observed inputs; compare ATE procedures that disclose treatment of non-iid outcomes. Report bias/RMSE, attempted replicates and failures; if using intervals specify95% level, coverage and length. No iid inference theorem or completed CI benchmark is claimed.

## Materials and access

New Python/NumPy implementation only. Run python verify.py and python independent_verify.py. generate({"scenario":"author_code_full"},500,1729) returns observed columns. Both local and separate-agent checks passed; maintainer acceptance pending. No source R/PDF redistributed; source license not established. Independent paper/code discrepancy and target adaptation are documented in SOURCE_REVIEW.md and INDEPENDENT_REVIEW.md.
