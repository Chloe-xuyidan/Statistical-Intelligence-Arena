# Endogenous one-sided compliance with local treatment effects

## Research question

- **Primary domain.** `iv`
- **Keywords.** Conditional LATE; Noncompliance; Nonlinear effect heterogeneity; Randomized encouragement
- **Question and intended use.** Estimate the target defined below from the observed table. This migrates an existing registry design as a teaching and evaluation candidate; the scenario-to-record mapping preserves the original submissions.
- **Behavior under test.** Compare an instrumental forest or local conditional-Wald estimator with a linear IV interaction model at $`x^*`$. This tests nonlinear effect recovery and endogenous compliance.

## Study design and data source

- **Motivation and references.** [Athey, S., Tibshirani, J. and Wager, S. (2019). Generalized random forests. The Annals of Statistics 47(2), 1148–1178. DOI: 10.1214/18-AOS1709.](https://arxiv.org/abs/1610.01271v4) Source locator recorded in the archive: arXiv v4 (2018-04-05), Appendix C.2, PDF pp.45–47, equation (49) and Table 2. Main paper §7 supplies local IV interpretation.
- **Source versus adaptation.** Preserve Appendix C.2 equation (49), $`p=10`$ and all 16 k/omega/c/function scenarios; omit $`p=20`$ and Appendix C.3 settings. The fixed $`x^*`$ scalar query and new NumPy RNG are explicit archive adaptations; source W is named A. The shared latent cause is renamed from source epsilon for a DAG that displays its two children. The present migration checks the archived specification and implementation; prior source-audit statements remain archive evidence, not a new claim to have replicated the paper's experiments or independently verified every publication version.
- **Population and sampling.** Independent individuals; one row per person. Unless explicitly stated below, all draws are independent across rows. Proposed evaluation uses $`n=1000`$ and the reproduction smoke check uses n=128. These are evaluation/interface choices, not newly attributed source settings.

## DAG and identification

- **Variables and causal structure.** X is the observed ten-dimensional baseline vector (X1–X10), Z the binary instrument, A the binary treatment and Y the continuous outcome. Q is latent compliance; X_latent is the shared standard-Normal outcome/compliance cause (source epsilon).
- **DAG edges.** `X -> Y, X_latent -> Q, X_latent -> Y, Q -> A, Z -> A, A -> Y`
- **Assumptions.** Random Z is independent of X and latent causes; consistency, exclusion and no interference hold. $`A(z)=zQ`$ enforces monotonicity and first stage 1/2. The individual effect depends only on X, so conditional LATE equals CATE here. X_latent -> Q is absent when $`\omega=0`$; the graph is the union across scenarios. X components not used by the selected mu/tau have no individual outcome edge.

```mermaid
flowchart LR
  A["A (treatment)"]
  Q["Q (latent compliance)"]
  X["X (observed covariates)"]
  X_latent["X_latent (unobserved common cause)"]
  Y["Y (outcome)"]
  Z["Z (instrument)"]
  X --> Y
  X_latent --> Q
  X_latent --> Y
  Q --> A
  Z --> A
  A --> Y
```

## Variables and data-generating process

- **Variables and observed input.** X is the observed ten-dimensional baseline vector (X1–X10), Z the binary instrument, A the binary treatment and Y the continuous outcome. Q is latent compliance; X_latent is the shared standard-Normal outcome/compliance cause (source epsilon). Methods receive only the observed columns, roles and target query. Latent quantities, potential outcomes and reference values are excluded from estimator inputs.
- **Draw order and scenarios.** Follow the equations in their displayed order. Every scenario below is retained; coefficients are fixed across replicated tables unless a draw level is explicitly given. Conditional Bernoulli draws use separate independent $`\mathrm{Uniform}(0,1)`$ innovations given their displayed parents; Normal laws use variance as their second argument.

### Structural equations

- **Structural parents.** `X -> Y, X_latent -> Q, X_latent -> Y, Q -> A, Z -> A, A -> Y`

```math
\begin{aligned}
X&\sim N_{10}(0,I_{10}),\quad X_{\rm latent}\sim N(0,1),\quad Z\sim\mathrm{Bernoulli}(1/3),\\
Q\mid X_{\rm latent}&\sim\mathrm{Bernoulli}(\mathrm{expit}(\omega X_{\rm latent})),\quad A=ZQ,\\
Y&=\mu(X)+(A-1/2)\tau(X)+X_{\rm latent},\qquad \mathrm{expit}(v)=(1+e^{-v})^{-1},\\
\tau_{\rm add}(x)&=\sum_{j=1}^k\max(0,x_j),\quad \mu_{\rm add}(x)=c[\max(0,x_5)+\max(0,x_6)],\\
\tau_{\rm nonadd}(x)&=\max(0,\sum_{j=1}^k x_j),\quad \mu_{\rm nonadd}(x)=c\max(0,x_5+x_6),\\
k&\in\{2,4\},\quad \omega\in\{0,1\},\quad c\in\{0,3\}.
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`i,n,j,p,I_{10}`$ | Row and coordinate indices, dimension and identity | $`i=1,\ldots,n`$, $`j=1,\ldots,10`$, $`p=10`$; $`I_{10}`$ identity covariance. |
| $`X,x,X_{\rm latent},Z`$ | Baseline, query, shared latent cause and encouragement | Mutually independent root draws given above; X1–X10 and Z observed. |
| $`Q,A,Y`$ | Compliance, treatment and outcome | Q binary and internal; $`A=ZQ`$; Y equation above. |
| $`k,\omega,c`$ | Fixed scenario controls | All 16 combinations of additive/nonadditive, $`k\in\{2,4\}`$, $`\omega\in\{0,1\}`$, $`c\in\{0,3\}`$; `effect_scale` fixed at 1. |
| $`\mu,\tau,\mathrm{expit}`$ | Nuisance, effect and logistic link | Explicit functions above; use both additive functions together or both nonadditive functions together. |
| $`x^*,\theta`$ | Fixed query and conditional effect | $`x^*=(1,-0.5,0.75,-0.25,0.4,-0.6,0,0,0,0)`$; $`\theta=\tau(x^*)`$. |
| $`Y(a),A(z)`$ | Intervention outcomes and uptake | Replace A by a in Y; $`A(z)=zQ`$. |



Each row fixes the response functions, signal dimension, compliance coefficient and nuisance scale in the sampling equations. The covariate query is shared by all 16 rows and is used only for scoring. Changes in the compliance coefficient and nuisance scale can change the generated data without changing the target at that query.

| Legacy record | Scenario | Response functions | $`k`$ | $`\omega`$ | $`c`$ | Reference value |
| --- | --- | --- | --- | --- | --- | --- |
| `iv-athey-tibshirani-wager-2019-compliance-v1` | `source_additive_k2_omega0_mu0` | Additive | 2 | 0 | 0 | 1.0 |
| `iv-athey-tibshirani-wager-2019-compliance-v1` | `source_additive_k2_omega0_mu3` | Additive | 2 | 0 | 3 | 1.0 |
| `iv-athey-tibshirani-wager-2019-compliance-v1` | `source_additive_k2_omega1_mu0` | Additive | 2 | 1 | 0 | 1.0 |
| `iv-athey-tibshirani-wager-2019-compliance-v1` | `source_additive_k2_omega1_mu3` | Additive | 2 | 1 | 3 | 1.0 |
| `iv-athey-tibshirani-wager-2019-compliance-v1` | `source_additive_k4_omega0_mu0` | Additive | 4 | 0 | 0 | 1.75 |
| `iv-athey-tibshirani-wager-2019-compliance-v1` | `source_additive_k4_omega0_mu3` | Additive | 4 | 0 | 3 | 1.75 |
| `iv-athey-tibshirani-wager-2019-compliance-v1` | `source_additive_k4_omega1_mu0` | Additive | 4 | 1 | 0 | 1.75 |
| `iv-athey-tibshirani-wager-2019-compliance-v1` | `source_additive_k4_omega1_mu3` | Additive | 4 | 1 | 3 | 1.75 |
| `iv-athey-tibshirani-wager-2019-compliance-v1` | `source_nonadditive_k2_omega0_mu0` | Nonadditive | 2 | 0 | 0 | 0.5 |
| `iv-athey-tibshirani-wager-2019-compliance-v1` | `source_nonadditive_k2_omega0_mu3` | Nonadditive | 2 | 0 | 3 | 0.5 |
| `iv-athey-tibshirani-wager-2019-compliance-v1` | `source_nonadditive_k2_omega1_mu0` | Nonadditive | 2 | 1 | 0 | 0.5 |
| `iv-athey-tibshirani-wager-2019-compliance-v1` | `source_nonadditive_k2_omega1_mu3` | Nonadditive | 2 | 1 | 3 | 0.5 |
| `iv-athey-tibshirani-wager-2019-compliance-v1` | `source_nonadditive_k4_omega0_mu0` | Nonadditive | 4 | 0 | 0 | 1.0 |
| `iv-athey-tibshirani-wager-2019-compliance-v1` | `source_nonadditive_k4_omega0_mu3` | Nonadditive | 4 | 0 | 3 | 1.0 |
| `iv-athey-tibshirani-wager-2019-compliance-v1` | `source_nonadditive_k4_omega1_mu0` | Nonadditive | 4 | 1 | 0 | 1.0 |
| `iv-athey-tibshirani-wager-2019-compliance-v1` | `source_nonadditive_k4_omega1_mu3` | Nonadditive | 4 | 1 | 3 | 1.0 |

## Data-generating process and estimand

- **Estimand.** Conditional LATE: $`\theta=E[Y(1)-Y(0)\mid A(1)\gt A(0),X=x^*]=\tau(x^*)`$. Equivalently the conditional Wald ratio at the specified query; equality to CATE is special to this effect model.
- **Truth check.** Normal symmetry gives $`E[Q\mid X]=1/2`$, so the reduced-form difference is $`\tau(X)/2`$ and first stage is 1/2. Additive $`k\in\{2,4\}`$ truth is 1/1.75; nonadditive $`k\in\{2,4\}`$ truth is 0.5/1, independently of omega and c. Exact algebraic values have no Monte Carlo error; floating-point rounding remains. Historical `report.json`/`verify.py` claims are not substituted for a fresh estimator evaluation.

## Benchmark comparison

- **Output and comparator.** Compare an instrumental forest or local conditional-Wald estimator with a linear IV interaction model at x*. This tests nonlinear effect recovery and endogenous compliance. Return one finite scalar estimate of the stated target and, optionally, a 95% interval. Use the same observed inputs and paired replicate tables for every method; do not select tuning parameters using the true target.
- **Scoring and replication.** Proposed, unexecuted plan: 1000 independently seeded tables per scenario at n=1000. Report bias, RMSE, finite-estimate counts and failure rates separately per scenario, with an equally weighted scenario summary only as a secondary result. For 95% intervals report coverage, mean length and Monte Carlo standard errors over valid intervals and the valid denominator. Missing/nonfinite outputs, exceptions and invalid intervals count as failures out of all attempted runs; never silently remove a scenario. This plan is an editorial addition and does not reproduce published Monte Carlo tables.

## Materials and access

- **Public materials.** [Legacy record `iv-athey-tibshirani-wager-2019-compliance-v1`](../../../../dgp-submissions/registry/drafts/iv-athey-tibshirani-wager-2019-compliance-v1.json) and [preserved generator](../../../../dgp-submissions/registry/generators/iv-athey-tibshirani-wager-2019-compliance-v1.py). The old records, entry points and archives are retained unchanged. This proposal restates the independently implemented probability laws and links the cited papers; it does not redistribute article PDFs or author programs. Source copyrights remain with their holders; archive inclusion is not a grant of a new license. Formal scientific acceptance and sharing review remain maintainer decisions.
- **Reproduction and protected materials.** Locate each record's original archive via `implementation.source_archive` and `provenance.submission_file` in its linked JSON. Extract its `generator.py`, `truth.py`, `config.json` and any local helper (such as `common.py`) into a separate credential-free directory. With Python and the package-declared NumPy/SciPy dependencies, load `config.json`, select one parameter object from `scenarios`, call `generate(config=params,n=128,seed=1729)` and `truth(config=params)`, and compare the observed schema and the calculation above. Repeat for every mapped scenario; do not pass the entire configuration to a single-scenario hook. Record dependency versions and archive hashes. Existing public example settings are reproducibility inputs; any future held-out seeds, tables and scoring references belong in the private review channel. No benchmark performance or coverage is claimed here.


**Migration reproduction check (2026-12-01).** All 16 archived scenario entries mapped to this proposal were rerun at n=128, seeds 1729 and 1730, using reviewed generator/truth code in separate temporary directories with a cleared environment and no credentials. Checks passed for observed-only schema, finite values, row counts, same-seed reproduction, different-seed change, unchanged configurations and agreement with the archived target values. Python 3.12.5, NumPy 2.5.5 and SciPy 1.18.1 were available; exact runtime versions and file hashes are retained in the migration evidence. No archived verify.py, author estimator or coverage experiment was executed. These checks are not independent-person scientific acceptance.
