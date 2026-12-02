# A continuous dose with an outcome proxy that directly affects the outcome

## Research question

Can a linear outcome bridge recover the mean outcome difference between doses 1 and 0 when the outcome proxy W measures latent confounding and also directly affects the outcome?

## Study design and data source

- **Motivation and references.** The graph and linear structure follow Figure 1(d) and Section 4.2 of Kuroki and Pearl (2014). Section 4.3 gives the covariance formulation. This proposal specifies the Gaussian disturbances and numerical coefficients. See [Kuroki and Pearl (2014), *Biometrika*](https://doi.org/10.1093/biomet/ast066) and the [open reprint](https://ftp.cs.ucla.edu/pub/stat_ser/r366-reprint.pdf).
- **Population and sampling.** Draw independent individuals at sample sizes of 500 and 2,000, with 500 independent replicates per size.

## DAG and identification

- **DAG edges.** `U -> Z, U -> W, U -> A, U -> Y, Z -> A, A -> Y, W -> Y`
- **Assumptions.** The structural equations are additive and linear, with independent Gaussian disturbances, consistency and no interference. Both intervention doses lie within the support of A. The population cross-moment matrix between instruments (A, Z) and regressors (A, W) is nonsingular. Z and Y share the unobserved cause U. Identification uses orthogonality to the bridge residual.

## Variables and data-generating process

The observed columns are `Z, W, A, Y`. Use evaluation seed `20661128 + 10000k + r`, where k = 0 for 500 individuals and k = 1 for 2,000, and r ranges from 0 to 499. Generate the verification table with 128 individuals and seed 20261128. Use seed 930004 for 300,000 paired intervention draws.

### Structural equations

- **Structural parents.** `U -> Z, U -> W, U -> A, U -> Y, Z -> A, A -> Y, W -> Y`

Draw U and the four disturbances independently from the standard normal distribution. For each individual, generate Z and W first, then dose A, then outcome Y.

| Variable | Structural equation |
| --- | --- |
| Treatment proxy | Z = 0.9U + ε<sub>Z</sub> |
| Outcome proxy | W = 1.2U + ε<sub>W</sub> |
| Dose | A = 0.7U + 0.6Z + ε<sub>A</sub> |
| Outcome | Y = 0.8A + 0.35W + 0.9U + ε<sub>Y</sub> |

Fix all coefficients across samples. To evaluate a dose intervention, replace the assignment equation for A with the specified dose.

<details>
<summary>Display equations</summary>

```math
Z=0.9U+\epsilon_Z,\qquad
W=1.2U+\epsilon_W,\qquad
A=0.7U+0.6Z+\epsilon_A,\qquad
Y=0.8A+0.35W+0.9U+\epsilon_Y.
```

</details>

| Symbol | Type | Definition |
| --- | --- | --- |
| U | Latent | Standard normal confounder |
| Z | Observed | Continuous treatment proxy that directly affects dose |
| W | Observed | Continuous outcome proxy that directly affects the outcome |
| A | Observed | Continuous dose |
| Y | Observed | Continuous outcome |
| a | Notation | Fixed dose, either 0 or 1 in the target contrast |
| ε<sub>Z</sub>, ε<sub>W</sub>, ε<sub>A</sub>, ε<sub>Y</sub> | Disturbances | Independent standard normal errors in the four equations |
| n, r, seed | Simulation | Sample size, replicate index within a sample size, and random seed |

## Data-generating process and estimand

The estimand is the population mean outcome difference **E[Y(1) − Y(0)]**, in outcome units. Setting the dose to 1 or 0 leaves the distribution of U and W unchanged. The outcome equation therefore gives a reference difference of **0.8**. For the simulation check, each pair shares U and W across doses and uses independent, mean-zero outcome disturbances.

As a population cross-check, require the residual Y − bA − cW to be orthogonal to both A and Z. The two equations give b = 0.8 and c = 0.35 + 0.9 / 1.2 = 1.10. Here c is the bridge coefficient on W. The direct effect of W in the outcome equation is 0.35.

## Benchmark comparison

Fit two-stage least squares with an intercept, using (A, W) as regressors and (A, Z) as instruments. Compare its dose coefficient with the coefficient on A in an ordinary least squares regression of Y on A, Z and W using the same simulated data. Record singular fits.

Report bias, root mean squared error and failure rate by sample size, weighting the two sizes equally in the summary. For 95% intervals, also report coverage, mean length and the number of valid intervals.

## Materials and access

- **Public materials.** [Kuroki and Pearl (2014), *Biometrika*](https://doi.org/10.1093/biomet/ast066) and the [open reprint](https://ftp.cs.ucla.edu/pub/stat_ser/r366-reprint.pdf).
- **Reproducibility materials.** The review package contains the generator and verification records in `contributions/proximal-kuroki-2014-outcome-driving-proxy-v1/`.
