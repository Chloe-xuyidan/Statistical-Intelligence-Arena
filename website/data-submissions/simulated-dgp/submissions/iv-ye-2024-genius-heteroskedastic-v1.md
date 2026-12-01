# Heteroskedastic GENIUS instruments with pleiotropy and two frozen coefficient realizations

## Research question

- **Primary domain.** `iv`
- **Keywords.** Mendelian randomization; Heteroskedasticity; Many weak instruments; Invalid instruments; Pleiotropy
- **Question and intended use.** Estimate a continuous-exposure causal slope under instrument-specific pleiotropy, using heteroskedastic residual moments. Consolidate two archived records of the same mechanism while retaining all four settings for each frozen coefficient realization.
- **Behavior under test.** Determine whether a method can exploit instrument-dependent exposure variance when conventional exclusion and majority-valid assumptions fail. Different coefficient seeds are parameter scenarios, not additional mechanism families.

## Study design and data source

- **Motivation and references.** Ye, Liu, Sun and Tchetgen Tchetgen (2024), [GENIUS-MAWII: for robust Mendelian randomization with many weak invalid instruments](https://doi.org/10.1093/jrsssb/qkae024), JRSS-B 86(4), 1045–1067; [arXiv v3](https://arxiv.org/pdf/2107.06238v3), Section 6.1 (PDF pages 22–23). The base archive records a v3 reading with journal-version comparison pending; the conflict-suffixed record records the published Section 6.1 law. Both archived generators implement the equations below. Historical source audits are provenance evidence, not a new published-results reproduction.
- **Source versus adaptation.** Preserve $`m=100`$, $`h^2=0.2`$, $`\kappa=1`$, $`\beta=0.4`$, noise variances .48/.32/.32 and the four SNP type proportions. Freeze independent new numerical vectors using Python random.Random(104729) for the base record and NumPy PCG64(1729) for the conflict-suffixed record. Do not discard either vector set or call the distributions identical after conditioning on these draws. Source author code mr.genius differs from the published simulation; it is not substituted here. The source's $`n\in\{10000,100000\}`$ estimator experiments are outside this migration.
- **Population and sampling.** Independent individuals conditional on one fixed coefficient set. The 100 instrument coordinates are independent SNP counts, without linkage disequilibrium. No real genetic data or UK Biobank calibration is included.

## DAG and identification

- **Variables and causal structure.** $`Z=(Z_1,\ldots,Z_{100})`$ is the observed genotype vector, A observed continuous exposure, Y observed outcome and X_latent the shared Gaussian source U. The vector Z -> Y edge represents only coordinates with nonzero alpha; it disappears in all-valid setting 1. Z also affects the scale of the exposure disturbance.
- **DAG edges.** `Z -> A, Z -> Y, X_latent -> A, X_latent -> Y, A -> Y`
- **Assumptions.** Consistency/no interference, iid individuals, independent instruments and root disturbances, additive constant causal slope, and the GENIUS residual-moment restrictions satisfied by the stated model. Conventional exclusion fails for alpha_j nonzero. Identification requires instrument-dependent residual exposure variance and a nonzero corresponding moment; it does not follow from a DAG arrow or instrument count alone. No majority-valid assumption is made for settings with 90 invalid SNPs.

```mermaid
flowchart LR
  Z["Z (100 candidate instruments)"] --> A["A (continuous exposure)"]
  Z --> Y["Y (outcome)"]
  X_latent["X_latent (unobserved confounder)"] --> A
  X_latent --> Y
  A --> Y
```

## Variables and data-generating process

- **Variables and observed input.** One person per row with Z1–Z100 (values 0,1,2), A and Y (real). No U, individual noise, coefficient oracle or validity labels are passed to estimators.
- **Draw order and scenarios.** Draw coefficients once from the source rules, then freeze the values in the linked JSON parameter objects. Within each realization all four settings share gamma/delta and vary alpha. For each individual draw Z, X_latent and disturbances independently, then compute A and Y. Settings use consecutive index blocks of the declared sizes; fixed blocks are an explicit labeling choice. The coefficients are not redrawn between evaluation tables.

### Structural equations

- **Structural parents.** `Z -> A, Z -> Y, X_latent -> A, X_latent -> Y, A -> Y`

```math
\begin{aligned}
m&=100,\quad h^2=0.2,\quad\kappa=1,\quad s^2=h^2/(1.5m),\\
\phi_{\gamma j},\phi_{\delta j}&\overset{\rm iid}{\sim}N(0,1),\quad \gamma_j=s\phi_{\gamma j},\quad\delta_j=\kappa s\phi_{\delta j},\\
\alpha_j&=\begin{cases}0&j\text{ of type I},\\\text{one draw from }N(s,s^2)&j\text{ of type II},\\\gamma_j/2&j\text{ of type III},\end{cases}\\
Z_j&\overset{\rm iid}{\sim}\mathrm{Binomial}(2,0.5),\quad X_{\rm latent}\sim N(0,0.48),\quad\epsilon_A,\epsilon_Y\overset{\rm iid}{\sim}N(0,0.32),\\
A&=\sum_{j=1}^{100}\gamma_jZ_j+X_{\rm latent}+(1+\sum_{j=1}^{100}\delta_jZ_j)\epsilon_A,\\
Y&=0.4A+\sum_{j=1}^{100}\alpha_jZ_j+X_{\rm latent}+\epsilon_Y.
\end{aligned}
```

Normal second arguments are variances. All root noises and SNPs are mutually independent within a person and across persons. Coefficient Normal draws are independent across j and of row-level randomness; type III alpha deliberately depends on gamma. Type II draws are independent of gamma/delta, and their archived shared realizations across settings are preserved exactly in the linked parameter objects.

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`i,n,j,m`$ | Individual and SNP indices | $`i=1,\ldots,n`$; $`j=1,\ldots,100`$; $`m=100`$. |
| $`h^2,\kappa,s,\phi_{\gamma j},\phi_{\delta j}`$ | Source coefficient scaling and initial draws | $`h^2=0.2`$, $`\kappa=1`$, $`s=\sqrt{0.2/150}`$; independent untruncated standard Normal draws once per frozen realization. |
| $`\gamma_j,\delta_j,\alpha_j`$ | Mean first-stage, variance-scale and direct-outcome coefficients | Explicit draw rules above and all frozen numbers in the linked JSON parameter objects; no redrawing between tables. |
| $`Z,X_{\rm latent},\epsilon_A,\epsilon_Y`$ | Genotypes and independent unit roots | $`Z_j\sim\mathrm{Binomial}(2,0.5)`$; source U maps to X_latent; variances .48,.32,.32. |
| $`A,Y,\beta,Y(a)`$ | Observed exposure/outcome, slope and potential response | $`\beta=0.4`$; $`Y(a)=0.4a+\sum_j\alpha_jZ_j+X_{\mathrm{latent}}+\epsilon_Y`$. |
| $`R_A,R_Y,v(Z),\theta`$ | Centered residuals, conditional variance and target | $`R_A=A-E[A\mid Z]`$; $`R_Y=Y-E[Y\mid Z]`$; $`v(Z)=0.48+0.32(1+\delta^{\mathsf T}Z)^2`$; $`\theta=0.4`$. |

| Source setting | Type I count | Type II count | Type III count |
| --- | --- | --- | --- |
| 1 | 100 | 0 | 0 |
| 2 | 60 | 20 | 20 |
| 3 | 10 | 90 | 0 |
| 4 | 10 | 0 | 90 |

Each row selects the coefficient vectors from its linked legacy record and the type counts from the source setting above. All eight rows share slope 0.4.

| Legacy record | Scenario | Source setting | Reference slope |
| --- | --- | --- | --- |
| `iv-ye-2024-genius-heteroskedastic-v1` | `setting1_new_draw` | 1 | 0.4 |
| `iv-ye-2024-genius-heteroskedastic-v1` | `setting2_new_draw` | 2 | 0.4 |
| `iv-ye-2024-genius-heteroskedastic-v1` | `setting3_new_draw` | 3 | 0.4 |
| `iv-ye-2024-genius-heteroskedastic-v1` | `setting4_new_draw` | 4 | 0.4 |
| `iv-ye-2024-genius-heteroskedastic-v1-conflict-8dd1770580` | `setting1_valid` | 1 | 0.4 |
| `iv-ye-2024-genius-heteroskedastic-v1-conflict-8dd1770580` | `setting2_mixed40` | 2 | 0.4 |
| `iv-ye-2024-genius-heteroskedastic-v1-conflict-8dd1770580` | `setting3_inside90` | 3 | 0.4 |
| `iv-ye-2024-genius-heteroskedastic-v1-conflict-8dd1770580` | `setting4_correlated90` | 4 | 0.4 |

## Data-generating process and estimand

- **Estimand.** Population structural unit-change effect: $`\theta=E[Y(a+1)-Y(a)]=\beta=0.4`$ for every a, conditional on the selected frozen coefficient population. This is not a binary-treatment LATE.
- **Truth check.** Holding Z and disturbances fixed under the two interventions cancels all terms except .4. Independently, $`E[R_AR_Y\mid Z]=0.4v(Z)+0.48`$, so $`\mathrm{Cov}(Z_j,R_AR_Y)/\mathrm{Cov}(Z_j,R_A^2)=0.4`$ whenever the denominator is nonzero. Check the denominator for the actual frozen vectors; alpha disappears only after the correctly specified conditional means are removed. This is an exact population moment, not a claim that a small sample reproduces the ratio accurately.

## Benchmark comparison

- **Output and comparator.** Compare GENIUS-MAWII or a residual heteroskedastic-moment GMM estimator with conventional all-instrument 2SLS. The latter deliberately ignores direct pleiotropic effects. Both receive the same Z,A,Y and return a scalar slope, optionally a 95% interval. No known-valid subset or latent residual is supplied as input.
- **Scoring and replication.** Proposed, unexecuted evaluation: 1000 tables per each of the eight retained coefficient-setting combinations, n=1000 individuals per table; this is a new evaluation choice, not the source n. Pair seeds across methods. Report bias/RMSE, valid-estimate counts and failure rate separately per combination, with an equally weighted secondary average. For intervals report 95% coverage, length and valid denominator. Count missing/nonfinite results and singular moment problems as failures among all attempts. Do not treat eight scenarios as eight independent mechanism families or claim reproduction of published estimator results.

## Materials and access

- **Public materials.**
- [Legacy scientific record `iv-ye-2024-genius-heteroskedastic-v1`](../../../../dgp-submissions/registry/drafts/iv-ye-2024-genius-heteroskedastic-v1.json); [preserved generator](../../../../dgp-submissions/registry/generators/iv-ye-2024-genius-heteroskedastic-v1.py). The archive path is recorded under `provenance.submission_file` and `implementation.source_archive`.
- [Legacy scientific record `iv-ye-2024-genius-heteroskedastic-v1-conflict-8dd1770580`](../../../../dgp-submissions/registry/drafts/iv-ye-2024-genius-heteroskedastic-v1-conflict-8dd1770580.json); [preserved generator](../../../../dgp-submissions/registry/generators/iv-ye-2024-genius-heteroskedastic-v1-conflict-8dd1770580.py). The archive path is recorded under `provenance.submission_file` and `implementation.source_archive`.

The old files, archives and entry points remain unchanged. These are existing disclosed simulation settings, not held-out test secrets. This migration links source publications and independently implemented archived code without redistributing article PDFs or author programs. Copyright remains with the original holders; repository inclusion does not grant additional permissions. Maintainers still review sharing and scientific acceptance before release.

- **Reproduction and protected materials.** In a credential-free working directory, extract the record's generator.py, truth.py and config.json from the linked archive. For each named scenario select `params=config["scenarios"][scenario]`, call `generate(config=params,n=128,seed=1729)` and `truth(config=params)`. Use Python with the archive's declared dependencies (NumPy for the PCG64 implementation). Record archive hashes and dependency versions; never pass the entire config to a single-scenario hook. Future held-out seeds/tables remain in a separate private review channel. The present check is generation and truth reproduction, not estimator performance or coverage.

### Exact frozen parameter material

The complete numerical vectors are incorporated by reference to the existing repository JSON records below. They are disclosed run settings, not protected or missing parameters. Reuse the exact numbers without redrawing from a seed; the source distributions above explain their provenance. This avoids duplicating large vectors in the summary.

| Record | SHA-256 of JSON | Exact location |
| --- | --- | --- |
| [iv-ye-2024-genius-heteroskedastic-v1](../../../../dgp-submissions/registry/drafts/iv-ye-2024-genius-heteroskedastic-v1.json) | `7c45440ccd66e94df031aa36511b3c131e6279f9aaeffe1401def79629b89283` | `scenarios[*].parameters`; select by `scenarios[*].id` in the mapping table |
| [iv-ye-2024-genius-heteroskedastic-v1-conflict-8dd1770580](../../../../dgp-submissions/registry/drafts/iv-ye-2024-genius-heteroskedastic-v1-conflict-8dd1770580.json) | `a1742c48bcf580cb8458a30c935ea23831978b8fa3853b9350f51b87228ea19a` | `scenarios[*].parameters`; select by `scenarios[*].id` in the mapping table |

From the repository root, extract every numeric setting deterministically:

```python
import json
from pathlib import Path
records = ['iv-ye-2024-genius-heteroskedastic-v1', 'iv-ye-2024-genius-heteroskedastic-v1-conflict-8dd1770580']
for record in records:
    data = json.loads(Path("dgp-submissions/registry/drafts", record + ".json").read_text())
    for scenario in data["scenarios"]:
        print(scenario["id"], scenario["parameters"])
```

`gamma`, `delta` and `alpha` each contain 100 coefficients ordered by $`j=1,\ldots,100`$. Gamma/delta are shared across four scenarios within each record, while alpha retains its exact cross-setting sharing. The conflict suffix identifies a different frozen vector set, not a discarded conflict.


**Migration reproduction check (2026-12-01).** All 8 archived scenario entries mapped to this proposal were rerun at n=128, seeds 1729 and 1730, using reviewed generator/truth code in separate temporary directories with a cleared environment and no credentials. Checks passed for observed-only schema, finite values, row counts, same-seed reproduction, different-seed change, unchanged configurations and agreement with the archived target values. Python 3.12.5, NumPy 2.5.5 and SciPy 1.18.1 were available; exact runtime versions and file hashes are retained in the migration evidence. No archived verify.py, author estimator or coverage experiment was executed. These checks are not independent-person scientific acceptance.
