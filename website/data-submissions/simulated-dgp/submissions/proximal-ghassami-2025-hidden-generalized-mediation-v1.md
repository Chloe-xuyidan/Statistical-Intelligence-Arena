# A hidden mediator with a direct treatment effect on the outcome

## Research question

- **Primary domain.** `proximal`
- **Keywords.** Hidden mediator; Direct treatment effect; Population intervention indirect effect; Proximal outcome regression
- **Question and intended use.** Can proxies recover the population intervention indirect effect through a hidden mediator when treatment also directly affects the outcome? This is a candidate for benchmark evaluation.
- **Behavior under test.** Assess whether a method isolates the mediated change while the direct treatment contribution stays fixed. This distinction matters because the total effect also includes the direct A → Y path.

## Study design and data source

- **Motivation and references.** The design follows Figure 2(c), Section 6 and Appendix C of [Ghassami et al. (2025), *Biometrika*](https://doi.org/10.1093/biomet/asae037). Task 4 in the authors' `run.py` with seed 5 supplies the coefficients. The logistic sign convention and Gaussian noise variances follow the [authors' implementation at commit c80bbbe](https://github.com/syanga/hidmed/blob/c80bbbed2ef7f89691e699112efc64771144b650/hidmed/linear_dgp.py). The benchmark scores the difference between the two mediator regimes.
- **Population and sampling.** Draw independent individuals at sample sizes 500 and 2,000, with 500 independent replicates per size.

## DAG and identification

- **Variables and causal structure.** X is an observed continuous baseline covariate. X_latent is an unobserved common cause of binary treatment A and continuous outcome Y. M is a hidden continuous mediator. W and Z are its continuous outcome-side and treatment-side proxies, respectively.
- **DAG edges.** `X -> A, X_latent -> A, X -> M, A -> M, M -> W, X -> W, M -> Z, X -> Z, A -> Z, X -> Y, X_latent -> Y, M -> Y, W -> Y, A -> Y`
- **Assumptions.** Assume independent structural disturbances, consistency, mediator positivity and the proxy exclusion restrictions encoded in the graph. With appropriate conditioning, there is no unobserved common cause of treatment and mediator or of mediator and outcome. At fixed A and X, the nonzero proxy loadings and additive Gaussian noise make the relevant smoothing operator injective on the paper's function class. Identification of the indirect effect also requires a bridge to exist.

## Variables and data-generating process

- **Variables and observed input.** One row per individual. The estimator receives `X`, `A`, `Z`, `W`, `Y`. A takes values 0 or 1. X_latent and M are hidden. The baseline, confounder, mediator, two proxies and outcome take real values. Continuous measurements use simulation units.
- **Draw order and scenarios.** For each individual, independently draw the roots, the Gaussian disturbances and the uniform variate used to sample A. Generate A, then M, then W and Z, then Y. Use 500 independent replicates at each of `n` = 500 and 2,000. Keep the generating law fixed across replicates.

### Structural equations

- **Structural parents.** `X -> A, X_latent -> A, X -> M, A -> M, M -> W, X -> W, M -> Z, X -> Z, A -> Z, X -> Y, X_latent -> Y, M -> Y, W -> Y, A -> Y`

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
\eta_A=0.21103602479507372X+0.24134383106788529X_{\mathrm{latent}}
```

```math
A\mid X,X_{\mathrm{latent}}\sim\mathrm{Bernoulli}(\mathrm{expit}(\eta_A))
```

```math
M=-0.989722499580723X-0.80587193145132285A+\epsilon_M
```

```math
W=+0.76183764479993954M+0.79996459831249378X+\epsilon_W
```

```math
\begin{aligned}Z&=0.93996851560063943M-0.60207737391529603X\\&\quad-0.64803996636682393A+\epsilon_Z\end{aligned}
```

```math
\begin{aligned}Y&=1.3541380429150014X+1.9452007523643331X_{\mathrm{latent}}\\&\quad+0.90414084151663354M-0.6212702026900272W+0.869220148099485A+\epsilon_Y\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`X`$ | Observed baseline | $`X\sim N(0,1)`$. |
| $`X_{\mathrm{latent}}`$ | Latent confounder | $`X_{\mathrm{latent}}\sim N(0,.5)`$. |
| $`\epsilon_M,\epsilon_W,\epsilon_Z,\epsilon_Y`$ | Independent Gaussian innovations | $`\epsilon_M,\epsilon_W,\epsilon_Z,\epsilon_Y\overset{\mathrm{iid}}{\sim} N(0,.5)`$. Each component has the stated variance and is independent of the other exogenous draws. |
| $`\eta_A`$ | Treatment log odds | $`\eta_A=0.21103602479507372X+0.24134383106788529X_{\mathrm{latent}}`$. |
| $`A\mid X,X_{\mathrm{latent}}`$ | Binary treatment | $`A\mid X,X_{\mathrm{latent}}\sim\mathrm{Bernoulli}(\mathrm{expit}(\eta_A))`$. |
| $`M`$ | Hidden mediator | $`M=-0.989722499580723X-0.80587193145132285A+\epsilon_M`$. |
| $`W`$ | Outcome-side proxy | $`W=+0.76183764479993954M+0.79996459831249378X+\epsilon_W`$. |
| $`Z`$ | Treatment-side proxy | $`Z=0.93996851560063943M-0.60207737391529603X`$ $`-0.64803996636682393A+\epsilon_Z`$. |
| $`Y`$ | Continuous outcome | $`Y=1.3541380429150014X+1.9452007523643331X_{\mathrm{latent}}`$ $`+0.90414084151663354M-0.6212702026900272W+0.869220148099485A+\epsilon_Y`$. |
| $`\mathrm{expit}(t)`$ | Inverse logit | $`\mathrm{expit}(t)=(1+\exp(-t))^{-1}`$. Real argument $`t`$. |
| $`a`$ | Intervention value | Use 0 or 1 on the treatment or exposure scale. |
| $`n`$ | Scenario size | 500 independent replicates at each of `n` = 500 and 2,000. Count individuals per table. |
| Fixed parameters | Calibration | Ghassami et al., authors’ generalized mediation implementation, task 4. All scenarios use the displayed parameters. |

## Data-generating process and estimand

- **Estimand.** Population intervention indirect effect (PIIE). $`\mathbb{E}[Y(A,M(A))-Y(A,M(0))]`$ is a mean difference in outcome units over the simulated population. Keep each individual’s natural treatment A in both outcome evaluations and switch the mediator from its value under treatment 0 to its natural value.
- **Truth check.** For naturally untreated individuals the two mediator values coincide. For naturally treated individuals, multiply the A → M coefficient by the sum of the direct M → Y coefficient and the product along M → W → Y. Weight this contrast by the marginal probability of treatment, which follows from symmetry of the treatment logit. In paired simulation, reuse exogenous draws and recompute W from each mediator value.

## Benchmark comparison

- **Output and comparator.** Compare proximal outcome regression for a hidden mediator with a plug-in method that substitutes W for M. Score both methods on the population contrast between mediator regimes with treatment held at its natural value. Each method receives the same observed inputs and returns one scalar point estimate per replicate, optionally with lower and upper endpoints of a 95% confidence interval.
- **Scoring and replication.** Use 500 independent replicates at each of `n` = 500 and 2,000. Compute bias and root mean squared error against the intervention reference across finite point estimates separately at each size, weighting the two size-specific scores equally in the summary. Count errors, missing estimates and nonfinite estimates as failures out of all attempted replicates. For methods reporting intervals, report coverage and mean length among valid intervals and count missing, nonfinite or reversed intervals separately.

## Materials and access

- **Public materials.** [Ghassami et al. (2025), *Biometrika*](https://doi.org/10.1093/biomet/asae037) and the [authors' implementation at commit c80bbbe](https://github.com/syanga/hidmed/blob/c80bbbed2ef7f89691e699112efc64771144b650/hidmed/linear_dgp.py). Publications and linked code retain their respective sharing terms.
- **Reproduction and protected materials.** In the private review package, open `contributions/proximal-ghassami-2025-hidden-generalized-mediation-v1/`, install the dependencies with `python -m pip install -r requirements.txt`, then run `python verify.py`. It regenerates the 128-row verification table, checks its columns, finiteness and seed reproducibility, and compares simulated interventions with the analytic reference. Keep the full generator, configurations, evaluation seeds, held-out tables and reference results in private review.
