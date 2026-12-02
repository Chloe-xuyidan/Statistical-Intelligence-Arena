# Fixed-query CATE with a Friedman baseline and trimmed sinusoidal propensity

## Research question

- **Primary domain.** `cate`
- **Keywords.** Confounding; Nonlinearity; Interactions; Linear effect; Effect heterogeneity
- **Question and intended use.** Migrate the existing Nie–Wager Setup A submission as a source-linked teaching and evaluation candidate for CATE at one fixed covariate query. This is the same legacy record, not a new mechanism contribution; formal scientific acceptance remains pending.
- **Behavior under test.** Estimate a simple linear treatment-effect surface in the presence of a nonlinear prognostic function and a correlated, trimmed treatment propensity. Distinguish difficulty in nuisance estimation from complexity of the effect itself.

## Study design and data source

- **Motivation and references.** Nie and Wager (2021), [Quasi-oracle estimation of heterogeneous treatment effects](https://doi.org/10.1093/biomet/asaa076), Section 6.1, Setup A; [arXiv v4](https://arxiv.org/abs/1712.04912v4), PDF pp. 15–16. Preserve the legacy generator's five covariates, unit noise scale and outcome equation below. The paper uses a centered treatment term, whereas this submission uses an uncentered term: relative to the paper's baseline convention this adds half the conditional effect to both arm means, a covariate-dependent shift. The CATE is unchanged but the observed outcome law differs. The original paper's dimension and noise grids are not claimed to be reproduced.
- **Population and sampling.** Independent individuals, each with five independent uniform covariates, binary treatment and a real-valued outcome. Any positive integer sample size is supported by the legacy interface. Proposed evaluation uses $`n=1000`$; a generation check can use $`n=128`$. These are explicitly declared use settings, not reported evaluation results.

## DAG and identification

- **Variables and causal structure.** X denotes the complete observed vector X1–X5; A is treatment and Y is outcome. X affects treatment and outcome; A affects outcome. All five covariates are observed. The old extraction's latent candidate `Xj` is the indexed covariate notation, not an additional latent confounder. Independent outcome noise is specified in the equations.
- **DAG edges.** `X -> A, X -> Y, A -> Y`
- **Assumptions.** Consistency, no interference, conditional exchangeability given X, and positivity. The propensity is bounded between 0.1 and 0.9. Independent outcome noise has mean zero. The continuous response surfaces specify the version of CATE evaluated at the fixed query.

```mermaid
flowchart LR
  X["X (observed baseline covariates)"] --> A["A (treatment)"]
  X --> Y["Y (outcome)"]
  A --> Y
```

## Variables and data-generating process

- **Variables and observed input.** Each row contains X1, X2, X3, X4, X5, A and Y. Covariates lie in [0,1], $`A\in\{0,1\}`$, and Y is real-valued. Methods receive these columns and the query, but not the propensity, arm means, potential outcomes or reference effect as data columns.
- **Draw order and scenarios.** Generate the five independent covariates, then treatment conditional on X, then independent outcome noise and Y. Preserve the single `original` scenario with `tau_scale=1` and `noise_scale=1`. These parameters stay fixed across datasets; changing the sample size or seed does not create a new mechanism.

### Structural equations

- **Structural parents.** `X -> A, X -> Y, A -> Y`

```math
\begin{aligned}
X_{ij}&\overset{\mathrm{iid}}{\sim}\mathrm{Uniform}(0,1),\quad i=1,\ldots,n,\quad j=1,\ldots,5,\\
e(x)&=\max\{0.1,\min[\sin(\pi x_1x_2),0.9]\},\quad A_i\mid X_i\sim\mathrm{Bernoulli}(e(X_i)),\\
b(x)&=\sin(\pi x_1x_2)+2(x_3-0.5)^2+x_4+0.5x_5,\\
h(x)&=(x_1+x_2)/2,\quad \epsilon_{Y,i}\overset{\mathrm{iid}}{\sim}N(0,1),\quad\epsilon_{Y,i}\perp(X_i,A_i),\\
\mu_0(x)&=\sin(\pi x_1x_2)+2(x_3-0.5)^2+x_4+0.5x_5,\\
\mu_1(x)&=\sin(\pi x_1x_2)+2(x_3-0.5)^2+x_4+0.5x_5+(x_1+x_2)/2,\\
Y_i&=b(X_i)+A_i h(X_i)+\epsilon_{Y,i}.
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $i,j,n$ | Individual index, coordinate index and sample size | $i=1,\ldots,n$; $j=1,\ldots,5$; positive integer $n$, with 1000 proposed for evaluation. |
| $X_i,x$ | Observed covariate vector and its argument | Five independent $`\mathrm{Uniform}(0,1)`$ coordinates, exported as X1–X5. |
| $e(x)$ | Treatment propensity | Explicit clipped sinusoidal function above; clipping bounds 0.1 and 0.9. |
| $A_i$ | Binary treatment | Conditional Bernoulli draw with probability $e(X_i)$. |
| $b(x),h(x)$ | Prognostic mean and conditional effect | Explicit functions above; both legacy scale parameters equal 1. |
| $\epsilon_{Y,i}$ | Independent disturbance | Gaussian mean 0, variance 1; independent across individuals and of covariates and treatment. |
| $\mu_0,\mu_1,Y_i$ | Arm means and observed outcome | Explicit equations above; no extra centering or normalization. |
| $x_\star$ | Fixed primary query | $(0.2,0.3,0.5,0.5,0.5)$, inherited from the legacy truth implementation. |
| $\tau(x)$ | CATE function | $\mu_1(x)-\mu_0(x)=h(x)$. |

## Data-generating process and estimand

- **Estimand.** CATE: $\tau(x_\star)=\mathbb{E}[Y(1)-Y(0)\mid X=x_\star]$ on the additive outcome scale. The primary query stays fixed across datasets. The legacy secondary query (0.9,0.8,0.5,0.5,0.5) is retained as a diagnostic, not another DGP.
- **Truth check.** Cancellation of the prognostic mean gives $\tau(x)=(x_1+x_2)/2$, hence primary value 0.25 and secondary value 0.85. Check these against the ZIP's `truth.py`; estimation from a simulated sample is not the truth calculation. These already-public legacy values are teaching references, not undisclosed benchmark test truths.

## Benchmark comparison

- **Output and comparator.** Proposed comparison: scalar CATE estimates at the common query from a flexible arm-specific T-learner and an R-learner, using identical observed inputs. Neither receives oracle nuisance values. Estimator fitting and comparative performance are not established by this migration.
- **Scoring and replication.** Proposed, unexecuted plan: 1000 independent datasets of size 1000, with paired datasets across methods and seeds fixed before evaluation. Report bias, RMSE and failure rate; for nominal 95% intervals report coverage, average length and the number of valid intervals. Retain all failed runs in availability summaries. Report Monte Carlo uncertainty for coverage. This plan is an editorial addition, not a claim about experiments in the legacy ZIP.
 For point-estimation metrics, use finite returned estimates and report their denominator; count missing, nonfinite or errored estimates as failures out of all 1000 attempts. For intervals, count invalid or missing intervals separately and report coverage and length over valid intervals with that denominator. Do not silently exclude failures or pool scenarios.

## Materials and access

The legacy [ATE Setup A record](../../../../dgp-submissions/registry/drafts/ate-nie-wager-2021-a-v1.md) belongs to the same mechanism family. It uses six covariates, the centered treatment term and a population ATE target. This CATE record uses five covariates, the uncentered term and a fixed-query target. Retain this relationship for migration deduplication; different domain labels alone do not establish distinct mechanisms.

- **Public materials.** The linked paper and [legacy draft](../../../../dgp-submissions/registry/drafts/cate-nie-2021-setup-a-v1.md), [JSON record](../../../../dgp-submissions/registry/drafts/cate-nie-2021-setup-a-v1.json), [generator](../../../../dgp-submissions/registry/generators/cate-nie-2021-setup-a-v1.py) and [original ZIP](../../../../dgp-submissions/incoming/cate-nie-2021-setup-a-v1.zip) provide provenance. Preserve the original ID and attribution; this migration grants no new redistribution rights and includes no copied paper or third-party code.
- **Reproduction and protected materials.** In an isolated working directory with Python and NumPy, open the ZIP's config.json, select `scenarios["original"]`, call `generator.generate(config,n=128,seed=1729)` and `truth.truth(config)`, and check the returned column lengths and the analytic values above. The seed is a suggested reproducibility check, not a protected evaluation seed. Record the Python/NumPy versions. Future held-out seeds, generated evaluation tables and scoring references require a separate private review channel; none is newly published here.

**Related open proposal.** [PR #123](https://github.com/Statsinference/Statistical-Intelligence-Arena/pull/123) uses a centered treatment term. This legacy generator uses an uncentered term, adding half the conditional effect to both arm means. The observed outcome law therefore differs; this is a related adaptation, not a new independent effect family. Ambient dimensions also differ.
