# Continuous Gaussian mediator with treatment mediator interaction

## Research question

- **Primary domain.** `mediation`
- **Keywords.** Source-grounded mechanism; Nonlinearity; Interactions
- **Question and intended use.** Estimate the precisely defined indirect effect below. Candidate for scientific review; no benchmark acceptance is claimed.
- **Behavior under test.** Distinct from the already submitted 2012 binary-mediator DGP: the 2014 mediator is continuous Gaussian. The 2014 source repeats the baseline and treatment laws; it does not repeat the binary mediator sampling law.

## Study design and data source

- **Motivation and references.** [Tchetgen Tchetgen, E. J. and Shpitser, I. (2014). Estimation of a semiparametric natural direct effect model incorporating baseline covariates. Biometrika 101(4), 849–864.](https://doi.org/10.1093/biomet/asu044) Locator: Section 3.1, A simulation study of estimators of direct effect; full text https://pmc.ncbi.nlm.nih.gov/articles/PMC4396536/. Observed equations retained. Exposure A and continuous M follow Section 3.1. Target changed from covariate-specific NDE to population NIE at A=1. No paper NIE result is claimed.
- **Population and sampling.** Independent individuals from the stated structural superpopulation. One row per individual. All scenario parameters are fixed within a generated table. The source table sizes and executed check sizes are distinguished in the symbol table. No model training or bootstrap study has been run.

## DAG and identification

- **Variables and causal structure.** The observed columns and their roles are specified below. Each equation uses its listed substantive parents. Disturbances appear only in the equations. The edge list represents the union over declared scenarios; a zero coefficient removes its arrow.
- **DAG edges.** `X1 -> X2, X1 -> X3, X2 -> X3, X1 -> A, X2 -> A, X3 -> A, X1 -> M, X2 -> M, X3 -> M, A -> M, X1 -> Y, X2 -> Y, X3 -> Y, A -> Y, M -> Y`
- **Assumptions.** Consistency, no interference, independent individuals and the stated exogenous disturbance independence. For observed mediation, conditional exchangeability of treatment and mediator, cross-world independence implied by the independent-error structural model, and positivity identify the natural effect. A source design involving IV or latent variables requires the source-specific conditions discussed in the card; ordinary adjustment alone is not sufficient.

## Variables and data-generating process

- **Variables and observed input.** Every estimator receives only X1, X2, X3, A, M, Y. The schema gives binary or real-valued support. No oracle nuisance functions, individual counterfactuals, noise draws, or effect labels are output.
- **Draw order and scenarios.** Draw in the displayed order, using a local NumPy random generator. The check uses n=128 and seed=1729 for every declared scenario, plus a second seed for variation and the original seed for reproducibility. Scenario definitions: {"original": {}}. Coefficients are not re-drawn per row. Zero-path scenarios remain scenarios of the same family.

### Structural equations

- **Structural parents.** `X1 -> X2, X1 -> X3, X2 -> X3, X1 -> A, X2 -> A, X3 -> A, X1 -> M, X2 -> M, X3 -> M, A -> M, X1 -> Y, X2 -> Y, X3 -> Y, A -> Y, M -> Y`

```math
\begin{aligned}
X_1\sim\mathrm{Bern}(0.4),\quad X_2\mid X_1\sim\mathrm{Bern}(0.3+0.4X_1),\\
X_3=-0.024-0.4X_1+0.4X_2+\epsilon_3,\quad\epsilon_3\sim N(0,1),\\
A\mid X\sim\mathrm{Bern}\{\operatorname{expit}(0.4+X_1-X_2+0.1X_3-1.5X_1X_3)\},\\
M=0.5-X_1+0.5X_2-0.9X_3+A-1.5X_1X_3+\epsilon_M,\quad\epsilon_M\sim N(0,1),\\
Y=1+0.2X_1+0.3X_2+1.4X_3-2.5A-3.5M+5AM+\epsilon_Y,\quad\epsilon_Y\sim N(0,1).
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| X1,X2,X3 | Baseline covariates | Distributions and fixed numeric settings above; X is their vector. |
| A | Treatment | Binary; expit(z)=1/(1+exp(-z)). |
| M | Mediator | Continuous Gaussian conditional on A,X; unit variance. |
| Y | Outcome | Continuous; mean is the displayed polynomial in A,M,X. |
| epsilon_3,epsilon_M,epsilon_Y | Disturbances | Independent standard normal draws per individual; independent of preceding exogenous draws. |
| i,n | Sampling indices | i=1,...,n independent rows; n=128 in the executed harness check; proposed n=200,1000. |

## Data-generating process and estimand

- **Estimand.** NIE. $E[Y(1,M(1))-Y(1,M(0))]$ for the source superpopulation on the outcome mean scale.
- **Truth check.** Using the same mediator disturbance, M(1)-M(0)=1. The mediator coefficient in Y(1,m) is -3.5+5=1.5. Thus NIE=1.5 exactly. This differs from the source covariate-specific NDE. See truth.py for the main calculation and verify.py for the separate structural calculation. Numerical validation is not independent-person reproduction or scientific approval.

## Benchmark comparison

- **Output and comparator.** Return the declared scalar effect and a 95% interval. Compare a correctly specified parametric g-computation estimator with a flexible sequential-regression estimator, using identical observed tables and covariates. Proposed evaluation: 1000 attempted replicates per scenario, seeds 100000+r for r=0,...,999; report bias, RMSE, 95% coverage and mean interval length. Keep separate scenario results, and macro-average equally only over scenarios of this family. Report failures and undefined intervals with denominator 1000, plus successful-run metrics with their denominator. This comparison is proposed, not executed; only the collection smoke/truth checks are executed.
- **Scoring and replication.** No bootstrap, PFN training, interval comparison or empirical coverage claim is included in this contribution. Numerical verification tolerances are fixed before checks, not relaxed after failures.

## Materials and access

- **Public materials.** Source article above and its cited public preprint/full text. No paper PDF, copyrighted author code, raw personal records or protected evaluation tables are included. The code is independently written with AI assistance; source sharing terms require maintainer review.
- **Reproduction and protected materials.** Unzip the standalone mechanism ZIP, install requirements.txt, and run the supplied student harness from its root: `python collect.py check PATH_TO_MECHANISM --run --n 128 --seed 1729`. All declared scenarios must pass. Source files, config.json, schema.csv, checks/report.json and MANIFEST.json accompany each ZIP. There are no hidden official test assets. Submit one proposal per PR and transfer its ZIP to the maintainer through the agreed channel. Scientific review and independent-person reproduction remain pending.
