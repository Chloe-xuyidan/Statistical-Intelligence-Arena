# Cui et al. (2023): weibull-uniform-censoring RMST CATE

## Research question

- **Primary domain.** cate
- **Keywords.** Censoring; Survival; RMST; Nonlinear heterogeneity
- **Question and intended use.** Can estimators recover the source RMST treatment contrast from the censored observed table at a fixed interior profile? Candidate for evaluation; scientific review pending.
- **Behavior under test.** Separate treatment heterogeneity from loss of follow-up; retain event/censor ties as observed failures using <=, including Poisson ties.

## Study design and data source

- **Motivation and references.** [Cui, Y., Kosorok, M. R., Sverdrup, E., Wager, S. and Zhu, R. (2023). Estimating heterogeneous treatment effects with right-censored data via causal survival forests. JRSS-B 85(2), 179–211. DOI 10.1093/jrsssb/qkac001](https://doi.org/10.1093/jrsssb/qkac001). Actual reading: Version of record PDF (33 pages) read from Monash institutional repository https://researchmgt.monash.edu/ws/portalfiles/portal/620635270/620607639-oa.pdf; header 2023,85,179–211. Remote PDF read successfully; local download DNS failed, so no invented local hash.. Section 4, VOR PDF p.14 / journal p.192, unnumbered Setting 2 paragraph and preceding independent-uniform paragraph. Section 2, PDF p.4 / journal p.182, Eq.(2), Remark 1 and Definition 1 for RMST and effective observation indicator.
- **Population and sampling.** One independent person per row. Source p=15. Figure 1 uses n=5000 with an independent test set of 2000; local hook check uses n=128, not forest training.
- **Adaptations.** Evaluate RMST CATE at one prespecified interior profile instead of a random test set or survival probability threshold estimated from U. Export administratively censored Y=min(T,C,h) and effective Delta_h=I(min(T,h)<=C), preserving the RMST information described in Definition 1. Do not expose latent T or C. Independently implement inverse-hazard sampling and collector NumPy RNG; original experiment seeds and forest fitting are not reproduced.

## DAG and identification

- **Variables and causal structure.** X is observed baseline, A treatment, T latent failure time, C latent censoring time, Y observed minimum follow-up and Delta the effective observation indicator. Grouped baseline covariance uses no causal arrows between independent coordinates.
- **DAG edges.** `X -> A, X -> T, A -> T, T -> Y, C -> Y, T -> Delta, C -> Delta`
- **Assumptions.** Consistency and no interference; iid individuals; Treatment exchangeability conditional on X; Conditional independent censoring T independent of C given A,X, implemented with separate draws; Positive treatment and censoring probabilities through h on the declared support.

```mermaid
flowchart LR
  X["X (baseline)"] --> A["A (treatment)"]
  X --> T["T (latent failure time)"]
  A --> T
  C["C (latent censoring time)"]
  T --> Y["Y (observed follow-up)"]
  C --> Y
  T --> Delta["Delta (RMST observed)"]
  C --> Delta
```

## Variables and data-generating process

- **Variables and observed input.** Only X1–X15,A,Y,Delta. Y is observed follow-up, not a filled-in latent failure time; Delta=0 indicates that RMST remains censored. T,C,potential outcomes, latent innovations and oracle hazards are withheld.
- **Observed table schema.** The exact exported columns are `X1`, `X2`, `X3`, `X4`, `X5`, `X6`, `X7`, `X8`, `X9`, `X10`, `X11`, `X12`, `X13`, `X14`, `X15` (covariate; float; schema bounds [0, 1]); `A` (treatment; binary; schema bounds [0, 1]); `Y` (outcome; float; schema bounds [0, 2]); `Delta` (observation_indicator; binary; schema bounds [0, 1]). Bounds here are validation limits; endpoint and atom conventions follow the sampling equations. All methods receive this same observed table; no additional latent or oracle columns are provided. The graph node X groups the baseline coordinates X1 onward; coordinate subscripts in the equations map to those numbered columns.
- **Draw order and scenarios.** Draw X, then treatment A conditional on X; draw T and C independently conditional on A,X from the stated laws; finally form Y and Delta at fixed h. Setting 2, source n=5000 for Figure 1 illustration; one source h=2. Covariance alternatives are not counted as additional families.

### Structural equations

- **Structural parents.** `X -> A, X -> T, A -> T, T -> Y, C -> Y, T -> Delta, C -> Delta`

```math
X_{ij}\overset{\mathrm{iid}}\sim\mathrm{Uniform}[0,1],\quad j=1,\ldots,15,\qquad e(x)=\{1+20x_2(1-x_2)^3\}/4,\quad A_i\mid X_i\sim\mathrm{Bernoulli}\{e(X_i)\}.
```

```math
r_a(x)=\exp\{x_1+(-0.5+x_2)a\},\quad\lambda_T(t\mid a,x)=\tfrac12 t^{-1/2}r_a(x),\quad C_i\sim\mathrm{Uniform}(0,3).
```

```math
\epsilon_{T,i}\sim\mathrm{Exp}(\mathrm{rate}=1),\quad T_i=\{\epsilon_{T,i}/r_{A_i}(X_i)\}^2.
```

```math
h=2,\qquad Y_i=\min(T_i,C_i,h),\quad\Delta_i=\mathbf{1}\{\min(T_i,h)\le C_i\}.
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`i,n,j`$ | Unit and coordinate indices | Independent people; source n=5000; j=1,...,15. |
| $`X_i,x`$ | Observed baseline and value | Fifteen independent Uniform[0,1] coordinates. |
| $`e,A_i,a`$ | Assignment and intervention | Displayed source propensity; a=1 versus 0. |
| $`T_i,C_i`$ | Failure and censoring | Displayed conditional laws; independent sampling innovations conditional on X,A. |
| $`h,Y_i,\Delta_i`$ | Horizon and observed follow-up | h=2; Y=min(T,C,h); Delta=I(min(T,h)<=C), including ties. |
| $`x_\star,\tau`$ | Query and RMST CATE | Interior fixed query; mean contrast of min(T(a),h). |
| $`X_{ij},x_j`$ | Individual baseline coordinates | j=1,...,15; coordinate j maps to column Xj. |
| $`r_a,\lambda_T,t`$ | Failure multiplier, hazard and time | r_a(x)=exp(x1+(-0.5+x2)*a); lambda_T(t given a,x)=0.5*t^(-1/2)*r_a(x), t>0; cumulative hazard=r_a(x)*sqrt(t). |
| $`\epsilon_{T,i}`$ | Failure-generation disturbance | Exp(rate=1), independent across people and of baseline, treatment and censoring innovations; T=(epsilon_T/r_A(X))^2. |
| r,s | Query multiplier and transformed integration variable used in the truth check | r=r_a(x_star)>0; s=sqrt(t); both are calculation variables, not additional observed columns. |


Independence holds across people and between failure/censoring innovations conditional on A,X. Beta(2,4) denotes a density: 20*x*(1-x)^3, not a beta draw. Treatment is not clipped; probabilities are already valid. Poisson means are rates and nonnegative on [0,1]^15. Discrete failure/censoring ties satisfy <= and are observed. No other missingness or within-person repeated rows.

## Data-generating process and estimand

- **Estimand.** CATE on restricted mean survival time (RMST). $`E[\min(T(1),2)-\min(T(0),2)\mid X=x_\star]`$; intervention A=1 versus A=0, in survival-time units. It is not unrestricted mean survival or a log hazard contrast.
- **Truth check.** At the fixed query, set r=r_a(x_star). The cumulative failure hazard is r*sqrt(t), so RMST is 2*[1-(1+r*sqrt(h))*exp(-r*sqrt(h))]/r^2. Subtract arm values. Independent verification integrates survival after t=s^2 removes the derivative singularity at zero. Censoring is retained in the observed table but is excluded from the causal outcome min(T(a),h). Independently integrate conditional survival with 256-point Gauss–Legendre quadrature (continuous) or sum Poisson tail probabilities from log-factorials (discrete), compare with analytic truth and check a zero-treatment path. Additionally test conditional assignment calibration, horizon/tie rules and observable follow-up survival on 30,000 rows. These checks share source constants and do not establish scientific acceptance.

## Benchmark comparison

- **Output and comparator.** One scalar RMST CATE at the same profile for all methods. Proposed comparator: grf causal_survival_forest targeting RMST at the source h, with documented estimator defaults; compare also a survival S-learner trained on (X,A). All receive only the same X,A,Y,Delta table and h/query metadata. No latent failure time or censoring oracle is supplied.
- **Scoring and replication.** Proposed only, not executed: 500 attempted tables per declared scenario at the source reference sample size stated above. Reuse the same table and query across methods. Report scenario-specific bias, RMSE, success denominator and failure rate; do not silently retry or discard failures. For valid 95% intervals report coverage and mean length with denominator; additionally report all-attempt coverage counting missing/invalid intervals as noncoverage. Equal scenario weights; aggregate squared errors before taking square root. A scalar query does not establish simultaneous coverage.

- **Check and proposed replicate seeds.** The completed interface check uses n=128 and generator seed1729 for every declared scenario. For the proposed 500-replicate comparison only, replicate r=1,...,500 uses generator seed1729+r-1 within each scenario; generate once and reuse the identical table across methods. Any stochastic estimator uses a separately recorded method seed. These future comparison runs have not been performed.

## Materials and access

- **Public materials.** [Cui, Y., Kosorok, M. R., Sverdrup, E., Wager, S. and Zhu, R. (2023). Estimating heterogeneous treatment effects with right-censored data via causal survival forests. JRSS-B 85(2), 179–211. DOI 10.1093/jrsssb/qkac001](https://doi.org/10.1093/jrsssb/qkac001). Actual reading: Version of record PDF (33 pages) read from Monash institutional repository https://researchmgt.monash.edu/ws/portalfiles/portal/620635270/620607639-oa.pdf; header 2023,85,179–211. Remote PDF read successfully; local download DNS failed, so no invented local hash.. Section 4, VOR PDF p.14 / journal p.192, unnumbered Setting 2 paragraph and preceding independent-uniform paragraph. Section 2, PDF p.4 / journal p.182, Eq.(2), Remark 1 and Definition 1 for RMST and effective observation indicator. Equations and source constants are public source settings. Paper PDFs and any raw source data stay outside the review ZIP. Independently written Python implementation; source-code evidence and its precise version are recorded in source_record.json. Paper points to https://github.com/grf-labs/grf and grf version 2.1.0 for the estimator implementation. No simulation-code file or experiment commit is used as a source here; source is the complete Section 4 distribution law. A current estimator package is not claimed to be an original simulation replication commit.
- **Reproduction and protected materials.** Private review ZIP `cate-cui-et-al-2023-weibull-uniform-censoring-v1-r2.zip` contains the complete generator, exact config/query, truth, independent verification and checks with a SHA-256 manifest. From the supplied student tool root, run `python collect.py check /absolute/path/to/extracted/cate-cui-et-al-2023-weibull-uniform-censoring-v1 --run --n 128 --seed 1729`, then pack after reviewing the report. requirements.txt records runtime dependencies. Local checks establish finite schema/replay/numerical checks only; scientific acceptance and maintainer deduplication remain pending. Proposed benchmark fitting, interval coverage experiments and independent-person reproduction have not been run.
