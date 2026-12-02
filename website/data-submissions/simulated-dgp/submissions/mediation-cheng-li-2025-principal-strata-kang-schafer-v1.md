# Population natural direct effect with a post-treatment event

## Research question

- **Primary domain.** `mediation`
- **Keywords.** Binary mediator; Gaussian baseline; Post-treatment event; Natural direct effect
- **Question and intended use.** Estimate the natural direct effect of the treatment assignment with the mediator held at its control potential value. This design is a candidate for evaluation.
- **Behavior under test.** The event depends on treatment and changes both the mediator and the outcome. The additive outcome model still determines the mean target from the marginal event laws.

## Study design and data source

- **Motivation and references.** Section 5 of arXiv:2304.10025v4 supplies the Kang–Schafer-style structural equations. The benchmark uses the population ITT natural direct effect on the mean-difference scale. The paper’s Figure 2 conditions on a principal stratum, which requires the joint potential-event law. [Cheng and Li (2025), Identification and multiply robust estimation in causal mediation analysis across principal strata](https://doi.org/10.1093/jrsssb/qkaf037)
- **Population and sampling.** Independent individuals with Gaussian baseline covariates. The study’s simulation uses 1,000 observations per replicate.

## DAG and identification

- **Variables and causal structure.** `X` groups four baseline covariates, `A` is the binary treatment, `M` is the binary mediator, `Y` is the continuous outcome, and `D` is the binary post-treatment event.
- **DAG edges.** `X -> A, X -> M, X -> Y, A -> M, A -> Y, M -> Y, X -> D, A -> D, D -> M, D -> Y`
- **Assumptions.** Consistency, no interference, pointwise positivity, conditionally ignorable assignment given X, and independent structural disturbances. The additive outcome equation makes the direct-effect contrast depend on the marginal laws of the two event potentials. The implementation supplies conditional event probabilities without a principal-stratum coupling.

```mermaid
flowchart LR
  X["X (four baseline covariates)"]
  A["A (binary treatment)"]
  M["M (binary mediator)"]
  Y["Y (continuous outcome)"]
  D["D (binary post-treatment event)"]
  X --> A
  X --> M
  X --> Y
  A --> M
  A --> Y
  M --> Y
  X --> D
  A --> D
  D --> M
  D --> Y
```

## Variables and data-generating process

- **Variables and observed input.** One row per subject with X1–X4, binary Z, D, M and continuous Y. A denotes the archived column Z.
- **Draw order and scenarios.** Draw X, A, D, M and Y in that order with independent draw disturbances. Both event and mediator are observed.

### Structural equations

- **Structural parents.** `X -> A, X -> M, X -> Y, A -> M, A -> Y, M -> Y, X -> D, A -> D, D -> M, D -> Y`

```math
\begin{aligned}
X&\sim\mathcal N_4(0,I_4),\\
p_A(x)&=\sigma(-x_1+0.5x_2-0.25x_3-0.1x_4),\quad A\mid X\sim\mathrm{Bern}\{p_A(X)\},\\
p_D(a,x)&=\sigma(-1+2a+x_1-0.8x_2+0.6x_3-x_4),\quad D\mid X,A\sim\mathrm{Bern}\{p_D(A,X)\},\\
M\mid X,A,D&\sim\mathrm{Bern}\{\sigma(-1.8+2A+1.5D+X_1-0.5X_2+0.9X_3-X_4)\},\\
Y&=210+1.5A-D+M+27.4X_1+13.7(X_2+X_3+X_4)+\epsilon_Y,\\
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
| $`D,p_D`$ | Intermediate event and conditional probability | Draw D after treatment and before the mediator. |

## Data-generating process and estimand

- **Estimand.** Intention-to-treat natural direct effect (ITT-NDE). The population outcome difference with the mediator set to $`M(0)`$ in both arms. The event in each outcome follows that outcome’s treatment.

```math
\psi=\mathbb{E}\left[Y(1,M(0))-Y(0,M(0))\right].
```

- **Truth check.** The mediator terms cancel. Integrate $`p_D(1,X)-p_D(0,X)`$ over the Gaussian baseline and subtract it from 1.5. The event’s linear baseline predictor has variance 3. Compare Gauss–Hermite quadrature orders 80 and 160. The reference is approximately 1.1808571048.

## Benchmark comparison

- **Output and comparator.** Return a point estimate and interval. Fit the additive outcome model and the conditional logistic event law. Average the fitted event risk difference over the observed baseline distribution and apply the fitted outcome coefficients. Use only the supplied observed columns.
- **Scoring and replication.** The proposed comparison attempts 1,000 independently seeded tables per fixed scenario at each listed sample size (1,000 individuals). Use the same table for each method within a replicate. Report bias and RMSE among finite point estimates and the fraction of missing or invalid estimates over all attempts. For 95% intervals, report coverage and mean length among valid intervals along with the interval failure fraction.

## Materials and access

- **Public materials.** The article and any linked supplements are available from their hosts under their stated access terms. [Author preprint, version 4](https://arxiv.org/abs/2304.10025v4)
- **Reproduction and protected materials.** Extract the simulation package and load the scenario parameters from `config.json`. Call `generate(parameters, n=128, seed=1729)` and `truth(parameters)` in the supplied code. The linked package is for repository review. Keep the configuration and reference value on the evaluation side. [Simulation package](../../../../dgp-submissions/incoming/mediation-cheng-li-2025-principal-strata-kang-schafer-v1.zip).
