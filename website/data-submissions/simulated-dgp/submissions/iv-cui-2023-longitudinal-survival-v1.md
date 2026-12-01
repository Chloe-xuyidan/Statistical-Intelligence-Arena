# Two-visit IV survival model with masked follow-up histories

## Research question

- **Primary domain.** `iv`
- **Keywords.** Time-varying treatment; Survival; Marginal structural Cox model; Censored histories
- **Question and intended use.** Estimate the target defined below from the observed table. This migrates an existing registry design as a teaching and evaluation candidate; the scenario-to-record mapping preserves the original submissions.
- **Behavior under test.** Compare a longitudinal IV marginal structural Cox estimating-equation method with a conventional time-varying Cox comparator using the same observed at-risk histories. Methods must use R1 and event indicators and cannot access latent T00 or unmasked future histories.

## Study design and data source

- **Motivation and references.** [Cui, Y., Michael, H., Tanser, F. and Tchetgen Tchetgen, E. (2023). Instrumental variable estimation of the marginal structural Cox model for time-varying treatments. Biometrika 110(1),101-118. DOI:10.1093/biomet/asab062. Advance publication 2021.](https://doi.org/10.1093/biomet/asab062) Source locator recorded in the archive: Actual read: published full-text PMC9919489 HTML, Sections2-4; Section4.2 eq(8) [image Equation24.gif], unnumbered integral [image Equation25.gif], factorization [Equation26.gif]; Section4.3 ordered simulation list [ImEquation185-209.gif]. These GIF names are asset identifiers, NOT paper equation numbers. Source equations visually checked from the original assets.
- **Source versus adaptation.** Preserve main-text psi=-1 and null settings with the exact piecewise accelerated-time inverse. The archived interface expands one subject into a wide row, masks visit 1 after event/censoring before 1 and supplies R1; zero fill is not a true measured zero. New NumPy RNG and caller-selected n replace original n=2000,4000,8000. No author code or supplementary sensitivity settings are claimed reproduced. The present migration checks the archived specification and implementation; prior source-audit statements remain archive evidence, not a new claim to have replicated the paper's experiments or independently verified every publication version.
- **Population and sampling.** Independent individuals; one row per person. Unless explicitly stated below, all draws are independent across rows. Proposed evaluation uses $`n=1000`$ and the reproduction smoke check uses n=128. These are evaluation/interface choices, not newly attributed source settings.

## DAG and identification

- **Variables and causal structure.** X0/X1 are source L0/L1, X_latent0/X_latent1 are U0/U1, and X_latentT is latent baseline failure time T00. Z0/Z1 instruments and A0/A1 treatments precede the corresponding interval. T is latent event time and C independent censoring. $`Y=(\text{observed time},\text{event})`$ is the observed pair (graph Y represents the pair, not only its first component); R1 indicates observed follow-up through visit 1, $`O_1=(\text{masked }L_1,Z_1,A_1)`$.
- **DAG edges.** `X_latentT -> X0, X_latentT -> X_latent0, X_latentT -> X1, X_latentT -> X_latent1, X_latentT -> T, X0 -> Z0, X0 -> A0, X_latent0 -> A0, Z0 -> A0, X0 -> X1, X_latent0 -> X1, A0 -> X1, X0 -> X_latent1, X_latent0 -> X_latent1, A0 -> X_latent1, X1 -> Z1, A0 -> Z1, Z0 -> Z1, X1 -> A1, X_latent1 -> A1, Z1 -> A1, A0 -> T, A1 -> T, T -> Y, C -> Y, Y -> R1, R1 -> O1, X1 -> O1, Z1 -> O1, A1 -> O1`
- **Assumptions.** Consistency and fixed-regime interpretation; sequential exclusion and conditional instrument innovation independence; instrument-treatment contrast Delta does not depend on current latent U. Independent censoring and positive at-risk observation probability support survival identification. The DAG is the full latent pre-mask generative order; null psi removes A0/A1 -> T. It includes shared T00 rather than incorrectly treating U0/U1 as independent roots.

```mermaid
flowchart LR
  A0["A0 (baseline treatment)"]
  A1["A1 (visit treatment)"]
  C["C (censoring time)"]
  O1["O1 (masked visit history)"]
  R1["R1 (visit observation mask)"]
  T["T (latent event time)"]
  X0["X0 (baseline covariate)"]
  X1["X1 (visit covariate)"]
  X_latent0["X_latent0 (unobserved common cause)"]
  X_latent1["X_latent1 (unobserved common cause)"]
  X_latentT["X_latentT (unobserved common cause)"]
  Y["Y (outcome)"]
  Z0["Z0 (candidate instrument)"]
  Z1["Z1 (instrument)"]
  X_latentT --> X0
  X_latentT --> X_latent0
  X_latentT --> X1
  X_latentT --> X_latent1
  X_latentT --> T
  X0 --> Z0
  X0 --> A0
  X_latent0 --> A0
  Z0 --> A0
  X0 --> X1
  X_latent0 --> X1
  A0 --> X1
  X0 --> X_latent1
  X_latent0 --> X_latent1
  A0 --> X_latent1
  X1 --> Z1
  A0 --> Z1
  Z0 --> Z1
  X1 --> A1
  X_latent1 --> A1
  Z1 --> A1
  A0 --> T
  A1 --> T
  T --> Y
  C --> Y
  Y --> R1
  R1 --> O1
  X1 --> O1
  Z1 --> O1
  A1 --> O1
```

## Variables and data-generating process

- **Variables and observed input.** X0/X1 are source L0/L1, X_latent0/X_latent1 are U0/U1, and X_latentT is latent baseline failure time T00. Z0/Z1 instruments and A0/A1 treatments precede the corresponding interval. T is latent event time and C independent censoring. $`Y=(\text{observed time},\text{event})`$ is the observed pair (graph Y represents the pair, not only its first component); R1 indicates observed follow-up through visit 1, $`O_1=(\text{masked }L_1,Z_1,A_1)`$. Methods receive only the observed columns, roles and target query. Latent quantities, potential outcomes and reference values are excluded from estimator inputs.
- **Draw order and scenarios.** Follow the equations in their displayed order. Every scenario below is retained; coefficients are fixed across replicated tables unless a draw level is explicitly given. Conditional Bernoulli draws use separate independent $`\mathrm{Uniform}(0,1)`$ innovations given their displayed parents; Normal laws use variance as their second argument.

### Structural equations

- **Structural parents.** `X_latentT -> X0, X_latentT -> X_latent0, X_latentT -> X1, X_latentT -> X_latent1, X_latentT -> T, X0 -> Z0, X0 -> A0, X_latent0 -> A0, Z0 -> A0, X0 -> X1, X_latent0 -> X1, A0 -> X1, X0 -> X_latent1, X_latent0 -> X_latent1, A0 -> X_latent1, X1 -> Z1, A0 -> Z1, Z0 -> Z1, X1 -> A1, X_latent1 -> A1, Z1 -> A1, A0 -> T, A1 -> T, T -> Y, C -> Y, Y -> R1, R1 -> O1, X1 -> O1, Z1 -> O1, A1 -> O1`

```math
\begin{aligned}
X_{\rm latentT}&\sim\mathrm{Exponential}(1),\quad \epsilon_1,\ldots,\epsilon_4\overset{\rm iid}{\sim}N(0,0.25),\\
X_0&=1.5X_{\rm latentT}+\epsilon_1,\quad X_{\rm latent0}=1.5X_{\rm latentT}+\epsilon_2,\\
Z_0\mid X_0&\sim\mathrm{Bernoulli}(\Phi(-0.5+0.2X_0)),\quad\Delta_0=\Phi(0.2X_0),\\
A_0\mid X_0,X_{\rm latent0},Z_0&\sim\mathrm{Bernoulli}(\Phi(0.2X_0-0.8X_{\rm latent0})(1-\Delta_0)+Z_0\Delta_0),\\
X_1&=X_0-X_{\rm latent0}+1.5A_0+X_{\rm latentT}+\epsilon_3,\\
X_{\rm latent1}&=0.5X_0-X_{\rm latent0}+A_0+X_{\rm latentT}+\epsilon_4,\\
Z_1\mid X_1,A_0,Z_0&\sim\mathrm{Bernoulli}(\Phi(-1+0.2X_1+0.2A_0+0.2Z_0)),\quad \Delta_1=\Phi(0.2X_1),\\
A_1\mid X_1,X_{\rm latent1},Z_1&\sim\mathrm{Bernoulli}(\Phi(0.2X_1-0.8X_{\rm latent1})(1-\Delta_1)+Z_1\Delta_1),\\
q_t&=\exp(\psi A_t),\quad\psi\in\{-1,0\},\\
T&=\begin{cases}X_{\rm latentT}/q_0&X_{\rm latentT}\leq q_0,\\1+(X_{\rm latentT}-q_0)/q_1&X_{\rm latentT}>q_0,\end{cases}\\
\widetilde C&\sim U(0,4),\quad C=\min(\widetilde C,2),\quad Y=(Y_{\rm time},E)=(\min(T,C),1\{T\leq C\}),\\
R_1&=1\{Y_{\rm time}\geq1\},\quad O_1=(R_1X_1,R_1Z_1,R_1A_1).
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`i,n,t`$ | Independent subjects and visits | $`i=1,\ldots,n`$; visits $`t=0`$,1; switch at time 1, administrative end 2. |
| $`X_{\rm latentT},X_{\rm latent0},X_{\rm latent1}`$ | Baseline failure and unobserved confounders | Source T00,U0,U1; equations above; not exported. |
| $`\epsilon_1,\ldots,\epsilon_4,\widetilde C`$ | Independent unit roots | Independent of T00 and all binary-draw innovations; laws above. |
| $`X_0,X_1,Z_0,Z_1,A_0,A_1`$ | Covariates, instruments and treatments | X maps to L; baseline observed, visit 1 only through mask O1. |
| $`\Phi,\Delta_t,q_t,\psi`$ | CDF, first-stage contrast, acceleration and effect | Phi standard Normal CDF; $`\Delta_t=\Phi(0.2X_t)`$; $`\psi\in\{-1,0\}`$. |
| $`T,C,Y_{\rm time},E,R_1,O_1`$ | Event, censoring, observed outcome and history | Export L0,Z0,A0,R1,L1,Z1,A1,Y,event, with visit-1 columns zero-filled when $`R_1=0`$. |
| $`a(s),T^a,\lambda_{T^a}(s)`$ | Fixed treatment regime, failure and hazard | $`a(s)=a_0\ \text{for }s\le 1\text{ and }a_1\text{ for }s\gt 1`$; baseline hazard 1; $`\lambda_{T^a}(s)=\exp\{\psi a(s)\}`$. |



The two settings differ only in the treatment coefficient of the failure hazard. The baseline hazard, visit and censoring laws are shared. The coefficient also gives the target log hazard ratio.

| Legacy record | Scenario | Hazard coefficient $`\psi`$ | Reference value |
| --- | --- | --- | --- |
| `iv-cui-2023-longitudinal-survival-v1` | `source_effect_minus1` | -1.0 | -1.0 |
| `iv-cui-2023-longitudinal-survival-v1` | `source_null` | 0.0 | 0.0 |

## Data-generating process and estimand

- **Estimand.** Marginal structural Cox log hazard ratio: $`\theta=\psi=\log\{\lambda_{T^{a=1}}(s)/\lambda_{T^{a=0}}(s)\}`$ at common time away from the visit switch, under fixed intervention histories. The two scenarios have $`\psi\in\{-1,0\}`$; this is not a survival-probability difference or LATE.
- **Truth check.** The exact inverse satisfies $`T00=\int_0^T\exp\{\psi a(s)\}ds`$. Under a fixed regime exponential T00 implies survival $`\exp\!\left(-\int_0^s\exp\{\psi a(u)\}\,du\right)`$ and hazard $`\exp\{\psi a(s)\}`$; hence log ratio psi. Verify both branches at the switch and censor/masking separately. Exact algebraic values have no Monte Carlo error; floating-point rounding remains. Historical `report.json`/`verify.py` claims are not substituted for a fresh estimator evaluation.

## Benchmark comparison

- **Output and comparator.** Compare a longitudinal IV marginal structural Cox estimating-equation method with a conventional time-varying Cox comparator using the same observed at-risk histories. Methods must use R1 and event indicators and cannot access latent T00 or unmasked future histories. Return one finite scalar estimate of the stated target and, optionally, a 95% interval. Use the same observed inputs and paired replicate tables for every method; do not select tuning parameters using the true target.
- **Scoring and replication.** Proposed, unexecuted plan: 1000 independently seeded tables per scenario at n=1000. Report bias, RMSE, finite-estimate counts and failure rates separately per scenario, with an equally weighted scenario summary only as a secondary result. For 95% intervals report coverage, mean length and Monte Carlo standard errors over valid intervals and the valid denominator. Missing/nonfinite outputs, exceptions and invalid intervals count as failures out of all attempted runs; never silently remove a scenario. This plan is an editorial addition and does not reproduce published Monte Carlo tables.

## Materials and access

- **Public materials.** [Legacy record `iv-cui-2023-longitudinal-survival-v1`](../../../../dgp-submissions/registry/drafts/iv-cui-2023-longitudinal-survival-v1.json) and [preserved generator](../../../../dgp-submissions/registry/generators/iv-cui-2023-longitudinal-survival-v1.py). The old records, entry points and archives are retained unchanged. This proposal restates the independently implemented probability laws and links the cited papers; it does not redistribute article PDFs or author programs. Source copyrights remain with their holders; archive inclusion is not a grant of a new license. Formal scientific acceptance and sharing review remain maintainer decisions.
- **Reproduction and protected materials.** Locate each record's original archive via `implementation.source_archive` and `provenance.submission_file` in its linked JSON. Extract its `generator.py`, `truth.py`, `config.json` and any local helper (such as `common.py`) into a separate credential-free directory. With Python and the package-declared NumPy/SciPy dependencies, load `config.json`, select one parameter object from `scenarios`, call `generate(config=params,n=128,seed=1729)` and `truth(config=params)`, and compare the observed schema and the calculation above. Repeat for every mapped scenario; do not pass the entire configuration to a single-scenario hook. Record dependency versions and archive hashes. Existing public example settings are reproducibility inputs; any future held-out seeds, tables and scoring references belong in the private review channel. No benchmark performance or coverage is claimed here.


**Migration reproduction check (2026-12-01).** All 2 archived scenario entries mapped to this proposal were rerun at n=128, seeds 1729 and 1730, using reviewed generator/truth code in separate temporary directories with a cleared environment and no credentials. Checks passed for observed-only schema, finite values, row counts, same-seed reproduction, different-seed change, unchanged configurations and agreement with the archived target values. Python 3.12.5, NumPy 2.5.5 and SciPy 1.18.1 were available; exact runtime versions and file hashes are retained in the migration evidence. No archived verify.py, author estimator or coverage experiment was executed. These checks are not independent-person scientific acceptance.
