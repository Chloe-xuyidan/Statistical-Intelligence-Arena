# Bugni, Canay and Shaikh (2018): threshold-log control response with population centering

## Research question

- **Primary domain.** ate
- **Keywords.** ATE; Standardized Beta; Stratified block randomization; Linear response
- **Question and intended use.** Can an ATE estimator recover a population contrast when only one arm has a threshold-log response and the treatment design fixes counts within strata? Candidate for evaluation; scientific review pending.
- **Behavior under test.** Integrate a heterogeneous arm contrast under a bounded non-Gaussian baseline, preserving the distinction between exact population centering and the literal code constant.

## Study design and data source

- **Motivation and references.** [Bugni, F. A., Canay, I. A. and Shaikh, A. M. (2018). Inference Under Covariate-Adaptive Randomization. Journal of the American Statistical Association 113(524),1784–1796. DOI10.1080/01621459.2017.1375934](https://doi.org/10.1080/01621459.2017.1375934). Actual reading: Publisher version of record hosted by coauthor at home.uchicago.edu/amshaikh/webfiles/covariateadaptive.pdf;14PDF pages including cover. Also read the coauthor-linked January29,2019 two-page errata and April2017 official replication ZIP. Paper and code partition differences are preserved explicitly.. VOR Section5, PDFp9 / journal1791 Eq.(45), Model2 and inherited Model1 baseline/noise; PDFp10 / journal1792 Table1, population re-centering and equal-width-strata paragraph. Allocation: Example3.4, PDFp5 / journal1787 Eq.(8). Errata PDFp1 concerns permutation-test notation, not these generation laws.
- **Population and sampling.** One person per row; source n200 and10,000 simulation repetitions, not executed here. Proposed comparison n200. Baseline tuples are independent, but observed rows are coupled by joint stratified assignment.
- **Adaptations.** Keep Model2 as one structural family. Its source null/alternative and code/paper versions are scenarios, not additional contributions. Default to the formal paper’s exact population centering and exact-support equal-width partition. Preserve the author code’s literal center0.5602138, rounded partition±2.25 and strict response threshold in a separately named code-law scenario, with its actual mean contrast corrected analytically. Rename observed source Z/W toX1 and use an independent NumPy RNG. The source seeds7014/1014 are known, but no exact R stream, simulation tables or method comparisons are claimed. Keep independent source arm noises and joint SBR allocation. Withhold potential outcomes, disturbances and oracle means; stratum membership is reconstructible from observedX and the supplied partition rule.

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
- **Draw order and scenarios.** Draw independent standardizedBeta X and independent Normal(0,1) arm noises. Form the threshold-log control and linear treated arm functions, classify strata, draw source fixed-count stratum subsets and select observedY. One Model2 family: exact-paper alternative/null and the explicitly separated official-code rounded-bound/literal-center alternative. Parameter,seed and code-version variants are not separately counted.

### Structural equations

- **Structural parents.** `X -> A, X -> Y, A -> Y`

```math
U_i\overset{\mathrm{iid}}\sim\mathrm{Beta}(2,2),\quad X_i=\sqrt{20}(U_i-0.5),\quad\epsilon_{0i},\epsilon_{1i}\overset{\mathrm{iid}}\sim N(0,1).
```

```math
r=\sqrt5,\quad\kappa_*=\frac{3}{4r^3}\int_{-r}^{0.5}(r^2-x^2)\log(x+3)\,dx,\quad\kappa=\kappa_*\ \text{(paper)},\quad\kappa=0.5602138\ \text{(named code variant)}.
```

```math
Y_i(0)=2[\kappa-\log(X_i+3)\mathbf{1}\{X_i\le0.5\}]+\epsilon_{0i},\quad Y_i(1)=\theta+2X_i+\epsilon_{1i},\quad\theta\in\{0,0.5\}.
```

```math
b=\sqrt5\ \text{(paper)},\quad b=2.25\ \text{(named code variant)},\quad c_s=-b+sb/2,\quad I_s=\{i:c_{s-1}\lt{}X_i\le c_s\},\quad s=1,\ldots,4.
```

```math
n_s=|I_s|,\quad k_s=\lfloor n_s/2\rfloor,\quad J_s\sim\mathrm{Uniform}\{J\subseteq I_s:|J|=k_s\},\quad A_i=\mathbf{1}\{i\in\cup_{s=1}^4J_s\},\quad Y_i=A_iY_i(1)+(1-A_i)Y_i(0),\quad E[Y(1)-Y(0)]=\theta+2(\kappa_*-\kappa).
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`i,n,a,U_i,X_i`$ | Indices and baseline | Source n200; interventiona1 versus0; iidBeta(2,2) draw and observed standardizationX1. |
| $`\epsilon_{ai},Y_i(a),Y_i`$ | Arm noises, potentials and observed response | Independent Normal(0,1) errors; selectedY only. |
| $`r,\kappa_*,\kappa`$ | Support bound and centering | r=sqrt5; exact population log moment derived by displayed integral; kappa exact-paper or literal0.5602138 in named code scenario. |
| $`\theta`$ | Source mean shift | 0 or0.5; actual population ATE is theta+2*(kappa_star-kappa). |
| $`b,c_s,s`$ | Partition bound, cutpoints and index | b=sqrt5 paper or2.25 code; s1,...,4, endpoints c0=-b,c4=b. |
| $`I_s,n_s,k_s,J_s,A_i`$ | Stratum set, count, treated count, uniform subset and assignment | floor-half fixed counts; subsets independent across strata, memberships dependent withinstratum. |
| $`x`$ | Scalar baseline integration argument | Same standardized-Beta support (-sqrt5,sqrt5); used in the kappa_star integral. |


Individuals’ baseline and both arm noises are mutually independent before randomization, as corroborated by the original R generator. Assignment innovations are independent of them conditional on the full baseline. Stratum subsets are independently drawn across strata; membership indicators within each subset are dependent. No censoring, missingness or within-person repeated observations. The source code explicitly samples two independent Gaussian arm noises; no unknown cross-arm coupling is filled silently.

## Data-generating process and estimand

- **Estimand.** ATE. $`E[Y(1)-Y(0)]`$ under the standardizedBeta superpopulation, treatment1 versus0. It is theta under the paper’s exact population centering; the code-literal scenario instead has ATE=theta+2*(kappa_star-0.5602138). Do not label its truth as exactlytheta.
- **Truth check.** Let r=sqrt5. The standardizedBeta density is 3*(r^2-x^2)/(4*r^3). Compute kappa_star=E[log(X+3)I(X<=.5)] analytically by integrating (-t^2+6t-4)log(t) with t=x+3 from3-r to3.5. Then ATE=theta+2*(kappa_star-kappa). Independent verification integrates each arm against the density with a split atx=.5. Exact-paper kappa makes the targettheta; official code kappa=.5602138 changes the actual target. Separate split-density arm integrals versus analytic primitive; exact population-centered weak-null and shift identities; explicit code-centering target correction; Beta CDF/noise and exact SBR allocation diagnostics. No code/paper discrepancy is hidden by inflating tolerance.

## Benchmark comparison

- **Output and comparator.** Return one scalar population ATE. Proposed baseline: population-weighted within-stratum mean differences with stratum-aware uncertainty; additionally, OLS ofY onA andX with design-aware variance. A method unable to estimate a required empty-arm stratum counts as failure; do not redraw. Both methods use onlyX1,A,Y and the same public partition rule. Fitting is proposed, not executed.
- **Scoring and replication.** Proposed only, not executed: 500 attempted tables per declared scenario at the source reference sample size stated above. Reuse the same table and query across methods. Report scenario-specific bias, RMSE, success denominator and failure rate; do not silently retry or discard failures. For valid 95% intervals report coverage and mean length with denominator; additionally report all-attempt coverage counting missing/invalid intervals as noncoverage. Equal scenario weights; aggregate squared errors before taking square root. A scalar query does not establish simultaneous coverage.

- **Check and proposed replicate seeds.** The completed interface check uses n=128 and generator seed1729 for every declared scenario. For the proposed 500-replicate comparison only, replicate r=1,...,500 uses generator seed1729+r-1 within each scenario; generate once and reuse the identical table across methods. Any stochastic estimator uses a separately recorded method seed. These future comparison runs have not been performed.

## Materials and access

- **Public materials.** [Bugni, F. A., Canay, I. A. and Shaikh, A. M. (2018). Inference Under Covariate-Adaptive Randomization. Journal of the American Statistical Association 113(524),1784–1796. DOI10.1080/01621459.2017.1375934](https://doi.org/10.1080/01621459.2017.1375934). Actual reading: Publisher version of record hosted by coauthor at home.uchicago.edu/amshaikh/webfiles/covariateadaptive.pdf;14PDF pages including cover. Also read the coauthor-linked January29,2019 two-page errata and April2017 official replication ZIP. Paper and code partition differences are preserved explicitly.. VOR Section5, PDFp9 / journal1791 Eq.(45), Model2 and inherited Model1 baseline/noise; PDFp10 / journal1792 Table1, population re-centering and equal-width-strata paragraph. Allocation: Example3.4, PDFp5 / journal1787 Eq.(8). Errata PDFp1 concerns permutation-test notation, not these generation laws. Equations and source constants are public source settings. Paper PDFs and any raw source data stay outside the review ZIP. Independently written Python implementation; source-code evidence and its precise version are recorded in source_record.json. Downloaded the replication ZIP actually linked from the author research page. Functions.Inference.CAR.R: gen.baseline.one lines61–71 implements independent normal arm errors, sqrt20*(Beta(2,2)-.5), threshold-log control, linear treated arm and literal centering0.5602138. form.strata.one lines150–166 uses bounds[-2.25,2.25], differing from the exact support in the paper. dgp.sbr lines320–354 draws floor(pi*ns) treated units uniformly in each stratum. param-ALLPower.txt and param-ALLSize.txt line26 record source seeds7024/1024 and n200,model1,gamma2,sg1=1,pi.5,K4. No Git commit applies to this non-Git ZIP; its SHA-256 and file hash are recorded. No original source code is copied into the contribution. The source code uses W<.5 and center0.5602138; the formal paper uses <= and population re-centering. The code literal is not an exact mean: the independent population integral gives kappa_star about0.5610668120900181, so the code alternative has ATE about0.50170602418. Both are preserved explicitly.
- **Reproduction and protected materials.** Private review ZIP `ate-bugni-canay-shaikh-2018-beta-log-threshold-v1-r2.zip` contains the complete generator, exact config/query, truth, independent verification and checks with a SHA-256 manifest. From the supplied student tool root, run `python collect.py check /absolute/path/to/extracted/ate-bugni-canay-shaikh-2018-beta-log-threshold-v1 --run --n 128 --seed 1729`, then pack after reviewing the report. requirements.txt records runtime dependencies. Local checks establish finite schema/replay/numerical checks only; scientific acceptance and maintainer deduplication remain pending. Proposed benchmark fitting, interval coverage experiments and independent-person reproduction have not been run.
