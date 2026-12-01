# ATE with correlated high-dimensional Gaussian covariates and linear arm means

## Research question

- **Primary domain.** `ate`
- **Keywords.** High dimensional covariates; AR1 correlation; Linear arm means
- **Question and intended use.** Migrate this documented mechanism as an ATE evaluation candidate, retaining every scenario within its mechanism family. Scientific acceptance remains pending.
- **Behavior under test.** Recover the population intervention contrast under the covariate, assignment and outcome structure below. Source versions with distinct mechanisms are retained separately.

## Study design and data source

Additional accessible source: [author-hosted published paper](https://imai.fas.harvard.edu/research/files/hdCBPS.pdf).

- **Motivation and references.** [Yang Ning, Sida Peng and Kosuke Imai (2020). Robust estimation of causal effects via a high-dimensional covariate balancing propensity score. Biometrika, 107(3):533–554. DOI 10.1093/biomet/asaa020](https://doi.org/10.1093/biomet/asaa020). Inherited locator: Section 5, PDF pp.17–18; journal pp.549–550; unnumbered covariate, propensity and two linear potential-outcome equations; scenario (A), Table 1. These are legacy source claims, not new verification of the original paper.
- **Population and sampling.** independent individual; d=1000 or 2000 against source n=500 is high-dimensional. The conditional laws directly use X1–X10 only; other coordinates are correlated, not independent noise padding. AR(1) dependence is within each person; people are independent. Logistic assignment is nonlinear; combining arm-specific means gives A*X5–X10 interactions. Independent treatment/noise random draws conditional on covariates; no clusters or panel structure.. Scenario settings are preserved below. A proposed n=128 smoke check is distinct from the cited paper sample sizes and estimator experiments.
- **Source adaptations.** Source treatment indicator is named A in the observed output; no scientific change. Independently implemented Python/NumPy sampler; source estimator fitting and large simulation replications are outside this collection task.

## DAG and identification

- **Variables and causal structure.** X groups the observed baseline coordinates. Independent disturbances with one child are omitted from the diagram. Equations retain source notation. Source treatment W, where present, corresponds to A in the graph.
- **DAG edges.** `X -> A, X -> Y, A -> Y`
- **Assumptions.** Consistency and no interference across independent individuals. Conditional exchangeability given observed baseline X under the declared synthetic assignment. Pointwise positivity; no uniform overlap bound claimed for unbounded Gaussian logistic settings.

```mermaid
flowchart LR
  A["A (treatment)"]
  X["X (baseline covariates)"]
  Y["Y (outcome)"]
  X --> A
  X --> Y
  A --> Y
```

## Variables and data-generating process

- **Variables and observed input.** One row per sampled individual, with only the observed columns in the table below. Potential outcomes, latent variables, noise, oracle propensity and truth are withheld from estimators. W is the legacy treatment column where retained by code, with a one-to-one rename to A for analysis.
- **Draw order and scenarios.** Follow the conditional sampling laws below; all source independence conventions and shared draws are preserved in the adaptations. Each scenario fixes its parameter dictionary across replicate tables.  Normalizations are deterministic, not additional coefficient draws.

### Structural equations

- **Structural parents.** `X -> A, X -> Y, A -> Y`

```math
X \sim \mathcal{N}_{d}(0,\Sigma), \Sigma[j,k]=\rho^{\lvert j-k\rvert}
```

```math
\rho=0.5.
```

```math
s=-X_{1}+X_{2}/2-X_{3}/4-X_{4}/10-X_{5}/10+X_{6}/10
```

```math
p=1-1/(1+\exp(s))=\mathrm{expit}(s)
```

```math
A\mid X\sim \mathrm{Bernoulli}(p).
```

```math
Y^{(1)}=2+0.137\cdot (X_{5}+X_{6}+X_{7}+X_{8})+\varepsilon_{1}
```

```math
Y^{(0)}=1+0.291\cdot (X_{5}+X_{6}+X_{7}+X_{8}+X_{9}+X_{10})+\varepsilon_{0}.
```

```math
\varepsilon_{0},\varepsilon_{1}\overset{\mathrm{iid}}{\sim} \mathcal{N}(0,1)
```

```math
Y=A\cdot Y^{(1)}+(1-A)\cdot Y^{(0)}.
```

The following inherited equations and conditions are retained explicitly, including prose that is not represented by a display-math block:

- X ~ N_d(0,Sigma), Sigma[j,k]=rho**abs(j-k), rho=0.5.
- s=-X1+X2/2-X3/4-X4/10-X5/10+X6/10; p=1-1/(1+exp(s))=expit(s); A|X~Bernoulli(p).
- Y(1)=2+0.137*(X5+X6+X7+X8)+epsilon1; Y(0)=1+0.291*(X5+X6+X7+X8+X9+X10)+epsilon0.
- epsilon0,epsilon1 iid N(0,1), independent of X and treatment randomization; Y=A*Y(1)+(1-A)*Y(0).

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| i,n | Individual index and table size | i=1,...,n; independent rows under the declared factorization. |
| A,W,a,Y | Treatment aliases, intervention and observed outcome | A=W when the source uses W for treatment; a in {0,1}; Y is the outcome under assigned treatment. |
| exp,log,expit | Functions | Natural exponential/logarithm; expit(z)=1/(1+exp(-z)). |
| X_j,j,d,Sigma,rho | Observed Gaussian coordinates and covariance | d=1000; j=1,...,d; X~N_d(0,Sigma); Sigma_jk=0.5^\|j-k\|; rho=0.5. |
| s,p | Assignment index and propensity | s=-X1+X2/2-X3/4-X4/10-X5/10+X6/10; p=expit(s). |
| mu_0,mu_1 | Arm means | mu0=1+0.291(X5+X6+X7+X8+X9+X10); mu1=2+0.137(X5+X6+X7+X8). |
| epsilon_0,epsilon_1,Y(a) | Potential-outcome noises and responses | Independent standard normal noises, independent of X and assignment; Y(a)=mu_a(X)+epsilon_a. |
| X1 through X1000 | Observed covariates | Coordinate laws above; 1000 observed columns. |
| `A` | treatment | {'dtype': 'binary', 'min': '0', 'max': '1', 'observed': 'true'}; law below. |
| `Y` | outcome | {'dtype': 'float', 'min': '', 'max': '', 'observed': 'true'}; law below. |
| `dimension` | Fixed scenario parameter | 1000 |
| `rho` | Fixed scenario parameter | 0.5 |
| `propensity_coefficients` | Fixed scenario parameter | [-1, 0.5, -0.25, -0.1, -0.1, 0.1] |
| `intercept_control` | Fixed scenario parameter | 1.0 |
| `intercept_treated` | Fixed scenario parameter | 2.0 |
| `coefficient_control` | Fixed scenario parameter | 0.291 |
| `coefficient_treated` | Fixed scenario parameter | 0.137 |
| `noise_sd` | Fixed scenario parameter | 1.0 |

Scenario dictionaries (inherited public settings, not newly chosen parameters):

- `original`: {"dimension": 1000, "rho": 0.5, "propensity_coefficients": [-1, 0.5, -0.25, -0.1, -0.1, 0.1], "intercept_control": 1.0, "intercept_treated": 2.0, "coefficient_control": 0.291, "coefficient_treated": 0.137, "noise_sd": 1.0}. Truth: 1.0. E[Xj]=0 and E[epsilon_a]=0. Therefore E[Y(1)]=2 and E[Y(0)]=1, so ATE=1. Correlation changes efficiency, not these marginal means.

## Data-generating process and estimand

- **Estimand.** ATE: $E[Y(1)-Y(0)]$, the average intervention contrast over the full specified population, on the original outcome scale. E[Y(1)-Y(0)] in the full declared covariate population; treatment 1 versus 0; population, not sample-conditional, target.
- **Truth check.** Use the scenario-specific derivations and numerical reference values above. References are inherited public teaching values, not claims of completed benchmark estimation. Distinguish exact constant contrasts from quadrature approximations and verify convergence for the latter.

## Benchmark comparison

A concrete regularized standardization comparator fits a separate ridge regression of Y on all observed X coordinates in each arm: minimize mean squared error plus the sum of squared slope coefficients (penalty coefficient 1, unpenalized intercept). Standardize each coordinate using the training-arm mean and population-standard-deviation formula; replace a zero standard deviation by 1. Predict both arms for every row and average their difference. This intentionally simple linear model can be misspecified; it is a reproducible comparator, not an oracle. The baseline definitions and penalty are editorial proposals, not methods reported in the source.

- **Output and comparator.** Proposed scalar ATE with optional 95% interval. Compare outcome-regression standardization, IPW and cross-fitted AIPW using identical observed inputs; freeze nuisance learners before evaluation. For missing covariates use a method justified by the documented missingness model and label complete-case estimates as diagnostics. Randomized designs may use difference in means. No performance is asserted.
- **Scoring and replication.** Unexecuted editorial proposal: 1000 independent tables per inherited scenario at its source reference n when supplied, otherwise n=500. Report bias, RMSE, valid-interval coverage and length with Monte Carlo uncertainty separately by scenario. Count all missing, nonfinite and errored estimates as failures out of all attempts; give valid-result denominators.  Do not pool scenarios or equate a generator smoke check with a method benchmark.

## Materials and access

- **Public materials.** [record](../../../../dgp-submissions/registry/drafts/ate-ning-peng-imai-2020-06-03-ar1-linear-v1.json); [draft](../../../../dgp-submissions/registry/drafts/ate-ning-peng-imai-2020-06-03-ar1-linear-v1.md); [generator](../../../../dgp-submissions/registry/generators/ate-ning-peng-imai-2020-06-03-ar1-linear-v1.py); [archive](../../../../dgp-submissions/incoming/ate-ning-peng-imai-2020-06-03-ar1-linear-v1.zip). Preserve existing attribution and sharing terms; no new license is asserted.
- **Reproduction and protected materials.** In an isolated Python/NumPy environment without credentials, select each named parameter dictionary from archive config.json, call `generator.generate(config,n=128,seed=1729)` and the archive truth function, and verify observed schema, binary assignment, missingness mask where applicable, finite nonmissing values and the reference derivation. Record software versions. Keep shared-centre draw levels and n-dependent shift scaling intact. The archived generator and truth function were checked at n=128 and seed=1729 during migration; this is a generator/truth check, not an estimator benchmark. Future held-out seeds, evaluation tables and truths require separate private review.
