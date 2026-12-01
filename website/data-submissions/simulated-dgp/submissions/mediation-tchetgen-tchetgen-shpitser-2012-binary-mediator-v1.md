# Natural indirect effect with a binary mediator and dependent covariates

## Research question

- **Primary domain.** `mediation`
- **Keywords.** Binary mediator; Treatment–mediator interaction; Dependent baseline covariates
- **Question and intended use.** Estimate the natural indirect effect under covariate-dependent treatment and mediator assignment. This design is a candidate for evaluation.
- **Behavior under test.** The treatment and mediator scores include an interaction between baseline coordinates, and the mediator’s outcome slope varies by treatment. This design tests whether nuisance fits account for both features.

## Study design and data source

- **Motivation and references.** Section 3 supplies the baseline, treatment, mediator and outcome models. Equation (1) defines the nested mean. The benchmark uses the difference in nested means for the indirect effect at treatment 1. [Tchetgen Tchetgen and Shpitser (2012), Semiparametric theory for causal mediation analysis](https://arxiv.org/abs/1210.4654v1)
- **Population and sampling.** Draw independent individuals. Section 3 uses sample sizes 600 and 1000.

## DAG and identification

- **Variables and causal structure.** `X` groups two binary baseline covariates and one Gaussian baseline covariate, `A` is the binary treatment, `M` is the binary mediator, and `Y` is the continuous outcome.
- **DAG edges.** `X -> A, X -> M, X -> Y, A -> M, A -> Y, M -> Y`
- **Assumptions.** Independent units and exogenous errors, consistency, no interference, conditional treatment and mediator exchangeability, the cross-world independence implied by the structural model, and treatment and mediator support. Logistic assignment gives pointwise positivity.

```mermaid
flowchart LR
  X["X (two binary and one Gaussian baseline covariates)"]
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

- **Variables and observed input.** Each individual contributes X1, X2, X3, A, M and Y. The complete-data package exports M as M1.
- **Draw order and scenarios.** Draw X1, then X2 conditional on X1, then X3 conditional on both. Draw A, M and Y in order. The covariance among X coordinates is internal to the grouped X node.

### Structural equations

- **Structural parents.** `X -> A, X -> M, X -> Y, A -> M, A -> Y, M -> Y`

```math
\begin{aligned}
X_1&\sim\mathrm{Bern}(0.4),\quad X_2\mid X_1\sim\mathrm{Bern}(0.3+0.4X_1),\\
X_3&=-0.024-0.4X_1+0.4X_2+\epsilon_X,\\
A\mid X&\sim\mathrm{Bern}\{\sigma(0.4+X_1-X_2+0.1X_3-1.5X_1X_3)\},\\
M\mid X,A&\sim\mathrm{Bern}\{\sigma(0.5-X_1+0.5X_2-0.9X_3-1.5X_1X_3+A)\},\\
Y&=1+0.2X_1+0.3X_2+1.4X_3-2.5A-3.5M+5AM+\epsilon_Y.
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
| $`X_1,X_2,X_3`$ | Baseline draw order | The two Bernoulli draws precede the conditional Gaussian draw. |
| $`\epsilon_X,\epsilon_Y`$ | Structural disturbances | Independent standard normal errors, independent of the uniforms for the Bernoulli draws. |

## Data-generating process and estimand

- **Estimand.** Natural indirect effect (NIE). The superpopulation mean difference on the outcome scale. Both outcomes set treatment to 1.

```math
\psi=\mathbb{E}\left[Y(1,M(1))-Y(1,M(0))\right].
```

- **Truth check.** Enumerate the four binary baseline states and use Gauss–Hermite quadrature for the conditional Gaussian coordinate. Integrate 1.5 times the difference of the two mediator probabilities over the baseline population. The reference is approximately 0.2366199013.

## Benchmark comparison

- **Output and comparator.** Return a point estimate and interval. Use parametric mediation g-computation with correctly specified links as a baseline. Fit the mediator distribution and the outcome regression on the observed table, then integrate the outcome regression at treatment 1 against the fitted mediator laws for treatments 1 and 0 and average over baseline covariates.
- **Scoring and replication.** The proposed comparison attempts 1,000 independently seeded tables per fixed scenario at each listed sample size (600 and 1,000 individuals). Use the same table for each method within a replicate. Report bias and RMSE among finite point estimates and the fraction of missing or invalid estimates over all attempts. For 95% intervals, report coverage and mean length among valid intervals along with the interval failure fraction.

## Materials and access

- **Public materials.** The article and any linked supplements are available from their hosts under their stated access terms.
- **Reproduction and protected materials.** Extract the simulation package and load the scenario parameters from `config.json` in `contributions/nie-eric-original-v1/`. Call `generate(parameters, n=128, seed=1729)` and `truth(parameters)` in the supplied code. The linked package is for repository review. Keep the configuration and reference value on the evaluation side. [Section 3 simulation archive](../../../../dgp-submissions/incoming/contributions.zip), [Optional complete-data coefficient prior](../../../../dgp-submissions/incoming/mediation-standard-nie1-complete-data-v1.zip).

The linked complete-data package includes an optional coefficient prior. The package code carries an Apache-2.0 license. For each mechanism seed, draw the configuration once and reuse it for all rows. Independently multiply the treatment slope in the mediator logit, the X3 conditional SD and the outcome SD by $`\mathrm{Unif}(0.5,1.5)`$ draws. The outcome-path null zeros both the M and the AM outcome slopes. The sign step leaves the draw as is. Then use a mutually exclusive mixture: zero the treatment-to-mediator path with probability 0.15, zero the mediator-to-outcome path with probability 0.15, or leave the path coefficients as drawn with probability 0.70. Within the 0.70 branch, invoke the sign step with probability one half. Use separate observation seeds to generate replicate tables at the fixed configuration. The numerical reference uses the displayed fixed configuration.
