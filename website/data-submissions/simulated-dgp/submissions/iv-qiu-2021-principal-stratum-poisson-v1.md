# High-dimensional IV with principal-stratum Poisson outcome shifts

## Research question

- **Primary domain.** `iv`
- **Keywords.** Principal strata; High-dimensional covariates; Poisson shifts; LATE
- **Question and intended use.** Estimate the target defined below from the observed table. This migrates an existing registry design as a teaching and evaluation candidate; the scenario-to-record mapping preserves the original submissions.
- **Behavior under test.** Compare regularized/cross-fitted conditional IV estimation with linear 2SLS and naive regression. This tests adjustment under 200 correlated covariates and non-Gaussian latent-stratum outcome shifts.

## Study design and data source

- **Motivation and references.** [Qiu, Y., Tao, J., and Zhou, X.-H. (2021). Inference of Heterogeneous Treatment Effects using Observational Data with High-Dimensional Covariates. Journal of the Royal Statistical Society Series B 83(5), 1016-1043. DOI 10.1111/rssb.12469.](https://academic.oup.com/jrsssb/article/83/5/1016/7056069) Source locator recorded in the archive: Publisher full-text HTML Section 2 Eq. (1) LCSTE and Assumption 1; Section 6 DGP2 Eq. (38), preceding X,Z,D generation and following fixed constants and p grid. Equation (38) MathML inspected to confirm identical Poisson subgroup additions to both potential outcomes. No author code used; fixed commit not applicable.
- **Source versus adaptation.** Select Section 6 DGP2 without interactions and $`p=200`$ from the source dimension grid; retain all four lambda11 settings. Explicitly use independent Poisson, threshold, outcome and instrument innovations because the article does not give an author seed/coupling implementation. This retains the registered alpha0 target, with independently written NumPy sampling. The existing Gaussian principal-stratum submission is a related mechanism with a different outcome law and is not merged into this Poisson variant. The present migration checks the archived specification and implementation; prior source-audit statements remain archive evidence, not a new claim to have replicated the paper's experiments or independently verified every publication version.
- **Population and sampling.** Independent individuals; one row per person. Unless explicitly stated below, all draws are independent across rows. Proposed evaluation uses $`n=1000`$ and the reproduction smoke check uses n=128. These are evaluation/interface choices, not newly attributed source settings.

## DAG and identification

- **Variables and causal structure.** X is observed X1–X200, Z is binary encouragement, A is source D, and Y is continuous. $`S=(A(0),A(1))`$ is the latent principal stratum; its components are jointly generated before encouragement uptake. The Poisson innovations affect Y only and stay out of the DAG.
- **DAG edges.** `X -> Z, X -> S, X -> Y, S -> A, S -> Y, Z -> A, A -> Y`
- **Assumptions.** Consistency/no interference, Z independent of potential treatments and outcomes given X, exclusion, monotonicity by max coupling and positive conditional first stage. Marginal Z is confounded by X, so an unadjusted Wald ratio is not generally justified.

```mermaid
flowchart LR
  A["A (treatment)"]
  S["S (latent principal stratum)"]
  X["X (observed covariates)"]
  Y["Y (outcome)"]
  Z["Z (instrument)"]
  X --> Z
  X --> S
  X --> Y
  S --> A
  S --> Y
  Z --> A
  A --> Y
```

## Variables and data-generating process

- **Variables and observed input.** X is observed X1–X200, Z is binary encouragement, A is source D, and Y is continuous. $`S=(A(0),A(1))`$ is the latent principal stratum; its components are jointly generated before encouragement uptake. The Poisson innovations affect Y only and stay out of the DAG. Methods receive only the observed columns, roles and target query. Latent quantities, potential outcomes and reference values are excluded from estimator inputs.
- **Draw order and scenarios.** Follow the equations in their displayed order. Every scenario below is retained; coefficients are fixed across replicated tables unless a draw level is explicitly given. Conditional Bernoulli draws use separate independent $`\mathrm{Uniform}(0,1)`$ innovations given their displayed parents; Normal laws use variance as their second argument.

### Structural equations

- **Structural parents.** `X -> Z, X -> S, X -> Y, S -> A, S -> Y, Z -> A, A -> Y`

```math
\begin{aligned}
X&\sim N_{200}(0,\Sigma),\quad\Sigma_{jk}=0.5^{|j-k|},\quad \gamma_j=j^{-2},\quad \beta_j=2j^{-2},\\
Z\mid X&\sim\mathrm{Bernoulli}(\mathrm{expit}(X^\top\gamma)),\quad \epsilon_0,\epsilon_1,\epsilon_Y\overset{\rm iid}{\sim}N(0,1),\\
A(0)&=1\{X^\top\gamma-1+\epsilon_0\geq0\},\quad A^*(1)=1\{X^\top\gamma+1+\epsilon_1\geq0\},\\
A(1)&=\max\{A^*(1),A(0)\},\quad S=(A(0),A(1)),\quad A=ZA(1)+(1-Z)A(0),\\
K_{11}&\sim\mathrm{Poisson}(\lambda_{11}),\quad K_{00}\sim\mathrm{Poisson}(0.5),\\
B&=X^\top\beta+\epsilon_Y+K_{11}1\{A(0)=1\}+K_{00}1\{A(1)=0\},\\
Y(0)&=B,\quad Y(1)=1+B,\quad Y=Y(A),\qquad\lambda_{11}\in\{0.5,0.75,1,1.25\}.
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`i,n,j,k,p,\Sigma`$ | Row/coordinate indices and covariance | $`p=200`$; $`j,k=1,\ldots,200`$; Gaussian AR(1) covariance above. |
| $`X,Z,A,Y`$ | Observed baseline, instrument, exposure, outcome | Export X1–X200,Z,D,Y; D maps to A. |
| $`\gamma,\beta,\mathrm{expit}`$ | Coefficients and link | $`\gamma_j=1/j^2`$, $`\beta_j=2/j^2`$; $`\mathrm{expit}(v)=1/(1+e^{-v})`$. |
| $`\epsilon_0,\epsilon_1,\epsilon_Y,K_{11},K_{00}`$ | Unit innovations | Mutually independent, independent of X and instrument innovation; Normal and Poisson laws above. |
| $`A(0),A^*(1),A(1),S`$ | Potential treatment and latent stratum | Max coupling enforces no defiers; S not exported. |
| $`B,Y(a),\lambda_{11}`$ | Baseline potential outcome, potential responses and scenario parameter | B shared by both responses; $`\lambda_{00}=0.5`$; all four lambda11 values retained. |
| $`\theta`$ | LATE | $`E[Y(1)-Y(0)\mid A(1)\gt A(0)]=1`$. |



These four values set the Poisson shift in the baseline outcome of always-takers, for whom $`A(0)=1`$. The treatment contrast adds the same unit shift in all four scenarios.

| Legacy record | Scenario | Always-taker Poisson parameter $`\lambda_{11}`$ | Reference value |
| --- | --- | --- | --- |
| `iv-qiu-2021-principal-stratum-poisson-v1` | `source_lambda11_0p5` | 0.5 | 1.0 |
| `iv-qiu-2021-principal-stratum-poisson-v1` | `source_lambda11_0p75` | 0.75 | 1.0 |
| `iv-qiu-2021-principal-stratum-poisson-v1` | `source_lambda11_1` | 1 | 1.0 |
| `iv-qiu-2021-principal-stratum-poisson-v1` | `source_lambda11_1p25` | 1.25 | 1.0 |

## Data-generating process and estimand

- **Estimand.** LATE: $`\theta=E[Y(1)-Y(0)\mid A(1)\gt A(0)]=1`$. The conditional complier effect is also 1 at every X in this selected no-interaction design.
- **Truth check.** The Gaussian and stratum-specific Poisson terms are exactly shared across potentials and cancel, leaving $`Y(1)-Y(0)=1`$. Conditional instrument independence and positive complier probability yield conditional Wald ratio 1. Exact algebraic values have no Monte Carlo error; floating-point rounding remains. Historical `report.json`/`verify.py` claims are not substituted for a fresh estimator evaluation.

## Benchmark comparison

- **Output and comparator.** Compare regularized/cross-fitted conditional IV estimation with linear 2SLS and naive regression. This tests adjustment under 200 correlated covariates and non-Gaussian latent-stratum outcome shifts. Return one finite scalar estimate of the stated target and, optionally, a 95% interval. Use the same observed inputs and paired replicate tables for every method; do not select tuning parameters using the true target.
- **Scoring and replication.** Proposed, unexecuted plan: 1000 independently seeded tables per scenario at n=1000. Report bias, RMSE, finite-estimate counts and failure rates separately per scenario, with an equally weighted scenario summary only as a secondary result. For 95% intervals report coverage, mean length and Monte Carlo standard errors over valid intervals and the valid denominator. Missing/nonfinite outputs, exceptions and invalid intervals count as failures out of all attempted runs; never silently remove a scenario. This plan is an editorial addition and does not reproduce published Monte Carlo tables.

## Materials and access

- **Public materials.** [Legacy record `iv-qiu-2021-principal-stratum-poisson-v1`](../../../../dgp-submissions/registry/drafts/iv-qiu-2021-principal-stratum-poisson-v1.json) and [preserved generator](../../../../dgp-submissions/registry/generators/iv-qiu-2021-principal-stratum-poisson-v1.py). The old records, entry points and archives are retained unchanged. This proposal restates the independently implemented probability laws and links the cited papers; it does not redistribute article PDFs or author programs. Source copyrights remain with their holders; archive inclusion is not a grant of a new license. Formal scientific acceptance and sharing review remain maintainer decisions.
- **Reproduction and protected materials.** Locate each record's original archive via `implementation.source_archive` and `provenance.submission_file` in its linked JSON. Extract its `generator.py`, `truth.py`, `config.json` and any local helper (such as `common.py`) into a separate credential-free directory. With Python and the package-declared NumPy/SciPy dependencies, load `config.json`, select one parameter object from `scenarios`, call `generate(config=params,n=128,seed=1729)` and `truth(config=params)`, and compare the observed schema and the calculation above. Repeat for every mapped scenario; do not pass the entire configuration to a single-scenario hook. Record dependency versions and archive hashes. Existing public example settings are reproducibility inputs; any future held-out seeds, tables and scoring references belong in the private review channel. No benchmark performance or coverage is claimed here.


**Migration reproduction check (2026-12-01).** All 4 archived scenario entries mapped to this proposal were rerun at n=128, seeds 1729 and 1730, using reviewed generator/truth code in separate temporary directories with a cleared environment and no credentials. Checks passed for observed-only schema, finite values, row counts, same-seed reproduction, different-seed change, unchanged configurations and agreement with the archived target values. Python 3.12.5, NumPy 2.5.5 and SciPy 1.18.1 were available; exact runtime versions and file hashes are retained in the migration evidence. No archived verify.py, author estimator or coverage experiment was executed. These checks are not independent-person scientific acceptance.
