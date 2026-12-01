# Correlated candidate instruments under the pinned WIT author-code law

## Research question

- **Primary domain.** `iv`
- **Keywords.** Many weak instruments; Invalid instruments; Plurality validity; Correlated instruments
- **Question and intended use.** Estimate the target defined below from the observed table. This migrates an existing registry design as a teaching and evaluation candidate; the scenario-to-record mapping preserves the original submissions.
- **Behavior under test.** Compare WIT or a plurality-valid estimator with all-instrument 2SLS; this stresses invalid instruments, correlated Z and first-stage strength.

## Study design and data source

- **Motivation and references.** [Lin, Y., Windmeijer, F., Song, X., and Fan, Q. (2024). On the instrumental variable estimation with many weak and invalid instruments. JRSS-B 86(4), 1068-1088. DOI: 10.1093/jrsssb/qkae025.](https://github.com/QoifoQ/WIT/blob/b0d078533650f0d0766b8c73aaaa99ddc97fe8a2/Numerical%20Demonstrations/Simulation.R) Source locator recorded in the archive: Commit b0d078533650f0d0766b8c73aaaa99ddc97fe8a2; blob 179178ad1f19ac946bc470e61b6e17e7bec63b59; Simulation.R one-based lines 40-49 and 101-136. Paper Section 2.1 Eq.(1), Section 4. Handoff PDF p.17/journal p.1084; typesetting unresolved.
- **Source versus adaptation.** The pinned code defines covariance $`0.8\cdot0.3^\ell`$ at lag $`\ell`$ and both error variances 1, correlation .6. Publication covariance typesetting remains unresolved and publication text describes outcome-error SD .5; retain this explicitly named code variant rather than silently reconciling the conflict. Active script Case 2 (.15) and commented Case 1 (.4) are both retained despite README labeling. Python Cholesky sampling is distributional reconstruction, not R/MASS seed matching. The present migration checks the archived specification and implementation; prior source-audit statements remain archive evidence, not a new claim to have replicated the paper's experiments or independently verified every publication version.
- **Population and sampling.** Independent individuals; one row per person. Unless explicitly stated below, all draws are independent across rows. Proposed evaluation uses $`n=1000`$ and the reproduction smoke check uses n=128. These are evaluation/interface choices, not newly attributed source settings.

## DAG and identification

- **Variables and causal structure.** Z is the observed 21-vector (Z1–Z21), A denotes source D, and Y is the outcome. X_latent is a common Gaussian error component. Z has jointly distributed coordinates, not 21 mutually independent instruments. The vector outcome arrow is restricted to Z10–Z21.
- **DAG edges.** `Z -> A, Z -> Y, X_latent -> A, X_latent -> Y, A -> Y`
- **Assumptions.** Linear constant structural effect, iid rows and instrument independence from structural errors. Nine coordinates have zero structural direct effect; twelve violate exclusion. Use joint reduced-form coefficients: raw single-Z Wald ratios need not isolate validity under correlated Z. The valid ratio cluster has size 9 and each invalid cluster size 6, so plurality rather than majority is the relevant design property.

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

- **Variables and observed input.** Z is the observed 21-vector (Z1–Z21), A denotes source D, and Y is the outcome. X_latent is a common Gaussian error component. Z has jointly distributed coordinates, not 21 mutually independent instruments. The vector outcome arrow is restricted to Z10–Z21. Methods receive only the observed columns, roles and target query. Latent quantities, potential outcomes and reference values are excluded from estimator inputs.
- **Draw order and scenarios.** Follow the equations in their displayed order. Every scenario below is retained; coefficients are fixed across replicated tables unless a draw level is explicitly given. Conditional Bernoulli draws use separate independent $`\mathrm{Uniform}(0,1)`$ innovations given their displayed parents; Normal laws use variance as their second argument.

### Structural equations

- **Structural parents.** `Z -> A, Z -> Y, X_latent -> A, X_latent -> Y, A -> Y`

```math
\begin{aligned}
Z&\sim N_{21}(0,\Sigma_Z),\quad (\Sigma_Z)_{jk}=0.8(0.3)^{|j-k|},\\
X_{\rm latent},\epsilon_Y&\overset{\rm iid}{\sim}N(0,1),\qquad Z\perp(X_{\rm latent},\epsilon_Y),\\
A&=Z^\top\gamma+X_{\rm latent},\quad Y=A+Z^\top\alpha+0.6X_{\rm latent}+0.8\epsilon_Y,\\
\alpha&=(0\mathbf1_9^\top,0.4\mathbf1_6^\top,0.2\mathbf1_6^\top)^\top,\\
\gamma_{\rm code\_case\_2}&=0.15\mathbf1_{21},\qquad \gamma_{\rm code\_case\_1}=0.4\mathbf1_{21}.
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`i,n,j,k,p`$ | Row/coordinate indices and dimension | $`i=1,\ldots,n`$; $`j,k=1,\ldots,21`$; $`p=21`$. |
| $`Z,\Sigma_Z,\mathbf1_r`$ | Instrument vector, covariance, r-vector of ones | Diagonal variance .8; lag correlation .3; not unit diagonal. |
| $`X_{\rm latent},\epsilon_Y`$ | Independent unit Gaussian roots | Treatment/outcome residual variances 1, correlation .6; equivalent decomposition of archived correlated errors. |
| $`A,Y,\gamma,\alpha`$ | Observed exposure/outcome and fixed slopes | All equations above; source column D is A; default code_case_2 .15, alternative code_case_1 .4. |
| $`\beta,Y(a),\theta`$ | Causal coefficient and intervention contrast | $`\beta=1`$; Y(a) substitutes a for A; $`\theta=E[Y(a+1)-Y(a)]`$. |



The scenarios change the first-stage coefficient on every instrument. They share the same direct-effect coefficients, covariance structure and target slope.

| Legacy record | Scenario | Common first-stage coefficient $`\gamma_j`$ | Reference value |
| --- | --- | --- | --- |
| `iv-lin-2024-wit-code-v1` | `code_case_2` | 0.15 | 1.0 |
| `iv-lin-2024-wit-code-v1` | `code_case_1` | 0.4 | 1.0 |

## Data-generating process and estimand

- **Estimand.** Population structural unit-change effect: $`\theta=E[Y(a+1)-Y(a)]=1`$; this is a homogeneous continuous-exposure coefficient, not LATE.
- **Truth check.** Changing A by one while holding Z and errors fixed changes Y by one. Independently regress population reduced forms jointly on Z: outcome coefficient is $`\gamma+\alpha`$ and first stage gamma; the largest common ratio cluster is the nine valid coordinates. Exact algebraic values have no Monte Carlo error; floating-point rounding remains. Historical `report.json`/`verify.py` claims are not substituted for a fresh estimator evaluation.

## Benchmark comparison

- **Output and comparator.** Compare WIT or a plurality-valid estimator with all-instrument 2SLS; this stresses invalid instruments, correlated Z and first-stage strength. Return one finite scalar estimate of the stated target and, optionally, a 95% interval. Use the same observed inputs and paired replicate tables for every method; do not select tuning parameters using the true target.
- **Scoring and replication.** Proposed, unexecuted plan: 1000 independently seeded tables per scenario at n=1000. Report bias, RMSE, finite-estimate counts and failure rates separately per scenario, with an equally weighted scenario summary only as a secondary result. For 95% intervals report coverage, mean length and Monte Carlo standard errors over valid intervals and the valid denominator. Missing/nonfinite outputs, exceptions and invalid intervals count as failures out of all attempted runs; never silently remove a scenario. This plan is an editorial addition and does not reproduce published Monte Carlo tables.

## Materials and access

- **Public materials.** [Legacy record `iv-lin-2024-wit-code-v1`](../../../../dgp-submissions/registry/drafts/iv-lin-2024-wit-code-v1.json) and [preserved generator](../../../../dgp-submissions/registry/generators/iv-lin-2024-wit-code-v1.py). The old records, entry points and archives are retained unchanged. This proposal restates the independently implemented probability laws and links the cited papers; it does not redistribute article PDFs or author programs. Source copyrights remain with their holders; archive inclusion is not a grant of a new license. Formal scientific acceptance and sharing review remain maintainer decisions.
- **Reproduction and protected materials.** Locate each record's original archive via `implementation.source_archive` and `provenance.submission_file` in its linked JSON. Extract its `generator.py`, `truth.py`, `config.json` and any local helper (such as `common.py`) into a separate credential-free directory. With Python and the package-declared NumPy/SciPy dependencies, load `config.json`, select one parameter object from `scenarios`, call `generate(config=params,n=128,seed=1729)` and `truth(config=params)`, and compare the observed schema and the calculation above. Repeat for every mapped scenario; do not pass the entire configuration to a single-scenario hook. Record dependency versions and archive hashes. Existing public example settings are reproducibility inputs; any future held-out seeds, tables and scoring references belong in the private review channel. No benchmark performance or coverage is claimed here.


**Migration reproduction check (2026-12-01).** All 2 archived scenario entries mapped to this proposal were rerun at n=128, seeds 1729 and 1730, using reviewed generator/truth code in separate temporary directories with a cleared environment and no credentials. Checks passed for observed-only schema, finite values, row counts, same-seed reproduction, different-seed change, unchanged configurations and agreement with the archived target values. Python 3.12.5, NumPy 2.5.5 and SciPy 1.18.1 were available; exact runtime versions and file hashes are retained in the migration evidence. No archived verify.py, author estimator or coverage experiment was executed. These checks are not independent-person scientific acceptance.
