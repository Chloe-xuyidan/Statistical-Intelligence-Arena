# Lei–Candès (2021) simulation: zero control outcome with a double-sigmoid effect

## Research question

- **Primary domain.** `cate`
- **Keywords.** Fixed-query effect; Treatment heterogeneity; Simulation
- **Question and intended use.** Recover the scalar conditional treatment effect specified below. This migrates legacy `cate-lei-2021-conformal-cate-v1` as an evaluation candidate, without claiming scientific acceptance.
- **Behavior under test.** Conditional average treatment effect at the declared query points when the control potential outcome is identically zero, so the effect equals the treated conditional mean.

## Study design and data source

- **Motivation and references.** Lei, L. and Candes, E. J. (2021). Conformal inference of counterfactuals and individual treatment effects. Journal of the Royal Statistical Society: Series B (Statistical Methodology) 83(5), 911-938. DOI: 10.1111/rssb.12445. [Source](https://arxiv.org/abs/2006.06138). Legacy source locator: Section 3.6 'Numerical experiments', arXiv:2006.06138v2 (6 May 2021) PDF p.9 (covariate construction: '$`X_j=\Phi(X'_j)`$ ... equicorrelated multivariate Gaussian') and PDF p.10 (second and third bullets: '$`Y(0)=0`$', '$`E[Y(1)\mid X]=f(X_1)f(X_2)`$, $`f(x)=2/[1+\exp\{-12(x-0.5)\}]`$', and '$`e(x)=\tfrac14\{1+\beta_{2,4}(x_1)\}`$'). The section uses unnumbered bullets, so the locator cites the bullets and page rather than an equation number.
- **Population and sampling.** Independent individuals under the specified covariate law; dimension 10. A proposed evaluation uses $`n=1000`$; $`n=128`$ is the reproducibility check size. Neither is a newly completed estimator experiment.

**Legacy adaptations (retained).**

- The source uses $`d=10`$ or $`d=100`$ covariates and an equicorrelation $`\rho\in\{0,0.9\}`$; this package fixes $`d=10`$ with $`\rho=0`$, so the covariates are independent uniforms and X3..X10 are inert.
- Only the homoscedastic scenario $`\sigma^2=1`$ is used; the source also reports $`\sigma^2(x)=-\log(x_1)`$.
- $`\Phi(Z)`$ with Z standard normal is distributed as $`\mathrm{Uniform}(0,1)`$, so the covariates are drawn directly as uniforms; no numerical normal cdf is needed at $`\rho=0`$.
- The source evaluates interval coverage of CATE and ITE; this package only declares the mechanism and its population CATE. No conformal procedure is run.

## DAG and identification

- **Variables and causal structure.** X is the full observed baseline vector, A binary treatment and Y observed outcome. Independent disturbances appear in equations only. Indexed covariate notation in extraction metadata does not designate hidden confounders. The generator directly draws independent uniforms, distributionally equivalent to the stated Gaussian CDF transform at $`\rho=0`$. $F_{2,4}(u)=10u^2(1-u)^3+10u^3(1-u)^2+5u^4(1-u)+u^5$; $\Phi$ is the standard normal CDF. Independent noise is $`N(0,1)`$, only in the treated arm.
- **DAG edges.** `X -> A, X -> Y, A -> Y`
- **Assumptions.** Consistency, no interference, independent sampling, conditional exchangeability given the full X, and positive probability of both arms on the covariate support. Continuous response functions define the conditional version at the fixed query.

```mermaid
flowchart LR
  X["X (observed covariates)"]
  A["A (treatment)"]
  Y["Y (outcome)"]
  X --> A
  X --> Y
  A --> Y
```

## Variables and data-generating process

- **Variables and observed input.** One row per individual; columns X1, X2, X3, X4, X5, X6, X7, X8, X9, X10, A, Y. Only observed columns and the query are supplied to estimators; no oracle effects or nuisance values.
- **Draw order and scenarios.** Draw independent covariates per unit, then independent assignment uniforms to generate A conditional on X, then independent Gaussian errors. Retain scenario `original` with `{"tau_scale": 1.0, "noise_scale": 1.0}`. Parameters are fixed across units and datasets, not randomly redrawn.

### Structural equations

- **Structural parents.** `X -> A, X -> Y, A -> Y`

```math
\begin{aligned}
X_{ij}&\overset{\mathrm{iid}}{\sim}\mathrm{Uniform}(0,1),\quad i=1,\ldots,n,\quad j=1,\ldots,10,\\
e(x)&=[1+10x_1^2(1-x_1)^3+10x_1^3(1-x_1)^2+5x_1^4(1-x_1)+x_1^5]/4,\quad A_i\mid X_i\sim\mathrm{Bernoulli}(e(X_i)),\\
b(x)&=0,\quad\tau(x)=4/\{[1+\exp(-12(x_1-1/2))][1+\exp(-12(x_2-1/2))]\},\\
\epsilon_i&\overset{\mathrm{iid}}{\sim}N(0,1),\quad\epsilon_i\perp(X_i,A_i),\\
\mu_0(x)&=0,\\
\mu_1(x)&=0+4/\{[1+\exp(-12(x_1-1/2))][1+\exp(-12(x_2-1/2))]\},\\
Y_i&=A_i[\tau(X_i)+\epsilon_i].\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $i,j,n$ | Individual, coordinate, sample size | i=1,...,n; j=1,...,10; $`n=128`$ check, $`n=1000`$ proposed evaluation. |
| $X_i,x$ | Observed covariate vector and its argument | 10 independent coordinates with the law above; Xj maps to column Xj. |
| $A_i,Y_i$ | Treatment and observed response | Binary assignment and real outcome, generated in the order above. |
| $e,b,\tau$ | Propensity, control mean, conditional effect | Fully expanded equations above; all coefficients fixed, no random coefficients. |
| $\epsilon_i$ | Independent outcome disturbance | Unit Gaussian variance; independent across units, covariates and assignment. |
| $\mu_0,\mu_1$ | Conditional arm means | Expanded above; their difference is the CATE. |
| `tau_scale`, `noise_scale` | Legacy effect and noise scales | Both fixed at 1 in original; already substituted in all equations. |
| $x_\star$ | Primary fixed query | `{"X1": 0.5, "X2": 0.5, "X3": 0.5, "X4": 0.5, "X5": 0.5, "X6": 0.5, "X7": 0.5, "X8": 0.5, "X9": 0.5, "X10": 0.5}` inherited from truth.py/config.json. |

The direct independent-uniform draw is distributionally equivalent to the source transformation $X_j=\Phi(Z_j)$ with independent standard normal $Z_j$ and correlation $\rho=0$. The original auxiliary notation uses $f(u)=2/[1+\exp(-12(u-1/2))]$, $F_{2,4}$ for the $`\mathrm{Beta}(2,4)`$ CDF, $\Phi$ for the standard normal CDF, scalar argument $u$, and noise scale $\sigma=1$. These functions and parameters have been fully substituted above. The control outcome is identically zero; outcome noise only affects treated units.

## Data-generating process and estimand

- **Estimand.** CATE: $\tau(x_\star)=E[Y(1)-Y(0)\mid X=x_\star]$ on the additive scale, where potential outcomes here use binary A labels.
- **Truth check.** Evaluate the declared effect function at the fixed primary query. Legacy reported value: 1.0. This is an analytic reference, not an estimate from a generated sample. The ZIP truth.py supplies the exact primary query; secondary queries are diagnostics, not separate contributions. These are legacy documented settings, not protected future evaluation truths.

## Benchmark comparison

- **Output and comparator.** Proposed, not executed: scalar fixed-query CATE from a flexible T-learner versus an R-learner with identical observed inputs and query.
- **Scoring and replication.** Proposed 1000 independent datasets of $`n=1000`$, paired across methods, with bias and RMSE on finite estimates and their denominator. Count errors/missing/nonfinite estimates as failures out of all attempts. For nominal 95% intervals report coverage, mean length and valid-interval count, separately reporting invalid/missing intervals. Report Monte Carlo uncertainty for coverage; no performance results are claimed.

## Materials and access

- **Public materials.** [Legacy draft](../../../../dgp-submissions/registry/drafts/cate-lei-2021-conformal-cate-v1.md), [raw record](../../../../dgp-submissions/registry/drafts/cate-lei-2021-conformal-cate-v1.json), [generator](../../../../dgp-submissions/registry/generators/cate-lei-2021-conformal-cate-v1.py), [archive](../../../../dgp-submissions/incoming/cate-lei-2021-conformal-cate-v1.zip). Existing attribution and access terms remain; migration grants no additional third-party redistribution rights.
- **Reproduction and protected materials.** In an isolated credential-free environment with Python and NumPy, inspect `generator.py`, truth.py and config.json in the archive. Select config.json scenario `original`, pass its parameter mapping to `generator.generate(config,n=128,seed=1729)` and `truth.truth(config)`; check observed column lengths, finite values, binary A and the analytic primary effect. Record Python/NumPy versions. A credential-free temporary-directory interface check with $`n=128`$ and seed=1729 passed during migration (column lengths, finite values, binary A and truth call). Benchmark fitting is not performed. Future held-out seeds and scoring truths require separate private review.
