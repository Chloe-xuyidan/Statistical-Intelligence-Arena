# Bugni, Canay and Shaikh (2018): heterogeneous piecewise-linear/quadratic ATE with heavy-tailed noise

## Research question

- **Primary domain.** ate
- **Keywords.** ATE; Standardized Beta; Stratified block randomization; Linear response
- **Question and intended use.** Can population ATE estimators handle heterogeneous piecewise arm curves, heavy-tailed heteroskedastic responses and fixed-count allocation? Candidate for evaluation; scientific review pending.
- **Behavior under test.** Respect both nonlinear effect geometry and stratum assignment dependence while integrating the population arm contrast.

## Study design and data source

- **Motivation and references.** [Bugni, F. A., Canay, I. A. and Shaikh, A. M. (2018). Inference Under Covariate-Adaptive Randomization. Journal of the American Statistical Association 113(524),1784–1796. DOI10.1080/01621459.2017.1375934](https://doi.org/10.1080/01621459.2017.1375934). Actual reading: Publisher version of record hosted by coauthor at home.uchicago.edu/amshaikh/webfiles/covariateadaptive.pdf;14PDF pages including cover. Also read the coauthor-linked January29,2019 two-page errata and April2017 official replication ZIP. Paper and code partition differences are preserved explicitly.. VOR Section5, PDFp9 / journal1791 Eq.(45), Model4 with Model3 covariate/noise laws and population re-centering instruction; PDFp10 / journal1792 Table1. SBR law: Example3.4 PDFp5 / journal1787 Eq.(8). Official R gen.baseline.one lines84–94 gives distinct literal code centering and noise scale, retained separately.
- **Population and sampling.** One person per row; source n200 and10,000 simulation repetitions, not executed here. Proposed comparison n200. Baseline tuples are independent, but observed rows are coupled by joint stratified assignment.
- **Adaptations.** Keep sourceModel4 as one family, with source weak-null/alternative and paper/code variants as scenarios. The occupiedModel3 common response is excluded. Prioritize formal paper population centering and quadratic noise scale. Preserve the official code’s literal centering constants and absX scale in a named scenario; compute its actual target rather than forcing it to source theta. Use an independent NumPy RNG and collector check seed; known official source seeds1044/7044 and source R files are recorded without claiming R stream replay. Keep only observedX1,A,Y and the reconstructible stratum design; no arm outcomes or innovations are exposed.

## DAG and identification

- **Variables and causal structure.** X is the full baseline vector, A the joint four-stratum allocation, and Y observed responses. The compressed DAG is at whole-table level. Strata are deterministic functions of observedX; no shared latent causes are introduced.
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

- **Variables and observed input.** ExactlyX1,A,Y. Four strata use cutpoints -1,0,1 and are reconstructible fromX1; all models receive that design rule. No arm outcomes, t innovations, conditional means or true-effect labels are exported.
- **Observed table schema.** The exact exported columns are `X1` (covariate; float; schema bounds [-2, 2]); `A` (treatment; binary; schema bounds [0, 1]); `Y` (outcome; float; no finite schema bounds). Bounds here are validation limits; endpoint and atom conventions follow the sampling equations. All methods receive this same observed table; no additional latent or oracle columns are provided. The graph node X groups the baseline coordinates X1 onward; coordinate subscripts in the equations map to those numbered columns.
- **Draw order and scenarios.** Draw iid Uniform(-2,2) baseline and independent t3 innovations for both arms. Construct population-centered arm curves and source-dependent scales, determine four strata, draw floor-half treated subsets independently across strata and select observedY. One sourceModel4 family: paper alternative/null and explicitly separate literal-code version. Its parameter,seed,noise-scale and centering versions are not multiple families.

### Structural equations

- **Structural parents.** `X -> A, X -> Y, A -> Y`

```math
X_i\overset{\mathrm{iid}}\sim\mathrm{Uniform}(-2,2),\quad \epsilon_{0i},\epsilon_{1i}\overset{\mathrm{iid}}\sim t_3/3,\quad f_0(x)=x^2\mathbf{1}\{|x|\le1\}+x\mathbf{1}\{|x|\gt{}1\},\quad f_1(x)=x\mathbf{1}\{|x|\le1\}+x^2\mathbf{1}\{|x|\gt{}1\}.
```

```math
Y_i(0)=2\{f_0(X_i)-c_0\}+|X_i|^q\epsilon_{0i},\quad Y_i(1)=\theta+2\{f_1(X_i)-c_1\}+|X_i|^q\epsilon_{1i},\quad\theta\in\{0,0.5\}.
```

```math
 (c_0,c_1,q)=(1/6,7/6,2)\ \text{(paper)},\quad(c_0,c_1,q)=(0.1724343,1.158188,1)\ \text{(named literal-code scenario)}.
```

```math
I_s=\{i:-2+(s-1)\lt{}X_i\le-2+s\},\quad n_s=|I_s|,\quad J_s\sim\mathrm{Uniform}\{J\subseteq I_s:|J|=\lfloor n_s/2\rfloor\},\quad A_i=\mathbf{1}\{i\in\cup_{s=1}^4J_s\},\quad s=1,\ldots,4,\quad Y_i=A_iY_i(1)+(1-A_i)Y_i(0).
```

```math
E[Y(1)-Y(0)]=\theta+2(1+c_0-c_1).
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`i,n,a,X_i`$ | Individual, sample size, intervention and baseline | Source n200; a1 versus0; observedX1~Uniform(-2,2). |
| $`\epsilon_{ai},t_3`$ | Independent arm innovations | Studentt df3, divided by3: mean0,variance1/3, no fourth moment. |
| $`f_0,f_1,c_0,c_1,q`$ | Piecewise curves, centering and scale power | Complete numeric functions and source-version values above. |
| $`\theta,Y_i(a),Y_i`$ | Source mean shift, arm potential and observed response | theta0/.5; only selectedY observed. |
| $`s,I_s,n_s,J_s,A_i`$ | Stratum index/set/size, uniform subset and assignment | Four unit-width strata; floor-half within each; subsets independent acrossstrata. |


Baseline/noise tuples are independent across individuals before allocation. The two t3 innovations are independent of X and each other, as in the official R code. Observed disturbances share the X-dependent scale; treatment uniforms are independent conditional on the full X vector. Uniform fixed-count subsets are drawn independently across strata, with dependent membership within each stratum.

## Data-generating process and estimand

- **Estimand.** ATE. $`E[Y(1)-Y(0)]`$ under Uniform(-2,2), treatment1 versus0. It equals configuredtheta for exact paper population centering; the literal-code scenario has ATE=theta+2*(1+center0-center1), which is not exactlytheta.
- **Truth check.** Under Uniform(-2,2), E[X^2*I(absX<=1)+X*I(absX>1)]=1/6 and the complementary linear/quadratic function has mean7/6. Center each arm accordingly. Then ATE=theta+2*(1+center0-center1). Verify by separate piecewise Gauss–Legendre arm integrals, with t innovations contributing zero mean. Separate piecewise arm integrals, population-centered weak-null and shift identities, exact SBR counts, Uniform moments and scaled-t3 CDF diagnostics. A t3 innovation has infinite fourth moment, so no fragile sample-variance PASS is used to assert its variance.

## Benchmark comparison

- **Output and comparator.** Return one scalar population ATE. Proposed baseline: population-weighted within-stratum mean differences with stratum-aware uncertainty; additionally, OLS ofY onA andX with design-aware variance. A method unable to estimate a required empty-arm stratum counts as failure; do not redraw. Both methods use onlyX1,A,Y and the same public partition rule. Fitting is proposed, not executed.
- **Scoring and replication.** Proposed only, not executed: 500 attempted tables per declared scenario at the source reference sample size stated above. Reuse the same table and query across methods. Report scenario-specific bias, RMSE, success denominator and failure rate; do not silently retry or discard failures. For valid 95% intervals report coverage and mean length with denominator; additionally report all-attempt coverage counting missing/invalid intervals as noncoverage. Equal scenario weights; aggregate squared errors before taking square root. A scalar query does not establish simultaneous coverage.

- **Check and proposed replicate seeds.** The completed interface check uses n=128 and generator seed1729 for every declared scenario. For the proposed 500-replicate comparison only, replicate r=1,...,500 uses generator seed1729+r-1 within each scenario; generate once and reuse the identical table across methods. Any stochastic estimator uses a separately recorded method seed. These future comparison runs have not been performed.

## Materials and access

- **Public materials.** [Bugni, F. A., Canay, I. A. and Shaikh, A. M. (2018). Inference Under Covariate-Adaptive Randomization. Journal of the American Statistical Association 113(524),1784–1796. DOI10.1080/01621459.2017.1375934](https://doi.org/10.1080/01621459.2017.1375934). Actual reading: Publisher version of record hosted by coauthor at home.uchicago.edu/amshaikh/webfiles/covariateadaptive.pdf;14PDF pages including cover. Also read the coauthor-linked January29,2019 two-page errata and April2017 official replication ZIP. Paper and code partition differences are preserved explicitly.. VOR Section5, PDFp9 / journal1791 Eq.(45), Model4 with Model3 covariate/noise laws and population re-centering instruction; PDFp10 / journal1792 Table1. SBR law: Example3.4 PDFp5 / journal1787 Eq.(8). Official R gen.baseline.one lines84–94 gives distinct literal code centering and noise scale, retained separately. Equations and source constants are public source settings. Paper PDFs and any raw source data stay outside the review ZIP. Independently written Python implementation; source-code evidence and its precise version are recorded in source_record.json. Official author-linked carsimulations.zip inspected. Functions.Inference.CAR.R gen.baseline.one lines84–94 (Model4) uses independent t3/3 innovations scaled by absW, with literal centering.1724343 and1.158188; the formal paper specifies X^2 scales and population-centered curves. The code comment says divisor3 makes variance1, but t3/3 actually has variance1/3; the literal divisor is retained. form.strata.one lines168–174 and dgp.sbr lines320–354 implement Uniform[-2,2] strata and floor counts. param-ALLSize/Power.txt line28 gives seeds1044/7044, n200,model4,gamma2,sg1=1,pi.5,K4. ZIP URL/hash and function file hash are retained; no Git commit applies.
- **Reproduction and protected materials.** Private review ZIP `ate-bugni-canay-shaikh-2018-piecewise-heterogeneous-v1-r2.zip` contains the complete generator, exact config/query, truth, independent verification and checks with a SHA-256 manifest. From the supplied student tool root, run `python collect.py check /absolute/path/to/extracted/ate-bugni-canay-shaikh-2018-piecewise-heterogeneous-v1 --run --n 128 --seed 1729`, then pack after reviewing the report. requirements.txt records runtime dependencies. Local checks establish finite schema/replay/numerical checks only; scientific acceptance and maintainer deduplication remain pending. Proposed benchmark fitting, interval coverage experiments and independent-person reproduction have not been run.
