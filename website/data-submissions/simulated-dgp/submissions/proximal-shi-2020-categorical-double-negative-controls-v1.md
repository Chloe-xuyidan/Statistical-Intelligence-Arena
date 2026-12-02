# Double negative controls with treatment effect modification by a latent confounder

## Research question

- **Primary domain.** `proximal`
- **Keywords.** Double negative controls; Categorical unmeasured confounding; Effect modification; Binary outcome
- **Question and intended use.** Can a binary negative control exposure and outcome correct the crude treatment-group risk difference when the treatment effect varies by latent class? This is a candidate for benchmark evaluation.
- **Behavior under test.** Assess recovery of the marginal risk difference when one latent class has no treatment effect and the other does. The population contrast must average the class-specific effects using the natural class prevalence.

## Study design and data source

- **Motivation and references.** Use the discrete simulation in Section 4 of Shi et al. The paper varies the working models used for estimation while holding the data-generating law fixed. See [Shi et al. (2020), *JRSS Series B*](https://doi.org/10.1111/rssb.12361) and the [open manuscript, Section 4](https://arxiv.org/pdf/1808.04906#page=17).
- **Population and sampling.** Generate 4,000 independent replicates of 2,000 individuals each. Each row describes one independently sampled individual.

## DAG and identification

- **Variables and causal structure.** X1 through X8 are observed baseline covariates and X78 is their specified interaction. X_latent is a binary unobserved baseline confounder. A, Z, W and Y denote binary treatment, negative control exposure, negative control outcome and primary outcome.
- **DAG edges.** `X1 -> A, X2 -> A, X3 -> A, X4 -> A, X5 -> A, X6 -> A, X7 -> X78, X8 -> X78, X7 -> A, X8 -> A, X78 -> A, X_latent -> A, X_latent -> Z, A -> Z, X_latent -> W, X_latent -> Y, A -> Y, X1 -> X_latent, X2 -> X_latent, X3 -> X_latent, X4 -> X_latent, X5 -> X_latent, X6 -> X_latent, X7 -> X_latent, X8 -> X_latent, X78 -> X_latent, X1 -> Z, X2 -> Z, X3 -> Z, X4 -> Z, X5 -> Z, X6 -> Z, X7 -> Z, X8 -> Z, X78 -> Z, X1 -> W, X2 -> W, X3 -> W, X4 -> W, X5 -> W, X6 -> W, X7 -> W, X8 -> W, X78 -> W, X1 -> Y, X2 -> Y, X3 -> Y, X4 -> Y, X5 -> Y, X6 -> Y, X7 -> Y, X8 -> Y, X78 -> Y`
- **Assumptions.** Assume consistency, no interference and treatment positivity given X and X_latent. Conditional on A, X_latent and X, Y is independent of Z. Conditional on X_latent and X, W is independent of A and Z jointly. Within each treatment arm, changing Z from 0 to 1 increases the conditional probability of X_latent = 1 by 0.4(1 + a). Set h(a, w, x) = b(x) + 0.5a(w − b(x)). Its mean given A = a, X_latent = u and X = x is b(x) + 0.25au, the conditional outcome risk.

## Variables and data-generating process

- **Variables and observed input.** One row per individual. The estimator receives `X1`, `X2`, `X3`, `X4`, `X5`, `X6`, `X7`, `X8`, `X78`, `A`, `Z`, `W`, `Y`. X1 through X8 lie in (0, 1) almost surely, as does their specified product X78. The latent class X_latent, treatment, proxies and outcome are binary. The inputs are dimensionless.
- **Draw order and scenarios.** Within an individual, sample the eight covariates, then A, Z and X_latent using the observational factorization. Draw W and Y with independent Bernoulli draws given their parents. For interventions, refactor the same joint cells in causal order (X_latent, A, Z) given X, draw X_latent from its marginal given X, and set A to the intervention level. Use 4,000 independent replicates at `n` = 2,000. Keep the generating law fixed across replicates.

### Structural equations

- **Structural parents.** `X1 -> A, X2 -> A, X3 -> A, X4 -> A, X5 -> A, X6 -> A, X7 -> X78, X8 -> X78, X7 -> A, X8 -> A, X78 -> A, X_latent -> A, X_latent -> Z, A -> Z, X_latent -> W, X_latent -> Y, A -> Y, X1 -> X_latent, X2 -> X_latent, X3 -> X_latent, X4 -> X_latent, X5 -> X_latent, X6 -> X_latent, X7 -> X_latent, X8 -> X_latent, X78 -> X_latent, X1 -> Z, X2 -> Z, X3 -> Z, X4 -> Z, X5 -> Z, X6 -> Z, X7 -> Z, X8 -> Z, X78 -> Z, X1 -> W, X2 -> W, X3 -> W, X4 -> W, X5 -> W, X6 -> W, X7 -> W, X8 -> W, X78 -> W, X1 -> Y, X2 -> Y, X3 -> Y, X4 -> Y, X5 -> Y, X6 -> Y, X7 -> Y, X8 -> Y, X78 -> Y`

```math
X_j\sim\mathrm{Unif}(0,1)
```

```math
X_{78}=X_7X_8
```

```math
s=\sum_{j=1}^8X_j
```

```math
p=\mathrm{expit}(-.01-.01(s-20X_{78}))
```

```math
q_a=\mathrm{expit}(-.01-.2a-.01(s-20X_{78}))
```

```math
b=\mathrm{expit}(-1-.1(s+X_{78}))
```

```math
r_{az}=0.4(1+a)z
```

```math
A\mid X\sim\mathrm{Bernoulli}(p)
```

```math
Z\mid A=a,X\sim\mathrm{Bernoulli}(q_a)
```

```math
X_{\mathrm{latent}}\mid A=a,Z=z,X\sim\mathrm{Bernoulli}(r_{az})
```

```math
W\mid X_{\mathrm{latent}}=u,X\sim\mathrm{Bernoulli}(b+.5u)
```

```math
Y\mid A=a,X_{\mathrm{latent}}=u,X\sim\mathrm{Bernoulli}(b+.25au)
```

```math
f_{azu}=p^a(1-p)^{1-a}q_a^z(1-q_a)^{1-z}r_{az}^u(1-r_{az})^{1-u}
```

```math
\Pr(X_{\mathrm{latent}}=1\mid X)=.4(1-p)q_0+.8pq_1
```

```math
\Pr(A=a\mid X_{\mathrm{latent}}=u,X)=\frac{\sum_{z=0}^1 f_{azu}}{\sum_{a^\prime=0}^1\sum_{z=0}^1 f_{a^\prime zu}}
```

```math
\Pr(Z=z\mid A=a,X_{\mathrm{latent}}=u,X)=\frac{f_{azu}}{\sum_{z^\prime=0}^1 f_{az^\prime u}}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`X_j`$ | Independent baseline covariate | $`X_j\sim\mathrm{Unif}(0,1)`$. Coordinate $`j=1,\ldots,8`$. |
| $`X_{78}`$ | Observed interaction | $`X_{78}=X_7X_8`$. |
| $`s`$ | Covariate sum | $`s=\sum_{j=1}^8X_j`$. |
| $`p`$ | Treatment probability given X | $`p=\mathrm{expit}(-.01-.01(s-20X_{78}))`$. |
| $`q_a`$ | Exposure proxy probability given A and X | $`q_a=\mathrm{expit}(-.01-.2a-.01(s-20X_{78}))`$. |
| $`b`$ | Baseline response probability | $`b=\mathrm{expit}(-1-.1(s+X_{78}))`$. |
| $`r_{az}`$ | Posterior latent-class probability | $`r_{az}=0.4(1+a)z`$. |
| $`A\mid X`$ | Observed treatment | $`A\mid X\sim\mathrm{Bernoulli}(p)`$. |
| $`Z\mid A=a,X`$ | Observed negative control exposure | $`Z\mid A=a,X\sim\mathrm{Bernoulli}(q_a)`$. |
| $`X_{\mathrm{latent}}\mid A=a,Z=z,X`$ | Latent class in the observational sampler | $`X_{\mathrm{latent}}\mid A=a,Z=z,X\sim\mathrm{Bernoulli}(r_{az})`$. |
| $`W\mid X_{\mathrm{latent}}=u,X`$ | Negative control outcome | $`W\mid X_{\mathrm{latent}}=u,X\sim\mathrm{Bernoulli}(b+.5u)`$. |
| $`Y\mid A=a,X_{\mathrm{latent}}=u,X`$ | Binary primary outcome | $`Y\mid A=a,X_{\mathrm{latent}}=u,X\sim\mathrm{Bernoulli}(b+.25au)`$. |
| $`f_{azu}`$ | Joint cell probability given X | $`f_{azu}=p^a(1-p)^{1-a}q_a^z(1-q_a)^{1-z}r_{az}^u(1-r_{az})^{1-u}`$. Use the Bernoulli mass convention $`0^0=1`$. |
| $`\Pr(X_{\mathrm{latent}}=1\mid X)`$ | Pre-intervention latent-class probability | $`\Pr(X_{\mathrm{latent}}=1\mid X)=.4(1-p)q_0+.8pq_1`$. |
| $`\Pr(A=a\mid X_{\mathrm{latent}}=u,X)`$ | Treatment mass in causal order | $`\Pr(A=a\mid X_{\mathrm{latent}}=u,X)=\frac{\sum_{z=0}^1 f_{azu}}{\sum_{a^\prime=0}^1\sum_{z=0}^1 f_{a^\prime zu}}`$. Normalize the joint cells at the specified latent class. |
| $`\Pr(Z=z\mid A=a,X_{\mathrm{latent}}=u,X)`$ | Proxy mass in causal order | $`\Pr(Z=z\mid A=a,X_{\mathrm{latent}}=u,X)=\frac{f_{azu}}{\sum_{z^\prime=0}^1 f_{az^\prime u}}`$. Use strata with positive denominator. Primed indices sum over the two levels. |
| $`a,z,u,w,x`$ | Realizations | Binary values of A, Z, X_latent and W, and baseline vector $`x`$. |
| $`h(a,w,x)`$ | Outcome bridge | $`h(a,w,x)=b+.5a(w-b)`$. Evaluate $`b`$ at $`x`$. |
| $`\mathrm{expit}(t)`$ | Inverse logit | $`\mathrm{expit}(t)=(1+\exp(-t))^{-1}`$. Real argument $`t`$. |
| $`n`$ | Scenario size | 4,000 independent replicates at `n` = 2,000. Count individuals per table. |
| Fixed parameters | Calibration | Shi et al., Section 4 discrete simulation. All scenarios use the displayed parameters. |

## Data-generating process and estimand

- **Estimand.** Average treatment effect (ATE) on the risk-difference scale. $`\mathbb{E}[Y(1)-Y(0)]=\Pr(Y(1)=1)-\Pr(Y(0)=1)`$, comparing treatment with no treatment over the joint baseline distribution of X and X_latent.
- **Truth check.** Weight the conditional risk difference by the latent-class probabilities given X, then integrate over X. Use the Irwin–Hall density for the sum of the first six uniform covariates and Gauss–Legendre quadrature over each unit interval and the two remaining coordinates. Independently draw X_latent given X and simulate binary outcomes at both treatment settings.

## Benchmark comparison

- **Output and comparator.** Compare the double negative control adjustment from Section 4 with the unadjusted difference in treatment-group risks. Evaluate both against the population risk difference on the same simulated tables. Each method receives the same observed inputs and returns one scalar point estimate per replicate, optionally with lower and upper endpoints of a 95% confidence interval.
- **Scoring and replication.** Use 4,000 independent replicates at `n` = 2,000. Compute bias and root mean squared error against the intervention reference across finite point estimates at this size. Count errors, missing estimates and nonfinite estimates as failures out of all attempted replicates. For methods reporting intervals, report coverage and mean length among valid intervals and count missing, nonfinite or reversed intervals separately.

## Materials and access

- **Public materials.** [Shi et al. (2020), *JRSS Series B*](https://doi.org/10.1111/rssb.12361) and the [open manuscript, Section 4](https://arxiv.org/pdf/1808.04906#page=17). Publications and linked code retain their respective sharing terms.
- **Reproduction and protected materials.** In the private review package, open `contributions/proximal-shi-2020-categorical-double-negative-controls-v1/`, install the dependencies with `python -m pip install -r requirements.txt`, then run `python verify.py`. It regenerates the 128-row verification table, checks its columns, finiteness and seed reproducibility, and compares simulated interventions with the analytic reference. Keep the full generator, configurations, evaluation seeds, held-out tables and reference results in private review.
