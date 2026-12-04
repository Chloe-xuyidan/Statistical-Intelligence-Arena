# Joint mediation with a shared Gaussian-mixture latent confounder

## Research question

- **Primary domain.** `mediation`
- **Keywords.** Hidden mediator–outcome confounding; Parallel mediators; Nonlinear latent loadings
- **Question and intended use.** Candidate for evaluation. Estimate a joint natural indirect effect from several observed parallel mediators when their contributions share an unobserved confounder.
- **Behavior under test.** Compare estimation under rank-one linear and nonlinear shared latent functions with the same causal path target.

## Study design and data source

- **Motivation and references.** Yuan, Y. and Qu, A. (2024). De-confounding Causal Inference Using Latent Multiple-Mediator Pathways. Journal of the American Statistical Association 119(547), 2051–2065. [Publisher](https://doi.org/10.1080/01621459.2023.2240461) and [version or supplement](https://arxiv.org/abs/2302.05513). Sections 6.1–6.2, equations (19) and (20), with k=5 and proposed n=800. The nonlinear functions are from equation (20). The source offers linear and additive nonlinear shared confounding. Group them as two scenarios of a single mechanism with the same schema and estimand. Fix p=2, the baseline and linear latent loadings in the reviewer configuration, and independent unit-variance structural errors to define explicit benchmark scenarios. These nuisance settings are contributor choices. Retain the source treatment and path coefficients.
- **Population and sampling.** Independent subjects. Propose 800 observations per generated evaluation table.

## DAG and identification

- **Variables and causal structure.** The observed baseline vector X and latent U are independent. X causes M and Y. U causes A, M and Y. A causes M and Y. The five mediators do not cause one another and the full block causes Y.
- **DAG edges.** `X -> M, X -> Y, U -> A, U -> M, U -> Y, A -> M, A -> Y, M -> Y`
- **Assumptions.** Consistency and no interference. Given X and the latent U, treatment is independent of structural errors and the parallel mediator disturbances are mutually independent and independent of the outcome disturbance. Identification from the released table requires additional surrogate sufficiency or latent structure restrictions as discussed in Sections 3 and 5 of the source. Observed X alone does not block confounding. Treatment overlap is pointwise with no uniform bound on the unbounded support.

## Variables and data-generating process

- **Variables and observed input.** One row per subject. Provide continuous X1 and X2, binary A, five continuous mediators M1 through M5 and continuous outcome Y. U and the mixture indicator remain internal.
- **Draw order and scenarios.** Draw the Gaussian-mixture confounder, then the independent baseline X and treatment, then the parallel mediator errors and outcome error. Choose either the linear or nonlinear scenario before drawing rows.

### Structural equations

- **Structural parents.** `X -> M, X -> Y, U -> A, U -> M, U -> Y, A -> M, A -> Y, M -> Y`

```math
\begin{aligned}
U &\sim \tfrac12\mathcal N(-2,1.5)+\tfrac12\mathcal N(2,1.5),\\
X=(X_1,X_2) &\sim\mathcal N_2(0,I_2),\quad A\mid U\sim\mathrm{Bernoulli}\{q(0.4U)\},\\
\epsilon_j,\epsilon_Y &\sim\mathcal N(0,1),\\
M_j &= A+d_{1j}X_1+d_{2j}X_2+g_j(U)+\epsilon_j,\qquad j=1,\ldots,5,\\
Y &= A+\gamma_1 X_1+\gamma_2 X_2+0.5\sum_{j=1}^5 M_j+g_Y(U)+\epsilon_Y.
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $U,X,X_1,X_2,I_2$ | Latent confounder and observed baseline | U is hidden and has equally weighted Gaussian components with means -2 and 2 and within-component variance 1.5. X is standard bivariate normal, independent of U. The equation uses the two-dimensional identity. |
| $A,q(t),t$ | Treatment and logit link | $q(t)=1/(1+\exp(-t))$. The logit coefficient on U is 0.4 and t is real. |
| $M_j,j,Y$ | Mediator, mediator index and outcome | Five continuous mediators and a continuous outcome. The mediator intercept shift per treated unit is 1 and the outcome slopes are 0.5. |
| $d_{1j},d_{2j}$ | Baseline coefficients on mediator and outcome means | Both mediator coefficient rows and the outcome baseline coefficients $\gamma_1,\gamma_2$ are fixed in the reviewer configuration. |
| $\epsilon_j,\epsilon_Y$ | Independent errors | Independent unit Gaussian errors, also independent of A, X and U. |
| $g_j,g_Y$ | Shared latent functions | Linear: $(g_1,\ldots,g_5,g_Y)(u)=(\eta_1,\ldots,\eta_5,\eta_Y)u$. Nonlinear: $g_1,g_2,g_3$ are step functions with cuts and values given below, $g_4(u)=\sin u$, $g_5(u)=g_1(u)\cos u$, $g_Y(u)=g_1(u)\exp(-u/6)$. Linear loadings $\eta_1,\ldots,\eta_5,\eta_Y$ are fixed privately. |
| $g_1,g_2,g_3,u$ | Nonlinear steps at a real latent value | Left-closed intervals from the cut sequences. Cuts for g1 are −3, −1, 1, 3 and values are 1, 2, −1, −2, −3. Cuts for g2 are −4, −2, 0, 2, 4 and values are −2, 0.5, 1, 2, 3, 4. Cuts for g3 are −3, 3 and values are −1, 2, 3. |
| $a,m$ | Intervention values | Arm $a$ is 0 or 1 and $m$ is a five-vector. The mediator means at 0 and 1 are $d_{1j}X_1+d_{2j}X_2+g_j(U)$ and $1+d_{1j}X_1+d_{2j}X_2+g_j(U)$. The corresponding outcome arm means at fixed $m$ have the displayed outcome mean with A set to 0 and 1, respectively. |

## Data-generating process and estimand

- **Estimand.** NIE. $\tau=E[Y(1,M(1))-Y(1,M(0))]$. Jointly switch all five mediator values from the control to the treated counterfactual while keeping the outcome treatment fixed at 1. Report the contrast in units of Y.
- **Truth check.** Multiply treatment-to-mediator shifts by the outcome slopes and sum. The latent terms cancel in both additive scenarios. Cross-check by forming coupled counterfactual means across latent values and baseline profiles.

## Benchmark comparison

- **Output and comparator.** Return joint NIE and optional 95% interval. Compare with a conventional observed-X linear structural equation benchmark, and with a latent factor mediation procedure when available. The observed-X baseline may be biased under the stated hidden confounder.
- **Scoring and replication.** Attempt 250 shared independent tables per scenario. The reviewer records one independent seed per scenario and replicate and shares the same observed table across methods. Score bias and RMSE among finite estimates and give the failure count out of all attempts. For nominal 95% intervals, report coverage with its valid-interval denominator, average length and valid interval rate. Report metrics by scenario. This comparison is proposed.

## Materials and access

- **Public materials.** [Publisher](https://doi.org/10.1080/01621459.2023.2240461) and [version or supplement](https://arxiv.org/abs/2302.05513). Use the publisher's sharing terms.
- **Reproduction and protected materials.** The reviewer ZIP contains code, schema, settings, oracle and check records. Use the student collection tool: `python collect.py check <case-directory> --run --n 128 --seed <audit-seed>`. The private report records the smoke-test seed and the numerical reference. Keep official evaluation seeds and tables in the private review channel.
