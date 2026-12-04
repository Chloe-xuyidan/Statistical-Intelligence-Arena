# Binary Outcome Universal DiD under Odds-Ratio Equi-Confounding

## Research question

- **Primary domain.** `did`
- **Keywords.** Binary outcome; Odds-ratio equi-confounding; Parallel trends violation
- **Question and intended use.** This is a source-grounded simulation candidate for comparing DiD estimators of the post-period average treatment effect on the treated (ATT) with a binary outcome. The mechanism comes from Park and Tchetgen Tchetgen's binary-outcome simulation.
- **Behavior under test.** The mechanism tests whether an estimator can recover the ATT under odds-ratio equi-confounding (OREC) when ordinary conditional parallel trends (PT) is violated. This distinction matters because the OREC-based Universal DiD estimator and a PT-based DiD estimator rely on different identifying conditions.

## Study design and data source

- **Motivation and references.** The design follows Supplement A.13.1 of [Park and Tchetgen Tchetgen, “A Nonparametric Framework for Universal Difference-in-Differences”](https://arxiv.org/abs/2212.13641v6), arXiv version 6 (posted 28 March 2026), PDF page 53. The paper is in press in JRSS-B in 2026. The [public author replication code at a pinned commit](https://github.com/qkrcks0218/UDID/blob/c3ff808e0c61d85fe6acf4f512ff6f5bfed3b27e/ReplicationFile/Simulation/0.Functions_Discrete.R) and its [simulation driver](https://github.com/qkrcks0218/UDID/blob/c3ff808e0c61d85fe6acf4f512ff6f5bfed3b27e/ReplicationFile/Simulation/1.Sim.R) confirm the conditional Bernoulli probabilities and draw order. This proposal reproduces the binary DGP and uses an independently written generator. It gives methods only the observed two-period table; potential outcomes remain internal.
- **Population and sampling.** The sampling unit is an individual observed at pre and post periods, with fixed treatment status between the periods. Individuals are iid. Each generated row is one individual, not one person-period record. The source studies sample sizes 500, 1,000, 2,000, and 4,000, with 1,000 replications at each size. There are no clusters, staggered cohorts, or cross-individual dependence.

## DAG and identification

- **Variables and causal structure.** `X1` and `X2` are observed pre-treatment covariates; `A` is the binary treatment indicator; `Y0` and `Y1` are the observed binary outcomes before and after treatment. The article specifies conditional potential-outcome distributions indexed by `A` and says conditional ignorability given `X` is violated, but it does not give a structural equation or distribution for a latent confounder. The graph below therefore records the source's observed-variable dependency factorization. In particular, `A -> Y0` denotes the source's selection association in the joint law and is not a causal effect on a prior outcome. No unreported latent-variable equation is added.
- **DAG edges.** `X1 -> A, X2 -> A, X1 -> Y0, X2 -> Y0, A -> Y0, X1 -> Y1, X2 -> Y1, A -> Y1`
- **Assumptions.** Consistency maps the observed post-period outcome to the potential outcome at the assigned treatment. No anticipation gives `Y0(1)=Y0(0)`, and there is no interference. The logistic assignment probability is strictly between zero and one for every finite covariate value. Conditional ignorability given `X` is deliberately violated. The source's OREC condition holds across periods, while ordinary conditional PT is deliberately violated.

```mermaid
flowchart LR
    X1["X1 (baseline covariate)"] --> A["A (treatment group)"]
    X2["X2 (baseline covariate)"] --> A
    X1 --> Y0["Y0 (pre-period binary outcome)"]
    X2 --> Y0
    A --> Y0
    X1 --> Y1["Y1 (post-period binary outcome)"]
    X2 --> Y1
    A --> Y1
```

## Variables and data-generating process

- **Variables and observed input.** The observed input is one wide row per individual with `X1`, `X2`, `A`, `Y0`, and `Y1`. The covariates are real-valued; treatment and both outcomes are binary. `Y0(0)`, `Y1(0)`, and `Y1(1)` are generated internally. Methods do not receive these counterfactual outcomes, the ATT, or oracle nuisance functions.
- **Draw order and scenarios.** For each individual, draw `X1` and `X2` independently from the standard normal distribution, draw `A` conditional on those covariates, then draw the three potential outcomes independently conditional on `(A,X1,X2)` using the source Bernoulli laws. Set `Y0=Y0(0)` and `Y1=A*Y1(1)+(1-A)*Y1(0)`. The proposal contains one fixed scenario; it does not add parameter variants. The generator uses a caller-supplied seed and a local NumPy PCG64 random-number generator.

### Structural equations

- **Structural parents.** `X1 -> A, X2 -> A, X1 -> Y0, X2 -> Y0, A -> Y0, X1 -> Y1, X2 -> Y1, A -> Y1`

The arrows describe the observed-variable dependence factorization specified by the source. The `A -> Y0` edge is a selection association in a conditional distribution, not a causal effect on the pre-period outcome. The equations below write the full source conditional sampling law, including the internal counterfactuals.

```math
X_1,X_2\stackrel{ind}{\sim}N(0,1),\qquad A\mid X_1,X_2\sim\mathrm{Bernoulli}\{\mathrm{expit}[0.1(X_1+X_2)]\}.
```

```math
c(X)=1-0.2X_1-0.2X_2,\qquad \mathrm{expit}(z)=\frac{1}{1+e^{-z}}.
```

```math
Y_0(0)\mid A,X\sim\mathrm{Bernoulli}\{\mathrm{expit}[-0.5+c(X)A+0.1X_1+0.1X_2]\},\qquad Y_0(1)=Y_0(0).
```

```math
Y_1(a)\mid A,X\sim\mathrm{Bernoulli}\{\mathrm{expit}[0.5+c(X)A+0.1X_1+0.1X_2]\},\quad a\in\{0,1\}.
```

```math
Y_0=Y_0(0),\qquad Y_1=AY_1(1)+(1-A)Y_1(0).
```

The source replication code samples the three potential outcomes independently conditional on `(A,X)`. The table below defines every variable, function, and fixed parameter used above.

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| `X1`, `X2` | Observed baseline covariates | Independent standard normal draws for each individual. |
| `A` | Treatment group | Bernoulli with probability `expit(0.1*(X1+X2))`. |
| `c(X)` | Treatment-group log-odds shift | `1-0.2*X1-0.2*X2`; coefficients are from Supplement A.13.1. |
| `Y0(a)` | Pre-period potential outcome | `Y0(0)` has logit `-0.5+c(X)*A+0.1*X1+0.1*X2`; `Y0(1)=Y0(0)`. |
| `Y1(a)` | Post-period potential outcome | For either `a`, Bernoulli with logit `0.5+c(X)*A+0.1*X1+0.1*X2`; conditional draws are independent as in the replication code. |
| `Y0`, `Y1` | Observed outcomes | `Y0=Y0(0)` and `Y1=A*Y1(1)+(1-A)*Y1(0)`. |
| `expit(z)` | Logistic inverse link | `1/(1+exp(-z))`. |
| Coefficients | Fixed equation parameters | Assignment slope `0.1`; baseline outcome slopes `0.1`; covariate interaction coefficients `-0.2`; pre intercept `-0.5`; post intercept `0.5`. |

## Data-generating process and estimand

- **Estimand.** ATT. The target is the post-period binary-outcome risk difference among treated individuals, `E[Y1(1)-Y1(0) | A=1]`. The treatment contrast is `1` versus `0`, and the scale is a probability difference.
- **Truth check.** For every `(A,X)`, the source equations give the same Bernoulli probability for `Y1(1)` and `Y1(0)`. Thus the conditional mean contrast, and hence ATT, is exactly zero. The local verification independently checks this equality and computes the treated-covariate weighted contrast by 40-by-40 Gauss-Hermite quadrature. It also verifies the common OREC log-odds function and gives a point where the conditional PT trend gap is nonzero. This zero ATT does not imply zero individual treatment effects because the source samples the two potential outcomes separately.

## Benchmark comparison

- **Output and comparator.** On each shared observed table, methods return an ATT point estimate and, when available, a nominal 95% confidence interval. The proposed comparison is the Universal DiD estimator under OREC, a conventional PT-based DiD estimator, and the oracle efficient estimator as an analysis reference only. The oracle is not an input available to the methods.
- **Scoring and replication.** Follow the source grid of 500, 1,000, 2,000, and 4,000 individuals, with 1,000 attempted replicate tables per size, using the same tables for every method. Report bias and RMSE for point estimates, empirical 95% interval coverage and mean interval length for interval methods, and computation time if that comparison is retained. Report failed and missing fits for each method and sample size; do not silently drop them. No estimator comparison or Monte Carlo benchmark run is claimed as completed by this proposal.

## Materials and access

- **Public materials.** The paper is publicly available as [arXiv version 6](https://arxiv.org/abs/2212.13641v6). The [author's discrete-outcome functions](https://github.com/qkrcks0218/UDID/blob/c3ff808e0c61d85fe6acf4f512ff6f5bfed3b27e/ReplicationFile/Simulation/0.Functions_Discrete.R) and [simulation driver](https://github.com/qkrcks0218/UDID/blob/c3ff808e0c61d85fe6acf4f512ff6f5bfed3b27e/ReplicationFile/Simulation/1.Sim.R) are linked at a fixed commit. The arXiv record lists CC BY-NC-ND 4.0. This contribution independently implements the equations and does not redistribute the paper PDF or author code.
- **Reproduction and protected materials.** A reviewer can reproduce the local CPU smoke check from the student-package root with `python3 collect.py check DGP/D2/did-park-2026-universal-binary-v1 --run --n 128 --seed 1729`. The complete mechanism files and smoke-check evidence are in the corresponding local contribution ZIP. No protected parameters, seeds, data, or generated test tables are used. The smoke check is not the paper's 1,000-replicate estimator simulation or a scientific acceptance decision.
