# The total treatment effect with a hidden front-door mediator

## Research question

- **Primary domain.** `proximal`
- **Keywords.** Hidden mediator; Front-door identification; Proxy measurement; Total effect
- **Question and intended use.** Can two proxies for a hidden mediator identify the mean effect of a binary treatment when every directed treatment-to-outcome path passes through that mediator? This is a candidate for benchmark evaluation.
- **Behavior under test.** Assess recovery of the total effect through both the mediator-to-outcome path and the path through the outcome proxy W. Direct substitution of W for the mediator provides a comparison.

## Study design and data source

- **Motivation and references.** The simulation uses the complete front-door model corresponding to Figure 2(b), Section 6 and Appendix C of [Ghassami et al. (2025), *Biometrika*](https://doi.org/10.1093/biomet/asae037). Coefficients come from task 2 with seed 3 in the authors' `run.py`. The manuscript and code differ in the sign convention for the logistic function and in the noise specification. This benchmark follows the [authors' implementation at commit c80bbbe](https://github.com/syanga/hidmed/blob/c80bbbed2ef7f89691e699112efc64771144b650/hidmed/linear_dgp.py) and evaluates the total effect under its sampling law.
- **Population and sampling.** Generate independent individuals at sample sizes 500 and 2,000, with 500 independent replicates per sample size.

## DAG and identification

- **Variables and causal structure.** X is an observed continuous baseline covariate. X_latent is an unobserved common cause of binary treatment A and continuous outcome Y. M is a hidden continuous mediator. W and Z are its continuous outcome-side and treatment-side proxies, respectively.
- **DAG edges.** `X -> A, X_latent -> A, X -> M, A -> M, M -> W, X -> W, M -> Z, X -> Z, A -> Z, X -> Y, X_latent -> Y, M -> Y, W -> Y`
- **Assumptions.** Assume consistency, positivity, independent structural disturbances and the proxy exclusion restrictions encoded in the graph. After appropriate conditioning, there is no unobserved common cause of treatment and mediator or of mediator and outcome. At fixed A and X, the nonzero loadings and additive Gaussian noise make the Gaussian smoothing operator injective on the function class used in the paper. Identification also requires the existence of a bridge. All directed treatment effects pass through M.

## Variables and data-generating process

- **Variables and observed input.** One row per individual. The estimator receives `X`, `A`, `Z`, `W`, `Y`. A takes values 0 or 1. X_latent and M are hidden. The baseline, confounder, mediator, two proxies and outcome take real values. Continuous measurements use simulation units.
- **Draw order and scenarios.** For each individual, independently draw the roots, the Gaussian disturbances and the uniform variate used to sample A. Generate A, then M, then W and Z, then Y. Use 500 independent replicates at each of `n` = 500 and 2,000. Keep the generating law fixed across replicates.

### Structural equations

- **Structural parents.** `X -> A, X_latent -> A, X -> M, A -> M, M -> W, X -> W, M -> Z, X -> Z, A -> Z, X -> Y, X_latent -> Y, M -> Y, W -> Y`

```math
X\sim N(0,1)
```

```math
X_{\mathrm{latent}}\sim N(0,.5)
```

```math
\epsilon_M,\epsilon_W,\epsilon_Z,\epsilon_Y\overset{\mathrm{iid}}{\sim} N(0,.5)
```

```math
\eta_A=-0.21414497600219817X+0.25818094778258888X_{\mathrm{latent}}
```

```math
A\mid X,X_{\mathrm{latent}}\sim\mathrm{Bernoulli}(\mathrm{expit}(\eta_A))
```

```math
M= -0.78465566371734052X+0.94814654446671898A+\epsilon_M
```

```math
W= 0.70118032177947898M+0.64176254088565932X+\epsilon_W
```

```math
\begin{aligned}Z&=-0.83812745099006558M-0.95665072286122244X\\&\quad+0.77942704399544094A+\epsilon_Z\end{aligned}
```

```math
\begin{aligned}Y&=1.0406307370010233X-1.5772008049512447X_{\mathrm{latent}}\\&\quad-0.84741182636423484M-0.60778850420745933W+\epsilon_Y\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`X`$ | Observed baseline | $`X\sim N(0,1)`$. |
| $`X_{\mathrm{latent}}`$ | Latent confounder | $`X_{\mathrm{latent}}\sim N(0,.5)`$. |
| $`\epsilon_M,\epsilon_W,\epsilon_Z,\epsilon_Y`$ | Independent Gaussian innovations | $`\epsilon_M,\epsilon_W,\epsilon_Z,\epsilon_Y\overset{\mathrm{iid}}{\sim} N(0,.5)`$. Each component has the stated variance and is independent of the other exogenous draws. |
| $`\eta_A`$ | Treatment log odds | $`\eta_A=-0.21414497600219817X+0.25818094778258888X_{\mathrm{latent}}`$. |
| $`A\mid X,X_{\mathrm{latent}}`$ | Binary treatment | $`A\mid X,X_{\mathrm{latent}}\sim\mathrm{Bernoulli}(\mathrm{expit}(\eta_A))`$. |
| $`M`$ | Hidden mediator | $`M= -0.78465566371734052X+0.94814654446671898A+\epsilon_M`$. |
| $`W`$ | Outcome-side proxy | $`W= 0.70118032177947898M+0.64176254088565932X+\epsilon_W`$. |
| $`Z`$ | Treatment-side proxy | $`Z=-0.83812745099006558M-0.95665072286122244X`$ $`+0.77942704399544094A+\epsilon_Z`$. |
| $`Y`$ | Continuous outcome | $`Y=1.0406307370010233X-1.5772008049512447X_{\mathrm{latent}}`$ $`-0.84741182636423484M-0.60778850420745933W+\epsilon_Y`$. |
| $`\mathrm{expit}(t)`$ | Inverse logit | $`\mathrm{expit}(t)=(1+\exp(-t))^{-1}`$. Real argument $`t`$. |
| $`a`$ | Intervention value | Use 0 or 1 on the treatment or exposure scale. |
| $`n`$ | Scenario size | 500 independent replicates at each of `n` = 500 and 2,000. Count individuals per table. |
| Fixed parameters | Calibration | Ghassami et al., authors’ complete front-door implementation, task 2. All scenarios use the displayed parameters. |

## Data-generating process and estimand

- **Estimand.** Average treatment effect (ATE). $`\mathbb{E}[Y(1)-Y(0)]`$ is the mean outcome difference in the simulated population under treatment versus no treatment, allowing M and W to respond naturally under each intervention.
- **Truth check.** Multiply the A → M coefficient by the sum of the M → Y coefficient and the product of the M → W and W → Y coefficients. Cross-check this calculation with paired interventions that share exogenous draws, regenerating the downstream variables under each treatment.

## Benchmark comparison

- **Output and comparator.** Compare a proxy-based hidden front-door estimator with a plug-in estimator that substitutes W for the hidden M. Score each estimator on the difference between the two intervention means. Each method receives the same observed inputs and returns one scalar point estimate per replicate, optionally with lower and upper endpoints of a 95% confidence interval.
- **Scoring and replication.** Use 500 independent replicates at each of `n` = 500 and 2,000. Compute bias and root mean squared error against the intervention reference across finite point estimates separately at each size, weighting the two size-specific scores equally in the summary. Count errors, missing estimates and nonfinite estimates as failures out of all attempted replicates. For methods reporting intervals, report coverage and mean length among valid intervals and count missing, nonfinite or reversed intervals separately.

## Materials and access

- **Public materials.** [Ghassami et al. (2025), *Biometrika*](https://doi.org/10.1093/biomet/asae037) and the [authors' implementation at commit c80bbbe](https://github.com/syanga/hidmed/blob/c80bbbed2ef7f89691e699112efc64771144b650/hidmed/linear_dgp.py). Publications and linked code retain their respective sharing terms.
- **Reproduction and protected materials.** In the private review package, open `contributions/proximal-ghassami-2025-hidden-frontdoor-v1/`, install the dependencies with `python -m pip install -r requirements.txt`, then run `python verify.py`. It regenerates the 128-row verification table, checks its columns, finiteness and seed reproducibility, and compares simulated interventions with the analytic reference. Keep the full generator, configurations, evaluation seeds, held-out tables and reference results in private review.
