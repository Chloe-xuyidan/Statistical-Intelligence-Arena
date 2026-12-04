# Randomized indirect effect under cross-world dependence

## Research question

- **Primary domain.** `mediation`
- **Keywords.** Randomized interventional indirect effect; Sharp mediational null
- **Question and intended use.** Candidate for evaluation. Estimate the randomized interventional indirect effect in a design whose individual-level nested natural indirect effects are exactly zero.
- **Behavior under test.** Check that the estimator targets the randomized mediator contrast even when individual-level mediation is absent.

## Study design and data source

- **Motivation and references.** Miles, C. H. (2023). On the causal interpretation of randomised interventional indirect effects. Journal of the Royal Statistical Society Series B 85(4), 1154–1172. [Publisher](https://doi.org/10.1093/jrsssb/qkad066) and [version or supplement](https://arxiv.org/html/2203.00245#A4). Section 5, Theorem 3, and supporting material Section S4, proof of Theorem 3. Turn the source counterfactual construction into finite tables with fixed latent-type probabilities recorded in the reviewer ZIP. Select the control response type independently of all other latent draws to complete the joint generation law. Theorem 3 uses arm-dependent latent response types without an intermediate confounder. Theorem 1 in the companion case instead uses a measured, exposure-induced common cause.
- **Population and sampling.** Independent synthetic individuals, with 1000 rows proposed per table.

## DAG and identification

- **Variables and causal structure.** U is the latent response type defining Y in the treated arm and the control mediator. A chooses the regime for M and Y. When A is fixed, the same-arm mediator input and outcome response vector are independent in distribution. The diagram includes the union of the structural arrows over arms.
- **DAG edges.** `U -> M, U -> Y, A -> M, A -> Y, M -> Y`
- **Assumptions.** Randomized treatment and consistency. Same-world outcome response types and mediator values are independent in each arm under the stated law. Treatment and mediator positivity hold in the observed margins. The cross-world joint law couples M(0) to the treated response type. The randomized interventional effect uses independent mediator assignments. The nested natural indirect effect is a structural diagnostic and is zero for each unit.

## Variables and data-generating process

- **Variables and observed input.** One row per individual, containing the binary A, M and Y. Response type and absolute potential values remain internal.
- **Draw order and scenarios.** Draw an outcome-response type, an independent mediator draw for treatment, a control outcome innovation and randomized A. Compute the observed M and Y from the stated arm functions.

### Structural equations

- **Structural parents.** `U -> M, U -> Y, A -> M, A -> Y, M -> Y`

```math
\begin{aligned}
U=(U_0,U_1) &\sim \mathrm{Categorical}_{(00,01,10,11)}(\beta_1,\beta_2,\beta_3,\beta_4),\\
\epsilon_A &\sim\mathrm{Bernoulli}(0.5),\quad \epsilon_M\sim\mathrm{Bernoulli}(\pi),\quad
\epsilon_Y\sim\mathrm{Bernoulli}(\gamma),\\
A&=\epsilon_A,\qquad M(1)=\epsilon_M,\quad M(0)=U_0U_1+\epsilon_M\lvert U_1-U_0\rvert,\\
M&=A M(1)+(1-A)M(0),\\
Y&=(1-A)\epsilon_Y+A\{(1-M)U_0+MU_1\}.
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $U,U_0,U_1,\beta_j,j$ | Treated outcome response type and four masses | U is a hidden ordered pair with positive masses $\beta_j$ summing to one. The mass order is (00, 01, 10, 11). Exact masses are in the reviewer ZIP. |
| $\epsilon_A,\epsilon_M,\epsilon_Y,\pi,\gamma$ | Independent Bernoulli innovations | Treatment probability is 0.5. The rates $\pi,\gamma$ are interior and fixed privately. Innovations are independent of U. |
| $A,M,Y$ | Exposure, mediator and outcome | All are observed binary columns. |
| $a,m,G_a$ | Arm, fixed mediator and randomized intervention | The mediator means are $\beta_4+\pi(\beta_2+\beta_3)$ and $\pi$. At fixed $m$, outcome arm means are $\gamma$ and $(\beta_3+\beta_4)(1-m)+(\beta_2+\beta_4)m$. $G_a$ is an independent draw from the mediator law under arm $a$. |

## Data-generating process and estimand

- **Estimand.** RIIE. $\psi=E[Y(1,G_1)-Y(1,G_0)]$, where $G_a$ is an independent draw from the population distribution of $M(a)$. Treatment in Y stays at 1. Report a population risk difference.
- **Truth check.** Multiply the treatment-minus-control mediator probability by the treated outcome slope $\beta_2-\beta_3$. Independently enumerate all response types under each randomized mediator distribution.

## Benchmark comparison

- **Output and comparator.** Compare with a stratified plug-in of the treated outcome risk contrast given M multiplied by the between-arm contrast in mediator rates.
- **Scoring and replication.** Attempt 250 shared independent tables per scenario. The reviewer records one independent seed per scenario and replicate and shares the same observed table across methods. Score bias and RMSE among finite estimates and give the failure count out of all attempts. For nominal 95% intervals, report coverage with its valid-interval denominator, average length and valid interval rate. Report metrics by scenario. This comparison is proposed.

## Materials and access

- **Public materials.** [Publisher](https://doi.org/10.1093/jrsssb/qkad066) and [version or supplement](https://arxiv.org/html/2203.00245#A4). Use the publisher's sharing terms.
- **Reproduction and protected materials.** The reviewer ZIP contains code, schema, settings, oracle and check records. Use the student collection tool: `python collect.py check <case-directory> --run --n 128 --seed <audit-seed>`. The private report records the smoke-test seed and the numerical reference. Keep official evaluation seeds and tables in the private review channel.
