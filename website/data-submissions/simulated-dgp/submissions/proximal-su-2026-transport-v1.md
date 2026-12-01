# Proximal transport with latent effect modifiers

## Research question

- **Primary domain.** `proximal`
- **Keywords.** Proximal transport; Source randomization; Latent effect modification; Trial selection
- **Question and intended use.** Can proxies recover a source-trial treatment effect standardized to a second trial's population when trial selection depends on unmeasured effect modifiers?
- **Behavior under test.** Recover the transported effect when an adjustment proxy is available in both trials and a reweighting proxy is available in the source trial.

## Study design and data source

- **Motivation and references.** [Su et al. (2026), *Proximal Indirect Comparison*](https://doi.org/10.1093/biomet/asaf044), Section 5.1 and supplement S4.1 of the [versioned manuscript](https://arxiv.org/abs/2405.10773v2). The sampler uses the source-only data mask with explicit products in the output. The population contrast conditions on target trial membership.
- **Population and sampling.** Independent people sampled from the pooled population. Trial membership is drawn from the baseline-dependent selection probability, so the group sizes vary across tables.

## DAG and identification

- **Variables and causal structure.** The latent and measured baseline variables drive trial selection and both proxies. Realized outcome and treatment and reweighting proxy measurements are available only in the source. The graph shows candidate source variables before applying the membership mask.
- **DAG edges.** `V -> X, X -> S, X_latent -> S, X -> Z, X_latent -> Z, X -> W, X_latent -> W, X -> Y, X_latent -> Y, A -> Y, W -> Y, S -> SA, A -> SA, S -> SZ, Z -> SZ, S -> SY, Y -> SY`
- **Assumptions.** Treatment is randomized in the source. Consistency and no interference apply. The conditional effect transports given the baseline and latent effect modifiers, membership has overlap given these variables, and the adjustment proxy's conditional law is stable across trials. Identification uses the source reweighting proxy exclusion and the relevant bridge and completeness conditions.

```mermaid
flowchart LR
  V["V (Gaussian copula draw)"]
  X["X (measured baseline)"]
  X_latent["X_latent (unmeasured effect modifiers)"]
  S["S (trial indicator)"]
  A["A (source treatment)"]
  Z["Z (source reweighting proxy)"]
  W["W (shared adjustment proxy)"]
  Y["Y (source outcome)"]
  SA["SA (masked treatment)"]
  SZ["SZ (masked reweighting proxy)"]
  SY["SY (masked outcome)"]
  V --> X
  X --> S
  X_latent --> S
  X --> Z
  X_latent --> Z
  X --> W
  X_latent --> W
  X --> Y
  X_latent --> Y
  A --> Y
  W --> Y
  S --> SA
  A --> SA
  S --> SZ
  Z --> SZ
  S --> SY
  Y --> SY
```

## Variables and data-generating process

- **Variables and observed input.** One row per person with `X1, X2, X3, W1, W2, W3, SZ1, SZ2, SZ3, S, SA, SY`. Membership and masked treatment are binary. In target rows, masked treatment, reweighting proxy and outcome entries are structural zeros. Estimators use `S` to distinguish measurement status.
- **Draw order and scenarios.** Draw the Gaussian copula vector and the independent latent modifier coordinates, then trial membership. Draw the candidate source treatment and reweighting proxy and the shared adjustment proxy, form the candidate source outcome and apply the mask. Use `original`.

### Structural equations

- **Structural parents.** `V -> X, X -> S, X_latent -> S, X -> Z, X_latent -> Z, X -> W, X_latent -> W, X -> Y, X_latent -> Y, A -> Y, W -> Y, S -> SA, A -> SA, S -> SZ, Z -> SZ, S -> SY, Y -> SY`

```math
\begin{aligned}
V&\sim N_3(0,\Sigma_X),\qquad
\Sigma_X=\begin{pmatrix}1&0.25&0.25\\0.25&1&0.25\\0.25&0.25&1\end{pmatrix},
\qquad X_j=\Phi(V_j),\\
X_{Lj}&\stackrel{\mathrm{iid}}{\sim}\mathrm{Uniform}(-1,0),\qquad X_L\perp V,\qquad
s_X=\sum_{j=1}^3X_j,\quad s_L=\sum_{j=1}^3X_{Lj},\\
\sigma(v)&=\{1+\exp(-v)\}^{-1},\qquad p_S=\sigma(-0.625+0.5s_X+0.5s_L),\qquad
S\mid X,X_L\sim\mathrm{Bernoulli}(p_S),\\
A&\sim\mathrm{Bernoulli}(0.5),\qquad A\perp(S,X,X_L),\\
Z&=X_L+X+\epsilon_Z,\qquad W=X_L+X+\epsilon_W,\qquad s_W=\sum_{j=1}^3 W_j,\\
Y&=0.5+s_L+s_X+s_W+A(-1+s_L+s_W)+\epsilon_Y,\\
(SA,SZ,SY)&=(S\cdot A,S\cdot Z,S\cdot Y).
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`V,\Sigma_X,X_j,X,\Phi,j`$ | Copula draw and observed coordinates | $`j=1,2,3`$. The copula covariance is displayed. Transform each coordinate using the standard normal CDF $`\Phi`$. |
| $`X_{Lj},X_L,s_X,s_L,s_W`$ | Latent coordinates, and baseline, latent and adjustment-proxy sums | Three independent uniform latent coordinates on $`[-1,0]`$, independent of the measured baseline. The sums are across the three dimensions. |
| $`S,p_S,\sigma(v)`$ | Trial indicator, selection probability and logistic link | $`S=1`$ is source and $`S=0`$ is target. $`p_S=1/\{1+\exp(0.625-0.5s_X-0.5s_L)\}`$. |
| $`A,a,Y`$ | Treatment, intervention and continuous outcome | $`a\in\{0,1\}`$ and assignment probability is $`1/2`$. Conditional outcome arm means are $`0.5+s_L+s_X+s_W`$ and $`-0.5+2s_L+s_X+2s_W`$. |
| $`Z,W,SA,SZ,SY`$ | Candidate reweighting and shared adjustment proxies and masked columns | Each three-vector has conditional mean $`X_L+X`$. The source-only columns are the products with $`S`$ shown above. |
| $`\epsilon_Z,\epsilon_W,\epsilon_Y`$ | Independent Gaussian disturbances | Independent across people and nodes, and independent of the baseline and assignment randomness. Proxy error covariances are $`0.25I_3`$ and outcome error variance is $`0.25`$. |

## Data-generating process and estimand

- **Estimand.** Transported target population average treatment effect (ATE). $`E\big[E[Y\mid A=1,X,X_L,S=1]-E[Y\mid A=0,X,X_L,S=1]\mid S=0\big]`$ on the continuous outcome scale.
- **Truth check.** The conditional arm contrast after integrating over $`W`$ is $`-1+2s_L+s_X`$. Average it against the pooled law with weights $`1-p_S`$, dividing by $`E[1-p_S]`$. Gauss–Hermite integration for the Gaussian copula and piecewise Gauss–Legendre integration for the sum of uniform coordinates yield −2.648995425901970.

## Benchmark comparison

- **Output and comparator.** Return the target-trial contrast and an optional interval. Compare the source’s outcome-bridge, participation-odds-bridge and doubly robust estimators. Use measured-baseline standardization as a comparison. All estimators receive the same masked table.
- **Scoring and replication.** For independently generated replicate tables, report bias, RMSE and the fraction of attempted fits that fail. For submitted intervals, report nominal 95% coverage and mean length among valid intervals and include the valid interval count. Use the same replicate tables for all methods and report each sampling size and scenario separately. The source compares the correctly specified and misspecified bridge fits on 1,000 replicate tables at each sample size of 1,000 and 2,000. These are choices for the estimation analysis.

## Materials and access

- **Public materials.** [Sampling and truth package](../../../../dgp-submissions/incoming/contributions_proximal.zip). [Sampler](../../../../dgp-submissions/registry/generators/proximal-su-2026-transport-v1.py). Source and code retain their respective sharing terms.
- **Reproduction and protected materials.** In an isolated Python/NumPy environment, open `config.json` in `contributions_proximal/proximal-su-2026-transport-v1` and pass a scenario's parameter dictionary to `generator.generate(config, n=128, seed=1729)` and `truth.truth(config)`. Check the specified columns, 128 rows, finite entries and the corresponding reference above. Keep any held-out tables and evaluation seeds in private review.
