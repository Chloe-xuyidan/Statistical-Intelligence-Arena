# Wager–Athey (2018) appendix design: effect spread over q signal coordinates

## Research question

- **Primary domain.** `cate`
- **Keywords.** Fixed-query effect; Treatment heterogeneity; Simulation
- **Question and intended use.** Recover the scalar conditional treatment effect specified below. This migrates legacy `cate-wager-2018-sparse-signal-v1` as an evaluation candidate, without claiming scientific acceptance.
- **Behavior under test.** Conditional average treatment effect when the signal is spread additively over q = 4 of the 6 coordinates; the estimand at a query point is the sum of four sigmoid contributions minus 2.

## Study design and data source

- **Motivation and references.** Wager, S. and Athey, S. (2018). Estimation and Inference of Heterogeneous Treatment Effects using Random Forests. Journal of the American Statistical Association 113(523), 1228-1242. DOI: 10.1080/01621459.2017.1319839. [Source](https://arxiv.org/abs/1510.04342). Legacy source locator: Appendix A 'Additional Simulations', arXiv:1510.04342v4 (10 Jul 2017) PDF p.30, equation (30) for $`\tau(x)`$ and Table 5 (p.30) for the (q, d) grid; the preceding paragraph states 'we generate data with a treatment effect function (30)'.
- **Population and sampling.** Independent individuals under the specified covariate law; dimension 6. A proposed evaluation uses $`n=1000`$; $`n=128`$ is the reproducibility check size. Neither is a newly completed estimator experiment.

**Legacy adaptations (retained).**

- The source varies $`q\in\{2,4,6\}`$ and $`d\in\{6,12\}`$; this package fixes the (q, d) = (4, 6) cell so that the surface has an exact closed form with 4/q = 1.
- The source's second experiment (p.20, immediately after Eq. 28) states 'we evaluated the ability of causal forests to adapt to heterogeneity in $`\tau(x)`$, while holding $`m(x)=0`$ and $`e(x)=0.5`$ fixed'; the same values are used here and stated explicitly. Eq. (27) on the same page uses a beta-density propensity with $`m(x)=2X_1-1`$ for a different experiment and does not apply to this design.
- The source writes (W - 0.5) $`\tau(X)`$; this package uses A $`\tau(X)`$ with $`A\in\{0,1\}`$. The CATE is unchanged.
- The source reports Table 5 over 20 replications; no replication experiment is run here.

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

- **Variables and observed input.** One row per individual; columns X1, X2, X3, X4, X5, X6, A, Y. Only observed columns and the query are supplied to estimators; no oracle effects or nuisance values.
- **Draw order and scenarios.** Draw independent covariates per unit, then independent assignment uniforms to generate A conditional on X, then independent Gaussian errors. Retain scenario `original` with `{"tau_scale": 1.0, "noise_scale": 1.0}`. Parameters are fixed across units and datasets, not randomly redrawn.

### Structural equations

- **Structural parents.** `X -> Y, A -> Y`

```math
\begin{aligned}
X_{ij}&\overset{\mathrm{iid}}{\sim}\mathrm{Uniform}(0,1),\quad i=1,\ldots,n,\quad j=1,\ldots,6,\\
e(x)&=1/2,\quad A_i\mid X_i\sim\mathrm{Bernoulli}(e(X_i)),\\
b(x)&=0,\quad\tau(x)=\sum_{j=1}^{4}[1/(1+\exp(-12(x_j-1/2)))-1/2],\\
\epsilon_i&\overset{\mathrm{iid}}{\sim}N(0,1),\quad\epsilon_i\perp(X_i,A_i),\\
\mu_0(x)&=0,\\
\mu_1(x)&=0+\sum_{j=1}^{4}[1/(1+\exp(-12(x_j-1/2)))-1/2],\\
Y_i&=b(X_i)+A_i\tau(X_i)+\epsilon_i.\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $i,j,n$ | Individual, coordinate, sample size | i=1,...,n; j=1,...,6; $`n=128`$ check, $`n=1000`$ proposed evaluation. |
| $X_i,x$ | Observed covariate vector and its argument | 6 independent coordinates with the law above; Xj maps to column Xj. |
| $A_i,Y_i$ | Treatment and observed response | Binary assignment and real outcome, generated in the order above. |
| $e,b,\tau$ | Propensity, control mean, conditional effect | Fully expanded equations above; all coefficients fixed, no random coefficients. |
| $\epsilon_i$ | Independent outcome disturbance | Unit Gaussian variance; independent across units, covariates and assignment. |
| $\mu_0,\mu_1$ | Conditional arm means | Expanded above; their difference is the CATE. |
| `tau_scale`, `noise_scale` | Legacy effect and noise scales | Both fixed at 1 in original; already substituted in all equations. |
| $x_\star$ | Primary fixed query | `{"X1": 0.9, "X2": 0.9, "X3": 0.5, "X4": 0.5, "X5": 0.5, "X6": 0.5}` inherited from truth.py/config.json. |

The legacy q is fixed at 4 and the factor 4/q is 1, both substituted above.

## Data-generating process and estimand

- **Estimand.** CATE: $\tau(x_\star)=E[Y(1)-Y(0)\mid X=x_\star]$ on the additive scale, where potential outcomes here use binary A labels.
- **Truth check.** Evaluate the declared effect function at the fixed primary query. Legacy reported value: 0.9836748576936802. This is an analytic reference, not an estimate from a generated sample. The ZIP truth.py supplies the exact primary query; secondary queries are diagnostics, not separate contributions. These are legacy documented settings, not protected future evaluation truths.

## Benchmark comparison

- **Output and comparator.** Proposed, not executed: scalar fixed-query CATE from a flexible T-learner versus an R-learner with identical observed inputs and query.
- **Scoring and replication.** Proposed 1000 independent datasets of $`n=1000`$, paired across methods, with bias and RMSE on finite estimates and their denominator. Count errors/missing/nonfinite estimates as failures out of all attempts. For nominal 95% intervals report coverage, mean length and valid-interval count, separately reporting invalid/missing intervals. Report Monte Carlo uncertainty for coverage; no performance results are claimed.

## Materials and access

- **Public materials.** [Legacy draft](../../../../dgp-submissions/registry/drafts/cate-wager-2018-sparse-signal-v1.md), [raw record](../../../../dgp-submissions/registry/drafts/cate-wager-2018-sparse-signal-v1.json), [generator](../../../../dgp-submissions/registry/generators/cate-wager-2018-sparse-signal-v1.py), [archive](../../../../dgp-submissions/incoming/cate-wager-2018-sparse-signal-v1.zip). Existing attribution and access terms remain; migration grants no additional third-party redistribution rights.
- **Reproduction and protected materials.** In an isolated credential-free environment with Python and NumPy, inspect `generator.py`, truth.py and config.json in the archive. Select config.json scenario `original`, pass its parameter mapping to `generator.generate(config,n=128,seed=1729)` and `truth.truth(config)`; check observed column lengths, finite values, binary A and the analytic primary effect. Record Python/NumPy versions. A credential-free temporary-directory interface check with $`n=128`$ and seed=1729 passed during migration (column lengths, finite values, binary A and truth call). Benchmark fitting is not performed. Future held-out seeds and scoring truths require separate private review.
