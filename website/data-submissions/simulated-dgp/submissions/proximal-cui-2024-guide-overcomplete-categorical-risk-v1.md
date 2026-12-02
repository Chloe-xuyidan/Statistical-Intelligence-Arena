# Binary risk difference with overcomplete categorical proxies

## Research question

- **Primary domain.** `proximal`
- **Keywords.** Binary outcome; Categorical proxies; Overcomplete proxies; Nonunique outcome bridge
- **Question and intended use.** Do all valid categorical outcome bridges give the same treatment risk difference when each proxy has four categories and the latent confounder has three? This is a candidate for benchmark evaluation.
- **Behavior under test.** Assess recovery of the marginal risk difference even when the observed bridge equations admit multiple solutions. Score the treatment contrast, which is common to those solutions.

## Study design and data source

- **Motivation and references.** This finite-category example applies the proxy identification assumptions in Section 2.1 and Theorem 2.1 of [Cui et al., *Semiparametric Proximal Causal Inference*](https://doi.org/10.1080/01621459.2023.2191817). The category probabilities, treatment assignment and binary outcome model were chosen for this benchmark. The existing Gaussian Cui proposal implements the paper's Section 5.1 simulation with continuous Gaussian proxies and a continuous outcome.
- **Population and sampling.** Generate independent individuals at sample sizes 500 and 2,000, with 500 independent replicates at each sample size.

## DAG and identification

- **Variables and causal structure.** X is a binary baseline covariate. X_latent is a three-class unobserved confounder. Z and W are four-category treatment and outcome proxies. A is binary treatment and Y is a binary outcome.
- **DAG edges.** `X_latent -> Z, X_latent -> W, X_latent -> A, X_latent -> Y, X -> A, X -> Y, Z -> A, A -> Y`
- **Assumptions.** Assume independent individuals and independent structural disturbances, consistency, no interference and positive probability of both treatments in each covariate and latent stratum. Given X_latent and X, W is independent of (A, Z). Given A, X_latent and X, Y is independent of Z. The latent proxy kernels have rank three in all four (A, X) strata. Each observed 4 × 4 bridge matrix also has rank three. Adding a null-space component to a valid bridge solution leaves the marginal risk difference unchanged.

## Variables and data-generating process

- **Variables and observed input.** One row per individual. The estimator receives `X`, `Z`, `W`, `A`, `Y`. X and A are binary. X_latent has three classes (0–2), Z and W have four categories (0–3), and Y is a binary event. The inputs are dimensionless.
- **Draw order and scenarios.** Independently draw the two roots. Sample Z and W independently given the latent class, then A and Y using independent Bernoulli draws. Use 500 independent replicates at each of `n` = 500 and 2,000. Keep the generating law fixed across replicates.

### Structural equations

- **Structural parents.** `X_latent -> Z, X_latent -> W, X_latent -> A, X_latent -> Y, X -> A, X -> Y, Z -> A, A -> Y`

```math
X\sim\mathrm{Bernoulli}(0.5)
```

```math
\Pr(X_{\mathrm{latent}}=u)=(.30,.45,.25)_u
```

```math
P_{Z\mid X_{\mathrm{latent}}}=\begin{pmatrix}.56&.24&.12&.08\\.12&.52&.24&.12\\.10&.17&.23&.50\end{pmatrix}
```

```math
\Pr(Z=j\mid X_{\mathrm{latent}}=u)=(P_{Z\mid X_{\mathrm{latent}}})_{uj}
```

```math
P_{W\mid X_{\mathrm{latent}}}=\begin{pmatrix}.50&.28&.13&.09\\.14&.49&.16&.21\\.12&.17&.27&.44\end{pmatrix}
```

```math
\Pr(W=j\mid X_{\mathrm{latent}}=u)=(P_{W\mid X_{\mathrm{latent}}})_{uj}
```

```math
\mathrm{logit}\,\Pr(A=1\mid x,u,z)=-.5+.65x+.6u+.25z
```

```math
\gamma=(-1,.25,1)
```

```math
\mathrm{logit}\,\Pr(Y=1\mid a,x,u)=-1.4+\gamma_u+.6x+a(.35+.6x+.3u)
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`X`$ | Independent binary baseline | $`X\sim\mathrm{Bernoulli}(0.5)`$. |
| $`\Pr(X_{\mathrm{latent}}=u)`$ | Latent class mass | $`\Pr(X_{\mathrm{latent}}=u)=(.30,.45,.25)_u`$. Index $`u=0,1,2`$. |
| $`P_{Z\mid X_{\mathrm{latent}}}`$ | Z proxy kernel | $`P_{Z\mid X_{\mathrm{latent}}}=\begin{pmatrix}.56&.24&.12&.08\\.12&.52&.24&.12\\.10&.17&.23&.50\end{pmatrix}`$. Rows index latent classes 0–2 and columns index proxy categories 0–3. |
| $`\Pr(Z=j\mid X_{\mathrm{latent}}=u)`$ | Conditional law of Z | $`\Pr(Z=j\mid X_{\mathrm{latent}}=u)=(P_{Z\mid X_{\mathrm{latent}}})_{uj}`$. Category index $`j=0,1,2,3`$. |
| $`P_{W\mid X_{\mathrm{latent}}}`$ | W proxy kernel | $`P_{W\mid X_{\mathrm{latent}}}=\begin{pmatrix}.50&.28&.13&.09\\.14&.49&.16&.21\\.12&.17&.27&.44\end{pmatrix}`$. Rows index latent classes 0–2 and columns index proxy categories 0–3. |
| $`\Pr(W=j\mid X_{\mathrm{latent}}=u)`$ | Conditional law of W | $`\Pr(W=j\mid X_{\mathrm{latent}}=u)=(P_{W\mid X_{\mathrm{latent}}})_{uj}`$. Category index $`j=0,1,2,3`$. |
| $`\mathrm{logit}\,\Pr(A=1\mid x,u,z)`$ | Binary treatment log odds | $`\mathrm{logit}\,\Pr(A=1\mid x,u,z)=-.5+.65x+.6u+.25z`$. |
| $`\gamma`$ | Outcome offsets | $`\gamma=(-1,.25,1)`$. Index by latent class $`u`$. |
| $`\mathrm{logit}\,\Pr(Y=1\mid a,x,u)`$ | Binary outcome log odds | $`\mathrm{logit}\,\Pr(Y=1\mid a,x,u)=-1.4+\gamma_u+.6x+a(.35+.6x+.3u)`$. |
| $`a,x,u,z`$ | Realizations | Values of A, X, X_latent and Z, respectively. A and X take values 0 or 1. |
| $`\mathrm{logit}(p)`$ | Log odds | $`\mathrm{logit}(p)=\log(p/(1-p))`$. |
| $`n`$ | Scenario size | 500 independent replicates at each of `n` = 500 and 2,000. Count individuals per table. |
| Fixed parameters | Calibration | Benchmark-specific categorical calibration under the Cui proxy assumptions. All scenarios use the displayed parameters. |

## Data-generating process and estimand

- **Estimand.** Average treatment effect (ATE) on the risk-difference scale. $`\mathbb{E}[Y(1)-Y(0)]=\Pr(Y(1)=1)-\Pr(Y(0)=1)`$, comparing treatment with no treatment across the simulated population.
- **Truth check.** Average the structural outcome probabilities under each treatment over X and X_latent, then subtract. Independently enumerate the outcome risks and conditional probabilities of W given (Z, A, X), solve the bridge by pseudoinverse within each (A, X) stratum, and average its treatment contrast over (W, X). A simulation with independent Bernoulli outcome draws provides a further check.

## Benchmark comparison

- **Output and comparator.** Compare the crude risk difference, the risk difference standardized for X, and a proximal estimator using a rank-three truncated or regularized bridge. Multiple valid bridge solutions are expected and do not count as estimation failures. Each method receives the same observed inputs and returns one scalar point estimate per replicate, optionally with lower and upper endpoints of a 95% confidence interval.
- **Scoring and replication.** Use 500 independent replicates at each of `n` = 500 and 2,000. Compute bias and root mean squared error against the intervention reference across finite point estimates separately at each size, weighting the two size-specific scores equally in the summary. Count errors, missing estimates and nonfinite estimates as failures out of all attempted replicates. For methods reporting intervals, report coverage and mean length among valid intervals and count missing, nonfinite or reversed intervals separately.

## Materials and access

- **Public materials.** [Cui et al., *Semiparametric Proximal Causal Inference*](https://doi.org/10.1080/01621459.2023.2191817). See also the [open manuscript](https://arxiv.org/abs/2011.08411). Publications and linked code retain their respective sharing terms.
- **Reproduction and protected materials.** In the private review package, open `contributions/proximal-cui-2024-guide-overcomplete-categorical-risk-v1/`, install the dependencies with `python -m pip install -r requirements.txt`, then run `python verify.py`. It regenerates the 128-row verification table, checks its columns, finiteness and seed reproducibility, and compares simulated interventions with the analytic reference. Keep the full generator, configurations, evaluation seeds, held-out tables and reference results in private review.
