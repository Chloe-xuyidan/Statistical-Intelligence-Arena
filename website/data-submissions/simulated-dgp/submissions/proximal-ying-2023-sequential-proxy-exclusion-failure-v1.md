# Two-visit treatment effects under violations of proxy exclusion

## Research question

How sensitive are longitudinal proximal estimators when both exposure proxies directly affect the terminal outcome and the outcome proxies? Evaluate the methods against half the mean outcome difference between treatment at both visits and treatment at neither visit.

## Study design and data source

- **Motivation and references.** Use the moderate-violation parameter setting in Appendix F.3, Table 5. See [Ying et al. (2023), *JRSS Series B*](https://doi.org/10.1093/jrsssb/qkad020) and the [open manuscript, Appendix F.3, Table 5](https://arxiv.org/pdf/2109.07030#page=56).
- **Population and sampling.** Generate 1,000 independent replicates of 4,000 individuals each. Each individual contributes two treatment visits and a terminal outcome.

The [catalog proposal based on Appendix F.1](https://github.com/Statsinference/Statistical-Intelligence-Arena/blob/0476d55eca834d17d7db97e5a520a5f692c27cb1/website/data-submissions/simulated-dgp/submissions/proximal-ying-2023-longitudinal-v1.md) uses treatments as parents of exposure proxies and excludes direct exposure-proxy effects from the terminal outcome. In this Appendix F.3 design, both exposure proxies directly affect Y with coefficient −0.05. Z₀ also affects W₀ and W₁, Z₁ affects W₁, and the W history enters treatment assignment.

## DAG and identification

- **DAG edges.** `X0 -> Z0, U0 -> Z0, X0 -> W0, U0 -> W0, Z0 -> W0, X0 -> A0, U0 -> A0, W0 -> A0, X0 -> X1, A0 -> X1, U0 -> U1, A0 -> U1, X0 -> Z1, X1 -> Z1, U0 -> Z1, U1 -> Z1, X0 -> W1, X1 -> W1, U0 -> W1, U1 -> W1, Z0 -> W1, Z1 -> W1, A0 -> A1, X0 -> A1, X1 -> A1, U0 -> A1, U1 -> A1, W0 -> A1, W1 -> A1, A0 -> Y, A1 -> Y, X0 -> Y, X1 -> Y, U0 -> Y, U1 -> Y, Z0 -> Y, Z1 -> Y`
- **Assumptions.** Sample independent individuals with no interference and generate each variable in the temporal order below. The logistic assignment probabilities lie strictly between 0 and 1. Direct effects from Z to W and Y, together with the use of W in treatment assignment, violate the sequential proxy restrictions. The benchmark measures how proximal estimators behave under that violation. The intervention reference is computed from the specified generating equations.

## Variables and data-generating process

Export `X0, Z0, W0, A0, X1, Z1, W1, A1, Y`. Use evaluation seed `21261128 + 10000k + r`, with k = 0 for the single sample size and r from 0 through 999. For verification generate 128 observed rows with seed 20261128. Use a separate stream with seed 930010 for 300,000 intervention contrasts.

### Structural equations

- **Structural parents.** `X0 -> Z0, U0 -> Z0, X0 -> W0, U0 -> W0, Z0 -> W0, X0 -> A0, U0 -> A0, W0 -> A0, X0 -> X1, A0 -> X1, U0 -> U1, A0 -> U1, X0 -> Z1, X1 -> Z1, U0 -> Z1, U1 -> Z1, X0 -> W1, X1 -> W1, U0 -> W1, U1 -> W1, Z0 -> W1, Z1 -> W1, A0 -> A1, X0 -> A1, X1 -> A1, U0 -> A1, U1 -> A1, W0 -> A1, W1 -> A1, A0 -> Y, A1 -> Y, X0 -> Y, X1 -> Y, U0 -> Y, U1 -> Y, Z0 -> Y, Z1 -> Y`

Each continuous variable has its own independent Gaussian disturbance, with mean 0 and standard deviation 0.5. Draw each binary treatment using a fresh independent uniform random number and the conditional probability in its row. Write expit(t) = 1 / (1 + exp(−t)).

| Baseline variable | Equation or treatment probability |
| --- | --- |
| Observed covariate | X₀ = −0.35 + ε<sub>X0</sub> |
| Latent confounder | U₀ = 0.35 + ε<sub>U0</sub> |
| Exposure proxy | Z₀ = 0.2 + 0.5X₀ + 0.75U₀ + ε<sub>Z0</sub> |
| Outcome proxy | W₀ = 0.2 + 0.5X₀ − 0.75U₀ − 0.07Z₀ + ε<sub>W0</sub> |
| First treatment | P(A₀ = 1 given its parents) = expit(−0.5 + 0.2X₀ + 0.25U₀ + 0.1W₀) |

At the second visit, first generate X₁ and U₁. Then form C<sub>X</sub> = X₀ + X₁ and C<sub>U</sub> = U₀ + U₁.

| Follow-up variable | Equation or treatment probability |
| --- | --- |
| Observed covariate | X₁ = 0.2 + 0.7A₀ + 0.7X₀ + ε<sub>X1</sub> |
| Latent confounder | U₁ = 0.2 + 0.7A₀ + 0.7U₀ + ε<sub>U1</sub> |
| Exposure proxy | Z₁ = 0.2 + 0.5C<sub>X</sub> − 0.75C<sub>U</sub> + ε<sub>Z1</sub> |
| Outcome proxy | W₁ = 0.35 + 0.2C<sub>X</sub> − 0.7C<sub>U</sub> − 0.07Z₀ − 0.07Z₁ + ε<sub>W1</sub> |
| Second treatment | P(A₁ = 1 given its parents) = expit(−0.5 + 0.5A₀ + 0.15C<sub>X</sub> + 0.25C<sub>U</sub> − 0.1W₀ + 0.1W₁) |
| Terminal outcome | Y = −1.3 + A₁ + 1.14A₀ + 0.5X₁ − 0.7U₁ + 0.2X₀ − 0.7U₀ − 0.05Z₀ − 0.05Z₁ + e<sub>Y</sub> |

<details>
<summary>Display equations</summary>

```math
X_0=-.35+\epsilon_{X0},\quad U_0=.35+\epsilon_{U0},\quad Z_0=.2+.5X_0+.75U_0+\epsilon_{Z0},\quad W_0=.2+.5X_0-.75U_0-.07Z_0+\epsilon_{W0}.
```

```math
A_0\mid\mathrm{pa}(A_0)\sim\mathrm{Bern}(\mathrm{expit}(-(.5-.2X_0-.25U_0-.1W_0))).
```

```math
X_1=.2+.7A_0+.7X_0+\epsilon_{X1},\quad U_1=.2+.7A_0+.7U_0+\epsilon_{U1},\quad Z_1=.2+.5C_X-.75C_U+\epsilon_{Z1}.
```

```math
W_1=.35+.2C_X-.7C_U-.07Z_0-.07Z_1+\epsilon_{W1},\quad A_1\mid\mathrm{pa}(A_1)\sim\mathrm{Bern}(\mathrm{expit}(-(.5-.5A_0-.15C_X-.25C_U+.1W_0-.1W_1))).
```

```math
Y=-1.3+A_1+1.14A_0+.5X_1-.7U_1+.2X_0-.7U_0-.05Z_0-.05Z_1+e_Y.
```

</details>

| Symbol | Type | Definition |
| --- | --- | --- |
| X₀, X₁ | Observed | Covariate at each visit |
| Z₀, Z₁ | Observed | Exposure proxies with direct effects on the outcome and the outcome-proxy process |
| W₀, W₁ | Observed | Outcome proxies that enter treatment assignment |
| A₀, A₁ | Observed | Binary treatments at the first and second visits |
| Y | Observed | Continuous terminal outcome |
| U₀, U₁ | Latent | Unobserved confounder at each visit |
| C<sub>X</sub>, C<sub>U</sub> | Notation | Sums of the observed and latent covariate histories, respectively |
| pa, expit | Notation | Parents in the graph and inverse-logit function, respectively |
| a₀, a₁ | Intervention | Binary treatment values set by the joint regimen |
| n, r, seed | Simulation | Sample size, replicate index and random seed |

## Data-generating process and estimand

The target is **(E[Y(1, 1)] − E[Y(0, 0)]) / 2**. Set both treatments to 1 or both to 0 and allow subsequent variables to follow their structural equations. The two visits have different marginal effects.

Changing the first treatment from 0 to 1 raises the mean of both X₁ and U₁ by 0.7. The resulting change in mean Z₁ is 0.5 × 0.7 − 0.75 × 0.7 = −0.175. Z₀ is measured before treatment. The first treatment therefore contributes 1.14 + 0.5 × 0.7 − 0.7 × 0.7 − 0.05 × (−0.175) = 1.00875 to the regimen contrast. The second treatment contributes 1. The full contrast is 2.00875, giving a benchmark reference of **1.004375** on the half-contrast scale. A simulation check draws independent disturbances under each regimen.

## Benchmark comparison

Use half the observed mean outcome difference between individuals treated at both visits and those treated at neither visit as the crude benchmark. Evaluate proximal outcome regression (POR), proximal inverse probability weighting (PIPW) and proximal doubly robust estimation (PDR) separately on the half-contrast scale.

Apply each method to the same simulated tables. Report bias, root mean squared error and failure rate. For 95% intervals, also report coverage, mean length and number of valid intervals.

## Materials and access

- **Public materials.** [Ying et al. (2023), *JRSS Series B*](https://doi.org/10.1093/jrsssb/qkad020) and the [open manuscript, Appendix F.3, Table 5](https://arxiv.org/pdf/2109.07030#page=56).
- **Reproducibility materials.** The review package contains the generator and verification records in `contributions/proximal-ying-2023-sequential-proxy-exclusion-failure-v1/`.
