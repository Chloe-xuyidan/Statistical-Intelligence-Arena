# Fan et al.(2017): signed-polynomial nonlinear CATE

## Research question

- **Primary domain.** cate
- **Keywords.** Randomized treatment; Nonlinear heterogeneity; Gaussian covariates
- **Question and intended use.** Can an estimator recover the fixed-profile treatment mean contrast under the source nonlinear Gaussian design? Candidate for evaluation; scientific review pending.
- **Behavior under test.** Recover the signed absolute-polynomial contrast away from its nonlinear zero boundary.

## Study design and data source

- **Motivation and references.** [Fan, C., Lu, W., Song, R. and Zhou, Y. (2017). Concordance-Assisted Learning for Estimating Optimal Individualized Treatment Regimes. JRSS-B 79(5), 1565–1582. DOI 10.1111/rssb.12216](https://doi.org/10.1111/rssb.12216). Actual reading: NIH accepted author manuscript nihms818975.pdf, 24 PDF pages; author-manuscript pagination, not VOR journal pagination. Published metadata independently checked against publisher.. Accepted author-manuscript§3.2,PDFp13 / printed manuscriptp13,unnumbered CaseV display and following randomized propensity paragraph. Eq.(4) and covariate/noise laws inherited from§3.1 PDFp10. No VOR journal-page substitution.
- **Population and sampling.** One independently sampled individual per row. Source randomized trial n=200 with p=4, 500 source repetitions; collection smoke n=128 is not that experiment.
- **Adaptations.** Target a prespecified scalar CATE instead of optimizing a treatment regime; query x_star=(0.3,-0.1,0.2,0.4) is strictly inside Gaussian support and shared with all methods. Use an independent Python implementation and collector RNG; no claim to replay source experiment seeds or its estimator tables.

## DAG and identification

- **Variables and causal structure.** X is the observed pretreatment vector, A is randomized treatment, Y is the observed continuous outcome. Noise is latent. Fixed source coefficient vectors are not redrawn or renormalized in the outcome law.
- **DAG edges.** `X -> Y, A -> Y`
- **Assumptions.** Consistency and no interference; Independent individuals; Randomized treatment independent of covariates and potential outcomes with propensity 0.5; Independent centered outcome noise; Both treatment arms have positive probability at the fixed query.

```mermaid
flowchart LR
  X["X (baseline covariates)"] --> Y["Y (outcome)"]
  A["A (randomized treatment)"] --> Y
```

## Variables and data-generating process

- **Variables and observed input.** Only X1,X2,X3,X4,A,Y are returned. No baseline mean, D(X), counterfactuals, noise or truth columns. Exact fixed query is metadata, not an extra observed row.
- **Observed table schema.** The exact exported columns are `X1`, `X2`, `X3`, `X4` (covariate; float; no finite schema bounds); `A` (treatment; binary; schema bounds [0, 1]); `Y` (outcome; float; no finite schema bounds). Bounds here are validation limits; endpoint and atom conventions follow the sampling equations. All methods receive this same observed table; no additional latent or oracle columns are provided. The graph node X groups the baseline coordinates X1 onward; coordinate subscripts in the equations map to those numbered columns.
- **Draw order and scenarios.** For each row draw four independent standard normals, then independent Bernoulli(0.5) treatment, then independent N(0,0.25) outcome noise, and evaluate the selected case equation. CaseV only. Other parameter/n/query variants not counted.

### Structural equations

- **Structural parents.** `X -> Y, A -> Y`

```math
X_{ij}\overset{\mathrm{iid}}\sim N(0,1),\quad j=1,\ldots,4,\quad A_i\sim\mathrm{Bernoulli}(0.5),\quad\epsilon_i\sim N(0,0.25).
```

```math
b(x)=1+\sin(x_1-x_2+x_3+x_4)+0.5(x_1-x_3)^2,\quad q(x)=x_2-x_1^2+x_3-x_4^2,\quad d(x)=|x_2^2+x_1x_2+x_3x_4|\mathrm{sign}\{q(x)\}.
```

```math
Y_i=b(X_i)+A_id(X_i)+\epsilon_i,\quad\mathrm{sign}(0)=0,\quad\mu_0(x)=b(x),\quad\mu_1(x)=b(x)+d(x).
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`i,n,j`$ | Row and coordinate indices | Independent people; source n=200; j=1,...,4. |
| $`X_i,x`$ | Observed baseline and its value | Four independent standard normal coordinates. |
| $`A_i,a`$ | Assignment and intervention | Independent Bernoulli(0.5); treatment 1 versus 0. |
| $`b,q,d`$ | Baseline, boundary and contrast | Numeric functions displayed above; sign(0)=0. |
| $`\epsilon_i`$ | Additive noise | Normal mean 0, variance 0.25 (SD 0.5), independent of X,A. |
| $`Y_i,\mu_a(x)`$ | Observed response and arm mean | mu_a=b+a*d; only Y is exported. |
| $`x_\star,\tau`$ | Fixed profile and CATE | Query in config; continuous-response mean difference. |


All covariate coordinates are independent; individuals and all treatment/noise draws are mutually independent. N(m,v) uses variance v; noise SD is 0.5, variance 0.25. No within-unit repeated measurements, censoring, missingness or response boundaries.

## Data-generating process and estimand

- **Estimand.** CATE (conditional average treatment effect). $`\tau(x_\star)=E[Y(1)-Y(0)\mid X=x_\star]`$, treatment A=1 versus A=0, on the continuous response scale in the declared Gaussian population.
- **Truth check.** Evaluate the conditional mean contrast at the fixed query analytically. Verification separately subtracts arm means using 60-digit Decimal arithmetic where applicable; sine uses platform math. No Gaussian-noise quadrature is claimed or needed because the additive noise is centered. Compare direct CATE with a separate high-precision arm-mean subtraction, check the exact zero effect at the origin, and diagnose the observable residual mean/variance, Gaussian covariates and randomized assignment on 20,000 generated rows. These routes share the paper equations; they are not an independent person’s reproduction.

## Benchmark comparison

- **Output and comparator.** Return one scalar CATE and optionally a 95% interval at the shared query. Proposed comparator: separate Gaussian-kernel local linear regressions in the two randomized arms, with one bandwidth chosen by five-fold training-table cross-validation from {0.5,1,2,4}; include all four observed covariates and use identical observed inputs/query for every method. Singular fits and absent arms count as failures; no oracle means supplied.
- **Scoring and replication.** Proposed only, not executed: 500 attempted tables per declared scenario at the source reference sample size stated above. Reuse the same table and query across methods. Report scenario-specific bias, RMSE, success denominator and failure rate; do not silently retry or discard failures. For valid 95% intervals report coverage and mean length with denominator; additionally report all-attempt coverage counting missing/invalid intervals as noncoverage. Equal scenario weights; aggregate squared errors before taking square root. A scalar query does not establish simultaneous coverage.

- **Check and proposed replicate seeds.** The completed interface check uses n=128 and generator seed1729 for every declared scenario. For the proposed 500-replicate comparison only, replicate r=1,...,500 uses generator seed1729+r-1 within each scenario; generate once and reuse the identical table across methods. Any stochastic estimator uses a separately recorded method seed. These future comparison runs have not been performed.

## Materials and access

- **Public materials.** [Fan, C., Lu, W., Song, R. and Zhou, Y. (2017). Concordance-Assisted Learning for Estimating Optimal Individualized Treatment Regimes. JRSS-B 79(5), 1565–1582. DOI 10.1111/rssb.12216](https://doi.org/10.1111/rssb.12216). Actual reading: NIH accepted author manuscript nihms818975.pdf, 24 PDF pages; author-manuscript pagination, not VOR journal pagination. Published metadata independently checked against publisher.. Accepted author-manuscript§3.2,PDFp13 / printed manuscriptp13,unnumbered CaseV display and following randomized propensity paragraph. Eq.(4) and covariate/noise laws inherited from§3.1 PDFp10. No VOR journal-page substitution. Equations and source constants are public source settings. Paper PDFs and any raw source data stay outside the review ZIP. Independently written Python implementation; source-code evidence and its precise version are recorded in source_record.json. Read Lu institutional programcodes.html and linked research/data_codes.zip on 2026-12-02. ZIP contains realdata.R/readme.txt and real datasets, not simulation code. Original experiment seed and a simulation Git commit were not located there; no claim that authors never released them. Source equations independently implemented. Archive URL https://www4.stat.ncsu.edu/~lu/research/data_codes.zip; no Git commit for this ZIP.
- **Reproduction and protected materials.** Private review ZIP `cate-fan-lu-song-zhou-2017-signed-polynomial-v1-r2.zip` contains the complete generator, exact config/query, truth, independent verification and checks with a SHA-256 manifest. From the supplied student tool root, run `python collect.py check /absolute/path/to/extracted/cate-fan-lu-song-zhou-2017-signed-polynomial-v1 --run --n 128 --seed 1729`, then pack after reviewing the report. requirements.txt records runtime dependencies. Local checks establish finite schema/replay/numerical checks only; scientific acceptance and maintainer deduplication remain pending. Proposed benchmark fitting, interval coverage experiments and independent-person reproduction have not been run.
