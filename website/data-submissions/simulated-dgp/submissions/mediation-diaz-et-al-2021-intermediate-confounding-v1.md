# Interventional indirect effect under intermediate confounding

## Research question

- **Primary domain.** `mediation`
- **Keywords.** Binary variables; Nonlinear propensity; Treatment-induced confounding; Interventional effect
- **Question and intended use.** Estimate the indirect effect of changing the baseline-conditional randomized mediator draw while leaving outcome treatment set to 1. This design is a candidate for evaluation.
- **Behavior under test.** A is a cause of the mediator–outcome confounder. Drawing the mediator independently conditional on baseline leaves Z under the outcome arm and defines an interventional effect.

## Study design and data source

- **Motivation and references.** Section 5 supplies the seven Bernoulli laws. Use the increasing logistic inverse link in the displayed simulation equations. Equations (2) and (3) define and identify the interventional contrast. [Díaz, Hejazi, Rudolph and van der Laan (2021), Non-parametric efficient causal mediation with intermediate confounders](https://doi.org/10.1093/biomet/asaa085)
- **Population and sampling.** An independent sample of n individuals from the fixed structural configuration. Run sizes and replicate counts are evaluation settings.

## DAG and identification

- **Variables and causal structure.** `X` groups three binary baseline covariates, `A` is the binary treatment, `M` is the binary mediator, `Y` is the binary outcome, and `Z` is the intermediate binary confounder.
- **DAG edges.** `X -> A, X -> M, X -> Y, A -> M, A -> Y, M -> Y, X -> Z, A -> Z, Z -> M, Z -> Y`
- **Assumptions.** Consistency, no interference, treatment exchangeability given X, mediator–outcome exchangeability given X, A and Z, and positive assignment and mediator probabilities on each baseline state. The mediator intervention uses an independent draw conditional on X.

```mermaid
flowchart LR
  X["X (three binary baseline covariates)"]
  A["A (binary treatment)"]
  M["M (binary mediator)"]
  Y["Y (binary outcome)"]
  Z["Z (intermediate binary confounder)"]
  X --> A
  X --> M
  X --> Y
  A --> M
  A --> Y
  M --> Y
  X --> Z
  A --> Z
  Z --> M
  Z --> Y
```

## Variables and data-generating process

- **Variables and observed input.** One row per subject with W1, W2, W3, A, Z, M and Y. Equations write W1–W3 as X1–X3. All columns are binary.
- **Draw order and scenarios.** Draw X1 and X2 independently, then X3. Draw A, Z, M and Y in that order. Use an independent uniform for each Bernoulli draw.

### Structural equations

- **Structural parents.** `X -> A, X -> M, X -> Y, A -> M, A -> Y, M -> Y, X -> Z, A -> Z, Z -> M, Z -> Y`

```math
\begin{aligned}
X_1&\sim\mathrm{Bern}(0.6),\qquad X_2\sim\mathrm{Bern}(0.3),\\
X_3\mid X_1,X_2&\sim\mathrm{Bern}\{0.2+(X_1+X_2)/3\},\qquad S=X_1+X_2+X_3,\\
A\mid X&\sim\mathrm{Bern}\{\sigma(-2+S/4+3X_1X_2)\},\\
Z\mid X,A&\sim\mathrm{Bern}\{\sigma(-0.25+S/3-A-AX_3)\},\\
M\mid X,A,Z&\sim\mathrm{Bern}\{\sigma(X_1+X_2+A-0.3AX_2-Z+AZ)\},\\
Y\mid X,A,M,Z&\sim\mathrm{Bern}\{\sigma((A-Z+M-AZ)/(S+1))\}.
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
| $`X_1,X_2,X_3,S`$ | Baseline entries and their sum | X3 is conditionally Bernoulli with the success probability shown above. |
| $`Z`$ | Intermediate confounder | The observed binary Z precedes M. |

## Data-generating process and estimand

- **Estimand.** Interventional indirect effect (IIE). A mean risk difference for the simulation population. Conditional on X, the random G draw is independent of the individual’s Z under outcome treatment and of the outcome disturbance.

```math
\psi=\mathbb{E}[Y(1,G_1)-Y(1,G_0)],\qquad G_a\mid X\sim\mathcal L(M(a)\mid X).
```

- **Truth check.** Sum over the eight baseline states and the binary intermediate confounder and mediator. Compute the mediator probability at each intervention by summing its two conditional probabilities under the corresponding Z law. Use the Z law under $`A=1`$ for both outcome terms. The reference is 0.03026875405.

## Benchmark comparison

- **Output and comparator.** Return a point estimate and interval. Compare with an interventional g-computation estimate that separately fits the intermediate and mediator laws before integrating the outcome regression.
- **Scoring and replication.** The proposed comparison attempts 1,000 independently seeded tables per fixed scenario at each listed sample size (1,000 individuals). Use the same table for each method within a replicate. Report bias and RMSE among finite point estimates and the fraction of missing or invalid estimates over all attempts. For 95% intervals, report coverage and mean length among valid intervals along with the interval failure fraction.

## Materials and access

- **Public materials.** The article and any linked supplements are available from their hosts under their stated access terms. [Author preprint, version 2](https://arxiv.org/abs/1912.09936v2)
- **Reproduction and protected materials.** Extract the simulation package and load the scenario parameters from `config.json`. Call `generate(parameters, n=128, seed=1729)` and `truth(parameters)` in the supplied code. The linked package is for repository review. Keep the configuration and reference value on the evaluation side. [Simulation package](../../../../dgp-submissions/incoming/mediation-diaz-et-al-2021-intermediate-confounding-v1.zip).
