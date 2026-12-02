# Joint indirect effect through three binary mediators

## Research question

- **Primary domain.** `mediation`
- **Keywords.** Multiple mediators; Nonlinear Bernoulli mechanisms; Joint intervention
- **Question and intended use.** Estimate a joint natural indirect effect with three binary mediators. This design is a candidate for evaluation.
- **Behavior under test.** The mediator coordinates have different nonlinear responses to treatment and their outcome coefficients have mixed signs. The resulting mean contrast can be checked by exhaustive enumeration.

## Study design and data source

- **Motivation and references.** Section 5 supplies the binary baseline and mediator distributions. This benchmark intervenes jointly on the three mediators to define a natural indirect effect. [Díaz and Hejazi (2020), Causal Mediation Analysis for Stochastic Interventions](https://doi.org/10.1111/rssb.12362)
- **Population and sampling.** An independent sample of n individuals from the fixed structural configuration. Run sizes and replicate counts are evaluation settings.

## DAG and identification

- **Variables and causal structure.** `X` groups three binary baseline covariates, `A` is the binary treatment, `M` groups three binary mediators, and `Y` is the continuous outcome.
- **DAG edges.** `X -> A, X -> M, X -> Y, A -> M, A -> Y, M -> Y`
- **Assumptions.** Independent units and exogenous errors, consistency, no interference, conditional treatment and mediator exchangeability, the cross-world independence implied by the structural model, and treatment and mediator support. Logistic assignment gives pointwise positivity.

```mermaid
flowchart LR
  X["X (three binary baseline covariates)"]
  A["A (binary treatment)"]
  M["M (three binary mediators)"]
  Y["Y (continuous outcome)"]
  X --> A
  X --> M
  X --> Y
  A --> M
  A --> Y
  M --> Y
```

## Variables and data-generating process

- **Variables and observed input.** One row per subject. Columns W1–W3 map to X1–X3 and Z1–Z3 map to M1–M3. A and Y use the same names in both generator interfaces.
- **Draw order and scenarios.** Draw independent baseline Bernoulli variables, then treatment. The three mediator draws are conditionally independent given A and X. Draw the normal outcome disturbance last.

### Structural equations

- **Structural parents.** `X -> A, X -> M, X -> Y, A -> M, A -> Y, M -> Y`

```math
\begin{aligned}
X_1&\sim\mathrm{Bern}(0.5),\quad X_2\sim\mathrm{Bern}(0.65),\quad X_3\sim\mathrm{Bern}(0.35),\\
s(X)&=X_1+X_2+X_3,\quad A\mid X\sim\mathrm{Bern}\{0.1+s(X)/4\},\\
M_j\mid X,A&\sim\mathrm{Bern}\{p_j(A,X)\},\quad j=1,2,3,\\
p_1(a,x)&=1-\sigma\{(a+x_1)/(a+x_1+0.5)\},\\
p_2(a,x)&=\sigma\{(a-1+x_2)/(x_3+3)\},\\
p_3(a,x)&=\sigma\{(a-2+2x_1)/(2x_1+0.5)\},\\
Y&=M_1+M_2-M_3+A-0.1s(X)^2+\epsilon_Y,\quad \epsilon_Y\sim\mathcal N(0,0.5^2).
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`X`$ | Pretreatment covariate | The baseline law appears in the equations. |
| $`A`$ | Binary treatment | One for treatment and zero for control. |
| $`M`$ | Mediator | Joint mediator vector, with coordinate laws specified above. |
| $`Y`$ | Outcome | Outcome scale and conditional law appear in the equations. |
| $`\sigma`$ | Logistic inverse link | $`\sigma(u)=(1+e^{-u})^{-1}`$. |
| $`\mathrm{Bern}(p)`$ | Bernoulli draw | One with probability $`p`$ and zero otherwise. |
| $`s,p_1,p_2,p_3`$ | Baseline sum and mediator success probabilities | Exact formulas above. The fixed path scale in the probability functions is one. |
| $`a,x,j`$ | Treatment level, baseline state and mediator coordinate | a is 0 or 1, the baseline has eight states, and j runs from 1 to 3. |
| $`\epsilon_Y`$ | Outcome noise | Independent of the baseline, treatment and mediator draws. |

## Data-generating process and estimand

- **Estimand.** Natural indirect effect (NIE). The superpopulation mean difference on the outcome scale. Both outcomes set treatment to 1. All three mediator coordinates change jointly.

```math
\psi=\mathbb{E}\left[Y(1,M(1))-Y(1,M(0))\right].
```

- **Truth check.** Enumerate the eight baseline states. At each state take the treatment-minus-control difference of $`p_1+p_2-p_3`$ and average with the product Bernoulli weights. The reference is approximately −0.1195070171.

## Benchmark comparison

- **Output and comparator.** Return a point estimate and interval. Compare with a saturated mediator g-computation fit that conditions on the three baseline indicators and averages over the observed baseline distribution.
- **Scoring and replication.** The proposed comparison attempts 1,000 independently seeded tables per fixed scenario at each listed sample size (1,000 individuals). Use the same table for each method within a replicate. Report bias and RMSE among finite point estimates and the fraction of missing or invalid estimates over all attempts. For 95% intervals, report coverage and mean length among valid intervals along with the interval failure fraction.

## Materials and access

- **Public materials.** The article and any linked supplements are available from their hosts under their stated access terms.
- **Reproduction and protected materials.** Extract the simulation package and load the scenario parameters from `config.json`. Call `generate(parameters, n=128, seed=1729)` and `truth(parameters)` in the supplied code. The linked package is for repository review. Keep the configuration and reference value on the evaluation side. [Section 5 simulation archive](../../../../dgp-submissions/incoming/mediation-diaz-hejazi-2020-discrete-three-mediators-v1.zip), [Optional complete-data coefficient prior](../../../../dgp-submissions/incoming/mediation-standard-nie1-complete-data-v1.zip).

The linked complete-data package includes an optional coefficient prior. The package code carries an Apache-2.0 license. For each mechanism seed, draw the configuration once and reuse it for all rows. Independently draw the three baseline probabilities uniformly on $`(0.25,0.75)`$ and a treatment scale uniformly on $`(0.2,1)`$. Multiply the treatment input to each mediator probability by that common scale. Independently multiply the three mediator outcome slopes, the direct treatment outcome slope and the outcome SD by $`\mathrm{Unif}(0.5,1.5)`$ draws. The two null steps zero the treatment scale in the mediator logits or the full mediator outcome slope vector. The sign step reverses that vector. Then use a mutually exclusive mixture: zero the treatment-to-mediator path with probability 0.15, zero the mediator-to-outcome path with probability 0.15, or leave the path coefficients as drawn with probability 0.70. Within the 0.70 branch, invoke the sign step with probability one half. Use separate observation seeds to generate replicate tables at the fixed configuration. The numerical reference uses the displayed fixed configuration.
