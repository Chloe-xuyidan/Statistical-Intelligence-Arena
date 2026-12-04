# Bugni, Canay and Shaikh (2018): standardized-Beta linear ATE under stratified block allocation

## Research question

- **Primary domain.** ate
- **Keywords.** ATE; Standardized Beta; Stratified block randomization; Linear response
- **Question and intended use.** Can an ATE estimator respect stratified fixed-count allocation when a bounded non-Gaussian prognostic covariate enters linear arm means? Candidate for evaluation; scientific review pending.
- **Behavior under test.** Estimate the population mean shift while accounting for design-induced treatment dependence across rows.

## Study design and data source

- **Motivation and references.** [Bugni, F. A., Canay, I. A. and Shaikh, A. M. (2018). Inference Under Covariate-Adaptive Randomization. Journal of the American Statistical Association 113(524),1784–1796. DOI10.1080/01621459.2017.1375934](https://doi.org/10.1080/01621459.2017.1375934). Actual reading: Publisher version of record hosted by coauthor at home.uchicago.edu/amshaikh/webfiles/covariateadaptive.pdf;14PDF pages including cover. Also read the coauthor-linked January29,2019 two-page errata and April2017 official replication ZIP. Paper and code partition differences are preserved explicitly.. VOR Section5, PDFp9 / journal1791 Eq.(45), Model1 (including sigma0=1); PDFp10 / journal1792 Table1 and first paragraph below it for gamma2,sigma1=1,theta0/.5 and equal-width strata. SBR law: Example3.4, PDFp5 / journal1787 Eq.(8). Errata PDFp1 covers Section4.3 permutation notation, not these DGP equations.
- **Population and sampling.** One person per row; source n200 and10,000 simulation repetitions, not executed here. Proposed comparison n200. Baseline tuples are independent, but observed rows are coupled by joint stratified assignment.
- **Adaptations.** Keep Model1 as one family. Published null/alternative values and code-versus-paper partition variants are scenarios, not new contributions. Default to the formal paper’s exact-support equal-width partition, using sqrt5 endpoints. Also provide an explicitly named replication-code partition scenario with enclosing endpoints±2.25. Rename observed source Z/W toX1 and use an independent NumPy RNG. The source seeds7014/1014 are known, but no exact R stream, simulation tables or method comparisons are claimed. Keep independent source arm noises and joint SBR allocation. Withhold potential outcomes, disturbances and oracle means; stratum membership is reconstructible from observedX and the supplied partition rule.

## DAG and identification

- **Variables and causal structure.** X denotes the full table’s observed baseline vector; A is the joint stratified allocation and Y the observed response vector. The compressed DAG uses whole-table nodes, not an assertion of rowwise independent assignment. Source strata are deterministic functions of X.
- **DAG edges.** `X -> A, X -> Y, A -> Y`
- **Assumptions.** Consistency and no interference; Independent baseline/noise tuples before treatment assignment; The joint treatment vector is independent of potential-outcome innovations conditional on the full covariate vector; Positive population stratum masses and target fraction1/2; Singleton cells follow the source floor rule; no finite-cell treatment-positivity claim or silent redraw.

```mermaid
block-beta
  columns 3
  space X("X (baseline covariates)") space
  space:3
  A("A (treatment)") space Y("Y (outcome)")
  A --> Y
  X --> Y
  X --> A
```

## Variables and data-generating process

- **Variables and observed input.** Exactly X1,A,Y. Baseline standardization is observed, not a hidden confounder. Strata are reconstructible using the selected metadata rule. No arm outcomes, source noises, probabilities, baseline means or true effect columns are exported.
- **Observed table schema.** The exact exported columns are `X1` (covariate; float; schema bounds [-2.23606797749979, 2.23606797749979]); `A` (treatment; binary; schema bounds [0, 1]); `Y` (outcome; float; no finite schema bounds). Bounds here are validation limits; endpoint and atom conventions follow the sampling equations. All methods receive this same observed table; no additional latent or oracle columns are provided. The graph node X groups the baseline coordinates X1 onward; coordinate subscripts in the equations map to those numbered columns.
- **Draw order and scenarios.** Draw independent Beta baseline values and both independent Gaussian arm noises; construct potential responses, determine four strata from the full baseline vector, draw a uniform floor-half-size treated subset separately in each stratum, then select observedY. One family: paper null/alternative, plus the official-code rounded-partition alternative. All three are checked. Seeds,n and other source randomization schemes are not extra families.

### Structural equations

- **Structural parents.** `X -> A, X -> Y, A -> Y`

```math
U_i\overset{\mathrm{iid}}\sim\mathrm{Beta}(2,2),\quad X_i=\sqrt{20}(U_i-0.5),\quad\epsilon_{0i},\epsilon_{1i}\overset{\mathrm{iid}}\sim N(0,1),\quad Y_i(0)=2X_i+\epsilon_{0i},\quad Y_i(1)=\theta+2X_i+\epsilon_{1i}.
```

```math
b=\sqrt5\ \text{(paper)},\quad b=2.25\ \text{(named code variant)},\quad c_s=-b+sb/2,\quad s=0,\ldots,4,\quad I_s=\{i:c_{s-1}\lt{}X_i\le c_s\},\quad s=1,\ldots,4.
```

```math
n_s=|I_s|,\quad k_s=\lfloor n_s/2\rfloor,\quad J_s\sim\mathrm{Uniform}\{J\subseteq I_s:|J|=k_s\},\quad A_i=\mathbf{1}\{i\in\cup_{s=1}^4J_s\},\quad Y_i=A_iY_i(1)+(1-A_i)Y_i(0).
```

```math
\theta=0.5\ \text{(alternative)},\quad\theta=0\ \text{(weak null)},\quad E[Y(1)-Y(0)]=\theta.
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`i,n,a`$ | Person, table size and intervention | Source n200; a1 versus0; people independent before assignment. |
| $`U_i,X_i`$ | Beta draw and observed standardized baseline | Beta(2,2), X=sqrt20*(U-.5), exported asX1; mean0,variance1. |
| $`\epsilon_{ai},Y_i(a),Y_i`$ | Arm noise, potential and observed response | Independent Normal(0,1) arm errors; only selectedY exported. |
| $`\theta`$ | Source mean shift and population ATE | 0.5 alternative or0 weak null; not a realized finite-sample effect. |
| $`b,c_s,s`$ | Partition bound, cutpoint and stratum index | b=sqrt5 paper or2.25 named official-code variant; four strata; c_s=-b+s*b/2. |
| $`I_s,n_s,k_s,J_s`$ | Stratum index set, size, treatment count and selected subset | Uniform subset of sizefloor(n_s/2),independently acrossstrata; same-subset memberships dependent. |
| $`A_i`$ | Treatment | Membership in its selected stratum subset; no iid Bernoulli substitution. |


Individuals’ baseline and both arm noises are mutually independent before randomization, as corroborated by the original R generator. Assignment innovations are independent of them conditional on the full baseline. Stratum subsets are independently drawn across strata; membership indicators within each subset are dependent. No censoring, missingness or within-person repeated observations.

## Data-generating process and estimand

- **Estimand.** ATE. $`E[Y(1)-Y(0)]`$ in the standardized-Beta superpopulation, treatment1 versus0, on the continuous outcome scale. It equals the configured source mean shift; it is not the noisy realized finite-population average effect.
- **Truth check.** The standardizedBeta baseline has mean0 and independent normal errors have mean0. Both source arm means integrate separately to0 andtheta, so ATE=theta. Verify by separate Beta-density/Gaussian quadrature, exact weak-null and sign identities, and independent allocation-count checks. Separate arm integration; weak-null/sign identities; generated residual variance and Beta CDF/moment checks; exact floor counts for n1,3,7,128,200 including empty/singleton cells. The diagnostics share source constants and do not claim original R RNG replay or estimator coverage.

## Benchmark comparison

- **Output and comparator.** Return one scalar population ATE. Proposed baseline: population-weighted within-stratum mean differences with stratum-aware uncertainty; additionally, OLS ofY onA andX with design-aware variance. A method unable to estimate a required empty-arm stratum counts as failure; do not redraw. Both methods use onlyX1,A,Y and the same public partition rule. Fitting is proposed, not executed.
- **Scoring and replication.** Proposed only, not executed: 500 attempted tables per declared scenario at the source reference sample size stated above. Reuse the same table and query across methods. Report scenario-specific bias, RMSE, success denominator and failure rate; do not silently retry or discard failures. For valid 95% intervals report coverage and mean length with denominator; additionally report all-attempt coverage counting missing/invalid intervals as noncoverage. Equal scenario weights; aggregate squared errors before taking square root. A scalar query does not establish simultaneous coverage.

- **Check and proposed replicate seeds.** The completed interface check uses n=128 and generator seed1729 for every declared scenario. For the proposed 500-replicate comparison only, replicate r=1,...,500 uses generator seed1729+r-1 within each scenario; generate once and reuse the identical table across methods. Any stochastic estimator uses a separately recorded method seed. These future comparison runs have not been performed.

## Materials and access

- **Public materials.** [Bugni, F. A., Canay, I. A. and Shaikh, A. M. (2018). Inference Under Covariate-Adaptive Randomization. Journal of the American Statistical Association 113(524),1784–1796. DOI10.1080/01621459.2017.1375934](https://doi.org/10.1080/01621459.2017.1375934). Actual reading: Publisher version of record hosted by coauthor at home.uchicago.edu/amshaikh/webfiles/covariateadaptive.pdf;14PDF pages including cover. Also read the coauthor-linked January29,2019 two-page errata and April2017 official replication ZIP. Paper and code partition differences are preserved explicitly.. VOR Section5, PDFp9 / journal1791 Eq.(45), Model1 (including sigma0=1); PDFp10 / journal1792 Table1 and first paragraph below it for gamma2,sigma1=1,theta0/.5 and equal-width strata. SBR law: Example3.4, PDFp5 / journal1787 Eq.(8). Errata PDFp1 covers Section4.3 permutation notation, not these DGP equations. Equations and source constants are public source settings. Paper PDFs and any raw source data stay outside the review ZIP. Independently written Python implementation; source-code evidence and its precise version are recorded in source_record.json. Downloaded the replication ZIP actually linked from the author research page. Functions.Inference.CAR.R: gen.baseline.one lines41–59 implements independent normal arm errors, sqrt20*(Beta(2,2)-.5), common gamma*W and theta shift. form.strata.one lines150–166 uses bounds[-2.25,2.25], differing from the exact support in the paper. dgp.sbr lines320–354 draws floor(pi*ns) treated units uniformly in each stratum. param-ALLPower.txt and param-ALLSize.txt line25 record source seeds7014/1014 and n200,model1,gamma2,sg1=1,pi.5,K4. No Git commit applies to this non-Git ZIP; its SHA-256 and file hash are recorded. No original source code is copied into the contribution.
- **Reproduction and protected materials.** Private review ZIP `ate-bugni-canay-shaikh-2018-beta-linear-sbr-v1-r2.zip` contains the complete generator, exact config/query, truth, independent verification and checks with a SHA-256 manifest. From the supplied student tool root, run `python collect.py check /absolute/path/to/extracted/ate-bugni-canay-shaikh-2018-beta-linear-sbr-v1 --run --n 128 --seed 1729`, then pack after reviewing the report. requirements.txt records runtime dependencies. Local checks establish finite schema/replay/numerical checks only; scientific acceptance and maintainer deduplication remain pending. Proposed benchmark fitting, interval coverage experiments and independent-person reproduction have not been run.
