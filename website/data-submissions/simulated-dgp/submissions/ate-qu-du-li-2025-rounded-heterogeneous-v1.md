# Heterogeneous rounded exponential count outcomes under complete randomization

## Research question

- **Primary domain.** `ate`
- **Keywords.** Count outcomes; Nonlinearity; Effect heterogeneity
- **Question and intended use.** Evaluate nonlinear adjustment for unequal count outcome surfaces in a randomized experiment.
- **Behavior under test.** Outcome-model misspecification with heterogeneous effects and rounded responses.

## Study design and data source

Qu, Du and Li (2025), Randomization-based Z-estimation for evaluating average and individual treatment effects, Biometrika, [DOI10.1093/biomet/asaf002](https://doi.org/10.1093/biomet/asaf002). Actual reconstruction source [arxiv2411.11737v1,18Nov2024](https://arxiv.org/pdf/2411.11737), AppendixA7.1 EqA13 PDFp24. Source evaluates log arm-mean contrasts. This contribution explicitly adapts the target to a difference-scale finite-population ATE, preserving generation. Final published supplement equivalence remains unverified.

## DAG and identification

- **DAG edges.** `X -> Y, A -> Y`
- **Assumptions.** Consistency, no interference and complete randomization independent of fixed covariates/potentials identify the finite target. Exactly half treated induces dependent labels; no iid treatment assumption.

## Variables and data-generating process

One person per row; methods receive X1,X2,A,Y. Evaluator population() stores X and both arms; assign() exposes only selected response. Draw population once using population_seed, then vary assignment_seed. Primary source N1000 with10000 conditional allocation replicates; convenience generate() combines the calls. Do not resample population while claiming conditional randomization evaluation.

### Structural equations

- **Structural parents.** `X -> Y, A -> Y`

```math
\begin{aligned}
X_{i1},X_{i2},\epsilon_{i0},\epsilon_{i1}&\overset{\mathrm{ind}}\sim N(0,1),\quad i=1,\ldots,N,\quad N=1000,\\
R_i(0)&=6+\exp(1+X_{i1}+X_{i2})+3\epsilon_{i0},\\
R_i(1)&=11+\exp(3-X_{i1}^2-X_{i2})+3\epsilon_{i1},\\
Y_i(a)&=\max\{0,\lfloor R_i(a)+0.5\rfloor\},\quad a\in\{0,1\},\\
S&\sim\mathrm{Uniform}\{s\subseteq\{1,\ldots,N\}:|s|=N/2\},\\
A_i&=\mathbf1\{i\in S\},\quad Y_i=A_iY_i(1)+(1-A_i)Y_i(0).
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
|---|---|---|
| $i,N$ | Individual and fixed population size | N1000; generate once and hold covariates and both arms fixed across allocation replicates. |
| $X_{i1},X_{i2},\epsilon_{i0},\epsilon_{i1}$ | Baselines and arm disturbances | Mutually independent standard normals, independent across people; only X observed. |
| $a,R_i(a),Y_i(a)$ | Arm index, raw and count potential response | a0 or1; nearest nonnegative integer of raw equation above. Ties probability0. |
| $S,A_i$ | Random subset and treatment | Uniform half-sized subset, independent of fixed population. |
| $Y_i$ | Observed response | Select assigned arm only; never expose both potentials. |

## Data-generating process and estimand

- **Estimand.** ATE. $N^{-1}\sum_i[Y_i(1)-Y_i(0)]$ on the count difference scale for the frozen population. It varies with population seed; developmental seed1729 gives exact16687/1000=16.687.
- **Truth check.** Independently reconstruct scalar arm equations, rounding and integer arm sums without importing truth.py. Exact finite sum is the reference; neither log-mean effect nor unrounded superpopulation expectation replaces it.

## Benchmark comparison

Return point estimate and nominal95% interval using common observed inputs. Baseline unadjusted difference of means with complete-randomization variance. Proposed10000 conditional allocations of one fixed population assess bias, RMSE, coverage, interval length and failed attempts; current package reports local checks only. Record failures with denominator10000 and reasons; do not report completed CIbenchmark here.

## Materials and access

Newly authored NumPy implementation and linked source documents; source PDF not redistributed, original source rights not presumed. Run python independent_verify.py and python verify.py. Independent scalar reconstruction, fixed-population and observed-arm checks have real logs. Development seeds are illustrative; protect official evaluation seeds and fixtures through agreed private review. No private data included.

