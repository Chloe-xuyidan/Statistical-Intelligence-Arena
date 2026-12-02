# A categorical treatment proxy that directly affects treatment assignment

## Research question

Can a categorical outcome bridge recover the population risk difference when the treatment proxy Z directly affects treatment assignment? Z shares a latent cause with the outcome, violating the independence assumption for an instrumental variable.

## Study design and data source

- **Motivation and references.** The finite-category identification argument follows Figure 1(c), Section 3 and equation (2) of Kuroki and Pearl (2014). The three-category proxy probability matrices and the coefficients in both Bernoulli models are specific to this proposal. See [Kuroki and Pearl (2014), *Biometrika*](https://doi.org/10.1093/biomet/ast066) and the [open reprint](https://ftp.cs.ucla.edu/pub/stat_ser/r366-reprint.pdf).
- **Population and sampling.** Draw independent individuals at sample sizes of 500 and 2,000, with 500 independent replicates per size.

## DAG and identification

- **DAG edges.** `U -> Z, U -> W, U -> A, U -> Y, Z -> A, A -> Y`
- **Assumptions.** Assume consistency, no interference, treatment positivity and conditional exchangeability given U. Given U, W is independent of (Z, A). Given (A, U), Y is independent of Z. Both proxy probability matrices have full rank. Enumeration gives an invertible three-by-three matrix of conditional probabilities for W given Z in each treatment arm.

## Variables and data-generating process

Observed columns are `Z, W, A, Y`. For evaluation use seed `20461128 + 10000k + r`, where k = 0 for 500 and k = 1 for 2,000, and r ranges from 0 to 499. For verification generate an observed table of 128 individuals with seed 20261128. Use seed 930002 for 300,000 independent draws of U in the intervention check.

### Structural equations

- **Structural parents.** `U -> Z, U -> W, U -> A, U -> Y, Z -> A, A -> Y`

Draw the latent confounder U from the ordered categories −1, 0 and 1 with probabilities 0.3, 0.4 and 0.3. Given U, draw Z and W independently on those same three categories.

| Proxy | Probability of matching U | Probability for each of the other two categories |
| --- | ---: | ---: |
| Z | 0.64 | 0.18 |
| W | 0.70 | 0.15 |

Draw treatment first, then the outcome. Each row specifies the log odds of a value of 1 for a Bernoulli draw. Use independent disturbances for all conditional draws and the same parameters at both sample sizes.

| Bernoulli variable | Conditional log odds |
| --- | --- |
| A given U and Z | −0.45 + 0.8U + 0.7Z |
| Y given A and U | −0.4 + 1.1A + 0.75U + 0.35AU |

<details>
<summary>Probability equations</summary>

```math
P(Z=z\mid U=u)=0.18+0.46I(z=u),\qquad
P(W=w\mid U=u)=0.15+0.55I(w=u).
```

```math
A\mid U,Z\sim\mathrm{Bernoulli}(s(-0.45+0.8U+0.7Z)),\qquad
Y\mid A,U\sim\mathrm{Bernoulli}(s(-0.4+1.1A+0.75U+0.35AU)).
```

</details>

| Symbol | Type | Definition |
| --- | --- | --- |
| U | Latent | Three-category confounder |
| Z | Observed | Three-category pretreatment proxy that directly affects treatment |
| W | Observed | Three-category pretreatment outcome proxy |
| A | Observed | Binary treatment |
| Y | Observed | Binary outcome |
| K | Notation | Ordered category set {−1, 0, 1} |
| s | Notation | Inverse logit, s(t) = 1 / (1 + exp(−t)) |
| I | Notation | Indicator, equal to 1 when its condition holds and 0 otherwise |
| u, z, w, a | Notation | Values of U, Z, W and A |
| n, r, seed | Simulation | Sample size, replicate index within a sample size, and random seed |

## Data-generating process and estimand

The population risk difference is **E[Y(1) − Y(0)] = 0.236456556818**. Compute the difference between the two conditional risks at each value of U, then average with weights 0.3, 0.4 and 0.3. The intervention check estimates this average by sampling U and evaluating both conditional risks at each draw.

An independent calculation uses the observed population distribution. Within each treatment arm, use Z to index rows and W to index columns of the conditional probability matrix. Solve the three bridge equations with the outcome risks conditional on Z and treatment on the right-hand side. Average each arm’s solution over the marginal distribution of W, then subtract the untreated mean from the treated mean.

## Benchmark comparison

Compare the saturated categorical outcome bridge with the unadjusted difference in observed risks on the same simulated tables. Count a singular sample conditional matrix as a bridge fit failure. Report bias, root mean squared error and failure rate by sample size, giving the two sizes equal weight in the summary. For 95% intervals also report coverage, mean length and the number of valid intervals.

## Materials and access

- **Public materials.** [Kuroki and Pearl (2014), *Biometrika*](https://doi.org/10.1093/biomet/ast066) and the [open reprint](https://ftp.cs.ucla.edu/pub/stat_ser/r366-reprint.pdf).
- **Reproducibility materials.** The review package contains the generator and verification records in `contributions/proximal-kuroki-2014-categorical-treatment-proxy-v1/`.
