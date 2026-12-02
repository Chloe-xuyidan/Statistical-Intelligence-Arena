# Joint indirect effect with correlated high-dimensional mediators

## Research question

- **Primary domain.** `mediation`
- **Keywords.** High-dimensional mediation; Correlated Gaussian errors; Randomized treatment
- **Question and intended use.** Estimate the natural indirect effect through the full vector of 100 mediators. This design is a candidate for evaluation.
- **Behavior under test.** Correlated mediator disturbances can make proxy coordinates predictive even without both causal path coefficients. The benchmark asks whether a method recovers the joint effect under sparsity.

## Study design and data source

- **Motivation and references.** Simulation B in Section 5 specifies two active mediators, one treatment-only mediator and three outcome-only mediators. This design uses the article’s cross-block correlation for all coordinates outside the active block. The author code at commit 7617776b1a6415a185e18d336a5709c4d38f0555 applies the bridge correlation to a smaller subset and orders the coordinates differently. [Jones, Ertefaie and Strawderman (2025), Causal mediation analysis: selection with asymptotically valid inference](https://doi.org/10.1093/jrsssb/qkae109)
- **Population and sampling.** IID individuals. The fixed design uses 100 mediator coordinates and the source comparison uses 200 rows.

## DAG and identification

- **Variables and causal structure.** `A` is the binary treatment, `M` is the 100-coordinate mediator, and `Y` is the continuous outcome.
- **DAG edges.** `A -> M, A -> Y, M -> Y`
- **Assumptions.** Treatment randomization, consistency, no interference, independent outcome disturbance and sufficient joint mediator support. The mediator covariance is positive definite. Shared exogenous variation is internal to the mediator vector.

```mermaid
flowchart LR
  A["A (binary treatment)"]
  M["M (100-coordinate mediator)"]
  Y["Y (continuous outcome)"]
  A --> M
  A --> Y
  M --> Y
```

## Variables and data-generating process

- **Variables and observed input.** Each row contains A, M001 through M100, and Y. The complete-data package labels the same ordered mediator coordinates M1 through M100.
- **Draw order and scenarios.** Draw random assignment, then the joint mediator error and the outcome error. The diagram groups all mediator coordinates in one node. Only the coordinate paths shown by the indicator sets in the equations carry nonzero coefficients. The single `simulation_b_n200_p100_rho05` scenario uses 200 individuals, 100 mediator coordinates and the within-block and cross-block error correlations specified below.

### Structural equations

- **Structural parents.** `A -> M, A -> Y, M -> Y`

```math
\begin{aligned}
A&\sim\mathrm{Bern}(0.5),\quad \epsilon\sim\mathcal N_{100}(0,\Sigma),\quad \epsilon_Y\sim\mathcal N(0,1),\\
M_j&=A\,\mathbf 1\{j\in\{1,2,3\}\}+\epsilon_j,\quad j=1,\ldots,100,\\
Y&=2A+M_1+M_2+M_4+M_5+M_6+\epsilon_Y,\\
\Sigma_{jk}&=\begin{cases}
1 & j=k,\\
0.5 & j\ne k\text{ and }j,k\text{ in the same block},\\
0.25 & j,k\text{ in distinct blocks}.
\end{cases}
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`A`$ | Binary treatment | One for treatment and zero for control. |
| $`M`$ | Mediator | Joint mediator vector, with coordinate laws specified above. |
| $`Y`$ | Outcome | Outcome scale and conditional law appear in the equations. |
| $`\mathrm{Bern}(p)`$ | Bernoulli draw | One with probability $`p`$ and zero otherwise. |
| $`j,k`$ | Mediator indices | The blocks are {1, 2} and {3, …, 100}. |
| $`\Sigma,\epsilon,\epsilon_Y`$ | Covariance and disturbances | The case law uses a unit diagonal. Draw the Gaussian vector independently of treatment and outcome noise. The complete-data generator factors the same covariance; neither generator multiplies by the unused mediator_error_sd field. |
| $`\mathbf 1\{\cdot\}`$ | Indicator function | One when the event holds, zero otherwise. |

## Data-generating process and estimand

- **Estimand.** Natural indirect effect (NIE). The superpopulation mean difference on the outcome scale. Both outcomes set treatment to 1. All 100 mediator coordinates are intervened on jointly.

```math
\psi=\mathbb{E}\left[Y(1,M(1))-Y(1,M(0))\right].
```

- **Truth check.** Only indices 1 and 2 appear on both paths, giving $`\mathrm{NIE}=2`$ exactly. The joint normal mediator covariance affects sampling but cancels from this linear mean contrast.

## Benchmark comparison

- **Output and comparator.** Return a joint NIE and an interval. Compare with a regularized product-of-coefficients estimate whose tuning uses only the observed table. Use the same mediator coordinates and randomized design for all methods.
- **Scoring and replication.** The proposed comparison attempts 1,000 independently seeded tables per fixed scenario at each listed sample size (200 individuals). Use the same table for each method within a replicate. Report bias and RMSE among finite point estimates and the fraction of missing or invalid estimates over all attempts. For 95% intervals, report coverage and mean length among valid intervals along with the interval failure fraction.

## Materials and access

- **Public materials.** The article and any linked supplements are available from their hosts under their stated access terms.
- **Reproduction and protected materials.** Extract the simulation package and load the scenario parameters from `config.json`. Call `generate(parameters, n=128, seed=1729)` and `truth(parameters)` in the supplied code. The linked package is for repository review. Keep the configuration and reference value on the evaluation side. [Simulation B archive](../../../../dgp-submissions/incoming/mediation-jones-et-al-2025-correlated-sparse-v1-rev1.zip), [Optional complete-data coefficient prior](../../../../dgp-submissions/incoming/mediation-standard-nie1-complete-data-v1.zip).

The linked complete-data package includes an optional coefficient prior. The package code carries an Apache-2.0 license. For each mechanism seed, draw the configuration once and reuse it for all rows. Draw the mediator count uniformly from 10, 20, 50 and 100, preserving the two active coordinates and both sets of nonzero path indices. The within-block correlation is uniform on $`(0.15,0.6)`$ and the bridge correlation is uniform between zero and the drawn within-block correlation. The two nonzero path coefficients have independent uniform magnitudes on $`(0.3,1.5)`$ with independent, equiprobable signs. Draw the outcome noise SD uniformly on $`(0.6,1.5)`$. The sign step leaves the draw as is. Then use a mutually exclusive mixture: zero the treatment-to-mediator path with probability 0.15, zero the mediator-to-outcome path with probability 0.15, or leave the path coefficients as drawn with probability 0.70. Within the 0.70 branch, invoke the sign step with probability one half. Use separate observation seeds to generate replicate tables at the fixed configuration. The numerical reference uses the displayed fixed configuration.
