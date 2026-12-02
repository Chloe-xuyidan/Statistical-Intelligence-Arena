# Sparse mediation with three confounding scenarios

## Research question

- **Primary domain.** `mediation`
- **Keywords.** Sparse mediators; Nonlinear confounding; Multiple mediators
- **Question and intended use.** Estimate a joint natural indirect effect with ten candidate mediators and three active pathways. This design is a candidate for evaluation.
- **Behavior under test.** The three configurations change which nuisance regressions are nonlinear while keeping the target fixed. They test sensitivity to nuisance-model specification and mediator selection.

## Study design and data source

- **Motivation and references.** The preprint’s Section 5 defines the linear and nonlinear working forms, Appendix A gives the simulation constants, and Proposition 2.1 gives the indirect effect. The three configurations keep the same active mediator paths. [Jones, Ertefaie and Strawderman, Causal mediation analysis: selection with asymptotically valid inference](https://doi.org/10.1093/jrsssb/qkae109)
- **Population and sampling.** An independent sample of n individuals from the fixed structural configuration. Run sizes and replicate counts are evaluation settings.

## DAG and identification

- **Variables and causal structure.** `X` groups three baseline confounders, `A` is the binary treatment, `M` groups ten candidate mediators, and `Y` is the outcome.
- **DAG edges.** `X -> A, X -> M, X -> Y, A -> M, A -> Y, M -> Y`
- **Assumptions.** Independent units and exogenous errors, consistency, no interference, conditional treatment and mediator exchangeability, the cross-world independence implied by the structural model, and treatment and mediator support. Logistic assignment gives pointwise positivity.

```mermaid
flowchart LR
  X["X (three baseline confounders)"]
  A["A (binary treatment)"]
  M["M (ten candidate mediators)"]
  Y["Y (outcome)"]
  X --> A
  X --> M
  X --> Y
  A --> M
  A --> Y
  M --> Y
```

## Variables and data-generating process

- **Variables and observed input.** One individual per row with X1, X2, X3, binary treatment D, ten continuous M columns and continuous Y. The equations write D as A. The complete-data package exports treatment as A.
- **Draw order and scenarios.** Draw X, A, all mediator coordinates and Y. The scenario changes the treatment logit and the baseline term in the outcome equation. All three scenarios use the same mediator equations, path coefficients and noise distributions. Only M1–M3 have nonzero A-to-M and M-to-Y coefficients. All ten mediators depend on X.

### Structural equations

- **Structural parents.** `X -> A, X -> M, X -> Y, A -> M, A -> Y, M -> Y`

```math
\begin{aligned}
X&\sim\mathcal N_3(0,0.25I_3),\qquad A\mid X\sim\mathrm{Bern}\{\sigma(h_s(X))\},\\
g(X)&=X_1^2+X_2-X_3,\\
M_j&=\alpha_j A+g(X)+\epsilon_j,\quad j=1,\ldots,10,\\
Y&=2A+\sum_{j=1}^{10}\beta_jM_j+f_s(X)+\epsilon_Y.
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`X`$ | Pretreatment covariate | The baseline law appears in the equations. |
| $`A`$ | Binary treatment | One for treatment and zero for control. |
| $`M`$ | Mediator | Joint mediator vector, with coordinate laws specified above. |
| $`Y`$ | Outcome | Outcome scale and conditional law appear in the equations. |
| $`\sigma`$ | Logistic inverse link | $`\sigma(u)=(1+e^{-u})^{-1}`$. |
| $`\mathrm{Bern}(p)`$ | Bernoulli draw | One with probability $`p`$ and zero otherwise. |
| $`j,I_3`$ | Mediator index and identity matrix | Indices 1 through 10; three independent baseline coordinates. |
| $`\alpha,\beta`$ | Mediator path coefficients | The first three entries are $`(1,2,2)`$ and $`(0.8,0.4,0.4)`$, respectively. All later entries are zero. |
| $`\epsilon_j,\epsilon_Y`$ | Structural disturbances | Independent standard normals, independent of X and the assignment noise. |
| $`g,h_s,f_s`$ | Baseline predictor functions | The shared term $`g(X)`$ enters every mediator equation. The scenario table gives $`h_s(X)`$ and $`f_s(X)`$. |

The three letters in the scenario name give the form of the baseline covariate terms in the treatment, mediator and outcome equations, in that order. L denotes linear and N denotes nonlinear. In every scenario, the mediator term is $`g(X)=X_1^2+X_2-X_3`$.

| Scenario | Treatment logit $`h_s(X)`$ | Baseline term in the outcome $`f_s(X)`$ |
| --- | --- | --- |
| LNL | $`0.8(X_1+X_2)`$ | $`2(X_1-0.5)+X_2+2X_3`$ |
| LNN | $`0.8(X_1+X_2)`$ | $`2(X_1-0.5)^2+X_2+2X_3`$ |
| NNN | $`0.8(X_1X_2+X_2)`$ | $`2(X_1-0.5)^2+X_2+2X_3`$ |

## Data-generating process and estimand

- **Estimand.** Natural indirect effect (NIE). The superpopulation mean difference on the outcome scale. Both outcomes set treatment to 1. The intervention changes the ten-coordinate vector jointly.

```math
\psi=\mathbb{E}\left[Y(1,M(1))-Y(1,M(0))\right].
```

- **Truth check.** The exact effect is $`\sum_j\alpha_j\beta_j=2.4`$ in all three scenarios.

## Benchmark comparison

- **Output and comparator.** Return the joint NIE and an interval. Compare with the sum of products from correctly specified mediator and outcome regressions fit to the same table. Mediator-selection methods may also report the selected set.
- **Scoring and replication.** The proposed comparison attempts 1,000 independently seeded tables per fixed scenario at each listed sample size (1,000 individuals). Use the same table for each method within a replicate. Report bias and RMSE among finite point estimates and the fraction of missing or invalid estimates over all attempts. For 95% intervals, report coverage and mean length among valid intervals along with the interval failure fraction.

## Materials and access

- **Public materials.** The article and any linked supplements are available from their hosts under their stated access terms. [Author preprint with Appendix A](https://arxiv.org/abs/2110.06127v2)
- **Reproduction and protected materials.** Extract the simulation package and load the scenario parameters from `config.json`. Call `generate(parameters, n=128, seed=1729)` and `truth(parameters)` in the supplied code. The linked package is for repository review. Keep the configuration and reference value on the evaluation side. [LNL](../../../../dgp-submissions/incoming/mediation-jones-2024-sparse-mediators-lnl-v1.zip), [LNN](../../../../dgp-submissions/incoming/mediation-jones-2024-sparse-mediators-lnn-v1.zip), [NNN](../../../../dgp-submissions/incoming/mediation-jones-2024-sparse-mediators-nnn-v1.zip), [Optional complete-data coefficient prior](../../../../dgp-submissions/incoming/mediation-standard-nie1-complete-data-v1.zip).

The linked complete-data package includes an optional coefficient prior. The package code carries an Apache-2.0 license. For each mechanism seed, draw the configuration once and reuse it for all rows. Within each LNL, LNN or NNN form, draw the mediator count uniformly from 3, 5, 10 and 20. The first three treatment path magnitudes are independent uniform draws on $`(0.3,1.8)`$ and the first three outcome path magnitudes are independent uniform draws on $`(0.2,1)`$. Each receives an independent, equiprobable sign. Other path coefficients are zero. Draw the propensity scale uniformly on $`(0.4,1.2)`$ and both disturbance SDs independently uniformly on $`(0.6,1.5)`$. The two null steps zero the full relevant path vector. The sign step leaves the draw as is. Then use a mutually exclusive mixture: zero the treatment-to-mediator path with probability 0.15, zero the mediator-to-outcome path with probability 0.15, or leave the path coefficients as drawn with probability 0.70. Within the 0.70 branch, invoke the sign step with probability one half. Use separate observation seeds to generate replicate tables at the fixed configuration. The numerical reference uses the displayed fixed configuration.
