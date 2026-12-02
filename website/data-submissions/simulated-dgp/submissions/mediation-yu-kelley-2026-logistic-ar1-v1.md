# Correlated high dimensional mediators with logistic outcome and contrasting pathways

## Research question

- **Primary domain.** `mediation`
- **Keywords.** Source-grounded mechanism; Nonlinearity; No treatment mediator interaction
- **Question and intended use.** Estimate the precisely defined indirect effect below. Candidate for scientific review; no benchmark acceptance is claimed.
- **Behavior under test.** Correlated mediator coordinates with an AR1 Gaussian law and active pathways of opposite signs. Two outcome types are separate sampling mechanisms; changing signs stays within each family. High dimensional refers to p=100 candidate mediators, not confounders. Source software version 1.0.1; do not confuse its GLM coefficient product with a marginal causal risk contrast.

## Study design and data source

- **Motivation and references.** [Yu, X. and Kelley, K. (2026). Power Enhancement in High-Dimensional Heterogeneous Mediation Analysis. JASA, accepted author manuscript posted 7 October 2026.](https://doi.org/10.1080/01621459.2026.2739445) Locator: Sections 2–4; author CRAN package POEMED 1.0.1, R/simulate_mediation_data.R lines 14–25,173–267. Official source https://github.com/cran/POEMED/blob/master/R/simulate_mediation_data.R . Use the author package worked-example p=100, q=1,d=0 and its source covariance and coefficient presets. Retain both homogeneous and contrasting patterns within one family. Draw nuisance exposure loadings once per mechanism with declared design seed 113; the source package draws these at each call. Python RNG is distributionally equivalent, not R bitwise replication. Target the causal marginal risk-difference NIE, not the GLM coefficient product used by the paper test.
- **Population and sampling.** Independent individuals from the stated structural superpopulation. One row per individual. All scenario parameters are fixed within a generated table. The source table sizes and executed check sizes are distinguished in the symbol table. No model training or bootstrap study has been run.

## DAG and identification

- **Variables and causal structure.** The observed columns and their roles are specified below. Each equation uses its listed substantive parents. Disturbances appear only in the equations. The edge list represents the union over declared scenarios; a zero coefficient removes its arrow.
- **DAG edges.** `A -> M, A -> Y, M -> Y`
- **Assumptions.** Consistency, no interference, independent individuals and the stated exogenous disturbance independence. For observed mediation, conditional exchangeability of treatment and mediator, cross-world independence implied by the independent-error structural model, and positivity identify the natural effect. A source design involving IV or latent variables requires the source-specific conditions discussed in the card; ordinary adjustment alone is not sufficient.

## Variables and data-generating process

- **Variables and observed input.** Every estimator receives only A, M1 through M100, Y. The schema gives binary or real-valued support. No oracle nuisance functions, individual counterfactuals, noise draws, or effect labels are output.
- **Draw order and scenarios.** Draw in the displayed order, using a local NumPy random generator. The check uses n=128 and seed=1729 for every declared scenario, plus a second seed for variation and the original seed for reproducibility. Scenario definitions: {"homogeneous": {"p": 100, "binary": true, "pattern": "homogeneous", "design_seed": 113, "c1": 1.0, "c2": 0.5, "rho": 0.5}, "contrasting": {"p": 100, "binary": true, "pattern": "contrasting", "design_seed": 113, "c1": 1.0, "c2": 0.5, "rho": 0.5}}. Coefficients are not re-drawn per row. Zero-path scenarios remain scenarios of the same family.

### Structural equations

- **Structural parents.** `A -> M, A -> Y, M -> Y`

```math
\begin{aligned}
\tau=(0.1,0.2,0.3,0.4,0.5,\tau_6,\ldots,\tau_p),\quad\tau_j\sim N(0,s_\tau^2)\ (j>5),\\
A\sim N(0,1),\quad M=c_1\tau A+\epsilon_M,\quad\epsilon_M\sim N_p(0,\Sigma),\quad\Sigma_{jk}=\rho^{|j-k|},\\
Y\mid A,M\sim\mathrm{Bern}\{\operatorname{expit}(c_2 A+b^TM)\}.
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| p,j,k,i | Indices and size | p=100 mediators; j,k=1,...,p; i indexes independent people; n=128 smoke check. p is an author package worked-example size, not a claim to rerun the article full grid. |
| tau,s_tau | Exposure to mediator vector | First five loadings .1,.2,.3,.4,.5; remaining independent N(0,.01^2) once with seed113. s_tau=.01. |
| c1,c2,rho | Fixed source/package settings | 1,.5,.5, respectively; no baseline confounders (d=0). |
| b | Outcome mediator vector | Homogeneous first five (3,1.5,0,0,2); contrasting (3,-1.5,0,0,0). All remaining entries zero. |
| A,M,Y | Observed variables | Continuous exposure A (called X in source); full mediator vector and scalar outcome. |
| Sigma,epsilon_M,epsilon_Y | Noise | AR1 mediator disturbance jointly normal, independent of A. Y disturbance independent if continuous. Mediator correlation is dependence among coordinates of a person, not between people. |

## Data-generating process and estimand

- **Estimand.** Joint NIE. $E[Y(1,M(1))-Y(1,M(0))]$ on the marginal risk difference scale; continuous exposure intervention 1 versus 0.
- **Truth check.** For b as declared, v=b^T Sigma b and delta=c1*tau^T b. Let Z~N(0,1). NIE=E[expit(c2+delta+sqrt(v)Z)-expit(c2+sqrt(v)Z)]. Use 256/512-point Gauss-Legendre integration over [-12,12] and independent composite Simpson integration on [-12,12]. The coefficient product is not a binary-outcome risk difference. Under the contrasting pattern delta=0, so the joint risk difference is exactly zero despite active individual paths. See truth.py for the main calculation and verify.py for the separate structural calculation. Numerical validation is not independent-person reproduction or scientific approval.

## Benchmark comparison

- **Output and comparator.** Return the declared scalar effect and a 95% interval. Compare a correctly specified parametric g-computation estimator with a flexible sequential-regression estimator, using identical observed tables and covariates. Proposed evaluation: 1000 attempted replicates per scenario, seeds 100000+r for r=0,...,999; report bias, RMSE, 95% coverage and mean interval length. Keep separate scenario results, and macro-average equally only over scenarios of this family. Report failures and undefined intervals with denominator 1000, plus successful-run metrics with their denominator. This comparison is proposed, not executed; only the collection smoke/truth checks are executed.
- **Scoring and replication.** No bootstrap, PFN training, interval comparison or empirical coverage claim is included in this contribution. Numerical verification tolerances are fixed before checks, not relaxed after failures.

## Materials and access

- **Public materials.** Source article above and its cited public preprint/full text. No paper PDF, copyrighted author code, raw personal records or protected evaluation tables are included. The code is independently written with AI assistance; source sharing terms require maintainer review.
- **Reproduction and protected materials.** Unzip the standalone mechanism ZIP, install requirements.txt, and run the supplied student harness from its root: `python collect.py check PATH_TO_MECHANISM --run --n 128 --seed 1729`. All declared scenarios must pass. Source files, config.json, schema.csv, checks/report.json and MANIFEST.json accompany each ZIP. There are no hidden official test assets. Submit one proposal per PR and transfer its ZIP to the maintainer through the agreed channel. Scientific review and independent-person reproduction remain pending.
