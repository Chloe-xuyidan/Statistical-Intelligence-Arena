# Three-visit instrumental treatment histories under the pinned MSMM code

## Research question

- **Primary domain.** `iv`
- **Keywords.** Time-varying treatment; Marginal structural mean model; Sequential instruments
- **Question and intended use.** Estimate the target defined below from the observed table. This migrates an existing registry design as a teaching and evaluation candidate; the scenario-to-record mapping preserves the original submissions.
- **Behavior under test.** Compare longitudinal IV/MSMM estimation with sequential adjustment using the complete observed history; the latter is a useful comparator because this particular code law makes Ut recoverable. Ordinary cross-sectional IV ignoring time is a misspecified comparator.

## Study design and data source

- **Motivation and references.** [Michael H, Cui Y, Lorch SA, Tchetgen Tchetgen EJ (2024). Instrumental Variable Estimation of Marginal Structural Mean Models for Time-Varying Treatment. JASA 119(546):1240–1251. DOI:10.1080/01621459.2023.2183131.](https://github.com/haben-michael/iv-msmm/blob/b1e405f81400b13e58ea0bd3b0aa47728f681d8c/table/sim.R) Source locator: Pinned author MSMM simulation code; the complete three-visit parameterization is distinguished from the older preprint in the linked legacy audit.
- **Source versus adaptation.** Use the complete pinned author-code mechanism with $`\beta_1=\beta_2=\beta_3=1`$; do not combine it with older preprint equation 41 coefficients. Preserve wide longitudinal history and the registered final-time target. The archive Python sampler is new and does not execute author R/bootstrap code. The present migration checks the archived specification and implementation; prior source-audit statements remain archive evidence, not a new claim to have replicated the paper's experiments or independently verified every publication version.
- **Population and sampling.** Independent individuals; one row per person. Unless explicitly stated below, all draws are independent across rows. Proposed evaluation uses $`n=1000`$ and the reproduction smoke check uses n=128. These are evaluation/interface choices, not newly attributed source settings.

## DAG and identification

- **Variables and causal structure.** At visit $`t=1,2,3`$, Xt is source Lt (observed time-varying covariate), Zt observed instrument and At observed treatment; Y is final outcome. X_latent,t is source Ut. Although not exported directly, $`U_t=L_t-m_t`$ is recoverable from observed history; it is not irrecoverable hidden confounding. The graph uses the algebraically reduced outcome equation, eliminating cancelling Lt-mt terms.
- **DAG edges.** `X_latent1 -> X1, X_latent1 -> A1, X_latent1 -> Y, X1 -> Z1, X1 -> A1, Z1 -> A1, A1 -> Y, X_latent2 -> X2, X_latent2 -> A2, X_latent2 -> Y, X2 -> Z2, X2 -> A2, Z2 -> A2, A2 -> Y, A1 -> X2, X_latent3 -> X3, X_latent3 -> A3, X_latent3 -> Y, X3 -> Z3, X3 -> A3, Z3 -> A3, A3 -> Y, A2 -> X3`
- **Assumptions.** Consistency/no interference; sequential instrument exclusion and randomized innovations conditional on history; nonzero visit-specific delta. Current Zt does not interact with Ut in the first-stage contrast. The reduced SCM outcome has no direct Xt edge because $`X_t-m_t=U_t`$ identically; this simplification must also be used in the graph.

```mermaid
flowchart LR
  A1["A1 (visit treatment)"]
  A2["A2 (visit treatment)"]
  A3["A3 (visit treatment)"]
  X1["X1 (visit covariate)"]
  X2["X2 (visit covariate)"]
  X3["X3 (visit covariate)"]
  X_latent1["X_latent1 (unobserved common cause)"]
  X_latent2["X_latent2 (unobserved common cause)"]
  X_latent3["X_latent3 (unobserved common cause)"]
  Y["Y (outcome)"]
  Z1["Z1 (instrument)"]
  Z2["Z2 (instrument)"]
  Z3["Z3 (instrument)"]
  X_latent1 --> X1
  X_latent1 --> A1
  X_latent1 --> Y
  X1 --> Z1
  X1 --> A1
  Z1 --> A1
  A1 --> Y
  X_latent2 --> X2
  X_latent2 --> A2
  X_latent2 --> Y
  X2 --> Z2
  X2 --> A2
  Z2 --> A2
  A2 --> Y
  A1 --> X2
  X_latent3 --> X3
  X_latent3 --> A3
  X_latent3 --> Y
  X3 --> Z3
  X3 --> A3
  Z3 --> A3
  A3 --> Y
  A2 --> X3
```

## Variables and data-generating process

- **Variables and observed input.** At visit $`t=1,2,3`$, Xt is source Lt (observed time-varying covariate), Zt observed instrument and At observed treatment; Y is final outcome. X_latent,t is source Ut. Although not exported directly, $`U_t=L_t-m_t`$ is recoverable from observed history; it is not irrecoverable hidden confounding. The graph uses the algebraically reduced outcome equation, eliminating cancelling Lt-mt terms. Methods receive only the observed columns, roles and target query. Latent quantities, potential outcomes and reference values are excluded from estimator inputs.
- **Draw order and scenarios.** Follow the equations in their displayed order. Every scenario below is retained; coefficients are fixed across replicated tables unless a draw level is explicitly given. Conditional Bernoulli draws use separate independent $`\mathrm{Uniform}(0,1)`$ innovations given their displayed parents; Normal laws use variance as their second argument.

### Structural equations

- **Structural parents.** `X_latent1 -> X1, X_latent1 -> A1, X_latent1 -> Y, X1 -> Z1, X1 -> A1, Z1 -> A1, A1 -> Y, X_latent2 -> X2, X_latent2 -> A2, X_latent2 -> Y, X2 -> Z2, X2 -> A2, Z2 -> A2, A2 -> Y, A1 -> X2, X_latent3 -> X3, X_latent3 -> A3, X_latent3 -> Y, X3 -> Z3, X3 -> A3, Z3 -> A3, A3 -> Y, A2 -> X3`

```math
\begin{aligned}
X_{{\rm latent},t}&\overset{\rm iid}{\sim}N(0,1),\quad m_1=1,\quad m_t=A_{t-1}\;(t=2,3),\\
X_t&=m_t+X_{{\rm latent},t},\quad\delta_t=\Phi(0.96+0.46X_t),\\
Z_t\mid X_t&\sim\mathrm{Bernoulli}(\mathrm{expit}(0.53-0.10X_t)),\\
p_t&=\Phi(-0.16+0.11X_t+0.26X_{{\rm latent},t})(1-\delta_t)+Z_t\delta_t,\quad A_t\mid X_t,X_{{\rm latent},t},Z_t\sim\mathrm{Bernoulli}(p_t),\\
Y&=\frac1{\sqrt3}\sum_{t=1}^3X_{{\rm latent},t}+\frac1{\sqrt3}\sum_{t=1}^3(X_t-m_t)+\sum_{t=1}^3A_t+\epsilon_Y\\
&=\frac2{\sqrt3}\sum_{t=1}^3X_{{\rm latent},t}+\sum_{t=1}^3A_t+\epsilon_Y,\quad \epsilon_Y\sim N(0,1).
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`i,n,t,T`$ | Individuals, sample size and visit indices | $`i=1,\ldots,n`$; $`t=1`$,2,3; $`T=3`$ fixed. |
| $`X_{{\rm latent},t},X_t,m_t`$ | Shared innovation, covariate and history term | Source Ut,Lt,mt; unit independent Normal innovations; $`X_t=m_t+U_t`$ makes Ut recoverable. |
| $`Z_t,A_t`$ | Instruments and exposures | Binary, generated sequentially; observed Z1–Z3,A1–A3. |
| $`\delta_t,p_t,\Phi,\mathrm{expit}`$ | First-stage gap, propensity and link functions | Formulas above; Phi standard Normal CDF; $`\mathrm{expit}(v)=1/(1+e^{-v})`$. |
| $`\epsilon_Y,Y,\beta_t`$ | Outcome disturbance, final outcome and coefficients | Independent $`\epsilon_Y\sim N(0,1)`$; all $`\beta_t=1`$; source parameters $`\alpha=(0.96,0.46)`$, $`\nu=(-0.16,0.11,0.26)`$, $`\gamma=(0.53,-0.10)`$. |
| $`Y(\bar a),\bar a,\theta`$ | Regime potential outcome and final-visit contrast | $`\bar a=(a_1,a_2,a_3)`$; set the three treatment equations to a; theta contrasts final $`a_3=1`$ versus 0 keeping a1,a2 fixed. |



The following table preserves all original scenario identifiers and their submitted reference values; the truth calculation below explains their interpretation.

| Legacy record | Scenario | Reference value |
| --- | --- | --- |
| `iv-michael-2024-author-msmm-v1` | `author_T3` | 1.0 |

## Data-generating process and estimand

- **Estimand.** Final-visit marginal structural mean effect: $`\theta=E[Y(a_1,a_2,1)-Y(a_1,a_2,0)]=\beta_3=1`$. This is a final-time unit effect rather than an unspecified sum of all visit effects.
- **Truth check.** Under a fixed intervention regime, $`X_t-m_t`$ remains Ut. Both innovation sums are unchanged; changing only A3 adds one. Recover Ut from observed Lt and previous A to verify the cancellation and avoid misclassifying the latent status. Exact algebraic values have no Monte Carlo error; floating-point rounding remains. Historical `report.json`/`verify.py` claims are not substituted for a fresh estimator evaluation.

## Benchmark comparison

- **Output and comparator.** Compare longitudinal IV/MSMM estimation with sequential adjustment using the complete observed history; the latter is a useful comparator because this particular code law makes Ut recoverable. Ordinary cross-sectional IV ignoring time is a misspecified comparator. Return one finite scalar estimate of the stated target and, optionally, a 95% interval. Use the same observed inputs and paired replicate tables for every method; do not select tuning parameters using the true target.
- **Scoring and replication.** Proposed, unexecuted plan: 1000 independently seeded tables per scenario at n=1000. Report bias, RMSE, finite-estimate counts and failure rates separately per scenario, with an equally weighted scenario summary only as a secondary result. For 95% intervals report coverage, mean length and Monte Carlo standard errors over valid intervals and the valid denominator. Missing/nonfinite outputs, exceptions and invalid intervals count as failures out of all attempted runs; never silently remove a scenario. This plan is an editorial addition and does not reproduce published Monte Carlo tables.

## Materials and access

- **Public materials.** [Legacy record `iv-michael-2024-author-msmm-v1`](../../../../dgp-submissions/registry/drafts/iv-michael-2024-author-msmm-v1.json) and [preserved generator](../../../../dgp-submissions/registry/generators/iv-michael-2024-author-msmm-v1.py). The old records, entry points and archives are retained unchanged. This proposal restates the independently implemented probability laws and links the cited papers; it does not redistribute article PDFs or author programs. Source copyrights remain with their holders; archive inclusion is not a grant of a new license. Formal scientific acceptance and sharing review remain maintainer decisions.
- **Reproduction and protected materials.** Locate each record's original archive via `implementation.source_archive` and `provenance.submission_file` in its linked JSON. Extract its `generator.py`, `truth.py`, `config.json` and any local helper (such as `common.py`) into a separate credential-free directory. With Python and the package-declared NumPy/SciPy dependencies, load `config.json`, select one parameter object from `scenarios`, call `generate(config=params,n=128,seed=1729)` and `truth(config=params)`, and compare the observed schema and the calculation above. Repeat for every mapped scenario; do not pass the entire configuration to a single-scenario hook. Record dependency versions and archive hashes. Existing public example settings are reproducibility inputs; any future held-out seeds, tables and scoring references belong in the private review channel. No benchmark performance or coverage is claimed here.


**Migration reproduction check (2026-12-01).** All 1 archived scenario entries mapped to this proposal were rerun at n=128, seeds 1729 and 1730, using reviewed generator/truth code in separate temporary directories with a cleared environment and no credentials. Checks passed for observed-only schema, finite values, row counts, same-seed reproduction, different-seed change, unchanged configurations and agreement with the archived target values. Python 3.12.5, NumPy 2.5.5 and SciPy 1.18.1 were available; exact runtime versions and file hashes are retained in the migration evidence. No archived verify.py, author estimator or coverage experiment was executed. These checks are not independent-person scientific acceptance.
