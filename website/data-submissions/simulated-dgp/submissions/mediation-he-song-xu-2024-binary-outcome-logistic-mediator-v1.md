# Conditional indirect log odds ratio with binary mediator and outcome

## Research question

- **Primary domain.** `mediation`
- **Keywords.** Source-grounded mechanism; Nonlinearity; No treatment mediator interaction
- **Question and intended use.** Estimate the precisely defined indirect effect below. Candidate for scientific review; no benchmark acceptance is claimed.
- **Behavior under test.** The existing He–Song–Xu submission uses a continuous normal mediator and continuous outcome in Section 4. These GLM mechanisms use a binary logistic mediator; binary and continuous outcome mechanisms are distinct conditional sampling laws. Null/alternative coefficient pairs remain scenarios within each family.

## Study design and data source

- **Motivation and references.** [He, Y., Song, P. X.-K. and Xu, G. (2024). Adaptive bootstrap tests for composite null hypotheses in the mediation pathway analysis. JRSS Series B 86(2), 411–434.](https://doi.org/10.1093/jrsssb/qkad129) Locator: arXiv:2310.11630, main Section 5.2 and Supplement E.2 (PDF pages 44–45); Figure 11 null settings and Figure 13 fixed-product alternative at slope ratio 1. Rename source exposure S to A. Retain binary X and conditional target X=0. Select equal positive slopes on the reported fixed-product alternative curve. Do not claim the full bootstrap comparison has run.
- **Population and sampling.** Independent individuals from the stated structural superpopulation. One row per individual. All scenario parameters are fixed within a generated table. The source table sizes and executed check sizes are distinguished in the symbol table. No model training or bootstrap study has been run.

## DAG and identification

- **Variables and causal structure.** The observed columns and their roles are specified below. Each equation uses its listed substantive parents. Disturbances appear only in the equations. The edge list represents the union over declared scenarios; a zero coefficient removes its arrow.
- **DAG edges.** `X -> M, X -> Y, A -> M, A -> Y, M -> Y`
- **Assumptions.** Consistency, no interference, independent individuals and the stated exogenous disturbance independence. For observed mediation, conditional exchangeability of treatment and mediator, cross-world independence implied by the independent-error structural model, and positivity identify the natural effect. A source design involving IV or latent variables requires the source-specific conditions discussed in the card; ordinary adjustment alone is not sufficient.

## Variables and data-generating process

- **Variables and observed input.** Every estimator receives only X, A, M, Y. The schema gives binary or real-valued support. No oracle nuisance functions, individual counterfactuals, noise draws, or effect labels are output.
- **Draw order and scenarios.** Draw in the displayed order, using a local NumPy random generator. The check uses n=128 and seed=1729 for every declared scenario, plus a second seed for variation and the original seed for reproducibility. Scenario definitions: {"original_alternative": {"alpha": 0.5, "beta": 0.5, "binary_outcome": true}, "null_both": {"alpha": 0, "beta": 0, "binary_outcome": true}, "null_m_to_y": {"alpha": 2, "beta": 0, "binary_outcome": true}, "null_a_to_m": {"alpha": 0, "beta": 2, "binary_outcome": true}}. Coefficients are not re-drawn per row. Zero-path scenarios remain scenarios of the same family.

### Structural equations

- **Structural parents.** `X -> M, X -> Y, A -> M, A -> Y, M -> Y`

```math
\begin{aligned}
X\sim\mathrm{Bern}(0.5),\quad A\sim\mathrm{Bern}(0.5),\quad X\perp A,\\
M\mid A,X\sim\mathrm{Bern}\{\mathrm{expit}(-1+\alpha A+X)\},\\
Y\mid A,M,X\sim\mathrm{Bern}\{\mathrm{expit}(-1+\beta M+X+A)\}.
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $i,\,n$ | Rows | $i=1,\ldots,n$ independent people; n=128 for executed check; proposed n=500. |
| $X,\,A$ | Baseline and randomized treatment | Independent Bernoulli(0.5). |
| $M$ | Binary mediator | $\mathrm{logit}\,\Pr(M=1\mid A,X)=-1+\alpha A+X$. |
| $Y$ | Outcome | Conditional law above. |
| $\alpha,\,\beta$ | Two mediation paths | Alternative = .5,.5; null pairs (0,0),(2,0),(0,2); fixed per scenario. |
| $\mathrm{expit}(z)$ | Inverse logit | $1/(1+\exp(-z))$. |
| $\epsilon_Y$ | Outcome disturbance | Only in continuous-outcome case: independent $N(0,0.25)$; binary draws use independent uniform thresholds. |

## Data-generating process and estimand

- **Estimand.** Conditional NIE log odds ratio. $\mathrm{logit}P\{Y(0,M(0))=1\mid X=0\}-\mathrm{logit}P\{Y(0,M(1))=1\mid X=0\}$. This preserves the source reverse direction 0 versus 1 at outcome arm 0.
- **Truth check.** Let $p_0=\mathrm{expit}(-1)$, $p_1=\mathrm{expit}(-1+\alpha)$, $q_0=\mathrm{expit}(-1)$, $q_1=\mathrm{expit}(-1+\beta)$. Set $r_j=q_0+(q_1-q_0)p_j$. The target is $\mathrm{logit}(r_0)-\mathrm{logit}(r_1)$. This is neither the marginal log odds ratio nor the coefficient product. See truth.py for the main calculation and verify.py for the separate structural calculation. Numerical validation is not independent-person reproduction or scientific approval.

## Benchmark comparison

- **Output and comparator.** Return the declared scalar effect and a 95% interval. Compare a correctly specified parametric g-computation estimator with a flexible sequential-regression estimator, using identical observed tables and covariates. Proposed evaluation: 1000 attempted replicates per scenario, seeds 100000+r for r=0,...,999; report bias, RMSE, 95% coverage and mean interval length. Keep separate scenario results, and macro-average equally only over scenarios of this family. Report failures and undefined intervals with denominator 1000, plus successful-run metrics with their denominator. This comparison is proposed, not executed; only the collection smoke/truth checks are executed.
- **Scoring and replication.** No bootstrap, PFN training, interval comparison or empirical coverage claim is included in this contribution. Numerical verification tolerances are fixed before checks, not relaxed after failures.

## Materials and access

- **Public materials.** Source article above and its cited public preprint/full text. No paper PDF, copyrighted author code, raw personal records or protected evaluation tables are included. The code is independently written with AI assistance; source sharing terms require maintainer review.
- **Reproduction and protected materials.** Unzip the standalone mechanism ZIP, install requirements.txt, and run the supplied student harness from its root: `python collect.py check PATH_TO_MECHANISM --run --n 128 --seed 1729`. All declared scenarios must pass. Source files, config.json, schema.csv, checks/report.json and MANIFEST.json accompany each ZIP. There are no hidden official test assets. Submit one proposal per PR and transfer its ZIP to the maintainer through the agreed channel. Scientific review and independent-person reproduction remain pending.
