# Natural direct effect with proximal mediation and Gaussian proxies

## Research question

- **Primary domain.** `proximal`
- **Keywords.** Natural direct effect; Mediation; Gaussian proxies; Latent confounding
- **Question and intended use.** Can a proximal mediation estimator recover the population natural direct effect when the observed mediator and outcome share an unmeasured baseline cause?
- **Behavior under test.** Recover the direct treatment shift while intervening on the mediator at its untreated potential value.

## Study design and data source

- **Motivation and references.** [Dukes, Shpitser and Tchetgen Tchetgen (2023), *Proximal Mediation Analysis*](https://doi.org/10.1093/biomet/asad015), Section 4, first simulation experiment. The sampler completes the joint law using independent post-baseline disturbances and retains the stated joint baseline covariance.
- **Population and sampling.** Independent individuals, each drawn from the same setting `original`. The mediator is measured once between treatment assignment and outcome.

## DAG and identification

- **Variables and causal structure.** The joint root $`B=(X_1,X_2,X_L)`$ groups the correlated measured and hidden baseline variables. Its arrows summarize dependencies on the relevant coordinates. The treatment affects the mediator and outcome, and the outcome proxy also enters the outcome equation.
- **DAG edges.** `B -> A, B -> Z, B -> W, B -> M, B -> Y, A -> Z, A -> M, A -> Y, W -> Y, M -> Y`
- **Assumptions.** Use consistency and no interference. The structural errors support latent treatment and mediator exchangeability and the cross-world relation required for the nested intervention. The treatment and outcome proxies obey the proximal mediation exclusions conditional on the appropriate latent baseline and treatment and mediator variables. Identification uses treatment and mediator support, proxy completeness and the existence of outcome and nested bridges.

```mermaid
flowchart LR
  B["B (joint measured and latent baseline)"]
  A["A (treatment)"]
  Z["Z (treatment proxy)"]
  W["W (outcome proxy)"]
  M["M (mediator)"]
  Y["Y (outcome)"]
  B --> A
  B --> Z
  B --> W
  B --> M
  B --> Y
  A --> Z
  A --> M
  A --> Y
  W --> Y
  M --> Y
```

## Variables and data-generating process

- **Variables and observed input.** One row per person with `X1, X2, A, Z, W, M, Y`. The observed treatment is binary. Other observed variables are real-valued. The latent coordinate $`X_L`$ is internal.
- **Draw order and scenarios.** Draw the joint baseline, assign treatment, form the two proxies and mediator, then compute the outcome. Draw one independent disturbance for each non-baseline stochastic node conditional on its parents.

### Structural equations

- **Structural parents.** `B -> A, B -> Z, B -> W, B -> M, B -> Y, A -> Z, A -> M, A -> Y, W -> Y, M -> Y`

```math
\begin{aligned}
B=(X_1,X_2,X_L)^\top &\sim N_3\left(
  \begin{pmatrix}0.25\\0.25\\0\end{pmatrix},
  \begin{pmatrix}0.25&0&0.05\\0&0.25&0.05\\0.05&0.05&1\end{pmatrix}\right),\qquad
s=X_1+X_2,\\
\sigma(v)&=\{1+\exp(-v)\}^{-1},\qquad
A\mid B\sim\mathrm{Bernoulli}\{\sigma(-0.5s-0.4X_L)\},\\
Z&=0.2-0.52A+0.2s-X_L+\epsilon_Z,\\
W&=0.3+0.2s-0.6X_L+\epsilon_W,\\
M&=-0.3A-0.5s+0.4X_L+\epsilon_M,\\
Y&=2+2A+M+2W-s-X_L+\epsilon_Y,\\
\epsilon_Z,\epsilon_W,\epsilon_M&\stackrel{\mathrm{iid}}{\sim} N(0,1),\qquad \epsilon_Y\sim N(0,2^2).
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`B,X_1,X_2,X_L,s`$ | Joint baseline, observed coordinates, unobserved coordinate and observed sum | The displayed covariance is shared across rows, with independent draws and $`s=X_1+X_2`$. |
| $`A,a,\sigma`$ | Binary treatment, intervention and logistic link | $`a\in\{0,1\}`$ and $`\sigma(v)=1/(1+\exp(-v))`$. |
| $`Z,W,M`$ | Treatment proxy, outcome proxy and mediator | Real-valued with means $`0.2-0.52A+0.2s-X_L`$, $`0.3+0.2s-0.6X_L`$ and $`-0.3A-0.5s+0.4X_L`$, respectively. |
| $`Y`$ | Observed outcome | Continuous with conditional mean $`2+2A+M+2W-s-X_L`$. |
| $`\epsilon_Z,\epsilon_W,\epsilon_M,\epsilon_Y`$ | Structural disturbances | Mutually independent and independent of treatment-assignment randomness and baseline. Standard deviations are 1, 1, 1 and 2, respectively. |

## Data-generating process and estimand

- **Estimand.** Natural direct effect (NDE). $`E[Y(1,M(0))-Y(0,M(0))]`$ on the outcome scale in the source population, using each person's untreated potential mediator in both terms.
- **Truth check.** Both terms use the same untreated mediator, baseline, outcome proxy and structural errors. The direct coefficient of treatment is 2. As auxiliary checks, the natural indirect effect is −0.3 and the total effect is 1.7.

## Benchmark comparison

- **Output and comparator.** Return a scalar NDE and an optional interval. Compare a proximal mediation bridge estimator with measured-baseline mediation regression using the same columns.
- **Scoring and replication.** The proposed comparison attempts 1,000 independently seeded tables per fixed scenario at each listed sample size (1,000 individuals). Use the same table for each method within a replicate. Report bias and RMSE among finite point estimates and the fraction of missing or invalid estimates over all attempts. For 95% intervals, report coverage and mean length among valid intervals along with the interval failure fraction.

## Materials and access

- **Public materials.** [Sampling and truth package](../../../../dgp-submissions/incoming/proximal-dukes-2023-03-03-mediation-v1.zip), [Matching implementation package](../../../../dgp-submissions/incoming/contributions_proximal.zip). [Sampler](../../../../dgp-submissions/registry/generators/proximal-dukes-2023-03-03-mediation-v1.py), [Matching sampler](../../../../dgp-submissions/registry/generators/proximal-dukes-2023-mediation-v1.py). Source and code retain their respective sharing terms.
- **Reproduction and protected materials.** In an isolated Python/NumPy environment, open `config.json` in the package root and `contributions_proximal/proximal-dukes-2023-mediation-v1` and pass a scenario's parameter dictionary to `generator.generate(config, n=128, seed=1729)` and `truth.truth(config)`. Check the specified columns, 128 rows, finite entries and the corresponding reference above. Keep any held-out tables and evaluation seeds in private review.
