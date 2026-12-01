# ATE under Nie–Wager Setup B: randomized treatment and softplus effects

## Research question

- **Primary domain.** `ate`
- **Keywords.** Binary treatment; Continuous outcome; Population average treatment effect
- **Question and intended use.** Estimate a scalar population ATE under the inherited mechanism. This is a migration candidate, with scientific acceptance pending.
- **Behavior under test.** Recover the population average of the specified effect function despite the nonlinear outcome response and, where applicable, covariate-dependent treatment assignment. Retain the source family rather than treating a changed target as a new mechanism.

## Study design and data source

Additional accessible source: [source full text](https://arxiv.org/html/1712.04912v4).

- **Motivation and references.** [Xinkun Nie and Stefan Wager (2021). Quasi-oracle estimation of heterogeneous treatment effects. Biometrika, 108(2):299–319. DOI 10.1093/biomet/asaa076](https://doi.org/10.1093/biomet/asaa076). Legacy source locator: Section 6.1, PDF p.15 / journal p.313, unnumbered shared sampling equations and Set-ups A–D; Section 6.2 / Figure 3, PDF p.16 / journal p.314 for dimension and noise settings; collected paragraph: Set-up B. The citation and locator are inherited provenance, not a claim that this migration independently revalidated the original paper.
- **Population and sampling.** Independent individuals, with 6 baseline covariates and the distribution below. Parameters are fixed across tables. Proposed public smoke-check size $`n=128`$ and benchmark size $`n=500`$ are editorial choices, not source experiment reproductions.
- **Source adaptations.** Target explicitly changed from conditional effect tau(x) to population ATE E[tau(X)]; original data-generating law retained. No claim that the source reports this ATE numerical value. Source treatment indicator is named A in the observed output; no scientific change. Independently implemented Python/NumPy sampler; source estimator fitting and large simulation replications are outside this collection task.

## DAG and identification

- **Variables and causal structure.** X is the entire observed baseline vector; A is binary treatment; Y is the real-valued outcome. Grouping coordinates into X does not assert that every coordinate is active. Independent outcome noise has one child and is omitted from the graph. Treatment is randomized independently of X.
- **DAG edges.** `X -> Y, A -> Y`
- **Assumptions.** Consistency, no interference, independent rows, and independent assignment randomness and outcome noise given X imply conditional exchangeability. The displayed propensity lies strictly between zero and one on the support; Gaussian logistic designs need not have uniform overlap bounds.

```mermaid
flowchart LR
  X["X (baseline covariates)"]
  A["A (treatment)"]
  Y["Y (outcome)"]
  X --> Y
  A --> Y
```

## Variables and data-generating process

- **Variables and observed input.** One row per individual; columns X1 through X6, A and Y. Do not provide potential outcomes, true nuisance functions, effects, errors or reference values to estimators.
- **Draw order and scenarios.** Draw X, assignment conditional on X, and independent standard-normal outcome noise, then Y. All rows use the one inherited scenario `original` below; no random coefficients are introduced. Coordinate independence is specified by the covariate law.

### Structural equations

- **Structural parents.** `X -> Y, A -> Y`

```math
\begin{aligned}
&X\sim N_6(0,I_6),\\
&e(X)=1/2,\quad A\mid X\sim\mathrm{Bernoulli}(e(X)),\\
&b(X)=\max(X_1+X_2,X_3,0)+\max(X_4+X_5,0),\\
&\tau(X)=X_1+\log(1+\exp(X_2)),\\
&\epsilon\sim N(0,1),\quad \epsilon\perp(X,A),\\
&\mu_0(X)=b(X)-\tau(X)/2,\quad\mu_1(X)=b(X)+\tau(X)/2,\\
&Y(a)=b(X)+(a-1/2)\tau(X)+\epsilon,\quad Y=Y(A).
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $\theta$ | Population ATE | $E[Y(1)-Y(0)]$; numerical value and derivation below. |
| $X,X_j,j$ | Baseline vector, coordinate and index | Distribution above; $`j=1,\ldots,6`$; exported as X1,...,X6. |
| $I_d,d$ | Identity covariance and dimension | $`d=6`$; Gaussian coordinates, where used, have unit variance and zero covariance. |
| $A,a,Y,Y(a)$ | Assignment, intervention value, observed and potential outcome | $`a\in\{0,1\}`$; $`Y=Y(A)`$; only A,Y observed. |
| $e(X)$ | Assignment probability | $1/2$. |
| $b(X)$ | Centered baseline | $\max(X_1+X_2,X_3,0)+\max(X_4+X_5,0)$. |
| $\tau(X)$ | Conditional treatment contrast | $X_1+\log(1+\exp(X_2))$. |
| $\mu_0,\mu_1$ | Conditional arm means | $\mu_a(X)=\max(X_1+X_2,X_3,0)+\max(X_4+X_5,0)+(a-1/2)(X_1+\log(1+\exp(X_2)))$, for $`a=0,1`$. |
| $\epsilon$ | Outcome disturbance | Independent standard normal per row and independent of covariates and assignment randomness. |
| $n,i$ | Table size and row index | $`i=1,\ldots,n`$; public check $`n=128`$; proposed benchmark $`n=500`$. |
| $\exp,\log,\max,\min,\sin,\pi,\mathbf1$ | Mathematical functions and constants | Natural exponential/logarithm, maximum/minimum, sine in radians, circle constant, and indicator; only functions appearing above are used. |
| `dimension` | Inherited fixed configuration | 6; legacy scenario `original`. |
| `noise_sd` | Inherited fixed configuration | 1.0; legacy scenario `original`. |
| `treatment_probability` | Inherited fixed configuration | 0.5; legacy scenario `original`. |

## Data-generating process and estimand

- **Estimand.** ATE: $\theta=E[Y(1)-Y(0)]=E[\tau(X)]$, averaging over the entire specified covariate population on the outcome scale. This is not the realized sample average effect.
- **Truth check.** $`\mathbb{E}[X_1]=0`$, hence $`\mathrm{ATE}=\mathbb{E}[\mathrm{softplus}(Z)]`$ for $`Z\sim N(0,1)`$. truth.py uses Gauss–Hermite quadrature with 64 and 128 nodes; verify.py uses independent composite Simpson integration against the normal density. Legacy reference: 0.8060591833474399. This records a derivation/reference, not a new estimator benchmark result.

## Benchmark comparison

Use the difference of arm means as the primary baseline; assignment probability 0.5 is known by design, and empty arms count as failures. A concrete regularized standardization comparator fits a separate ridge regression of Y on all observed X coordinates in each arm: minimize mean squared error plus the sum of squared slope coefficients (penalty coefficient 1, unpenalized intercept). Standardize each coordinate using the training-arm mean and population-standard-deviation formula; replace a zero standard deviation by 1. Predict both arms for every row and average their difference. This intentionally simple linear model can be misspecified; it is a reproducible comparator, not an oracle. The baseline definitions and penalty are editorial proposals, not methods reported in the source.

- **Output and comparator.** Proposed comparison: scalar ATE and optional 95% interval from outcome-regression standardization, propensity-score IPW and cross-fitted AIPW with identical observed inputs. Include the unadjusted difference of means as a diagnostic; it need not identify the target under confounding. Choose and freeze nuisance learners before running comparisons.
- **Scoring and replication.** Unexecuted editorial proposal: attempt 1000 independent tables at $`n=500`$, using the same tables across methods. Report bias, RMSE, valid-interval coverage and average length, with Monte Carlo uncertainty. Report every missing, invalid or errored estimate as a failure out of all attempts, and give valid-result denominators for each metric. Do not pool distinct mechanisms. No performance or scientific acceptance is asserted.

## Materials and access

- **Public materials.** [legacy record](../../../../dgp-submissions/registry/drafts/ate-nie-wager-2020-09-24-setup-b-v1.json); [legacy draft](../../../../dgp-submissions/registry/drafts/ate-nie-wager-2020-09-24-setup-b-v1.md); [generator](../../../../dgp-submissions/registry/generators/ate-nie-wager-2020-09-24-setup-b-v1.py); [archive](../../../../dgp-submissions/incoming/ate-nie-wager-2020-09-24-setup-b-v1.zip). Preserve existing attribution and sharing terms; this migration does not grant new redistribution rights.
- **Reproduction and protected materials.** In an isolated Python/NumPy environment without credentials, read the archive config.json scenario `original` and call `generator.generate(config,n=128,seed=1729)` using its parameter dictionary; check 8 equal-length observed columns, binary A and finite values, and compare truth.py with the derivation above. Record Python/NumPy versions. For an archive with nested contribution folders, use the folder matching `ate-nie-wager-2020-09-24-setup-b-v1`. Seed 1729 is a proposed public check seed, not a protected evaluation seed. Future held-out configurations, tables and references require separate private review.
