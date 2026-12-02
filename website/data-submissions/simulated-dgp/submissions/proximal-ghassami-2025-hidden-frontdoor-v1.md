# The total treatment effect with a hidden front-door mediator

## Research question

Can two observed proxies for an unobserved mediator identify the population effect of a binary treatment on a continuous outcome? Every directed path from treatment A to outcome Y passes through the hidden mediator M. The target is the difference in mean outcomes when everyone is treated versus untreated.

## Study design and data source

- **Motivation and references.** The simulation uses the complete front-door model corresponding to Figure 2(b), Section 6 and Appendix C of [Ghassami et al. (2025), *Biometrika*](https://doi.org/10.1093/biomet/asae037). Coefficients come from task 2 with seed 3 in the authors' `run.py`. The manuscript and code differ in the sign convention for the logistic function and in the noise specification. This benchmark follows the [authors' implementation at commit c80bbbe](https://github.com/syanga/hidmed/blob/c80bbbed2ef7f89691e699112efc64771144b650/hidmed/linear_dgp.py) and evaluates the total effect under its sampling law.
- **Population and sampling.** Generate independent individuals at sample sizes 500 and 2,000, with 500 independent replicates per sample size.

## DAG and identification

- **DAG edges.** `X -> A, X_latent -> A, X -> M, A -> M, M -> W, X -> W, M -> Z, X -> Z, A -> Z, X -> Y, X_latent -> Y, M -> Y, W -> Y`
- **Assumptions.** Assume consistency, positivity, independent structural disturbances and the proxy exclusion restrictions encoded in the graph. After appropriate conditioning, there is no unobserved common cause of treatment and mediator or of mediator and outcome. At fixed A and X, the nonzero loadings and additive Gaussian noise make the Gaussian smoothing operator injective on the function class used in the paper. Identification also requires the existence of a bridge. All directed treatment effects pass through M.

## Variables and data-generating process

The observed columns are `X, A, Z, W, Y`. Use seed `20861128 + 10000k + r`, where k indexes sample size starting at zero and r ranges from 0 to 499. For verification, the observed table uses 128 individuals and seed 20261128. The paired intervention simulation uses seed 930006 and 300,000 draws.

### Structural equations

- **Structural parents.** `X -> A, X_latent -> A, X -> M, A -> M, M -> W, X -> W, M -> Z, X -> Z, A -> Z, X -> Y, X_latent -> Y, M -> Y, W -> Y`

Draw X from a standard normal distribution and X<sub>latent</sub> from a normal distribution with mean 0 and variance 0.5. The four disturbances for M, W, Z and Y also have mean 0 and variance 0.5. All six normal draws and the uniform draw for treatment assignment are mutually independent within an individual. Individuals are independent.

| Variable | Generation rule (coefficients rounded to four decimal places for display) |
| --- | --- |
| Treatment A | Draw A from a Bernoulli distribution with probability expit(−0.2141 X + 0.2582 X<sub>latent</sub>). |
| Hidden mediator M | M = −0.7847 X + 0.9481 A + ε<sub>M</sub> |
| Outcome proxy W | W = 0.7012 M + 0.6418 X + ε<sub>W</sub> |
| Treatment proxy Z | Z = −0.8381 M − 0.9567 X + 0.7794 A + ε<sub>Z</sub> |
| Outcome Y | Y = 1.0406 X − 1.5772 X<sub>latent</sub> − 0.8474 M − 0.6078 W + ε<sub>Y</sub> |

<details>
<summary>Full-precision structural equations</summary>

```math
\begin{aligned}
X &\sim N(0,1), \qquad X_{latent}\sim N(0,0.5),\\
A\mid X,X_{latent} &\sim \mathrm{Bernoulli}\bigl(\mathrm{expit}(-0.21414497600219817X+0.25818094778258888X_{latent})\bigr),\\
M &= -0.78465566371734052X+0.94814654446671898A+\epsilon_M,\\
W &= 0.70118032177947898M+0.64176254088565932X+\epsilon_W,\\
Z &= -0.83812745099006558M-0.95665072286122244X+0.77942704399544094A+\epsilon_Z,\\
Y &= 1.0406307370010233X-1.5772008049512447X_{latent}-0.84741182636423484M-0.60778850420745933W+\epsilon_Y.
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
| i, a | Notation | Individual index (suppressed in the equations) and intervention level (0 or 1) |
| n, r, seed | Simulation | Sample size, replicate index within a sample size, and random seed |

## Data-generating process and estimand

Estimate the population average total effect E[Y(1) − Y(0)]. Switching A from 0 to 1 changes M by the coefficient of A in the mediator equation. Multiply that change by the sum of the M → Y coefficient and the product of coefficients along M → W → Y. Using full precision gives the reference contrast **−1.20754158099**. The paired intervention check uses the same exogenous draws for both treatment levels.

## Benchmark comparison

Compare a proxy-based hidden front-door estimator with a plug-in estimator that substitutes W for the hidden M. Score each estimator on the difference between the two intervention means.

Evaluate both methods on the same simulated tables. Report bias, RMSE and failure rate separately by sample size and give the two sizes equal weight in the summary. For 95% intervals, also report coverage, mean length and the number of valid intervals.

## Materials and access

- **Public materials.** [Ghassami et al. (2025), *Biometrika*](https://doi.org/10.1093/biomet/asae037) and the [authors' implementation at commit c80bbbe](https://github.com/syanga/hidmed/blob/c80bbbed2ef7f89691e699112efc64771144b650/hidmed/linear_dgp.py).
- **Reproducibility materials.** The generator and verification records are in `contributions/proximal-ghassami-2025-hidden-frontdoor-v1/` in the review package.
