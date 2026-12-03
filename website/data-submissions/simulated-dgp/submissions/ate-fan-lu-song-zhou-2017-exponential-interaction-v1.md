# Fan et al.(2017): exponential-interaction population ATE

## Research question

- **Primary domain.** ate
- **Keywords.** Randomized treatment; Nonlinear heterogeneity; Gaussian covariates
- **Question and intended use.** Can an estimator recover the fixed-profile treatment mean contrast under the source nonlinear Gaussian design? Candidate for evaluation; scientific review pending.
- **Behavior under test.** Recover a population exponential/quadratic Gaussian expectation with skewed observed response.

## Study design and data source

- **Motivation and references.** [Fan, C., Lu, W., Song, R. and Zhou, Y. (2017). Concordance-Assisted Learning for Estimating Optimal Individualized Treatment Regimes. JRSS-B 79(5), 1565–1582. DOI 10.1111/rssb.12216](https://doi.org/10.1111/rssb.12216). Actual reading: NIH accepted author manuscript nihms818975.pdf, 24 PDF pages; author-manuscript pagination, not VOR journal pagination. Published metadata independently checked against publisher.. Accepted manuscript§3.2,PDFp13 bottom unnumbered exponential response equation;PDFp14 / printed manuscriptp14 first paragraph CaseVI specifies baseline,Q,noise andrandomization. Sourcebeta fromPDFp10§3.1. No VOR equation-page claim.
- **Population and sampling.** iid individuals,source n200,p4. Proposed evaluation n200. Source outcome-noiseSD0.5,variance0.25. No missingness.
- **Adaptations.** Evaluate population ATE rather than optimize a treatment regime. Keep the exponential response equation and all source coefficients unchanged. Independent NumPy sampling and collector seed; no exact original experiment seed/table reproduction.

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

- **Variables and observed input.** Only X1–X4,A,Y. Potential responses,source indices,oracle means and outcome noises stay internal.
- **Observed table schema.** The exact exported columns are `X1`, `X2`, `X3`, `X4` (covariate; float; no finite schema bounds); `A` (treatment; binary; schema bounds [0, 1]); `Y` (outcome; float; no finite schema bounds). Bounds here are validation limits; endpoint and atom conventions follow the sampling equations. All methods receive this same observed table; no additional latent or oracle columns are provided. The graph node X groups the baseline coordinates X1 onward; coordinate subscripts in the equations map to those numbered columns.
- **Draw order and scenarios.** Draw four iid standard normals,independent randomized treatment,independent Gaussian noise,then exponentiate the source baseline-plus-treatment index and add noise. CaseVI only;source n200 for source comparison;query not part of ATE configuration.

### Structural equations

- **Structural parents.** `X -> Y, A -> Y`

```math
X_{ij}\overset{\mathrm{iid}}\sim N(0,1),\quad j=1,\ldots,4,\quad A_i\sim\mathrm{Bernoulli}(0.5),\quad\epsilon_i\sim N(0,0.25).
```

```math
b(x)=0.1(1+x_1x_2+0.5x_3^2),\quad q(x)=x_1+x_2-x_3+x_4-1,\quad Y_i=\exp\{b(X_i)+A_iq(X_i)\}+\epsilon_i.
```

```math
\mu_0(x)=\exp\{b(x)\},\quad\mu_1(x)=\exp\{b(x)+q(x)\}.
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`i,n,j`$ | Row and coordinate indices | Independent people; source n=200; j=1,...,4. |
| $`X_i,x`$ | Observed baseline and its value | Four independent standard normal coordinates. |
| $`A_i,a`$ | Assignment and intervention | Independent Bernoulli(0.5); treatment 1 versus 0. |
| $`b,q`$ | Baseline and treatment index | Complete numeric functions displayed above. |
| $`\epsilon_i,Y_i,\mu_a`$ | Noise, response and arm mean | Noise variance 0.25; mu_a=exp(b+a*q); only Y observed. |
| $`\theta`$ | Population ATE | Gaussian-population mean contrast, not an optimal regime value. |


All covariate coordinates are independent; individuals and all treatment/noise draws are mutually independent. N(m,v) uses variance v; noise SD is 0.5, variance 0.25. No within-unit repeated measurements, censoring, missingness or response boundaries.

## Data-generating process and estimand

- **Estimand.** ATE (average treatment effect). $`E[Y(1)-Y(0)]`$ in the full independent-standard-normal population,treatment1 versus0,on the continuous outcome scale. This is not the source optimal-regime value.
- **Truth check.** For X~N(0,I), use E exp(X^T B X+l^T X)=det(I-2B)^(-1/2)*exp(0.5*l^T*(I-2B)^(-1)*l). Here det(I-2B)=0.99*0.9 and l=(1,1,-1,1); ATE=exp(0.1)/sqrt(0.891)*[exp{-1+0.5*(2/0.9+1/0.9+1)}-1]. The matrix is positive definite,so these moments exist. Verify independently by factorized40-point Gauss–Hermite integration. Compare analytic Gaussian quadratic moment with factorizedGauss–Hermite integrals that separately calculate each arm mean. Also check Gaussian baseline,randomized assignment and observable residual variance on40000rows. Shared source constants are disclosed.

## Benchmark comparison

- **Output and comparator.** One scalar populationATE. Proposed comparator:5-fold cross-fittedAIPW with ridge propensity and separate outcome regressions using all observedX,squares andproducts. Every method gets only the same observedtable. No oracle responseindex or propensity. Proposed benchmarkn200,notrun.
- **Scoring and replication.** Proposed only, not executed: 500 attempted tables per declared scenario at the source reference sample size stated above. Reuse the same table and query across methods. Report scenario-specific bias, RMSE, success denominator and failure rate; do not silently retry or discard failures. For valid 95% intervals report coverage and mean length with denominator; additionally report all-attempt coverage counting missing/invalid intervals as noncoverage. Equal scenario weights; aggregate squared errors before taking square root. A scalar query does not establish simultaneous coverage.

- **Check and proposed replicate seeds.** The completed interface check uses n=128 and generator seed1729 for every declared scenario. For the proposed 500-replicate comparison only, replicate r=1,...,500 uses generator seed1729+r-1 within each scenario; generate once and reuse the identical table across methods. Any stochastic estimator uses a separately recorded method seed. These future comparison runs have not been performed.

## Materials and access

- **Public materials.** [Fan, C., Lu, W., Song, R. and Zhou, Y. (2017). Concordance-Assisted Learning for Estimating Optimal Individualized Treatment Regimes. JRSS-B 79(5), 1565–1582. DOI 10.1111/rssb.12216](https://doi.org/10.1111/rssb.12216). Actual reading: NIH accepted author manuscript nihms818975.pdf, 24 PDF pages; author-manuscript pagination, not VOR journal pagination. Published metadata independently checked against publisher.. Accepted manuscript§3.2,PDFp13 bottom unnumbered exponential response equation;PDFp14 / printed manuscriptp14 first paragraph CaseVI specifies baseline,Q,noise andrandomization. Sourcebeta fromPDFp10§3.1. No VOR equation-page claim. Equations and source constants are public source settings. Paper PDFs and any raw source data stay outside the review ZIP. Independently written Python implementation; source-code evidence and its precise version are recorded in source_record.json. Read Lu institutional programcodes.html and linked research/data_codes.zip on 2026-12-02. ZIP contains realdata.R/readme.txt and real datasets, not simulation code. Original experiment seed and a simulation Git commit were not located there; no claim that authors never released them. Source equations independently implemented. Archive URL https://www4.stat.ncsu.edu/~lu/research/data_codes.zip; no Git commit for this ZIP.
- **Reproduction and protected materials.** Private review ZIP `ate-fan-lu-song-zhou-2017-exponential-interaction-v1-r2.zip` contains the complete generator, exact config/query, truth, independent verification and checks with a SHA-256 manifest. From the supplied student tool root, run `python collect.py check /absolute/path/to/extracted/ate-fan-lu-song-zhou-2017-exponential-interaction-v1 --run --n 128 --seed 1729`, then pack after reviewing the report. requirements.txt records runtime dependencies. Local checks establish finite schema/replay/numerical checks only; scientific acceptance and maintainer deduplication remain pending. Proposed benchmark fitting, interval coverage experiments and independent-person reproduction have not been run.
