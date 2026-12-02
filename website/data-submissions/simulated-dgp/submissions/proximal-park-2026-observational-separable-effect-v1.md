# A conditional separable effect when an event truncates the outcome

## Research question

Among individuals who would survive under event component 0, how much would the mean outcome change if the outcome component switched from 0 to 1?

## Study design and data source

- **Motivation and references.** Use the observational simulation from Section 6 and Supplement A.9.1 of Park et al. The generator follows the authors’ probability cap of 0.99 and their zero placeholder for undefined outcomes. NumPy supplies independent random draws from the specified data law. See [Park et al. (2026), *JRSS Series B*](https://doi.org/10.1093/jrsssb/qkag051), the [open manuscript](https://arxiv.org/abs/2402.11020) and the [authors’ observational simulation, lines 59–124](https://github.com/qkrcks0218/PCSE/blob/35760c4b441a5fe8881b9fc5683e7fc52d6695f9/Section6_Simulation/1.Est_PMMR_Obs.R#L59-L124).
- **Population and sampling.** Draw independent individuals at sample sizes of 500 and 2,000, with 500 independent replicates at each size.

## DAG and identification

- **DAG edges.** `X0 -> A, U -> A, X0 -> Z, U -> Z, A -> Z, X0 -> W, U -> W, X0 -> X1, U -> X1, A -> X1, X0 -> D, X1 -> D, U -> D, A -> D, A -> Y, X0 -> Y, W -> Y, X1 -> Y, U -> Y, D -> Y`
- **Assumptions.** Assume consistency under the observed joint treatment (A, A), positivity and no interference. Proximal identification also requires the latent sequential conditions, proxy restrictions, bridge existence and completeness from the source model. The survival cap limits the use of analytic bridges derived for uncapped probabilities in the tails. The edge D → Y represents whether Y is defined and how the data file encodes it.

## Variables and data-generating process

Observed columns are `Y, A, D, W, Z, X0_1, X0_2, X0_3, X0_4, X0_5, X1_1, X1_2, X1_3, X1_4, X1_5`. Use evaluation seed `21061128 + 10000k + r`, with k = 0 for 500 individuals and k = 1 for 2,000, and r from 0 through 499. Generate the verification table with 128 individuals and seed 20261128. For the intervention check, use seed 930008 and draw 300,000 individuals before selecting survivors.

### Structural equations

- **Structural parents.** `X0 -> A, U -> A, X0 -> Z, U -> Z, A -> Z, X0 -> W, U -> W, X0 -> X1, U -> X1, A -> X1, X0 -> D, X1 -> D, U -> D, A -> D, A -> Y, X0 -> Y, W -> Y, X1 -> Y, U -> Y, D -> Y`

Draw U and the five components of X₀ independently from the standard normal distribution. S₀ and S₁ are the sums of the five covariates at baseline and after treatment, respectively. Let s(t) = 1 / (1 + exp(−t)). Draw each Gaussian disturbance independently from the standard normal distribution, and use independent random draws for the Bernoulli steps.

In the observed data, both treatment components equal A. Under intervention, the event component a<sub>D</sub> determines the post-treatment covariates and survival. The outcome component a<sub>Y</sub> enters the outcome equation among survivors.

| Step | Distribution or equation |
| --- | --- |
| Observed treatment | A is Bernoulli with probability s(0.02S₀ + 0.1U). |
| Treatment proxy | Z = −0.5A + 0.1S₀ − 1.5U + ε<sub>Z</sub> |
| Outcome proxy | W = 0.1S₀ + 2U + ε<sub>W</sub> |
| Post-treatment covariate j | X<sub>1j</sub>(a<sub>D</sub>) = 0.015(2a<sub>D</sub> − 1) + 0.02X<sub>0j</sub> + 0.05U + ε<sub>1j</sub>, for j = 1, …, 5. |
| Log-survival predictor at a<sub>D</sub> = 0 | ℓ₀ = −0.5 + 0.01S₀ + 0.02S₁(0) + 0.025U |
| Log-survival predictor at a<sub>D</sub> = 1 | ℓ₁ = −0.5 + 0.01S₀ − 0.02S₁(1) − 0.125U |
| Truncating event | For the selected component value, let p = min(0.99, exp(ℓ)). Draw D from a Bernoulli distribution with event probability 1 − p. |
| Outcome when D(a<sub>D</sub>) = 0 | Y(a<sub>Y</sub>, a<sub>D</sub>) = 2 + 2a<sub>Y</sub> + 0.1W + 0.05S₀ + 0.02S₁(a<sub>D</sub>) + 1.5U + ε<sub>Y</sub>. |

When D = 1, the outcome is undefined. The data file uses 0 as a placeholder for these rows. Coefficients are fixed across samples.

<details>
<summary>Display equations</summary>

```math
A\sim\mathrm{Bernoulli}(s(0.02S_0+0.1U)),\quad
Z=-0.5A+0.1S_0-1.5U+\epsilon_Z,\quad W=0.1S_0+2U+\epsilon_W.
```

```math
X_{1j}(a_D)=0.015(2a_D-1)+0.02X_{0j}+0.05U+\epsilon_{1j},\quad j=1,\ldots,5.
```

```math
\ell_0=-0.5+0.01S_0+0.02S_1(0)+0.025U,\quad
\ell_1=-0.5+0.01S_0-0.02S_1(1)-0.125U.
```

```math
D(a_D)\sim\mathrm{Bernoulli}(1-\min\{0.99,\exp(\ell_{a_D})\}).
```

```math
Y(a_Y,a_D)\mid D(a_D)=0
=2+2a_Y+0.1W+0.05S_0+0.02S_1(a_D)+1.5U+\epsilon_Y.
```

</details>

| Symbol | Type | Definition |
| --- | --- | --- |
| U | Latent | Standard normal confounder |
| A | Observed | Binary treatment |
| Z, W | Observed | Continuous treatment and outcome proxies, respectively. Z is measured after treatment and before the event. |
| X₀, X₁ | Observed vectors | Five baseline covariates and five post-treatment covariates |
| D, Y | Observed columns | Event indicator and continuous outcome recorded for survivors |
| S₀, S₁(a<sub>D</sub>) | Notation | Baseline covariate sum and post-treatment sum under the specified event component |
| j | Index | Covariate component from 1 to 5 |
| a<sub>Y</sub>, a<sub>D</sub> | Intervention | Binary outcome and event components of treatment |
| ℓ₀, ℓ₁ | Notation | Log-survival predictors before the probability cap |
| n, r, seed | Simulation | Sample size, replicate index within sample size, and random seed |

## Data-generating process and estimand

The target is **E[Y(1, 0) − Y(0, 0) given D(0) = 0]**. Fix the event component at 0 in both interventions, so both means refer to the same survivor population. Switching the outcome component adds 2 to the conditional mean in every covariate state. The reference effect is therefore **2 outcome units**.

Integrating over the Gaussian log-survival predictor with the capped survival weights gives a survival probability of approximately 0.606664. Among survivors the mean outcomes are approximately 2.0548 at outcome component 0 and 4.0548 at component 1. The simulation check selects individuals who survive under event component 0, then evaluates both outcomes with independent mean-zero disturbances.

## Benchmark comparison

Evaluate the paper’s PMMR estimator and the crude difference in observed survivor means between treatment groups against the same conditional separable effect. The crude contrast compares groups selected by survival under their observed treatments.

Use the same simulated tables for both methods. Report bias, root mean squared error and failure rate by sample size, weighting the two sizes equally in the summary. For 95% intervals, also report coverage, mean length and the number of valid intervals.

## Materials and access

- **Public materials.** [Park et al. (2026), *JRSS Series B*](https://doi.org/10.1093/jrsssb/qkag051), the [open manuscript](https://arxiv.org/abs/2402.11020) and the [authors’ observational simulation, lines 59–124](https://github.com/qkrcks0218/PCSE/blob/35760c4b441a5fe8881b9fc5683e7fc52d6695f9/Section6_Simulation/1.Est_PMMR_Obs.R#L59-L124).
- **Reproducibility materials.** The review package contains the generator and verification records in `contributions/proximal-park-2026-observational-separable-effect-v1/`.
