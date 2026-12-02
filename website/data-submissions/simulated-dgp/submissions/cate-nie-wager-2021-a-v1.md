# Nie–Wager Setup A: CATE under nonlinear confounding

## Research question

- **Primary domain.** cate
- **Keywords.** Nonlinearity; Effect heterogeneity; Confounding; Bounded overlap; Irrelevant covariate

- **Question and intended use.** Can a method estimate the conditional average treatment effect (CATE) at a prespecified interior covariate profile in an observational study with nonlinear confounding? This is a candidate for evaluation (T03), not an accepted benchmark case.
- **Behavior under test.** The propensity and baseline response are nonlinear, whereas the CATE is linear in two effect modifiers. The design tests whether methods can distinguish treatment selection and prognostic variation from genuine effect heterogeneity under bounded overlap. It also tests robustness to an irrelevant observed covariate.

## Study design and data source

- **Motivation and references.** Nie, X. and Wager, S. (2021), [*Quasi-oracle estimation of heterogeneous treatment effects*](https://doi.org/10.1093/biomet/asaa076), Biometrika 108(2), 299–319. The reconstruction uses [arXiv:1712.04912v4 (2020-08-06)](https://arxiv.org/pdf/1712.04912v4), Section 6.1, printed pp. 15–16 (common unnumbered simulation equations and Setup A), Section 2 (Assumption 1), and Appendix B, p. 44, Table 1. We retain Setup A's distributions and centered treatment equation, select one source-reported setting, rename W to A, and introduce a fixed scalar query rather than the paper's integrated test-set loss. Independent treatment and outcome innovations and a local Python RNG specify our implementation; the author's RNG and code commit have not been verified. The figure captions and Appendix B disagree on the largest noise setting (3 versus 4); neither disputed setting is used. Separate publisher supplementary files remain unverified.
- **Population and sampling.** The population is synthetic, with independent individuals, independent baseline covariates, no clustering, no longitudinal dependence and no interference. Each table has one row per individual. The source reports sample sizes 500 and 1000; one fixed source setting is selected for this candidate. Exact selected settings and the query are supplied privately. No claim is made to reproduce all source experiments.

## DAG and identification

- **Variables and causal structure.** X1 and X2 are observed pretreatment confounders and effect modifiers; X3, X4 and X5 are observed prognostic covariates; X6 is observed but causally inactive. A is binary treatment and Y is a continuous outcome. Covariates precede treatment, which precedes outcome. Independent treatment and outcome disturbances are not observed; there is no shared latent confounder. The edge list represents the sole declared scenario.
- **DAG edges.** `X1 -> A, X2 -> A, X1 -> Y, X2 -> Y, X3 -> Y, X4 -> Y, X5 -> Y, A -> Y`
- **Assumptions.** Consistency, well-defined treatment, no interference, independent individuals, conditional exchangeability of potential outcomes given X and positivity hold by construction. The propensity is bounded away from zero and one. No identification assumption is intentionally violated. CATE at the interior query is defined by the continuous conditional-mean version; identification does not imply accurate finite-sample estimation.

## Variables and data-generating process

- **Variables and observed input.** Each estimator receives the same table with columns `X1`, `X2`, `X3`, `X4`, `X5`, `X6`, `A`, `Y`, and the same prespecified query vector as task metadata. X1–X6 are dimensionless continuous covariates on [0,1]; A is 0 or 1; Y is real-valued in simulated outcome units. Propensities, baseline means, disturbances, potential outcomes and true effects are not supplied as observation columns.
- **Draw order and scenarios.** For each row, draw the six independent covariates, calculate the propensity, draw treatment using an independent uniform innovation, draw independent standard Gaussian outcome noise, and generate Y. The source mechanism is fixed in one declared scenario (`original`); the query is an adaptation, not another mechanism family. The selected sample size, noise scale and query are fixed across evaluation tables; the replicate seed changes. No random table-level parameters are used. The proposed replicate schedule is specified below; actual evaluation seeds are reserved for private review.

### Structural equations

- **Structural parents.** `X1 -> A, X2 -> A, X1 -> Y, X2 -> Y, X3 -> Y, X4 -> Y, X5 -> Y, A -> Y`

$$
X_{ij}\sim U(0,1),\quad i=1,\ldots,n,\quad j=1,\ldots,d,\quad d=6.
$$

$$
s(x)=\sin(\pi x_1x_2),\qquad e(x)=\max(0.1,\min(0.9,s(x))).
$$

$$
\epsilon_{Ai}\sim U(0,1),\qquad A_i=I(\epsilon_{Ai}\lt e(X_i)).
$$

$$
b(x)=s(x)+2(x_3-0.5)^2+x_4+0.5x_5,\qquad \tau(x)=\frac{x_1+x_2}{2}.
$$

$$
\epsilon_{Yi}\sim N(0,1),\qquad Y_i=b(X_i)+(A_i-0.5)\tau(X_i)+\sigma\epsilon_{Yi}.
$$

$$
\mu_0(x)=\sin(\pi x_1x_2)+2(x_3-0.5)^2+x_4+0.5x_5-\frac{x_1+x_2}{4}.
$$

$$
\mu_1(x)=\sin(\pi x_1x_2)+2(x_3-0.5)^2+x_4+0.5x_5+\frac{x_1+x_2}{4}.
$$

Here U denotes the uniform distribution, N denotes the normal distribution, and I is the indicator function. All baseline components are independently drawn. The two disturbances are mutually independent and independent of all baseline draws, with independent draws across individuals. The functions and numerical coefficients above are source-reported, not additional protected test settings.

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $U$, $N$, $I$ | Distribution and indicator notation | U denotes the uniform distribution; N denotes the normal distribution with mean and variance as arguments; I is one if its condition holds and zero otherwise. |
| $i$, $j$ | Individual and covariate indices | $i=1,\ldots,n$; $j=1,\ldots,6$. |
| $n$, $d$ | Rows and covariate dimension | One source-reported sample size selected privately; $d=6$ matches the fixed schema. |
| $X_i$, $X_{ij}$, $x$, $x_j$ | Baseline vector, components and generic profile | Independent uniform draws on (0,1); observed columns X1–X6. X1–X5 active overall, X1–X2 active in treatment and CATE; X6 inactive. |
| $s(x)$ | Nonlinear shared component | $\sin(\pi x_1x_2)$; $\pi$ is the mathematical constant. |
| $e(x)$ | Propensity | $\max(0.1,\min(0.9,\sin(\pi x_1x_2)))$; source clipping bounds. |
| $\epsilon_{Ai}$ | Treatment innovation | Independent $`\mathrm{Uniform}(0,1)`$, not observed. |
| $A_i$, $a$ | Observed treatment and intervention level | $A_i=I(\epsilon_{Ai}\lt e(X_i))$; a is 0 or 1; indicator is one when its condition holds. |
| $b(x)$ | Centered baseline response | $\sin(\pi x_1x_2)+2(x_3-0.5)^2+x_4+0.5x_5$; source coefficients. |
| $\tau(x)$ | CATE function | $(x_1+x_2)/2$; source coefficients. |
| $\epsilon_{Yi}$ | Outcome disturbance | Independent standard normal, not observed. |
| $\sigma$ | Outcome noise standard deviation | Positive fixed source-reported setting, identical across tables; exact selection in private config. |
| $Y_i$ | Observed outcome | $b(X_i)+(A_i-0.5)\tau(X_i)+\sigma\epsilon_{Yi}$, real-valued. |
| $\mu_0(x)$ | Conditional mean under control | $\sin(\pi x_1x_2)+2(x_3-0.5)^2+x_4+0.5x_5-(x_1+x_2)/4$. |
| $\mu_1(x)$ | Conditional mean under treatment | $\sin(\pi x_1x_2)+2(x_3-0.5)^2+x_4+0.5x_5+(x_1+x_2)/4$. |
| $Y(a)$ | Potential outcome under intervention a | Replace A with a in the outcome equation; not observed jointly. |
| $x^*$ | Fixed evaluation query | Interior six-dimensional profile, introduced for this benchmark; exact coordinates supplied privately and shared equally with estimators at evaluation time. |

The overall mechanism has five active covariates, with two confounders/effect modifiers. It is not high-dimensional at the source sample sizes. The sine of the product X1 X2 and the quadratic X3 term are nonlinear nuisance components; treatment interactions A X1 and A X2 yield a linear CATE.

## Data-generating process and estimand

- **Estimand.** CATE (conditional average treatment effect). The superpopulation contrast is $`\tau(x^*)=E[Y(1)-Y(0)\vert X=x^*]`$, treatment 1 minus treatment 0, in outcome units at the prespecified profile. Under the declared assumptions it equals the difference of observed arm-specific conditional means. There is no mediator or time-to-event target.
- **Truth check.** Substitute each intervention into the centered outcome equation and integrate the zero-mean outcome disturbance. Subtraction gives $\mu_1(x)-\mu_0(x)=(x_1+x_2)/2$. The reviewer can evaluate this expression at the private query using exact rational arithmetic and independently subtract the expanded arm means. The private verifier also checks zero and unit effects, an asymmetric profile, invariance to non-modifiers and a 32-row equation replay. The replay shares the RNG and draw order; neither calculation constitutes independent human reproduction. No Monte Carlo approximation is required for the target. The case-specific numeric truth and diagnostic report are supplied privately.

## Benchmark comparison

- **Output and comparator.** Each method returns one scalar CATE estimate at the common query, optionally with a 95% confidence interval. A proposed non-oracle baseline is the difference of two ordinary least-squares regressions of Y on an intercept and all six covariates, fitted separately in the two treatment arms and evaluated at the query. This intentionally simple comparator may be biased under nonlinear nuisance structure. No method receives oracle functions or reference values.
- **Scoring and replication.** Proposed (not yet run): 1,000 attempted replicate tables for the single scenario, equally weighted. A maintainer assigns a private master seed and a deterministic unique seed per replicate (for example master seed plus replicate index); identical tables and query are reused across methods. Report bias and RMSE on finite successful point estimates, with success denominators and failure rate over all 1,000 attempts. Failed, missing, nonfinite or non-estimable outputs are recorded, not silently retried or deleted. For methods offering intervals, report conditional empirical coverage and mean interval length over valid intervals, plus coverage over all attempts counting missing/invalid intervals as noncoverage; report interval failures separately. Methods not offering intervals are marked not applicable for interval metrics. A method with no successful estimates has undefined bias/RMSE. No benchmark comparisons, bootstrap or coverage experiments have been performed in the collection stage.

## Materials and access

- **Public materials.** The [journal DOI](https://doi.org/10.1093/biomet/asaa076), [versioned preprint](https://arxiv.org/abs/1712.04912v4) and [author R repository](https://github.com/xnie/rlearner) identify the source. Links do not imply redistribution permission; the author code commit, separate publisher supplement, source rights and deduplication remain pending review. No author code or paper PDF is redistributed. The independent Python reconstruction was AI-assisted.
- **Reproduction and protected materials.** The private contribution `cate-nie-wager-2021-a-v1.zip` contains `collection.json`, `card.md`, `config.json`, `schema.csv`, `generator.py`, `truth.py`, `verify.py`, `requirements.txt`, `checks/report.json`, `checks/sample.json` and `MANIFEST.json`. Using the student collection toolkit and the archive's pinned-by-hash source files, unpack into `contributions/cate-nie-wager-2021-a-v1/` and run `python collect.py check contributions/cate-nie-wager-2021-a-v1 --run --n 128 --seed <private-smoke-seed>` from the toolkit root, replacing the seed with the value in the private report. The recorded check passed for the sole scenario on Python 3.13.5 (standard library only). Full generator, selected settings, query, seeds, smoke table, reference value and verification evidence are reserved for the agreed private review channel. Official evaluation tables have not been generated. Local checks do not establish scientific acceptance; the contribution remains a candidate awaiting review.
