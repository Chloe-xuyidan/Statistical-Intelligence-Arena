# Two-visit proximal effects under time-varying confounding

## Research question

- **Primary domain.** `proximal`
- **Keywords.** Sequential proxies; Treatment-confounder feedback; Marginal structural model
- **Question and intended use.** Can longitudinal proximal methods recover the common treatment slope and joint treatment-regime contrast when earlier treatment shifts both measured and latent confounders?
- **Behavior under test.** Recover the marginal effect of earlier treatment including its indirect paths, alongside the effect of later treatment.

## Study design and data source

- **Motivation and references.** [Ying et al. (2023), *Proximal Causal Inference for Complex Longitudinal Studies*](https://doi.org/10.1093/jrsssb/qkad020), [versioned manuscript](https://arxiv.org/abs/2109.07030v5), Appendix F.1, equations (F.1)–(F.3). The sampler uses independent baseline draws and independent node errors to complete the specified conditional laws.
- **Population and sampling.** Independent people with a baseline visit, a second visit and one terminal outcome. Within-person observations depend on the treatment and confounder histories. One fixed setting `original`.

## DAG and identification

- **Variables and causal structure.** At visit $`j\in\{0,1\}`$, $`X_j`$ is measured, $`X_{Lj}`$ is hidden, $`A_j`$ is treatment and $`Z_j,W_j`$ are its proxy pair. The first treatment causally changes both later confounders.
- **DAG edges.** `X0 -> A0, X_latent0 -> A0, A0 -> Z0, X0 -> Z0, X_latent0 -> Z0, X0 -> W0, X_latent0 -> W0, A0 -> X1, X0 -> X1, A0 -> X_latent1, X_latent0 -> X_latent1, A0 -> A1, X0 -> A1, X1 -> A1, X_latent0 -> A1, X_latent1 -> A1, A0 -> Z1, A1 -> Z1, X0 -> Z1, X1 -> Z1, X_latent0 -> Z1, X_latent1 -> Z1, X0 -> W1, X1 -> W1, X_latent0 -> W1, X_latent1 -> W1, A0 -> Y, A1 -> Y, X0 -> Y, X1 -> Y, X_latent0 -> Y, X_latent1 -> Y`
- **Assumptions.** Consistency, no interference, sequential latent exchangeability and conditional treatment positivity apply. The proxy restrictions are conditional on the relevant treatment and confounder histories. Identification uses sequential outcome bridges and the longitudinal completeness conditions.

```mermaid
flowchart LR
  X0["X0 (observed baseline)"]
  X_latent0["X_latent0 (latent baseline)"]
  A0["A0 (first treatment)"]
  Z0["Z0 (first treatment proxy)"]
  W0["W0 (first outcome proxy)"]
  X1["X1 (observed time-varying covariate)"]
  X_latent1["X_latent1 (latent time-varying confounder)"]
  A1["A1 (second treatment)"]
  Z1["Z1 (second treatment proxy)"]
  W1["W1 (second outcome proxy)"]
  Y["Y (terminal outcome)"]
  X0 --> A0
  X_latent0 --> A0
  A0 --> Z0
  X0 --> Z0
  X_latent0 --> Z0
  X0 --> W0
  X_latent0 --> W0
  A0 --> X1
  X0 --> X1
  A0 --> X_latent1
  X_latent0 --> X_latent1
  A0 --> A1
  X0 --> A1
  X1 --> A1
  X_latent0 --> A1
  X_latent1 --> A1
  A0 --> Z1
  A1 --> Z1
  X0 --> Z1
  X1 --> Z1
  X_latent0 --> Z1
  X_latent1 --> Z1
  X0 --> W1
  X1 --> W1
  X_latent0 --> W1
  X_latent1 --> W1
  A0 --> Y
  A1 --> Y
  X0 --> Y
  X1 --> Y
  X_latent0 --> Y
  X_latent1 --> Y
```

## Variables and data-generating process

- **Variables and observed input.** Export one wide row per person with `X0, A0, Z0, W0, X1, A1, Z1, W1, Y`. Both treatment indicators are binary. All remaining columns are real-valued. The two $`X_{Lj}`$ values are internal.
- **Draw order and scenarios.** Draw independent baseline confounders. At each visit, draw treatment with fresh Bernoulli randomness and draw the proxies. Between visits update the measured and latent confounders. Generate the terminal outcome after visit 1.

### Structural equations

- **Structural parents.** `X0 -> A0, X_latent0 -> A0, A0 -> Z0, X0 -> Z0, X_latent0 -> Z0, X0 -> W0, X_latent0 -> W0, A0 -> X1, X0 -> X1, A0 -> X_latent1, X_latent0 -> X_latent1, A0 -> A1, X0 -> A1, X1 -> A1, X_latent0 -> A1, X_latent1 -> A1, A0 -> Z1, A1 -> Z1, X0 -> Z1, X1 -> Z1, X_latent0 -> Z1, X_latent1 -> Z1, X0 -> W1, X1 -> W1, X_latent0 -> W1, X_latent1 -> W1, A0 -> Y, A1 -> Y, X0 -> Y, X1 -> Y, X_latent0 -> Y, X_latent1 -> Y`

```math
\begin{aligned}
X_0 &\sim N(-0.35,0.5^2),\qquad X_{L0}\sim N(0.35,0.5^2),\qquad X_0\perp X_{L0},\\
\sigma(v)&=\{1+\exp(-v)\}^{-1},\\
A_0\mid X_0,X_{L0}&\sim\mathrm{Bernoulli}\{\sigma(-0.5+0.35X_0-0.35X_{L0})\},\\
Z_0&=0.2+0.5A_0+0.5X_0+0.75X_{L0}+\epsilon_{Z0},\\
W_0&=0.2+0.5X_0-0.95X_{L0}+\epsilon_{W0},\\
X_1&=0.2+0.7A_0+0.7X_0+\epsilon_{X1},\\
X_{L1}&=0.2+0.7A_0+0.7X_{L0}+\epsilon_{L1},\\
s_X&=X_0+X_1,\qquad s_L=X_{L0}+X_{L1},\\
A_1\mid A_0,X_0,X_1,X_{L0},X_{L1}&\sim
  \mathrm{Bernoulli}\{\sigma(-0.5+0.5A_0+0.35s_X+0.35s_L)\},\\
Z_1&=0.2+0.5(A_0+A_1)+0.5s_X-0.75s_L+\epsilon_{Z1},\\
W_1&=0.35+0.45s_X-0.85s_L+\epsilon_{W1},\\
Y&=-1.3+A_1+1.14A_0+0.5X_1-0.7X_{L1}+0.2X_0-0.7X_{L0}+\epsilon_Y.
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`j,X_j,X_{Lj}`$ | Visit index and observed and latent confounders | $`j=0,1`$. Independent normal baselines have means $`-0.35,0.35`$ and SD $`0.5`$. The later conditional means are $`0.2+0.7A_0+0.7X_0`$ and $`0.2+0.7A_0+0.7X_{L0}`$. |
| $`s_X,s_L`$ | Measured and latent history sums | $`X_0+X_1`$ and $`X_{L0}+X_{L1}`$. |
| $`A_j,a_j,\sigma(v)`$ | Treatments, regime values and link | $`a_j\in\{0,1\}`$. The logistic link is $`1/(1+\exp(-v))`$ with the stated visit-specific linear expression. |
| $`Z_0,W_0`$ | First proxy pair | Conditional means $`0.2+0.5A_0+0.5X_0+0.75X_{L0}`$ and $`0.2+0.5X_0-0.95X_{L0}`$, respectively. |
| $`Z_1,W_1`$ | Second proxy pair | Conditional means $`0.2+0.5(A_0+A_1)+0.5s_X-0.75s_L`$ and $`0.35+0.45s_X-0.85s_L`$, respectively. |
| $`Y`$ | Terminal outcome | Conditional mean $`-1.3+A_1+1.14A_0+0.5X_1-0.7X_{L1}+0.2X_0-0.7X_{L0}`$. |
| $`\epsilon_{Z0},\epsilon_{W0},\epsilon_{X1},\epsilon_{L1},\epsilon_{Z1},\epsilon_{W1},\epsilon_Y`$ | Node disturbances | Independent centered normals of SD $`0.5`$, independent of baseline and exogenous assignment draws. |

## Data-generating process and estimand

- **Estimand.** Two-visit marginal structural model contrasts. $`\beta_1`$ is the common marginal structural model (MSM) slope in $`E[Y(a_0,a_1)]=\beta_0+\beta_1(a_0+a_1)`$. The second target is $`E[Y(1,1)-Y(0,0)]`$ for sustained treatment versus sustained control in the source population.
- **Truth check.** Substitute the mean transitions into the outcome. The $`a_0`$ coefficient is $`1.14+0.5(0.7)-0.7(0.7)=1`$. The $`a_1`$ coefficient is 1 and the intercept is −1.949. The common slope is 1 and the joint regime contrast is 2. The two truth functions return the slope and joint contrast, respectively.

## Benchmark comparison

- **Output and comparator.** Report both scalar targets and optional intervals. Compare longitudinal proximal bridge estimation with sequential regression over the measured covariate and treatment histories. A method reporting regime means can form both contrasts from them.
- **Scoring and replication.** The proposed comparison attempts 1,000 independently seeded tables per fixed scenario at each listed sample size (1,000 individuals). Use the same table for each method within a replicate. Report bias and RMSE among finite point estimates and the fraction of missing or invalid estimates over all attempts. For 95% intervals, report coverage and mean length among valid intervals along with the interval failure fraction.

## Materials and access

- **Public materials.** [Sampling and truth package](../../../../dgp-submissions/incoming/proximal-ying-2023-03-30-longitudinal-v1.zip), [Matching implementation package](../../../../dgp-submissions/incoming/contributions_proximal.zip). [Sampler](../../../../dgp-submissions/registry/generators/proximal-ying-2023-03-30-longitudinal-v1.py), [Matching sampler](../../../../dgp-submissions/registry/generators/proximal-ying-2023-longitudinal-v1.py). Source and code retain their respective sharing terms.
- **Reproduction and protected materials.** In an isolated Python/NumPy environment, open `config.json` in the package root and `contributions_proximal/proximal-ying-2023-longitudinal-v1` and pass a scenario's parameter dictionary to `generator.generate(config, n=128, seed=1729)` and `truth.truth(config)`. Check the specified columns, 128 rows, finite entries and the corresponding reference above. Keep any held-out tables and evaluation seeds in private review.
