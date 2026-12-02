# GRF: Confounding and Smooth Treatment Effect Heterogeneity

## Research question

- **Primary domain.** cate
- **Keywords.** Confounding; Smooth effect heterogeneity; Nonlinear interaction; Irrelevant covariates; Bounded overlap
- **Question and intended use.** Can a CATE estimator recover a smooth nonlinear effect surface while adjusting for a distinct confounding coordinate? Candidate for evaluation.
- **Behavior under test.** Separate treatment selection and prognostic variation from effect modification. The confounder X3 is distinct from effect modifiers X1 and X2; methods should adjust for the former without suppressing the latter.

## Study design and data source

- **Motivation and references.** [Athey, Tibshirani and Wager (2019), Generalized Random Forests](https://doi.org/10.1214/18-AOS1709), The Annals of Statistics 47(2), 1148–1178; [arXiv:1610.01271v4 (5 April 2018)](https://arxiv.org/pdf/1610.01271v4), Section 6.2, pp.22–23, third setting, Table 1 (confounding=yes, heterogeneity=yes). Preserve the third setting, which combines the effect function of the first setting with the propensity and midpoint of the second. This is related to Wager–Athey (2018) pure confounding and randomized product-logistic designs, but adds confounding to heterogeneous effects; family-level deduplication remains subject to review. Select $`p=20`$ with both $`n=800`$ and 1600 from Table 1 for a fixed schema; $`p=10`$ is not implemented. Rename W to A, use a fixed query instead of random test profiles and implement a local RNG. Original simulation code commit and separate publisher supplement are unverified.
- **Population and sampling.** Independent synthetic individuals, one row per unit, independent uniform coordinates, conditionally assigned binary treatment and Gaussian outcome noise. No clustering or interference. Source sample sizes are 800 and 1600; 128 rows per scenario are used for software checks only.

## DAG and identification

- **Variables and causal structure.** X1 and X2 are effect modifiers; X3 is a confounder causing A and Y; X4–X20 are independent inactive covariates represented by isolated X_other. A is binary treatment and Y continuous outcome. Disturbances are in equations. Both selected scenarios share this DAG.
- **DAG edges.** `X3 -> A, X1 -> Y, X2 -> Y, X3 -> Y, A -> Y`
- **Assumptions.** Consistency, conditional exchangeability given X, positivity with propensity bounded between 1/4 and 199/256, independent units and no interference.

## Variables and data-generating process

- **Variables and observed input.** Observed columns X1–X20 (unit interval), A (0 or 1), Y (continuous simulated outcome units); one row per individual. All 22 columns and a separate common query are supplied to estimators. No oracle functions, disturbances, potential outcomes or effect labels appear in the observed table.
- **Draw order and scenarios.** Draw independent baseline coordinates, evaluate propensity, draw treatment conditionally, evaluate deterministic midpoint and effect functions, draw independent normal noise, compute Y. The two scenarios use 800 and 1,600 rows, respectively, from the confounded and heterogeneous setting in Table 1. Both use 20 covariates and share the same propensity, effect and outcome-noise laws and fixed query.

### Structural equations

- **Structural parents.** `X3 -> A, X1 -> Y, X2 -> Y, X3 -> Y, A -> Y`

$$
X_{ij}\sim U(0,1),\quad i=1,\ldots,n,\quad j=1,\ldots,p.
$$

$$
e(x)=0.25+5x_3(1-x_3)^3.
$$

$$
A_i\mid X_i\sim B(1,e(X_i)).
$$

$$
m(x)=2x_3-1.
$$

$$
\zeta(t)=1+1/(1+\exp(-20(t-1/3))).
$$

$$
\tau(x)=\zeta(x_1)\zeta(x_2).
$$

$$
\epsilon_{Y,i}\sim N(0,1).
$$

$$
Y_i=m(X_i)+(A_i-0.5)\tau(X_i)+\epsilon_{Y,i}.
$$

$$
\mu_0(x)=2x_3-1-\zeta(x_1)\zeta(x_2)/2.
$$

$$
\mu_1(x)=2x_3-1+\zeta(x_1)\zeta(x_2)/2.
$$

Coordinates are mutually independent within and across rows. Treatment is drawn conditionally on X, and the normal outcome innovation is independent of X and A. The propensity is the source $`\mathrm{Beta}(2,4)`$ density transformation, expanded as a polynomial. No propensity clipping is used. The shared potential-outcome innovation is an implementation choice preserving the specified observed conditional law. Exact query coordinates and seeds remain private.

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $i$, $j$ | Unit and coordinate indices | $i=1,\ldots,n$; $j=1,\ldots,p$. |
| $n$, $p$ | Table size and baseline dimension | Source $`n=800`$ or 1600, $`p=10`$ or 20. Fixed schema $`p=20`$; both source sample sizes implemented. |
| $U$, $N$, $B$ | Distribution notation | Uniform (lower, upper), normal (mean, variance), binomial (trials, probability). |
| $X_i$, $X_{ij}$ | Baseline vector and component | Independent U(0,1); observed columns X1–X20. |
| $x$, $x_j$, $t$ | Covariate argument, component, scalar argument | Unit cube or unit interval. |
| $e(x)$ | Treatment propensity | $0.25+5x_3(1-x_3)^3$; source $`\mathrm{Beta}(2,4)`$ density scaled by 1/4 with offset 1/4. |
| $m(x)$ | Midpoint of the two arm means | $2x_3-1$; not the observed conditional mean under confounding. |
| $A_i$, $a$ | Treatment and intervention level | Conditional B(1,e(X)); observed A, levels 0 and 1. |
| $\zeta(t)$ | Shifted logistic function | $1+1/(1+\exp(-20(t-1/3)))$; source slope 20 and center 1/3. |
| $\tau(x)$ | Conditional treatment effect | $\zeta(x_1)\zeta(x_2)$. |
| $\epsilon_{Y,i}$ | Unobserved outcome innovation | Independent $`N(0,1)`$; variance 1. |
| $Y_i$ | Observed continuous outcome | $2X_{i3}-1+(A_i-0.5)\zeta(X_{i1})\zeta(X_{i2})+\epsilon_{Y,i}$. |
| $\mu_0(x)$ | Control conditional mean | $2x_3-1-\zeta(x_1)\zeta(x_2)/2$. |
| $\mu_1(x)$ | Treated conditional mean | $2x_3-1+\zeta(x_1)\zeta(x_2)/2$. |
| $Y(a)$ | Potential outcome | $m(X)+(a-0.5)\tau(X)+\epsilon_Y$ under intervention $`A=a`$. |
| $x^*$ | Fixed query | Exact coordinates private; 20-dimensional unit cube. |
| $E$ | Expectation | Under the synthetic population law. |

Total dimension 20, active dimension 3, confounding dimension 1, CATE dimension 2. The nonlinear propensity is quartic and the effect is a product of shifted logistic functions; treatment multiplies that effect. This is not high-dimensional relative to source sample sizes.

## Data-generating process and estimand

- **Estimand.** CATE (conditional average treatment effect), $`\tau(x^*)=E[Y(1)-Y(0)\mid X=x^*]`$, treated minus control at a fixed profile in the synthetic population, in outcome units. Identified by the conditional arm mean contrast under the stated assumptions.
- **Truth check.** Subtract the two arm means to recover the logistic product. Compare Decimal 50- and 80-digit evaluations and float conversion; independently compute the arm contrast with a hyperbolic tangent representation. Check the midpoint anchor, invariance to X3 and inactive coordinates, equal-intervention zero contrast, exact polynomial propensity integrals and replay 32 rows. The replay shares RNG and order; all routes share scientific equations and configuration. Numerical error is a diagnostic, not a rigorous bound. Exact query and numerical truth are private.

## Benchmark comparison

- **Output and comparator.** Return a scalar CATE at the common query. The source compares centered and uncentered GRF with two Wager–Athey procedures. Proposed baseline is a within-arm 50-nearest-neighbor mean contrast using Euclidean distance on all observed covariates; ties resolved by row order and fail if either arm has fewer than 50 rows. All methods receive the same observed table and query without oracle columns.
- **Scoring and replication.** Plan 60 independent attempted replicates per scenario, matching source replication count but with a fixed query instead of 1000 random test points. Equal scenario weights. Distinct private seeds and shared tables across methods. Report bias and RMSE among finite estimates, failure rate and denominator across attempts. For interval methods report nominal 95% coverage and mean length among valid intervals, plus all-attempt coverage counting invalid or missing intervals as noncoverage. No silent exclusions or retries; undefined metrics if no valid outputs. No estimator or coverage experiment has been run.

## Materials and access

- **Public materials.** [Athey, Tibshirani and Wager (2019), Generalized Random Forests](https://doi.org/10.1214/18-AOS1709), The Annals of Statistics 47(2), 1148–1178; [arXiv:1610.01271v4 (5 April 2018)](https://arxiv.org/pdf/1610.01271v4), Section 6.2, pp.22–23, third setting, Table 1 (confounding=yes, heterogeneity=yes). Cite and link the source; no source PDF or author software redistributed. Sharing permission pending maintainer confirmation.
- **Reproduction and protected materials.** Private archive `cate-athey-tibshirani-wager-2019-confounding-heterogeneity-v1.zip` contains eight core files, exact configuration/query, generator, truth, verification, check evidence and SHA-256 manifest. Using the supplied student collection tools and Python 3.10+ standard library, run `python collect.py check contributions/cate-athey-tibshirani-wager-2019-confounding-heterogeneity-v1 --run --n 128 --seed <private-check-seed>` with the privately supplied seed. Source code commit, publisher supplement, family-level deduplication, sharing permissions and named scientific review remain pending. No large evaluation tables or benchmark seed schedule generated.
