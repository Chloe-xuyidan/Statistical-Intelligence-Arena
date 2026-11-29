# Cubic observational confounding under a sharp null

## Research question

- **Primary domain.** `ate`
- **Keywords.** Nonlinear confounding; Limited overlap; Sharp null
- **Question and intended use.** Can an observational estimator recover a zero population effect when a nonlinear common cause drives assignment and the outcome? This is a candidate for evaluation.
- **Behavior under test.** A standardized cubic transformation changes the propensity and outcome mean together. The case tests adjustment for nonlinear confounding and pointwise overlap that can deteriorate in the tails.

## Study design and data source

- **Motivation and references.** Pimentel, S. D., and Huang, Y. (2024). Covariate-adaptive randomization inference in matched designs. Journal of the Royal Statistical Society Series B: Statistical Methodology, 86(5), 1312–1338. DOI 10.1093/jrsssb/qkae033. The accepted manuscript specifies nonlinear assignment in §6.2, Eq. (9), PDF pp. 14–15. Use the independent tables before matching and the original Bernoulli treatment draws. The paper studies randomization tests after matching. This proposal scores the population effect on the complete table. [Covariate-adaptive randomization inference in matched designs](https://doi.org/10.1093/jrsssb/qkae033) · [Simulation equations](https://www.stat.berkeley.edu/~spi/manuscripts_web/covariate_adaptive_accepted.pdf#page=14)
- **Population and sampling.** The sampling unit is one person. Rows are independently generated in the selected five-feature, strong-signal source setting. The source simulation includes a table size of 100.

## DAG and identification

- **Variables and causal structure.** Only the first component of the observed baseline vector X affects assignment A and the continuous outcome Y. The two outcome arms coincide in this source scenario, so the structural assignment has no effect on Y.
- **DAG edges.** `X -> A, X -> Y`
- **Assumptions.** Assume consistency and no interference. Given X, the independent outcome disturbance is independent of assignment, and the finite log odds yield pointwise overlap. The strongest tails can have little overlap in finite samples.

```mermaid
flowchart LR
  X["X (baseline covariates)"]
  A["A (treatment assignment)"]
  Y["Y (continuous outcome)"]
  X --> A
  X --> Y
```

## Variables and data-generating process

- **Variables and observed input.** One person per row, with real columns `X1` through `X5`, binary treatment and real `Y`. The propensity and disturbances are internal. The treatment drawn as $A$ is exported as the column `T`.
- **Draw order and scenarios.** Draw five normals per row, apply the standardized cubic to the first, draw treatment, and independently draw the shared outcome disturbance. Each call generates one table from a local seeded random-number stream. The review run uses 100 rows.

### Structural equations

- **Structural parents.** `X -> A, X -> Y`

```math
\begin{aligned}
X_{ij}&\overset{\mathrm{iid}}{\sim}\mathcal{N}(0,1),
 & j&=1,\ldots,5,\\
h(x)&=\frac{x+4x^3}{\sqrt{265}},
 & g(u)&=\{1+\exp(-u)\}^{-1},\\
e(X_i)&=g\{\log(0.3/0.7)+0.6h(X_{i1})\},\\
A_i\mid X_i&\sim\mathrm{Bernoulli}\{e(X_i)\},
 & \epsilon_{Y,i}&\sim\mathcal{N}(0,4),\quad{} \epsilon_{Y,i}\perp (X_i,A_i),\\
Y_i&=h(X_{i1})+\epsilon_{Y,i},
 &Y_i(1)&=Y_i(0)=Y_i .
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $i,j,X_i,X_{ij}$ | Row, feature and baseline vector/components | Five independent standard normals per person. X1 is the active covariate. |
| $x,u,h,g$ | Function arguments, standardized cubic and logistic link | $h(x)=(x+4x^3)/\sqrt{265}$ and $g(u)=1/(1+\exp(-u))$. The normal moment gives $\mathrm{Var}(X_{i1}+4X_{i1}^3)=265$. |
| $e(X_i),A_i$ | Propensity and treatment | $e$ uses log odds intercept $\log(0.3/0.7)$ and the source strong-signal coefficient $0.6$. Map the Bernoulli draw to T. |
| $\epsilon_{Y,i}$ | Shared outcome disturbance | Normal with mean 0 and variance 4. Independent between rows and independent of covariates and assignment. |
| $Y_i,Y_i(0),Y_i(1)$ | Observed and potential outcomes | The same $h(X_{i1})+\epsilon_{Y,i}$ at either treatment value. Only Y is exported. |

## Data-generating process and estimand

- **Estimand.** Population average treatment effect (PATE), $E[Y_i(1)-Y_i(0)]$ prior to matching.
- **Truth check.** Evaluate both interventions with the same covariates and disturbance. Their pointwise difference equals zero. The verifier independently reconstructs the scalar treatment and outcome equations on a fixed draw and compares the paired contrast to the truth hook.

## Benchmark comparison

- **Output and comparator.** Each method returns an estimate and nominal 95% interval using the stated observed columns. Use a cross-fitted augmented inverse-probability weighted estimator with logistic propensity and arm-specific outcome regressions as a baseline. A flexible comparator can use the same observed features and add nonlinear terms.
- **Scoring and replication.** For the proposed evaluation, attempt 1,000 independently seeded replicate tables of the selected scenario, using common tables for every method. Score signed bias and RMSE against the declared target. For nominal 95% intervals, also report empirical coverage and mean length among valid runs. Report failed, nonfinite or invalid runs over all attempts separately, with the reasons for exclusions. Keep evaluation assignments and the scoring truth separate from estimator inputs.

## Materials and access

- **Public materials.** The source and its supplement are linked under Study design and data source. Their stated sharing terms apply. The implementation was written separately with AI assistance.
- **Reproduction and protected materials.** The matching review package `ate-pimentel-huang-2024-nonlinear-confounding-v1.zip` contains the full generator, configuration, schema, reference calculation, verification code and execution evidence. From the supplied student reference package, a reviewer can run `python collect.py check <extracted-case> --run --n 100` using the private check's seed and the dependencies in `requirements.txt`. The public coefficients below are source settings. Any protected evaluation fixtures, release seeds, calibration overrides and result tables belong in private review.
