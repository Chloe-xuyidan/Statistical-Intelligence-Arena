# Proximal synthetic control with Poisson outcomes

## Research question

- **Primary domain.** `proximal`
- **Keywords.** Synthetic control; Count outcome; Exponential bridge; Log mean ratio
- **Question and intended use.** Can a nonlinear donor bridge recover a proportional change in the mean count of a treated unit with a shared latent factor?
- **Behavior under test.** Recover a log mean ratio using Poisson controls and an exponential proxy bridge.

## Study design and data source

- **Motivation and references.** [Shi et al. (2026), *Theory for Identification and Inference with Synthetic Controls: A Proximal Causal Inference Framework*](https://doi.org/10.1080/01621459.2026.2639734), supplement J.8, [equation (S.25)](https://doi.org/10.6084/m9.figshare.31627658). The design uses one latent factor, two controls, the truncated normal factor in the supplement and no covariates. The outcome equation defines a log link and fixes the reference on the log mean ratio scale.
- **Population and sampling.** One panel per replicate, with one treated unit and two controls. Periods share the fixed parameters and draw independent factors. The sampler takes the full horizon and splits it in half.

## DAG and identification

- **Variables and causal structure.** The graph shows one period. The common factor drives the outcome and both control counts. The time index sets treatment of the focal unit.
- **DAG edges.** `Time -> A, A -> Y, F -> Y, F -> W, F -> Z`
- **Assumptions.** Use no anticipation and no spillovers onto the controls. The latent factor distribution and proxy bridge are stable over time. Conditional independence of unit-specific disturbances and the source's proxy relevance and completeness conditions support proximal identification, with the bridge learned before treatment.

```mermaid
flowchart LR
  Time["Time (period index)"]
  A["A (treated unit exposure)"]
  F["F (common latent factors)"]
  Y["Y (treated unit observation)"]
  W["W (donor outcomes)"]
  Z["Z (additional control outcomes)"]
  Time --> A
  A --> Y
  F --> Y
  F --> W
  F --> Z
```

## Variables and data-generating process

- **Variables and observed input.** One row per period with `time, A, Y, W, Z`. The last three columns are nonnegative integer counts. The continuous factor is internal.
- **Draw order and scenarios.** At each time draw the stationary factor values and all unit-specific observations conditional on the factors. Set the treatment index deterministically from the time index. Each period uses independent draws. The factor is sampled by rejection from a Gaussian draw until it lies inside the truncation interval. Use `journal_r1_no_covariates`. The parameters in the equations below stay fixed across the three horizons.

### Structural equations

- **Structural parents.** `Time -> A, A -> Y, F -> Y, F -> W, F -> Z`

```math
\begin{aligned}
T_0&=\lfloor T/2\rfloor,\qquad A_t=\mathbf{1}\{t\gt T_0\},\\
F_t&\sim N(0.5,0.1^2)\ \mathrm{truncated\ to}\ (0,1),\\
Y_t\mid F_t,A_t&\sim\mathrm{Poisson}\{\exp(F_t+\beta A_t)\},\qquad \beta=-2,\\
W_t,Z_t\mid F_t&\stackrel{\mathrm{ind}}{\sim}\mathrm{Poisson}\{F_t/(\exp(1)-1)\},\\
h(W_t)&=\exp(W_t).
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`t,T,T_0,A_t,a`$ | Period, total length, last pre-treatment period and exposure | $`t=1,\ldots,T`$, $`T\ge 4`$, $`T_0=\lfloor T/2\rfloor`$, $`A_t=\mathbf{1}\{t\gt T_0\}`$ and $`a\in\{0,1\}`$. |
| $`F_t,\beta`$ | Latent factor and log mean ratio | Untruncated normal mean and SD are $`0.5`$ and $`0.1`$. Retain draws in $`(0,1)`$. The treatment coefficient is $`-2`$. |
| $`Y_t,W_t,Z_t`$ | Treated and control counts | The three counts are mutually independent given factor and treatment status. The conditional means are $`\exp(F_t-2A_t)`$ for the outcome and $`F_t/(\exp(1)-1)`$ for each control. |
| $`h(W_t)`$ | Exponential outcome bridge | $`\exp(W_t)`$ has conditional mean $`\exp(F_t)`$ by the Poisson moment-generating function. |

| Total periods | Pre-treatment periods | Post-treatment periods | Target | Reference |
| ---: | ---: | ---: | --- | ---: |
| 200 | 100 | 100 | Log mean ratio in a post-treatment period | −2 |
| 300 | 150 | 150 | Log mean ratio in a post-treatment period | −2 |
| 400 | 200 | 200 | Log mean ratio in a post-treatment period | −2 |

## Data-generating process and estimand

- **Estimand.** Log mean ratio. $`\log\{E[Y_t(1)]/E[Y_t(0)]\}`$ in a post-treatment period. The same target results from taking the ratio of period-averaged potential means under the stationary model.
- **Truth check.** The conditional treatment multiplier is $`\exp(-2)`$ for every factor value, so the population mean ratio is $`\exp(-2)`$ and its logarithm is $`-2`$.

## Benchmark comparison

- **Output and comparator.** Return a log mean ratio and an optional interval. Compare a fitted proximal count bridge with a pre/post log mean ratio for the treated unit as a diagnostic. Record a failed fit when the proposed method cannot report a finite log ratio.
- **Scoring and replication.** The proposed comparison uses 1,000 replicate panels at each total horizon of 200, 300 and 400 periods. Use the same table for each method within a replicate. Report bias and RMSE among finite point estimates and the fraction of missing or invalid estimates over all attempts. For 95% intervals, report coverage and mean length among valid intervals along with the interval failure fraction.

## Materials and access

- **Public materials.** [Sampling and truth package](../../../../dgp-submissions/incoming/contributions_proximal.zip). [Sampler](../../../../dgp-submissions/registry/generators/proximal-shi-2026-sc-poisson-v1.py). Source and code retain their respective sharing terms.
- **Reproduction and protected materials.** In an isolated Python/NumPy environment, open `config.json` in `contributions_proximal/proximal-shi-2026-sc-poisson-v1` and pass a scenario's parameter dictionary to `generator.generate(config, n=128, seed=1729)` and `truth.truth(config)`. Check the specified columns, 128 rows, finite entries and the corresponding reference above. Keep any held-out tables and evaluation seeds in private review.
