# Binary conditional complier effects parameterized by an odds product

## Research question

- **Primary domain.** `iv`
- **Keywords.** Conditional LATE; Odds product; Binary outcome; Principal strata
- **Question and intended use.** Estimate the target defined below from the observed table. This migrates an existing registry design as a teaching and evaluation candidate; the scenario-to-record mapping preserves the original submissions.
- **Behavior under test.** Compare a correctly specified conditional LATE odds-product likelihood/estimating-equation estimator with a conditional-Wald curve fit, reporting the atanh slope rather than an averaged effect.

## Study design and data source

- **Motivation and references.** [Wang, L., Zhang, Y., Richardson, T. S., and Robins, J. M. (2021). Estimation of local treatment effects under the binary instrumental variable model. Biometrika 108(4), 881-894. DOI 10.1093/biomet/asab003.](https://arxiv.org/abs/2007.14458v2) Source locator: See the linked legacy record for source-version and equation locations; the explicit operational settings and adaptations below define this proposal.
- **Source versus adaptation.** Merge binary-late and binary-complier-odds records as two implementations of the same additive Section 5 law: the first uses categorical inverse CDF and closed-form f0, the second principal strata and bounded bisection. Preserve both IDs/provenance; they are not two independent scientific scenarios. Coefficients $`\alpha=(0,-1)`$, all $`\beta_\phi=(-0.4,0.8)`$, $`\eta=(-0.4,1)`$, $`\gamma=(0.1,-1)`$ are identical. Only the additive branch is represented; fitting misspecification is not a new data law. The present migration checks the archived specification and implementation; prior source-audit statements remain archive evidence, not a new claim to have replicated the paper's experiments or independently verified every publication version.
- **Population and sampling.** Independent individuals; one row per person. Unless explicitly stated below, all draws are independent across rows. Proposed evaluation uses $`n=1000`$ and the reproduction smoke check uses n=128. These are evaluation/interface choices, not newly attributed source settings.

## DAG and identification

- **Variables and causal structure.** X is an observed scalar covariate (column X or x), Z the binary instrument, A source D, Y the binary outcome. S is latent compliance type CO/AT/NT. The categorical sampler integrates S out; the DAG describes a compatible principal-stratum model for the same observed law.
- **DAG edges.** `X -> Z, X -> S, X -> Y, Z -> A, S -> A, S -> Y, A -> Y`
- **Assumptions.** Conditional instrument independence, exclusion, consistency, monotonic compliance with no defiers and positive $`c(x)`$. The categorical representation specifies an observed law compatible with the principal strata; it does not uniquely identify the complete joint potential-outcome distribution of AT and NT.

```mermaid
flowchart LR
  A["A (treatment)"]
  S["S (latent principal stratum)"]
  X["X (observed covariates)"]
  Y["Y (outcome)"]
  Z["Z (instrument)"]
  X --> Z
  X --> S
  X --> Y
  Z --> A
  S --> A
  S --> Y
  A --> Y
```

## Variables and data-generating process

- **Variables and observed input.** X is an observed scalar covariate (column X or x), Z the binary instrument, A source D, Y the binary outcome. S is latent compliance type CO/AT/NT. The categorical sampler integrates S out; the DAG describes a compatible principal-stratum model for the same observed law. Methods receive only the observed columns, roles and target query. Latent quantities, potential outcomes and reference values are excluded from estimator inputs.
- **Draw order and scenarios.** Follow the equations in their displayed order. Every scenario below is retained; coefficients are fixed across replicated tables unless a draw level is explicitly given. Conditional Bernoulli draws use separate independent $`\mathrm{Uniform}(0,1)`$ innovations given their displayed parents; Normal laws use variance as their second argument.

### Structural equations

- **Structural parents.** `X -> Z, X -> S, X -> Y, Z -> A, S -> A, S -> Y, A -> Y`

```math
\begin{aligned}
X&\sim U(-1,1),\quad Z\mid X=x\sim\mathrm{Bernoulli}(\mathrm{expit}(0.1-x)),\\
q(x)&=\mathrm{expit}(-0.4+0.8x),\quad \delta(x)=\tanh(-x),\quad r(x)=\exp(-0.4+x),\\
(c,a_*,n_*)&=(q,(1-q)q,(1-q)^2),\quad P(S=\mathrm{CO},\mathrm{AT},\mathrm{NT}\mid x)=(c,a_*,n_*),\\
f_0&=\frac{2r(1-\delta)}{r(2-\delta)+\delta+\sqrt{\delta^2(r-1)^2+4r}},\quad f_1=f_0+\delta,\\
A&=Z\; (S=\mathrm{CO}),\quad A=1\;(S=\mathrm{AT}),\quad A=0\;(S=\mathrm{NT}),\\
Y\mid x,S,A&\sim\mathrm{Bernoulli}\!\left(1\{S=\mathrm{CO}\}f_A+1\{S\ne\mathrm{CO}\}q\right),\\
p_0&=(n_*(1-q)+c(1-f_0),n_*q+cf_0,a_*(1-q),a_*q),\\
p_1&=(n_*(1-q),n_*q,a_*(1-q)+c(1-f_1),a_*q+cf_1),\\
(A,Y)\mid x,Z=z&\sim\mathrm{Categorical}(p_z),\quad\text{cells }(00,01,10,11).
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`i,n,x,z`$ | Rows, sample size and covariate/instrument levels | $`i=1,\ldots,n`$; $`x\in(-1,1)`$; $`z\in\{0,1\}`$. |
| $`X,Z,S,A,Y`$ | Baseline, instrument, stratum, treatment, outcome | Only X/x,Z,D,Y observed; latent S not exported. A source D. |
| $`q,c,a_*,n_*`$ | Common nuisance and stratum probabilities | Explicit functions above; $`c+a_*+n_*=1`$; all four source phi functions equal q. |
| $`\delta,r,f_0,f_1`$ | Conditional complier contrast, odds product and risks | $`f_1-f_0=\delta`$; $`f_0f_1/[(1-f_0)(1-f_1)]=r`$; formulas above. |
| $`p_0,p_1`$ | Conditional observed joint law | Four cells ordered $`(A,Y)=(0,0),(0,1),(1,0),(1,1)`$; alternative sampler, not a second sequential draw after S. |
| $`\mathrm{expit},\alpha_0,\alpha_1`$ | Logistic link and complier-curve coefficients | $`\mathrm{expit}(v)=1/(1+e^{-v})`$; $`\delta(x)=\tanh(\alpha_0+\alpha_1x)`$; $`\alpha_0=0,\ \alpha_1=-1`$. |



Both archives implement the conditional law above. The `binary-late` archive stores four identical nuisance coefficient pairs, each (-0.4, 0.8). The `binary-complier-odds` archive stores this pair once. Both use the same covariate support and target coefficient.

| Legacy record | Scenario | Reference value |
| --- | --- | --- |
| `iv-wang-2021-binary-complier-odds-v1` | `source_additive` | -1.0 |
| `iv-wang-2021-binary-late-v1` | `source_additive` | -1.0 |

## Data-generating process and estimand

- **Estimand.** Conditional LATE curve coefficient: $`\theta=\alpha_1=-1`$ in $`E[Y(1)-Y(0)\mid S=\mathrm{CO},X=x]=\tanh(\alpha_0+\alpha_1x)`$, with $`\alpha_0=0`$. This scalar is neither a risk difference itself nor the marginal LATE.
- **Truth check.** First stage is $`c(x)`$, reduced form $`c(x)\delta(x)`$. Invert the conditional Wald ratio by atanh; its slope is -1. Verify the closed form by independently solving the odds-product equation on $`[\max(0,-\delta),\min(1,1-\delta)]`$. Expanding the strata mixture yields exactly p0,p1, proving the two archived implementations share this observed law and target. Exact algebraic values have no Monte Carlo error; floating-point rounding remains. Historical `report.json`/`verify.py` claims are not substituted for a fresh estimator evaluation.

## Benchmark comparison

- **Output and comparator.** Compare a correctly specified conditional LATE odds-product likelihood/estimating-equation estimator with a conditional-Wald curve fit, reporting the atanh slope rather than an averaged effect. Return one finite scalar estimate of the stated target and, optionally, a 95% interval. Use the same observed inputs and paired replicate tables for every method; do not select tuning parameters using the true target.
- **Scoring and replication.** Proposed, unexecuted plan: 1000 independently seeded tables per scenario at n=1000. Report bias, RMSE, finite-estimate counts and failure rates separately per scenario, with an equally weighted scenario summary only as a secondary result. For 95% intervals report coverage, mean length and Monte Carlo standard errors over valid intervals and the valid denominator. Missing/nonfinite outputs, exceptions and invalid intervals count as failures out of all attempted runs; never silently remove a scenario. This plan is an editorial addition and does not reproduce published Monte Carlo tables.

## Materials and access

- **Public materials.** [Legacy record `iv-wang-2021-binary-complier-odds-v1`](../../../../dgp-submissions/registry/drafts/iv-wang-2021-binary-complier-odds-v1.json) and [preserved generator](../../../../dgp-submissions/registry/generators/iv-wang-2021-binary-complier-odds-v1.py). [Legacy record `iv-wang-2021-binary-late-v1`](../../../../dgp-submissions/registry/drafts/iv-wang-2021-binary-late-v1.json) and [preserved generator](../../../../dgp-submissions/registry/generators/iv-wang-2021-binary-late-v1.py). The old records, entry points and archives are retained unchanged. This proposal restates the independently implemented probability laws and links the cited papers; it does not redistribute article PDFs or author programs. Source copyrights remain with their holders; archive inclusion is not a grant of a new license. Formal scientific acceptance and sharing review remain maintainer decisions.
- **Reproduction and protected materials.** Locate each record's original archive via `implementation.source_archive` and `provenance.submission_file` in its linked JSON. Extract its `generator.py`, `truth.py`, `config.json` and any local helper (such as `common.py`) into a separate credential-free directory. With Python and the package-declared NumPy/SciPy dependencies, load `config.json`, select one parameter object from `scenarios`, call `generate(config=params,n=128,seed=1729)` and `truth(config=params)`, and compare the observed schema and the calculation above. Repeat for every mapped scenario; do not pass the entire configuration to a single-scenario hook. Record dependency versions and archive hashes. Existing public example settings are reproducibility inputs; any future held-out seeds, tables and scoring references belong in the private review channel. No benchmark performance or coverage is claimed here.


**Migration reproduction check (2026-12-01).** All 2 archived scenario entries mapped to this proposal were rerun at n=128, seeds 1729 and 1730, using reviewed generator/truth code in separate temporary directories with a cleared environment and no credentials. Checks passed for observed-only schema, finite values, row counts, same-seed reproduction, different-seed change, unchanged configurations and agreement with the archived target values. Python 3.12.5, NumPy 2.5.5 and SciPy 1.18.1 were available; exact runtime versions and file hashes are retained in the migration evidence. No archived verify.py, author estimator or coverage experiment was executed. These checks are not independent-person scientific acceptance.
