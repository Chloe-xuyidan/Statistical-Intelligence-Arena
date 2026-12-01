# Athey-Tibshirani-Wager (2019) third setting: heterogeneity and confounding combined

## Research question

- **Primary domain.** `cate`
- **Keywords.** Fixed-query effect; Treatment heterogeneity; Simulation
- **Question and intended use.** Recover the scalar conditional treatment effect specified below. This migrates legacy `cate-athey-2019-heterogeneity-confounding-v1` as an evaluation candidate, without claiming scientific acceptance.
- **Behavior under test.** Conditional average treatment effect at the declared query points for the combined setting: sigmoid-product heterogeneity on X1, X2 together with a beta-density propensity and a linear baseline on X3.

## Study design and data source

- **Motivation and references.** Athey, S., Tibshirani, J. and Wager, S. (2019). Generalized random forests. The Annals of Statistics 47(2), 1148-1178. DOI: 10.1214/18-AOS1709. [Source](https://arxiv.org/abs/1610.01271). Legacy source locator: Section 6.2 'Example: Causal Forests', arXiv:1610.01271v4 (5 Apr 2018) PDF pp.22-23: the section opens on p.22; the working equations $`\tau(x)`$ and $`e(x)=\tfrac14(1+\beta_{2,4}(x_3))`$, $`m(x)=2x_3-1`$, the sentence defining the third setting ('We also consider a third setting with both heterogeneity and confounding, that combines $`\tau(\cdot)`$ from the first setting with $`m(\cdot)`$ and $`e(\cdot)`$ from the second') and Table 1 all appear on p.23. The settings are unnumbered prose, so the locator gives page + paragraph instead of an equation number.
- **Population and sampling.** Independent individuals under the specified covariate law; dimension 5. A proposed evaluation uses $`n=1000`$; $`n=128`$ is the reproducibility check size. Neither is a newly completed estimator experiment.

**Legacy adaptations (retained).**

- Ambient dimension fixed at $`p=5`$ instead of the source's $`p\in\{10,20\}`$; the third setting needs only X1, X2 (effect) and X3 (confounding).
- The source writes $`Y\sim N(m(X)+(W-0.5)\tau(X),1)`$; this package uses $`A\in\{0,1\}`$ and $`Y=m(X)+A\tau(X)+\epsilon`$ with $`\epsilon\sim N(0,1)`$. The CATE is unchanged.
- The effect surface is identical to cate-wager-2018-sigmoid-product-v1 because the source builds the third setting by reusing tau from its first setting; the difference between the two contributions is the confounding structure, which is the point of this row of Table 1.
- The source aggregates over 60 replications with $`B=2000`$ trees; no forest is fitted here.

## DAG and identification

- **Variables and causal structure.** X is the full observed baseline vector, A binary treatment and Y observed outcome. Independent disturbances appear in equations only. Indexed covariate notation in extraction metadata does not designate hidden confounders.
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

- **Variables and observed input.** One row per individual; columns X1, X2, X3, X4, X5, A, Y. Only observed columns and the query are supplied to estimators; no oracle effects or nuisance values.
- **Draw order and scenarios.** Draw independent covariates per unit, then independent assignment uniforms to generate A conditional on X, then independent Gaussian errors. Retain scenario `original` with `{"tau_scale": 1.0, "noise_scale": 1.0}`. Parameters are fixed across units and datasets, not randomly redrawn.

### Structural equations

- **Structural parents.** `X -> A, X -> Y, A -> Y`

```math
\begin{aligned}
X_{ij}&\overset{\mathrm{iid}}{\sim}\mathrm{Uniform}(0,1),\quad i=1,\ldots,n,\quad j=1,\ldots,5,\\
e(x)&=[1+20x_3(1-x_3)^3]/4,\quad A_i\mid X_i\sim\mathrm{Bernoulli}(e(X_i)),\\
b(x)&=2x_3-1,\quad\tau(x)=[1+1/(1+\exp(-20(x_1-1/3)))][1+1/(1+\exp(-20(x_2-1/3)))],\\
\epsilon_i&\overset{\mathrm{iid}}{\sim}N(0,1),\quad\epsilon_i\perp(X_i,A_i),\\
\mu_0(x)&=2x_3-1,\\
\mu_1(x)&=2x_3-1+[1+1/(1+\exp(-20(x_1-1/3)))][1+1/(1+\exp(-20(x_2-1/3)))],\\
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
| $x_\star$ | Primary fixed query | `{"X1": 0.3333333333333333, "X2": 0.3333333333333333, "X3": 0.25, "X4": 0.5, "X5": 0.5}` inherited from truth.py/config.json. |

## Data-generating process and estimand

- **Estimand.** CATE: $\tau(x_\star)=E[Y(1)-Y(0)\mid X=x_\star]$ on the additive scale, where potential outcomes here use binary A labels.
- **Truth check.** Evaluate the declared effect function at the fixed primary query. Legacy reported value: 2.25. This is an analytic reference, not an estimate from a generated sample. The ZIP truth.py supplies the exact primary query; secondary queries are diagnostics, not separate contributions. These are legacy documented settings, not protected future evaluation truths.

## Benchmark comparison

- **Output and comparator.** Proposed, not executed: scalar fixed-query CATE from a flexible T-learner versus an R-learner with identical observed inputs and query.
- **Scoring and replication.** Proposed 1000 independent datasets of $`n=1000`$, paired across methods, with bias and RMSE on finite estimates and their denominator. Count errors/missing/nonfinite estimates as failures out of all attempts. For nominal 95% intervals report coverage, mean length and valid-interval count, separately reporting invalid/missing intervals. Report Monte Carlo uncertainty for coverage; no performance results are claimed.

## Materials and access

- **Public materials.** [Legacy draft](../../../../dgp-submissions/registry/drafts/cate-athey-2019-heterogeneity-confounding-v1.md), [raw record](../../../../dgp-submissions/registry/drafts/cate-athey-2019-heterogeneity-confounding-v1.json), [generator](../../../../dgp-submissions/registry/generators/cate-athey-2019-heterogeneity-confounding-v1.py), [archive](../../../../dgp-submissions/incoming/cate-athey-2019-heterogeneity-confounding-v1.zip). Existing attribution and access terms remain; migration grants no additional third-party redistribution rights.
- **Reproduction and protected materials.** In an isolated credential-free environment with Python and NumPy, inspect `generator.py`, truth.py and config.json in the archive. Select config.json scenario `original`, pass its parameter mapping to `generator.generate(config,n=128,seed=1729)` and `truth.truth(config)`; check observed column lengths, finite values, binary A and the analytic primary effect. Record Python/NumPy versions. A credential-free temporary-directory interface check with $`n=128`$ and seed=1729 passed during migration (column lengths, finite values, binary A and truth call). Benchmark fitting is not performed. Future held-out seeds and scoring truths require separate private review.

**Related open proposal.** [PR #127](https://github.com/Statsinference/Statistical-Intelligence-Arena/pull/127) uses a centered treatment term. This legacy generator uses an uncentered term, adding half the conditional effect to both arm means. The observed outcome law therefore differs; this is a related adaptation, not a new independent effect family. Ambient dimensions also differ.
