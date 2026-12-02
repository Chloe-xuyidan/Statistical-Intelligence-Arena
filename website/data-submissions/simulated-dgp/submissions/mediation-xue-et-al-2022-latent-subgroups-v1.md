# Latent subgroups with different active mediator sets

## Research question

- **Primary domain.** `mediation`
- **Keywords.** Source-grounded mechanism; Linear structural model; Interactions
- **Question and intended use.** Estimate the precisely defined indirect effect below. Candidate for scientific review; no benchmark acceptance is claimed.
- **Behavior under test.** Unobserved strata alter both direct effects and mediator-specific causal paths. A latent root X_latent represents subgroup, not an observed baseline covariate. Interactions are C-by-A and C-by-M. Different strength settings remain one family. Thirty mediators at source n200 is not labeled high dimensional.

## Study design and data source

- **Motivation and references.** [Xue, F. et al. (2022). Heterogeneous Mediation Analysis on Epigenomic PTSD and Traumatic Stress in a Predominantly African American Cohort. JASA 117(540), 1669–1683.](https://doi.org/10.1080/01621459.2022.2089572) Locator: Section4 Setting2 and Figure6; equations(1)–(2); https://pmc.ncbi.nlm.nih.gov/articles/PMC9980467/ . Figure6 explicitly gives subgroup1 active M1,M2,M3 and subgroup2 active M2,M3,M4. Rename source exposure X to A and latent subgroup C to X_latent. Preserve source fixed allocation n1:n2=50:150 at n200; use nearest feasible quarter allocation for arbitrary harness n, with randomized row order. Target the fixed-composition average total NIE for A=1 versus0 instead of individual mediator selection. Declare hidden subgroup; do not expose it to estimators.
- **Population and sampling.** One row per individual under fixed latent subgroup allocation: n1=round(n/4), n2=n-n1; source n=200 has n1=50 and n2=150. Generate independent exposure and error draws conditional on this allocation, then randomly permute rows. Marginal subgroup labels are dependent because the group counts are fixed; this is not iid mixture sampling. The estimand averages over this fixed composition. No model training or bootstrap study has been run.

## DAG and identification

- **Variables and causal structure.** The observed columns and their roles are specified below. Each equation uses its listed substantive parents. Disturbances appear only in the equations. The edge list represents the union over declared scenarios; a zero coefficient removes its arrow.
- **DAG edges.** `X_latent -> M, X_latent -> Y, A -> M, A -> Y, M -> Y`
- **Assumptions.** Consistency and well-defined structural interventions; no interference. Fixed latent subgroup allocation, independent exogenous errors within subgroups. Source-specific structured mixture identification assumptions are required; ordinary mediator adjustment is not justified with the subgroup hidden. The simulator provides structural truth; scientific review must assess observational identification under the source model. In subgroup1, b1^T theta1=3s; in subgroup2 b2^T theta2=3s, hence the composition-averaged joint NIE=3s for any feasible allocation. Although individual pathways differ by latent subgroup, total joint NIE does not cancel. Hidden C is an unmeasured mediator–outcome common cause/effect modifier; generic sequential exchangeability given A alone is not justified. Identification of subgroup effects requires the source structured mixture assumptions; do not promise nonparametric identification from ordinary adjustment. Source n=200 check is stratified, not iid random mixture.

## Variables and data-generating process

- **Variables and observed input.** Every estimator receives only A, M1 through M30, Y. The schema gives binary or real-valued support. No oracle nuisance functions, individual counterfactuals, noise draws, or effect labels are output.
- **Draw order and scenarios.** Draw in the displayed order, using a local NumPy random generator. The check uses n=128 and seed=1729 for every declared scenario, plus a second seed for variation and the original seed for reproducibility. Scenario definitions: {"original_strength0p5": {"strength": 0.5, "p": 30}, "original_strength1": {"strength": 1, "p": 30}, "original_strength4": {"strength": 4, "p": 30}}. Coefficients are not re-drawn per row. Zero-path scenarios remain scenarios of the same family.

### Structural equations

- **Structural parents.** `X_latent -> M, X_latent -> Y, A -> M, A -> Y, M -> Y`

```math
\begin{aligned}
A_i\sim N(0,1),\quad\epsilon_{M,i}\sim N_{30}(0,I),\quad\epsilon_{Y,i}\sim N(0,1),\\
M_i=b_{C_i}A_i+\epsilon_{M,i},\quad Y_i=\beta_{C_i}A_i+\theta_{C_i}^TM_i+\epsilon_{Y,i},\\
b_1=(1,1,1,0,0,\ldots),\quad b_2=(-1,-1,-1,-1,0,\ldots),\\
\theta_1=(s,s,s,0,0,\ldots),\quad\theta_2=(0,-s,-s,-s,0,\ldots),\\
\beta_1=0.5,\quad\beta_2=-0.5,\quad s\in\{0.5,1,4\}.
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| i,n,C_i,X_latent | Rows and hidden subgroup | Source n=200 with50 subgroup1 and150 subgroup2; at arbitrary n assign round(n/4) to1 and rest2; permute row order. C_i is hidden. |
| A_i | Exposure | Independent standard normal within strata. |
| M_i,j,p | Mediator vector | p=30;j=1,...,30; observed. |
| b1,b2,theta1,theta2,beta1,beta2,s | Source Figure6 coefficients | All nonzero coefficients explicitly substituted above; s=.5,1,4 scenarios. |
| epsilon_M,epsilon_Y,I | Noise and identity | Independent within subgroup and across rows given allocation; I is30x30 identity. Latent allocation creates exchangeable stratified sampling rather than iid mixture labels. |

## Data-generating process and estimand

- **Estimand.** Composition averaged joint NIE. $\sum_{c=1}^2 (n_c/n)E[Y(1,M(1))-Y(1,M(0))\mid C=c]$, with subgroup composition fixed at generation.
- **Truth check.** In subgroup1, b1^T theta1=3s; in subgroup2 b2^T theta2=3s, hence the composition-averaged joint NIE=3s for any feasible allocation. Although individual pathways differ by latent subgroup, total joint NIE does not cancel. Hidden C is an unmeasured mediator–outcome common cause/effect modifier; generic sequential exchangeability given A alone is not justified. Identification of subgroup effects requires the source structured mixture assumptions; do not promise nonparametric identification from ordinary adjustment. Source n=200 check is stratified, not iid random mixture. See truth.py for the main calculation and verify.py for the separate structural calculation. Numerical validation is not independent-person reproduction or scientific approval.

## Benchmark comparison

- **Output and comparator.** Return the declared composition-averaged NIE and, separately, mediator-specific subgroup summaries. Compare the source structured latent-subgroup model with a homogeneous HIMA-style method as a potentially misspecified reference. All methods receive A,M,Y; hidden subgroup labels remain internal. Generic g-computation given A,M alone is not justified by sequential exchangeability in this model. Proposed comparison:1000 attempted replicates per scenario, identical seed/table pairing across methods; report bias, RMSE,95% coverage,interval length and failure rates. Keep per-scenario results and equally weighted family summaries. Failures remain in the attempted-run denominator. Only smoke/truth checks have been executed.

- **Scoring and replication.** No bootstrap, PFN training, interval comparison or empirical coverage claim is included in this contribution. Numerical verification tolerances are fixed before checks, not relaxed after failures.

## Materials and access

- **Public materials.** Source article above and its cited public preprint/full text. No paper PDF, copyrighted author code, raw personal records or protected evaluation tables are included. The code is independently written with AI assistance; source sharing terms require maintainer review.
- **Reproduction and protected materials.** Unzip the standalone mechanism ZIP, install requirements.txt, and run the supplied student harness from its root: `python collect.py check PATH_TO_MECHANISM --run --n 128 --seed 1729`. All declared scenarios must pass. Source files, config.json, schema.csv, checks/report.json and MANIFEST.json accompany each ZIP. There are no hidden official test assets. Submit one proposal per PR and transfer its ZIP to the maintainer through the agreed channel. Scientific review and independent-person reproduction remain pending.
