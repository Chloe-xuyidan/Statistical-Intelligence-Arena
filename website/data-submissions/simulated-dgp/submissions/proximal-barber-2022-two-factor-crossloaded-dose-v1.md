# Continuous dose effects with cross-loadings on two latent factors

## Research question

- **Primary domain.** `proximal`
- **Keywords.** Continuous treatment; Latent confounding; Cross-loaded proxies; Linear outcome bridge
- **Question and intended use.** Can a linear outcome bridge recover the mean outcome difference between doses 1 and 0 when all four proxies load on both latent confounders? This is a candidate for benchmark evaluation.
- **Behavior under test.** Assess whether two proxy pairs supply enough independent information to recover the dose contrast. Compare the bridge estimate with regression adjusting only for the observed covariate X.

## Study design and data source

- **Motivation and references.** The linear latent-factor framework follows Section 1, equation (1.1), of [Barber et al. (2022)](https://doi.org/10.1214/22-AOS2221). The treatment and outcome proxy roles follow Section 2.1 of [Cui et al. (2024)](https://doi.org/10.1080/01621459.2023.2191817). The graph, the two loading matrices and the numerical coefficients were chosen for this benchmark.
- **Population and sampling.** Draw independent individuals at sample sizes 500 and 2,000, with 500 independent replicates per sample size.

## DAG and identification

- **Variables and causal structure.** X is the observed baseline covariate. X_latent1 and X_latent2 confound the dose A and outcome Y. Z1 and Z2 are treatment proxies. W1 and W2 are outcome proxies. All measurements are continuous.
- **DAG edges.** `X_latent1 -> Z1, X_latent1 -> Z2, X_latent1 -> W1, X_latent1 -> W2, X_latent2 -> Z1, X_latent2 -> Z2, X_latent2 -> W1, X_latent2 -> W2, X_latent1 -> A, X_latent2 -> A, X_latent1 -> Y, X_latent2 -> Y, Z1 -> A, Z2 -> A, X -> A, X -> Y, A -> Y`
- **Assumptions.** Individuals are independent, as are the structural disturbances. Assume consistency, no interference and positive treatment density near both intervention doses. Conditional on X_latent and X, W is independent of (Z, A), and the potential outcome Y(a) is also independent of (Z, A). Both proxy loading matrices are invertible. The cross-moment matrix linking (X, A, Z1, Z2) to (X, A, W1, W2) is nonsingular. This is a rank condition for the specified linear bridge.

## Variables and data-generating process

- **Variables and observed input.** One row per individual. The estimator receives `X`, `Z1`, `Z2`, `W1`, `W2`, `A`, `Y`. The two latent factors and every observed variable take real values. Continuous measurements use simulation units.
- **Draw order and scenarios.** Independently draw the roots and disturbances for each individual. Form both proxy vectors, then generate A and Y. Use 500 independent replicates at each of `n` = 500 and 2,000. Keep the generating law fixed across replicates.

### Structural equations

- **Structural parents.** `X_latent1 -> Z1, X_latent1 -> Z2, X_latent1 -> W1, X_latent1 -> W2, X_latent2 -> Z1, X_latent2 -> Z2, X_latent2 -> W1, X_latent2 -> W2, X_latent1 -> A, X_latent2 -> A, X_latent1 -> Y, X_latent2 -> Y, Z1 -> A, Z2 -> A, X -> A, X -> Y, A -> Y`

```math
X\sim N(0,1)
```

```math
X_{\mathrm{latent},1}\sim N(0,1)
```

```math
X_{\mathrm{latent},2}\sim N(0,1)
```

```math
X_{\mathrm{latent}}=(X_{\mathrm{latent},1},X_{\mathrm{latent},2})^\top
```

```math
\epsilon_Z,\epsilon_W\overset{\mathrm{iid}}{\sim}N_2(0,I_2)
```

```math
\epsilon_A,\epsilon_Y\overset{\mathrm{iid}}{\sim} N(0,1)
```

```math
Z=\begin{pmatrix}1&.4\\.35&1\end{pmatrix}X_{\mathrm{latent}}+.6\epsilon_Z
```

```math
W=\begin{pmatrix}.9&-.35\\.5&.85\end{pmatrix}X_{\mathrm{latent}}+.7\epsilon_W
```

```math
A=.75Z_1-.45Z_2+.7X_{\mathrm{latent},1}+.55X_{\mathrm{latent},2}+.35X+.8\epsilon_A
```

```math
Y=1.25A+.9X_{\mathrm{latent},1}-.5X_{\mathrm{latent},2}+.5X+\epsilon_Y
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`X`$ | Observed baseline | $`X\sim N(0,1)`$. |
| $`X_{\mathrm{latent},1}`$ | Independent latent factor | $`X_{\mathrm{latent},1}\sim N(0,1)`$. |
| $`X_{\mathrm{latent},2}`$ | Independent latent factor | $`X_{\mathrm{latent},2}\sim N(0,1)`$. |
| $`X_{\mathrm{latent}}`$ | Latent factor vector | $`X_{\mathrm{latent}}=(X_{\mathrm{latent},1},X_{\mathrm{latent},2})^\top`$. |
| $`\epsilon_Z,\epsilon_W`$ | Proxy innovations | $`\epsilon_Z,\epsilon_W\overset{\mathrm{iid}}{\sim}N_2(0,I_2)`$. The identity covariance $`I_2`$ gives each vector two independent standard normal components in proxy-column order. The vectors, roots and scalar innovations are mutually independent. |
| $`\epsilon_A,\epsilon_Y`$ | Independent Gaussian innovations | $`\epsilon_A,\epsilon_Y\overset{\mathrm{iid}}{\sim} N(0,1)`$. Each component has the stated variance and is independent of the other exogenous draws. |
| $`Z`$ | Treatment proxy vector | $`Z=\begin{pmatrix}1&.4\\.35&1\end{pmatrix}X_{\mathrm{latent}}+.6\epsilon_Z`$. Coordinates are `Z1` and `Z2`. |
| $`W`$ | Outcome proxy vector | $`W=\begin{pmatrix}.9&-.35\\.5&.85\end{pmatrix}X_{\mathrm{latent}}+.7\epsilon_W`$. Coordinates are `W1` and `W2`. |
| $`A`$ | Continuous dose | $`A=.75Z_1-.45Z_2+.7X_{\mathrm{latent},1}+.55X_{\mathrm{latent},2}+.35X+.8\epsilon_A`$. |
| $`Y`$ | Continuous outcome | $`Y=1.25A+.9X_{\mathrm{latent},1}-.5X_{\mathrm{latent},2}+.5X+\epsilon_Y`$. |
| $`a`$ | Intervention value | Use 0 or 1 on the treatment or exposure scale. |
| $`n`$ | Scenario size | 500 independent replicates at each of `n` = 500 and 2,000. Count individuals per table. |
| Fixed parameters | Calibration | Benchmark-specific loadings and coefficients in the Barber latent-factor framework. All scenarios use the displayed parameters. |

## Data-generating process and estimand

- **Estimand.** Population mean dose contrast. $`\mathbb{E}[Y(1)-Y(0)]`$ is the difference in mean outcome, in outcome units, if everyone in the simulated population received dose 1 versus dose 0. A is continuous in the observed data.
- **Truth check.** Set A to each dose in the outcome equation and average over the natural covariate and latent-factor distribution. Independently solve the population linear bridge using the cross-moments of (X, A, Z₁, Z₂) with (X, A, W₁, W₂) and compare its one-unit dose contrast with the intervention calculation.

## Benchmark comparison

- **Output and comparator.** Compare a proximal linear moment estimator using both proxy pairs with ordinary regression of Y on A and X. The treatment proxies are associated with the latent causes of Y, so using Z alone as a conventional instrument would violate instrument independence. Each method receives the same observed inputs and returns one scalar point estimate per replicate, optionally with lower and upper endpoints of a 95% confidence interval.
- **Scoring and replication.** Use 500 independent replicates at each of `n` = 500 and 2,000. Compute bias and root mean squared error against the intervention reference across finite point estimates separately at each size, weighting the two size-specific scores equally in the summary. Count errors, missing estimates and nonfinite estimates as failures out of all attempted replicates. For methods reporting intervals, report coverage and mean length among valid intervals and count missing, nonfinite or reversed intervals separately.

## Materials and access

- **Public materials.** [Barber et al. (2022)](https://doi.org/10.1214/22-AOS2221) and [Cui et al. (2024)](https://doi.org/10.1080/01621459.2023.2191817). An [open manuscript](https://arxiv.org/abs/2201.04457) is available for the latent-factor reference. Publications and linked code retain their respective sharing terms.
- **Reproduction and protected materials.** In the private review package, open `contributions/proximal-barber-2022-two-factor-crossloaded-dose-v1/`, install the dependencies with `python -m pip install -r requirements.txt`, then run `python verify.py`. It regenerates the 128-row verification table, checks its columns, finiteness and seed reproducibility, and compares simulated interventions with the analytic reference. Keep the full generator, configurations, evaluation seeds, held-out tables and reference results in private review.
