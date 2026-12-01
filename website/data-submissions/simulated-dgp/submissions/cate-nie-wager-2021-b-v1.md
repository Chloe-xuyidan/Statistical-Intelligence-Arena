# Nie–Wager Setup B: nonlinear CATE in a randomized trial

## Research question

- **Primary domain.** cate
- **Keywords.** Randomized treatment; Effect heterogeneity; Nonlinear CATE; Nonlinear baseline; Irrelevant covariate
- **Question and intended use.** Can methods estimate CATE at a prespecified profile in a randomized experiment with nonlinear response surfaces? This is a candidate for evaluation, not an accepted case.
- **Behavior under test.** Constant propensity isolates the difficulty of estimating a nonlinear treatment effect from confounding. The baseline is piecewise linear with max functions; only two of six observed covariates modify the effect. Methods should distinguish prognostic variation from treatment effect variation, including possible changes in effect sign.

## Study design and data source

- **Motivation and references.** Nie, X. and Wager, S. (2021), [Quasi-oracle estimation of heterogeneous treatment effects](https://doi.org/10.1093/biomet/asaa076), Biometrika 108(2), 299–319. Reconstruction uses [arXiv:1712.04912v4 (2020-08-06)](https://arxiv.org/pdf/1712.04912v4), Section 6.1 p.15 shared unnumbered generation equations and p.16 Setup B unnumbered paragraph. Appendix B Table 2 (p.45), Tables 6 and 10 support the selected original parameter setting. The source uses test-set CATE error; this contribution adapts the target to a single fixed query, renames W to A and uses independent Python random innovations. No other setup is included. The figure captions and appendix disagree about the largest noise scale; the selected setting is common to both and neither disputed extreme is implemented.
- **Population and sampling.** A synthetic superpopulation of independent individuals, no interference or clustering. Each row is a single individual. The source considers 500 or 1000 rows and dimensions 6 or 12; this contribution fixes dimension 6 and selects one source setting. Exact selected settings and query are in the private config. No claim is made to reproduce all source experiments.

## DAG and identification

- **Variables and causal structure.** X1 and X2 are observed pretreatment effect modifiers and prognostic variables; X3–X5 are prognostic only; X6 is inactive. A is randomized binary treatment and Y is a continuous outcome. Covariates precede treatment and outcome. The independent treatment and outcome random innovations are unobserved; there is no shared latent confounder. The graph depicts the only declared scenario, with no covariate-to-treatment arrows.
- **DAG edges.** `X1 -> Y, X2 -> Y, X3 -> Y, X4 -> Y, X5 -> Y, A -> Y`
- **Assumptions.** Consistency, well-defined treatment, independent individuals, no interference, randomized treatment independent of covariates and potential outcomes, and positivity with propensity 0.5. No intentional identification violation. The continuous conditional-mean version defines the pointwise CATE; finite-sample estimation is not guaranteed by identification.

## Variables and data-generating process

- **Variables and observed input.** Each method receives the same numeric table `X1`, `X2`, `X3`, `X4`, `X5`, `X6`, `A`, `Y` and the same query vector as task metadata. Covariates are real-valued dimensionless standard normals; A is binary and Y is real-valued in simulated outcome units. No latent innovations, oracle nuisance functions, potential outcomes or true individual effects are included as columns.
- **Draw order and scenarios.** Draw the six independent covariates for each individual, draw treatment independently with probability 0.5, draw independent Gaussian outcome noise, evaluate the baseline and effect functions and construct the observed outcome. One declared scenario (`original`) retains the selected source mechanism; the fixed query is a benchmark adaptation. Sample size, noise scale and query remain fixed across tables; replicate seeds change. No random table-level parameters or additional mechanism families are introduced. Full selected parameters and seeds are private.

### Structural equations

- **Structural parents.** `X1 -> Y, X2 -> Y, X3 -> Y, X4 -> Y, X5 -> Y, A -> Y`

$$
X_{ij} \sim N(0,1), \quad i=1,\ldots,n, \quad j=1,\ldots,d, \quad d=6.
$$

$$
e(x)=0.5, \quad A_i \sim B(1,0.5).
$$

$$
b(x)=\max(x_1+x_2,x_3,0)+\max(x_4+x_5,0).
$$

$$
\tau(x)=x_1+\log(1+\exp(x_2)).
$$

$$
\epsilon_{Y,i} \sim N(0,1), \quad Y_i=b(X_i)+(A_i-0.5)\tau(X_i)+\sigma\epsilon_{Y,i}.
$$

$$
\mu_0(x)=\max(x_1+x_2,x_3,0)+\max(x_4+x_5,0)-0.5[x_1+\log(1+\exp(x_2))].
$$

$$
\mu_1(x)=\max(x_1+x_2,x_3,0)+\max(x_4+x_5,0)+0.5[x_1+\log(1+\exp(x_2))].
$$

All covariate components, treatment draws and outcome innovations are mutually independent within and across individuals before deterministic outcome construction. B(1,0.5) denotes a Bernoulli draw with probability 0.5; implementation uses an independent uniform random number internally. The functions and coefficients are public source equations; the selected evaluation settings are reserved for private review.

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $i$, $j$ | Individual and covariate indices | $i=1,\ldots,n$; $j=1,\ldots,d$. |
| $n$, $d$ | Table size and dimension | One source-reported sample size selected privately; $d=6$ matches the fixed schema. |
| $N$, $B$ | Distribution notation | Normal distribution with mean and variance as arguments; binomial distribution with trial count and success probability as arguments. |
| $X_i$, $X_{ij}$, $x$, $x_j$ | Baseline vector, components and generic profile | Independent $N(0,1)$ draws for columns X1–X6; X1–X5 active in Y, X6 inactive. |
| $e(x)$ | Treatment propensity | Constant $0.5$, independent of covariates. |
| $A_i$, $a$ | Binary treatment and intervention level | $A_i$ is an independent $B(1,0.5)$ draw; $a=0$ or $1$. |
| $b(x)$ | Centered baseline | $\max(x_1+x_2,x_3,0)+\max(x_4+x_5,0)$; source coefficients. |
| $\tau(x)$ | CATE function | $x_1+\log(1+\exp(x_2))$; source coefficients. |
| $\epsilon_{Y,i}$ | Outcome disturbance | Independent $N(0,1)$, not observed. |
| $\sigma$ | Outcome noise standard deviation | Positive fixed source-reported setting; exact selection in private config. |
| $Y_i$ | Observed continuous outcome | $b(X_i)+(A_i-0.5)\tau(X_i)+\sigma\epsilon_{Y,i}$ in simulated outcome units. |
| $\mu_0(x)$ | Control-arm mean | $\max(x_1+x_2,x_3,0)+\max(x_4+x_5,0)-0.5[x_1+\log(1+\exp(x_2))]$. |
| $\mu_1(x)$ | Treatment-arm mean | $\max(x_1+x_2,x_3,0)+\max(x_4+x_5,0)+0.5[x_1+\log(1+\exp(x_2))]$. |
| $Y(a)$ | Potential outcome under intervention a | Substitute a for A in the outcome equation; not jointly observed. |
| $x^*$ | Prespecified evaluation profile | Six finite coordinates, introduced for the benchmark; supplied privately and shared with all methods during evaluation. |

Five of six covariates enter the outcome equation and two modify the effect. There are no confounders and the mechanism is not high-dimensional relative to the source sample sizes. Nonlinearity arises from the max functions and log-softplus term; interactions arise from A multiplied by X1 and by the softplus of X2.

## Data-generating process and estimand

- **Estimand.** CATE (conditional average treatment effect), $`\tau(x^*)=E[Y(1)-Y(0)\mid X=x^*]`$. This is the superpopulation treatment 1 minus control 0 contrast at the fixed profile, in outcome units, with no mediator or time horizon. Randomization and consistency identify the difference of observed arm-specific conditional means.
- **Truth check.** The conditional means under the two interventions differ only in their centered treatment coefficient. Subtracting gives $\mu_1(x)-\mu_0(x)=x_1+\log(1+\exp(x_2))$. Evaluate at the private query using high-precision arithmetic, comparing 50 and 80 decimal digits and the float conversion difference. Independently subtract the two expanded arm means; check analytic special cases (zero, positive and negative effects), invariance to non-modifiers and a 32-row generator replay. The precision diagnostic is not a rigorous uniform error bound; both routes share the source equations, and replay shares the RNG and draw order. These are not independent human reproduction. No Monte Carlo approximation is needed for the target. Numeric case-specific truth and diagnostics are private.

## Benchmark comparison

- **Output and comparator.** Each method returns a scalar CATE estimate at the common query, optionally a 95% confidence interval. Proposed baseline: fit ordinary least-squares regressions with intercept and all six covariates separately in each arm and subtract predictions at the query. This simple comparator need not capture the nonlinear CATE. All methods receive the same observed inputs, never oracle nuisance functions or truth.
- **Scoring and replication.** Proposed, not run: 1,000 attempted tables for the sole scenario, equal weights. Maintainers choose a private master seed and unique deterministic replicate seeds (master seed plus replicate index); reuse each table and query across methods. Report bias and RMSE over finite successful estimates, success denominator and failure rate over all attempts. Missing, nonfinite and failed fits are recorded without silent retries. For interval-producing methods, report 95% empirical coverage and average length over valid intervals, plus coverage over all attempts counting invalid/missing intervals as noncoverage and interval failure rate. Interval metrics are not applicable for methods not offering intervals. With no valid estimates, bias/RMSE are undefined. No benchmark comparisons, bootstrap or coverage runs were performed during collection.

## Materials and access

- **Public materials.** [Journal DOI](https://doi.org/10.1093/biomet/asaa076), [versioned preprint](https://arxiv.org/abs/1712.04912v4), [author R repository](https://github.com/xnie/rlearner). The DOI landing page could not be retrieved during this reconstruction; the preprint and its Appendix B are the verified source. Separate publisher supplement and pinned author experiment commit remain missing. Linking sources does not grant redistribution rights; permissions and deduplication require maintainer review. No paper PDF or author code is redistributed; reconstruction is AI-assisted.
- **Reproduction and protected materials.** The private contribution `cate-nie-wager-2021-b-v1.zip` contains `collection.json`, `card.md`, `config.json`, `schema.csv`, `generator.py`, `truth.py`, `verify.py`, `requirements.txt`, `checks/report.json`, `checks/sample.json` and `MANIFEST.json`. Unpack into `contributions/cate-nie-wager-2021-b-v1/` in the student toolkit, review the source and run `python collect.py check contributions/cate-nie-wager-2021-b-v1 --run --n 128 --seed SEED`, replacing SEED with the private report value. The recorded CPU check passed for the sole declared scenario on Python 3.13.5 using the standard library. Full generator, selected parameters, query, seeds, sample table, truth and checks are available through the agreed private review channel; official evaluation tables are not generated. Local check and packaging do not establish scientific acceptance or receipt by maintainers.
