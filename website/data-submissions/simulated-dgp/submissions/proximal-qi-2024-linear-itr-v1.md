# Linear proximal treatment effects with and without proxy effect modification

## Research question

- **Primary domain.** `proximal`
- **Keywords.** Linear outcome bridge; Effect heterogeneity; Proxy effect modification
- **Question and intended use.** Can a proximal method estimate a population average treatment effect from proxies under heterogeneous effects and hidden baseline confounding?
- **Behavior under test.** Compare recovery when observed covariates modify treatment in both settings and the natural outcome proxy also modifies the bridge contrast in L1.

## Study design and data source

- **Motivation and references.** [Qi, Miao and Zhang (2024), *Proximal Learning for Individualized Treatment Regimes Under Unmeasured Confounding*](https://doi.org/10.1080/01621459.2022.2147841), Section 6.1, Table 3, settings L1 and L2 of the [versioned manuscript](https://arxiv.org/abs/2105.01187v4). This design uses arm labels 0 and 1 and the two active baseline covariates. It targets the population average treatment effect from the sampling law.
- **Population and sampling.** Sample independent individuals, each with the specified common conditional Gaussian proxy law. The coefficients are fixed within each setting.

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
- **Draw order and scenarios.** Draw the two measured features and assign treatment conditional on them. Draw the proxies and latent confounder jointly conditional on treatment and features, then draw the independent outcome disturbance. The configurations share all parameters except $`c_4`$, the coefficient of the outcome-proxy argument in the treatment contrast.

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
\epsilon_Y &\sim \mathrm{Uniform}(-1,1),\qquad \epsilon_Y\perp(X,A,Z,W,X_L),\\
Y &=2+b(X)+k\,g(X_L,X)+2\{W-g(X_L,X)\}+A\,d\{g(X_L,X),X\}+\epsilon_Y,\\
h(w,a,X)&=2+b(X)+kw+a\,d(w,X),\\
&b(X)=0.25s,\qquad k=8,\qquad d(w,X)=0.5+3X_1-5X_2+c_4w,\qquad c_4\in\{0.25,0\}.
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
| $`b(X),k,d(w,X)`$ | Baseline surface, bridge proxy coefficient and arm contrast | $`b(X)=0.25s,\ k=8,\ d(w,X)=0.5+3X_1-5X_2+c_4w`$. `L1` uses $`c_4=0.25`$ and `L2` uses $`c_4=0`$. |
| $`Y,\epsilon_Y`$ | Outcome and independent disturbance | Observed outcome uses the stated surface with independent uniform noise on $`[-1,1]`$. |
| $`h(w,a,X),w`$ | Outcome bridge and candidate proxy value | $`2+b(X)+kw+a\,d(w,X)`$ with the scenario's explicit baseline and arm contrast above. |

| Configuration | `c_4` in treatment contrast | Individuals per table | Reference ATE |
| --- | ---: | ---: | ---: |
| `L1` | 0.25 | 1,000 | 0.108887115510184 |
| `L2` | 0 | 1,000 | 0 |

## Data-generating process and estimand

- **Estimand.** Average treatment effect (ATE). $`\theta=E[Y(1)-Y(0)]=E[d(W,X)]`$ in the population before assignment, integrating over the natural law of the measured baseline and outcome proxy.
- **Truth check.** The expectation of $`0.5+3X_1-5X_2`$ is zero. In `L1` the remaining term is $`0.25E[W]`$, with $`E[W]=E_X[0.25+0.25s+0.125p(X)]`$, giving 0.108887115510184. In `L2` the effect is zero.

## Benchmark comparison

- **Output and comparator.** Return a scalar ATE and an optional interval. Compare a fitted proximal outcome bridge that can model the scenario's effect modifiers with measured-baseline regression standardization.
- **Scoring and replication.** The proposed comparison attempts 1,000 independently seeded tables per fixed scenario at each listed sample size (1,000 individuals). Use the same table for each method within a replicate. Report bias and RMSE among finite point estimates and the fraction of missing or invalid estimates over all attempts. For 95% intervals, report coverage and mean length among valid intervals along with the interval failure fraction.

## Materials and access

- **Public materials.** [Sampling and truth package](../../../../dgp-submissions/incoming/contributions_proximal.zip). [Sampler](../../../../dgp-submissions/registry/generators/proximal-qi-2024-linear-itr-v1.py). Source and code retain their respective sharing terms.
- **Reproduction and protected materials.** In an isolated Python/NumPy environment, open `config.json` in `contributions_proximal/proximal-qi-2024-linear-itr-v1` and pass a scenario's parameter dictionary to `generator.generate(config, n=128, seed=1729)` and `truth.truth(config)`. Check the specified columns, 128 rows, finite entries and the corresponding reference above. Keep any held-out tables and evaluation seeds in private review.
