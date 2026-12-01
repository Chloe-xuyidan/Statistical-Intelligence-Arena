# Auxiliary-population instruments with covariate-dependent target effects

## Research question

- **Primary domain.** `iv`
- **Keywords.** Auxiliary-population instrument; Transportability; Target-population ATE; Masked instrument
- **Question and intended use.** Estimate the target defined below from the observed table. This migrates an existing registry design as a teaching and evaluation candidate; the scenario-to-record mapping preserves the original submissions.
- **Behavior under test.** Compare a cross-fitted estimator of the conditional-moment identification formula above using R and the observed covariates with target-only naive outcome regression. An auxiliary-population Wald estimate alone does not automatically equal the target-population ATE.

## Study design and data source

- **Motivation and references.** [Li W, Liu J, Ding P, Geng Z (2026). Identification and Multiply Robust Estimation of Causal Effects via Instrumental Variables from An Auxiliary Population. JASA 121(554):1372–1383. DOI:10.1080/01621459.2025.2576797. Read version has title ending auxiliary heterogeneous population.](https://arxiv.org/pdf/2407.18166v1) Source locator: arXiv:2407.18166v1 (2024-07-25), Section 2 (PDF pages 4–6), Assumptions 1–3, and Section 6 (PDF pages 14–15), including the rounded target 2.22. Journal-version equations have not been compared line by line.
- **Source versus adaptation.** Use the explicitly archived preprint v1 mechanism, not an assertion of exact journal-version matching. Preserve missing auxiliary IV as $`Z_{\mathrm{obs}}=0`$ plus R. Refine the rounded source 2.22 by numerical integration; source estimator misspecification options do not create new DGPs. The present migration checks the archived specification and implementation; prior source-audit statements remain archive evidence, not a new claim to have replicated the paper's experiments or independently verified every publication version.
- **Population and sampling.** Independent individuals; one row per person. Unless explicitly stated below, all draws are independent across rows. Proposed evaluation uses $`n=1000`$ and the reproduction smoke check uses n=128. These are evaluation/interface choices, not newly attributed source settings.

## DAG and identification

- **Variables and causal structure.** $`X`$ denotes observed Gaussian covariates `V1` through `V4`, and R denotes observed population membership, Z observed only in $`R=1`$, A is source treatment column X, and Y is observed. Source U is X_latent. The table exports V1–V4,R,Z_obs,X,Y: use R to distinguish an unavailable instrument from a genuine zero.
- **DAG edges.** `X -> X_latent, X -> R, X -> Z, X -> A, X -> Y, R -> Z, R -> A, R -> Y, Z -> A, X_latent -> A, X_latent -> Y, A -> Y`
- **Assumptions.** Instrument exclusion and conditional independence within $`R=1`$; relevance is negative but nonzero. Source cross-population identification additionally relies on its effect and confounding restrictions, represented here by the explicit shared h and mean-zero U given X. R depends only on X, with membership overlap. No claim that generic IV validity alone identifies the $`R=0`$ ATE.

```mermaid
flowchart LR
  A["A (treatment)"]
  R["R (population membership)"]
  X["X (observed covariates)"]
  X_latent["X_latent (unobserved common cause)"]
  Y["Y (outcome)"]
  Z["Z (instrument)"]
  X --> X_latent
  X --> R
  X --> Z
  X --> A
  X --> Y
  R --> Z
  R --> A
  R --> Y
  Z --> A
  X_latent --> A
  X_latent --> Y
  A --> Y
```

## Variables and data-generating process

- **Variables and observed input.** $`X`$ denotes observed Gaussian covariates `V1` through `V4`, and R denotes observed population membership, Z observed only in $`R=1`$, A is source treatment column X, and Y is observed. Source U is X_latent. The table exports V1–V4,R,Z_obs,X,Y: use R to distinguish an unavailable instrument from a genuine zero. Methods receive only the observed columns, roles and target query. Latent quantities, potential outcomes and reference values are excluded from estimator inputs.
- **Draw order and scenarios.** Follow the equations in their displayed order. Every scenario below is retained; coefficients are fixed across replicated tables unless a draw level is explicitly given. Conditional Bernoulli draws use separate independent $`\mathrm{Uniform}(0,1)`$ innovations given their displayed parents; Normal laws use variance as their second argument.

### Structural equations

- **Structural parents.** `X -> X_latent, X -> R, X -> Z, X -> A, X -> Y, R -> Z, R -> A, R -> Y, Z -> A, X_latent -> A, X_latent -> Y, A -> Y`

```math
\begin{aligned}
X_k&\overset{\rm iid}{\sim}N(0,1),\quad v_k=\mathrm{expit}(2X_k-1),\quad k=1,\ldots,4,\\
\rho^2&=0.75+1.5v_1+1.5v_2-0.3v_3-0.3v_4,\quad X_{\rm latent}\mid X\sim U(-\rho,\rho),\\
p_R&=\mathrm{expit}(0.8+3v_1-2v_2-v_3-v_4),\quad R\mid X\sim\mathrm{Bernoulli}(p_R),\\
Z\mid X,R=1&\sim\mathrm{Bernoulli}(\mathrm{expit}(-0.5-v_1+1.5v_2+2v_3-v_4)),\quad Z_{\rm obs}=0\;(R=0),\\
a_1(z)&=\mathrm{expit}(1.3-2.4z),\quad a_0(v)=\mathrm{expit}(v_1-v_2+0.8v_3-0.6v_4),\\
A\mid X,X_{\rm latent},R,Z&\sim\mathrm{Bernoulli}(Ra_1(Z)+(1-R)a_0(v)+0.1X_{\rm latent}),\\
h(R,v)&=2-R+2v_1-v_2+v_3-0.5v_4,\quad Y=h(R,v)(1+A)+X_{\rm latent}+\epsilon_Y,\quad\epsilon_Y\sim N(0,0.25).
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`i,n,k,X_k,v_k`$ | Unit/coordinate indices, observed and transformed covariates | $`k=1,\ldots,4`$; X_k maps to V_k; v deterministic logistic transform. |
| $`\mathrm{expit},\rho,X_{\rm latent}`$ | Link, latent support and common cause | $`\mathrm{expit}(w)=1/(1+e^{-w})`$; rho positive square root of formula; source U conditional uniform. |
| $`R,p_R,Z,Z_{\rm obs}`$ | Population, membership probability and instrument | $`R=0`$ target, $`R=1`$ auxiliary; Z missing at $`R=0`$ and encoded zero with mask R. |
| $`a_1,a_0,A`$ | Fixed propensity functions and exposure | Formula above; source treatment column X renamed A; additive U coefficient .1, not a logistic shift. |
| $`h,\epsilon_Y,Y,Y(a)`$ | Effect/baseline function and outcome | epsilon independent $`N(0,.25)`$; `effect_scale` fixed at 1; Y(a) substitutes a for A. |
| $`\theta`$ | Target-population ATE | $`E[h(0,v)\mid R=0]`$, weighted integral below. |



The following table preserves all original scenario identifiers and their submitted reference values; the truth calculation below explains their interpretation.

| Legacy record | Scenario | Reference value |
| --- | --- | --- |
| `iv-li-2026-aux-population-v1` | `source_v1` | 2.224373475244555 |

## Data-generating process and estimand

- **Estimand.** Target-population ATE: $`\theta=E[Y(1)-Y(0)\mid R=0]=E[(1-p_R)h(0,v)]/E[1-p_R]`$. The target population differs from the auxiliary instrument-observed population.
- **Truth check.** Integrate the four-dimensional Gaussian baseline weighted by $`1-p_R`$; the archived converged quadrature value is 2.224373475244555, not exactly the rounded source 2.22. Check increasing quadrature orders. Independent support checks use expit monotonicity and affine $`\rho^2`$ over boxes covering $`[0,1]^4`$: the $`R=0`$ envelope lies within [.0106603,.9997911], and $`R=1`$ analytic bounds within [.05609,.97948]. These floating-point bounds use outward padding and are not formal interval-arithmetic certificates; the generator rejects rather than clips invalid propensities. The quadrature truth has a convergence diagnostic, not an exact algebraic or rigorous error bound. Historical `report.json`/`verify.py` claims are not substituted for a fresh estimator evaluation.

The identification calculation in this particular model is explicit. For $`r=0`$,1 define e_r(v)=E[A given v,R=r], V_r(v)=e_r(v)(1-e_r(v)) and C_r(v)=Cov(A,Y given v,R=r). Independence of U from R given v and from Z given v,$`R=1`$ yields:

```math
\begin{aligned}
&C_r(v)=h(r,v)V_r(v)+0.1\mathrm{Var}(U\mid v),\qquad\\
&h(0,v)=\frac{C_0(v)-C_1(v)+h(1,v)V_1(v)}{V_0(v)}.
\end{aligned}
```

Here h(1,v) is identified by the conditional Wald ratio in the auxiliary population. Estimate those conditional moments and standardize the resulting h(0,v) over observed target-population covariates. This shows the shared-confounding restriction used for transport; a generic auxiliary Wald ratio alone is insufficient. In the equations U is X_latent and v is the four-vector of deterministic transformations.

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`e_r,V_r,C_r,r`$ | Population-specific conditional propensity, treatment variance and treatment-outcome covariance | Definitions above; $`r=0`$ target, $`r=1`$ auxiliary; $`V_0\gt0`$ under the declared propensity support. |

## Benchmark comparison

- **Output and comparator.** Compare a cross-fitted estimator of the conditional-moment identification formula above using R and the observed covariates with target-only naive outcome regression. An auxiliary-population Wald estimate alone does not automatically equal the target-population ATE. Return one finite scalar estimate of the stated target and, optionally, a 95% interval. Use the same observed inputs and paired replicate tables for every method; do not select tuning parameters using the true target.
- **Scoring and replication.** Proposed, unexecuted plan: 1000 independently seeded tables per scenario at n=1000. Report bias, RMSE, finite-estimate counts and failure rates separately per scenario, with an equally weighted scenario summary only as a secondary result. For 95% intervals report coverage, mean length and Monte Carlo standard errors over valid intervals and the valid denominator. Missing/nonfinite outputs, exceptions and invalid intervals count as failures out of all attempted runs; never silently remove a scenario. This plan is an editorial addition and does not reproduce published Monte Carlo tables.

## Materials and access

- **Public materials.** [Legacy record `iv-li-2026-aux-population-v1`](../../../../dgp-submissions/registry/drafts/iv-li-2026-aux-population-v1.json) and [preserved generator](../../../../dgp-submissions/registry/generators/iv-li-2026-aux-population-v1.py). The old records, entry points and archives are retained unchanged. This proposal restates the independently implemented probability laws and links the cited papers; it does not redistribute article PDFs or author programs. Source copyrights remain with their holders; archive inclusion is not a grant of a new license. Formal scientific acceptance and sharing review remain maintainer decisions.
- **Reproduction and protected materials.** Locate each record's original archive via `implementation.source_archive` and `provenance.submission_file` in its linked JSON. Extract its `generator.py`, `truth.py`, `config.json` and any local helper (such as `common.py`) into a separate credential-free directory. With Python and the package-declared NumPy/SciPy dependencies, load `config.json`, select one parameter object from `scenarios`, call `generate(config=params,n=128,seed=1729)` and `truth(config=params)`, and compare the observed schema and the calculation above. Repeat for every mapped scenario; do not pass the entire configuration to a single-scenario hook. Record dependency versions and archive hashes. Existing public example settings are reproducibility inputs; any future held-out seeds, tables and scoring references belong in the private review channel. No benchmark performance or coverage is claimed here.


**Migration reproduction check (2026-12-01).** All 1 archived scenario entries mapped to this proposal were rerun at n=128, seeds 1729 and 1730, using reviewed generator/truth code in separate temporary directories with a cleared environment and no credentials. Checks passed for observed-only schema, finite values, row counts, same-seed reproduction, different-seed change, unchanged configurations and agreement with the archived target values. Python 3.12.5, NumPy 2.5.5 and SciPy 1.18.1 were available; exact runtime versions and file hashes are retained in the migration evidence. No archived verify.py, author estimator or coverage experiment was executed. These checks are not independent-person scientific acceptance.
