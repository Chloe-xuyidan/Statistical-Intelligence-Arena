# Natural indirect effect with a linear mediator and composite nulls

## Research question

- **Primary domain.** `mediation`
- **Keywords.** Linear mediation; Randomized treatment; Composite null
- **Question and intended use.** Estimate the population indirect effect through a continuous mediator. This design is a candidate for evaluation.
- **Behavior under test.** Compare performance when either path vanishes, when both vanish, and when their product is 0.04. These cases distinguish behavior at the intersection of two null hypotheses from behavior away from it.

## Study design and data source

- **Motivation and references.** Equation (11) supplies the structural model, equation (12) supplies the three null configurations, and Section 4.2 supplies the fixed-product alternative. The alternative uses equal path coefficients of 0.2. [He, Song and Xu (2024), Adaptive Bootstrap Tests for Composite Null Hypotheses in the Mediation Pathway Analysis](https://doi.org/10.1093/jrsssb/qkad129)
- **Population and sampling.** An independent sample of n individuals from the fixed structural configuration. Run sizes and replicate counts are evaluation settings.

## DAG and identification

- **Variables and causal structure.** `X` groups two independent baseline covariates, `A` is the binary treatment, `M` is the mediator, and `Y` is the outcome.
- **DAG edges.** `X -> M, X -> Y, A -> M, A -> Y, M -> Y`
- **Assumptions.** Independent units and exogenous errors, consistency, no interference, conditional treatment and mediator exchangeability, the cross-world independence implied by the structural model, and treatment and mediator support. Treatment is independently assigned with probability one half.

```mermaid
flowchart LR
  X["X (two independent baseline covariates)"]
  A["A (binary treatment)"]
  M["M (mediator)"]
  Y["Y (outcome)"]
  X --> M
  X --> Y
  A --> M
  A --> Y
  M --> Y
```

## Variables and data-generating process

- **Variables and observed input.** Each row contains one continuous covariate X1, one binary covariate X2, binary A, continuous M and continuous Y. The complete-data package uses M1 for M.
- **Draw order and scenarios.** Draw X1, X2 and A independently. Then draw M and Y. The DAG shows the alternative. If the corresponding coefficient is zero, remove the A-to-M or M-to-Y arrow. Only the treatment-to-mediator and mediator-to-outcome slopes vary. The table maps each configuration to those slopes.

### Structural equations

- **Structural parents.** `X -> M, X -> Y, A -> M, A -> Y, M -> Y`

```math
\begin{aligned}
X_1&\sim\mathcal N(0,1),\quad X_2\sim\mathrm{Bern}(0.5),\quad A\sim\mathrm{Bern}(0.5),\\
M&=1+\alpha_S A+X_1+X_2+\epsilon_M,\quad \epsilon_M\sim\mathcal N(0,0.5^2),\\
Y&=1+A+\beta_M M+X_1+X_2+\epsilon_Y,\quad \epsilon_Y\sim\mathcal N(0,0.5^2).
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`X`$ | Pretreatment covariate | The baseline law appears in the equations. |
| $`A`$ | Binary treatment | One for treatment and zero for control. |
| $`M`$ | Mediator | Scalar mediator, with law specified above. |
| $`Y`$ | Outcome | Outcome scale and conditional law appear in the equations. |
| $`\mathrm{Bern}(p)`$ | Bernoulli draw | One with probability $`p`$ and zero otherwise. |
| $`\epsilon_M,\epsilon_Y`$ | Independent structural disturbances | Their distributions appear in the equations. Draw independently of the baseline and assignment draw. |
| $`\alpha_S,\beta_M`$ | Path coefficients | Fixed by scenario below. |

| Scenario | Treatment-to-mediator slope | Mediator-to-outcome slope | NIE |
| --- | ---: | ---: | ---: |
| `fixed_product_004_ratio_1` (Fixed product 0.04, ratio 1) | 0.2 | 0.2 | 0.04 |
| `fixed_null_h01` (Fixed null H01) | 0 | 0.5 | 0 |
| `fixed_null_h02` (Fixed null H02) | 0.5 | 0 | 0 |
| `fixed_null_h03` (Fixed null H03) | 0 | 0 | 0 |

## Data-generating process and estimand

- **Estimand.** Natural indirect effect (NIE). The superpopulation mean difference on the outcome scale. Both outcomes set treatment to 1.

```math
\psi=\mathbb{E}\left[Y(1,M(1))-Y(1,M(0))\right].
```

- **Truth check.** Substitution gives the exact product $`\alpha_S\beta_M`$. Holding the structural errors fixed between potential outcomes yields the same result.

## Benchmark comparison

- **Output and comparator.** Return a point estimate and interval. Compare with the product of the A coefficient from the mediator regression and the M coefficient from the outcome regression. Use the adaptive bootstrap from the source as the composite-null inference baseline.
- **Scoring and replication.** The proposed comparison attempts 1,000 independently seeded tables per fixed scenario at each listed sample size (1,000 individuals). Use the same table for each method within a replicate. Report bias and RMSE among finite point estimates and the fraction of missing or invalid estimates over all attempts. For 95% intervals, report coverage and mean length among valid intervals along with the interval failure fraction.

## Materials and access

- **Public materials.** The article and any linked supplements are available from their hosts under their stated access terms.
- **Reproduction and protected materials.** Extract the simulation package and load the scenario parameters from `config.json`. Call `generate(parameters, n=128, seed=1729)` and `truth(parameters)` in the supplied code. The linked package is for repository review. Keep the configuration and reference value on the evaluation side. [Fixed-scenario archive](../../../../dgp-submissions/incoming/mediation-he-song-xu-2024-single-linear-v1.zip), [Optional complete-data coefficient prior](../../../../dgp-submissions/incoming/mediation-standard-nie1-complete-data-v1.zip).

The linked complete-data package includes an optional coefficient prior. The package code carries an Apache-2.0 license. For each mechanism seed, draw the configuration once and reuse it for all rows. Choose one of the four settings uniformly. Independently multiply each path coefficient, each disturbance SD and each baseline slope in the mediator and outcome equations by $`\mathrm{Unif}(0.5,1.5)`$ draws. The final sign step, when selected, reverses the mediator-to-outcome slope. Then use a mutually exclusive mixture: zero the treatment-to-mediator path with probability 0.15, zero the mediator-to-outcome path with probability 0.15, or leave the path coefficients as drawn with probability 0.70. Within the 0.70 branch, invoke the sign step with probability one half. Use separate observation seeds to generate replicate tables at the fixed configuration. The numerical reference uses the displayed fixed configuration.
