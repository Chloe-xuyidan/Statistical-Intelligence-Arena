# Two-visit treatment effects under violations of proxy exclusion

## Research question

- **Primary domain.** `proximal`
- **Keywords.** Longitudinal treatment; Proxy exclusion violation; Time-varying confounding; Sensitivity analysis
- **Question and intended use.** How sensitive are longitudinal proximal estimators to moderate violations of proxy exclusion at both treatment visits? This is a candidate for benchmark evaluation.
- **Behavior under test.** Measure bias and interval coverage against the intervention contrast when exposure proxies directly affect the terminal outcome and the outcome proxies. These paths invalidate the usual proximal identification guarantee.

## Study design and data source

- **Motivation and references.** Use the moderate-violation parameter setting in Appendix F.3, Table 5. See [Ying et al. (2023), *JRSS Series B*](https://doi.org/10.1093/jrsssb/qkad020) and the [open manuscript, Appendix F.3, Table 5](https://arxiv.org/pdf/2109.07030#page=56). The catalog proposal based on Appendix F.1 uses treatments as parents of exposure proxies and excludes direct exposure-proxy effects from the terminal outcome. In this Appendix F.3 design, both exposure proxies directly affect Y with coefficient −0.05. Z₀ also affects W₀ and W₁, Z₁ affects W₁, and the W history enters treatment assignment.
- **Population and sampling.** Generate 1,000 independent replicates of 4,000 individuals each. Each individual contributes two treatment visits and a terminal outcome.

## DAG and identification

- **Variables and causal structure.** At visits 0 and 1, X0 and X1 are observed covariates, X_latent0 and X_latent1 are unobserved confounders, Z0 and Z1 are exposure proxies, W0 and W1 are outcome proxies, and A0 and A1 are binary treatments. Y is the continuous terminal outcome. Covariates and proxies are continuous.
- **DAG edges.** `X0 -> Z0, X_latent0 -> Z0, X0 -> W0, X_latent0 -> W0, Z0 -> W0, X0 -> A0, X_latent0 -> A0, W0 -> A0, X0 -> X1, A0 -> X1, X_latent0 -> X_latent1, A0 -> X_latent1, X0 -> Z1, X1 -> Z1, X_latent0 -> Z1, X_latent1 -> Z1, X0 -> W1, X1 -> W1, X_latent0 -> W1, X_latent1 -> W1, Z0 -> W1, Z1 -> W1, A0 -> A1, X0 -> A1, X1 -> A1, X_latent0 -> A1, X_latent1 -> A1, W0 -> A1, W1 -> A1, A0 -> Y, A1 -> Y, X0 -> Y, X1 -> Y, X_latent0 -> Y, X_latent1 -> Y, Z0 -> Y, Z1 -> Y`
- **Assumptions.** Sample independent individuals with no interference and generate each variable in the temporal order below. The logistic assignment probabilities lie strictly between 0 and 1. Direct effects from Z to W and Y, together with the use of W in treatment assignment, violate the sequential proxy restrictions. The benchmark measures how proximal estimators behave under that violation. The intervention reference is computed from the specified generating equations.

## Variables and data-generating process

- **Variables and observed input.** One row per individual containing both visits and the terminal outcome. The estimator receives `X0`, `Z0`, `W0`, `A0`, `X1`, `Z1`, `W1`, `A1`, `Y`. The two hidden confounders X_latent0 and X_latent1, observed covariates, proxies and terminal outcome take real values. Both treatments are coded 0 or 1. Continuous measurements use simulation units.
- **Draw order and scenarios.** Within each individual, follow visit order. Draw the baseline covariate and confounder, Z0, W0 and A0, then the follow-up covariate and confounder, Z1, W1, A1 and the terminal outcome. Each treatment has an independent Bernoulli draw. Use 1,000 independent replicates at `n` = 4,000. Keep the generating law fixed across replicates.

### Structural equations

- **Structural parents.** `X0 -> Z0, X_latent0 -> Z0, X0 -> W0, X_latent0 -> W0, Z0 -> W0, X0 -> A0, X_latent0 -> A0, W0 -> A0, X0 -> X1, A0 -> X1, X_latent0 -> X_latent1, A0 -> X_latent1, X0 -> Z1, X1 -> Z1, X_latent0 -> Z1, X_latent1 -> Z1, X0 -> W1, X1 -> W1, X_latent0 -> W1, X_latent1 -> W1, Z0 -> W1, Z1 -> W1, A0 -> A1, X0 -> A1, X1 -> A1, X_latent0 -> A1, X_latent1 -> A1, W0 -> A1, W1 -> A1, A0 -> Y, A1 -> Y, X0 -> Y, X1 -> Y, X_latent0 -> Y, X_latent1 -> Y, Z0 -> Y, Z1 -> Y`

```math
\epsilon_{X0},\epsilon_{L0},\epsilon_{Z0},\epsilon_{W0}\overset{\mathrm{iid}}{\sim} N(0,0.5^2)
```

```math
\epsilon_{X1},\epsilon_{L1},\epsilon_{Z1},\epsilon_{W1},\epsilon_Y\overset{\mathrm{iid}}{\sim} N(0,0.5^2)
```

```math
X_0=-.35+\epsilon_{X0}
```

```math
X_{\mathrm{latent},0}=.35+\epsilon_{L0}
```

```math
Z_0=.2+.5X_0+.75X_{\mathrm{latent},0}+\epsilon_{Z0}
```

```math
W_0=.2+.5X_0-.75X_{\mathrm{latent},0}-.07Z_0+\epsilon_{W0}
```

```math
\Pr(A_0=1\mid\mathrm{pa}(A_0))=\mathrm{expit}(-.5+.2X_0+.25X_{\mathrm{latent},0}+.1W_0)
```

```math
X_1=.2+.7A_0+.7X_0+\epsilon_{X1}
```

```math
X_{\mathrm{latent},1}=.2+.7A_0+.7X_{\mathrm{latent},0}+\epsilon_{L1}
```

```math
C_X=X_0+X_1
```

```math
C_L=X_{\mathrm{latent},0}+X_{\mathrm{latent},1}
```

```math
Z_1=.2+.5C_X-.75C_L+\epsilon_{Z1}
```

```math
W_1=.35+.2C_X-.7C_L-.07Z_0-.07Z_1+\epsilon_{W1}
```

```math
\Pr(A_1=1\mid\mathrm{pa}(A_1))=\mathrm{expit}(-.5+.5A_0+.15C_X+.25C_L-.1W_0+.1W_1)
```

```math
Y=-1.3+A_1+1.14A_0+.5X_1-.7X_{\mathrm{latent},1}+.2X_0-.7X_{\mathrm{latent},0}-.05Z_0-.05Z_1+\epsilon_Y
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`\epsilon_{X0},\epsilon_{L0},\epsilon_{Z0},\epsilon_{W0}`$ | Independent Gaussian innovations | $`\epsilon_{X0},\epsilon_{L0},\epsilon_{Z0},\epsilon_{W0}\overset{\mathrm{iid}}{\sim} N(0,0.5^2)`$. Each component has the stated variance and is independent of the other exogenous draws. |
| $`\epsilon_{X1},\epsilon_{L1},\epsilon_{Z1},\epsilon_{W1},\epsilon_Y`$ | Independent Gaussian innovations | $`\epsilon_{X1},\epsilon_{L1},\epsilon_{Z1},\epsilon_{W1},\epsilon_Y\overset{\mathrm{iid}}{\sim} N(0,0.5^2)`$. Each component has the stated variance and is independent of the other exogenous draws. |
| $`X_0`$ | Baseline covariate | $`X_0=-.35+\epsilon_{X0}`$. |
| $`X_{\mathrm{latent},0}`$ | Baseline latent confounder | $`X_{\mathrm{latent},0}=.35+\epsilon_{L0}`$. |
| $`Z_0`$ | First exposure proxy | $`Z_0=.2+.5X_0+.75X_{\mathrm{latent},0}+\epsilon_{Z0}`$. |
| $`W_0`$ | First outcome proxy | $`W_0=.2+.5X_0-.75X_{\mathrm{latent},0}-.07Z_0+\epsilon_{W0}`$. |
| $`\Pr(A_0=1\mid\mathrm{pa}(A_0))`$ | First treatment probability | $`\Pr(A_0=1\mid\mathrm{pa}(A_0))=\mathrm{expit}(-.5+.2X_0+.25X_{\mathrm{latent},0}+.1W_0)`$. |
| $`X_1`$ | Follow-up covariate | $`X_1=.2+.7A_0+.7X_0+\epsilon_{X1}`$. |
| $`X_{\mathrm{latent},1}`$ | Follow-up latent confounder | $`X_{\mathrm{latent},1}=.2+.7A_0+.7X_{\mathrm{latent},0}+\epsilon_{L1}`$. |
| $`C_X`$ | Observed covariate sum | $`C_X=X_0+X_1`$. |
| $`C_L`$ | Latent covariate sum | $`C_L=X_{\mathrm{latent},0}+X_{\mathrm{latent},1}`$. |
| $`Z_1`$ | Second exposure proxy | $`Z_1=.2+.5C_X-.75C_L+\epsilon_{Z1}`$. |
| $`W_1`$ | Second outcome proxy | $`W_1=.35+.2C_X-.7C_L-.07Z_0-.07Z_1+\epsilon_{W1}`$. |
| $`\Pr(A_1=1\mid\mathrm{pa}(A_1))`$ | Second treatment probability | $`\Pr(A_1=1\mid\mathrm{pa}(A_1))=\mathrm{expit}(-.5+.5A_0+.15C_X+.25C_L-.1W_0+.1W_1)`$. |
| $`Y`$ | Terminal outcome | $`Y=-1.3+A_1+1.14A_0+.5X_1-.7X_{\mathrm{latent},1}+.2X_0-.7X_{\mathrm{latent},0}-.05Z_0-.05Z_1+\epsilon_Y`$. |
| $`\mathrm{pa},a_0,a_1`$ | Parents and intervention values | Parents of a treatment are the variables on its right-hand side. Each visit-specific treatment is Bernoulli with the stated probability. Intervention values are 0 or 1. |
| $`\mathrm{expit}(t)`$ | Inverse logit | $`\mathrm{expit}(t)=(1+\exp(-t))^{-1}`$. Real argument $`t`$. |
| $`n`$ | Scenario size | 1,000 independent replicates at `n` = 4,000. Count individuals per table. |
| Fixed parameters | Calibration | Ying et al., Appendix F.3, Table 5, moderate-violation setting. All scenarios use the displayed parameters. |

## Data-generating process and estimand

- **Estimand.** Half the joint-regimen mean contrast. $`\tfrac12\{\mathbb{E}[Y(1,1)]-\mathbb{E}[Y(0,0)]\}`$ compares the population mean terminal outcome under treatment at both visits with that under treatment at neither visit, then divides by two. The contrast is in outcome units and allows the visits to have different marginal effects.
- **Truth check.** Propagate the first treatment through X₁ and X_latent1 and their downstream effects on Z₁ and Y. Add the direct contribution of the second treatment and divide the resulting regimen contrast by two. Independently simulate the full trajectories under the two fixed regimens, averaging the terminal outcome in each arm before taking half the difference.

## Benchmark comparison

- **Output and comparator.** Use half the observed mean outcome difference between individuals treated at both visits and those treated at neither visit as the crude benchmark. Evaluate proximal outcome regression (POR), proximal inverse probability weighting (PIPW) and proximal doubly robust estimation (PDR) separately on the half-contrast scale. Each method receives the same observed inputs and returns one scalar point estimate per replicate, optionally with lower and upper endpoints of a 95% confidence interval.
- **Scoring and replication.** Use 1,000 independent replicates at `n` = 4,000. Compute bias and root mean squared error against the intervention reference across finite point estimates at this size. Count errors, missing estimates and nonfinite estimates as failures out of all attempted replicates. For methods reporting intervals, report coverage and mean length among valid intervals and count missing, nonfinite or reversed intervals separately.

## Materials and access

- **Public materials.** [Ying et al. (2023), *JRSS Series B*](https://doi.org/10.1093/jrsssb/qkad020) and the [open manuscript, Appendix F.3, Table 5](https://arxiv.org/pdf/2109.07030#page=56). Publications and linked code retain their respective sharing terms.
- **Reproduction and protected materials.** In the private review package, open `contributions/proximal-ying-2023-sequential-proxy-exclusion-failure-v1/`, install the dependencies with `python -m pip install -r requirements.txt`, then run `python verify.py`. It regenerates the 128-row verification table, checks its columns, finiteness and seed reproducibility, and compares simulated interventions with the analytic reference. Keep the full generator, configurations, evaluation seeds, held-out tables and reference results in private review.
