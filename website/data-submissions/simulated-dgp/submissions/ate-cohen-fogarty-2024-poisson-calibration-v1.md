# Population mean effects with nonlinear Poisson arms in a completely randomized experiment

## Research question

- **Primary domain.** `ate`
- **Keywords.** Complete randomization; Poisson outcomes; Nonlinearity; Model misspecification; Unequal allocation
- **Question and intended use.** How stable are population mean-effect estimates when one arm follows a Poisson log link and the other has a different nonlinear mean? This is a candidate for evaluation.
- **Behavior under test.** The outcome model is correctly specified by a simple log-link fit in one arm. The asymmetric arm responses and the small control fraction expose misspecification in covariate adjustment without inducing observational confounding.

## Study design and data source

- **Motivation and references.** Cohen, P. L., and Fogarty, C. B. (2024). No-harm calibration for generalized Oaxaca–Blinder estimators. Biometrika, 111(1), 331–338. DOI 10.1093/biomet/asad036. The Poisson setup is in §6, manuscript PDF pp. 5–6, including Table 1. The paper studies repeated complete assignments within a fixed set of potential outcomes. This proposal draws a new population for each table and scores a population contrast. [No-harm calibration for generalized Oaxaca–Blinder estimators](https://doi.org/10.1093/biomet/asad036) · [Simulation equations](https://arxiv.org/pdf/2012.09246v3#page=5)
- **Population and sampling.** Each row is an individual sampled from a superpopulation. The source generates one scalar predictor per person and treats exactly 80 percent rounded up across the table. Source sample sizes include 200 and 500.

## DAG and identification

- **Variables and causal structure.** The scalar pretreatment covariate affects both potential outcome risks represented by Y. Assignment A is independent of those risks. The observed outcome depends on A.
- **DAG edges.** `X -> Y, A -> Y`
- **Assumptions.** Complete randomization selects a subset independently of the covariates and both potential outcomes. Each unit has positive assignment probability for both arms at the selected sample size. Assume consistency and no interference. The two conditional Poisson draws are independent given X.

```mermaid
flowchart LR
  X["X (baseline covariate)"]
  A["A (treatment assignment)"]
  Y["Y (observed count outcome)"]
  X --> Y
  A --> Y
```

## Variables and data-generating process

- **Variables and observed input.** One person per row. The estimator receives `X1` on the interval from −5 to 5, binary treatment and the nonnegative integer count `Y`. Potential outcomes and conditional rates are internal. The treatment drawn as $A$ is exported as the column `T`.
- **Draw order and scenarios.** Draw pretreatment covariates and both Poisson outcomes per subject. Then choose a treated subset uniformly and observe the selected arm. Each call generates one table from a local seeded random-number stream. The review run uses 200 rows. The generator uses the same uniform covariate law and Poisson rates across source sample sizes, with the treated count recalculated as the ceiling of 0.8 times the table size. The population ATE is common to these sizes.

### Structural equations

- **Structural parents.** `X -> Y, A -> Y`

```math
\begin{aligned}
X_i &\overset{\mathrm{iid}}{\sim} \mathrm{Uniform}(-5,5),\\
\lambda_0(x)&=72-0.45\exp(x), \qquad{} \lambda_1(x)=\exp(x),\\
Y_i(a)\mid X_i &\sim \mathrm{Poisson}\{\lambda_a(X_i)\},\qquad{} a\in\{0,1\},\\
k&=\lceil 0.8 n\rceil,\\
S&\sim \mathrm{Uniform}\bigl(\{s\subseteq\{1,\ldots,n\}:\#s=k\}\bigr),\\
A_i&=\mathbf{1}\{i\in S\},\qquad{} Y_i=Y_i(A_i).
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $i,n,a$ | Unit, table size and arm index | $i=1,\ldots,n$. The source uses $n=200,500,1000,10000$. Arm $1$ is treatment. |
| $X_i,x$ | Pretreatment scalar and realized value | $X_i\sim\mathrm{Uniform}(-5,5)$, reported as X1. |
| $\lambda_0,\lambda_1$ | Conditional Poisson rates | $\lambda_0(x)=72-0.45\exp(x)$ and $\lambda_1(x)=\exp(x)$. Both rates are positive on the source interval. |
| $Y_i(a)$ | Potential count under arm $a$ | Independent Poisson draws conditional on $X_i$. Independent across units. |
| $s,S,k$ | Possible and realized treated index sets and their size | $k=\lceil0.8n\rceil$. Sample $S$ uniformly among the subsets of size $k$ after the potential outcomes are drawn. |
| $A_i,Y_i$ | Observed assignment and count | $`A_i=\mathbf{1}\{i\in S\}`$ becomes T. $Y_i=Y_i(A_i)$ becomes Y. |

## Data-generating process and estimand

- **Estimand.** Population average treatment effect (PATE), $E[Y_i(1)-Y_i(0)]$ in counts per person under the uniform covariate law.
- **Truth check.** Integrate the conditional contrast $1.45\exp(x)-72$ under the uniform law. The exponential mean is $(\exp(5)-\exp(-5))/10$. Independently integrate both conditional means using Gauss–Legendre quadrature and check a seeded realization of both Poisson laws and the complete assignment.

## Benchmark comparison

- **Output and comparator.** Each method returns an estimate and nominal 95% interval using the stated observed columns. Use difference in observed arm means as the baseline. A regression-adjusted comparator can use arm-specific Poisson predictions with calibration as in the source. Account for the random sample of subjects when constructing population-target intervals.
- **Scoring and replication.** For the proposed evaluation, attempt 1,000 independently seeded replicate tables of the selected scenario, using common tables for every method. Score signed bias and RMSE against the declared target. For nominal 95% intervals, also report empirical coverage and mean length among valid runs. Report failed, nonfinite or invalid runs over all attempts separately, with the reasons for exclusions. Keep evaluation assignments and the scoring truth separate from estimator inputs.

## Materials and access

- **Public materials.** The source and its supplement are linked under Study design and data source. Their stated sharing terms apply. The implementation was written separately with AI assistance.
- **Reproduction and protected materials.** The matching review package `ate-cohen-fogarty-2024-poisson-calibration-v1.zip` contains the full generator, configuration, schema, reference calculation, verification code and execution evidence. From the supplied student reference package, a reviewer can run `python collect.py check <extracted-case> --run --n 200` using the private check's seed and the dependencies in `requirements.txt`. The public coefficients below are source settings. Any protected evaluation fixtures, release seeds, calibration overrides and result tables belong in private review.
