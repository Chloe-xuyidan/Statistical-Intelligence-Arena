# High-dimensional correlated confounding under a sharp null

## Research question

- **Primary domain.** `ate`
- **Keywords.** High-dimensional confounding; Correlated covariates; Sparse outcome model; Limited overlap; Sharp null
- **Question and intended use.** Can a population-effect method handle a dense treatment index and a sparser linear response under correlated covariates? This is a candidate for evaluation.
- **Behavior under test.** All features contribute to the treatment model but only the first twenty enter the response. High correlation within rows and strong treatment separation test regularization and inference.

## Study design and data source

- **Motivation and references.** Zhao, Q. (2019). Covariate balancing propensity score by tailored loss functions. The Annals of Statistics, 47(2), 965–993. DOI 10.1214/18-AOS1698. Section 6.2, manuscript PDF p. 19, and the corresponding Table 3 grid on p. 21. Select the source grid point with 100 propensity terms, 20 outcome terms and treatment signal 2. The paper fits ATT weights. This proposal scores a full-population contrast, which remains zero under the sharp null. [Covariate balancing propensity score by tailored loss functions](https://doi.org/10.1214/18-AOS1698) · [Simulation equations](https://arxiv.org/pdf/1601.05890v3#page=19)
- **Population and sampling.** Each row is one independent individual with 100 correlated Gaussian features. Within a row the correlation decays geometrically with index distance. The source simulation uses 1,000 rows.

## DAG and identification

- **Variables and causal structure.** The baseline vector X drives both observational assignment A and the response Y. Both potential outcomes use the same linear index and disturbance.
- **DAG edges.** `X -> A, X -> Y`
- **Assumptions.** The outcome disturbance is independent of the covariates and treatment draw. Thus the structural outcomes are exchangeable conditional on X, with logistic pointwise overlap. Assume consistency and no interference.

```mermaid
flowchart LR
  X["X (correlated baseline covariates)"]
  A["A (treatment assignment)"]
  Y["Y (continuous response)"]
  X --> A
  X --> Y
```

## Variables and data-generating process

- **Variables and observed input.** Each method receives `X1` through `X100`, binary treatment, and real `Y`. The assignment index and response coefficients are not additional observed columns. The treatment drawn as $A$ is exported as the column `T`.
- **Draw order and scenarios.** Generate each Gaussian row with the source covariance, draw Bernoulli treatment given the dense log odds, and add independent Gaussian response noise. Each call generates one table from a local seeded random-number stream. The review run uses 1000 rows.

### Structural equations

- **Structural parents.** `X -> A, X -> Y`

```math
\begin{aligned}
X_i&\overset{\mathrm{iid}}{\sim}\mathcal{N}_p(0,\Sigma),
&\Sigma_{jk}&=0.5^{|j-k|},\quad{} p=100,\\
\theta_j&=\frac{\mathbf{1}\{j\le s_A\}}{\sqrt{s_A}},\quad{} s_A=100,
& \beta_j&=\frac{\mathbf{1}\{j\le s_Y\}}{\sqrt{s_Y}},\quad{} s_Y=20,\\
e(X_i)&=\{1+\exp(-2X_i^\top\theta)\}^{-1},
& A_i\mid X_i&\sim\mathrm{Bernoulli}\{e(X_i)\},\\
\epsilon_{Y,i}&\sim\mathcal{N}(0,25),\quad{} \epsilon_{Y,i}\perp (X_i,A_i),\\
Y_i&=X_i^\top\beta+\epsilon_{Y,i},&
Y_i(0)&=Y_i(1)=Y_i .
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $i,j,k,p,X_i,\Sigma_{jk}$ | Individual, feature indices, dimension, features and covariance | $p=100$. Draw one normal vector per person with covariance entries $0.5^{\lvert j-k\rvert}$. Export the 100 components in order. |
| $\theta_j,\theta,s_A$ | Treatment coefficient, vector and active count | The first $s_A=100$ components are $1/\sqrt{100}$, multiplied in the log odds by the source signal 2. |
| $\beta_j,\beta,s_Y$ | Outcome coefficient, vector and active count | The first $s_Y=20$ components are $1/\sqrt{20}$, and the remaining ones are zero. |
| $e(X_i),A_i$ | Propensity and treatment | Use the sigmoid of $2X_i^\top\theta$. Map Bernoulli treatment to T. |
| $\epsilon_{Y,i},Y_i,Y_i(0),Y_i(1)$ | Outcome noise and observed or paired responses | Independent centered Gaussian with standard deviation 5. All responses use the same linear mean and noise. |

## Data-generating process and estimand

- **Estimand.** Population average treatment effect (PATE), $E[Y_i(1)-Y_i(0)]$ over the source Gaussian law. The paper's ATT weights target $E[Y_i(1)-Y_i(0)\mid A_i=1]$.
- **Truth check.** Subtract the paired responses with their common disturbance. All unit effects vanish. Independently reconstruct the Gaussian features by AR(1) recursion, then compare the treatment log odds to a transformed uniform draw and verify the common response.

## Benchmark comparison

- **Output and comparator.** Each method returns an estimate and nominal 95% interval using the stated observed columns. Compare cross-fitted AIPW with ridge outcome regressions and regularized logistic propensities to an IPW baseline. Both use the same observed features.
- **Scoring and replication.** For the proposed evaluation, attempt 1,000 independently seeded replicate tables of the selected scenario, using common tables for every method. Score signed bias and RMSE against the declared target. For nominal 95% intervals, also report empirical coverage and mean length among valid runs. Report failed, nonfinite or invalid runs over all attempts separately, with the reasons for exclusions. Keep evaluation assignments and the scoring truth separate from estimator inputs.

## Materials and access

- **Public materials.** The source and its supplement are linked under Study design and data source. Their stated sharing terms apply. The implementation was written separately with AI assistance.
- **Reproduction and protected materials.** The matching review package `ate-zhao-2019-correlated-sharp-null-v1.zip` contains the full generator, configuration, schema, reference calculation, verification code and execution evidence. From the supplied student reference package, a reviewer can run `python collect.py check <extracted-case> --run --n 1000` using the private check's seed and the dependencies in `requirements.txt`. The public coefficients below are source settings. Any protected evaluation fixtures, release seeds, calibration overrides and result tables belong in private review.
