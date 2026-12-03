# Cui and Tchetgen Tchetgen (2024): sigmoid nonlinear ATE

## Research question

- **Primary domain.** ate
- **Keywords.** ATE; Confounding; Source-equation reconstruction
- **Question and intended use.** Can estimators recover the population intervention mean contrast under this published data-generating mechanism? Candidate for evaluation; scientific review pending.
- **Behavior under test.** Recover the full-population arm contrast while accounting for the specified baseline response and assignment laws.

## Study design and data source

- **Motivation and references.** [Cui,Y. and Tchetgen Tchetgen,E.J.(2024). Selective machine learning of doubly robust functionals. Biometrika111(2),517–535. DOI10.1093/biomet/asad055; correction111(3),1087,DOI10.1093/biomet/asae032](https://doi.org/10.1093/biomet/asad055). Actual reading: Typeset version of record (19 PDF pages), Biometrika111,517–535, read via publisher PDF/HTML. The published correction asae032 was read separately; it identifies an oversight in Lemma1 and does not state a change to the selected Section7 simulation laws. No claim is made that the original PDF itself incorporated the correction.. VOR§7 Numerical experiments,PDFp13 / journalp529: unnumbered propensity/outcome equations and first/second f(x) display. Continuation PDFp14 / journalp530 for second-scenario statement; correction PDFp1 / journalp1087.
- **Population and sampling.** iid synthetic persons,p5. Source n250/500/1000/2000 and500repetitions; proposed evaluation n500. No missingness, clustering or row-level repeated observations.
- **Adaptations.** Evaluate full-population ATE from both specified arm means instead of treating a counterfactual-mean functional as already an ATE. Make the five-dimensional uniform law explicit as independent coordinates. Source prose says X is uniform on(0,1) with five-variate f; no dependence matrix is given. This product-uniform completion is declared as an implementation adaptation, not a recovered author-code fact. Independent NumPy RNG/noise and collector check seed; no original experiment table reproduction.

## DAG and identification

- **Variables and causal structure.** Observed baseline X precedes treatment A; Y is the observed continuous outcome. All generation innovations, potential outcomes and oracle nuisances are withheld.
- **DAG edges.** `X -> A, X -> Y, A -> Y`
- **Assumptions.** Consistency and no interference; Independent individuals and replicate tables; Conditional treatment exchangeability given observed X; Treatment positivity on source support; Independent centered Gaussian outcome noise.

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

- **Variables and observed input.** Return exactly the X columns specified by schema.csv, binary A and observed continuous Y. No potential outcomes, individual effects, latent errors, propensity, oracle regression or truth columns.
- **Observed table schema.** The exact exported columns are `X1`, `X2`, `X3`, `X4`, `X5` (covariate; float; schema bounds [0, 1]); `A` (treatment; binary; schema bounds [0, 1]); `Y` (outcome; float; no finite schema bounds). Bounds here are validation limits; endpoint and atom conventions follow the sampling equations. All methods receive this same observed table; no additional latent or oracle columns are provided. The graph node X groups the baseline coordinates X1 onward; coordinate subscripts in the equations map to those numbered columns.
- **Draw order and scenarios.** Draw baseline covariates, then treatment given X, then independent outcome noise, and evaluate the selected observed-arm outcome equation. All named parameter settings are scenarios within one source mechanism family. Sample size and seed changes are not new families.

### Structural equations

- **Structural parents.** `X -> A, X -> Y, A -> Y`

```math
X_{ij}\overset{\mathrm{iid}}\sim\mathrm{Uniform}(0,1),\quad j=1,\ldots,5,\quad f_j(x)=\mathrm{expit}\{20(x_j-0.5)\}.
```

```math
e(x)=\mathrm{expit}\{f_1(x)-f_2(x)+f_3(x)-f_4(x)+f_5(x)\},\quad A_i\mid X_i\sim\mathrm{Bernoulli}\{e(X_i)\}.
```

```math
\epsilon_i\sim N(0,1),\quad Y_i=2\{1+\sum_{j=1}^{5}f_j(X_i)+A_i\sum_{j=1}^{5}f_j(X_i)+A_i\}+\epsilon_i.
```

```math
\mu_0(x)=2\{1+\sum_{j=1}^{5}f_j(x)\},\quad\mu_1(x)=2\{2+2\sum_{j=1}^{5}f_j(x)\}.
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`i,n,j,p`$ | Person, sample size and coordinate indices | Independent people; p=5; j=1,...,5; proposed n=500. |
| $`X_i,X_{ij},x,x_j`$ | Observed baseline vector and coordinate values | Five independent Uniform(0,1) coordinates; columns X1–X5; product law is a declared completion. |
| $`f_j,e,\mathrm{expit}`$ | Coordinate transformation and propensity | Numeric f_j is displayed above; e(x)=expit(f1-f2+f3-f4+f5); expit(z)=1/(1+exp(-z)). |
| $`A_i,a`$ | Observed assignment and intervention | Conditional Bernoulli e(X_i); a=1 versus0. |
| $`\epsilon_i`$ | Response disturbance | Normal mean0,variance1, independent of X and assignment innovations; not a graph node. |
| $`\mu_0,\mu_1,Y_i`$ | Arm means and observed outcome | mu0(x)=2*(1+sum_j f_j(x)); mu1(x)=2*(2+2*sum_j f_j(x)); Y is the selected mean plus epsilon. |
| $`\theta`$ | Population ATE | E[mu1(X)-mu0(X)] on the continuous response scale. |


Independent people. Coordinate and noise independence is specified in the equations; outcome SD is the square root of the displayed variance. Treatment draws use independent uniforms conditional on X. No within-unit dependence, missingness or censoring.

## Data-generating process and estimand

- **Estimand.** ATE (average treatment effect). $`\theta=E[Y(1)-Y(0)]`$ over the full declared synthetic population, intervention A=1 versus A=0, on the continuous outcome scale.
- **Truth check.** Symmetry of expit(20*(U-.5)) gives expectation.5; ATE2*(1+5*.5)=7. Independently integrate each source coordinate function by96-point Gauss–Legendre quadrature. Separate arm-mean algebra/integration verifies the target and generated observable residuals test the declared outcome variance. Covariate/assignment law diagnostics use a fixed collector seed. Shared source constants are disclosed; no independent human reproduction or benchmark interval experiment is claimed.

## Benchmark comparison

- **Output and comparator.** One scalar population ATE and optionally a95% interval. Proposed comparator: five-fold cross-fitted AIPW, using ridge logistic propensity and separate ridge outcome regressions with all observed covariates, unpenalized intercept and fixed penalty1. Propensity fit is clipped to[0.01,0.99] only in the proposed estimator; the DGP is never clipped. Missing arms, nonconvergence or nonfinite predictions count as failures. No oracle nuisances are provided.
- **Scoring and replication.** Proposed only, not executed: 500 attempted tables per declared scenario at the source reference sample size stated above. Reuse the same table and query across methods. Report scenario-specific bias, RMSE, success denominator and failure rate; do not silently retry or discard failures. For valid 95% intervals report coverage and mean length with denominator; additionally report all-attempt coverage counting missing/invalid intervals as noncoverage. Equal scenario weights; aggregate squared errors before taking square root. A scalar query does not establish simultaneous coverage.

- **Check and proposed replicate seeds.** The completed interface check uses n=128 and generator seed1729 for every declared scenario. For the proposed 500-replicate comparison only, replicate r=1,...,500 uses generator seed1729+r-1 within each scenario; generate once and reuse the identical table across methods. Any stochastic estimator uses a separately recorded method seed. These future comparison runs have not been performed.

## Materials and access

- **Public materials.** [Cui,Y. and Tchetgen Tchetgen,E.J.(2024). Selective machine learning of doubly robust functionals. Biometrika111(2),517–535. DOI10.1093/biomet/asad055; correction111(3),1087,DOI10.1093/biomet/asae032](https://doi.org/10.1093/biomet/asad055). Actual reading: Typeset version of record (19 PDF pages), Biometrika111,517–535, read via publisher PDF/HTML. The published correction asae032 was read separately; it identifies an oversight in Lemma1 and does not state a change to the selected Section7 simulation laws. No claim is made that the original PDF itself incorporated the correction.. VOR§7 Numerical experiments,PDFp13 / journalp529: unnumbered propensity/outcome equations and first/second f(x) display. Continuation PDFp14 / journalp530 for second-scenario statement; correction PDFp1 / journalp1087. Equations and source constants are public source settings. Paper PDFs and any raw source data stay outside the review ZIP. Independently written Python implementation; source-code evidence and its precise version are recorded in source_record.json. Publisher article/supplement and available author public pages were searched. No original simulation code/seed or fixed experiment commit has been established for this selected equation. No claim is made that the authors never published code; independent source-equation implementation supplied.
- **Reproduction and protected materials.** Private review ZIP `ate-cui-tchetgen-2024-sigmoid-v1-r2.zip` contains the complete generator, exact config/query, truth, independent verification and checks with a SHA-256 manifest. From the supplied student tool root, run `python collect.py check /absolute/path/to/extracted/ate-cui-tchetgen-2024-sigmoid-v1 --run --n 128 --seed 1729`, then pack after reviewing the report. requirements.txt records runtime dependencies. Local checks establish finite schema/replay/numerical checks only; scientific acceptance and maintainer deduplication remain pending. Proposed benchmark fitting, interval coverage experiments and independent-person reproduction have not been run.
