# Joint natural indirect effect in a random directed mediator network

## Research question

- **Primary domain.** `mediation`
- **Keywords.** Source-grounded mechanism; Linear structural model; No treatment mediator interaction
- **Question and intended use.** Estimate the precisely defined indirect effect below. Candidate for scientific review; no benchmark acceptance is claimed.
- **Behavior under test.** Ordered causal dependence among mediators, unlike parallel LSEM mechanisms. The compressed DAG uses M for the full internal mediator DAG, not conditional mediator independence. Freeze graph-level draws; do not count graph seeds as new families.

## Study design and data source

- **Motivation and references.** [Shi, C. and Li, L. (2022). Testing Mediation Effects Using Logic of Boolean Matrices. JASA 117(540), 2014–2027.](https://doi.org/10.1080/01621459.2021.1895177) Locator: Author manuscript https://eprints.lse.ac.uk/108881/1/Testing_Mediation_Effects_Using_Logic_of_Boolean_Matrices.pdf, Section 2.1 equation (1) and Section 6 (PDF page 24). Preserve the source random-graph recipe with d=50,p1=.05,p2=.15. Freeze the graph with a documented design seed separate from the row seed. Target signed joint NIE for an exposure shift 0 to 1; the source tests individual path existence via Boolean reachability, which is not identical to testing a signed joint mean effect.
- **Population and sampling.** Independent individuals from the stated structural superpopulation. One row per individual. All scenario parameters are fixed within a generated table. The source table sizes and executed check sizes are distinguished in the symbol table. No model training or bootstrap study has been run.

## DAG and identification

- **Variables and causal structure.** The observed columns and their roles are specified below. Each equation uses its listed substantive parents. Disturbances appear only in the equations. The edge list represents the union over declared scenarios; a zero coefficient removes its arrow.
- **DAG edges.** `A -> M, A -> Y, M -> Y`
- **Assumptions.** Consistency, no interference, independent individuals and the stated exogenous disturbance independence. For observed mediation, conditional exchangeability of treatment and mediator, cross-world independence implied by the independent-error structural model, and positivity identify the natural effect. A source design involving IV or latent variables requires the source-specific conditions discussed in the card; ordinary adjustment alone is not sufficient.

## Variables and data-generating process

- **Variables and observed input.** Every estimator receives only A, M1 through M50, Y. The schema gives binary or real-valued support. No oracle nuisance functions, individual counterfactuals, noise draws, or effect labels are output.
- **Draw order and scenarios.** Draw in the displayed order, using a local NumPy random generator. The check uses n=128 and seed=1729 for every declared scenario, plus a second seed for variation and the original seed for reproducibility. Scenario definitions: {"original_graph_recipe": {"d": 50, "p1": 0.05, "p2": 0.15, "design_seed": 2917}}. Coefficients are not re-drawn per row. Zero-path scenarios remain scenarios of the same family.

### Structural equations

- **Structural parents.** `A -> M, A -> Y, M -> Y`

```math
\begin{aligned}
W_{jk}=B_{jk}S_{jk}R_{jk}\ (k\lt j),\quad W_{jk}=0\ (k\ge j),\\
B_{jk}\sim\mathrm{Bern}(p_1)\text{ if }k=0\text{ or }j=d+1;\quad B_{jk}\sim\mathrm{Bern}(p_2)\text{ otherwise},\\
S_{jk}\sim\mathrm{Unif}\{-1,1\},\quad R_{jk}\sim U(0.5,2),\\
V_j=1+\sum_{k\lt j}W_{jk}(V_k-1)+\epsilon_j,\quad\epsilon_j\sim N(0,1),\quad j=0,\ldots,d+1,\\
V_0=A,\quad(V_1,\ldots,V_d)=M,\quad V_{d+1}=Y.
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| d,p1,p2 | Source dimensions and graph sparsity | 50,.05,.15; source n=100,200; n=128 check. |
| j,k,i | Indices | 0<=k<j<=d+1; i denotes individual row. |
| W,B,S,R | Graph coefficients | Independent graph-level draws; fixed across every row and repeated generation; design seed 2917. |
| V,A,M,Y | Nodes | Source X vector is renamed V to reserve A for exposure; M groups the 50 internally ordered mediator nodes. |
| epsilon_j | Noise | Independent standard normal per row and node. |
| M internal arrows | Grouped DAG convention | The group M contains all W[j,k] nonzero mediator-to-mediator arrows; the full numerical W is reproducible from design seed and is internal, not an observed data column. |

## Data-generating process and estimand

- **Estimand.** Joint NIE. $E[Y(1,M(1))-Y(1,M(0))]$ for the graph fixed by design_seed, with all mediator nodes intervened jointly.
- **Truth check.** For H=(I-W)^(-1), the total signed exposure effect is H[d+1,0] and the direct edge effect is W[d+1,0]. Their difference equals the joint NIE through the mediator vector. Large positive and negative paths may cancel; this is not the Boolean path-existence parameter. There are no baseline covariates; dimension=0. High dimensional refers to 50 ordered mediators relative to source n=100, not high-dimensional confounders. See truth.py for the main calculation and verify.py for the separate structural calculation. Numerical validation is not independent-person reproduction or scientific approval.

## Benchmark comparison

- **Output and comparator.** Return the declared scalar effect and a 95% interval. Compare a correctly specified parametric g-computation estimator with a flexible sequential-regression estimator, using identical observed tables and covariates. Proposed evaluation: 1000 attempted replicates per scenario, seeds 100000+r for r=0,...,999; report bias, RMSE, 95% coverage and mean interval length. Keep separate scenario results, and macro-average equally only over scenarios of this family. Report failures and undefined intervals with denominator 1000, plus successful-run metrics with their denominator. This comparison is proposed, not executed; only the collection smoke/truth checks are executed.
- **Scoring and replication.** No bootstrap, PFN training, interval comparison or empirical coverage claim is included in this contribution. Numerical verification tolerances are fixed before checks, not relaxed after failures.

## Materials and access

- **Public materials.** Source article above and its cited public preprint/full text. No paper PDF, copyrighted author code, raw personal records or protected evaluation tables are included. The code is independently written with AI assistance; source sharing terms require maintainer review.
- **Reproduction and protected materials.** Unzip the standalone mechanism ZIP, install requirements.txt, and run the supplied student harness from its root: `python collect.py check PATH_TO_MECHANISM --run --n 128 --seed 1729`. All declared scenarios must pass. Source files, config.json, schema.csv, checks/report.json and MANIFEST.json accompany each ZIP. There are no hidden official test assets. Submit one proposal per PR and transfer its ZIP to the maintainer through the agreed channel. Scientific review and independent-person reproduction remain pending.
