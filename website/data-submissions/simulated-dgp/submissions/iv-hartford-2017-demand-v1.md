# Raw-unit nonlinear demand with endogenous price

## Research question

- **Primary domain.** `iv`
- **Keywords.** Endogenous price; Nonlinear demand; Continuous exposure; Structural mean contrast
- **Question and intended use.** Estimate the target defined below from the observed table. This migrates an existing registry design as a teaching and evaluation candidate; the scenario-to-record mapping preserves the original submissions.
- **Behavior under test.** Compare regularized sieve/DeepIV response estimation with linear 2SLS and naive outcome regression, then standardize the fitted contrast over the known time/type population.

## Study design and data source

- **Motivation and references.** [Hartford, J., Lewis, G., Leyton-Brown, K. and Taddy, M. (2017). Deep IV: A Flexible Approach for Counterfactual Prediction. ICML, PMLR 70:1414-1423.](https://proceedings.mlr.press/v70/hartford17a.html) Source locator recorded in the archive: Published PDF p. 6, Section 4.1, simulation equations; experiments/data_generator.py lines 80-140 for psi, uniform customer type, rho=0.8 and code normalization.
- **Source versus adaptation.** Use main-paper raw-unit equations including +100. Author code omits +100 and scales the response before adding noise; this is not exact author-code reproduction. The uniform discrete S distribution and $`\rho=0.8`$ follow the archived code-based selection. Replace one-hot S by numeric category and select price 21 versus 20 as a scalar target; estimators should treat S as categorical. The present migration checks the archived specification and implementation; prior source-audit statements remain archive evidence, not a new claim to have replicated the paper's experiments or independently verified every publication version.
- **Population and sampling.** Independent individuals; one row per person. Unless explicitly stated below, all draws are independent across rows. Proposed evaluation uses $`n=1000`$ and the reproduction smoke check uses n=128. These are evaluation/interface choices, not newly attributed source settings.

## DAG and identification

- **Variables and causal structure.** X_T is observed time T, X_S is observed customer category S, Z is the observed cost instrument, A is source price P, and Y is demand. X_latent is the shared Gaussian V, not observed.
- **DAG edges.** `X_T -> A, X_T -> Y, X_S -> Y, Z -> A, X_latent -> A, X_latent -> Y, A -> Y`
- **Assumptions.** Consistency and no interference; Z independent of root confounder and outcome noise and excluded from Y conditional on treatment and X_T,X_S. Relevance depends on $`\psi(t)`$; its isolated zeros do not give a uniformly strong instrument. Nonparametric identification additionally requires injectivity/completeness in the fitted response class; relevance alone is insufficient.

```mermaid
flowchart LR
  A["A (treatment)"]
  X_S["X_S (latent principal stratum)"]
  X_T["X_T (observed time)"]
  X_latent["X_latent (unobserved common cause)"]
  Y["Y (outcome)"]
  Z["Z (instrument)"]
  X_T --> A
  X_T --> Y
  X_S --> Y
  Z --> A
  X_latent --> A
  X_latent --> Y
  A --> Y
```

## Variables and data-generating process

- **Variables and observed input.** X_T is observed time T, X_S is observed customer category S, Z is the observed cost instrument, A is source price P, and Y is demand. X_latent is the shared Gaussian V, not observed. Methods receive only the observed columns, roles and target query. Latent quantities, potential outcomes and reference values are excluded from estimator inputs.
- **Draw order and scenarios.** Follow the equations in their displayed order. Every scenario below is retained; coefficients are fixed across replicated tables unless a draw level is explicitly given. Conditional Bernoulli draws use separate independent $`\mathrm{Uniform}(0,1)`$ innovations given their displayed parents; Normal laws use variance as their second argument.

### Structural equations

- **Structural parents.** `X_T -> A, X_T -> Y, X_S -> Y, Z -> A, X_latent -> A, X_latent -> Y, A -> Y`

```math
\begin{aligned}
X_T&\sim U(0,10),\quad X_S\sim\mathrm{DiscreteUniform}\{1,\ldots,7\},\quad Z,X_{\rm latent},\epsilon_Y\overset{\rm iid}{\sim}N(0,1),\\
\psi(t)&=2[(t-5)^4/600+\exp\{-4(t-5)^2\}+t/10-2],\\
A&=25+(Z+3)\psi(X_T)+X_{\rm latent},\\
Y&=100+(10+A)X_S\psi(X_T)-2A+0.8X_{\rm latent}+0.6\epsilon_Y,\\
m(a,t,s)&=100+(10+a)s\psi(t)-2a.
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`i,n`$ | Individual row index and sample size | $`i=1,\ldots,n`$. |
| $`X_T,X_S,Z`$ | Observed time, customer type and instrument | Exported T,S,Z; all root draws mutually independent. |
| $`X_{\rm latent},\epsilon_Y`$ | Shared and outcome-only Gaussian roots | Independent standard Normal; source names V,W; residual correlation with price noise .8. |
| $`A,a,Y,Y(a)`$ | Price, intervention level and demand | Exported P,Y; Y(a) substitutes a in the outcome equation. |
| $`\psi,m`$ | Time function and structural mean | Explicit formulas above; no sample centering/scaling. |
| $`a_L,a_H,\theta`$ | Price query and mean contrast | $`a_L=20,\ a_H=21`$; $`\theta=E[m(21,X_T,X_S)-m(20,X_T,X_S)]`$. |



The single scenario fixes the price and outcome disturbance correlation at 0.8 as specified above. Prices 20 and 21 select the scoring contrast and do not enter the sampling equations.

| Legacy record | Scenario | Reference value |
| --- | --- | --- |
| `iv-hartford-2017-demand-v1` | `paper_raw_rho08` | -11.624351792971128 |

## Data-generating process and estimand

- **Estimand.** Population structural mean contrast: $`\theta=E[Y(21)-Y(20)]`$ in raw demand units, averaging the stated time and customer distribution.
- **Truth check.** The contrast is $`E[X_S\psi(X_T)-2]=4\int_0^{10}\psi(t)dt/10-2=-11.624351792971128`$. Independently integrate the two means using increasing Gauss–Legendre orders. Exact algebraic values have no Monte Carlo error; floating-point rounding remains. Historical `report.json`/`verify.py` claims are not substituted for a fresh estimator evaluation.

## Benchmark comparison

- **Output and comparator.** Compare regularized sieve/DeepIV response estimation with linear 2SLS and naive outcome regression, then standardize the fitted contrast over the known time/type population. Return one finite scalar estimate of the stated target and, optionally, a 95% interval. Use the same observed inputs and paired replicate tables for every method; do not select tuning parameters using the true target.
- **Scoring and replication.** Proposed, unexecuted plan: 1000 independently seeded tables per scenario at n=1000. Report bias, RMSE, finite-estimate counts and failure rates separately per scenario, with an equally weighted scenario summary only as a secondary result. For 95% intervals report coverage, mean length and Monte Carlo standard errors over valid intervals and the valid denominator. Missing/nonfinite outputs, exceptions and invalid intervals count as failures out of all attempted runs; never silently remove a scenario. This plan is an editorial addition and does not reproduce published Monte Carlo tables.

## Materials and access

- **Public materials.** [Legacy record `iv-hartford-2017-demand-v1`](../../../../dgp-submissions/registry/drafts/iv-hartford-2017-demand-v1.json) and [preserved generator](../../../../dgp-submissions/registry/generators/iv-hartford-2017-demand-v1.py). The old records, entry points and archives are retained unchanged. This proposal restates the independently implemented probability laws and links the cited papers; it does not redistribute article PDFs or author programs. Source copyrights remain with their holders; archive inclusion is not a grant of a new license. Formal scientific acceptance and sharing review remain maintainer decisions.
- **Reproduction and protected materials.** Locate each record's original archive via `implementation.source_archive` and `provenance.submission_file` in its linked JSON. Extract its `generator.py`, `truth.py`, `config.json` and any local helper (such as `common.py`) into a separate credential-free directory. With Python and the package-declared NumPy/SciPy dependencies, load `config.json`, select one parameter object from `scenarios`, call `generate(config=params,n=128,seed=1729)` and `truth(config=params)`, and compare the observed schema and the calculation above. Repeat for every mapped scenario; do not pass the entire configuration to a single-scenario hook. Record dependency versions and archive hashes. Existing public example settings are reproducibility inputs; any future held-out seeds, tables and scoring references belong in the private review channel. No benchmark performance or coverage is claimed here.


**Migration reproduction check (2026-12-01).** All 1 archived scenario entries mapped to this proposal were rerun at n=128, seeds 1729 and 1730, using reviewed generator/truth code in separate temporary directories with a cleared environment and no credentials. Checks passed for observed-only schema, finite values, row counts, same-seed reproduction, different-seed change, unchanged configurations and agreement with the archived target values. Python 3.12.5, NumPy 2.5.5 and SciPy 1.18.1 were available; exact runtime versions and file hashes are retained in the migration evidence. No archived verify.py, author estimator or coverage experiment was executed. These checks are not independent-person scientific acceptance.
