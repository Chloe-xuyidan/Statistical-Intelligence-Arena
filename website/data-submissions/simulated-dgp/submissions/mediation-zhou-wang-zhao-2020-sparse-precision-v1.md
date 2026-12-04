# Indirect effect with continuous exposure and sparse mediator precision

## Research question

- **Primary domain.** `mediation`
- **Keywords.** Continuous exposure; Sparse precision; Joint high-dimensional mediation
- **Question and intended use.** Candidate for evaluation. Estimate the joint natural indirect effect of a unit exposure change across 500 mediators.
- **Behavior under test.** Evaluate joint inference with a sparse precision for mediator errors and partly overlapping exposure and outcome coefficient supports.

## Study design and data source

- **Motivation and references.** Zhou, R. R., Wang, L. and Zhao, S. D. (2020). Estimation and inference for the indirect effect in high-dimensional linear mediation models. Biometrika 107(3), 573–589. [Publisher](https://doi.org/10.1093/biomet/asaa016) and [version or supplement](https://arxiv.org/abs/1910.12457). Section 2.1 model and Section 5.2 simulation under incomplete mediation. The experiment retains p=500, n=300, one continuous Gaussian exposure, 15 nonzero coefficients per path and five common coordinates. The numerical precision matrix and the particular original coefficient draw are not supplied in the article equations. Use a deterministic sparse block-star precision with unit diagonal and a fixed vector in [-1,1] recorded in the reviewer configuration. This is a new setting based on the published simulation family. Fix the treatment coefficient multiplier for the reviewer scenario. Relabel S as A and G as M.
- **Population and sampling.** Independent synthetic subjects. The proposed evaluation tables contain 300 rows and 502 columns, including 500 mediators.

## DAG and identification

- **Variables and causal structure.** A is randomized on the real line and causes the mediator block M and outcome Y. M includes correlated noise across coordinates and is a parent of Y.
- **DAG edges.** `A -> M, A -> Y, M -> Y`
- **Assumptions.** Independent units and well-defined interventions on the continuous exposure. Random exposure independent of the mediator disturbances, and the outcome disturbance independent of exposure and mediator disturbances. The model supports the fixed exposure contrast through its conditional laws.

## Variables and data-generating process

- **Variables and observed input.** A, M001 through M500 and Y are all observed. Each column is continuous. The coefficients and random disturbances are internal.
- **Draw order and scenarios.** Draw A, draw independent Gaussian errors across 100 mediator blocks, map them through each block covariance and then draw the outcome disturbance. The chosen precision and coefficient vector stay fixed across replicates.

### Structural equations

- **Structural parents.** `A -> M, A -> Y, M -> Y`

```math
\begin{aligned}
A &\sim \mathcal N(0,1),\\
\Omega_{\mathrm{block}} &= I_5+\rho H,\qquad
E\sim\mathcal N_{500}(0,\Omega^{-1}),\\
M_j &= c\gamma_j A+E_j,\qquad j=1,\ldots,500,\\
\epsilon_Y &\sim \mathcal N(0,5),\\
Y &= 0.1 A+\sum_{j=1}^{500} b_jM_j+\epsilon_Y.
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $A,M,Y,j$ | Exposure, mediator vector, outcome and coordinate | Gaussian A. M has 500 coordinates indexed by j. Y is a real-valued outcome. |
| $c,\gamma_j,b_j$ | Fixed path coefficients | The scalar $c$ and the 15 active entries of $\gamma$ are fixed in the reviewer configuration. The remaining entries of $\gamma$ are zero. Exactly 15 entries of $b$ are one, with five overlapping active $\gamma$ coordinates. |
| $H,I_5,\Omega_{\mathrm{block}},\Omega$ | Precision design | $H$ is the adjacency of a five-node star with zero diagonal. $I_5$ is the identity. $\Omega$ has 100 such blocks with fixed $\rho$ satisfying $0<\rho<1/2$. |
| $E,E_j,\epsilon_Y$ | Structural disturbances | E has the stated multivariate Gaussian distribution, independent of A. The independent outcome disturbance has variance 5. |
| $a$ | Arm value | $a$ is a fixed real exposure. Mediator mean is $c\gamma_j a$; the conditional outcome mean is $0.1a + \sum_{j=1}^{500}b_j M_j$. |

## Data-generating process and estimand

- **Estimand.** NIE. $\tau=E[Y(1,M(1))-Y(1,M(0))]$. On the Y scale, compare mediator assignments under exposures 1 and 0 with the outcome exposure fixed at 1.
- **Truth check.** By linearity the bundled contrast is $c\sum_{j=1}^{500}\gamma_j b_j$. Check it separately by carrying the same residual vector through both mediator interventions and forming the outcome gap with A fixed at 1.

## Benchmark comparison

- **Output and comparator.** Provide the joint indirect effect and optional interval. Compare with an exposure-to-mediator regression for each mediator and a ridge outcome model with A unpenalized and a validation-tuned mediator penalty.
- **Scoring and replication.** Attempt 250 shared independent tables per scenario. The reviewer records one independent seed per scenario and replicate and shares the same observed table across methods. Score bias and RMSE among finite estimates and give the failure count out of all attempts. For nominal 95% intervals, report coverage with its valid-interval denominator, average length and valid interval rate. Report metrics by scenario. This comparison is proposed.

## Materials and access

- **Public materials.** [Publisher](https://doi.org/10.1093/biomet/asaa016) and [version or supplement](https://arxiv.org/abs/1910.12457). Use the publisher's sharing terms.
- **Reproduction and protected materials.** The reviewer ZIP contains code, schema, settings, oracle and check records. Use the student collection tool: `python collect.py check <case-directory> --run --n 128 --seed <audit-seed>`. The private report records the smoke-test seed and the numerical reference. Keep official evaluation seeds and tables in the private review channel.
