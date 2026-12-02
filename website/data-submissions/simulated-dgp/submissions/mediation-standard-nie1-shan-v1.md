# Natural indirect effect with nonlinear baseline confounding

## Research question

- **Primary domain.** `mediation`
- **Keywords.** Nonlinear confounding; Treatment–mediator interaction
- **Question and intended use.** Estimate the population natural indirect effect under the complete-data law. This design is a candidate for evaluation.
- **Behavior under test.** The baseline changes the treatment effect on the mediator. The outcome mediator slope also depends on treatment.

## Study design and data source

- **Motivation and references.** Section 5 supplies the shared full-data structural equations. This design observes the baseline before masking and uses the natural indirect effect. [Shan, Li and Ai (2026), Efficient Nonparametric Inference for Mediation Analysis with Nonignorable Missing Confounders](https://doi.org/10.1080/01621459.2026.2654218)
- **Population and sampling.** Independent individuals. Section 5 uses $`n=1{,}000`$ and $`n=2{,}000`$ for the missing-data experiments.

## DAG and identification

- **Variables and causal structure.** `X` groups three baseline covariates, `A` is the binary treatment, `M` is the continuous mediator, and `Y` is the continuous outcome.
- **DAG edges.** `X -> A, X -> M, X -> Y, A -> M, A -> Y, M -> Y`
- **Assumptions.** Independent units and exogenous errors, consistency, no interference, conditional treatment and mediator exchangeability, the cross-world independence implied by the structural model, and treatment and mediator support. Logistic assignment gives pointwise positivity.

```mermaid
flowchart LR
  X["X (three baseline covariates)"]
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

- **Variables and observed input.** One row per individual. The columns are X1, X2, X3, A, M1 and Y.
- **Draw order and scenarios.** Draw baseline and treatment, then M and Y.

### Structural equations

- **Structural parents.** `X -> A, X -> M, X -> Y, A -> M, A -> Y, M -> Y`

```math
\begin{aligned}
X_1,X_2&\overset{\mathrm{ind}}{\sim}\mathrm{Unif}(0,1),\quad X_3\sim\mathrm{Bern}(0.5),\\
A\mid X&\sim\mathrm{Bern}\{\sigma(0.1+X_1^2-X_2+0.2X_3)\},\\
M&=-1+A-AX_1^2+4X_1^2-\sin X_2+X_3+\epsilon_M,\\
Y&=-1+A+(3A-1.5)M+AX_1+5\sin X_1-2X_2^2+X_3+\epsilon_Y,\\
\epsilon_M,\epsilon_Y&\overset{\mathrm{ind}}{\sim}\mathcal N(0,1).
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
| $`X_1,X_2,X_3`$ | Baseline coordinates | The first two are continuous. X3 is binary and independent of the other baseline draws. |
| $`\epsilon_M,\epsilon_Y`$ | Independent structural disturbances | Their distributions appear in the equations. Draw independently of the baseline and assignment draw. |

## Data-generating process and estimand

- **Estimand.** Natural indirect effect (NIE). The superpopulation mean difference on the outcome scale. Both outcomes set treatment to 1.

```math
\psi=\mathbb{E}\left[Y(1,M(1))-Y(1,M(0))\right].
```

- **Truth check.** The conditional mean shift in M is $`1-X_1^2`$ and the outcome mediator slope under treatment is 1.5. Their population product is exactly 1.

## Benchmark comparison

- **Output and comparator.** Return a point estimate and interval. Use parametric mediation g-computation with correctly specified links as a baseline. Fit the mediator distribution and the outcome regression on the observed table, then integrate the outcome regression at treatment 1 against the fitted mediator laws for treatments 1 and 0 and average over baseline covariates.
- **Scoring and replication.** The proposed comparison attempts 1,000 independently seeded tables per fixed scenario at each listed sample size (1,000 and 2,000 individuals). Use the same table for each method within a replicate. Report bias and RMSE among finite point estimates and the fraction of missing or invalid estimates over all attempts. For 95% intervals, report coverage and mean length among valid intervals along with the interval failure fraction.

## Materials and access

- **Public materials.** The article and any linked supplements are available from their hosts under their stated access terms. [Author preprint, version 2](https://arxiv.org/abs/2402.05384v2)
- **Reproduction and protected materials.** Extract the complete-data package, load the native scenario from the corresponding `config.json`, and call `generate(config, n=128, seed=1729)` and `truth(config)` in its generator module. Use the separate mechanism and observation seed interfaces if evaluating the optional coefficient prior. Fix the configuration for repeated-sample coverage. The linked package is for repository review. [Complete-data simulation package](../../../../dgp-submissions/incoming/mediation-standard-nie1-complete-data-v1.zip).

The linked complete-data package includes an optional coefficient prior. The package code carries an Apache-2.0 license. For each mechanism seed, draw the configuration once and reuse it for all rows. Independently multiply the A and AX1-squared slopes in the mediator equation, the M and AM slopes in the outcome equation, and both disturbance SDs by $`\mathrm{Unif}(0.5,1.5)`$ draws. Each path-null step zeros both coefficients on its corresponding path. The sign step reverses the M slope in the outcome equation. Then use a mutually exclusive mixture: zero the treatment-to-mediator path with probability 0.15, zero the mediator-to-outcome path with probability 0.15, or leave the path coefficients as drawn with probability 0.70. Within the 0.70 branch, invoke the sign step with probability one half. Use separate observation seeds to generate replicate tables at the fixed configuration. The numerical reference uses the displayed fixed configuration.
