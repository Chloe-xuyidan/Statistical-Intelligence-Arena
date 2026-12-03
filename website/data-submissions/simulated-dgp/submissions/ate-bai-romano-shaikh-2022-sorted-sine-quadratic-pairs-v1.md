# Bai, Romano and Shaikh (2022): heterogeneous sine-quadratic responses under sorted matched pairs

## Research question

- **Primary domain.** ate
- **Keywords.** ATE; Matched pairs; Sorted assignment; Heterogeneity; Nonlinear response
- **Question and intended use.** Can population ATE inference account for post-sampling rank matching under nonlinear heterogeneous arm responses? Candidate for evaluation; scientific review pending.
- **Behavior under test.** Preserve the exact paired allocation and sorted observation order while integrating heterogeneous effects over the original population.

## Study design and data source

- **Motivation and references.** [Bai,Y.,Romano,J.P. and Shaikh,A.M.(2022). Inference in Experiments With Matched Pairs. Journal of the American Statistical Association117(540),1726–1737. DOI10.1080/01621459.2021.1883437](https://doi.org/10.1080/01621459.2021.1883437). Actual reading: Publisher version of record,13PDF pages including cover, obtained from coauthor Bai at yuehaob.github.io/assets/pairs.pdf. Compared selected laws with coauthor-hosted January2021 R code. Article year2022 is distinguished from online publication2021.. VOR Section5,PDFp9 / journal1733 unnumbered potential-outcome display and Models1/2; Model3 and Table1 gamma1,sigma1=1 atPDFp10 / journal1734. Sorted pairing:Theorem4.1 PDFp9 / journal1733; independent within-pair allocation:Assumption2.2 PDFp4 / journal1728. Source n100 denotes pairs,so200 people.
- **Population and sampling.** One person per row;source100pairs/200people and10,000 replications,not executed. Proposed evaluation200people. Table ordering and paired allocation are part of the data design; observed rows and unconditional pairs are not assumed iid.
- **Adaptations.** Use sourceModel3 only; source null/alternative are two scenarios of one family,not two mechanisms. Student-interface n denotes number of people,N,while source n denotes pairs. Require evenN>=2;source100pairs correspond toN200,smokeN128 to64pairs. No singleton pair,discarded row or iid Bernoulli substitution is introduced. Return rows in source-code sorted-pair order. Adjacent returned rows1–2,3–4,... are the actual pairs,so the design index is preserved by ordering and the shared rule; no hidden pair identifier or omitted dependence is assumed. Independent NumPy implementation and collector seed; exact source R streams and method tables are not reproduced.

## DAG and identification

- **Variables and causal structure.** X denotes the full sampled baseline vector,A the joint paired treatment allocation andY the observed response vector. The compressed DAG uses whole-table nodes:assignment depends onX through matching even though each individual has marginal propensity1/2. Pair structure is visible as adjacent sorted rows.
- **DAG edges.** `X -> A, X -> Y, A -> Y`
- **Assumptions.** Consistency and no interference; iid individual potential-outcome/baseline tuples before matching; The joint allocation is independent of potential outcomes conditional on fullbaseline; Independent fair orientation in every pair; Even number of people;both individual treatment values have conditional probability1/2.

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

- **Variables and observed input.** Return exactlyX1,A,Y,in increasingX order;adjacent rows form pairs. All methods receive the same ordering and pairing rule. No potential outcomes,noise,conditional means or truth columns. There is no missing data,latentpair effect or repeated measurement of a person.
- **Observed table schema.** The exact exported columns are `X1` (covariate; float; schema bounds [0, 1]); `A` (treatment; binary; schema bounds [0, 1]); `Y` (outcome; float; no finite schema bounds). Bounds here are validation limits; endpoint and atom conventions follow the sampling equations. All methods receive this same observed table; no additional latent or oracle columns are provided. The graph node X groups the baseline coordinates X1 onward; coordinate subscripts in the equations map to those numbered columns.
- **Draw order and scenarios.** DrawN iid Uniform baselines and independent Normal(0,1) arm errors;construct both source arm responses;stably sort all person records byX;pair adjacent records;draw one independent fair orientation perpair and selectY. Source theta=.25 alternative andtheta0 weak null. Other source models,gamma/noise/sample-size variants are not counted as new families in this contribution.

### Structural equations

- **Structural parents.** `X -> A, X -> Y, A -> Y`

```math
X_i\overset{\mathrm{iid}}\sim\mathrm{Uniform}(0,1),\quad\epsilon_{0i},\epsilon_{1i}\overset{\mathrm{iid}}\sim N(0,1),\quad Y_i(0)=\sin(X_i-0.5)+\epsilon_{0i},\quad Y_i(1)=\theta+\sin(X_i-0.5)+X_i^2-1/3+\epsilon_{1i}.
```

```math
N=2M,\quad X_{\pi(1)}\le\cdots\le X_{\pi(N)},\quad B_j\overset{\mathrm{iid}}\sim\mathrm{Bernoulli}(0.5),\quad A_{\pi(2j-1)}=B_j,\quad A_{\pi(2j)}=1-B_j,\quad j=1,\ldots,M.
```

```math
Y_i=A_iY_i(1)+(1-A_i)Y_i(0),\quad (X_{\pi(k)},A_{\pi(k)},Y_{\pi(k)})\ \text{returned in order}\ k=1,\ldots,N,\quad\theta\in\{0,0.25\}.
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`i,k,N,M,j`$ | Person,returned row,person count,pair count and pair index | SourceM100,N200;interface n=N;N mustbe even; j1,...,M. |
| $`X_i,\pi`$ | Baseline and sorting permutation | Uniform(0,1) before stable sorting;observedX1 sorted;adjacent rows arepairs. |
| $`\epsilon_{ai},Y_i(a),Y_i`$ | Independent arm innovations,potentials and observed response | Normal mean0,variance1;only selectedY observed. |
| $`\theta`$ | Source mean shift and population ATE | 0 or0.25;populationE[X^2]=1/3;CATE varies withX. |
| $`B_j,A_i`$ | Pair orientation and observed treatment | Independent Bernoulli(.5) coins acrosspairs;exactlyone treated perpair. |


Before matching,all baseline draws and twoGaussian arm innovations are mutually independent,as verified in author code. Conditional on fullX,the per-pair coins are mutually independent and independent ofpotential outcomes. Within-pair labels sum to1. Sorting and full-sample matching couple observed rows;no iid-row analysis is asserted.

## Data-generating process and estimand

- **Estimand.** ATE. $`E[Y(1)-Y(0)]`$ under the source Uniform[0,1] superpopulation,treatment1 versus0. Conditional contrast is theta+x^2-1/3;the population target equals source theta because E[X^2]=1/3. This is not the noisy realized finite-population effect.
- **Truth check.** Population mean contrast is theta+E[X^2]-1/3=theta. The common sine curve cancels andGaussian noises arecentered. Independent verification separately integrates both armmeans with64pointGauss–Legendre quadrature;source weak-null and treatment-shift identities are checked. Separate Uniform arm integrals;zero population-ATE weak null;shift identity;observableGaussian residuals andUniform moments;stable sorted output and exactone-treated adjacency forN2,4,6,128,200;orientation calibration. No iid-row variance assumption,source R RNG replay orcoverage experiment isclaimed.

## Benchmark comparison

- **Output and comparator.** Return scalar populationATE. Proposed baseline:average treated-minus-control difference acrossreturned adjacentpairs,with standard paired-t uncertainty (potentially conservative as discussed in source);compare with source adjusted variance estimator. UseonlyX1,A,Y andthe samepairing/order metadata. Missing/invalidintervals countas failures;fitting isnotexecuted.
- **Scoring and replication.** Proposed only, not executed: 500 attempted tables per declared scenario at the source reference sample size stated above. Reuse the same table and query across methods. Report scenario-specific bias, RMSE, success denominator and failure rate; do not silently retry or discard failures. For valid 95% intervals report coverage and mean length with denominator; additionally report all-attempt coverage counting missing/invalid intervals as noncoverage. Equal scenario weights; aggregate squared errors before taking square root. A scalar query does not establish simultaneous coverage.

- **Check and proposed replicate seeds.** The completed interface check uses n=128 and generator seed1729 for every declared scenario. For the proposed 500-replicate comparison only, replicate r=1,...,500 uses generator seed1729+r-1 within each scenario; generate once and reuse the identical table across methods. Any stochastic estimator uses a separately recorded method seed. These future comparison runs have not been performed.

## Materials and access

- **Public materials.** [Bai,Y.,Romano,J.P. and Shaikh,A.M.(2022). Inference in Experiments With Matched Pairs. Journal of the American Statistical Association117(540),1726–1737. DOI10.1080/01621459.2021.1883437](https://doi.org/10.1080/01621459.2021.1883437). Actual reading: Publisher version of record,13PDF pages including cover, obtained from coauthor Bai at yuehaob.github.io/assets/pairs.pdf. Compared selected laws with coauthor-hosted January2021 R code. Article year2022 is distinguished from online publication2021.. VOR Section5,PDFp9 / journal1733 unnumbered potential-outcome display and Models1/2; Model3 and Table1 gamma1,sigma1=1 atPDFp10 / journal1734. Sorted pairing:Theorem4.1 PDFp9 / journal1733; independent within-pair allocation:Assumption2.2 PDFp4 / journal1728. Source n100 denotes pairs,so200 people. Equations and source constants are public source settings. Paper PDFs and any raw source data stay outside the review ZIP. Independently written Python implementation; source-code evidence and its precise version are recorded in source_record.json. Author research page links webfiles/pais-code.R (missing r),which returns404. Checked the corrected author-hosted webfiles/pairs-code.R and successfully obtained the January2021 source. genBaseline lines21–50 and75–82 gives independent uniform/normal draws and selectedModel3; matchNbp lines200–207 sorts one-dimensionalX and pairs adjacent ranks; genData lines215–241 reindexes according to pairs and samples independent signs within pairs. Record actual downloaded URL and SHA-256; no Git commit is asserted for a standalone R file. Other model/code issues are not imported into this selectedModel3.
- **Reproduction and protected materials.** Private review ZIP `ate-bai-romano-shaikh-2022-sorted-sine-quadratic-pairs-v1-r2.zip` contains the complete generator, exact config/query, truth, independent verification and checks with a SHA-256 manifest. From the supplied student tool root, run `python collect.py check /absolute/path/to/extracted/ate-bai-romano-shaikh-2022-sorted-sine-quadratic-pairs-v1 --run --n 128 --seed 1729`, then pack after reviewing the report. requirements.txt records runtime dependencies. Local checks establish finite schema/replay/numerical checks only; scientific acceptance and maintainer deduplication remain pending. Proposed benchmark fitting, interval coverage experiments and independent-person reproduction have not been run.
