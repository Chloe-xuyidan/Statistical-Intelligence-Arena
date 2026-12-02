# A continuous dose with an outcome proxy that directly affects the outcome

## Research question

- **Primary domain.** `proximal`
- **Keywords.** Continuous treatment; Gaussian proxies; Direct proxy effect; Linear outcome bridge
- **Question and intended use.** Can a linear outcome bridge recover the mean outcome difference between doses 1 and 0 when W measures latent confounding and also directly affects Y? This is a candidate for benchmark evaluation.
- **Behavior under test.** Assess whether the dose coefficient is recovered when W has two roles. Its bridge coefficient reflects both its direct effect and its association with latent confounding.

## Study design and data source

- **Motivation and references.** The graph and linear structure follow Figure 1(d) and Section 4.2 of Kuroki and Pearl (2014). Section 4.3 gives the covariance formulation. This proposal specifies the Gaussian disturbances and numerical coefficients. See [Kuroki and Pearl (2014), *Biometrika*](https://doi.org/10.1093/biomet/ast066) and the [open reprint](https://ftp.cs.ucla.edu/pub/stat_ser/r366-reprint.pdf).
- **Population and sampling.** Draw independent individuals at sample sizes of 500 and 2,000, with 500 independent replicates per size.

## DAG and identification

- **Variables and causal structure.** X_latent is a continuous unobserved confounder. Z is a treatment proxy that affects dose A. W is an outcome proxy that affects Y directly. Each observed variable is continuous.
- **DAG edges.** `X_latent -> Z, X_latent -> W, X_latent -> A, X_latent -> Y, Z -> A, A -> Y, W -> Y`
- **Assumptions.** The structural equations are additive and linear, with independent Gaussian disturbances, consistency and no interference. Both intervention doses lie within the support of A. The population cross-moment matrix between instruments (A, Z) and regressors (A, W) is nonsingular. Z and Y share the unobserved cause X_latent. Identification uses orthogonality to the bridge residual.

## Variables and data-generating process

- **Variables and observed input.** One row per individual. The estimator receives `Z`, `W`, `A`, `Y`. The hidden confounder X_latent, the two proxies, dose and outcome all take real values. Continuous measurements use simulation units.
- **Draw order and scenarios.** Draw the latent root and independent disturbances, form Z and W, then generate A and Y. Use 500 independent replicates at each of `n` = 500 and 2,000. Keep the generating law fixed across replicates.

### Structural equations

- **Structural parents.** `X_latent -> Z, X_latent -> W, X_latent -> A, X_latent -> Y, Z -> A, A -> Y, W -> Y`

```math
X_{\mathrm{latent}}\sim N(0,1)
```

```math
\epsilon_Z,\epsilon_W,\epsilon_A,\epsilon_Y\overset{\mathrm{iid}}{\sim} N(0,1)
```

```math
Z=.9X_{\mathrm{latent}}+\epsilon_Z
```

```math
W=1.2X_{\mathrm{latent}}+\epsilon_W
```

```math
A=.7X_{\mathrm{latent}}+.6Z+\epsilon_A
```

```math
Y=.8A+.35W+.9X_{\mathrm{latent}}+\epsilon_Y
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`X_{\mathrm{latent}}`$ | Latent confounder | $`X_{\mathrm{latent}}\sim N(0,1)`$. |
| $`\epsilon_Z,\epsilon_W,\epsilon_A,\epsilon_Y`$ | Independent Gaussian innovations | $`\epsilon_Z,\epsilon_W,\epsilon_A,\epsilon_Y\overset{\mathrm{iid}}{\sim} N(0,1)`$. Each component has the stated variance and is independent of the other exogenous draws. |
| $`Z`$ | Treatment proxy | $`Z=.9X_{\mathrm{latent}}+\epsilon_Z`$. |
| $`W`$ | Outcome proxy | $`W=1.2X_{\mathrm{latent}}+\epsilon_W`$. |
| $`A`$ | Continuous dose | $`A=.7X_{\mathrm{latent}}+.6Z+\epsilon_A`$. |
| $`Y`$ | Continuous outcome | $`Y=.8A+.35W+.9X_{\mathrm{latent}}+\epsilon_Y`$. |
| $`a`$ | Intervention value | Use 0 or 1 on the treatment or exposure scale. |
| $`n`$ | Scenario size | 500 independent replicates at each of `n` = 500 and 2,000. Count individuals per table. |
| Fixed parameters | Calibration | Benchmark-specific Gaussian calibration for the Kuroki–Pearl graph in Figure 1(d). All scenarios use the displayed parameters. |

## Data-generating process and estimand

- **Estimand.** Population mean dose contrast. $`\mathbb{E}[Y(1)-Y(0)]`$ is the mean outcome under dose 1 minus that under dose 0, in outcome units, over the simulated population. The distributions of X_latent and W are common to both interventions.
- **Truth check.** Substitute each fixed dose into the outcome equation and average over the same distribution of X_latent and W. Independently solve the two population moment equations that make Y − bA − cW orthogonal to A and Z. Compare b with the intervention contrast. In simulation, pair X_latent and W across doses and draw independent mean-zero outcome disturbances.

## Benchmark comparison

- **Output and comparator.** Fit two-stage least squares with an intercept, using (A, W) as regressors and (A, Z) as instruments. Compare its dose coefficient with the coefficient on A in an ordinary least squares regression of Y on A, Z and W using the same simulated data. Record singular fits. Each method receives the same observed inputs and returns one scalar point estimate per replicate, optionally with lower and upper endpoints of a 95% confidence interval.
- **Scoring and replication.** Use 500 independent replicates at each of `n` = 500 and 2,000. Compute bias and root mean squared error against the intervention reference across finite point estimates separately at each size, weighting the two size-specific scores equally in the summary. Count errors, missing estimates and nonfinite estimates as failures out of all attempted replicates. For methods reporting intervals, report coverage and mean length among valid intervals and count missing, nonfinite or reversed intervals separately.

## Materials and access

- **Public materials.** [Kuroki and Pearl (2014), *Biometrika*](https://doi.org/10.1093/biomet/ast066) and the [open reprint](https://ftp.cs.ucla.edu/pub/stat_ser/r366-reprint.pdf). Publications and linked code retain their respective sharing terms.
- **Reproduction and protected materials.** In the private review package, open `contributions/proximal-kuroki-2014-outcome-driving-proxy-v1/`, install the dependencies with `python -m pip install -r requirements.txt`, then run `python verify.py`. It regenerates the 128-row verification table, checks its columns, finiteness and seed reproducibility, and compares simulated interventions with the analytic reference. Keep the full generator, configurations, evaluation seeds, held-out tables and reference results in private review.
