# Natural indirect effect with a binary mediator and no post-treatment event

## Research question

- **Primary domain.** `mediation`
- **Keywords.** Binary mediator; Gaussian baseline; Natural indirect effect
- **Question and intended use.** Estimate the natural indirect effect through a binary mediator. This design is a candidate for evaluation.
- **Behavior under test.** This removes the post-treatment event from the mediator and outcome laws while retaining the original baseline confounding and noise.

## Study design and data source

- **Motivation and references.** The Cheng–Li simulation in Section 5 supplies the baseline, assignment and outcome coefficients. This design sets both post-treatment event coefficients to zero, omits the event, and targets an indirect effect. [Cheng and Li (2025), Identification and multiply robust estimation in causal mediation analysis across principal strata](https://doi.org/10.1093/jrsssb/qkaf037)
- **Population and sampling.** An independent sample of n individuals from the fixed structural configuration. Run sizes and replicate counts are evaluation settings.

## DAG and identification

- **Variables and causal structure.** `X` groups four baseline covariates, `A` is the binary treatment, `M` is the binary mediator, and `Y` is the continuous outcome.
- **DAG edges.** `X -> A, X -> M, X -> Y, A -> M, A -> Y, M -> Y`
- **Assumptions.** Independent units and exogenous errors, consistency, no interference, conditional treatment and mediator exchangeability, the cross-world independence implied by the structural model, and treatment and mediator support. Logistic assignment gives pointwise positivity.

```mermaid
flowchart LR
  X["X (four baseline covariates)"]
  A["A (binary treatment)"]
  M["M (binary mediator)"]
  Y["Y (continuous outcome)"]
  X --> A
  X --> M
  X --> Y
  A --> M
  A --> Y
  M --> Y
```

## Variables and data-generating process

- **Variables and observed input.** One row per subject with X1–X4, A, binary M1 and Y.
- **Draw order and scenarios.** Draw the baseline variables, treatment, mediator and outcome in that order. Fix the supplied configuration across independent replicate tables.

### Structural equations

- **Structural parents.** `X -> A, X -> M, X -> Y, A -> M, A -> Y, M -> Y`

```math
\begin{aligned}
X&\sim\mathcal N_4(0,I_4),\\
p_A(x)&=\sigma(-x_1+0.5x_2-0.25x_3-0.1x_4),\quad A\mid X\sim\mathrm{Bern}\{p_A(X)\},\\
M\mid X,A&\sim\mathrm{Bern}\{\sigma(-1.8+2A+X_1-0.5X_2+0.9X_3-X_4)\},\\
Y&=210+1.5A+M+27.4X_1+13.7(X_2+X_3+X_4)+\epsilon_Y,\\
\epsilon_Y&\sim\mathcal N(0,1).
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
| $`p_A,I_4`$ | Assignment propensity and four-dimensional identity matrix | The coordinates are independent and the assignment propensity varies with X. |
| $`\epsilon_Y`$ | Outcome disturbance | Independent standard normal. |

## Data-generating process and estimand

- **Estimand.** Natural indirect effect (NIE). The superpopulation mean difference on the outcome scale. Both outcomes set treatment to 1.

```math
\psi=\mathbb{E}\left[Y(1,M(1))-Y(1,M(0))\right].
```

- **Truth check.** The outcome mediator slope is one. Integrate the conditional mediator probability difference over the univariate normal baseline predictor with variance 3.06 by Gauss–Hermite quadrature. The reference is 0.3011473104.

## Benchmark comparison

- **Output and comparator.** Return a point estimate and interval. Use parametric mediation g-computation with correctly specified links as a baseline. Fit the mediator distribution and the outcome regression on the observed table, then integrate the outcome regression at treatment 1 against the fitted mediator laws for treatments 1 and 0 and average over baseline covariates.
- **Scoring and replication.** The proposed comparison attempts 1,000 independently seeded tables per fixed scenario at each listed sample size (1,000 individuals). Use the same table for each method within a replicate. Report bias and RMSE among finite point estimates and the fraction of missing or invalid estimates over all attempts. For 95% intervals, report coverage and mean length among valid intervals along with the interval failure fraction.

## Materials and access

- **Public materials.** The article and any linked supplements are available from their hosts under their stated access terms. [Author preprint, version 4](https://arxiv.org/abs/2304.10025v4)
- **Reproduction and protected materials.** Extract the complete-data package, load the native scenario from the corresponding `config.json`, and call `generate(config, n=128, seed=1729)` and `truth(config)` in its generator module. Use the separate mechanism and observation seed interfaces if evaluating the optional coefficient prior. Fix the configuration for repeated-sample coverage. The linked package is for repository review. [Complete-data simulation package](../../../../dgp-submissions/incoming/mediation-standard-nie1-complete-data-v1.zip).

The linked complete-data package includes an optional coefficient prior. The package code carries an Apache-2.0 license. For each mechanism seed, draw the configuration once and reuse it for all rows. Independently multiply the baseline SD, treatment slope in the mediator logit, mediator outcome slope and outcome SD by $`\mathrm{Unif}(0.5,1.5)`$ draws. The sign step reverses the mediator outcome slope. Then use a mutually exclusive mixture: zero the treatment-to-mediator path with probability 0.15, zero the mediator-to-outcome path with probability 0.15, or leave the path coefficients as drawn with probability 0.70. Within the 0.70 branch, invoke the sign step with probability one half. Use separate observation seeds to generate replicate tables at the fixed configuration. The numerical reference uses the displayed fixed configuration.
