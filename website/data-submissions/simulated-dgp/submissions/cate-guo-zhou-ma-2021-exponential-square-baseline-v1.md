# Guo et al. (2021): exponential-square-baseline probability-scale CATE

## Research question

- **Primary domain.** cate
- **Keywords.** Binary response; Nonlinear indices; Randomized treatment; Boundary atoms
- **Question and intended use.** Can an estimator recover the probability-scale treatment contrast under the published nonlinear logistic response functions? Candidate for evaluation; scientific review pending.
- **Behavior under test.** Distinguish a log-odds treatment curve from a risk difference while preserving correlated inputs and explicit boundary handling.

## Study design and data source

- **Motivation and references.** [Guo, W., Zhou, X.-H. and Ma, S. (2021). Estimation of Optimal Individualized Treatment Rules Using a Covariate-Specific Treatment Effect Curve With High-Dimensional Covariates. JASA 116(533), 309–321. DOI 10.1080/01621459.2020.1865167](https://doi.org/10.1080/01621459.2020.1865167). Actual reading: VOR publisher PDF with one cover page, journal pp.309–321; read through publisher indexed PDF https://www.tandfonline.com/doi/pdf/10.1080/01621459.2020.1865167%40tfocoll.2021.0.issue-Theory-and-Methods-Special-Issue . User-supplied official supplement dated August 9,2020,22 PDF pages, was also read; it contains theory/proofs, not generation code.. VOR Section 5, PDF p.8 (one publisher cover page included) / journal p.315: unnumbered Example 3 and following data-generation paragraph. CRAN CSTE 3.0.0 fixed mirror commit a2329d6325c9d6495beb2eb5fc2a6fb309af93c7, man/cste_bin.Rd lines 70–73 (same example in R/cste_bin.R) for Gaussian covariance and coordinate clipping. The current software example is not represented as the source 2021 experiment commit.
- **Population and sampling.** Independent synthetic individuals. Source §5 considers n=500,750,1000 and p=10,50,100,500; this version uses p=10,n=500 for proposed comparisons. Smoke n=128. Source coefficient vectors are fixed, not sampled.
- **Adaptations.** Explicitly use coordinate clipping X_j=min(2,max(-2,Z_j)) of correlated Gaussian Z, following the later author-related CSTE example. Paper calls this truncated multivariate normal but does not specify its algorithm; this is a declared adaptation, not a claim of region-conditioned truncated-normal sampling or original-code reproduction. User authorized an explicit adaptation if original code cannot be established. Fix p=10 (one source setting) and a single strictly interior query; source p/n grid and beta coefficient changes are not extra families. Evaluate Bernoulli mean difference expit(b+g)-expit(b) as CATE. Source CSTE is log-odds contrast g and must not be substituted for probability difference. Independent NumPy AR(1) Gaussian recursion with exact source pre-clipping covariance; collector seed is not source R seed.

## DAG and identification

- **Variables and causal structure.** Z is a latent correlated Gaussian vector; observed X is coordinate-clipped Z; A is randomized treatment and Y binary response. The Gaussian innovations affect the outcome only through X, so the observed-coordinate graph is valid.
- **DAG edges.** `X -> Y, A -> Y`
- **Assumptions.** Consistency and no interference; iid individuals; Randomized A independent of covariates and outcome sampling uniforms; Propensity0.5 and binary outcome probabilities in(0,1); Fixed query is strictly inside(-2,2)^10.

```mermaid
flowchart LR
  X["X (clipped baseline covariates)"] --> Y["Y (binary outcome)"]
  A["A (randomized treatment)"] --> Y
```

## Variables and data-generating process

- **Variables and observed input.** Only X1–X10,A,Y. No Z, latent Gaussian innovations, binomial uniforms, fitted curve, oracle probabilities or truth. Query is shared metadata.
- **Observed table schema.** The exact exported columns are `X1`, `X2`, `X3`, `X4`, `X5`, `X6`, `X7`, `X8`, `X9`, `X10` (covariate; float; schema bounds [-2, 2]); `A` (treatment; binary; schema bounds [0, 1]); `Y` (outcome; binary; schema bounds [0, 1]). Bounds here are validation limits; endpoint and atom conventions follow the sampling equations. All methods receive this same observed table; no additional latent or oracle columns are provided. The graph node X groups the baseline coordinates X1 onward; coordinate subscripts in the equations map to those numbered columns.
- **Draw order and scenarios.** Draw iid Gaussian innovations and form AR(1) vector Z; clip all coordinates into[-2,2]; draw independent treatment A; compute source indices, response logit and independent Bernoulli outcome. Example 3; only one n/p/query choice is counted. Misspecification Examples4–5 and coefficient grids are not counted separately.

### Structural equations

- **Structural parents.** `X -> Y, A -> Y`

```math
Z_i\sim N_{10}(0,\Sigma),\quad\Sigma_{jk}=0.5^{|j-k|},\quad X_{ij}=\min\{2,\max(-2,Z_{ij})\},\quad j=1,\ldots,10.
```

```math
A_i\sim\mathrm{Bernoulli}(0.5),\quad A_i\perp X_i,\quad u(x)=(x_1+x_2+x_3)/\sqrt3,\quad v(x)=(x_1-2x_2)/\sqrt5.
```

```math
g(x)=-\exp\{u(x)\}/1.5,\quad b(x)=v(x)^2,\quad\mu_a(x)=\mathrm{expit}\{b(x)+a g(x)\},\quad Y_i\mid X_i,A_i\sim\mathrm{Bernoulli}\{\mu_{A_i}(X_i)\}.
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`i,n,j,k,p`$ | Unit/coordinate indices | iid units, source n=500 in proposed run; p=10,j,k=1,...,10. |
| $`Z_i,\Sigma`$ | Latent Gaussian and covariance | Mean0, unit variances, covariance0.5^abs(j-k), before clipping. |
| $`X_i,x,X_{ij}`$ | Observed baseline | Clip each Z coordinate at -2 and2; columns X1–X10. |
| $`A_i,a`$ | Treatment and intervention | Independent Bernoulli0.5, A=1 versus0. |
| $`u,v`$ | Two source indices | Fixed coefficients1/sqrt3 and(1,-2)/sqrt5 exactly as displayed. |
| $`b,g`$ | Baseline logit and log-odds treatment curve | Exact source Example function with numeric coefficients as displayed. |
| $`\mu_a,Y_i,\mathrm{expit}`$ | Response law | expit(z)=1/(1+exp(-z)); binary Y column. |
| $`x_\star,\tau`$ | Query and scalar CATE | Interior query fixed in private config; risk difference, not g. |


Individuals are independent. Within Z, covariance is 0.5^|j-k| with unit variances before clipping. A and response uniforms are mutually independent and independent of Gaussian draws. Clipping creates atoms at -2 and2, not a conditional continuous truncated-normal law. No separate additive outcome noise or missingness.

## Data-generating process and estimand

- **Estimand.** CATE (conditional average treatment effect on probability scale). $`E[Y(1)-Y(0)\mid X=x_\star]=\mathrm{expit}\{b(x_\star)+g(x_\star)\}-\mathrm{expit}\{b(x_\star)\}`$, randomized treatment1 versus0. This differs from the source log-odds CSTE.
- **Truth check.** Analytic Bernoulli arm probabilities and their difference, independently evaluated using 60-digit Decimal arm probabilities; sine still uses platform math. Verify high-precision arm contrast, zero/negative treatment-path identities, boundary-atom mass and marginal symmetry, randomized treatment and Bernoulli mean residual calibration on30000 generated rows. Shared source equations/config and lack of original2021 script are explicit.

## Benchmark comparison

- **Output and comparator.** One scalar probability-scale CATE at the shared query. Proposed comparator: separate regularized logistic regressions for the two randomized arms using all observed covariates plus squares and pairwise products; fit ridge with a fixed penalty1 and unpenalized intercept. The nonlinear indices are not provided as oracle inputs. Report convergence/arm-absence failures.
- **Scoring and replication.** Proposed only, not executed: 500 attempted tables per declared scenario at the source reference sample size stated above. Reuse the same table and query across methods. Report scenario-specific bias, RMSE, success denominator and failure rate; do not silently retry or discard failures. For valid 95% intervals report coverage and mean length with denominator; additionally report all-attempt coverage counting missing/invalid intervals as noncoverage. Equal scenario weights; aggregate squared errors before taking square root. A scalar query does not establish simultaneous coverage.

- **Check and proposed replicate seeds.** The completed interface check uses n=128 and generator seed1729 for every declared scenario. For the proposed 500-replicate comparison only, replicate r=1,...,500 uses generator seed1729+r-1 within each scenario; generate once and reuse the identical table across methods. Any stochastic estimator uses a separately recorded method seed. These future comparison runs have not been performed.

## Materials and access

- **Public materials.** [Guo, W., Zhou, X.-H. and Ma, S. (2021). Estimation of Optimal Individualized Treatment Rules Using a Covariate-Specific Treatment Effect Curve With High-Dimensional Covariates. JASA 116(533), 309–321. DOI 10.1080/01621459.2020.1865167](https://doi.org/10.1080/01621459.2020.1865167). Actual reading: VOR publisher PDF with one cover page, journal pp.309–321; read through publisher indexed PDF https://www.tandfonline.com/doi/pdf/10.1080/01621459.2020.1865167%40tfocoll.2021.0.issue-Theory-and-Methods-Special-Issue . User-supplied official supplement dated August 9,2020,22 PDF pages, was also read; it contains theory/proofs, not generation code.. VOR Section 5, PDF p.8 (one publisher cover page included) / journal p.315: unnumbered Example 3 and following data-generation paragraph. CRAN CSTE 3.0.0 fixed mirror commit a2329d6325c9d6495beb2eb5fc2a6fb309af93c7, man/cste_bin.Rd lines 70–73 (same example in R/cste_bin.R) for Gaussian covariance and coordinate clipping. The current software example is not represented as the source 2021 experiment commit. Equations and source constants are public source settings. Paper PDFs and any raw source data stay outside the review ZIP. Independently written Python implementation; source-code evidence and its precise version are recorded in source_record.json. Queried author name/DOI, author-related public software, publisher supplement, CRAN CSTE and fixed GitHub CRAN mirror. Located CSTE 3.0.0, whose coauthor list includes Xiaohua Zhou. Mirror https://github.com/cran/CSTE/tree/a2329d6325c9d6495beb2eb5fc2a6fb309af93c7 ; man/cste_bin.Rd lines70–73 clip Gaussian coordinates through two relu calls; Example 1 lines66–89. Public wguo1990 repository listing returned404; no original 2021 experiment script established. Software is later evidence, not proof that the original simulation used the same clipping. No author code copied into the package.
- **Reproduction and protected materials.** Private review ZIP `cate-guo-zhou-ma-2021-exponential-square-baseline-v1-r2.zip` contains the complete generator, exact config/query, truth, independent verification and checks with a SHA-256 manifest. From the supplied student tool root, run `python collect.py check /absolute/path/to/extracted/cate-guo-zhou-ma-2021-exponential-square-baseline-v1 --run --n 128 --seed 1729`, then pack after reviewing the report. requirements.txt records runtime dependencies. Local checks establish finite schema/replay/numerical checks only; scientific acceptance and maintainer deduplication remain pending. Proposed benchmark fitting, interval coverage experiments and independent-person reproduction have not been run.
