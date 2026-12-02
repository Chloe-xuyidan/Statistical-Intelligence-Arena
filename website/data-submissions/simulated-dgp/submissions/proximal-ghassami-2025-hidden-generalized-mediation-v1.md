# A hidden mediator with a direct treatment effect on the outcome

## Research question

Can proxies for a hidden mediator recover the population indirect effect when treatment also has a direct effect on the outcome? For each individual, keep the naturally assigned treatment A in both outcome evaluations. Compare the mediator under that treatment, M(A), with the mediator under a reference treatment of zero, M(0).

## Study design and data source

- **Motivation and references.** The design follows Figure 2(c), Section 6 and Appendix C of [Ghassami et al. (2025), *Biometrika*](https://doi.org/10.1093/biomet/asae037). Task 4 in the authors' `run.py` with seed 5 supplies the coefficients. The logistic sign convention and Gaussian noise variances follow the [authors' implementation at commit c80bbbe](https://github.com/syanga/hidmed/blob/c80bbbed2ef7f89691e699112efc64771144b650/hidmed/linear_dgp.py). The benchmark scores the difference between the two mediator regimes.
- **Population and sampling.** Draw independent individuals at sample sizes 500 and 2,000, with 500 independent replicates per size.

## DAG and identification

- **DAG edges.** `X -> A, X_latent -> A, X -> M, A -> M, M -> W, X -> W, M -> Z, X -> Z, A -> Z, X -> Y, X_latent -> Y, M -> Y, W -> Y, A -> Y`
- **Assumptions.** Assume independent structural disturbances, consistency, mediator positivity and the proxy exclusion restrictions encoded in the graph. With appropriate conditioning, there is no unobserved common cause of treatment and mediator or of mediator and outcome. At fixed A and X, the nonzero proxy loadings and additive Gaussian noise make the relevant smoothing operator injective on the paper's function class. Identification of the indirect effect also requires a bridge to exist.

## Variables and data-generating process

The observed columns are `X, A, Z, W, Y`. Use seed `20961128 + 10000k + r`, where k indexes sample size starting at zero and r ranges from 0 to 499. For verification, the observed table uses 128 individuals and seed 20261128. The paired intervention simulation uses seed 930007 and 300,000 draws.

### Structural equations

- **Structural parents.** `X -> A, X_latent -> A, X -> M, A -> M, M -> W, X -> W, M -> Z, X -> Z, A -> Z, X -> Y, X_latent -> Y, M -> Y, W -> Y, A -> Y`

Draw X from a standard normal distribution and X<sub>latent</sub> from a normal distribution with mean 0 and variance 0.5. The four disturbances for M, W, Z and Y also have mean 0 and variance 0.5. All six normal draws and the uniform draw for treatment assignment are mutually independent within an individual. Individuals are independent.

| Variable | Generation rule (coefficients rounded to four decimal places for display) |
| --- | --- |
| Treatment A | Draw A from a Bernoulli distribution with probability expit(0.2110 X + 0.2413 X<sub>latent</sub>). |
| Hidden mediator M | M = −0.9897 X − 0.8059 A + ε<sub>M</sub> |
| Outcome proxy W | W = 0.7618 M + 0.8000 X + ε<sub>W</sub> |
| Treatment proxy Z | Z = 0.9400 M − 0.6021 X − 0.6480 A + ε<sub>Z</sub> |
| Outcome Y | Y = 1.3541 X + 1.9452 X<sub>latent</sub> + 0.9041 M − 0.6213 W + 0.8692 A + ε<sub>Y</sub> |

<details>
<summary>Full-precision structural equations</summary>

```math
\begin{aligned}
X&\sim N(0,1),\quad X_{latent}\sim N(0,0.5),\\
A\mid X,X_{latent}&\sim\mathrm{Bernoulli}(\mathrm{expit}(+0.21103602479507372X+0.24134383106788529X_{latent})),\\
M&=-0.989722499580723X-0.80587193145132285A+\epsilon_M,\\
W&=+0.76183764479993954M+0.79996459831249378X+\epsilon_W,\\
Z&=+0.93996851560063943M-0.60207737391529603X-0.64803996636682393A+\epsilon_Z,\\
Y&=+1.3541380429150014X+1.9452007523643331X_{latent}+0.90414084151663354M-0.6212702026900272W+0.869220148099485A+\epsilon_Y.
\end{aligned}
```

</details>

| Symbol | Type | Definition |
| --- | --- | --- |
| X | Observed | Standard normal baseline covariate |
| X<sub>latent</sub> | Latent | Common cause of treatment and outcome, with variance 0.5 |
| A | Observed | Binary treatment |
| M | Latent | Continuous mediator omitted from the observed data |
| W | Observed | Continuous proxy for M that also lies on the path from M to Y |
| Z | Observed | Continuous proxy for M with no direct effect on Y |
| Y | Observed | Continuous outcome on whose scale the effect is measured |
| ε | Notation | Independent Gaussian disturbances indexed by the variable they affect |
| expit | Notation | Logistic function, expit(t) = 1 / (1 + exp(−t)) |
| i, a | Notation | Individual index (suppressed in the equations) and treatment level (0 or 1); both counterfactual outcomes retain natural A |
| n, r, seed | Simulation | Sample size, replicate index within a sample size, and random seed |

## Data-generating process and estimand

The population intervention indirect effect is **E[Y(A, M(A)) − Y(A, M(0))]**. Draw natural A once. Use that A in the outcome equation for both evaluations, so the direct A → Y term cancels. In each evaluation, recompute W from the corresponding mediator value and reuse the same exogenous draws across the pair.

For a naturally untreated individual, the two mediator values coincide. For a naturally treated individual, multiply the A → M coefficient by the sum of the M → Y coefficient and the product of the M → W and W → Y coefficients. The treatment logit is symmetric about zero, so half the population is treated in expectation. The population mean is therefore half the treated individual's mediated contrast, giving **−0.173598438716**.

## Benchmark comparison

Compare proximal outcome regression for a hidden mediator with a plug-in method that substitutes W for M. Score both methods on the population contrast between mediator regimes with treatment held at its natural value.

Use the same simulated tables for both methods. Report bias, RMSE and failure rate separately by sample size and give the two sizes equal weight in the summary. For 95% intervals, also report coverage, mean length and the number of valid intervals.

## Materials and access

- **Public materials.** [Ghassami et al. (2025), *Biometrika*](https://doi.org/10.1093/biomet/asae037) and the [authors' implementation at commit c80bbbe](https://github.com/syanga/hidmed/blob/c80bbbed2ef7f89691e699112efc64771144b650/hidmed/linear_dgp.py).
- **Reproducibility materials.** The review package contains the generator and verification records in `contributions/proximal-ghassami-2025-hidden-generalized-mediation-v1/`.
