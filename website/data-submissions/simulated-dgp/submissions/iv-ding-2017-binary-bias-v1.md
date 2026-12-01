# Binary confounding, bias amplification and an adapted complier target

## Research question

- **Primary domain.** `iv`
- **Keywords.** Binary treatment; Binary outcome; Compliance; Rare outcomes; Weak instruments
- **Question and intended use.** Estimate the target defined below from the observed table. This migrates an existing registry design as a teaching and evaluation candidate; the scenario-to-record mapping preserves the original submissions.
- **Behavior under test.** Compare the sample Wald ratio with naive treated-minus-untreated risk differences and instrument-adjusted outcome regression as bias comparators. Rare outcomes and the .05 first stage in Case 2 should produce visibly unstable estimates.

## Study design and data source

- **Motivation and references.** [Ding, P., VanderWeele, T. J. and Robins, J. M. (2017). Instrumental variables as bias amplifiers with general outcome and confounding. Biometrika 104(2), 291–302. DOI: 10.1093/biomet/asx009.](https://arxiv.org/abs/1701.04177v1) Source locator recorded in the archive: arXiv:1701.04177v1 (2017-01-16), §5.1 PDF p.8 and Table 1 p.9, Cases 1–3; causal graph Fig.1(b) p.2 and causal framework §2 pp.3–4. PDF page numbers refer to this fixed preprint, not journal pagination.
- **Source versus adaptation.** The original Table 1 concerns population ATE and bias amplification. Preserve all three probability tables but explicitly adapt the target to LATE and choose the independent shared-threshold causal completion. This completion matches the source observed conditional probabilities; the paper did not specify this full cross-intervention coupling. The Python RNG is new. The present migration checks the archived specification and implementation; prior source-audit statements remain archive evidence, not a new claim to have replicated the paper's experiments or independently verified every publication version.
- **Population and sampling.** Independent individuals; one row per person. Unless explicitly stated below, all draws are independent across rows. Proposed evaluation uses $`n=1000`$ and the reproduction smoke check uses n=128. These are evaluation/interface choices, not newly attributed source settings.

## DAG and identification

- **Variables and causal structure.** Z, A and Y are observed binary variables. X_latent is source U, an unobserved binary common cause. The source Uniform thresholds are independent disturbances epsilon_A and epsilon_Y.
- **DAG edges.** `Z -> A, X_latent -> A, X_latent -> Y, A -> Y`
- **Assumptions.** Consistency, no interference, random Z and exclusion hold. Every p1u is at least p0u; the shared treatment threshold therefore establishes individual monotonicity. Positive first stage identifies LATE, not the overall ATE.

```mermaid
flowchart LR
  A["A (treatment)"]
  X_latent["X_latent (unobserved common cause)"]
  Y["Y (outcome)"]
  Z["Z (instrument)"]
  Z --> A
  X_latent --> A
  X_latent --> Y
  A --> Y
```

## Variables and data-generating process

- **Variables and observed input.** Z, A and Y are observed binary variables. X_latent is source U, an unobserved binary common cause. The source Uniform thresholds are independent disturbances epsilon_A and epsilon_Y. Methods receive only the observed columns, roles and target query. Latent quantities, potential outcomes and reference values are excluded from estimator inputs.
- **Draw order and scenarios.** Follow the equations in their displayed order. Every scenario below is retained; coefficients are fixed across replicated tables unless a draw level is explicitly given. Conditional Bernoulli draws use separate independent $`\mathrm{Uniform}(0,1)`$ innovations given their displayed parents; Normal laws use variance as their second argument.

### Structural equations

- **Structural parents.** `Z -> A, X_latent -> A, X_latent -> Y, A -> Y`

```math
\begin{aligned}
Z&\sim\mathrm{Bernoulli}(1/2),\quad X_{\rm latent}\sim\mathrm{Bernoulli}(1/2),\quad \epsilon_A,\epsilon_Y\overset{\rm iid}{\sim}U(0,1),\\
A(z)&=1\{\epsilon_A\lt p_{z,X_{\rm latent}}\},\quad A=A(Z),\\
Y(a)&=1\{\epsilon_Y\lt r_{a,X_{\rm latent}}\},\quad Y=Y(A),\\
\delta_u&=p_{1u}-p_{0u},\quad \tau_u=r_{1u}-r_{0u},\quad
\theta=\frac{\sum_{u=0}^1\delta_u\tau_u/2}{\sum_{u=0}^1\delta_u/2}.
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`i,n,z,a,u`$ | Individual indices and binary levels | $`i=1,\ldots,n`$; $`z,a,u\in\{0,1\}`$. |
| $`Z,X_{\rm latent},\epsilon_A,\epsilon_Y`$ | Independent roots | Four mutually independent draws given above, also independent across individuals. |
| $`A(z),A,Y(a),Y`$ | Potential and observed treatment/outcome | Shared treatment threshold across z; shared outcome threshold across a; only Z,A,Y exported. |
| $`p,r`$ | Treatment and outcome probability matrices | Row indices z/a and column index u are 0 then 1; numeric matrices in scenario table below. |
| $`\delta_u,\tau_u,\theta`$ | Compliance probability, stratum effect and LATE | Formulas above; all first-stage denominators positive. |

The three settings vary the treatment and outcome probability matrices. Both matrices order columns by the latent covariate values 0 and 1.

| Legacy record | Scenario | Treatment probabilities $`p`$ (rows $`z=0,1`$) | Outcome probabilities $`r`$ (rows $`a=0,1`$) | Reference value |
| --- | --- | --- | --- | --- |
| `iv-ding-2017-binary-bias-v1` | `source_table1_case1` | $`\bigl((0.1,0.2),(0.6,0.8)\bigr)`$ | $`\bigl((0.01,0.02),(0.06,0.08)\bigr)`$ | 0.05545454545454545 |
| `iv-ding-2017-binary-bias-v1` | `source_table1_case2` | $`\bigl((0.1,0.3),(0.2,0.3)\bigr)`$ | $`\bigl((0.01,0.03),(0.02,0.03)\bigr)`$ | 0.01 |
| `iv-ding-2017-binary-bias-v1` | `source_table1_case3` | $`\bigl((0.1,0.4),(0.4,0.5)\bigr)`$ | $`\bigl((0.01,0.04),(0.04,0.04)\bigr)`$ | 0.022500000000000003 |

## Data-generating process and estimand

- **Estimand.** LATE: $`\theta=E[Y(1)-Y(0)\mid A(1)\gt A(0)]`$, a binary risk difference among compliers. The source population ATE is a distinct audit quantity.
- **Truth check.** Enumerate $`u\in\{0,1\}`$. Cases 1,2,3 give first stages .55,.05,.20 and reduced forms .0305,.0005,.0045; LATE is 61/1100, 1/100, 9/400. Their population ATEs are .055,.005,.015, respectively. Exact algebraic values have no Monte Carlo error; floating-point rounding remains. Historical `report.json`/`verify.py` claims are not substituted for a fresh estimator evaluation.

## Benchmark comparison

- **Output and comparator.** Compare the sample Wald ratio with naive treated-minus-untreated risk differences and instrument-adjusted outcome regression as bias comparators. Rare outcomes and the .05 first stage in Case 2 should produce visibly unstable estimates. Return one finite scalar estimate of the stated target and, optionally, a 95% interval. Use the same observed inputs and paired replicate tables for every method; do not select tuning parameters using the true target.
- **Scoring and replication.** Proposed, unexecuted plan: 1000 independently seeded tables per scenario at n=1000. Report bias, RMSE, finite-estimate counts and failure rates separately per scenario, with an equally weighted scenario summary only as a secondary result. For 95% intervals report coverage, mean length and Monte Carlo standard errors over valid intervals and the valid denominator. Missing/nonfinite outputs, exceptions and invalid intervals count as failures out of all attempted runs; never silently remove a scenario. This plan is an editorial addition and does not reproduce published Monte Carlo tables.

## Materials and access

- **Public materials.** [Legacy record `iv-ding-2017-binary-bias-v1`](../../../../dgp-submissions/registry/drafts/iv-ding-2017-binary-bias-v1.json) and [preserved generator](../../../../dgp-submissions/registry/generators/iv-ding-2017-binary-bias-v1.py). The old records, entry points and archives are retained unchanged. This proposal restates the independently implemented probability laws and links the cited papers; it does not redistribute article PDFs or author programs. Source copyrights remain with their holders; archive inclusion is not a grant of a new license. Formal scientific acceptance and sharing review remain maintainer decisions.
- **Reproduction and protected materials.** Locate each record's original archive via `implementation.source_archive` and `provenance.submission_file` in its linked JSON. Extract its `generator.py`, `truth.py`, `config.json` and any local helper (such as `common.py`) into a separate credential-free directory. With Python and the package-declared NumPy/SciPy dependencies, load `config.json`, select one parameter object from `scenarios`, call `generate(config=params,n=128,seed=1729)` and `truth(config=params)`, and compare the observed schema and the calculation above. Repeat for every mapped scenario; do not pass the entire configuration to a single-scenario hook. Record dependency versions and archive hashes. Existing public example settings are reproducibility inputs; any future held-out seeds, tables and scoring references belong in the private review channel. No benchmark performance or coverage is claimed here.


**Migration reproduction check (2026-12-01).** All 3 archived scenario entries mapped to this proposal were rerun at n=128, seeds 1729 and 1730, using reviewed generator/truth code in separate temporary directories with a cleared environment and no credentials. Checks passed for observed-only schema, finite values, row counts, same-seed reproduction, different-seed change, unchanged configurations and agreement with the archived target values. Python 3.12.5, NumPy 2.5.5 and SciPy 1.18.1 were available; exact runtime versions and file hashes are retained in the migration evidence. No archived verify.py, author estimator or coverage experiment was executed. These checks are not independent-person scientific acceptance.
