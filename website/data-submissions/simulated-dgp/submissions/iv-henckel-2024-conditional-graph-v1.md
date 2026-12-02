# Conditional instrumental sets in a mediated linear SEM with two frozen parameter draws

## Research question

- **Primary domain.** `iv`
- **Keywords.** Conditional instrumental sets; Linear SEM; Mediation; Unobserved confounding
- **Question and intended use.** Estimate the target defined below from the observed table. This migrates an existing registry design as a teaching and evaluation candidate; the scenario-to-record mapping preserves the original submissions.
- **Behavior under test.** Compare conditional 2SLS using the source candidate tuple (Z0,ZB,ZD) adjusted for X_C with smaller conditional instrument sets and naive regression. Do not condition on M when targeting the total effect.

## Study design and data source

- **Motivation and references.** [Henckel, L., Buttenschoen, M. and Maathuis, M. H. (2024). Graphical tools for selecting conditional instrumental sets. Biometrika 111(3), 771-788. DOI:10.1093/biomet/asad066.](https://doi.org/10.1093/biomet/asad066) Source locator: Figure 1(a), Section 5 and Supplement E; arXiv 2208.03697v3, PDF pages 3, 5, 12 and 41; source graph and parameter-draw rules.
- **Source versus adaptation.** Combine two records with the same expanded G1 graph while preserving both numerical parameter draws. Source laws draw variance $`\mathrm{Uniform}(0.1,1)`$, edge magnitude $`\mathrm{Uniform}(0.1,2)`$ with independent equiprobable sign, once per SEM. The archive freezes new draws (PCG64 1729 and seed 1618033); it does not recover the original 100 R SEMs. Both Gaussian/uniform branches are kept for each, instead of randomly selecting a branch. Source code node e is M; source treatment X is renamed A here. The present migration checks the archived specification and implementation; prior source-audit statements remain archive evidence, not a new claim to have replicated the paper's experiments or independently verified every publication version.
- **Population and sampling.** Independent individuals; one row per person. Unless explicitly stated below, all draws are independent across rows. Proposed evaluation uses $`n=1000`$ and the reproduction smoke check uses n=128. These are evaluation/interface choices, not newly attributed source settings.

## DAG and identification

- **Variables and causal structure.** One-to-one source mapping: source A -> Z0, B -> ZB, C -> X_C, D -> ZD, treatment X -> A, M/e -> M, L1/Hdx -> X_latent1, L2/Hxy -> X_latent2, Y -> Y. Observed Z0,ZB,X_C,ZD,A,M,Y retain the original column names A,B,C,D,X,M,Y; both common causes remain unobserved. M is a post-treatment mediator, not an adjustment covariate for total effect.
- **DAG edges.** `X_C -> ZB, Z0 -> ZD, ZB -> ZD, X_latent1 -> ZD, ZB -> A, X_latent1 -> A, X_latent2 -> A, A -> M, A -> Y, M -> Y, X_C -> Y, X_latent2 -> Y`
- **Assumptions.** Linear acyclic SEM, independent node disturbances, consistency/no interference and conditional graphical exclusion. Instruments are used conditional on X_C; their labels do not assert marginal validity. Relevance must be checked from the induced conditional covariance for each frozen parameter set. Z0 has zero individual conditional covariance with A in this graph; it is not a relevant standalone instrument. ZB/ZD supply relevance in the joint tuple.

```mermaid
flowchart LR
  A["A (treatment)"]
  M["M (mediator)"]
  X_C["X_C (conditioning covariate)"]
  X_latent1["X_latent1 (unobserved common cause)"]
  X_latent2["X_latent2 (unobserved common cause)"]
  Y["Y (outcome)"]
  Z0["Z0 (candidate instrument)"]
  ZB["ZB (conditional instrument)"]
  ZD["ZD (conditional instrument)"]
  X_C --> ZB
  Z0 --> ZD
  ZB --> ZD
  X_latent1 --> ZD
  ZB --> A
  X_latent1 --> A
  X_latent2 --> A
  A --> M
  A --> Y
  M --> Y
  X_C --> Y
  X_latent2 --> Y
```

## Variables and data-generating process

- **Variables and observed input.** One-to-one source mapping: source A -> Z0, B -> ZB, C -> X_C, D -> ZD, treatment X -> A, M/e -> M, L1/Hdx -> X_latent1, L2/Hxy -> X_latent2, Y -> Y. Observed Z0,ZB,X_C,ZD,A,M,Y retain the original column names A,B,C,D,X,M,Y; both common causes remain unobserved. M is a post-treatment mediator, not an adjustment covariate for total effect. Methods receive only the observed columns, roles and target query. Latent quantities, potential outcomes and reference values are excluded from estimator inputs.
- **Draw order and scenarios.** Follow the equations in their displayed order. Every scenario below is retained; coefficients are fixed across replicated tables unless a draw level is explicitly given. Conditional Bernoulli draws use separate independent $`\mathrm{Uniform}(0,1)`$ innovations given their displayed parents; Normal laws use variance as their second argument.

### Structural equations

- **Structural parents.** `X_C -> ZB, Z0 -> ZD, ZB -> ZD, X_latent1 -> ZD, ZB -> A, X_latent1 -> A, X_latent2 -> A, A -> M, A -> Y, M -> Y, X_C -> Y, X_latent2 -> Y`

```math
\begin{aligned}
Z0&=\epsilon_{Z0},\quad X_C=\epsilon_{X_C},\quad X_{\rm latent1}=\epsilon_{X_{\rm latent1}},\quad X_{\rm latent2}=\epsilon_{X_{\rm latent2}},\\
ZB&=b_{ZB,X_C}X_C+\epsilon_{ZB},\\
ZD&=b_{ZD,Z0}Z0+b_{ZD,ZB}ZB+b_{ZD,X_{\rm latent1}}X_{\rm latent1}+\epsilon_{ZD},\\
A&=b_{A,ZB}ZB+b_{A,X_{\rm latent1}}X_{\rm latent1}+b_{A,X_{\rm latent2}}X_{\rm latent2}+\epsilon_A,\\
M&=b_{M,A}A+\epsilon_M,\\
Y&=b_{Y,A}A+b_{Y,M}M+b_{Y,X_C}X_C+b_{Y,X_{\rm latent2}}X_{\rm latent2}+\epsilon_Y,\\
\epsilon_v&\sim N(0,v_v)\quad\text{or}\quad U(-\sqrt{3v_v},\sqrt{3v_v}),\quad\theta=b_{Y,A}+b_{M,A}b_{Y,M}.
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`i,n,v`$ | Individuals, sample size and node index | v ranges over the nine expanded nodes; iid individuals conditional on frozen coefficients. |
| $`Z0,ZB,ZD,X_C,A,M,Y`$ | Observed nodes | Source mappings above; use Z0,ZB,ZD jointly as instrument candidates conditional on X_C. |
| $`X_{\rm latent1},X_{\rm latent2}`$ | Hidden roots | Shared parents induce source bidirected D–X and X–Y dependence. |
| $`b_{child,parent},v_v`$ | Edge coefficients and node noise variances | Every numeric value in the parameter table; all omitted edge coefficients zero; two frozen sets are distinct scenarios. |
| $`\epsilon_v`$ | Independent mean-zero node disturbances | All Gaussian or all uniform within a scenario; no mixed family; variances $`v_v`$ and support specified above. |
| $`Y(a),\theta`$ | Intervention outcome and total unit effect | Intervene on A and propagate through M; theta includes direct and mediated paths. |

| Parameter / node | conditional-graph frozen draw | g1-sem new draw |
| --- | --- | --- |
| $`b_{ZD,Z0}`$ | 0.2011394215552596 | 1.078350568059269 |
| $`b_{ZD,ZB}`$ | 0.6007281031443422 | 1.4314237662236486 |
| $`b_{ZB,X_C}`$ | -0.7840821402994613 | -1.3380081484566604 |
| $`b_{A,ZB}`$ | -1.0690158213970873 | -0.6582891623640873 |
| $`b_{Y,X_C}`$ | -0.7958570097254546 | -1.3509304193523184 |
| $`b_{M,A}`$ | 0.3580013712774739 | 1.033103188500275 |
| $`b_{Y,M}`$ | 1.4218960031282049 | 1.0356723621974981 |
| $`b_{Y,A}`$ | -0.5274925905159862 | -0.33752984970061894 |
| $`b_{ZD,X_latent1}`$ | 0.40685244250001207 | 0.12712545524379087 |
| $`b_{A,X_latent1}`$ | 1.4038923130557954 | 1.9393743580911176 |
| $`b_{A,X_latent2}`$ | -1.8992312433635747 | -0.23590266884958047 |
| $`b_{Y,X_latent2}`$ | -0.7164168299597474 | 1.1734806519791738 |
| $`v_{Z0}`$ | 0.12766782664465123 | 0.4628210043736475 |
| $`v_{X_C}`$ | 0.25161173178845175 | 0.8052091648094688 |
| $`v_{X_latent1}`$ | 0.3645554023407398 | 0.11104578216734791 |
| $`v_{ZB}`$ | 0.6186267188666278 | 0.4565326107104911 |
| $`v_{ZD}`$ | 0.8311346888002153 | 0.16621931024429953 |
| $`v_{X_latent2}`$ | 0.9787206831460027 | 0.770908222306392 |
| $`v_{A}`$ | 0.5185013271477072 | 0.833114314710704 |
| $`v_{M}`$ | 0.22966228989364443 | 0.3321622143205957 |
| $`v_{Y}`$ | 0.9243025436148947 | 0.18732084206610655 |


The following table preserves all original scenario identifiers and their submitted reference values; the truth calculation below explains their interpretation.

| Legacy record | Scenario | Coefficient and variance column above | Disturbance family | Reference value |
| --- | --- | --- | --- | --- |
| `iv-henckel-2024-conditional-graph-v1` | `frozen_gaussian` | conditional-graph frozen draw | gaussian | -0.018451871582129575 |
| `iv-henckel-2024-conditional-graph-v1` | `frozen_uniform` | conditional-graph frozen draw | uniform | -0.018451871582129575 |
| `iv-henckel-2024-g1-sem-v1` | `G1_gaussian_new_draw` | g1-sem new draw | gaussian | 0.7324265699272281 |
| `iv-henckel-2024-g1-sem-v1` | `G1_uniform_new_draw` | g1-sem new draw | uniform | 0.7324265699272281 |

## Data-generating process and estimand

- **Estimand.** Population total unit effect: $`\theta=E[Y(a+1)-Y(a)]=b_{Y,A}+b_{M,A}b_{Y,M}`$, not the direct edge alone.
- **Truth check.** Path summation yields -.018451871582129575 for conditional-graph and .7324265699272281 for g1-sem, each unchanged between Gaussian/uniform errors. Independently form B (child by parent), covariance $`(I-B)^{-1}\mathrm{diag}(v)(I-B)^{-\mathsf T}`$, residualize instruments and A/Y on X_C, and check the conditional-IV moment at the total effect. Exact algebraic values have no Monte Carlo error; floating-point rounding remains. Historical `report.json`/`verify.py` claims are not substituted for a fresh estimator evaluation.

## Benchmark comparison

- **Output and comparator.** Compare conditional 2SLS using the source candidate tuple (Z0,ZB,ZD) adjusted for X_C with smaller conditional instrument sets and naive regression. Do not condition on M when targeting the total effect. Return one finite scalar estimate of the stated target and, optionally, a 95% interval. Use the same observed inputs and paired replicate tables for every method; do not select tuning parameters using the true target.
- **Scoring and replication.** Proposed, unexecuted plan: 1000 independently seeded tables per scenario at n=1000. Report bias, RMSE, finite-estimate counts and failure rates separately per scenario, with an equally weighted scenario summary only as a secondary result. For 95% intervals report coverage, mean length and Monte Carlo standard errors over valid intervals and the valid denominator. Missing/nonfinite outputs, exceptions and invalid intervals count as failures out of all attempted runs; never silently remove a scenario. This plan is an editorial addition and does not reproduce published Monte Carlo tables.

## Materials and access

- **Public materials.** [Legacy record `iv-henckel-2024-conditional-graph-v1`](../../../../dgp-submissions/registry/drafts/iv-henckel-2024-conditional-graph-v1.json) and [preserved generator](../../../../dgp-submissions/registry/generators/iv-henckel-2024-conditional-graph-v1.py). [Legacy record `iv-henckel-2024-g1-sem-v1`](../../../../dgp-submissions/registry/drafts/iv-henckel-2024-g1-sem-v1.json) and [preserved generator](../../../../dgp-submissions/registry/generators/iv-henckel-2024-g1-sem-v1.py). The old records, entry points and archives are retained unchanged. This proposal restates the independently implemented probability laws and links the cited papers; it does not redistribute article PDFs or author programs. Source copyrights remain with their holders; archive inclusion is not a grant of a new license. Formal scientific acceptance and sharing review remain maintainer decisions.
- **Reproduction and protected materials.** Locate each record's original archive via `implementation.source_archive` and `provenance.submission_file` in its linked JSON. Extract its `generator.py`, `truth.py`, `config.json` and any local helper (such as `common.py`) into a separate credential-free directory. With Python and the package-declared NumPy/SciPy dependencies, load `config.json`, select one parameter object from `scenarios`, call `generate(config=params,n=128,seed=1729)` and `truth(config=params)`, and compare the observed schema and the calculation above. Repeat for every mapped scenario; do not pass the entire configuration to a single-scenario hook. Record dependency versions and archive hashes. Existing public example settings are reproducibility inputs; any future held-out seeds, tables and scoring references belong in the private review channel. No benchmark performance or coverage is claimed here.


**Migration reproduction check (2026-12-01).** All 4 archived scenario entries mapped to this proposal were rerun at n=128, seeds 1729 and 1730, using reviewed generator/truth code in separate temporary directories with a cleared environment and no credentials. Checks passed for observed-only schema, finite values, row counts, same-seed reproduction, different-seed change, unchanged configurations and agreement with the archived target values. Python 3.12.5, NumPy 2.5.5 and SciPy 1.18.1 were available; exact runtime versions and file hashes are retained in the migration evidence. No archived verify.py, author estimator or coverage experiment was executed. These checks are not independent-person scientific acceptance.
