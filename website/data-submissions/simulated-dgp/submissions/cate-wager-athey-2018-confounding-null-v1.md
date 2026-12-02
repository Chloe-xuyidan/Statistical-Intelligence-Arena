# Wager–Athey: Confounding with a Null Conditional Treatment Effect

## Research question

- **Primary domain.** cate
- **Keywords.** Confounding; Null treatment effect; Nonlinear propensity; Irrelevant covariates; Bounded overlap
- **Question and intended use.** Can methods recover a zero conditional average treatment effect despite confounded treatment assignment and many irrelevant covariates? This is a candidate for evaluation.
- **Behavior under test.** Methods must adjust for the single active confounder rather than mistake an observational association for a causal effect. A nonlinear assignment mechanism and irrelevant covariates challenge matching and feature selection.

## Study design and data source

- **Motivation and references.** [Wager and Athey (2018), Estimation and Inference of Heterogeneous Treatment Effects using Random Forests](https://doi.org/10.1080/01621459.2017.1319839), JASA 113(523), 1228–1242; [arXiv:1510.04342v4 (10 July 2017)](https://arxiv.org/pdf/1510.04342v4), Section 5.1, p.20, first experiment, Eq. (27), and Table 1, p.21. Preserve the first experiment only. Select the source $`d=30`$ branch because the collection schema is fixed; the other five source dimensions are not implemented and remain the same family. Rename W to A and replace the random test profile with a fixed query; use local Python RNG rather than the original R implementation. Publisher supplement and original code commit have not been verified.
- **Population and sampling.** Independent synthetic individuals; one row per unit; independent uniform baseline coordinates, conditional treatment assignment and Gaussian outcome noise. No interference or clustering. Source sample size is 500; the local check uses 128 rows separately.

## DAG and identification

- **Variables and causal structure.** X1 is the sole active confounder; X2–X30 are independent inactive baseline covariates, shown as an isolated group X_other in the preview. A is binary treatment; Y is continuous outcome. There is no causal arrow from A to Y in this null structural implementation. Disturbances remain in the equations.
- **DAG edges.** `X1 -> A, X1 -> Y`
- **Assumptions.** Consistency, conditional exchangeability given X (source Eq. (2)), independent units and no interference. Positivity holds uniformly: the propensity ranges from 1/4 to 199/256, so both treatment states have positive probability throughout the cube.

## Variables and data-generating process

- **Variables and observed input.** Each row contains X1 through X30 (continuous unit-interval covariates), A (0 or 1), and Y (continuous simulated outcome units). Only those 32 columns are supplied to estimators, with the common query provided separately. No latent noise, propensity, arm mean, potential outcome or effect label is supplied.
- **Draw order and scenarios.** Draw independent covariates for each individual, then treatment conditional on X, then independent standard normal outcome noise, then Y. One declared source scenario fixes the dimension at 30 and the source sample size at 500. All coefficients remain as published. The fixed query is a benchmark adaptation; the 128-row smoke check is not a new scenario.

### Structural equations

- **Structural parents.** `X1 -> A, X1 -> Y`

$$
X_{ij}\sim U(0,1),\quad i=1,\ldots,n,\quad j=1,\ldots,d.
$$

$$
\beta_{2,4}(u)=20u(1-u)^3,\quad 0\leq u\leq 1.
$$

$$
e(x)=[1+\beta_{2,4}(x_1)]/4=0.25+5x_1(1-x_1)^3.
$$

$$
A_i\mid X_i\sim B(1,e(X_i)).
$$

$$
m(x)=2x_1-1,\quad \tau(x)=0.
$$

$$
\epsilon_{Y,i}\sim N(0,1).
$$

$$
Y_i=m(X_i)+\epsilon_{Y,i}.
$$

$$
\mu_0(x)=2x_1-1.
$$

$$
\mu_1(x)=2x_1-1.
$$

Coordinates are independent across units and within each vector. Treatment is drawn with independent uniform randomness implementing its conditional binomial law. Outcome disturbances are independent of covariates and treatment and across rows. The paper gives conditional marginal potential-outcome laws, not their joint coupling; a common disturbance for both interventions is an implementation choice that preserves the observed law and CATE. The exact fixed query, seeds and check artifacts are private. The null effect is public in Eq. (27) and must not be concealed by changing the mechanism.

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $i$, $j$ | Individual and coordinate indices | $i=1,\ldots,n$; $j=1,\ldots,d$. |
| $n$, $d$ | Table size and baseline dimension | Source Table 1 uses $`n=500`$ and d in 2, 5, 10, 15, 20, 30; this fixed-schema contribution selects $`d=30`$. Exact evaluation settings are in private review. |
| $U$, $N$, $B$ | Distribution notation | Uniform (lower, upper), normal (mean, variance), binomial (trials, probability). |
| $X_i$, $X_{ij}$ | Baseline vector and its components | Independent U(0,1) coordinates; columns X1–X30. |
| $x$, $x_j$, $u$ | Covariate argument, coordinate, scalar density argument | Values in the unit cube or unit interval. |
| $\beta_{2,4}(u)$ | Beta density | $20u(1-u)^3$ on the unit interval; shape parameters 2 and 4. |
| $e(x)$ | Treatment probability | $0.25+5x_1(1-x_1)^3$; no trimming. |
| $A_i$, $a$ | Observed treatment and intervention level | Conditional B(1,e); levels 0 and 1. |
| $m(x)$ | Centered main effect | $2x_1-1$. |
| $\tau(x)$ | Conditional average treatment effect | Constant zero, as stated in source. |
| $\epsilon_{Y,i}$ | Unobserved outcome disturbance | Independent $`N(0,1)`$, independent of X and A. |
| $Y_i$ | Continuous outcome | Main effect plus disturbance; no treatment term. |
| $\mu_0(x)$ | Control-arm conditional mean | $2x_1-1$. |
| $\mu_1(x)$ | Treated-arm conditional mean | $2x_1-1$. |
| $Y(a)$ | Potential outcome | Outcome under intervention $`A=a`$; both arms have the same conditional marginal law. |
| $x^*$ | Fixed query profile | In the 30-dimensional unit cube; exact coordinates reserved for private review. |
| $E$ | Expectation | Taken under the declared synthetic population law. |

Only X1 is active in treatment and outcome equations; the CATE active dimension is zero. The propensity is nonlinear, the outcome mean is linear, and no cross-coordinate or treatment interaction is present. Dimension 30 versus $`n=500`$ is not high-dimensional confounding.

## Data-generating process and estimand

- **Estimand.** CATE (conditional average treatment effect), $`\tau(x^*)=E[Y(1)-Y(0)\mid X=x^*]`$, treatment 1 minus control 0, in simulated outcome units at a fixed profile in the synthetic population. Under the assumptions, the conditional arm mean contrast identifies the target.
- **Truth check.** Both intervention means are identical, giving an exact null effect for every profile. Verify with separate rational arm-mean arithmetic at the query and boundary profiles, polynomial integration of the propensity and unadjusted association, and a 32-row replay using the expanded propensity polynomial. Replay shares RNG and draw order; all routes share the scientific equations and configuration. This is not independent-person scientific reproduction.

## Benchmark comparison

- **Output and comparator.** Return a scalar CATE estimate at the shared query. The source compares causal forests with nearest-neighbor matching. Proposed baseline: 10-nearest-neighbor matching separately in each treatment arm using Euclidean distance over all observed baseline covariates; subtract the two mean outcomes. Resolve distance ties by row order; report failure if either arm has fewer than 10 units. All methods receive identical observed tables and query, not oracle nuisance functions.
- **Scoring and replication.** Propose 500 independent attempted replicates of the single scenario (weight one), following source Table 1's replication count but using the fixed query adaptation. Assign distinct deterministic seeds from a private master seed and replicate index; reuse tables across methods. Report bias and RMSE among finite successful estimates and success counts/failure rates across all attempts. For methods supplying intervals, report 95% coverage and average length among valid intervals and all-attempt coverage counting missing or invalid intervals as noncoverage. No silent exclusions or retries; undefined metrics if no valid runs. No estimator comparison or interval experiment has been run.

## Materials and access

- **Public materials.** [Wager and Athey (2018), Estimation and Inference of Heterogeneous Treatment Effects using Random Forests](https://doi.org/10.1080/01621459.2017.1319839), JASA 113(523), 1228–1242; [arXiv:1510.04342v4 (10 July 2017)](https://arxiv.org/pdf/1510.04342v4), Section 5.1, p.20, first experiment, Eq. (27), and Table 1, p.21. Cite and link the paper; no paper PDF or author software redistributed. Sharing permissions remain subject to maintainer confirmation.
- **Reproduction and protected materials.** Private contribution archive `cate-wager-athey-2018-confounding-null-v1.zip` includes eight source files, exact configuration and query, generator, truth, verification, sample evidence, check report and SHA-256 manifest. With the supplied student collection tools and Python 3.10 or later (standard library only), run `python collect.py check contributions/cate-wager-athey-2018-confounding-null-v1 --run --n 128 --seed <private-check-seed>` using the seed supplied privately. The source bundle records the actual seed, environment and hashes. The official benchmark seed schedule and evaluation tables are not generated here. Named scientific review, duplicate checking, source-code commit and publisher supplement checks remain pending.
