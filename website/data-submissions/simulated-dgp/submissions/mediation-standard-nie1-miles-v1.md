# Natural indirect effect with a treatment–mediator interaction

## Research question

- **Primary domain.** `mediation`
- **Keywords.** Treatment–mediator interaction; Continuous mediator; Natural indirect effect
- **Question and intended use.** Estimate the natural indirect effect with the outcome treatment held at 1. This design is a candidate for evaluation.
- **Behavior under test.** The mediator slope on the outcome is different under treatment and control.

## Study design and data source

- **Motivation and references.** The Section 5 structural model motivates this complete-data design. The intermediate confounder is removed by zeroing every coefficient on it. The treatment–mediator product stays in the outcome equation. [Miles et al. (2019), On semiparametric estimation of a path-specific effect in the presence of mediator-outcome confounding](https://doi.org/10.1093/biomet/asz063)
- **Population and sampling.** An independent sample of n individuals from the fixed structural configuration. Run sizes and replicate counts are evaluation settings.

## DAG and identification

- **Variables and causal structure.** `X` is the continuous baseline covariate, `A` is the binary treatment, `M` is the continuous mediator, and `Y` is the continuous outcome.
- **DAG edges.** `X -> A, X -> M, X -> Y, A -> M, A -> Y, M -> Y`
- **Assumptions.** Independent units and exogenous errors, consistency, no interference, conditional treatment and mediator exchangeability, the cross-world independence implied by the structural model, and treatment and mediator support. Logistic assignment gives pointwise positivity.

```mermaid
flowchart LR
  X["X (continuous baseline covariate)"]
  A["A (binary treatment)"]
  M["M (continuous mediator)"]
  Y["Y (continuous outcome)"]
  X --> A
  X --> M
  X --> Y
  A --> M
  A --> Y
  M --> Y
```

## Variables and data-generating process

- **Variables and observed input.** One row per individual. Columns are X1, A, M1 and Y.
- **Draw order and scenarios.** Draw the uniform baseline, binary treatment, mediator and outcome.

### Structural equations

- **Structural parents.** `X -> A, X -> M, X -> Y, A -> M, A -> Y, M -> Y`

```math
\begin{aligned}
X&\sim\mathrm{Unif}(0,2),\qquad A\mid X\sim\mathrm{Bern}\{\sigma(0.9+0.3X)\},\\
M&=-0.5-0.2X+0.3A+\epsilon_M,\\
Y&=0.2+0.2X+0.6A+(-0.9-0.8A)M+\epsilon_Y.
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`X`$ | Pretreatment covariate | The baseline law appears in the equations. |
| $`A`$ | Binary treatment | One for treatment and zero for control. |
| $`M`$ | Mediator | Scalar mediator, with law specified above. |
| $`Y`$ | Outcome | Outcome scale and conditional law appear in the equations. |
| $`\sigma`$ | Logistic inverse link | $`\sigma(u)=(1+e^{-u})^{-1}`$. |
| $`\mathrm{Bern}(p)`$ | Bernoulli draw | One with probability $`p`$ and zero otherwise. |
| $`\epsilon_M,\epsilon_Y`$ | Independent structural disturbances | Independent standard normal errors. |

## Data-generating process and estimand

- **Estimand.** Natural indirect effect (NIE). The superpopulation mean difference on the outcome scale. Both outcomes set treatment to 1.

```math
\psi=\mathbb{E}\left[Y(1,M(1))-Y(1,M(0))\right].
```

- **Truth check.** The mean mediator shift is 0.3 and the treatment-1 mediator slope is −1.7. Their product is −0.51.

## Benchmark comparison

- **Output and comparator.** Return a point estimate and interval. Use parametric mediation g-computation with correctly specified links as a baseline. Fit the mediator distribution and the outcome regression on the observed table, then integrate the outcome regression at treatment 1 against the fitted mediator laws for treatments 1 and 0 and average over baseline covariates.
- **Scoring and replication.** The proposed comparison attempts 1,000 independently seeded tables per fixed scenario at each listed sample size (1,000 individuals). Use the same table for each method within a replicate. Report bias and RMSE among finite point estimates and the fraction of missing or invalid estimates over all attempts. For 95% intervals, report coverage and mean length among valid intervals along with the interval failure fraction.

## Materials and access

- **Public materials.** The article and any linked supplements are available from their hosts under their stated access terms.
- **Reproduction and protected materials.** Extract the complete-data package, load the native scenario from the corresponding `config.json`, and call `generate(config, n=128, seed=1729)` and `truth(config)` in its generator module. Use the separate mechanism and observation seed interfaces if evaluating the optional coefficient prior. Fix the configuration for repeated-sample coverage. The linked package is for repository review. [Complete-data simulation package](../../../../dgp-submissions/incoming/mediation-standard-nie1-complete-data-v1.zip).

The linked complete-data package includes an optional coefficient prior. The package code carries an Apache-2.0 license. For each mechanism seed, draw the configuration once and reuse it for all rows. Independently multiply the treatment slope in the mediator equation, the M and AM slopes in the outcome equation, and both disturbance SDs by $`\mathrm{Unif}(0.5,1.5)`$ draws. The outcome-path null zeros both mediator terms. The sign step reverses the M slope in the outcome equation. Then use a mutually exclusive mixture: zero the treatment-to-mediator path with probability 0.15, zero the mediator-to-outcome path with probability 0.15, or leave the path coefficients as drawn with probability 0.70. Within the 0.70 branch, invoke the sign step with probability one half. Use separate observation seeds to generate replicate tables at the fixed configuration. The numerical reference uses the displayed fixed configuration.
