# Matched mediator and trait pairs under a shared exposure

## Research question

- **Primary domain.** `mediation`
- **Keywords.** Source-grounded mechanism; Linear structural model; No treatment mediator interaction
- **Question and intended use.** Estimate the precisely defined indirect effect below. Candidate for scientific review; no benchmark acceptance is claimed.
- **Behavior under test.** Multiple matched outcomes under one shared exposure, not a parallel-mediator scalar-outcome LSEM. J=5000 candidate pathways exceeds source n=250,1000. No baseline confounders. No FWER/FDR experiment has been run.

## Study design and data source

- **Motivation and references.** [Dai, J. Y., Stanford, J. L. and LeBlanc, M. (2022). A multiple-testing procedure for high-dimensional mediation hypotheses. JASA 117(537), 198–213.](https://doi.org/10.1080/01621459.2020.1765785) Locator: Section 3, Simulation study; full text https://pmc.ncbi.nlm.nih.gov/articles/PMC8991388/ . Sparse alternatives: pi00=.88,pi01=pi10=.05,pi11=.02; tau=1. Retain all J=5000 independent mediator/trait pairs and the shared Bernoulli(.2) exposure. Canonically order hypothesis groups: first100 H11, next250 H10, next250 H01, remaining4400 H00. The source specifies proportions but not a required naming order; this is an explicit indexing convention. Scalar interface targets pair1; full vector truths are recoverable from the formula. Do not sum all mediators into one outcome.
- **Population and sampling.** Independent individuals from the stated structural superpopulation. One row per individual. All scenario parameters are fixed within a generated table. The source table sizes and executed check sizes are distinguished in the symbol table. No model training or bootstrap study has been run.

## DAG and identification

- **Variables and causal structure.** The observed columns and their roles are specified below. Each equation uses its listed substantive parents. Disturbances appear only in the equations. The edge list represents the union over declared scenarios; a zero coefficient removes its arrow.
- **DAG edges.** `A -> M, M -> Y`
- **Assumptions.** Consistency, no interference, independent individuals and the stated exogenous disturbance independence. For observed mediation, conditional exchangeability of treatment and mediator, cross-world independence implied by the independent-error structural model, and positivity identify the natural effect. A source design involving IV or latent variables requires the source-specific conditions discussed in the card; ordinary adjustment alone is not sufficient.

## Variables and data-generating process

- **Variables and observed input.** Every estimator receives only A, M1 through M5000, Y1 through Y5000. The schema gives binary or real-valued support. No oracle nuisance functions, individual counterfactuals, noise draws, or effect labels are output.
- **Draw order and scenarios.** Draw in the displayed order, using a local NumPy random generator. The check uses n=128 and seed=1729 for every declared scenario, plus a second seed for variation and the original seed for reproducibility. Scenario definitions: {"original_sparse_alternative": {"J": 5000}}. Coefficients are not re-drawn per row. Zero-path scenarios remain scenarios of the same family.

### Structural equations

- **Structural parents.** `A -> M, M -> Y`

```math
\begin{aligned}
A\sim\mathrm{Bern}(0.2),\quad M_j=\alpha_j A+\epsilon_{M,j},\quad Y_j=\beta_j M_j+\epsilon_{Y,j},\\
\epsilon_{M,j},\epsilon_{Y,j}\sim N(0,1)\text{ mutually independently over all }j,\\
(\alpha_j,\beta_j)=(.2,.3)\ (1\le j\le100),\quad(.2,0)\ (101\le j\le350),\\
(\alpha_j,\beta_j)=(0,.3)\ (351\le j\le600),\quad(0,0)\ (601\le j\le5000).
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| i,n | Individual rows | Source n=250,1000; check n=128; all pairs share each individual exposure. |
| j,J | Matched trait index | 1,...,5000; pair-specific outcome Yj receives Mj only. |
| A | Exposure | Bernoulli(.2). |
| M_j,Y_j | Observed mediator trait pair | Both continuous; two output columns per pair. |
| alpha_j,beta_j | Source coefficients with canonical group labels | Coefficients in equations; group sizes100,250,250,4400. |
| epsilon_M,j;epsilon_Y,j | Disturbances | All standard normal, mutually independent and independent of A. |

## Data-generating process and estimand

- **Estimand.** Pair 1 NIE. $E[Y_1(1,M_1(1))-Y_1(1,M_1(0))]$; other pairs follow the same definition with index j.
- **Truth check.** For every j, NIE_j=alpha_j*beta_j. Pair1=.2*.3=.06. There are100 active pairs and4900 zero effects. Multiple outcomes and pair correspondence must be retained: treating all M as parents of a common Y changes the source mechanism. Full benchmark evaluation should test the 5000 pair effects and score FWER/FDR, as well as the declared scalar estimate; scalar checker alone does not establish multiple-testing validity. See truth.py for the main calculation and verify.py for the separate structural calculation. Numerical validation is not independent-person reproduction or scientific approval.

## Benchmark comparison

- **Output and comparator.** Return the declared scalar effect and a 95% interval. Compare a correctly specified parametric g-computation estimator with a flexible sequential-regression estimator, using identical observed tables and covariates. Proposed evaluation: 1000 attempted replicates per scenario, seeds 100000+r for r=0,...,999; report bias, RMSE, 95% coverage and mean interval length. Keep separate scenario results, and macro-average equally only over scenarios of this family. Report failures and undefined intervals with denominator 1000, plus successful-run metrics with their denominator. This comparison is proposed, not executed; only the collection smoke/truth checks are executed.
- **Scoring and replication.** No bootstrap, PFN training, interval comparison or empirical coverage claim is included in this contribution. Numerical verification tolerances are fixed before checks, not relaxed after failures.

## Materials and access

- **Public materials.** Source article above and its cited public preprint/full text. No paper PDF, copyrighted author code, raw personal records or protected evaluation tables are included. The code is independently written with AI assistance; source sharing terms require maintainer review.
- **Reproduction and protected materials.** Unzip the standalone mechanism ZIP, install requirements.txt, and run the supplied student harness from its root: `python collect.py check PATH_TO_MECHANISM --run --n 128 --seed 1729`. All declared scenarios must pass. Source files, config.json, schema.csv, checks/report.json and MANIFEST.json accompany each ZIP. There are no hidden official test assets. Submit one proposal per PR and transfer its ZIP to the maintainer through the agreed channel. Scientific review and independent-person reproduction remain pending.
