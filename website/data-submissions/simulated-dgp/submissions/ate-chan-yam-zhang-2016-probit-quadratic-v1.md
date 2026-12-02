# A probit observational design with a quadratic sharp-null response

## Research question

- **Primary domain.** `ate`
- **Keywords.** Probit assignment; Nonlinear outcomes; Mixed covariates; Sharp null
- **Question and intended use.** How sensitive is an estimator to a nonlinear response surface and a probit assignment law in a mixed covariate population? This is a candidate for evaluation.
- **Behavior under test.** The non-Gaussian fifth feature enters a squared response term while the assignment index is linear with Gaussian threshold noise. Recovering the null population contrast requires handling both covariate imbalance and nonlinear response.

## Study design and data source

- **Motivation and references.** Chan, K. C. G., Yam, S. C. P., and Zhang, Z. (2016). Globally efficient non-parametric inference of average treatment effects by empirical balancing calibration weighting. Journal of the Royal Statistical Society Series B: Statistical Methodology, 78(3), 673–700. DOI 10.1111/rssb.12129. Supplement §2, PDF pp. 7–8, selects the Hainmueller-style experiment in Table 5 at $`n=300`$. Make the source marginal draw specifications explicit by using independent blocks and independent assignment and outcome disturbances. Share the outcome disturbance across the two arms in the null design. [Globally efficient non-parametric inference of average treatment effects by empirical balancing calibration weighting](https://doi.org/10.1111/rssb.12129) · [Simulation equations](https://pmc.ncbi.nlm.nih.gov/articles/instance/4915747/bin/NIHMS685714-supplement-Supp_Material.pdf#page=7)
- **Population and sampling.** One independently sampled synthetic person per row. Each has six observed baseline covariates, with dependence only within the first three under the specified joint construction.

## DAG and identification

- **Variables and causal structure.** The observed baseline vector X influences assignment A and the quadratic outcome expectation. The two potential outcomes coincide, so the assignment does not change Y.
- **DAG edges.** `X -> A, X -> Y`
- **Assumptions.** Conditional on X, the independent assignment disturbance and outcome disturbance give exchangeability. The probit probability lies strictly between zero and one at finite covariates. Assume consistency and no interference.

```mermaid
flowchart LR
  X["X (mixed baseline covariates)"]
  A["A (probit treatment assignment)"]
  Y["Y (continuous outcome)"]
  X --> A
  X --> Y
```

## Variables and data-generating process

- **Variables and observed input.** The observed table has `X1` through `X6`, binary treatment and real `Y`. The normal threshold error, response noise and paired outcomes are internal. The treatment drawn as $A$ is exported as the column `T`.
- **Draw order and scenarios.** Draw the Gaussian block, the uniform, chi-square and Bernoulli covariates, then independent assignment and outcome disturbances. Threshold the assignment index at zero. Each call generates one table from a local seeded random-number stream. The review run uses 300 rows.

### Structural equations

- **Structural parents.** `X -> A, X -> Y`

```math
\begin{aligned}
(X_{i1},X_{i2},X_{i3})^\top&\sim\mathcal{N}_3(0,\Sigma),&
\Sigma&=\begin{pmatrix}2&1&-1\\1&1&-0.5\\-1&-0.5&1\end{pmatrix},\\
X_{i4}&\sim\mathrm{Uniform}(-3,3),&
X_{i5}&\sim\chi_1^2,\qquad{} X_{i6}\sim\mathrm{Bernoulli}(0.5),\\
\epsilon_{A,i}&\sim\mathcal{N}(0,30),&
\epsilon_{Y,i}&\sim\mathcal{N}(0,1),\\
A_i&=\mathbf{1}\{X_{i1}+2X_{i2}-2X_{i3}-X_{i4}-0.5X_{i5}+X_{i6}+\epsilon_{A,i}>0\},\\
Y_i&=(X_{i1}+X_{i2}+X_{i5})^2+\epsilon_{Y,i},&
Y_i(1)&=Y_i(0)=Y_i.
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $i,j,X_i,X_{ij},\Sigma$ | Individual, feature, covariate vector, entries and covariance | First three joint normals with covariance rows $(2,1,-1)$, $(1,1,-0.5)$, $(-1,-0.5,1)$. X4, X5 and X6 are independent of the block and of one another, with the distributions above. |
| $\epsilon_{A,i},\epsilon_{Y,i}$ | Assignment and outcome disturbances | Centered normals with variances 30 and 1. Independent of each other and the covariates. |
| $A_i$ | Binary observed treatment | Threshold the stated linear index plus assignment noise at zero. Export as T. |
| $Y_i,Y_i(1),Y_i(0)$ | Observed and potential continuous outcomes | All three use the square of $X_{i1}+X_{i2}+X_{i5}$ plus the same $\epsilon_{Y,i}$. |

## Data-generating process and estimand

- **Estimand.** Population average treatment effect (PATE), $E[Y_i(1)-Y_i(0)]$ across the complete covariate distribution.
- **Truth check.** The paired responses have identical equations and shared disturbance. The verifier reevaluates the assignment index using a separately constructed coefficient vector and checks the response and paired difference on the same random inputs.

## Benchmark comparison

- **Output and comparator.** Each method returns an estimate and nominal 95% interval using the stated observed columns. Use cross-fitted AIPW with estimated nuisance models as the baseline. A comparator can use a probit propensity and quadratic outcome terms with the same observed variables.
- **Scoring and replication.** For the proposed evaluation, attempt 1,000 independently seeded replicate tables of the selected scenario, using common tables for every method. Score signed bias and RMSE against the declared target. For nominal 95% intervals, also report empirical coverage and mean length among valid runs. Report failed, nonfinite or invalid runs over all attempts separately, with the reasons for exclusions. Keep evaluation assignments and the scoring truth separate from estimator inputs.

## Materials and access

- **Public materials.** The source and its supplement are linked under Study design and data source. Their stated sharing terms apply. The implementation was written separately with AI assistance.
- **Reproduction and protected materials.** The matching review package `ate-chan-yam-zhang-2016-probit-quadratic-v1.zip` contains the full generator, configuration, schema, reference calculation, verification code and execution evidence. From the supplied student reference package, a reviewer can run `python collect.py check <extracted-case> --run --n 300` using the private check's seed and the dependencies in `requirements.txt`. The public coefficients below are source settings. Any protected evaluation fixtures, release seeds, calibration overrides and result tables belong in private review.
