# Proximal synthetic control with stationary Gaussian factors

## Research question

- **Primary domain.** `proximal`
- **Keywords.** Synthetic control; Gaussian factors; Continuous outcome; Additive effect
- **Question and intended use.** Can a donor proxy bridge recover the post-treatment effect in a panel with one treated unit and ten control units?
- **Behavior under test.** Recover an additive shift in the treated unit using stationary latent common factors and two distinct sets of control outcomes.

## Study design and data source

- **Motivation and references.** [Shi et al. (2026), *Theory for Identification and Inference with Synthetic Controls: A Proximal Causal Inference Framework*](https://doi.org/10.1080/01621459.2026.2639734), Section 4. The design uses the stationary constrained setting with five factors, independent errors and no covariates. The source uses pre-treatment lengths 80, 140 and 200.
- **Population and sampling.** One panel per replicate, containing one treated unit and two groups of five controls. The groups and treated unit share factors within each period. The available sampler accepts the full horizon and splits it in half.

## DAG and identification

- **Variables and causal structure.** The graph shows the relationships for one period. The factor vector drives all unit outcomes. The time index sets treatment of the focal unit.
- **DAG edges.** `Time -> A, A -> Y, F -> Y, F -> W, F -> Z`
- **Assumptions.** Use no anticipation and no spillovers onto the controls. The latent factor distribution and proxy bridge are stable over time. Conditional independence of unit-specific disturbances and the source's proxy relevance and completeness conditions support proximal identification, with the bridge learned before treatment. The donor loading matrix is full rank.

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

- **Variables and observed input.** One row per period with `time, A, Y, W1, W2, W3, W4, W5, Z1, Z2, Z3, Z4, Z5`. Outcomes and controls are continuous. The factor values are internal.
- **Draw order and scenarios.** At each time draw the stationary factor values and all unit-specific observations conditional on the factors. Set the treatment index deterministically from the time index. Each period uses independent draws. Use `journal_r5_stationary`. The parameters in the equations below stay fixed across the three horizons.

### Structural equations

- **Structural parents.** `Time -> A, A -> Y, F -> Y, F -> W, F -> Z`

```math
\begin{aligned}
T_0 &=\lfloor T/2\rfloor,\qquad A_t=\mathbf{1}\{t\gt T_0\},\\
F_{tk}&\stackrel{\mathrm{iid}}{\sim}N(0.5,0.5^2),\qquad k=1,\ldots,5,\\
D&=\mathrm{diag}(3,6,6,6,6),\\
Y_t&=2A_t+\sum_{k=1}^{5}F_{tk}+\epsilon_{0t},\\
W_t&=DF_t+\epsilon_{Wt},\qquad Z_t=DF_t+\epsilon_{Zt},\\
h(W_t)&=\frac{W_{t1}}{3}+\frac{W_{t2}+W_{t3}+W_{t4}+W_{t5}}{6}.
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`t,T,T_0,A_t,a`$ | Period, total length, last pre-treatment period and exposure | $`t=1,\ldots,T`$, $`T\ge 4`$, $`T_0=\lfloor T/2\rfloor`$, $`A_t=\mathbf{1}\{t\gt T_0\}`$ and $`a\in\{0,1\}`$. |
| $`F_t,F_{tk},k,D`$ | Factor vector, coordinate, factor index and donor loading matrix | $`k=1,\ldots,5`$. Factor means and SDs are $`0.5`$. Each proxy coordinate only loads at $`D_{kk}`$ on its corresponding factor. |
| $`Y_t,W_t,Z_t`$ | Treated outcome and donor and additional control outcomes | One treated outcome of conditional mean $`2A_t+\sum_kF_{tk}`$ and two five-vectors each of conditional mean $`DF_t`$. |
| $`\epsilon_{0t},\epsilon_{Wt},\epsilon_{Zt}`$ | Treated and control disturbances | All 11 disturbance components in a period are independent $`N(0,1.5^2)`$, independent of factors and across periods. |
| $`h(W_t)`$ | Stable additive bridge | $`W_{t1}/3+(W_{t2}+W_{t3}+W_{t4}+W_{t5})/6`$. The loadings give $`E[h(W_t)\mid F_t]=\sum_k F_{tk}`$. |

| Total periods | Pre-treatment periods | Post-treatment periods | Target | Reference |
| ---: | ---: | ---: | --- | ---: |
| 160 | 80 | 80 | Post-period average ETT | 2 |
| 280 | 140 | 140 | Post-period average ETT | 2 |
| 400 | 200 | 200 | Post-period average ETT | 2 |

## Data-generating process and estimand

- **Estimand.** Effect of treatment on the treated (ETT). $`(T-T_0)^{-1}\sum_{t=T_0+1}^T E[Y_t(1)-Y_t(0)]`$ on the treated unit's response scale.
- **Truth check.** The treatment shift is 2 at each post-treatment period. The latent factors and disturbances have identical laws under either intervention, giving a post-treatment average of 2.

## Benchmark comparison

- **Output and comparator.** Return the post-treatment average effect and an optional interval. Compare a proximal synthetic control that uses the two control groups with a conventional synthetic control using the designated donors.
- **Scoring and replication.** The proposed comparison uses 1,000 replicate panels at each total horizon of 160, 280 and 400 periods. Use the same table for each method within a replicate. Report bias and RMSE among finite point estimates and the fraction of missing or invalid estimates over all attempts. For 95% intervals, report coverage and mean length among valid intervals along with the interval failure fraction.

## Materials and access

- **Public materials.** [Sampling and truth package](../../../../dgp-submissions/incoming/contributions_proximal.zip). [Sampler](../../../../dgp-submissions/registry/generators/proximal-shi-2026-sc-gaussian-v1.py). Source and code retain their respective sharing terms.
- **Reproduction and protected materials.** In an isolated Python/NumPy environment, open `config.json` in `contributions_proximal/proximal-shi-2026-sc-gaussian-v1` and pass a scenario's parameter dictionary to `generator.generate(config, n=128, seed=1729)` and `truth.truth(config)`. Check the specified columns, 128 rows, finite entries and the corresponding reference above. Keep any held-out tables and evaluation seeds in private review.
