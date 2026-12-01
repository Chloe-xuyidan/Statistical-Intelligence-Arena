# Linear endogenous treatment with partially invalid instruments: Kang and Guo parameter settings

## Research question

- **Primary domain.** `iv`
- **Keywords.** Invalid instruments; Majority validity; Linear IV; Pleiotropy
- **Question and intended use.** Estimate the target defined below from the observed table. This migrates an existing registry design as a teaching and evaluation candidate; the scenario-to-record mapping preserves the original submissions.
- **Behavior under test.** Compare sisVIVE or a plurality/majority-valid IV estimator with all-instrument 2SLS. The latter intentionally uses invalid instruments. Do not supply validity labels to only one method.

## Study design and data source

- **Motivation and references.** [Kang, H., Zhang, A., Cai, T. T. and Small, D. S. (2016). Instrumental Variables Estimation With Some Invalid Instruments and its Application to Mendelian Randomization. JASA 111(513), 132–144. DOI: 10.1080/01621459.2014.994705.](https://arxiv.org/abs/1401.5755v3) Source locator: Kang: arXiv:1401.5755v3 Section 4, and sisVIVE README example. Guo: example.R, commit 02d8c3983525182111efbb559dd505c9d168e351, lines 9–25; arXiv:1603.05224v3 Section 2.1 equations (1)–(3) and Section 5.1/5.2.
- **Source versus adaptation.** Consolidate two related linear parameter settings without calling them identical distributions. Kang uses the pinned sisVIVE README example (ten instruments, first three invalid, $`\rho=0.8`$), rather than the paper concentration-calibrated $`n=2000`$ grid. Guo uses its pinned low-dimensional author example rather than Table 1. Preserve both intercept/direct-effect settings and separate implementations; new Python samplers do not reproduce R seeds. The present migration checks the archived specification and implementation; prior source-audit statements remain archive evidence, not a new claim to have replicated the paper's experiments or independently verified every publication version.
- **Population and sampling.** Independent individuals; one row per person. Unless explicitly stated below, all draws are independent across rows. Proposed evaluation uses $`n=1000`$ and the reproduction smoke check uses n=128. These are evaluation/interface choices, not newly attributed source settings.

## DAG and identification

- **Variables and causal structure.** Z denotes the ten observed candidate instruments Z1–Z10; A is source column D and Y is observed. X_latent is the standard-Normal shared error component (Kang xi; Guo e). Only Z1–Z3 have direct outcome edges; the vector arrow Z -> Y represents that subset.
- **DAG edges.** `Z -> A, Z -> Y, X_latent -> A, X_latent -> Y, A -> Y`
- **Assumptions.** Independent iid Gaussian candidate instruments and structural errors; linear constant causal slope; consistency and no interference. Z4–Z10 are relevant valid instruments and Z1–Z3 violate exclusion. Seven of ten are valid, so majority-valid identification is available. All-instrument validity is false.

```mermaid
flowchart LR
  A["A (treatment)"]
  X_latent["X_latent (unobserved common cause)"]
  Y["Y (outcome)"]
  Z["Z (instrument)"]
  Z --> A
  Z --> Y
  X_latent --> A
  X_latent --> Y
  A --> Y
```

## Variables and data-generating process

- **Variables and observed input.** Z denotes the ten observed candidate instruments Z1–Z10; A is source column D and Y is observed. X_latent is the standard-Normal shared error component (Kang xi; Guo e). Only Z1–Z3 have direct outcome edges; the vector arrow Z -> Y represents that subset. Methods receive only the observed columns, roles and target query. Latent quantities, potential outcomes and reference values are excluded from estimator inputs.
- **Draw order and scenarios.** Follow the equations in their displayed order. Every scenario below is retained; coefficients are fixed across replicated tables unless a draw level is explicitly given. Conditional Bernoulli draws use separate independent $`\mathrm{Uniform}(0,1)`$ innovations given their displayed parents; Normal laws use variance as their second argument.

### Structural equations

- **Structural parents.** `Z -> A, Z -> Y, X_latent -> A, X_latent -> Y, A -> Y`

```math
\begin{aligned}
Z_j,X_{\rm latent},\epsilon_Y&\overset{\rm independent}{\sim}N(0,1),\quad j=1,\ldots,10,\\
A&=b_A+\sum_{j=1}^{10}Z_j+X_{\rm latent},\\
Y&=b_Y+\beta A+\pi\sum_{j=1}^3 Z_j+0.8X_{\rm latent}+0.6\epsilon_Y,\quad \beta=1,\\
(b_A,b_Y,\pi)_{\rm Kang}&=(1,1,1),\qquad(b_A,b_Y,\pi)_{\rm Guo}=(0.5,-0.5,3).
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`i,n,j`$ | Individuals and instrument index | $`i=1,\ldots,n`$ and $`j=1,\ldots,10`$. |
| $`Z_j,A,Y`$ | Observed instruments, exposure and outcome | Continuous; source A column is D; $`\gamma_j=1`$ in both settings. |
| $`X_{\rm latent},\epsilon_Y`$ | Independent unit Gaussian roots | Outcome residual is $`0.8X_{\mathrm{latent}}+0.6\epsilon_Y`$; treatment/outcome residual variances 1 and correlation .8. |
| $`b_A,b_Y,\pi`$ | Fixed intercepts and invalid direct effects | Kang (1,1,1); Guo (.5,-.5,3); direct coefficient zero for Z4–Z10. |
| $`\beta,Y(a),\theta`$ | Structural slope, intervention outcome and target | $`\beta=1`$; substitute a for A; $`\theta=E[Y(a+1)-Y(a)]=1`$. |



The following table preserves all original scenario identifiers and their submitted reference values; the truth calculation below explains their interpretation.

| Legacy record | Scenario | $`b_A`$ | $`b_Y`$ | Direct coefficient for Z1–Z3 | Reference value |
| --- | --- | --- | --- | --- | --- |
| `iv-kang-2016-invalid-linear-v1` | `author_readme_fixed` | 1.0 | 1.0 | 1 | 1.0 |
| `iv-guo-2018-author-linear-v1` | `author_lowdim` | 0.5 | -0.5 | 3.0 | 1.0 |

## Data-generating process and estimand

- **Estimand.** Population structural unit-change effect: $`\theta=E[Y(a+1)-Y(a)]=\beta=1`$ for every real a under natural Z and error distributions.
- **Truth check.** Intervention cancellation gives 1 in both scenarios. For valid Z4–Z10, $`\mathrm{Cov}(Z_j,Y)/\mathrm{Cov}(Z_j,A)=1`$; for invalid Z1–Z3 the ratios are 2 in Kang and 4 in Guo. Check both intercepts as well as covariances. Exact algebraic values have no Monte Carlo error; floating-point rounding remains. Historical `report.json`/`verify.py` claims are not substituted for a fresh estimator evaluation.

## Benchmark comparison

- **Output and comparator.** Compare sisVIVE or a plurality/majority-valid IV estimator with all-instrument 2SLS. The latter intentionally uses invalid instruments. Do not supply validity labels to only one method. Return one finite scalar estimate of the stated target and, optionally, a 95% interval. Use the same observed inputs and paired replicate tables for every method; do not select tuning parameters using the true target.
- **Scoring and replication.** Proposed, unexecuted plan: 1000 independently seeded tables per scenario at n=1000. Report bias, RMSE, finite-estimate counts and failure rates separately per scenario, with an equally weighted scenario summary only as a secondary result. For 95% intervals report coverage, mean length and Monte Carlo standard errors over valid intervals and the valid denominator. Missing/nonfinite outputs, exceptions and invalid intervals count as failures out of all attempted runs; never silently remove a scenario. This plan is an editorial addition and does not reproduce published Monte Carlo tables.

## Materials and access

- **Public materials.** [Legacy record `iv-kang-2016-invalid-linear-v1`](../../../../dgp-submissions/registry/drafts/iv-kang-2016-invalid-linear-v1.json) and [preserved generator](../../../../dgp-submissions/registry/generators/iv-kang-2016-invalid-linear-v1.py). [Legacy record `iv-guo-2018-author-linear-v1`](../../../../dgp-submissions/registry/drafts/iv-guo-2018-author-linear-v1.json) and [preserved generator](../../../../dgp-submissions/registry/generators/iv-guo-2018-author-linear-v1.py). The old records, entry points and archives are retained unchanged. This proposal restates the independently implemented probability laws and links the cited papers; it does not redistribute article PDFs or author programs. Source copyrights remain with their holders; archive inclusion is not a grant of a new license. Formal scientific acceptance and sharing review remain maintainer decisions.
- **Reproduction and protected materials.** Locate each record's original archive via `implementation.source_archive` and `provenance.submission_file` in its linked JSON. Extract its `generator.py`, `truth.py`, `config.json` and any local helper (such as `common.py`) into a separate credential-free directory. With Python and the package-declared NumPy/SciPy dependencies, load `config.json`, select one parameter object from `scenarios`, call `generate(config=params,n=128,seed=1729)` and `truth(config=params)`, and compare the observed schema and the calculation above. Repeat for every mapped scenario; do not pass the entire configuration to a single-scenario hook. Record dependency versions and archive hashes. Existing public example settings are reproducibility inputs; any future held-out seeds, tables and scoring references belong in the private review channel. No benchmark performance or coverage is claimed here.


**Migration reproduction check (2026-12-01).** All 2 archived scenario entries mapped to this proposal were rerun at n=128, seeds 1729 and 1730, using reviewed generator/truth code in separate temporary directories with a cleared environment and no credentials. Checks passed for observed-only schema, finite values, row counts, same-seed reproduction, different-seed change, unchanged configurations and agreement with the archived target values. Python 3.12.5, NumPy 2.5.5 and SciPy 1.18.1 were available; exact runtime versions and file hashes are retained in the migration evidence. No archived verify.py, author estimator or coverage experiment was executed. These checks are not independent-person scientific acceptance.
