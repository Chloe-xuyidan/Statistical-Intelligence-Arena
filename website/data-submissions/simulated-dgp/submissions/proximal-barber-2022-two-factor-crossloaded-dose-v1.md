# Continuous dose effects with cross-loadings on two latent factors

## Research question

Can a linear outcome bridge recover the mean outcome difference between doses 1 and 0 when two unobserved factors affect both dose and outcome and each proxy measures both factors?

## Study design and data source

- **Motivation and references.** The linear latent-factor framework follows Section 1, equation (1.1), of [Barber et al. (2022)](https://doi.org/10.1214/22-AOS2221). The treatment and outcome proxy roles follow Section 2.1 of [Cui et al. (2024)](https://doi.org/10.1080/01621459.2023.2191817). The graph, the two loading matrices and the numerical coefficients were chosen for this benchmark.
- **Population and sampling.** Draw independent individuals at sample sizes 500 and 2,000, with 500 independent replicates per sample size.

## DAG and identification

- **DAG edges.** `U1 -> Z1, U1 -> Z2, U1 -> W1, U1 -> W2, U2 -> Z1, U2 -> Z2, U2 -> W1, U2 -> W2, U1 -> A, U2 -> A, U1 -> Y, U2 -> Y, Z1 -> A, Z2 -> A, X -> A, X -> Y, A -> Y`
- **Assumptions.** Individuals are independent, as are the structural disturbances. Assume consistency, no interference and positive treatment density near both intervention doses. Conditional on U and X, W is independent of (Z, A), and the potential outcome Y(a) is also independent of (Z, A). Both proxy loading matrices are invertible. The cross-moment matrix linking (X, A, Z1, Z2) to (X, A, W1, W2) is nonsingular. This is a rank condition for the specified linear bridge.

## Variables and data-generating process

The observed columns are `X, Z1, Z2, W1, W2, A, Y`. Use seed `20761128 + 10000k + r`, where k indexes sample size starting at zero and r ranges from 0 to 499. For verification, the observed table uses 128 rows and seed 20261128. The intervention check uses seed 930005 and 300,000 draws.

### Structural equations

- **Structural parents.** `U1 -> Z1, U1 -> Z2, U1 -> W1, U1 -> W2, U2 -> Z1, U2 -> Z2, U2 -> W1, U2 -> W2, U1 -> A, U2 -> A, U1 -> Y, U2 -> Y, Z1 -> A, Z2 -> A, X -> A, X -> Y, A -> Y`

Draw X, U₁, U₂ and all six disturbances independently from the standard normal distribution.

| Variable | Structural equation |
| --- | --- |
| Treatment proxy Z₁ | Z₁ = U₁ + 0.40 U₂ + 0.60 ε<sub>Z1</sub> |
| Treatment proxy Z₂ | Z₂ = 0.35 U₁ + U₂ + 0.60 ε<sub>Z2</sub> |
| Outcome proxy W₁ | W₁ = 0.90 U₁ − 0.35 U₂ + 0.70 ε<sub>W1</sub> |
| Outcome proxy W₂ | W₂ = 0.50 U₁ + 0.85 U₂ + 0.70 ε<sub>W2</sub> |
| Continuous dose A | A = 0.75 Z₁ − 0.45 Z₂ + 0.70 U₁ + 0.55 U₂ + 0.35 X + 0.80 ε<sub>A</sub> |
| Outcome Y | Y = 1.25 A + 0.90 U₁ − 0.50 U₂ + 0.50 X + ε<sub>Y</sub> |

<details>
<summary>Matrix notation</summary>

```math
Z=\begin{pmatrix}1&.4\\.35&1\end{pmatrix} U+.6\epsilon_Z,\qquad
W=\begin{pmatrix}.9&-.35\\.5&.85\end{pmatrix}U+.7\epsilon_W.
```

```math
A=.75Z_1-.45Z_2+.7U_1+.55U_2+.35X+.8\epsilon_A,
```

```math
Y=1.25A+.9U_1-.5U_2+.5X+\epsilon_Y.
```

</details>

| Symbol | Type | Definition |
| --- | --- | --- |
| `X` | Observed | Continuous baseline covariate |
| `Z1`, `Z2` | Observed | Two treatment proxies |
| `W1`, `W2` | Observed | Two outcome proxies |
| `A` | Observed | Continuous dose |
| `Y` | Observed | Continuous outcome |
| `U1`, `U2` | Latent | Two unobserved common causes of treatment and outcome |
| `U`, `Z`, `W` | Notation | Column vectors formed from the corresponding pairs in index order |
| `epsilon` | Notation | Scalar disturbances for A and Y and two-component disturbance vectors for Z and W |
| `a` | Notation | Fixed intervention dose, either 0 or 1 |
| `n`, `r`, `seed` | Simulation | Sample size, replicate index within a sample size, and random seed |

## Data-generating process and estimand

Set the continuous dose to 1 and to 0 in separate interventions and take the difference in population mean outcomes. Under a fixed dose a, averaging over the natural distribution of the latent factors gives a mean outcome of 1.25a. The reference contrast is **1.25**. The linear bridge provides an independent check using the observable covariances of (X, A, Z1, Z2) and (X, A, W1, W2). Retain the continuous observed dose when fitting the estimators.

## Benchmark comparison

Compare a proximal linear moment estimator using both proxy pairs with ordinary regression of Y on A and X. The treatment proxies are associated with the latent causes of Y, so using Z alone as a conventional instrument would violate instrument independence.

Evaluate the methods on the same simulated tables. Report bias, RMSE and failure rate by sample size and give each sample size equal weight in the summary. For 95% intervals, also report coverage, mean length and the number of valid intervals.

## Materials and access

- **Public materials.** [Barber et al. (2022)](https://doi.org/10.1214/22-AOS2221) and [Cui et al. (2024)](https://doi.org/10.1080/01621459.2023.2191817). An [open manuscript](https://arxiv.org/abs/2201.04457) is available for the latent-factor reference.
- **Reproducibility materials.** The review package contains the generator and verification records under `contributions/proximal-barber-2022-two-factor-crossloaded-dose-v1/`.
