# Natural indirect effect with nonignorable mediator and outcome missingness

## Research question

- **Primary domain.** `mediation`
- **Keywords.** Continuous mediator; Randomized treatment; Treatment–mediator interaction; Missing not at random
- **Question and intended use.** Estimate the indirect effect through a continuous mediator with the outcome treatment set to 1. This design is a candidate for evaluation.
- **Behavior under test.** Each response probability depends on the value it masks. The benchmark uses the full-data effect and provides the two response indicators.

## Study design and data source

- **Motivation and references.** Setting C, Assumption III, and the non-null column of supplemental Table S1 specify the full-data model and response probabilities. [Zuo et al. (2025), Mediation Analysis with the Mediator and Outcome Missing Not at Random](https://doi.org/10.1080/01621459.2024.2359132)
- **Population and sampling.** An independent sample of n individuals from the fixed structural configuration. Run sizes and replicate counts are evaluation settings.

## DAG and identification

- **Variables and causal structure.** `X` is the Gaussian baseline covariate, `A` is the binary treatment, `M` is the continuous mediator, `Y` is the continuous outcome, `R_M` is the mediator observation indicator, `R_Y` is the outcome observation indicator, `M_obs0` is the masked mediator input, and `Y_obs0` is the masked outcome input.
- **DAG edges.** `X -> M, X -> Y, A -> M, A -> Y, M -> Y, X -> R_M, A -> R_M, M -> R_M, X -> R_Y, A -> R_Y, Y -> R_Y, R_M -> M_obs0, M -> M_obs0, R_Y -> Y_obs0, Y -> Y_obs0`
- **Assumptions.** Full-data treatment randomization, consistency, independent structural errors, no interference and full-data mediator exchangeability given A and X. Identification from the masked table uses the source’s additional Assumption III conditions.

```mermaid
flowchart LR
  X["X (Gaussian baseline covariate)"]
  A["A (binary treatment)"]
  M["M (continuous mediator)"]
  Y["Y (continuous outcome)"]
  R_M["R_M (mediator observation indicator)"]
  R_Y["R_Y (outcome observation indicator)"]
  M_obs0["M_obs0 (masked mediator input)"]
  Y_obs0["Y_obs0 (masked outcome input)"]
  X --> M
  X --> Y
  A --> M
  A --> Y
  M --> Y
  X --> R_M
  A --> R_M
  M --> R_M
  X --> R_Y
  A --> R_Y
  Y --> R_Y
  R_M --> M_obs0
  M --> M_obs0
  R_Y --> Y_obs0
  Y --> Y_obs0
```

## Variables and data-generating process

- **Variables and observed input.** One row per individual with X, T, R_M, M_obs0, R_Y, Y_obs0. T maps to A. A zero in a masked column with a zero response flag is a transport fill.
- **Draw order and scenarios.** Draw X and A independently, then M and Y. Draw the two response indicators with separate independent uniforms, conditional on their parent variables, and export the masked values.

### Structural equations

- **Structural parents.** `X -> M, X -> Y, A -> M, A -> Y, M -> Y, X -> R_M, A -> R_M, M -> R_M, X -> R_Y, A -> R_Y, Y -> R_Y, R_M -> M_obs0, M -> M_obs0, R_Y -> Y_obs0, Y -> Y_obs0`

```math
\begin{aligned}
X&\sim\mathcal N(0,1),\qquad A\sim\mathrm{Bern}(0.5),\\
M&=A+X+\epsilon_M,\\
Y&=A+(1+A)M+X+\epsilon_Y,\\
\epsilon_M,\epsilon_Y&\overset{\mathrm{ind}}{\sim}\mathcal N(0,1),\\
R_M\mid X,A,M&\sim\mathrm{Bern}\{\sigma(1.4+M+A+X)\},\\
R_Y\mid X,A,Y&\sim\mathrm{Bern}\{\sigma(1.8+Y+A+X)\},\\
M_{\mathrm{obs0}}&=R_MM,\qquad Y_{\mathrm{obs0}}=R_YY.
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
| $`\epsilon_M,\epsilon_Y`$ | Independent structural disturbances | Their distributions appear in the equations. Draw independently of the baseline and assignment draw. |
| $`R_M,R_Y`$ | Binary response flags | Each uses its own stated Bernoulli probability. |
| $`M_{\mathrm{obs0}},Y_{\mathrm{obs0}}`$ | Masked exports | Equal to the full-data value when observed and zero otherwise. |

## Data-generating process and estimand

- **Estimand.** Natural indirect effect (NIE). The superpopulation mean difference on the outcome scale. Both outcomes set treatment to 1. Average under the full-data law before response masking.

```math
\psi=\mathbb{E}\left[Y(1,M(1))-Y(1,M(0))\right].
```

- **Truth check.** The intervention shifts the mediator mean by one. Its outcome slope at treatment 1 is two. Their product is exactly 2.

## Benchmark comparison

- **Output and comparator.** Return a point estimate and interval. Use a parametric observed-data likelihood for the displayed outcome, mediator and response models followed by g-computation. Use the flags as part of the observed input.
- **Scoring and replication.** The proposed comparison attempts 1,000 independently seeded tables per fixed scenario at each listed sample size (1,000 individuals). Use the same table for each method within a replicate. Report bias and RMSE among finite point estimates and the fraction of missing or invalid estimates over all attempts. For 95% intervals, report coverage and mean length among valid intervals along with the interval failure fraction.

## Materials and access

- **Public materials.** The article and any linked supplements are available from their hosts under their stated access terms. [Author preprint with supplemental Table S1](https://arxiv.org/abs/2212.05577v3)
- **Reproduction and protected materials.** Extract the simulation package and load the scenario parameters from `config.json`. Call `generate(parameters, n=128, seed=1729)` and `truth(parameters)` in the supplied code. The linked package is for repository review. Keep the configuration and reference value on the evaluation side. [Simulation package](../../../../dgp-submissions/incoming/mediation-zuo-et-al-2025-continuous-mnar-v1.zip).
