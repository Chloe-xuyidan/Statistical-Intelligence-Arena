# Test-negative design with continuous confounding and negative controls

## Research question

- **Primary domain.** `proximal`
- **Keywords.** Double negative controls; Outcome-dependent selection; Continuous proxies; Log risk ratio
- **Question and intended use.** Can double negative controls recover a causal log risk ratio when the selected test-negative sample carries continuous, noisy measurements of latent healthcare-seeking behavior?
- **Behavior under test.** Recover the common causal log risk ratio when treatment proxy, outcome risk and selection depend differently on the measured and unmeasured baseline.

## Study design and data source

- **Motivation and references.** [Li et al. (2024), *Double Negative Control Inference in Test-Negative Design Studies of Vaccine Effectiveness*](https://doi.org/10.1080/01621459.2023.2220935), supplement Section I, Table S.1, continuous block. The design fixes the baseline log risk and retains each of the four treatment effects.
- **Population and sampling.** Candidates are independent source-population individuals. The sampler takes the first requested number of individuals with $`S=1`$. Table S.1 examines source-population draws with a random selected count. Here the selected count is fixed and used as the sample size.

## DAG and identification

- **Variables and causal structure.** The measured and latent baseline variables influence assignment, proxies, both illness indicators and selection. Infection and other illness govern eligibility. The treatment proxy responds to treatment.
- **DAG edges.** `X -> A, X_latent -> A, X -> Z, X_latent -> Z, A -> Z, X -> W, X_latent -> W, A -> Y, X -> Y, X_latent -> Y, X -> D, X_latent -> D, X -> S, X_latent -> S, Y -> S, D -> S`
- **Assumptions.** Use consistency, no interference, latent treatment exchangeability and treatment positivity before selection. Identification uses conditional negative-control restrictions, proxy relevance and a treatment-confounding bridge. Among cases, selection has no direct treatment dependence given the baseline. The estimator that learns the bridge from selected controls uses a rare-disease approximation. In the continuous design, the outcome proxy and treatment proxy have conditionally independent Gaussian disturbances and nonzero latent loadings.

```mermaid
flowchart LR
  X["X (observed baseline)"]
  X_latent["X_latent (latent healthcare-seeking behavior)"]
  Z["Z (negative-control exposure)"]
  A["A (vaccination)"]
  Y["Y (infection)"]
  W["W (negative-control outcome)"]
  D["D (other illness)"]
  S["S (study selection)"]
  X --> A
  X_latent --> A
  X --> Z
  X_latent --> Z
  A --> Z
  X --> W
  X_latent --> W
  A --> Y
  X --> Y
  X_latent --> Y
  X --> D
  X_latent --> D
  X --> S
  X_latent --> S
  Y --> S
  D --> S
```

## Variables and data-generating process

- **Variables and observed input.** One selected person per row with `X, A, Z, W, Y`. $`X`$ is bounded between 0 and 1, the proxies are real-valued and treatment and outcome are binary. The latent baseline, other illness and selection mechanism are internal.
- **Draw order and scenarios.** Draw measured and latent baselines, assign treatment and draw the Gaussian proxies conditional on their parents. Use fresh independent randomness for the disease, other-illness and selection draws. Retain candidates with $`S=1`$ until exactly 1,000 selected individuals are collected for each benchmark table. The sampler checks probabilities and returns an error if it cannot fill the table within 100 million candidates.

### Structural equations

- **Structural parents.** `X -> A, X_latent -> A, X -> Z, X_latent -> Z, A -> Z, X -> W, X_latent -> W, A -> Y, X -> Y, X_latent -> Y, X -> D, X_latent -> D, X -> S, X_latent -> S, Y -> S, D -> S`

```math
\begin{aligned}
X,X_L &\stackrel{\mathrm{iid}}{\sim}\mathrm{Uniform}(0,1),\qquad \sigma(v)=\{1+\exp(-v)\}^{-1},\\
A\mid X,X_L &\sim\mathrm{Bernoulli}\{\sigma(-1+X_L+0.25X)\},\\
Z &=0.25A+0.25X+5X_L+\epsilon_Z,\qquad
W=0.25X+2X_L+\epsilon_W,\\
\epsilon_Z,\epsilon_W &\stackrel{\mathrm{iid}}{\sim}N(0,0.25^2),\\
Y\mid A,X,X_L &\sim\mathrm{Bernoulli}\{\exp(\eta_0+\beta A-2X_L-0.25X-0.75XX_L)\},\\
D\mid X,X_L &\sim\mathrm{Bernoulli}\{\exp(-4.605+0.25X-0.2X_L)\},\\
S\mid Y,D,X,X_L &\sim\mathrm{Bernoulli}\{\max(Y,D)\sigma(-1.4+0.5X+2X_L+XX_L)\}.
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`X,X_L`$ | Measured and unmeasured baseline | Independent uniforms on $`[0,1]`$. |
| $`Z,W,\epsilon_Z,\epsilon_W`$ | Real-valued negative controls and disturbances | Conditional proxy means are $`0.25A+0.25X+5X_L`$ and $`0.25X+2X_L`$. Errors are independent centered normals of SD $`0.25`$, independent of baseline and Bernoulli draws. |
| $`\sigma(v)`$ | Logistic link | $`1/(1+\exp(-v))`$. |
| $`A,a,Y,Y(a)`$ | Treatment, assigned value, observed and potential outcome | Treatment and outcome are binary. Take $`a\in\{0,1\}`$ as the fixed treatment in the displayed outcome risk law. |
| $`\eta_0,\beta`$ | Baseline log risk and common causal log risk ratio | $`\eta_0=\log(0.01)`$. Use the reference log risk ratio in the table below for the value of beta. |
| $`D,S`$ | Other illness and selection indicators | Binary and internal. Only selected candidate rows enter the table. |
| $`\max,\exp,\log`$ | Functions | Maximum, exponential and natural logarithm. |

All four configurations use the displayed equations with $`\eta_0=\log(0.01)`$. Only the treatment coefficient $`\beta`$ in the disease log risk changes. Its value is the reference log risk ratio below.

| Configuration | Source-population risk ratio | Selected rows | Reference log risk ratio |
| --- | ---: | ---: | --- |
| `table-eta001-rr020` | 0.2 | 1,000 | $`\log(0.2)`$ |
| `table-eta001-rr050` | 0.5 | 1,000 | $`\log(0.5)`$ |
| `table-eta001-rr070` | 0.7 | 1,000 | $`\log(0.7)`$ |
| `table-eta001-rr100` | 1 | 1,000 | $`0`$ |

## Data-generating process and estimand

- **Estimand.** Marginal causal log risk ratio (log RR). $`\beta=\log\{E[Y(1)]/E[Y(0)]\}`$ compares the risks under universal vaccination and no vaccination in the source population before selection.
- **Truth check.** Pointwise multiplication by $`\exp(\beta)`$ implies the same multiplier after integrating over the source baseline. The four references are $`\log(0.2),\log(0.5),\log(0.7),0`$. Two-dimensional Gauss–Legendre integration over the independent baseline coordinates verifies the same contrast.

## Benchmark comparison

- **Output and comparator.** Report the source-population log risk ratio and an optional interval. Compare the double negative-control bridge estimator with selected-sample logistic regression on treatment and available baseline covariates as a diagnostic for selection and unmeasured confounding.
- **Scoring and replication.** The proposed comparison attempts 1,000 independently seeded tables per fixed scenario at each listed sample size (1,000 selected individuals). Use the same table for each method within a replicate. Report bias and RMSE among finite point estimates and the fraction of missing or invalid estimates over all attempts. For 95% intervals, report coverage and mean length among valid intervals along with the interval failure fraction.

## Materials and access

- **Public materials.** [Sampling and truth package](../../../../dgp-submissions/incoming/proximal-li-2023-07-10-continuous-tnd-v1.zip). [Sampler](../../../../dgp-submissions/registry/generators/proximal-li-2023-07-10-continuous-tnd-v1.py). Source and code retain their respective sharing terms.
- **Reproduction and protected materials.** In an isolated Python/NumPy environment, open `config.json` in the package root and pass a scenario's parameter dictionary to `generator.generate(config, n=128, seed=1729)` and `truth.truth(config)`. Check the specified columns, 128 rows, finite entries and the corresponding reference above. Keep any held-out tables and evaluation seeds in private review.
