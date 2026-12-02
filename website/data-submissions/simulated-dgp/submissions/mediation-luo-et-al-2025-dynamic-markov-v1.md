# Dynamic mediation through the first of three Markov mediators

## Research question

- **Primary domain.** `mediation`
- **Keywords.** Longitudinal mediation; Markov dependence; Mediator intervention
- **Question and intended use.** Estimate how much of the cumulative treatment effect over ten stages disappears when the first mediator is set to zero at every stage. This design is a candidate for evaluation.
- **Behavior under test.** Mediator dependence propagates within stages through the contemporaneous residual equations and across stages through the Markov state.

## Study design and data source

- **Motivation and references.** Equations (3) and (4), Definition 1 and Sections 4.1–4.2 supply the Markov equations, contemporaneous graph and ten-stage contrast. The time-specific coefficients use a fixed draw from the paper’s specified uniform law. The reference value is conditional on this draw. [Luo et al. (2025), Multivariate dynamic mediation analysis under a reinforcement learning framework](https://doi.org/10.1214/24-AOS2475)
- **Population and sampling.** Independent subjects, each observed at ten times. Within a subject, the outcome and mediators are serially dependent. The source setting uses 100 subjects.

## DAG and identification

- **Variables and causal structure.** `M_lag` is the previous three-coordinate mediator, `R_lag` is the previous reward, `A` is the current binary treatment, `M1` is the current first mediator, `M2` is the current second mediator, `M3` is the current third mediator, and `R` is the current reward.
- **DAG edges.** `M_lag -> M1, M_lag -> M2, M_lag -> M3, M_lag -> R, R_lag -> M1, R_lag -> M2, R_lag -> M3, R_lag -> R, A -> M1, A -> M2, A -> M3, A -> R, M1 -> M2, M1 -> M3, M2 -> M3, M1 -> R, M2 -> R, M3 -> R`
- **Assumptions.** Consistency under stage-specific interventions, no interference, independent sequential randomization with positive assignment probabilities, and independent structural disturbances. The fitted transition model must preserve the given within-stage mediator ordering for the intervention.

```mermaid
flowchart LR
  M_lag["M_lag (previous three-coordinate mediator)"]
  R_lag["R_lag (previous reward)"]
  A["A (current binary treatment)"]
  M1["M1 (current first mediator)"]
  M2["M2 (current second mediator)"]
  M3["M3 (current third mediator)"]
  R["R (current reward)"]
  M_lag --> M1
  M_lag --> M2
  M_lag --> M3
  M_lag --> R
  R_lag --> M1
  R_lag --> M2
  R_lag --> M3
  R_lag --> R
  A --> M1
  A --> M2
  A --> M3
  A --> R
  M1 --> M2
  M1 --> M3
  M2 --> M3
  M1 --> R
  M2 --> R
  M3 --> R
```

## Variables and data-generating process

- **Variables and observed input.** One wide row per subject. Stage 1 contributes A01, M01_1, M01_2, M01_3 and R01. Advance the two-digit time index through 10. M_lag and R_lag denote the mediator vector and reward from the preceding stage. They start at zero.
- **Draw order and scenarios.** At each stage draw an independent treatment, compute the mediator centers from the previous state, then draw M1, M2, M3 and R in order. The diagram shows one stage. Its lag inputs come from the previous stage. Reset the initial state for each subject. The single `finite_T10_seeded_coefficients` scenario uses ten stages and one fixed draw of time-specific coefficients across all subjects and replicates.

### Structural equations

- **Structural parents.** `M_lag -> M1, M_lag -> M2, M_lag -> M3, M_lag -> R, R_lag -> M1, R_lag -> M2, R_lag -> M3, R_lag -> R, A -> M1, A -> M2, A -> M3, A -> R, M1 -> M2, M1 -> M3, M2 -> M3, M1 -> R, M2 -> R, M3 -> R`

```math
\begin{aligned}
M_0&=0_3,\quad R_0=0,\quad A_t\sim\mathrm{Bern}(0.5),\\
\mu_t&=\alpha_{1t}+\delta_{1t} A_t+\Gamma_{1t}M_{t-1}+\zeta_{1t}R_{t-1},\\
W&=\begin{pmatrix}0&-0.8&0.61\\0&0&-0.82\\0&0&0\end{pmatrix},\\
M_{tj}&=\mu_{tj}+\epsilon_{tj}+\sum_{k=1}^{j-1}W_{kj}(M_{tk}-\mu_{tk}),\quad j=1,2,3,\\
R_t&=\alpha_{2t}+\delta_{2t}A_t+\gamma_{2t}^{\top}M_{t-1}
+\zeta_{2t}R_{t-1}+\kappa_t^\top M_t+\epsilon_{Rt},\\
\epsilon_{t1},\epsilon_{t2},\epsilon_{t3},\epsilon_{Rt}&\overset{\mathrm{ind}}{\sim}\mathcal N(0,1).
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`t,j,k`$ | Stage and mediator indices | $`t=1,\ldots,10`$, $`j,k=1,\ldots,3`$, with k below j in the contemporaneous sum. |
| $`M_t,M_{tj},M_0`$ | Mediator vector, coordinate and initial state | Three continuous coordinates with the within-stage order shown above. The initial vector has three zeros. |
| $`R_t,R_0`$ | Reward and initial reward | Continuous reward. The initial state fixes R0 to zero. |
| $`A_t,\mu_t,W`$ | Treatment, mediator centers and within-stage edge weights | Independent Bernoulli assignment at each stage. The centers depend on the prior state. The fixed triangular matrix gives weights on centered preceding mediators. |
| $`\alpha_{1t},\delta_{1t},\Gamma_{1t},\zeta_{1t}`$ | Stage-specific mediator coefficients | Three intercepts, three treatment slopes, a 3-by-3 lagged-mediator matrix and three lagged-reward slopes. The shared coefficient draw is described below. |
| $`\alpha_{2t},\delta_{2t},\gamma_{2t},\zeta_{2t},\kappa_t`$ | Stage-specific reward coefficients | One intercept, one treatment slope, three lagged-mediator slopes, one lagged-reward slope and three current mediator slopes. |
| $`\epsilon_{tj},\epsilon_{Rt}`$ | Structural errors | Draw independently over stages, subjects, coordinates, and the treatment stream. |
| $`\mathrm{Bern}(p)`$ | Bernoulli draw | One with probability $`p`$ and zero otherwise. |

Initialize `random.Random(20251031)` once and call `uniform(-0.5, 0.5)` 270 times. At each stage draw the mediator coefficient groups in the equation’s order, then the reward coefficient groups in the equation’s order. Fill the 3-by-3 matrix row by row. The stored `config.json` contains the realized coefficient arrays. Reuse them across subjects and replicate tables.

## Data-generating process and estimand

- **Estimand.** Finite-horizon individual mediator-1 effect. A contrast of population mean sums of rewards. The subscript 1 on the mediator selects its first coordinate, with a fresh zero intervention at each stage.

```math
\begin{aligned}
Q(a)&=\mathbb E\left[\sum_{t=1}^{10}R_t\mid \mathrm{do}(A_{1:10}=a)\right],\\
Q_0(a)&=\mathbb E\left[\sum_{t=1}^{10}R_t\mid \mathrm{do}(A_{1:10}=a,M_{1:10,1}=0)\right],\\
\psi&=Q(1)-Q(0)-Q_0(1)+Q_0(0).
\end{aligned}
```

- **Truth check.** Evaluate the four mean recursions with disturbances set to zero. Replace the $`M_{t1}`$ equation by $`M_{t1}=0`$ in the two clamped trajectories and feed the resulting state to later equations. A separate treatment-derivative recursion checks the fixed-draw truth of −0.02804345470955405.

## Benchmark comparison

- **Output and comparator.** Return the point estimate and interval. Compare with parametric sequential g-computation from a fitted stage-specific transition model. Resample whole subjects when using a bootstrap.
- **Scoring and replication.** The proposed comparison attempts 1,000 independently seeded tables per fixed scenario at each listed sample size (100 subjects, each with all ten periods). Use the same table for each method within a replicate. Report bias and RMSE among finite point estimates and the fraction of missing or invalid estimates over all attempts. For 95% intervals, report coverage and mean length among valid intervals along with the interval failure fraction.

## Materials and access

- **Public materials.** The article and any linked supplements are available from their hosts under their stated access terms. [Author preprint, version 2](https://arxiv.org/abs/2310.16203v2)
- **Reproduction and protected materials.** Extract the simulation package and load the scenario parameters from `config.json`. Call `generate(parameters, n=128, seed=1729)` and `truth(parameters)` in the supplied code. The linked package is for repository review. Keep the configuration and reference value on the evaluation side. [Simulation package](../../../../dgp-submissions/incoming/mediation-luo-et-al-2025-dynamic-markov-v1.zip).
