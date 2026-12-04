# Jiang et al. (2017): survival-probability ATE under a logistic transformation model

## Research question

- **Primary domain.** ate
- **Keywords.** Survival probability; Censoring; Logistic transformation; ATE
- **Question and intended use.** Can an estimator recover the population difference in survival probability through time 2 from the censored observational table? Candidate for evaluation; scientific review pending.
- **Behavior under test.** Use the specified transformation and treatment/censoring laws while estimating the probability-scale intervention contrast.

## Study design and data source

- **Motivation and references.** [Jiang, R., Lu, W., Song, R. and Davidian, M. (2017). On Estimation of Optimal Treatment Regimes for Maximizing t-Year Survival Probabilities. Journal of the Royal Statistical Society Series B 79(4), 1165–1185. DOI 10.1111/rssb.12201](https://doi.org/10.1111/rssb.12201). Actual reading: Version of record, 21-page publisher PDF read remotely (journal 1165–1185), with official PMC5624740 HTML also consulted. No local PDF hash is claimed.. VOR Section 5, PDF p.9 / journal p.1173: first single-decision simulation paragraph and its unnumbered transformation, assignment and censoring equations. Continuation PDF p.10 / journal p.1174 gives n=250/500 and t=1/2. The source transformation is log(exp(s)-1)-2, not log(s).
- **Population and sampling.** Independent people. Source n=250 or 500 and time points 1 or 2; proposed benchmark n=500, t=2. Only the source single-decision mechanism is selected.
- **Adaptations.** Retain the source single-decision equations but target population survival-probability ATE, P(T(1)>2)-P(T(0)>2), instead of the optimal-regime value. Explicitly complete the source logistic-error family with location 0 and scale 1; no claim of recovering this choice from original author code. Solve C0 for the source 15% marginal censoring condition under the actual observational allocation, compare 64/96 quadrature orders, and fix the result in config. Export Y=min(T,C,2), Delta=I(min(T,2)<=C), retaining observation information and withholding T,C. Use an independent NumPy implementation and collector seed.

## DAG and identification

- **Variables and causal structure.** Observed baseline X, observational treatment A, latent failure T and censoring C, observed follow-up Y and effective observation indicator Delta. The horizon is fixed metadata.
- **DAG edges.** `X -> A, X -> T, A -> T, T -> Y, C -> Y, T -> Delta, C -> Delta`
- **Assumptions.** Consistency and no interference; iid persons; Conditional treatment exchangeability given X; Independent censoring conditional onA,X; C0>2 gives positive follow-up probability throughsource time2.

```mermaid
flowchart LR
  X["X (baseline)"] --> A["A (treatment)"]
  X --> T["T (latent survival)"]
  A --> T
  T --> Y["Y (observed follow-up)"]
  C["C (latent censoring)"] --> Y
  T --> Delta["Delta (observed through horizon)"]
  C --> Delta
```

## Variables and data-generating process

- **Variables and observed input.** Return exactly X1,X2,A,Y,Delta. Y is censored follow-up. The horizon 2 is shared metadata; latent failure/censoring times, noise, oracle probabilities and potential outcomes are withheld.
- **Observed table schema.** The exact exported columns are `X1`, `X2` (covariate; float; schema bounds [-2, 2]); `A` (treatment; binary; schema bounds [0, 1]); `Y` (outcome; float; schema bounds [0, 2]); `Delta` (observation_indicator; binary; schema bounds [0, 1]). Bounds here are validation limits; endpoint and atom conventions follow the sampling equations. All methods receive this same observed table; no additional latent or oracle columns are provided. The graph node X groups the baseline coordinates X1 onward; coordinate subscripts in the equations map to those numbered columns.
- **Draw order and scenarios.** Draw independent baseline X, conditional treatment A, independent standard logistic noise, and failure time T from the inverse transformation. Draw independent C~Uniform(0,C0), then form Y and Delta. One logistic-error family with the source 15% censoring calibration. Censoring-rate, sample-size and horizon variants are not counted as new families.

### Structural equations

- **Structural parents.** `X -> A, X -> T, A -> T, T -> Y, C -> Y, T -> Delta, C -> Delta`

```math
X_{i1},X_{i2}\overset{\mathrm{ind}}\sim\mathrm{Uniform}(-2,2),\quad A_i\mid X_i\sim\mathrm{Bernoulli}\{\mathrm{expit}(X_{i1}-0.5X_{i2})\}.
```

```math
\epsilon_i\sim\mathrm{Logistic}(0,1),\quad\eta_a(x)=-0.5x_1+a(x_1-x_2),\quad T_i=\log[1+\exp\{2+\eta_{A_i}(X_i)+\epsilon_i\}].
```

```math
C_i\sim\mathrm{Uniform}(0,C_0),\quad P(C_i\lt{}T_i)=0.15,\quad Y_i=\min(T_i,C_i,2),\quad\Delta_i=\mathbf{1}\{\min(T_i,2)\le C_i\}.
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`i,n`$ | Person and sample size | Independent people; source n=250/500, proposed n=500. |
| $`X_i,x`$ | Observed baseline and value | Independent Uniform(-2,2) coordinates X1,X2. |
| $`A_i,a,\eta_a`$ | Assignment, intervention and location | Source propensity above; a=1 versus 0; eta_a=-0.5*x1+a*(x1-x2). |
| $`\epsilon_i`$ | Latent error | Logistic location 0, scale 1 (explicit completion); variance pi^2/3. |
| $`T_i,C_i,C_0`$ | Failure, censoring and upper bound | T from the inverse transformation; independent uniform C; C0=17.82503762048797 solves 15% marginal censoring under the declared standard-logistic completion; this is a calibrated collector value, not a quoted source constant. |
| $`Y_i,\Delta_i`$ | Observed follow-up and indicator | Administrative horizon 2; Delta uses <= including ties. |
| $`\theta,\mathrm{expit}`$ | ATE and logistic function | P(T(1)>2)-P(T(0)>2); expit(z)=1/(1+exp(-z)). |
| $`X_{ij},x_j,t`$ | Baseline coordinates and survival time argument | j=1,2; x_j maps to Xj; t>=0 is in the same units as T,C,Y; target time is2. |


Independent people and independent X coordinates. Assignment uniforms, logistic noises and censoring uniforms are mutually independent and independent of baseline X. Standard logistic noise has location 0, scale 1 and variance pi^2/3. C0 is calibrated using the observational treatment mixture.

## Data-generating process and estimand

- **Estimand.** ATE on survival-probability scale at t=2. $`E[\mathbf{1}\{T(1)\gt{}2\}-\mathbf{1}\{T(0)\gt{}2\}]`$ over the independentUniform[-2,2]^2 population; intervention1versus0. Not unrestricted mean survival or optimal policy value.
- **Truth check.** Conditional survival is S_a(t|x)=expit(eta_a(x)-log(expm1(t))+2). Integrate S_1-S_0 over Uniform[-2,2]^2 using 64- and 96-point tensor Gauss–Legendre quadrature. The reported error is empirical convergence, not a rigorous bound. Verification integrates X2 analytically and X1 by composite Simpson. Check the separate semi-analytic Simpson target, the exact zero ATE at the symmetry time log(1+exp(2)), observable follow-up survival, baseline moments, assignment and the administrative observation mask. Source equations and the declared standard-logistic completion are shared; original-code replay and estimator coverage are not claimed. Also compare the delivered law’s optimal-regime survival with the source rounded Monte Carlo value0.672 at t2; this is corroboration, not exact scale identification.

## Benchmark comparison

- **Output and comparator.** Return scalar survival-probability ATE at time 2. Proposed comparator: a censor-aware survival S-learner and IPCW augmented regression, both using only X,A,Y,Delta and horizon metadata. No oracle failure times are supplied; fitting is not executed.
- **Scoring and replication.** Proposed only, not executed: 500 attempted tables per declared scenario at the source reference sample size stated above. Reuse the same table and query across methods. Report scenario-specific bias, RMSE, success denominator and failure rate; do not silently retry or discard failures. For valid 95% intervals report coverage and mean length with denominator; additionally report all-attempt coverage counting missing/invalid intervals as noncoverage. Equal scenario weights; aggregate squared errors before taking square root. A scalar query does not establish simultaneous coverage.

- **Check and proposed replicate seeds.** The completed interface check uses n=128 and generator seed1729 for every declared scenario. For the proposed 500-replicate comparison only, replicate r=1,...,500 uses generator seed1729+r-1 within each scenario; generate once and reuse the identical table across methods. Any stochastic estimator uses a separately recorded method seed. These future comparison runs have not been performed.

## Materials and access

- **Public materials.** [Jiang, R., Lu, W., Song, R. and Davidian, M. (2017). On Estimation of Optimal Treatment Regimes for Maximizing t-Year Survival Probabilities. Journal of the Royal Statistical Society Series B 79(4), 1165–1185. DOI 10.1111/rssb.12201](https://doi.org/10.1111/rssb.12201). Actual reading: Version of record, 21-page publisher PDF read remotely (journal 1165–1185), with official PMC5624740 HTML also consulted. No local PDF hash is claimed.. VOR Section 5, PDF p.9 / journal p.1173: first single-decision simulation paragraph and its unnumbered transformation, assignment and censoring equations. Continuation PDF p.10 / journal p.1174 gives n=250/500 and t=1/2. The source transformation is log(exp(s)-1)-2, not log(s). Equations and source constants are public source settings. Paper PDFs and any raw source data stay outside the review ZIP. Independently written Python implementation; source-code evidence and its precise version are recorded in source_record.json. Checked the official manuscript/VOR and Lu institutional programcodes.html. Downloaded the linked research/data_codes_survival.zip and inspected RealData-Functions-v3.R, RealData.R and readme.txt. The archive is a real-data analysis package, not an established simulation script; its RNG arguments are analysis defaults, not source DGP seeds. ZIP URL and SHA-256 are recorded in code_evidence. The logistic scale remains an explicit collector completion rather than an unstated original-code fact.
- **Reproduction and protected materials.** Private review ZIP `ate-jiang-lu-song-davidian-2017-logistic-survival-v1-r2.zip` contains the complete generator, exact config/query, truth, independent verification and checks with a SHA-256 manifest. From the supplied student tool root, run `python collect.py check /absolute/path/to/extracted/ate-jiang-lu-song-davidian-2017-logistic-survival-v1 --run --n 128 --seed 1729`, then pack after reviewing the report. requirements.txt records runtime dependencies. Local checks establish finite schema/replay/numerical checks only; scientific acceptance and maintainer deduplication remain pending. Proposed benchmark fitting, interval coverage experiments and independent-person reproduction have not been run.

- **Reconstruction archive SHA-256.** `71ebfcc01f2cc9635557407bf5a0b4311377e2f9ff36347db79e4c1dc663b647` for private review ZIP `ate-jiang-lu-song-davidian-2017-logistic-survival-v1-r2.zip`.
