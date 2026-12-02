# Complier natural indirect effect with continuous mediator instrument

## Research question

- **Primary domain.** `mediation`
- **Keywords.** Source-grounded mechanism; Nonlinearity; Interactions
- **Question and intended use.** Estimate the precisely defined indirect effect below. Candidate for scientific review; no benchmark acceptance is claimed.
- **Behavior under test.** Continuous mediator instrument and correlated unobserved disturbances, with a complier NIE target. Alpha/beta values are scenarios within this one family. Ordinary mediator adjustment is invalid; source IV identification is required.

## Study design and data source

- **Motivation and references.** [Frölich, M. and Huber, M. (2017). Direct and indirect treatment effects—causal chains and mediation analysis with instrumental variables. JRSS Series B 79(5), 1645–1666.](https://doi.org/10.1111/rssb.12232) Locator: Published Section 4, simulation for Theorem 1 (first displayed DGP). Published full text https://academic.oup.com/jrsssb/article/79/5/1645/7040990 . Rename D to A. Retain the source Gaussian correlated disturbances and all observed-data equations. Target the source complier NIE at outcome arm 1, not a population ATE. Only the continuous-IV setting is included in this delivery.
- **Population and sampling.** Independent individuals from the stated structural superpopulation. One row per individual. All scenario parameters are fixed within a generated table. The source table sizes and executed check sizes are distinguished in the symbol table. No model training or bootstrap study has been run.

## DAG and identification

- **Variables and causal structure.** The observed columns and their roles are specified below. Each equation uses its listed substantive parents. Disturbances appear only in the equations. The edge list represents the union over declared scenarios; a zero coefficient removes its arrow.
- **DAG edges.** `X -> Z2, X -> A, X -> M, X -> Y, Z1 -> A, Z2 -> M, A -> M, A -> Y, M -> Y, X_latent -> A, X_latent -> M, X_latent -> Y, X -> Z1`
- **Assumptions.** Consistency, no interference, IV exclusion and exogeneity conditional on X. Treatment monotonicity and relevant instrument; mediator monotonicity/control-function assumptions from source Theorem1. Complier target; correlated unobserved errors preclude standard sequential exchangeability.

## Variables and data-generating process

- **Variables and observed input.** Every estimator receives only X, Z1, Z2, A, M, Y. The schema gives binary or real-valued support. No oracle nuisance functions, individual counterfactuals, noise draws, or effect labels are output.
- **Draw order and scenarios.** Draw in the displayed order, using a local NumPy random generator. The check uses n=128 and seed=1729 for every declared scenario, plus a second seed for variation and the original seed for reproducibility. Scenario definitions: {"original_alpha1_beta0": {"alpha": 1, "beta": 0, "discrete": false}, "original_alpha1_beta1": {"alpha": 1, "beta": 1, "discrete": false}, "original_alpha2_beta0": {"alpha": 2, "beta": 0, "discrete": false}, "original_alpha2_beta1": {"alpha": 2, "beta": 1, "discrete": false}, "original_alpha3_beta0": {"alpha": 3, "beta": 0, "discrete": false}, "original_alpha3_beta1": {"alpha": 3, "beta": 1, "discrete": false}}. Coefficients are not re-drawn per row. Zero-path scenarios remain scenarios of the same family.

### Structural equations

- **Structural parents.** `X -> Z2, X -> A, X -> M, X -> Y, Z1 -> A, Z2 -> M, A -> M, A -> Y, M -> Y, X_latent -> A, X_latent -> M, X_latent -> Y, X -> Z1`

```math
\begin{aligned}
X,P\sim N(0,1),\quad (\epsilon_Y,\epsilon_M,\epsilon_A)\sim N_3(0,\Sigma),\quad\Sigma_{jj}=1,\ \Sigma_{jk}=0.5\ (j\ne k),\\
Q\sim N(0,1),\quad Z_1=1(0.5X+P>0),\quad Z_2=0.5X+Q,\\
A=1(\alpha Z_1+0.5X+\epsilon_A>0.5\alpha),\\
M=\alpha Z_2+0.5A+0.5X+\epsilon_M,\\
Y=A+M+\beta AM+0.5X+\epsilon_Y.
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $X,\,P,\,Q$ | Exogenous baseline and instrument draws | Independent; $X$,$P$ standard normal; $Q$ as above; independent of the joint Gaussian disturbances. |
| $\Sigma,\,\epsilon_Y,\,\epsilon_M,\,\epsilon_A$ | Unobserved joint disturbances | Unit diagonal and all off-diagonal correlations 0.5; not output. |
| $X_{\mathrm{latent}}$ | DAG shared latent cause | Three-dimensional independent-normal root that generates the correlated disturbance vector by a Cholesky transform; no observed column. |
| $Z_1,\,Z_2$ | Observed instruments | Equations above; excluded from the outcome except through $A$,$M$. |
| $A,\,M,\,Y$ | Treatment mediator outcome | One individual per row; n=128 check, source n=1250,5000. |
| $\alpha,\,\beta$ | Source scenarios | Continuous-IV case $\alpha\in\{1,2,3\}$, $\beta\in\{0,1\}$; six scenarios of one family. |
| $i,\,\mathbf{1}(\cdot)$ | Index and indicator | Independent rows $i=1,\ldots,n$; indicator is 1 exactly when its condition holds. |

## Data-generating process and estimand

- **Estimand.** Complier NIE. $E[Y(1,M(1))-Y(1,M(0))\mid A(Z_1=1)>A(Z_1=0)]$, holding the mediator instrument and all pre-treatment roots fixed under the contrast.
- **Truth check.** $M(1)-M(0)=0.5$ for every individual. $Y(1,m)$ has mediator slope $1+\beta$, so the source complier NIE is $0.5(1+\beta)$ exactly. No complier label is observed. Correlated disturbances invalidate ordinary sequential exchangeability. Identification uses the source IV exclusion/exogeneity conditional on X, treatment monotonicity, mediator monotonicity/control-function assumptions and relevance. The fixed structural effect also holds for compliers without needing to estimate their proportion. See truth.py for the main calculation and verify.py for the separate structural calculation. Numerical validation is not independent-person reproduction or scientific approval.

## Benchmark comparison

- **Output and comparator.** Return the complier NIE and a 95% interval. Compare the source IV control-function/weighting estimator with a parametric IV structural estimator. A naive mediator-adjusted regression may be reported only as an intentionally invalid reference under the declared unmeasured confounding. Use identical observed X,Z1,Z2,A,M,Y for each method; no method receives latent disturbances or compliance labels. Proposed comparison:1000 attempted replicates per scenario, identical seed/table pairing across methods; report bias, RMSE,95% coverage,interval length and failure rates. Keep per-scenario results and equally weighted family summaries. Failures remain in the attempted-run denominator. Only smoke/truth checks have been executed.

- **Scoring and replication.** No bootstrap, PFN training, interval comparison or empirical coverage claim is included in this contribution. Numerical verification tolerances are fixed before checks, not relaxed after failures.

## Materials and access

- **Public materials.** Source article above and its cited public preprint/full text. No paper PDF, copyrighted author code, raw personal records or protected evaluation tables are included. The code is independently written with AI assistance; source sharing terms require maintainer review.
- **Reproduction and protected materials.** Unzip the standalone mechanism ZIP, install requirements.txt, and run the supplied student harness from its root: `python collect.py check PATH_TO_MECHANISM --run --n 128 --seed 1729`. All declared scenarios must pass. Source files, config.json, schema.csv, checks/report.json and MANIFEST.json accompany each ZIP. There are no hidden official test assets. Submit one proposal per PR and transfer its ZIP to the maintainer through the agreed channel. Scientific review and independent-person reproduction remain pending.
