# Average conditional Wald effect under an explicit binary causal completion

## Research question

- **Primary domain.** `iv`
- **Keywords.** Average conditional Wald; Odds product; Binary treatment; Sign-changing first stage
- **Question and intended use.** Estimate the target defined below from the observed table. This migrates an existing registry design as a teaching and evaluation candidate; the scenario-to-record mapping preserves the original submissions.
- **Behavior under test.** Compare an average conditional-Wald estimator using the supplied X with naive marginal Wald and outcome regression comparators; the conditional first-stage sign reversal makes population marginal ratios especially misleading.

## Study design and data source

- **Motivation and references.** [Wang, L. and Tchetgen Tchetgen, E. J. (2018). Bounded, efficient and multiply robust estimation of average treatment effects using instrumental variables. Journal of the Royal Statistical Society Series B, 80(3), 531-550. DOI: 10.1111/rssb.12262.](https://pmc.ncbi.nlm.nih.gov/articles/PMC6051728/) Source locator recorded in the archive: PMC author manuscript, PMCID PMC6051728 / NIHMS927773; Section 4.1 Proposition 2 Eqs.(6),(7); Section 5 opening paragraph and seven unnumbered simulation displays, following parameter paragraph and Table 2 caption. Section 3 Theorem 1 for causal conditions. HTML section/eq anchors, not inferred PDF page numbers.
- **Source versus adaptation.** Preserve Section 5 parameters and source conditional Bernoulli marginals, but explicitly add U independent of X and shared independent treatment/outcome threshold coupling. This algebraic completion is not author-specified and need not reproduce the source unreported joint potential-outcome law. Rationalized F retains the q=1 limit. The target is causal ATE of this completion, not an attribution that the paper specified the same SCM. The present migration checks the archived specification and implementation; prior source-audit statements remain archive evidence, not a new claim to have replicated the paper's experiments or independently verified every publication version.
- **Population and sampling.** Independent individuals; one row per person. Unless explicitly stated below, all draws are independent across rows. Proposed evaluation uses $`n=1000`$ and the reproduction smoke check uses n=128. These are evaluation/interface choices, not newly attributed source settings.

## DAG and identification

- **Variables and causal structure.** X is scalar source X2 (the intercept is implicit), Z the observed instrument, A source D and Y the binary outcome. X_latent is binary source U. All three threshold innovations remain internal.
- **DAG edges.** `X -> Z, X -> A, X -> Y, X_latent -> A, X_latent -> Y, Z -> A, A -> Y`
- **Assumptions.** Consistency, iid rows, exclusion and instrument independence conditional on X. The first stage $`d(X)`$ is nonzero on the two support intervals. The constructed outcome effect is $`t(X)`$ independent of U, supporting the average-Wald ATE interpretation. Probability support must be checked for this completion; no silent clipping is allowed.

```mermaid
flowchart LR
  A["A (treatment)"]
  X["X (observed covariates)"]
  X_latent["X_latent (unobserved common cause)"]
  Y["Y (outcome)"]
  Z["Z (instrument)"]
  X --> Z
  X --> A
  X --> Y
  X_latent --> A
  X_latent --> Y
  Z --> A
  A --> Y
```

## Variables and data-generating process

- **Variables and observed input.** X is scalar source X2 (the intercept is implicit), Z the observed instrument, A source D and Y the binary outcome. X_latent is binary source U. All three threshold innovations remain internal. Methods receive only the observed columns, roles and target query. Latent quantities, potential outcomes and reference values are excluded from estimator inputs.
- **Draw order and scenarios.** Follow the equations in their displayed order. Every scenario below is retained; coefficients are fixed across replicated tables unless a draw level is explicitly given. Conditional Bernoulli draws use separate independent $`\mathrm{Uniform}(0,1)`$ innovations given their displayed parents; Normal laws use variance as their second argument.

### Structural equations

- **Structural parents.** `X -> Z, X -> A, X -> Y, X_latent -> A, X_latent -> Y, Z -> A, A -> Y`

```math
\begin{aligned}
X&\sim U((-1,-0.5)\cup(0.5,1)),\quad X_{\rm latent}\sim\mathrm{Bernoulli}(1/2),\\
t(x)&=\tanh(0.1+0.5x),\quad d(x)=\tanh(-0.5x),\quad q_D(x)=e^{-0.5+x},\quad q_Y(x)=e^{-x},\\
B(d,q)&=q(2-d)+d,\quad F(d,q)=\frac{2q(1-d)}{B(d,q)+\sqrt{B(d,q)^2+4q(1-d)(1-q)}},\\
F(d,1)&=(1-d)/2,\quad r_D=F(d(X),q_D(X))+0.1(2X_{\rm latent}-1),\\
r_Y&=F(d(X)t(X),q_Y(X))+0.1(2X_{\rm latent}-1),\\
Z&=1\{\epsilon_Z<\mathrm{expit}(0.1-0.5X)\},\quad A(z)=1\{\epsilon_A\lt r_D+zd(X)\},\\
g_a&=r_Y-t(X)r_D+at(X),\quad Y(a)=1\{\epsilon_Y\lt g_a\},\quad A=A(Z),\quad Y=Y(A).
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`i,n,x,z,a`$ | Unit indices and intervention levels | $`i=1,\ldots,n`$; x on two intervals, combined density 1; z,a binary. |
| $`X,X_{\rm latent},\epsilon_Z,\epsilon_A,\epsilon_Y`$ | Independent root variables | X and X_latent independent; thresholds iid $`\mathrm{Uniform}(0,1)`$, independent of both. |
| $`t,d,q_D,q_Y`$ | Effect, first-stage contrast, odds products | Explicit functions above; source $`\alpha=(0.1,0.5)`$, $`\beta=(0,-0.5)`$, $`\eta=(-0.5,1)`$, $`\zeta=(0,-1)`$. |
| $`B,F,r_D,r_Y,g_a`$ | Stable inverse and conditional risks | Explicit formulas above; $`\kappa=0.1`$; $`F(d,1)`$ is the continuous limit. |
| $`Z,A(z),A,Y(a),Y`$ | Instrument, potentials and observations | Z propensity $`\mathrm{expit}(0.1-0.5X)`$, $`\mathrm{expit}(v)=1/(1+e^{-v})`$; source columns X2,Z,D,Y. |
| $`\theta`$ | Average conditional Wald/causal completion ATE | $`E[t(X)]`$ over density-one support. |



The following table preserves all original scenario identifiers and their submitted reference values; the truth calculation below explains their interpretation.

| Legacy record | Scenario | Reference value |
| --- | --- | --- |
| `iv-wang-2018-average-wald-v1` | `source_section5` | 0.08670199394664552 |

## Data-generating process and estimand

- **Estimand.** ATE in the declared causal completion: $`\theta=E[Y(1)-Y(0)]=E[t(X)]`$. It also equals the average conditional Wald ratio. Because $`d(x)`$ changes sign over X, a single global monotone-complier LATE interpretation is inappropriate.
- **Truth check.** Integrate $`\tanh(0.1+0.5x)`$ on both intervals, using antiderivative $`2\log\cosh(0.1+0.5x)`$, giving .08670199394664552. The completion gives $`E[Y\mid Z,X,U]=r_Y+Zdt`$ and $`E[Y(1)-Y(0)\mid X,U]=t`$. Independent numerical support diagnostics check treatment, outcome and g0/g1 probabilities throughout the intervals; they are numerical diagnostics rather than a formal interval proof. Never clip an invalid probability. Exact algebraic values have no Monte Carlo error; floating-point rounding remains. Historical `report.json`/`verify.py` claims are not substituted for a fresh estimator evaluation.

## Benchmark comparison

- **Output and comparator.** Compare an average conditional-Wald estimator using the supplied X with naive marginal Wald and outcome regression comparators; the conditional first-stage sign reversal makes population marginal ratios especially misleading. Return one finite scalar estimate of the stated target and, optionally, a 95% interval. Use the same observed inputs and paired replicate tables for every method; do not select tuning parameters using the true target.
- **Scoring and replication.** Proposed, unexecuted plan: 1000 independently seeded tables per scenario at n=1000. Report bias, RMSE, finite-estimate counts and failure rates separately per scenario, with an equally weighted scenario summary only as a secondary result. For 95% intervals report coverage, mean length and Monte Carlo standard errors over valid intervals and the valid denominator. Missing/nonfinite outputs, exceptions and invalid intervals count as failures out of all attempted runs; never silently remove a scenario. This plan is an editorial addition and does not reproduce published Monte Carlo tables.

## Materials and access

- **Public materials.** [Legacy record `iv-wang-2018-average-wald-v1`](../../../../dgp-submissions/registry/drafts/iv-wang-2018-average-wald-v1.json) and [preserved generator](../../../../dgp-submissions/registry/generators/iv-wang-2018-average-wald-v1.py). The old records, entry points and archives are retained unchanged. This proposal restates the independently implemented probability laws and links the cited papers; it does not redistribute article PDFs or author programs. Source copyrights remain with their holders; archive inclusion is not a grant of a new license. Formal scientific acceptance and sharing review remain maintainer decisions.
- **Reproduction and protected materials.** Locate each record's original archive via `implementation.source_archive` and `provenance.submission_file` in its linked JSON. Extract its `generator.py`, `truth.py`, `config.json` and any local helper (such as `common.py`) into a separate credential-free directory. With Python and the package-declared NumPy/SciPy dependencies, load `config.json`, select one parameter object from `scenarios`, call `generate(config=params,n=128,seed=1729)` and `truth(config=params)`, and compare the observed schema and the calculation above. Repeat for every mapped scenario; do not pass the entire configuration to a single-scenario hook. Record dependency versions and archive hashes. Existing public example settings are reproducibility inputs; any future held-out seeds, tables and scoring references belong in the private review channel. No benchmark performance or coverage is claimed here.


**Migration reproduction check (2026-12-01).** All 1 archived scenario entries mapped to this proposal were rerun at n=128, seeds 1729 and 1730, using reviewed generator/truth code in separate temporary directories with a cleared environment and no credentials. Checks passed for observed-only schema, finite values, row counts, same-seed reproduction, different-seed change, unchanged configurations and agreement with the archived target values. Python 3.12.5, NumPy 2.5.5 and SciPy 1.18.1 were available; exact runtime versions and file hashes are retained in the migration evidence. No archived verify.py, author estimator or coverage experiment was executed. These checks are not independent-person scientific acceptance.
