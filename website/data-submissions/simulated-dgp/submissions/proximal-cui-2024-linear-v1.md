# Constant average treatment effect with Gaussian proximal proxies

## Research question

- **Primary domain.** `proximal`
- **Keywords.** Linear outcome bridge; Gaussian proxies; Latent confounding
- **Question and intended use.** Can observed proxies recover a population average treatment effect under hidden baseline confounding? This simulation provides a single-setting benchmark.
- **Behavior under test.** Recover a constant treatment contrast through a linear outcome bridge using two continuous proxies.

## Study design and data source

- **Motivation and references.** [Cui et al. (2024), *Semiparametric Proximal Causal Inference*](https://doi.org/10.1080/01621459.2023.2191817), Section 5.1 and equations (13)–(14) of the [versioned manuscript](https://arxiv.org/abs/2011.08411v4). The benchmark uses the displayed sampling law and its population treatment contrast.
- **Population and sampling.** Sample independent individuals. Within each person the proxies and latent baseline share the specified conditional Gaussian distribution. Parameters are fixed in the `original` setting.

## DAG and identification

- **Variables and causal structure.** The sampler draws the confounder retrospectively, conditional on treatment and covariates. The graph uses an equivalent forward factorization that draws the hidden baseline before treatment. The equations denote the node `X_latent` by $`X_L`$.
- **DAG edges.** `X -> X_latent, X -> A, X_latent -> A, X -> Z, X_latent -> Z, A -> Z, X -> W, X_latent -> W, X -> Y, X_latent -> Y, A -> Y, W -> Y`
- **Assumptions.** Consistency and no interference apply. Conditional on the joint baseline, treatment is exchangeable with the potential outcomes and its probability lies strictly between zero and one. The proxy restrictions are $`Y\perp Z\mid (A,X,X_L)`$ and $`W\perp(A,Z)\mid(X,X_L)`$. The Gaussian proxy loadings are nonzero and the outcome bridge below gives the relevant conditional mean identity. Identification uses the completeness conditions for the proximal outcome bridge.

```mermaid
flowchart LR
  X["X (observed baseline vector)"]
  X_latent["X_latent (unobserved confounder)"]
  A["A (binary treatment)"]
  Z["Z (treatment proxy)"]
  W["W (outcome proxy)"]
  Y["Y (outcome)"]
  X --> X_latent
  X --> A
  X_latent --> A
  X --> Z
  X_latent --> Z
  A --> Z
  X --> W
  X_latent --> W
  X --> Y
  X_latent --> Y
  A --> Y
  W --> Y
```

## Variables and data-generating process

- **Variables and observed input.** Export one row per person with `X1, X2, A, Z, W, Y`. Baseline covariates, proxies and the outcome are real-valued. Treatment is binary. The continuous confounder $`X_L`$ is internal.
- **Draw order and scenarios.** Draw the two baseline features, then assign treatment conditional on those features. Draw the proxies and latent confounder jointly conditional on treatment and features. Draw the independent outcome disturbance and compute the outcome.

### Structural equations

- **Structural parents.** `X -> X_latent, X -> A, X_latent -> A, X -> Z, X_latent -> Z, A -> Z, X -> W, X_latent -> W, X -> Y, X_latent -> Y, A -> Y, W -> Y`

```math
\begin{aligned}
X_1,X_2 &\stackrel{\mathrm{iid}}{\sim} N(0.25,0.25^2),\qquad s=X_1+X_2,\\
p(X) &= \{1+\exp(0.125s)\}^{-1},\qquad A\mid X\sim\mathrm{Bernoulli}\{p(X)\},\\
(Z,W,X_L)^\top\mid A,X &\sim N_3\bigl(m(A,X),\Sigma\bigr),\\
m(a,X)&=\begin{pmatrix}0.25\\0.25\\0.25\end{pmatrix}
+a\begin{pmatrix}0.25\\0.125\\0.25\end{pmatrix}
+0.25s\begin{pmatrix}1\\1\\1\end{pmatrix},\qquad
\Sigma=\begin{pmatrix}1&0.25&0.5\\0.25&1&0.5\\0.5&0.5&1\end{pmatrix},\\
g(X_L,X)&=0.125+0.125s+0.5X_L,\\
\epsilon_Y&\sim N(0,0.25^2),\qquad \epsilon_Y\perp(X,A,Z,W,X_L),\\
Y&=2+2A+0.25s+2g(X_L,X)+2W+\epsilon_Y,\\
h(w,a,X)&=2+2a+0.25s+4w.
\end{aligned}
```

The covariance gives $`g(X_L,X)=E[W\mid A,Z,X_L,X]`$. In the forward factorization $`X_L\mid X`$ is a two-component unit-variance Gaussian mixture with weights $`1-p(X),p(X)`$ and means $`0.25+0.25s,0.50+0.25s`$. The treatment log odds given $`X_L,X`$ are $`-0.125s+0.25(X_L-0.25-0.25s)-0.03125`$. Conditional on $`A,X_L,X`$, the two proxies have independent Gaussian disturbances of variance $`0.75`$, with means $`g(X_L,X)+0.125A`$ for $`Z`$ and $`g(X_L,X)`$ for $`W`$.

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`X,X_1,X_2,s`$ | Measured baseline and sum | Independent normal coordinates as specified, with $`X=(X_1,X_2)`$ and $`s=X_1+X_2`$. |
| $`X_L`$ | Hidden baseline confounder | Third component of the joint conditional normal. |
| $`A,a,p(X)`$ | Observed treatment, intervention and marginal assignment probability | $`a\in\{0,1\}`$. The sampler uses $`p(X)=\{1+\exp(0.125s)\}^{-1}`$. |
| $`Z,W,m,\Sigma`$ | Treatment and outcome proxies, conditional joint mean and covariance | Row and column order is $`(Z,W,X_L)`$. Shared covariance matrix and mean given above. |
| $`g(X_L,X)`$ | Outcome proxy conditional mean | $`0.125+0.125s+0.5X_L`$. |
| $`Y,\epsilon_Y`$ | Outcome and independent disturbance | Observed $`Y=2+2A+0.25s+2g(X_L,X)+2W+\epsilon_Y`$ with normal noise of SD $`0.25`$. |
| $`h(w,a,X)`$ | Outcome bridge at proxy value $`w`$ | $`2+2a+0.25s+4w`$. |

## Data-generating process and estimand

- **Estimand.** Average treatment effect (ATE). $`E[Y(1)-Y(0)]`$ in the source population, where intervention fixes $`A`$ and the same marginal baseline and outcome proxy law applies to both arms.
- **Truth check.** At fixed baseline and outcome proxy, changing treatment adds 2 to the structural outcome. The proximal bridge contrast $`h(W,1,X)-h(W,0,X)`$ likewise equals 2, so the ATE is 2.

## Benchmark comparison

- **Output and comparator.** Return a scalar ATE and an optional interval. Compare a fitted proximal outcome bridge with regression standardization using the measured baseline covariates as an observed-data diagnostic.
- **Scoring and replication.** The proposed comparison attempts 1,000 independently seeded tables per fixed scenario at each listed sample size (1,000 individuals). Use the same table for each method within a replicate. Report bias and RMSE among finite point estimates and the fraction of missing or invalid estimates over all attempts. For 95% intervals, report coverage and mean length among valid intervals along with the interval failure fraction.

## Materials and access

- **Public materials.** [Sampling and truth package](../../../../dgp-submissions/incoming/proximal-cui-2023-04-18-gaussian-v2.zip), [Matching implementation package](../../../../dgp-submissions/incoming/contributions_proximal.zip). [Sampler](../../../../dgp-submissions/registry/generators/proximal-cui-2023-04-18-gaussian-v2.py), [Matching sampler](../../../../dgp-submissions/registry/generators/proximal-cui-2024-linear-v1.py). Source and code retain their respective sharing terms.
- **Reproduction and protected materials.** In an isolated Python/NumPy environment, open `config.json` in the package root and `contributions_proximal/proximal-cui-2024-linear-v1` and pass a scenario's parameter dictionary to `generator.generate(config, n=128, seed=1729)` and `truth.truth(config)`. Check the specified columns, 128 rows, finite entries and the corresponding reference above. Keep any held-out tables and evaluation seeds in private review.
