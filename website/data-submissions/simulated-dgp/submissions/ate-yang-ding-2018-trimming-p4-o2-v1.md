# Whole-population treatment effects under quadratic propensity separation

## Research question

- **Primary domain.** `ate`
- **Keywords.** Limited overlap; Effect heterogeneity; Nonlinear propensity scores; Propensity score trimming
- **Question and intended use.** Can a method target the whole-population average treatment effect when assignment separates the arms along a nonlinear index? This is a candidate for evaluation.
- **Behavior under test.** The treatment gain increases with a quadratic covariate index. Near-deterministic assignment in parts of the covariate space makes the effect in the full population harder to recover than in well-overlapped subsets.

## Study design and data source

- **Motivation and references.** Yang, S., and Ding, P. (2018). Asymptotic inference of causal effects with observational studies trimmed by the estimated propensity scores. Biometrika, 105(2), 487–493. DOI 10.1093/biomet/asy008. Supplement §S2, PDF pp. 17–18, selects P4 and O2, scenario viii in Table S1. Preserve the P4/O2 equations and retain the complete generated table. The source uses a sample contrast restricted to true propensities in [0.1,0.9] as a reference. This case targets the whole population. The normal block, other covariates and outcome disturbance are drawn independently, with a common disturbance for the two potential outcomes. [Asymptotic inference of causal effects with observational studies trimmed by the estimated propensity scores](https://doi.org/10.1093/biomet/asy008) · [Simulation equations](https://shuyang.wordpress.ncsu.edu/files/2022/07/Yang-Ding2018-Asymptotic-inference-of-causal-effects-with-observational-studies-trimmed-by-the-estimated-propensity-scores.pdf#page=17)
- **Population and sampling.** Rows are independently sampled from the mixed six-feature superpopulation, with dependence within the first three covariates. The fixed source structure is used at the declared run size.

## DAG and identification

- **Variables and causal structure.** The observed baseline vector X determines the probability of assignment A and the change in outcome Y under treatment. The remaining variation in Y is independent noise.
- **DAG edges.** `X -> A, X -> Y, A -> Y`
- **Assumptions.** Assume consistency, no interference and independence of the assignment and outcome draws conditional on the observed X. The logistic link gives pointwise overlap. The source index can depart substantially from uniform overlap. A method that trims must report its trimmed estimand separately.

```mermaid
flowchart LR
  X["X (mixed baseline covariates)"]
  A["A (treatment assignment)"]
  Y["Y (continuous outcome)"]
  X --> A
  X --> Y
  A --> Y
```

## Variables and data-generating process

- **Variables and observed input.** One row per person. `X1` to `X3` are jointly Gaussian, `X4` is bounded continuous, `X5` is nonnegative and `X6` is binary. Treatment and real `Y` are observed. The propensity and paired responses are internal. The treatment drawn as $A$ is exported as the column `T`.
- **Draw order and scenarios.** Draw the normal block and remaining covariates, generate Bernoulli treatment conditional on them, draw one independent outcome disturbance, and retain all rows. Each call generates one table from a local seeded random-number stream. The review run uses 500 rows.

### Structural equations

- **Structural parents.** `X -> A, X -> Y, A -> Y`

```math
\begin{aligned}
(X_{i1},X_{i2},X_{i3})^\top&\sim\mathcal{N}_3(0,\Sigma),&
\Sigma&=\begin{pmatrix}2&1&-1\\1&1&-0.5\\-1&-0.5&1\end{pmatrix},\\
X_{i4}&\sim\mathrm{Uniform}(-3,3),&
X_{i5}&\sim\chi_1^2,\qquad{} X_{i6}\sim\mathrm{Bernoulli}(0.5),\\
e(X_i)&=\{1+\exp[-0.8(X_{i1}+X_{i2}^2+X_{i3}^2+X_{i4}+X_{i5}+X_{i6})]\}^{-1},\\
A_i\mid X_i&\sim\mathrm{Bernoulli}\{e(X_i)\},&
\epsilon_{Y,i}&\sim\mathcal{N}(0,1),\quad{} \epsilon_{Y,i}\perp(X_i,A_i),\\
Y_i(a)&=a(X_{i1}+X_{i2}+X_{i3})^2+\epsilon_{Y,i},&
Y_i&=Y_i(A_i).
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $i,a$ | Person and intervention index | Each row uses $a=0,1$. Estimate treatment 1 versus control 0. |
| $X_i,X_{ij},j,\Sigma$ | Observed baseline vector, entries and Gaussian covariance | The first three features have covariance with rows $(2,1,-1)$, $(1,1,-0.5)$ and $(-1,-0.5,1)$. X4 is uniform on $[-3,3]$, X5 is chi-square with 1 df, and X6 is Bernoulli with probability 0.5. The blocks are independent. |
| $e(X_i),A_i$ | Propensity and treatment outcome of the assignment | The source P4 log odds are $0.8(X_{i1}+X_{i2}^2+X_{i3}^2+X_{i4}+X_{i5}+X_{i6})$. Map the Bernoulli draw to T. |
| $\epsilon_{Y,i},Y_i(a),Y_i$ | Normal noise, potential outcome and observed response | Share one independent standard normal across arms. O2 adds $(X_{i1}+X_{i2}+X_{i3})^2$ under treatment. Export only Y. |

## Data-generating process and estimand

- **Estimand.** Population average treatment effect (PATE), $E[Y_i(1)-Y_i(0)]$ over all six covariates. The source trimmed SATE averages the same paired effects only over the realized units satisfying $0.1\le e(X_i)\le0.9$. Its population analogue is the conditional mean over that propensity interval.
- **Truth check.** The PATE is $\mathbf{1}^\top\Sigma\mathbf{1}$ because the conditional gain is the square of a centered normal sum. Verify independently by product Gauss–Hermite quadrature, then replay the full observation law using log-odds thresholds.

## Benchmark comparison

- **Output and comparator.** Each method returns an estimate and nominal 95% interval using the stated observed columns. Use cross-fitted augmented inverse-probability weighting with prespecified nuisance-fitting methods as a baseline. Document weak-overlap diagnostics and any regularization. Score the whole-population estimand.
- **Scoring and replication.** For the proposed evaluation, attempt 1,000 independently seeded replicate tables of the selected scenario, using common tables for every method. Score signed bias and RMSE against the declared target. For nominal 95% intervals, also report empirical coverage and mean length among valid runs. Report failed, nonfinite or invalid runs over all attempts separately, with the reasons for exclusions. Keep evaluation assignments and the scoring truth separate from estimator inputs.

## Materials and access

- **Public materials.** The source and its supplement are linked under Study design and data source. Their stated sharing terms apply. The implementation was written separately with AI assistance.
- **Reproduction and protected materials.** The matching review package `ate-yang-ding-2018-trimming-p4-o2-v1.zip` contains the full generator, configuration, schema, reference calculation, verification code and execution evidence. From the supplied student reference package, a reviewer can run `python collect.py check <extracted-case> --run --n 500` using the private check's seed and the dependencies in `requirements.txt`. The public coefficients below are source settings. Any protected evaluation fixtures, release seeds, calibration overrides and result tables belong in private review.
