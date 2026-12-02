# ATE under nonlinear assignment and a zero treatment effect

## Research question

- **Primary domain.** `ate`
- **Keywords.** Binary treatment; Continuous outcome; Population average treatment effect
- **Question and intended use.** Estimate a scalar population ATE under the inherited mechanism. This is a migration candidate, with scientific acceptance pending.
- **Behavior under test.** Recover the population average of the specified effect function despite the nonlinear outcome response and, where applicable, covariate-dependent treatment assignment. Retain the source family rather than treating a changed target as a new mechanism.

## Study design and data source

Additional accessible source: [source full text](https://arxiv.org/html/1510.04342v4).

- **Motivation and references.** [Wager, S. and Athey, S. (2018). Estimation and Inference of Heterogeneous Treatment Effects using Random Forests. Journal of the American Statistical Association 113(523), 1228-1242. DOI: 10.1080/01621459.2017.1319839.](https://arxiv.org/abs/1510.04342v4). Legacy source locator: arXiv:1510.04342v4 PDF p.20, Section 5.1, common model and equation (27); p.21 Table 1 for $`d=5`$.. The citation and locator are inherited provenance, not a claim that this migration independently revalidated the original paper.
- **Population and sampling.** Independent individuals, with 5 baseline covariates and the distribution below. Parameters are fixed across tables. Proposed public smoke-check size $`n=128`$ and benchmark size $`n=500`$ are editorial choices, not source experiment reproductions.
- **Source adaptations.** Preserve the source mechanism with dimension $`d=5`$ and unit noise variance; rename source W as A. Target the superpopulation ATE $`\mathbb{E}[Y(1)-Y(0)]=0`$ instead of assessing the source CATE estimator. The zero ATE follows from the source $`\tau(x)=0`$. Use Python/NumPy PCG64, row-major X, independent uniform-threshold assignment and normal noise; distributional reconstruction, not identical R random samples. Use $`n=128`$, seed=1729 for a CPU interface check instead of the source estimator study (source $`n=500`$). No estimator is fitted. `effect_shift=0` is the source mechanism; +/-1 only test nonzero truth sensitivity internally and are not registered source scenarios. The source fixes marginal Gaussian potential-outcome laws but does not require a cross-world coupling. A single independent noise produces the observed law; a shared-error potential-outcome representation is only a mathematical completion, not an asserted original coupling.

## DAG and identification

- **Variables and causal structure.** X is the entire observed baseline vector; A is binary treatment; Y is the real-valued outcome. Grouping coordinates into X does not assert that every coordinate is active. Independent outcome noise has one child and is omitted from the graph. Treatment depends on the stated function of X. The null scenario has no A to Y edge because the treatment coefficient is exactly zero.
- **DAG edges.** `X -> A, X -> Y`
- **Assumptions.** Consistency, no interference, independent rows, and independent assignment randomness and outcome noise given X imply conditional exchangeability. The displayed propensity lies strictly between zero and one on the support; Gaussian logistic designs need not have uniform overlap bounds.

```mermaid
flowchart LR
  X["X (baseline covariates)"]
  A["A (treatment)"]
  Y["Y (outcome)"]
  X --> A
  X --> Y
```

## Variables and data-generating process

- **Variables and observed input.** One row per individual; columns X1 through X5, A and Y. Do not provide potential outcomes, true nuisance functions, effects, errors or reference values to estimators.
- **Draw order and scenarios.** Draw X, assignment conditional on X, and independent standard-normal outcome noise, then Y. All rows use the one inherited scenario `source_d5_sigma1` below; no random coefficients are introduced. Coordinate independence is specified by the covariate law.

### Structural equations

- **Structural parents.** `X -> A, X -> Y`

```math
\begin{aligned}
&X_j\overset{\mathrm{iid}}\sim\mathrm{Uniform}(0,1),\quad j=1,\ldots,5,\\
&e(X)=[1+20X_1(1-X_1)^3]/4,\quad A\mid X\sim\mathrm{Bernoulli}(e(X)),\\
&b(X)=2X_1-1,\\
&\tau(X)=0,\\
&\epsilon\sim N(0,1),\quad \epsilon\perp(X,A),\\
&\mu_0(X)=b(X)-\tau(X)/2,\quad\mu_1(X)=b(X)+\tau(X)/2,\\
&Y(a)=b(X)+(a-1/2)\tau(X)+\epsilon,\quad Y=Y(A).
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $\theta$ | Population ATE | $E[Y(1)-Y(0)]$; numerical value and derivation below. |
| $X,X_j,j$ | Baseline vector, coordinate and index | Distribution above; $`j=1,\ldots,5`$; exported as X1,...,X5. |
| $I_d,d$ | Identity covariance and dimension | $`d=5`$; Gaussian coordinates, where used, have unit variance and zero covariance. |
| $A,a,Y,Y(a)$ | Assignment, intervention value, observed and potential outcome | $`a\in\{0,1\}`$; $`Y=Y(A)`$; only A,Y observed. |
| $e(X)$ | Assignment probability | $[1+20X_1(1-X_1)^3]/4$. |
| $b(X)$ | Centered baseline | $2X_1-1$. |
| $\tau(X)$ | Conditional treatment contrast | $0$. |
| $\mu_0,\mu_1$ | Conditional arm means | $\mu_a(X)=2X_1-1+(a-1/2)(0)$, for $`a=0,1`$. |
| $\epsilon$ | Outcome disturbance | Independent standard normal per row and independent of covariates and assignment randomness. |
| $n,i$ | Table size and row index | $`i=1,\ldots,n`$; public check $`n=128`$; proposed benchmark $`n=500`$. |
| $\exp,\log,\max,\min,\sin,\pi,\mathbf1$ | Mathematical functions and constants | Natural exponential/logarithm, maximum/minimum, sine in radians, circle constant, and indicator; only functions appearing above are used. |
| `dimension` | Inherited fixed configuration | 5; legacy scenario `source_d5_sigma1`. |
| `noise_sd` | Inherited fixed configuration | 1.0; legacy scenario `source_d5_sigma1`. |
| `effect_shift` | Inherited fixed configuration | 0.0; legacy scenario `source_d5_sigma1`. |

## Data-generating process and estimand

- **Estimand.** ATE: $\theta=E[Y(1)-Y(0)]=E[\tau(X)]$, averaging over the entire specified covariate population on the outcome scale. This is not the realized sample average effect.
- **Truth check.** Analytic ATE: $`\tau(x)=0`$ everywhere. Independent verification integrates observed-arm IPW moments with Gauss-Legendre and normal Gauss-Hermite; naive population group difference is -1/3. Legacy reference: 0.0. This records a derivation/reference, not a new estimator benchmark result.

## Benchmark comparison

A concrete regularized standardization comparator fits a separate ridge regression of Y on all observed X coordinates in each arm: minimize mean squared error plus the sum of squared slope coefficients (penalty coefficient 1, unpenalized intercept). Standardize each coordinate using the training-arm mean and population-standard-deviation formula; replace a zero standard deviation by 1. Predict both arms for every row and average their difference. This intentionally simple linear model can be misspecified; it is a reproducible comparator, not an oracle. The baseline definitions and penalty are editorial proposals, not methods reported in the source.

- **Output and comparator.** Proposed comparison: scalar ATE and optional 95% interval from outcome-regression standardization, propensity-score IPW and cross-fitted AIPW with identical observed inputs. Include the unadjusted difference of means as a diagnostic; it need not identify the target under confounding. Choose and freeze nuisance learners before running comparisons.
- **Scoring and replication.** Unexecuted editorial proposal: attempt 1000 independent tables at $`n=500`$, using the same tables across methods. Report bias, RMSE, valid-interval coverage and average length, with Monte Carlo uncertainty. Report every missing, invalid or errored estimate as a failure out of all attempts, and give valid-result denominators for each metric. Do not pool distinct mechanisms. No performance or scientific acceptance is asserted.

## Materials and access

- **Public materials.** [legacy record](../../../../dgp-submissions/registry/drafts/ate-wager-athey-2018-confounded-null-v1.json); [legacy draft](../../../../dgp-submissions/registry/drafts/ate-wager-athey-2018-confounded-null-v1.md); [generator](../../../../dgp-submissions/registry/generators/ate-wager-athey-2018-confounded-null-v1.py); [archive](../../../../dgp-submissions/incoming/contributions.zip). Preserve existing attribution and sharing terms; this migration does not grant new redistribution rights.
- **Reproduction and protected materials.** In an isolated Python/NumPy environment without credentials, read the archive config.json scenario `source_d5_sigma1` and call `generator.generate(config,n=128,seed=1729)` using its parameter dictionary; check 7 equal-length observed columns, binary A and finite values, and compare truth.py with the derivation above. Record Python/NumPy versions. For an archive with nested contribution folders, use the folder matching `ate-wager-athey-2018-confounded-null-v1`. Seed 1729 is a proposed public check seed, not a protected evaluation seed. Future held-out configurations, tables and references require separate private review.
