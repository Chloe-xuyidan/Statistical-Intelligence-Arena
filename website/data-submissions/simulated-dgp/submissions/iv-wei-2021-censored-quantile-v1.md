# Censored complier log-survival quantile effects

## Research question

- **Primary domain.** `iv`
- **Keywords.** Censored survival; Complier quantile effect; Noncompliance; Log survival
- **Question and intended use.** Estimate the target defined below from the observed table. This migrates an existing registry design as a teaching and evaluation candidate; the scenario-to-record mapping preserves the original submissions.
- **Behavior under test.** Compare censoring-aware IV complier quantile estimation with a censored quantile model that ignores compliance. Both use the same observed follow-up and event indicators; latent strata cannot be given as features.

## Study design and data source

- **Motivation and references.** [Wei B, Peng L, Zhang MJ, Fine JP (2021). Estimation of causal quantile effects with a binary instrumental variable and censored data. JRSS-B 83(3):559–578. DOI:10.1111/rssb.12431.](https://academic.oup.com/jrsssb/article/83/3/559/7056039) Source locator: See the linked legacy record for source-version and equation locations; the explicit operational settings and adaptations below define this proposal.
- **Source versus adaptation.** Keep original G/H scenarios because their censoring endpoints are specified; A/B only state approximate censoring and are outside this record. The scalar interface selects the original quantile target at .5. New RNG, no claim to reproduce quantile regression or bootstrap coverage. The present migration checks the archived specification and implementation; prior source-audit statements remain archive evidence, not a new claim to have replicated the paper's experiments or independently verified every publication version.
- **Population and sampling.** Independent individuals; one row per person. Unless explicitly stated below, all draws are independent across rows. Proposed evaluation uses $`n=1000`$ and the reproduction smoke check uses n=128. These are evaluation/interface choices, not newly attributed source settings.

## DAG and identification

- **Variables and causal structure.** $`X`$ contains observed covariates `X1` and `X2`, Z source V, A source D, latent stratum S, latent event time T and censoring time C. $`Y=(W,E)`$ is the observed follow-up/event pair. The requested effect is on log T, not on observed W.
- **DAG edges.** `X -> Z, X -> T, X -> C, Z -> A, S -> A, S -> T, A -> T, T -> Y, C -> Y`
- **Assumptions.** Conditional random encouragement independent of potential event times and stratum given X; monotonicity and exclusion. Censoring is independent of event time given X. Quantile identification must account for censoring and isolate compliers; marginal uncensored quantile regression does neither.

```mermaid
flowchart LR
  A["A (treatment)"]
  C["C (censoring time)"]
  S["S (latent principal stratum)"]
  T["T (latent event time)"]
  X["X (observed covariates)"]
  Y["Y (outcome)"]
  Z["Z (instrument)"]
  X --> Z
  X --> T
  X --> C
  Z --> A
  S --> A
  S --> T
  A --> T
  T --> Y
  C --> Y
```

## Variables and data-generating process

- **Variables and observed input.** $`X`$ contains observed covariates `X1` and `X2`, Z source V, A source D, latent stratum S, latent event time T and censoring time C. $`Y=(W,E)`$ is the observed follow-up/event pair. The requested effect is on log T, not on observed W. Methods receive only the observed columns, roles and target query. Latent quantities, potential outcomes and reference values are excluded from estimator inputs.
- **Draw order and scenarios.** Follow the equations in their displayed order. Every scenario below is retained; coefficients are fixed across replicated tables unless a draw level is explicitly given. Conditional Bernoulli draws use separate independent $`\mathrm{Uniform}(0,1)`$ innovations given their displayed parents; Normal laws use variance as their second argument.

### Structural equations

- **Structural parents.** `X -> Z, X -> T, X -> C, Z -> A, S -> A, S -> T, A -> T, T -> Y, C -> Y`

```math
\begin{aligned}
X_1&\sim U(0,1),\quad X_2\sim\mathrm{Bernoulli}(1/2),\quad P(S=\mathrm{CO},\mathrm{AT},\mathrm{NT})=(2/3,1/6,1/6),\\
\epsilon_Z,\epsilon_T&\overset{\rm iid}{\sim}N(0,0.25),\quad u\sim U(0,1),\quad Z\mid X,\epsilon_Z\sim\mathrm{Bernoulli}(\mathrm{expit}(0.1X_2+X_1^2+X_1X_2+\epsilon_Z)),\\
A&=Z\;(\mathrm{CO}),\quad A=1\;(\mathrm{AT}),\quad A=0\;(\mathrm{NT}),\\
\log T_{G,\mathrm{CO}}&=-0.2X_1-0.3X_2+0.5A+\log\{-\log(1-u)\},\\
\log T_{H,\mathrm{CO}}&=-0.2X_1-0.3X_2+\log u+0.5e^{0.3u}A,\\
\log T_{\mathrm{nonCO}}&=-0.1X_1-0.2X_2+0.2A+\epsilon_T,\\
C&=\epsilon_C+X_2,\quad\epsilon_C\sim U(0,b),\quad b_G=2.2,\ b_H=1.4,\\
Y&=(W,E)=(\min(T,C),1\{T\leq C\}).
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`i,n,X_1,X_2,S`$ | Units, observed covariates and latent strata | Independent root draws; stratum proportions fixed above. |
| $`\epsilon_Z,\epsilon_T,u,\epsilon_C`$ | Independent unit disturbances | Mutually independent and independent of X,S; laws above; $`\mathrm{expit}(v)=1/(1+e^{-v})`$. |
| $`Z,A,T,C,W,E`$ | Encouragement, treatment, event/censor times and observations | Export X1,X2,V,D,W,E only; T is exponentiated from the selected log-time equation. |
| $`G,H,b`$ | Fixed source scenarios | G $`b=2.2`$, H $`b=1.4`$; only one complier response per scenario; noncomplier equation shared. |
| $`\tau,\theta,Q_\tau`$ | Quantile index, effect and quantile operator | $`\tau=0.5`$; $`\theta=Q_\tau(\log T(1)\mid \mathrm{CO},X)-Q_\tau(\log T(0)\mid \mathrm{CO},X)`$. |



The two settings change both the complier log-time equation and the censoring distribution. The shared quantile index 0.5 is the scoring query for both settings.

| Legacy record | Scenario | Complier log-time model | Censoring noise upper endpoint $`b`$ | Reference value |
| --- | --- | --- | --- | --- |
| `iv-wei-2021-censored-quantile-v1` | `source_G` | G | 2.2 | 0.5 |
| `iv-wei-2021-censored-quantile-v1` | `source_H` | H | 1.4 | 0.5809171213641415 |

## Data-generating process and estimand

- **Estimand.** Conditional complier quantile causal effect (CQCE): the median contrast on the log-survival scale. $`\theta=Q_{.5}(\log T(1)\mid S=CO,X)-Q_{.5}(\log T(0)\mid S=CO,X)`$. It is constant in X but differs across G/H.
- **Truth check.** Monotonicity in u lets quantiles be obtained by substitution $`u=\tau`$. G gives .5; H gives $`0.5\exp(0.15)\approx0.5809171213641415`$. Independent numerical CDF inversion can verify both; the population ATE is not this quantile contrast. Exact algebraic values have no Monte Carlo error; floating-point rounding remains. Historical `report.json`/`verify.py` claims are not substituted for a fresh estimator evaluation.

## Benchmark comparison

- **Output and comparator.** Compare censoring-aware IV complier quantile estimation with a censored quantile model that ignores compliance. Both use the same observed follow-up and event indicators; latent strata cannot be given as features. Return one finite scalar estimate of the stated target and, optionally, a 95% interval. Use the same observed inputs and paired replicate tables for every method; do not select tuning parameters using the true target.
- **Scoring and replication.** Proposed, unexecuted plan: 1000 independently seeded tables per scenario at n=1000. Report bias, RMSE, finite-estimate counts and failure rates separately per scenario, with an equally weighted scenario summary only as a secondary result. For 95% intervals report coverage, mean length and Monte Carlo standard errors over valid intervals and the valid denominator. Missing/nonfinite outputs, exceptions and invalid intervals count as failures out of all attempted runs; never silently remove a scenario. This plan is an editorial addition and does not reproduce published Monte Carlo tables.

## Materials and access

- **Public materials.** [Legacy record `iv-wei-2021-censored-quantile-v1`](../../../../dgp-submissions/registry/drafts/iv-wei-2021-censored-quantile-v1.json) and [preserved generator](../../../../dgp-submissions/registry/generators/iv-wei-2021-censored-quantile-v1.py). The old records, entry points and archives are retained unchanged. This proposal restates the independently implemented probability laws and links the cited papers; it does not redistribute article PDFs or author programs. Source copyrights remain with their holders; archive inclusion is not a grant of a new license. Formal scientific acceptance and sharing review remain maintainer decisions.
- **Reproduction and protected materials.** Locate each record's original archive via `implementation.source_archive` and `provenance.submission_file` in its linked JSON. Extract its `generator.py`, `truth.py`, `config.json` and any local helper (such as `common.py`) into a separate credential-free directory. With Python and the package-declared NumPy/SciPy dependencies, load `config.json`, select one parameter object from `scenarios`, call `generate(config=params,n=128,seed=1729)` and `truth(config=params)`, and compare the observed schema and the calculation above. Repeat for every mapped scenario; do not pass the entire configuration to a single-scenario hook. Record dependency versions and archive hashes. Existing public example settings are reproducibility inputs; any future held-out seeds, tables and scoring references belong in the private review channel. No benchmark performance or coverage is claimed here.


**Migration reproduction check (2026-12-01).** All 2 archived scenario entries mapped to this proposal were rerun at n=128, seeds 1729 and 1730, using reviewed generator/truth code in separate temporary directories with a cleared environment and no credentials. Checks passed for observed-only schema, finite values, row counts, same-seed reproduction, different-seed change, unchanged configurations and agreement with the archived target values. Python 3.12.5, NumPy 2.5.5 and SciPy 1.18.1 were available; exact runtime versions and file hashes are retained in the migration evidence. No archived verify.py, author estimator or coverage experiment was executed. These checks are not independent-person scientific acceptance.
