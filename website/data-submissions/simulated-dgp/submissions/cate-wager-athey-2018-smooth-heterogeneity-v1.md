# Wager–Athey: Smooth Heterogeneity under Randomized Treatment

## Research question

- **Primary domain.** cate
- **Keywords.** Randomized treatment; Smooth effect heterogeneity; Nonlinear interaction; Irrelevant covariates; Bounded overlap
- **Question and intended use.** Can estimators recover a smooth nonlinear CATE surface at a fixed profile despite inactive baseline coordinates? This is a candidate for evaluation.
- **Behavior under test.** Recover the product of two shifted logistic functions without confusing inactive features with effect modifiers. Randomized treatment removes confounding so the challenge is learning heterogeneous response surfaces.

## Study design and data source

- **Motivation and references.** [Wager and Athey (2018), Estimation and Inference of Heterogeneous Treatment Effects using Random Forests](https://doi.org/10.1080/01621459.2017.1319839), JASA 113(523), 1228–1242; [arXiv:1510.04342v4 (10 July 2017)](https://arxiv.org/pdf/1510.04342v4), Section 5.1, p.20, second experiment, Eq. (28), and Table 2, p.22. Preserve Eq. (28) only. Select the source $`d=8`$ branch to maintain a fixed schema; the other five dimensions are not implemented and remain the same family. Rename W to A, implement a local Python RNG, and use a fixed query instead of the source random test point. Original simulation software commit and separate publisher supplement are unverified.
- **Population and sampling.** Independent synthetic individuals, one row per unit, independent uniform coordinates, randomized binary treatment and Gaussian outcome noise. No interference or clustering. Source sample size is 5000; a separate 128-row smoke check is used.

## DAG and identification

- **Variables and causal structure.** X1 and X2 are active effect modifiers; X3–X8 are independent inactive covariates represented by the isolated X_other node. A is randomized treatment, Y continuous outcome. Disturbances remain in equations. No covariate causes treatment.
- **DAG edges.** `X1 -> Y, X2 -> Y, A -> Y`
- **Assumptions.** Consistency, conditional exchangeability (random assignment), positivity with propensity 0.5, independent units and no interference.

## Variables and data-generating process

- **Variables and observed input.** Each row contains X1 through X8 (unit interval), A (0 or 1) and Y (continuous simulated outcome units). All ten observed columns and the separate common query are provided to estimators. No latent innovation, potential outcomes, propensity or effect labels are included as columns.
- **Draw order and scenarios.** Draw baseline coordinates, independently draw treatment, evaluate deterministic effect functions, draw normal outcome noise, then compute Y. One declared scenario uses source $`d=8`$ and $`n=5000`$. The fixed query is an adaptation and the smoke-check size is not another scenario.

### Structural equations

- **Structural parents.** `X1 -> Y, X2 -> Y, A -> Y`

$$
X_{ij}\sim U(0,1),\quad i=1,\ldots,n,\quad j=1,\ldots,d.
$$

$$
e(x)=0.5,\quad m(x)=0.
$$

$$
A_i\sim B(1,0.5).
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
\mu_0(x)=-\zeta(x_1)\zeta(x_2)/2.
$$

$$
\mu_1(x)=\zeta(x_1)\zeta(x_2)/2.
$$

Coordinates are mutually independent across and within rows. Treatment is independently randomized, and independent standard normal outcome innovations are drawn per individual. The source specifies conditional marginal potential-outcome distributions; using a common innovation for both interventions is an implementation choice preserving the observed law and CATE. Exact query coordinates and seeds are private. No new effect function or propensity clipping is introduced.

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $i$, $j$ | Individual and coordinate indices | $i=1,\ldots,n$; $j=1,\ldots,d$. |
| $n$, $d$ | Table size and baseline dimension | Source $`n=5000`$ and d in 2, 3, 4, 5, 6, 8; selected fixed schema $`d=8`$. Exact evaluation configuration is private. |
| $U$, $N$, $B$ | Distribution notation | Uniform (lower, upper), normal (mean, variance), binomial (trials, probability). |
| $X_i$, $X_{ij}$ | Baseline vector and component | Independent U(0,1); observed columns X1–X8. |
| $x$, $x_j$, $t$ | Covariate argument, component, scalar function argument | Unit cube or unit interval. |
| $e(x)$ | Treatment propensity | 0.5 everywhere. |
| $m(x)$ | Average of the two arm means | 0 everywhere. |
| $A_i$, $a$ | Treatment and intervention level | B(1,0.5), independently of X; levels 0 and 1. |
| $\zeta(t)$ | Shifted logistic function | $1+1/(1+\exp(-20(t-1/3)))$; source slope 20, center 1/3. |
| $\tau(x)$ | Conditional treatment effect | $\zeta(x_1)\zeta(x_2)$; only X1 and X2 active. |
| $\epsilon_{Y,i}$ | Unobserved outcome innovation | Independent $`N(0,1)`$; independent of X and A; variance 1. |
| $Y_i$ | Observed continuous outcome | $(A_i-0.5)\tau(X_i)+\epsilon_{Y,i}$. |
| $\mu_0(x)$ | Control conditional mean | $-\zeta(x_1)\zeta(x_2)/2$. |
| $\mu_1(x)$ | Treated conditional mean | $\zeta(x_1)\zeta(x_2)/2$. |
| $Y(a)$ | Potential outcome | $m(X)+(a-0.5)\tau(X)+\epsilon_Y$ under intervention $`A=a`$. |
| $x^*$ | Fixed query profile | Exact coordinates in private review; eight-dimensional unit cube. |
| $E$ | Expectation | Under the synthetic population law. |

Total dimension is eight, active dimension two, confounding dimension zero. The product of shifted logistic functions produces a nonlinear cross-coordinate interaction; the treatment multiplier produces effect modification. The selected dimension is not high-dimensional relative to $`n=5000`$.

## Data-generating process and estimand

- **Estimand.** CATE (conditional average treatment effect), $`\tau(x^*)=E[Y(1)-Y(0)\mid X=x^*]`$, treated minus control in simulated outcome units at a fixed profile. Under the assumptions the conditional arm mean contrast identifies this target.
- **Truth check.** Subtract the control conditional mean from the treated conditional mean to recover the product of the two shifted logistic functions. Compare Decimal evaluations at 50 and 80 digits and the float conversion, independently evaluate the arm contrast using a hyperbolic tangent representation, check the midpoint anchor and inactive-coordinate invariance, equal-intervention zero contrast, nonadditive interaction and replay 32 rows. The replay shares RNG and order; all routes share scientific equations and configuration. Numerical error is a diagnostic, not a rigorous uniform bound. Exact query and numeric truth are reserved for private review.

## Benchmark comparison

- **Output and comparator.** Return a scalar CATE at the common query. The source compares causal forests with 7-NN and 50-NN. Proposed baseline: 50-nearest-neighbor matching within each treatment arm using Euclidean distance over all observed covariates, subtracting the control mean from the treated mean. Resolve ties by row order; fail if either arm has fewer than 50 units. All methods share the same observed tables and query, without oracle columns.
- **Scoring and replication.** Plan 25 independent attempted replicates of the selected scenario (weight one), following Table 2's replication count with a fixed-query adaptation. Use distinct deterministic private seeds and identical tables across methods. Report bias and RMSE over finite successful estimates together with failure rate and denominator across all attempts. For methods returning intervals, report 95% coverage and average length among valid intervals and all-attempt coverage counting missing or invalid intervals as noncoverage. No silent exclusions or retries; undefined metrics if no valid runs. No estimator or coverage experiment has been run.

## Materials and access

- **Public materials.** [Wager and Athey (2018), Estimation and Inference of Heterogeneous Treatment Effects using Random Forests](https://doi.org/10.1080/01621459.2017.1319839), JASA 113(523), 1228–1242; [arXiv:1510.04342v4 (10 July 2017)](https://arxiv.org/pdf/1510.04342v4), Section 5.1, p.20, second experiment, Eq. (28), and Table 2, p.22. Link and cite the paper; no original PDF or author software redistributed. Sharing permissions remain subject to maintainer confirmation.
- **Reproduction and protected materials.** Private archive `cate-wager-athey-2018-smooth-heterogeneity-v1.zip` contains the eight source files, exact configuration/query, generator, truth, verification, check evidence and SHA-256 manifest. Using the supplied student collection tools and Python 3.10+ (standard library), run `python collect.py check contributions/cate-wager-athey-2018-smooth-heterogeneity-v1 --run --n 128 --seed <private-check-seed>` with the privately supplied check seed. Source software, publisher supplement, mechanism-level duplicate checks (including related Eq. (29)), sharing rights and named scientific review remain pending. No large evaluation tables or benchmark seed schedule were generated.
