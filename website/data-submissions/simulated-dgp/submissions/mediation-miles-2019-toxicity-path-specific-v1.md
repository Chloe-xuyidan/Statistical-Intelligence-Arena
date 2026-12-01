# Path-specific effect with a treatment-induced confounder vector

## Research question

- **Primary domain.** `mediation`
- **Keywords.** Treatment–mediator interaction; Continuous mediator; Treatment-induced confounding; Path-specific effect
- **Question and intended use.** Estimate the path-specific effect of changing only treatment’s input to the mediator mechanism. This design is a candidate for evaluation.
- **Behavior under test.** Exposure creates a vector of mediator–outcome confounders. Holding it at its reference-arm value isolates the path that goes from treatment directly to the mediator and then to the outcome.

## Study design and data source

- **Motivation and references.** Section 5 of arXiv:1710.02011v1 supplies the toxicity simulation. Section 2 defines the path-specific effect. Use treatment levels 0 for the reference and 1 for the moved mediator arm. This coding follows the plotted range of the nested mean. [Miles et al. (2019), On semiparametric estimation of a path-specific effect in the presence of mediator-outcome confounding](https://doi.org/10.1093/biomet/asz063)
- **Population and sampling.** Independent individuals. The source simulation uses 5,000 per replicate.

## DAG and identification

- **Variables and causal structure.** `X` is the continuous baseline covariate, `A` is the binary treatment, `M` is the continuous mediator, `Y` is the continuous outcome, and `C` is the three-coordinate intermediate confounder.
- **DAG edges.** `X -> A, X -> M, X -> Y, A -> M, A -> Y, M -> Y, X -> C, A -> C, C -> M, C -> Y`
- **Assumptions.** Consistency, no interference, treatment and mediator positivity, and the independent-disturbance structural model. The nested contrast uses the treatment-reference confounder vector in both arms.

```mermaid
flowchart LR
  X["X (continuous baseline covariate)"]
  A["A (binary treatment)"]
  M["M (continuous mediator)"]
  Y["Y (continuous outcome)"]
  C["C (three-coordinate intermediate confounder)"]
  X --> A
  X --> M
  X --> Y
  A --> M
  A --> Y
  M --> Y
  X --> C
  A --> C
  C --> M
  C --> Y
```

## Variables and data-generating process

- **Variables and observed input.** One row per individual. Columns C0 and C11–C13 store X and C, respectively, alongside A, M and Y.
- **Draw order and scenarios.** Draw the uniform baseline, binary treatment, Gaussian confounder vector, mediator and outcome.

### Structural equations

- **Structural parents.** `X -> A, X -> M, X -> Y, A -> M, A -> Y, M -> Y, X -> C, A -> C, C -> M, C -> Y`

```math
\begin{aligned}
X&\sim\mathrm{Unif}(0,2),\qquad A\mid X\sim\mathrm{Bern}\{\sigma(0.9+0.3X)\},\\
C&=(0.8,0.6,-0.3)^\top+(1,0.1,0.2)^\top X+(0.5,-0.4,0.5)^\top A\\
&\quad+(-0.1,0.8,-0.2)^\top XA+\epsilon_C,\quad \epsilon_C\sim\mathcal N_3(0,I_3),\\
M&=-0.5-0.2X+0.3A+(-0.2,0.1,0.5)C+0.4AC_1+\epsilon_M,\\
Y&=0.2+0.2X+0.6A+(1,0.7,0.3)C+(-0.9-0.8A)M+\epsilon_Y.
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
| $`C,C_1`$ | Intermediate vector and its first coordinate | The vector is conditional on X and A. C1 is its coordinate indexed 1. |
| $`\epsilon_C,I_3`$ | Intermediate noise and three-dimensional identity matrix | Independent standard normal coordinates, independent of the other draws. |

## Data-generating process and estimand

- **Estimand.** Path-specific effect (PSE). A mean difference in the simulation population along the path $`A\to M\to Y`$. $`A=0`$ applies to the intermediate confounder and to the outcome in both terms.

```math
\psi=\mathbb E\{Y(0,C(0),M(1,C(0)))-Y(0,C(0),M(0,C(0)))\}.
```

- **Truth check.** The mediator shift conditional on the reference confounder is $`0.3+0.4C_1(0)`$. The reference-arm outcome slope is −0.9 and $`\mathbb E[C_1(0)]=1.8`$. The nested means are 2.678 and 3.596, giving −0.918.

## Benchmark comparison

- **Output and comparator.** Return a point estimate and interval. Use a parametric edge g-computation baseline with fitted intermediate, mediator and outcome regressions and the same observed confounder vector.
- **Scoring and replication.** The proposed comparison attempts 1,000 independently seeded tables per fixed scenario at each listed sample size (5,000 individuals). Use the same table for each method within a replicate. Report bias and RMSE among finite point estimates and the fraction of missing or invalid estimates over all attempts. For 95% intervals, report coverage and mean length among valid intervals along with the interval failure fraction.

## Materials and access

- **Public materials.** The article and any linked supplements are available from their hosts under their stated access terms. [Author preprint, version 1](https://arxiv.org/abs/1710.02011v1)
- **Reproduction and protected materials.** Extract the simulation package and load the scenario parameters from `config.json`. Call `generate(parameters, n=128, seed=1729)` and `truth(parameters)` in the supplied code. The linked package is for repository review. Keep the configuration and reference value on the evaluation side. [Simulation package](../../../../dgp-submissions/incoming/mediation-miles-2019-toxicity-path-specific-v1.zip).
