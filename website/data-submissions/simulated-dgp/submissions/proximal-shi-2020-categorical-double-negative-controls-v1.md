# Double negative controls with treatment effect modification by a latent confounder

## Research question

Can a binary negative control exposure and a binary negative control outcome correct bias in the crude treatment-group risk difference when the effect of treatment varies with an unobserved baseline characteristic?

## Study design and data source

- **Motivation and references.** Use the discrete simulation in Section 4 of Shi et al. The paper varies the working models used for estimation while holding the data-generating law fixed. See [Shi et al. (2020), *JRSS Series B*](https://doi.org/10.1111/rssb.12361) and the [open manuscript, Section 4](https://arxiv.org/pdf/1808.04906#page=17).
- **Population and sampling.** Generate 4,000 independent replicates of 2,000 individuals each. Each row describes one independently sampled individual.

## DAG and identification

- **DAG edges.** `X1 -> A, X2 -> A, X3 -> A, X4 -> A, X5 -> A, X6 -> A, X7 -> X78, X8 -> X78, X7 -> A, X8 -> A, X78 -> A, U -> A, U -> Z, A -> Z, U -> W, U -> Y, A -> Y, X1 -> U, X2 -> U, X3 -> U, X4 -> U, X5 -> U, X6 -> U, X7 -> U, X8 -> U, X78 -> U, X1 -> Z, X2 -> Z, X3 -> Z, X4 -> Z, X5 -> Z, X6 -> Z, X7 -> Z, X8 -> Z, X78 -> Z, X1 -> W, X2 -> W, X3 -> W, X4 -> W, X5 -> W, X6 -> W, X7 -> W, X8 -> W, X78 -> W, X1 -> Y, X2 -> Y, X3 -> Y, X4 -> Y, X5 -> Y, X6 -> Y, X7 -> Y, X8 -> Y, X78 -> Y`
- **Assumptions.** Assume consistency, no interference and treatment positivity given X and U. Conditional on A, U and X, Y is independent of Z. Conditional on U and X, W is independent of A and Z jointly. Within each treatment arm, changing Z from 0 to 1 increases the conditional probability of U = 1 by 0.4(1 + a).
- **Outcome bridge.** Set h(a, w, x) = b(x) + 0.5a(w − b(x)). Its mean given A = a, U = u and X = x is b(x) + 0.25au, the conditional outcome risk.

## Variables and data-generating process

Observed columns are `X1, X2, X3, X4, X5, X6, X7, X8, X78, A, Z, W, Y`. Use evaluation seed `20361128 + 10000k + r`, where k = 0 for the single sample size and r ranges from 0 through 3,999. Generate the verification table with 128 individuals and seed 20261128. Use seed 930001 for 300,000 independent intervention draws.

### Structural equations

- **Structural parents.** `X1 -> A, X2 -> A, X3 -> A, X4 -> A, X5 -> A, X6 -> A, X7 -> X78, X8 -> X78, X7 -> A, X8 -> A, X78 -> A, U -> A, U -> Z, A -> Z, U -> W, U -> Y, A -> Y, X1 -> U, X2 -> U, X3 -> U, X4 -> U, X5 -> U, X6 -> U, X7 -> U, X8 -> U, X78 -> U, X1 -> Z, X2 -> Z, X3 -> Z, X4 -> Z, X5 -> Z, X6 -> Z, X7 -> Z, X8 -> Z, X78 -> Z, X1 -> W, X2 -> W, X3 -> W, X4 -> W, X5 -> W, X6 -> W, X7 -> W, X8 -> W, X78 -> W, X1 -> Y, X2 -> Y, X3 -> Y, X4 -> Y, X5 -> Y, X6 -> Y, X7 -> Y, X8 -> Y, X78 -> Y`

Draw X₁ through X₈ independently from the uniform distribution on (0, 1). Write X₇₈ = X₇ × X₈ and let s be the sum of the eight covariates. The inverse logit is expit(t) = 1 / (1 + exp(−t)).

| Probability | Equation |
| --- | --- |
| Treatment probability given X | p = expit(−0.01 − 0.01(s − 20X₇₈)) |
| Negative control exposure probability given A = a and X | q<sub>a</sub> = expit(−0.01 − 0.2a − 0.01(s − 20X₇₈)) |
| Baseline outcome risk | b = expit(−1 − 0.1(s + X₇₈)) |

The observational sampler uses the following Bernoulli probabilities. Draw W and Y independently conditional on their respective parents using separate random draws.

| Variable | Conditioning variables | Probability of a value of 1 |
| --- | --- | --- |
| A | X | p |
| Z | A = a, X | q<sub>a</sub> |
| U | A = a, Z = z, X | r<sub>az</sub> = 0.4(1 + a)z |
| W | U = u, X | b + 0.5u |
| Y | A = a, U = u, X | b + 0.25au |

**Intervention sampling.** The first three rows factor the observed joint law of A, Z and U given X. To intervene, first recover the distribution of the baseline confounder U given X by summing the joint cell probabilities over A and Z. In particular, P(U = 1 given X) = 0.4(1 − p)q₀ + 0.8pq₁. The causal order is U given X, then A given U and X, then Z given A, U and X. Fix A at the intervention value in this order and draw outcomes using the last two rows.

<details>
<summary>Display equations and joint cell probabilities</summary>

```math
X_j\stackrel{iid}{\sim}\mathrm{Unif}(0,1),\ j=1,\dots,8;\quad X_{78}=X_7X_8;\quad s=\sum_{j=1}^8X_j.
```

```math
p=\mathrm{expit}(-0.01-0.01(s-20X_{78})),\quad q_a=\mathrm{expit}(-0.01-0.2a-0.01(s-20X_{78})),\quad b=\mathrm{expit}(-1-0.1(s+X_{78})).
```

```math
A\mid X\sim\mathrm{Bern}(p),\quad Z\mid A=a,X\sim\mathrm{Bern}(q_a),\quad U\mid A=a,Z=z,X\sim\mathrm{Bern}(0.4(1+a)z).
```

```math
W\mid U=u,X\sim\mathrm{Bern}(b+0.5u),\quad Y\mid A=a,U=u,X\sim\mathrm{Bern}(b+0.25au).
```

```math
f_{azu}=p^a(1-p)^{1-a}q_a^z(1-q_a)^{1-z}r_{az}^{u}(1-r_{az})^{1-u},\quad r_{az}=0.4(1+a)z,
```

</details>

| Symbol | Type | Definition |
| --- | --- | --- |
| X1 through X8, X78 | Observed | Eight baseline covariates and the product of X7 and X8 |
| A, Y | Observed | Binary treatment and binary primary outcome |
| Z, W | Observed | Binary negative control exposure and binary negative control outcome |
| U | Latent | Binary baseline confounder that modifies the treatment effect |
| s, p, q<sub>a</sub>, b | Notation | Covariate sum, treatment probability, negative control exposure probability and baseline outcome risk |
| f<sub>azu</sub>, r<sub>az</sub> | Notation | Joint probability of (A, Z, U) = (a, z, u) given X, and conditional probability of U = 1 given (a, z, X), respectively |
| j, a, z, u | Indices and values | Baseline covariate index 1 through 8 and binary values of A, Z and U |
| n, r, seed | Simulation | Sample size, replicate index and random seed |

## Data-generating process and estimand

The population average risk difference is **E[Y(1) − Y(0)] = 0.0700287167393**. At fixed X and U the risk difference is 0.25U, so the population effect is one quarter of the marginal probability that U = 1.

Integrate P(U = 1 given X) over the independent uniform covariates X₇ and X₈ and the sum of the first six covariates. The sum follows an Irwin–Hall distribution. Use 20-point Gauss–Legendre quadrature on each unit interval of its support and on each remaining uniform coordinate. The result rounds to the paper’s reported 0.07. A separate simulation draws U given X, fixes treatment successively at 1 and 0, and draws a binary outcome under each intervention.

## Benchmark comparison

Compare the double negative control adjustment from Section 4 with the unadjusted difference in treatment-group risks. Evaluate both against the population risk difference on the same simulated tables. Report bias, root mean squared error and failure rate. For 95% intervals, also report coverage, mean length and the number of valid intervals.

## Materials and access

- **Public materials.** [Shi et al. (2020), *JRSS Series B*](https://doi.org/10.1111/rssb.12361) and the [open manuscript, Section 4](https://arxiv.org/pdf/1808.04906#page=17).
- **Reproducibility materials.** The review package contains the generator and verification records in `contributions/proximal-shi-2020-categorical-double-negative-controls-v1/`.
