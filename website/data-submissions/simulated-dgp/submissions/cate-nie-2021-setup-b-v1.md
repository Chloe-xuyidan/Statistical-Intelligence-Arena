# Nie–Wager (2021) Setup B: randomised trial with a logarithmic treatment effect

## Research question

- **Primary domain.** `cate`
- **Keywords.** Fixed-query effect; Treatment heterogeneity; Simulation
- **Question and intended use.** Recover the scalar conditional treatment effect specified below. This migrates legacy `cate-nie-2021-setup-b-v1` as an evaluation candidate, without claiming scientific acceptance.
- **Behavior under test.** Conditional average treatment effect at the declared query points; linear in X1 plus a log-sum-exp transform of X2.

## Study design and data source

- **Motivation and references.** Nie, X. and Wager, S. (2021). Quasi-oracle estimation of heterogeneous treatment effects. Biometrika 108(2), 299-319. DOI: 10.1093/biomet/asaa076. [Source](https://arxiv.org/abs/1712.04912). Legacy source locator: Section 6.1, arXiv:1712.04912v4 (6 Aug 2020) PDF p.16, unnumbered Setup B paragraph (no equation number in the source): 'Here, $`e^*(x)=1/2`$ for all x ... $`X_i\sim N(0,I_{d\times d})`$, $`\tau^*(X_i)=X_{i1}+\log(1+e^{X_{i2}})`$, and $`b^*(X_i)=\max\{X_{i1}+X_{i2},X_{i3},0\}+\max\{X_{i4}+X_{i5},0\}`$'.
- **Population and sampling.** Independent individuals under the specified covariate law; dimension 5. A proposed evaluation uses $`n=1000`$; $`n=128`$ is the reproducibility check size. Neither is a newly completed estimator experiment.

**Legacy adaptations (retained).**

- Dimension fixed at $`d=5`$, the smallest dimension for which b(x) is fully defined; the source varies $`d\in\{6,12\}`$.
- The source writes $`Y=b(X)+(W-0.5)\tau(X)+\sigma\epsilon`$; this package uses $`A\in\{0,1\}`$ and the same b, tau. The CATE is unchanged.
- sigma is fixed at 1 (the source also reports 0.5, 2, 3).

## DAG and identification

- **Variables and causal structure.** X is the full observed baseline vector, A binary treatment and Y observed outcome. Independent disturbances appear in equations only. Indexed covariate notation in extraction metadata does not designate hidden confounders.
- **DAG edges.** `X -> Y, A -> Y`
- **Assumptions.** Consistency, no interference, independent sampling, conditional exchangeability given the full X, and positive probability of both arms on the covariate support. Continuous response functions define the conditional version at the fixed query.

```mermaid
flowchart LR
  X["X (observed covariates)"]
  A["A (treatment)"]
  Y["Y (outcome)"]
  X --> Y
  A --> Y
```

## Variables and data-generating process

- **Variables and observed input.** One row per individual; columns X1, X2, X3, X4, X5, A, Y. Only observed columns and the query are supplied to estimators; no oracle effects or nuisance values.
- **Draw order and scenarios.** Draw independent covariates per unit, then independent assignment uniforms to generate A conditional on X, then independent Gaussian errors. Retain scenario `original` with `{"tau_scale": 1.0, "noise_scale": 1.0}`. Parameters are fixed across units and datasets, not randomly redrawn.

### Structural equations

- **Structural parents.** `X -> Y, A -> Y`

```math
\begin{aligned}
X_{ij}&\overset{\mathrm{iid}}{\sim}N(0,1),\quad i=1,\ldots,n,\quad j=1,\ldots,5,\\
e(x)&=1/2,\quad A_i\mid X_i\sim\mathrm{Bernoulli}(e(X_i)),\\
b(x)&=\max(x_1+x_2,x_3,0)+\max(x_4+x_5,0),\quad\tau(x)=x_1+\log(1+\exp(x_2)),\\
\epsilon_i&\overset{\mathrm{iid}}{\sim}N(0,1),\quad\epsilon_i\perp(X_i,A_i),\\
\mu_0(x)&=\max(x_1+x_2,x_3,0)+\max(x_4+x_5,0),\\
\mu_1(x)&=\max(x_1+x_2,x_3,0)+\max(x_4+x_5,0)+x_1+\log(1+\exp(x_2)),\\
Y_i&=b(X_i)+A_i\tau(X_i)+\epsilon_i.\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $i,j,n$ | Individual, coordinate, sample size | i=1,...,n; j=1,...,5; $`n=128`$ check, $`n=1000`$ proposed evaluation. |
| $X_i,x$ | Observed covariate vector and its argument | 5 independent coordinates with the law above; Xj maps to column Xj. |
| $A_i,Y_i$ | Treatment and observed response | Binary assignment and real outcome, generated in the order above. |
| $e,b,\tau$ | Propensity, control mean, conditional effect | Fully expanded equations above; all coefficients fixed, no random coefficients. |
| $\epsilon_i$ | Independent outcome disturbance | Unit Gaussian variance; independent across units, covariates and assignment. |
| $\mu_0,\mu_1$ | Conditional arm means | Expanded above; their difference is the CATE. |
| `tau_scale`, `noise_scale` | Legacy effect and noise scales | Both fixed at 1 in original; already substituted in all equations. |
| $x_\star$ | Primary fixed query | `{"X1": 0.5, "X2": 0.5, "X3": 0.0, "X4": 0.0, "X5": 0.0}` inherited from truth.py/config.json. |

## Data-generating process and estimand

- **Estimand.** CATE: $\tau(x_\star)=E[Y(1)-Y(0)\mid X=x_\star]$ on the additive scale, where potential outcomes here use binary A labels.
- **Truth check.** Evaluate the declared effect function at the fixed primary query. Legacy reported value: 1.4740769841801067. This is an analytic reference, not an estimate from a generated sample. The ZIP truth.py supplies the exact primary query; secondary queries are diagnostics, not separate contributions. These are legacy documented settings, not protected future evaluation truths.

## Benchmark comparison

- **Output and comparator.** Proposed, not executed: scalar fixed-query CATE from a flexible T-learner versus an R-learner with identical observed inputs and query.
- **Scoring and replication.** Proposed 1000 independent datasets of $`n=1000`$, paired across methods, with bias and RMSE on finite estimates and their denominator. Count errors/missing/nonfinite estimates as failures out of all attempts. For nominal 95% intervals report coverage, mean length and valid-interval count, separately reporting invalid/missing intervals. Report Monte Carlo uncertainty for coverage; no performance results are claimed.

## Materials and access

- **Public materials.** [Legacy draft](../../../../dgp-submissions/registry/drafts/cate-nie-2021-setup-b-v1.md), [raw record](../../../../dgp-submissions/registry/drafts/cate-nie-2021-setup-b-v1.json), [generator](../../../../dgp-submissions/registry/generators/cate-nie-2021-setup-b-v1.py), [archive](../../../../dgp-submissions/incoming/cate-nie-2021-setup-b-v1.zip). Existing attribution and access terms remain; migration grants no additional third-party redistribution rights.
- **Reproduction and protected materials.** In an isolated credential-free environment with Python and NumPy, inspect `generator.py`, truth.py and config.json in the archive. Select config.json scenario `original`, pass its parameter mapping to `generator.generate(config,n=128,seed=1729)` and `truth.truth(config)`; check observed column lengths, finite values, binary A and the analytic primary effect. Record Python/NumPy versions. A credential-free temporary-directory interface check with $`n=128`$ and seed=1729 passed during migration (column lengths, finite values, binary A and truth call). Benchmark fitting is not performed. Future held-out seeds and scoring truths require separate private review.

**Related open proposal.** [PR #108](https://github.com/Statsinference/Statistical-Intelligence-Arena/pull/108) uses a centered treatment term. This legacy generator uses an uncentered term, adding half the conditional effect to both arm means. The observed outcome law therefore differs; this is a related adaptation, not a new independent effect family. Ambient dimensions also differ.
