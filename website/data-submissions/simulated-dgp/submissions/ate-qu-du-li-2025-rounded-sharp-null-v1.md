# Rounded exponential sharp-null count outcomes under complete randomization

## Research question

- **Primary domain.** `ate`
- **Keywords.** Count outcomes; Sharp null; Complete randomization
- **Question and intended use.** Compare adjustment for nonlinear rounded counts at a known null effect. Candidate finite-population evaluation.
- **Behavior under test.** Outcome-model misspecification under a randomized count response.

## Study design and data source

Qu, Du and Li (2025), Randomization-based Z-estimation for evaluating average and individual treatment effects, Biometrika, DOI [10.1093/biomet/asaf002](https://doi.org/10.1093/biomet/asaf002). Actual reconstruction source: [arXiv2411.11737v1, 18Nov2024](https://arxiv.org/pdf/2411.11737), Appendix A7.2 Eq A14 PDFp27 and A7.1 PDFp24. Generation follows A14. Original simulations target log-mean contrasts; this proposal explicitly adapts the target to a difference-scale finite-population ATE. Both vanish under the sharp null. Final publication supplement equivalence has not been established.

## DAG and identification

- **DAG edges.** `X -> Y`
- **Assumptions.** Complete randomization independent of fixed potential outcomes, consistency and no interference. Treatment is isolated in this sharp-null graph. Rows have dependent labels because exactly half receive treatment.

## Variables and data-generating process

Methods receive X1,X2,A,Y per person. Internal disturbance and evaluator potential outcomes are excluded. Generate the population once using population_seed; hold it fixed and vary assignment_seed through assign(). Source N1000, source comparison repeats 10000 randomizations. The convenience generate() creates a new population only when requested.

### Structural equations

- **Structural parents.** `X -> Y`

```math
\begin{aligned}
X_{i1},X_{i2},\epsilon_i&\overset{\mathrm{ind}}\sim N(0,1),\quad i=1,\ldots,N,\quad N=1000,\\
R_i&=10+\exp(1+X_{i1}-0.5X_{i2})+3\epsilon_i,\\
Q_i&=\max\{0,\lfloor R_i+0.5\rfloor\},\quad Y_i(1)=Y_i(0)=Q_i,\\
S&\sim\mathrm{Uniform}\{s\subseteq\{1,\ldots,N\}:|s|=N/2\},\\
A_i&=\mathbf1\{i\in S\},\quad Y_i=Q_i.
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
|---|---|---|
| $i,N$ | Individual and fixed population size | Source N=1000; all population draws fixed before allocation. |
| $X_{i1},X_{i2},\epsilon_i$ | Two covariates and disturbance | Mutually independent standard normals, independent across people. Only X observed. |
| $R_i,Q_i$ | Raw and rounded response | Explicit equation above; nearest nonnegative integer. Half-integer ties have probability zero. |
| $S,A_i$ | Complete randomized subset and treatment | Uniform N/2 subset independent of population; no iid Bernoulli substitution. |
| $Y_i(a),Y_i$ | Potential and observed outcomes | Equal rounded value Q in both arms. |

## Data-generating process and estimand

- **Estimand.** ATE. $N^{-1}\sum_i\{Y_i(1)-Y_i(0)\}=0$ on the count difference scale, for the fixed generated population.
- **Truth check.** Identical rounded arm values imply every unit contrast is zero; independent verification reconstructs raw responses, rounding and random subset allocation without importing truth.py. Rounding/clipping preserve equality exactly.

## Benchmark comparison

Methods return an estimate and nominal95% interval from the same observed table. Baseline: unadjusted difference of means with complete-randomization variance. Proposed evaluation uses 10000 assignment replicates conditional on one fixed population; report bias, RMSE, coverage and mean interval length, counting failed attempts explicitly. This package performs local checks only and reports no completed CI benchmark.

## Materials and access

Newly authored Python implementation uses NumPy and links source documents; source PDF is not redistributed and source rights are not assumed. Review generator.py, population()/assign(), truth.py and independent_verify.py; run python independent_verify.py and python verify.py in the extracted package. Review seeds are developmental examples; protected evaluation seeds/tables remain with maintainers. No private observations or credentials are included.

