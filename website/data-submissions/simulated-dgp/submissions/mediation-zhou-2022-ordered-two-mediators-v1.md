# Path-specific effect through the second of two ordered mediators

## Research question

- **Primary domain.** `mediation`
- **Keywords.** Ordered mediators; Path-specific effect; Latent baseline–outcome common cause
- **Question and intended use.** Estimate the cumulative path-specific effect obtained by changing treatment’s input only to the second mediator. This design is a candidate for evaluation.
- **Behavior under test.** The first mediator is a parent of the second mediator and the outcome. The two nested interventions preserve that ordering. A shared latent variable affects the baseline and the outcome.

## Study design and data source

- **Motivation and references.** Section 5 specifies the structural order, Supplement F reports the realized coefficients, and equation (19) gives the cumulative path-specific contrast. The reported matrices are fixed across replicates. [Zhou (2022), Semiparametric estimation for causal mediation analysis with multiple causally ordered mediators](https://doi.org/10.1111/rssb.12487)
- **Population and sampling.** Independent individuals. The source simulation uses 2,000 individuals per replicate.

## DAG and identification

- **Variables and causal structure.** `X_latent` is the unobserved common cause of X and Y, `X` groups four observed baseline covariates, `A` is the binary treatment, `M1` is the first continuous mediator, `M2` is the second continuous mediator, and `Y` is the continuous outcome.
- **DAG edges.** `X_latent -> X, X_latent -> Y, X -> A, X -> M1, X -> M2, X -> Y, A -> M1, A -> M2, A -> Y, M1 -> M2, M1 -> Y, M2 -> Y`
- **Assumptions.** Consistency, no interference, pointwise treatment and mediator positivity, and an independent-disturbance structural model. The latent common parent acts before treatment and has no direct path to A or either mediator conditional on X. The ordered nested-mean formula uses cross-world conditions of the structural model.

```mermaid
flowchart LR
  X_latent["X_latent (unobserved common cause of X and Y)"]
  X["X (four observed baseline covariates)"]
  A["A (binary treatment)"]
  M1["M1 (first continuous mediator)"]
  M2["M2 (second continuous mediator)"]
  Y["Y (continuous outcome)"]
  X_latent --> X
  X_latent --> Y
  X --> A
  X --> M1
  X --> M2
  X --> Y
  A --> M1
  A --> M2
  A --> Y
  M1 --> M2
  M1 --> Y
  M2 --> Y
```

## Variables and data-generating process

- **Variables and observed input.** One row per subject with X1–X4, A, M1, M2 and Y. The latent common cause and covariate-specific disturbances stay internal.
- **Draw order and scenarios.** Draw the four standard normal coordinates of U and the independent four-coordinate baseline disturbance. Then draw X, A, M1, M2 and Y in that order.

### Structural equations

- **Structural parents.** `X_latent -> X, X_latent -> Y, X -> A, X -> M1, X -> M2, X -> Y, A -> M1, A -> M2, A -> Y, M1 -> M2, M1 -> Y, M2 -> Y`

```math
\begin{aligned}
U&=(\epsilon_1,\epsilon_2,\epsilon_3,X_{\mathrm{latent}})^\top,\quad U\sim\mathcal N_4(0,I_4),\\
X&=B U+\epsilon_X,\quad \epsilon_X\sim\mathcal N_4(0,I_4),\\
B&=\begin{pmatrix}
0.77&-0.86&0.35&0.88\\
-0.99&-0.72&-0.10&0.54\\
-0.74&0.10&0.91&0.46\\
-0.21&-0.43&-0.21&-0.70
\end{pmatrix},\\
A\mid X&\sim\mathrm{Bern}\{\sigma(-0.36-0.08X_1-0.06X_2+0.4X_3-0.14X_4)\},\\
M_1&=0.3X_1+0.42X_2+0.48X_3+0.28X_4+0.41A+\epsilon_{M_1},\\
M_2&=0.04+0.2X_1+0.09X_2+0.12X_3+0.39X_4+0.34A+0.24M_1+\epsilon_{M_2},\\
Y&=-0.27-0.1X_{\mathrm{latent}}+0.25X_1+0.2X_2-0.08X_3+0.78X_4\\
 &\quad+0.76A-0.4M_1+0.96M_2+\epsilon_Y.
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`X`$ | Pretreatment covariate | The baseline law appears in the equations. |
| $`A`$ | Binary treatment | One for treatment and zero for control. |
| $`Y`$ | Outcome | Outcome scale and conditional law appear in the equations. |
| $`\sigma`$ | Logistic inverse link | $`\sigma(u)=(1+e^{-u})^{-1}`$. |
| $`\mathrm{Bern}(p)`$ | Bernoulli draw | One with probability $`p`$ and zero otherwise. |
| $`M_1,M_2`$ | Ordered mediators | M1 comes before M2. Both are continuous. |
| $`U,X_{\mathrm{latent}},B,I_4`$ | Baseline drivers, shared latent coordinate and matrices | The first three coordinates of U enter only the grouped baseline vector. Its fourth coordinate also enters Y. The coefficient matrix is fixed. I4 is the 4-by-4 identity. |
| $`\epsilon_X,\epsilon_{M_1},\epsilon_{M_2},\epsilon_Y`$ | Remaining disturbances | Mutually independent and independent of U and the treatment draw. The mediator and outcome errors are standard normal. |

## Data-generating process and estimand

- **Estimand.** Cumulative path-specific effect (cPSE). A population mean difference on the outcome scale. The treatment input to M1 is 0 in both terms, and the input to Y is 1.

```math
\begin{aligned}
\theta_{a_1a_2a_3}&=\mathbb E[Y(a_3,M_1(a_1),M_2(a_2,M_1(a_1)))],\\
\psi&=\theta_{011}-\theta_{001}.
\end{aligned}
```

- **Truth check.** The change in the M2 mean is 0.34 with M1 and the outcome treatment fixed. Its outcome coefficient is 0.96. Their product equals 0.3264.

## Benchmark comparison

- **Output and comparator.** Return a point estimate and interval. Compare with sequential g-computation that fits the two mediator regressions in causal order and integrates the fitted outcome regression. The latent baseline–outcome common cause is internal to the generator.
- **Scoring and replication.** The proposed comparison attempts 1,000 independently seeded tables per fixed scenario at each listed sample size (2,000 individuals). Use the same table for each method within a replicate. Report bias and RMSE among finite point estimates and the fraction of missing or invalid estimates over all attempts. For 95% intervals, report coverage and mean length among valid intervals along with the interval failure fraction.

## Materials and access

- **Public materials.** The article and any linked supplements are available from their hosts under their stated access terms. [Author preprint with Supplement F](https://arxiv.org/abs/2011.12751v2)
- **Reproduction and protected materials.** Extract the simulation package and load the scenario parameters from `config.json`. Call `generate(parameters, n=128, seed=1729)` and `truth(parameters)` in the supplied code. The linked package is for repository review. Keep the configuration and reference value on the evaluation side. [Simulation package](../../../../dgp-submissions/incoming/mediation-zhou-2022-ordered-two-mediators-v1.zip).
