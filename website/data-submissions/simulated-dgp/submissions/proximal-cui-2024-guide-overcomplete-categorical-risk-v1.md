# Binary risk difference with overcomplete categorical proxies

## Research question

Each observed proxy has four categories, while the latent confounder has three. The observed outcome bridge has multiple solutions. Do all valid solutions yield the same population risk difference?

## Study design and data source

- **Motivation and references.** This finite-category example applies the proxy identification assumptions in Section 2.1 and Theorem 2.1 of [Cui et al., *Semiparametric Proximal Causal Inference*](https://doi.org/10.1080/01621459.2023.2191817). The category probabilities, treatment assignment and binary outcome model were chosen for this benchmark. The [existing Gaussian Cui proposal](https://github.com/Statsinference/Statistical-Intelligence-Arena/blob/271c38e1b473b38ae82790b4b17f092d57965939/website/data-submissions/simulated-dgp/submissions/proximal-cui-2024-linear-v1.md) implements the paper's Section 5.1 simulation with continuous Gaussian proxies and a continuous outcome.
- **Population and sampling.** Generate independent individuals at sample sizes 500 and 2,000, with 500 independent replicates at each sample size.

## DAG and identification

- **DAG edges.** `U -> Z, U -> W, U -> A, U -> Y, X -> A, X -> Y, Z -> A, A -> Y`
- **Assumptions.** Assume independent individuals and independent structural disturbances, consistency, no interference and positive probability of both treatments in each covariate and latent stratum. Given U and X, W is independent of (A, Z). Given A, U and X, Y is independent of Z. The latent proxy kernels have rank three in all four (A, X) strata. Each observed 4 × 4 bridge matrix also has rank three. Adding a null-space component to a valid bridge solution leaves the marginal risk difference unchanged.

## Variables and data-generating process

The observed columns are `X, Z, W, A, Y`. Use seed `20561128 + 10000k + r`, where k indexes sample size starting at zero and r ranges from 0 to 499. For verification, the observed table uses 128 individuals and seed 20261128. The intervention simulation uses seed 930003 and 300,000 draws.

### Structural equations

- **Structural parents.** `U -> Z, U -> W, U -> A, U -> Y, X -> A, X -> Y, Z -> A, A -> Y`

Draw individuals independently. Within each individual, draw X and U independently. X is Bernoulli with probability 0.5. U takes values 0, 1 and 2 with probabilities 0.30, 0.45 and 0.25. Given U, draw Z and W independently using the row for that value of U in each table.

**Treatment proxy Z.** Each entry is the probability of the column category given U.

| U | Z = 0 | Z = 1 | Z = 2 | Z = 3 |
| --- | --- | --- | --- | --- |
| 0 | 0.56 | 0.24 | 0.12 | 0.08 |
| 1 | 0.12 | 0.52 | 0.24 | 0.12 |
| 2 | 0.10 | 0.17 | 0.23 | 0.50 |

**Outcome proxy W.** Each entry is the probability of the column category given U.

| U | W = 0 | W = 1 | W = 2 | W = 3 |
| --- | --- | --- | --- | --- |
| 0 | 0.50 | 0.28 | 0.13 | 0.09 |
| 1 | 0.14 | 0.49 | 0.16 | 0.21 |
| 2 | 0.12 | 0.17 | 0.27 | 0.44 |

Draw treatment and outcome in sequence using independent uniform random numbers for the two Bernoulli draws. The conditional log odds are given below. The outcome offset γ<sub>u</sub> is −1 for u = 0, 0.25 for u = 1 and 1 for u = 2.

| Draw | Conditional log odds |
| --- | --- |
| A = 1 given X = x, U = u, Z = z | −0.5 + 0.65x + 0.6u + 0.25z |
| Y = 1 given A = a, X = x, U = u | −1.4 + γ<sub>u</sub> + 0.6x + a(0.35 + 0.6x + 0.3u) |

<details>
<summary>Matrix and logit notation</summary>

```math
P_{Z\mid U}=\begin{pmatrix}.56&.24&.12&.08\\.12&.52&.24&.12\\.10&.17&.23&.50\end{pmatrix},\qquad
P_{W\mid U}=\begin{pmatrix}.50&.28&.13&.09\\.14&.49&.16&.21\\.12&.17&.27&.44\end{pmatrix}.
```

```math
\mathrm{logit} P(A=1\mid x,u,z)=-.5+.65x+.6u+.25z,
```

```math
\mathrm{logit} P(Y=1\mid a,x,u)=-1.4+\gamma_u+.6x+a(.35+.6x+.3u),\quad \gamma=(-1,.25,1).
```

</details>

| Symbol | Type | Definition |
| --- | --- | --- |
| X | Observed | Binary baseline covariate |
| Z | Observed | Four-category treatment proxy |
| W | Observed | Four-category outcome proxy |
| A | Observed | Binary treatment |
| Y | Observed | Binary outcome |
| U | Latent | Three-category confounder |
| `P_Z_given_U`, `P_W_given_U` | Notation | Conditional probability matrices with U indexing rows and proxy values 0 through 3 indexing columns |
| γ | Notation | Vector of outcome logit offsets indexed by U |
| a, x, u, z | Notation | Values of A, X, U and Z |
| logit | Notation | Natural logarithm of the odds |
| n, r, seed | Simulation | Sample size, replicate index within that sample size, and random seed |

## Data-generating process and estimand

The target is the population average risk difference, E[Y(1) − Y(0)]. Compute the two intervention risks by averaging the outcome probabilities over the natural distribution of X and U. The reference risk difference is **0.193996342092**.

An independent calculation enumerates E[Y given Z, A, X] and the conditional distribution of W given Z, A and X. In each (A, X) stratum, solve the bridge equation using a pseudoinverse. Average each treatment-specific bridge over the natural joint distribution of W and X and take the difference. The intervention simulation draws independent Bernoulli outcomes under the two treatment settings.

## Benchmark comparison

Compare the crude risk difference, the risk difference standardized for X, and a proximal estimator using a rank-three truncated or regularized bridge. Multiple valid bridge solutions are expected and do not count as estimation failures.

Use the same simulated tables for all methods. Report bias, RMSE and failure rate by sample size, then give each sample size equal weight in the summary. For 95% intervals, also report coverage, mean length and the number of valid intervals.

## Materials and access

- **Public materials.** [Cui et al., *Semiparametric Proximal Causal Inference*](https://doi.org/10.1080/01621459.2023.2191817). See also the [open manuscript](https://arxiv.org/abs/2011.08411).
- **Reproducibility materials.** The generator and verification records are in `contributions/proximal-cui-2024-guide-overcomplete-categorical-risk-v1/` in the review package.
