# A categorical treatment proxy that directly affects treatment assignment

## Research question

- **Primary domain.** `proximal`
- **Keywords.** Categorical proxies; Binary treatment; Treatment-inducing proxy; Outcome bridge
- **Question and intended use.** Can a categorical outcome bridge recover the marginal risk difference when Z directly affects treatment and shares a latent cause with the outcome? This is a candidate for benchmark evaluation.
- **Behavior under test.** Assess whether adjustment using both proxies recovers the intervention risks despite confounding of the crude comparison. Z predicts treatment but its shared cause with Y violates instrumental-variable independence.

## Study design and data source

- **Motivation and references.** The finite-category identification argument follows Figure 1(c), Section 3 and equation (2) of Kuroki and Pearl (2014). The three-category proxy probability matrices and the coefficients in both Bernoulli models are specific to this proposal. See [Kuroki and Pearl (2014), *Biometrika*](https://doi.org/10.1093/biomet/ast066) and the [open reprint](https://ftp.cs.ucla.edu/pub/stat_ser/r366-reprint.pdf).
- **Population and sampling.** Draw independent individuals at sample sizes of 500 and 2,000, with 500 independent replicates per size.

## DAG and identification

- **Variables and causal structure.** X_latent is an unobserved three-category confounder. Both pretreatment proxies, Z (treatment proxy) and W (outcome proxy), use the same ordered category codes. A and Y are binary treatment and outcome.
- **DAG edges.** `X_latent -> Z, X_latent -> W, X_latent -> A, X_latent -> Y, Z -> A, A -> Y`
- **Assumptions.** Assume consistency, no interference, treatment positivity and conditional exchangeability given X_latent. Given X_latent, W is independent of (Z, A). Given (A, X_latent), Y is independent of Z. Both proxy probability matrices have full rank. Enumeration gives an invertible three-by-three matrix of conditional probabilities for W given Z in each treatment arm.

## Variables and data-generating process

- **Variables and observed input.** One row per individual. The estimator receives `Z`, `W`, `A`, `Y`. X_latent, Z and W take values −1, 0 and 1. A and Y are binary. The inputs are dimensionless.
- **Draw order and scenarios.** Draw a latent class, draw Z and W independently conditional on class, then generate A and Y in sequence with independent Bernoulli draws. Use 500 independent replicates at each of `n` = 500 and 2,000. Keep the generating law fixed across replicates.

### Structural equations

- **Structural parents.** `X_latent -> Z, X_latent -> W, X_latent -> A, X_latent -> Y, Z -> A, A -> Y`

```math
K=\{-1,0,1\}
```

```math
\Pr(X_{\mathrm{latent}}=u)=(.3,.4,.3)_{u+1}
```

```math
\Pr(Z=z\mid X_{\mathrm{latent}}=u)=.18+.46I(z=u)
```

```math
\Pr(W=w\mid X_{\mathrm{latent}}=u)=.15+.55I(w=u)
```

```math
A\mid X_{\mathrm{latent}},Z\sim\mathrm{Bernoulli}(s(-.45+.8X_{\mathrm{latent}}+.7Z))
```

```math
Y\mid A,X_{\mathrm{latent}}\sim\mathrm{Bernoulli}(s(-.4+1.1A+.75X_{\mathrm{latent}}+.35AX_{\mathrm{latent}}))
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`K`$ | Ordered support | $`K=\{-1,0,1\}`$. |
| $`\Pr(X_{\mathrm{latent}}=u)`$ | Latent class mass | $`\Pr(X_{\mathrm{latent}}=u)=(.3,.4,.3)_{u+1}`$. Index $`u`$ ranges over $`K`$, with zero-based array indexing. |
| $`\Pr(Z=z\mid X_{\mathrm{latent}}=u)`$ | Treatment proxy mass | $`\Pr(Z=z\mid X_{\mathrm{latent}}=u)=.18+.46I(z=u)`$. |
| $`\Pr(W=w\mid X_{\mathrm{latent}}=u)`$ | Outcome proxy mass | $`\Pr(W=w\mid X_{\mathrm{latent}}=u)=.15+.55I(w=u)`$. |
| $`A\mid X_{\mathrm{latent}},Z`$ | Binary treatment | $`A\mid X_{\mathrm{latent}},Z\sim\mathrm{Bernoulli}(s(-.45+.8X_{\mathrm{latent}}+.7Z))`$. |
| $`Y\mid A,X_{\mathrm{latent}}`$ | Binary outcome | $`Y\mid A,X_{\mathrm{latent}}\sim\mathrm{Bernoulli}(s(-.4+1.1A+.75X_{\mathrm{latent}}+.35AX_{\mathrm{latent}}))`$. |
| $`u,z,w`$ | Category values | Realizations of X_latent, Z and W in $`K`$. |
| $`I`$ | Indicator function | Returns 1 if the equality inside the parentheses holds and 0 otherwise. |
| $`s(t)`$ | Inverse logit | $`s(t)=(1+\exp(-t))^{-1}`$. Real argument $`t`$. |
| $`a`$ | Intervention value | Use 0 or 1 on the treatment or exposure scale. |
| $`n`$ | Scenario size | 500 independent replicates at each of `n` = 500 and 2,000. Count individuals per table. |
| Fixed parameters | Calibration | Benchmark-specific categorical calibration for the Kuroki–Pearl graph in Figure 1(c). All scenarios use the displayed parameters. |

## Data-generating process and estimand

- **Estimand.** Average treatment effect (ATE) on the risk-difference scale. $`\mathbb{E}[Y(1)-Y(0)]=\Pr(Y(1)=1)-\Pr(Y(0)=1)`$, averaged over all three latent classes in the simulated population.
- **Truth check.** Compute the two conditional risks within each latent class, take their difference, and average using the class probabilities. Independently solve the three-by-three system for the outcome bridge in each treatment arm, average each solution over the marginal distribution of W and subtract. Sampling X_latent and evaluating both conditional risks provides a Monte Carlo check.

## Benchmark comparison

- **Output and comparator.** Compare the saturated categorical outcome bridge with the unadjusted difference in observed risks on the same simulated tables. Count a singular sample conditional matrix as a bridge fit failure. Each method receives the same observed inputs and returns one scalar point estimate per replicate, optionally with lower and upper endpoints of a 95% confidence interval.
- **Scoring and replication.** Use 500 independent replicates at each of `n` = 500 and 2,000. Compute bias and root mean squared error against the intervention reference across finite point estimates separately at each size, weighting the two size-specific scores equally in the summary. Count errors, missing estimates and nonfinite estimates as failures out of all attempted replicates. For methods reporting intervals, report coverage and mean length among valid intervals and count missing, nonfinite or reversed intervals separately.

## Materials and access

- **Public materials.** [Kuroki and Pearl (2014), *Biometrika*](https://doi.org/10.1093/biomet/ast066) and the [open reprint](https://ftp.cs.ucla.edu/pub/stat_ser/r366-reprint.pdf). Publications and linked code retain their respective sharing terms.
- **Reproduction and protected materials.** In the private review package, open `contributions/proximal-kuroki-2014-categorical-treatment-proxy-v1/`, install the dependencies with `python -m pip install -r requirements.txt`, then run `python verify.py`. It regenerates the 128-row verification table, checks its columns, finiteness and seed reproducibility, and compares simulated interventions with the analytic reference. Keep the full generator, configurations, evaluation seeds, held-out tables and reference results in private review.
