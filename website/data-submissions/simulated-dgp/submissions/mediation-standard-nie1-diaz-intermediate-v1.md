# Natural indirect effect in a binary model without intermediate confounding

## Research question

- **Primary domain.** `mediation`
- **Keywords.** Binary variables; Nonlinear propensity; Natural indirect effect
- **Question and intended use.** Estimate the natural indirect effect on the risk-difference scale. This design is a candidate for evaluation.
- **Behavior under test.** The baseline influences both assignment and the mediator. Removing Z leaves a fully observed natural-effect design.

## Study design and data source

- **Motivation and references.** Section 5 supplies the baseline and treatment equations. Remove intermediate Z and set its coefficients in the mediator and outcome equations to zero. The benchmark targets the natural indirect effect in this resulting model. [Díaz, Hejazi, Rudolph and van der Laan (2021), Non-parametric efficient causal mediation with intermediate confounders](https://doi.org/10.1093/biomet/asaa085)
- **Population and sampling.** An independent sample of n individuals from the fixed structural configuration. Run sizes and replicate counts are evaluation settings.

## DAG and identification

- **Variables and causal structure.** `X` groups three binary baseline covariates, `A` is the binary treatment, `M` is the binary mediator, and `Y` is the binary outcome.
- **DAG edges.** `X -> A, X -> M, X -> Y, A -> M, A -> Y, M -> Y`
- **Assumptions.** Independent units and exogenous errors, consistency, no interference, conditional treatment and mediator exchangeability, the cross-world independence implied by the structural model, and treatment and mediator support. Logistic assignment gives pointwise positivity.

```mermaid
flowchart LR
  X["X (three binary baseline covariates)"]
  A["A (binary treatment)"]
  M["M (binary mediator)"]
  Y["Y (binary outcome)"]
  X --> A
  X --> M
  X --> Y
  A --> M
  A --> Y
  M --> Y
```

## Variables and data-generating process

- **Variables and observed input.** One row per subject with X1, X2, X3, A, M1 and Y. All columns are binary.
- **Draw order and scenarios.** Draw X1 and X2 independently, then X3. Draw A, M and Y. Use an independent uniform for each Bernoulli draw.

### Structural equations

- **Structural parents.** `X -> A, X -> M, X -> Y, A -> M, A -> Y, M -> Y`

```math
\begin{aligned}
X_1&\sim\mathrm{Bern}(0.6),\qquad X_2\sim\mathrm{Bern}(0.3),\\
X_3\mid X_1,X_2&\sim\mathrm{Bern}\{0.2+(X_1+X_2)/3\},\qquad S=X_1+X_2+X_3,\\
A\mid X&\sim\mathrm{Bern}\{\sigma(-2+S/4+3X_1X_2)\},\\
M\mid X,A&\sim\mathrm{Bern}\{\sigma(X_1+X_2+A-0.3AX_2)\},\\
Y\mid X,A,M&\sim\mathrm{Bern}\{\sigma((A+M)/(S+1))\}.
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

## Data-generating process and estimand

- **Estimand.** Natural indirect effect (NIE). The superpopulation mean difference on the outcome scale. Both outcomes set treatment to 1.

```math
\psi=\mathbb{E}\left[Y(1,M(1))-Y(1,M(0))\right].
```

- **Truth check.** Enumerate the eight baseline states. Multiply the treatment contrast in the mediator probability by the treatment-1 outcome risk difference comparing $`M=1`$ and $`M=0`$. Average over the joint law of X. The reference is 0.01686828166.

## Benchmark comparison

- **Output and comparator.** Return a point estimate and interval. Compare with parametric natural-effect g-computation using the displayed Bernoulli links.
- **Scoring and replication.** The proposed comparison attempts 1,000 independently seeded tables per fixed scenario at each listed sample size (1,000 individuals). Use the same table for each method within a replicate. Report bias and RMSE among finite point estimates and the fraction of missing or invalid estimates over all attempts. For 95% intervals, report coverage and mean length among valid intervals along with the interval failure fraction.

## Materials and access

- **Public materials.** The article and any linked supplements are available from their hosts under their stated access terms. [Author preprint, version 2](https://arxiv.org/abs/1912.09936v2)
- **Reproduction and protected materials.** Extract the complete-data package, load the native scenario from the corresponding `config.json`, and call `generate(config, n=128, seed=1729)` and `truth(config)` in its generator module. Use the separate mechanism and observation seed interfaces if evaluating the optional coefficient prior. Fix the configuration for repeated-sample coverage. The linked package is for repository review. [Complete-data simulation package](../../../../dgp-submissions/incoming/mediation-standard-nie1-complete-data-v1.zip).

The linked complete-data package includes an optional coefficient prior. The package code carries an Apache-2.0 license. For each mechanism seed, draw the configuration once and reuse it for all rows. Independently multiply the A and AX2 coefficients in the mediator logit and the A and M coefficients in the outcome logit numerator by $`\mathrm{Unif}(0.5,1.5)`$ draws. The treatment-path null zeros both mediator-logit treatment terms. The sign step reverses the M coefficient in the outcome logit numerator. Then use a mutually exclusive mixture: zero the treatment-to-mediator path with probability 0.15, zero the mediator-to-outcome path with probability 0.15, or leave the path coefficients as drawn with probability 0.70. Within the 0.70 branch, invoke the sign step with probability one half. Use separate observation seeds to generate replicate tables at the fixed configuration. The numerical reference uses the displayed fixed configuration.
