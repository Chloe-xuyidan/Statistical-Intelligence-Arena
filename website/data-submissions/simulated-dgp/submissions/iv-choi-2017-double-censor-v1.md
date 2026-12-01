# IV estimation with left-censored exposure and right-censored outcome

## Research question

- **Primary domain.** `iv`
- **Keywords.** Double censoring; Continuous exposure; Truncated Gaussian covariates; Right-censored outcome
- **Question and intended use.** Estimate the target defined below from the observed table. This migrates an existing registry design as a teaching and evaluation candidate; the scenario-to-record mapping preserves the original submissions.
- **Behavior under test.** Compare a censoring-aware IV rank/estimating-equation procedure with naive 2SLS on censored values and complete-case 2SLS, clearly labeling the latter as potentially biased comparators.

## Study design and data source

- **Motivation and references.** [Choi, B. Y., Fine, J. P., and Brookhart, M. A. (2017). On two-stage estimation of structural instrumental variable models. Biometrika 104(4), 881-899. DOI 10.1093/biomet/asx056.](https://pmc.ncbi.nlm.nih.gov/articles/PMC5793491/) Source locator recorded in the archive: PMC author manuscript Section 4 Case 1B, equations (12)-(13) (Equation35.gif/Equation36.gif) and simulation parameter/censoring paragraph; Section 3.2 observed outcome min/event indicator, Section 3.3 left censoring sign reversal. Original equation GIFs visually read and saved in local source audit. No author software used; commit not applicable.
- **Source versus adaptation.** Preserve source Case 1B with equation 12/13 coefficients all one. Independent covariates are an explicit reading of source prose. The paper specifies target 20% censoring without endpoints; the numerical endpoints are the archived calibration, not published constants. Censor on the linear/log scale without exponentiation, clipping or deletion. The present migration checks the archived specification and implementation; prior source-audit statements remain archive evidence, not a new claim to have replicated the paper's experiments or independently verified every publication version.
- **Population and sampling.** Independent individuals; one row per person. Unless explicitly stated below, all draws are independent across rows. Proposed evaluation uses $`n=1000`$ and the reproduction smoke check uses n=128. These are evaluation/interface choices, not newly attributed source settings.

## DAG and identification

- **Variables and causal structure.** $`Z`$ is the pair of observed instruments `V1` and `V2`, and $`X`$ is the pair of observed confounders `W1` and `W2`, X_latent is source U. A and Y are latent true exposure/outcome on the linear or log-time scale. The observed pair $`A_{\mathrm{obs}}`$ uses `D_observed` and `D_exact`. The observed pair $`Y_{\mathrm{obs}}`$ uses `Y_observed` and `Y_event`. C_A and C_Y are unobserved censoring thresholds.
- **DAG edges.** `Z -> A, X -> A, X -> Y, X_latent -> A, X_latent -> Y, A -> Y, A -> A_obs, C_A -> A_obs, Y -> Y_obs, C_Y -> Y_obs`
- **Assumptions.** Consistency, no interference, instruments independent of the latent cause given X, and exclusion in the true outcome equation. Both censoring thresholds are independently sampled; censoring-aware identification must use the observation model. Treating censored values as exact exposure/outcome violates that model.

```mermaid
flowchart LR
  A["A (treatment)"]
  A_obs["A_obs (observed exposure pair)"]
  C_A["C_A (exposure censoring)"]
  C_Y["C_Y (outcome censoring)"]
  X["X (observed covariates)"]
  X_latent["X_latent (unobserved common cause)"]
  Y["Y (outcome)"]
  Y_obs["Y_obs (observed outcome pair)"]
  Z["Z (instrument)"]
  Z --> A
  X --> A
  X --> Y
  X_latent --> A
  X_latent --> Y
  A --> Y
  A --> A_obs
  C_A --> A_obs
  Y --> Y_obs
  C_Y --> Y_obs
```

## Variables and data-generating process

- **Variables and observed input.** $`Z`$ is the pair of observed instruments `V1` and `V2`, and $`X`$ is the pair of observed confounders `W1` and `W2`, X_latent is source U. A and Y are latent true exposure/outcome on the linear or log-time scale. The observed pair $`A_{\mathrm{obs}}`$ uses `D_observed` and `D_exact`. The observed pair $`Y_{\mathrm{obs}}`$ uses `Y_observed` and `Y_event`. C_A and C_Y are unobserved censoring thresholds. Methods receive only the observed columns, roles and target query. Latent quantities, potential outcomes and reference values are excluded from estimator inputs.
- **Draw order and scenarios.** Follow the equations in their displayed order. Every scenario below is retained; coefficients are fixed across replicated tables unless a draw level is explicitly given. Conditional Bernoulli draws use separate independent $`\mathrm{Uniform}(0,1)`$ innovations given their displayed parents; Normal laws use variance as their second argument.

### Structural equations

- **Structural parents.** `Z -> A, X -> A, X -> Y, X_latent -> A, X_latent -> Y, A -> Y, A -> A_obs, C_A -> A_obs, Y -> Y_obs, C_Y -> Y_obs`

```math
\begin{aligned}
Z_1,Z_2,X_1,X_2,X_{\rm latent}&\overset{\rm iid}{\sim}N(0,1)\mid[-2,2],\quad\epsilon_A,\epsilon_Y\overset{\rm iid}{\sim}N(0,1),\\
A&=1+Z_1+Z_2+X_1+X_2+X_{\rm latent}+\epsilon_A,\\
Y&=1+A+X_1+X_2+X_{\rm latent}+\epsilon_Y,\\
C_Y&\sim U(0,13.249945942133955),\quad C_A\sim U(-7,2.629814945797971),\\
A_{\rm obs}&=(\max(A,C_A),1\{A\geq C_A\}),\quad Y_{\rm obs}=(\min(Y,C_Y),1\{Y\leq C_Y\}).
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`i,n`$ | Independent individual index and sample size | $`i=1,\ldots,n`$. |
| $`Z_1,Z_2,X_1,X_2,X_{\rm latent}`$ | Truncated baseline roots | Independent $`N(0,1)`$ conditional on $`[-2,2]`$, not clipped; observed columns `V1`, `V2`, `W1` and `W2`, with latent U. |
| $`\epsilon_A,\epsilon_Y`$ | Independent disturbances | Independent standard Normal; independent of baseline and censoring roots. |
| $`A,Y,Y(a)`$ | True exposure/outcome and intervention response | Source D maps to A; $`Y(a)=1+a+X_1+X_2+X_{\mathrm{latent}}+\epsilon_Y`$; true A/Y never exported. |
| $`C_A,C_Y`$ | Independent censoring variables | Independent of each other and all other roots; uniform endpoints above, calibrated archive adaptation. |
| $`A_{\rm obs},Y_{\rm obs}`$ | Observed pairs | Values and binary exact/event indicators; eight observed columns in total. |
| $`\theta`$ | Structural coefficient | $`E[Y(a+1)-Y(a)]=1`$ on the source linear/log scale. |



The following table preserves all original scenario identifiers and their submitted reference values; the truth calculation below explains their interpretation.

| Legacy record | Scenario | Reference value |
| --- | --- | --- |
| `iv-choi-2017-double-censor-v1` | `source_case1b_calibrated` | 1.0 |

## Data-generating process and estimand

- **Estimand.** Population structural unit-change effect: $`\theta=E[Y(a+1)-Y(a)]=1`$ for the true exposure and linear/log-time outcome. This is not an effect on $`\exp(Y)`$ or on the censored observation.
- **Truth check.** Cancel shared terms under intervention. Censoring endpoints were calibrated in the archive by 8192-bin midpoint-quadrature/FFT convolution and root finding for 20% censoring; reproduce that calibration separately from the exact causal slope. The small sample need not show exactly 20% censoring. Exact algebraic values have no Monte Carlo error; floating-point rounding remains. Historical `report.json`/`verify.py` claims are not substituted for a fresh estimator evaluation.

## Benchmark comparison

- **Output and comparator.** Compare a censoring-aware IV rank/estimating-equation procedure with naive 2SLS on censored values and complete-case 2SLS, clearly labeling the latter as potentially biased comparators. Return one finite scalar estimate of the stated target and, optionally, a 95% interval. Use the same observed inputs and paired replicate tables for every method; do not select tuning parameters using the true target.
- **Scoring and replication.** Proposed, unexecuted plan: 1000 independently seeded tables per scenario at n=1000. Report bias, RMSE, finite-estimate counts and failure rates separately per scenario, with an equally weighted scenario summary only as a secondary result. For 95% intervals report coverage, mean length and Monte Carlo standard errors over valid intervals and the valid denominator. Missing/nonfinite outputs, exceptions and invalid intervals count as failures out of all attempted runs; never silently remove a scenario. This plan is an editorial addition and does not reproduce published Monte Carlo tables.

## Materials and access

- **Public materials.** [Legacy record `iv-choi-2017-double-censor-v1`](../../../../dgp-submissions/registry/drafts/iv-choi-2017-double-censor-v1.json) and [preserved generator](../../../../dgp-submissions/registry/generators/iv-choi-2017-double-censor-v1.py). The old records, entry points and archives are retained unchanged. This proposal restates the independently implemented probability laws and links the cited papers; it does not redistribute article PDFs or author programs. Source copyrights remain with their holders; archive inclusion is not a grant of a new license. Formal scientific acceptance and sharing review remain maintainer decisions.
- **Reproduction and protected materials.** Locate each record's original archive via `implementation.source_archive` and `provenance.submission_file` in its linked JSON. Extract its `generator.py`, `truth.py`, `config.json` and any local helper (such as `common.py`) into a separate credential-free directory. With Python and the package-declared NumPy/SciPy dependencies, load `config.json`, select one parameter object from `scenarios`, call `generate(config=params,n=128,seed=1729)` and `truth(config=params)`, and compare the observed schema and the calculation above. Repeat for every mapped scenario; do not pass the entire configuration to a single-scenario hook. Record dependency versions and archive hashes. Existing public example settings are reproducibility inputs; any future held-out seeds, tables and scoring references belong in the private review channel. No benchmark performance or coverage is claimed here.


**Migration reproduction check (2026-12-01).** All 1 archived scenario entries mapped to this proposal were rerun at n=128, seeds 1729 and 1730, using reviewed generator/truth code in separate temporary directories with a cleared environment and no credentials. Checks passed for observed-only schema, finite values, row counts, same-seed reproduction, different-seed change, unchanged configurations and agreement with the archived target values. Python 3.12.5, NumPy 2.5.5 and SciPy 1.18.1 were available; exact runtime versions and file hashes are retained in the migration evidence. No archived verify.py, author estimator or coverage experiment was executed. These checks are not independent-person scientific acceptance.
