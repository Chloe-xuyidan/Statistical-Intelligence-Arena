# ATE with randomized treatment and rare individual responses

## Research question

- **Primary domain.** `ate`
- **Keywords.** Rare responders; Randomized treatment; Mixture outcome
- **Question and intended use.** Migrate this documented mechanism as an ATE evaluation candidate, retaining every scenario within its mechanism family. Scientific acceptance remains pending.
- **Behavior under test.** Recover the population intervention contrast under the covariate, assignment and outcome structure below. Source versions with distinct mechanisms are retained separately.

## Study design and data source

Additional accessible source: [source full text](https://arxiv.org/html/1510.04342v4).

- **Motivation and references.** [Stefan Wager and Susan Athey (2018). Estimation and Inference of Heterogeneous Treatment Effects using Random Forests. Journal of the American Statistical Association, 113(523):1228–1242. DOI 10.1080/01621459.2017.1319839](https://doi.org/10.1080/01621459.2017.1319839). Inherited locator: arXiv:1510.04342v4 Appendix B, PDF p.31, unnumbered paragraph beginning “We are in a randomized controlled trial”, equation $`Y_i=2W_iA_i+\epsilon_i`$ and noise/Bernoulli definitions. These are legacy source claims, not new verification of the original paper.
- **Population and sampling.** independent individual; All ten observed covariates are irrelevant; effective_dimension=0 and high_dimensional=false. Latent B is never returned. No observed covariate interaction/nonlinear mean is claimed; mixture non-Gaussianity is described separately. Independent treatment/noise random draws conditional on covariates; no clusters or panel structure.. Scenario settings are preserved below. A proposed $`n=128`$ smoke check is distinct from the cited paper sample sizes and estimator experiments.
- **Source adaptations.** Population ATE uses the constant source conditional mean effect 0.1; source pointwise forest-inference experiment is not reproduced. Source treatment indicator is named A in the observed output; no scientific change. Independently implemented Python/NumPy sampler; source estimator fitting and large simulation replications are outside this collection task. Rename source rare-response A_i to latent B to avoid confusion with treatment; B is not exported.

## DAG and identification

- **Variables and causal structure.** X groups the observed baseline coordinates. Independent disturbances with one child are omitted from the diagram. Baseline X is inactive; the independent binary response B has only Y as a child and remains explicit in equations. Equations retain source notation. Source treatment W, where present, corresponds to A in the graph.
- **DAG edges.** `A -> Y`
- **Assumptions.** Consistency and no interference across independent individuals. Conditional exchangeability given observed baseline X under the declared synthetic assignment. Pointwise positivity; no uniform overlap bound claimed for unbounded Gaussian logistic settings.

```mermaid
flowchart LR
  A["A (treatment)"]
  Y["Y (outcome)"]
  A --> Y
```

## Variables and data-generating process

- **Variables and observed input.** One row per sampled individual, with observed columns X1,...,X10,A,Y only. B is latent and excluded from estimator input. Potential outcomes, latent variables, noise, oracle propensity and truth are withheld from estimators. W is the legacy treatment column where retained by code, with a one-to-one rename to A for analysis.
- **Draw order and scenarios.** Follow the conditional sampling laws below; all source independence conventions and shared draws are preserved in the adaptations. Each scenario fixes its parameter dictionary across replicate tables.  Normalizations are deterministic, not additional coefficient draws.

### Structural equations

- **Structural parents.** `A -> Y`

```math
X\sim \mathrm{Uniform}([0,1]^{10})
```

```math
A\sim \mathrm{Bernoulli}(0.5)
```

```math
B\sim \mathrm{Bernoulli}(0.05)
```

```math
\varepsilon\sim \mathcal{N}(0,0.1^{2})
```

```math
Y=2\cdot A\cdot B+\varepsilon
```

Assignment is independent of the baseline covariates. The latent response indicator and the outcome disturbance are independent of each other and of the covariates and assignment. In the source, $W$ denotes treatment $A$ and $A_i$ denotes the latent response indicator $B$.

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`i,n`$ | Individual index and table size | $i=1,\ldots,n$; independent rows under the declared factorization. |
| $`A,W,a,Y`$ | Treatment aliases, intervention and observed outcome | $A=W$ when the source uses $W$ for treatment. The binary intervention is $`a\in\{0,1\}`$, and $Y$ is the response under the assigned treatment. |
| $`\exp,\log,\mathrm{expit}`$ | Functions | Natural exponential and logarithm, and $`\mathrm{expit}(z)=1/(1+\exp(-z))`$. |
| $`X_j,j`$ | Inactive observed baseline | $j=1,\ldots,10$. The covariates are independent $\mathrm{Uniform}(0,1)$ draws. |
| $`B,\epsilon`$ | Latent response indicator and noise | $B\sim\mathrm{Bernoulli}(0.05)$ and $\epsilon\sim N(0,0.1^2)$, mutually independent and independent of $X$ and $A$. |
| $`Y(a),\mu_a`$ | Potential outcome and arm mean | $Y(a)=2aB+\epsilon$ and $\mu_a=0.1a$. Assignment is $A\sim\mathrm{Bernoulli}(0.5)$, independent of $X$. The treated outcome is a normal mixture. |
| `X1` | covariate | {'dtype': 'float', 'min': '0', 'max': '1', 'observed': 'true'}; law below. |
| `X2` | covariate | {'dtype': 'float', 'min': '0', 'max': '1', 'observed': 'true'}; law below. |
| `X3` | covariate | {'dtype': 'float', 'min': '0', 'max': '1', 'observed': 'true'}; law below. |
| `X4` | covariate | {'dtype': 'float', 'min': '0', 'max': '1', 'observed': 'true'}; law below. |
| `X5` | covariate | {'dtype': 'float', 'min': '0', 'max': '1', 'observed': 'true'}; law below. |
| `X6` | covariate | {'dtype': 'float', 'min': '0', 'max': '1', 'observed': 'true'}; law below. |
| `X7` | covariate | {'dtype': 'float', 'min': '0', 'max': '1', 'observed': 'true'}; law below. |
| `X8` | covariate | {'dtype': 'float', 'min': '0', 'max': '1', 'observed': 'true'}; law below. |
| `X9` | covariate | {'dtype': 'float', 'min': '0', 'max': '1', 'observed': 'true'}; law below. |
| `X10` | covariate | {'dtype': 'float', 'min': '0', 'max': '1', 'observed': 'true'}; law below. |
| `A` | treatment | {'dtype': 'binary', 'min': '0', 'max': '1', 'observed': 'true'}; law below. |
| `Y` | outcome | {'dtype': 'float', 'min': '', 'max': '', 'observed': 'true'}; law below. |
| `B` | latent | {'dtype': 'binary', 'min': '0', 'max': '1', 'observed': 'false'}; law below. |
| `B` | unobserved independent response indicator | {'observed': False}; law below. |
| `dimension` | Fixed scenario parameter | 10 |
| `noise_sd` | Fixed scenario parameter | 0.1 |
| `treatment_probability` | Fixed scenario parameter | 0.5 |
| `response_probability` | Fixed scenario parameter | 0.05 |
| `response_magnitude` | Fixed scenario parameter | 2.0 |

### Scenario settings

The fixed settings above define scenario `original`.

## Data-generating process and estimand

- **Estimand.** ATE: $E[Y(1)-Y(0)]$, the average intervention contrast over the full specified population, on the original outcome scale. $`\mathbb{E}[Y(1)-Y(0)]`$ in the full declared covariate population; treatment 1 versus 0; population, not sample-conditional, target.
- **Truth check.** $\mathbb{E}[Y(1)-Y(0)]=2\mathbb{E}[B]=2(0.05)=0.1$. The individual contrasts are 0 or 2, with a constant conditional mean contrast of 0.1. The treated outcome is a normal mixture.

## Benchmark comparison

Use the difference of arm means as the primary baseline; assignment probability 0.5 is known by design, and empty arms count as failures. A concrete regularized standardization comparator fits a separate ridge regression of Y on all observed X coordinates in each arm: minimize mean squared error plus the sum of squared slope coefficients (penalty coefficient 1, unpenalized intercept). Standardize each coordinate using the training-arm mean and population-standard-deviation formula; replace a zero standard deviation by 1. Predict both arms for every row and average their difference. This intentionally simple linear model can be misspecified; it is a reproducible comparator, not an oracle. The baseline definitions and penalty are editorial proposals, not methods reported in the source.

- **Output and comparator.** Proposed scalar ATE with optional 95% interval. Compare outcome-regression standardization, IPW and cross-fitted AIPW using identical observed inputs; freeze nuisance learners before evaluation. For missing covariates use a method justified by the documented missingness model and label complete-case estimates as diagnostics. Randomized designs may use difference in means. No performance is asserted.
- **Scoring and replication.** Unexecuted editorial proposal: 1000 independent tables per inherited scenario at its source reference n when supplied, otherwise $`n=500`$. Report bias, RMSE, valid-interval coverage and length with Monte Carlo uncertainty separately by scenario. Count all missing, nonfinite and errored estimates as failures out of all attempts; give valid-result denominators.  Do not pool scenarios or equate a generator smoke check with a method benchmark.

## Materials and access

- **Public materials.** [record](../../../../dgp-submissions/registry/drafts/ate-wager-athey-2018-06-06-rare-response-v1.json); [draft](../../../../dgp-submissions/registry/drafts/ate-wager-athey-2018-06-06-rare-response-v1.md); [generator](../../../../dgp-submissions/registry/generators/ate-wager-athey-2018-06-06-rare-response-v1.py); [archive](../../../../dgp-submissions/incoming/ate-wager-athey-2018-06-06-rare-response-v1.zip). Preserve existing attribution and sharing terms; no new license is asserted.
- **Reproduction and protected materials.** In an isolated Python/NumPy environment without credentials, select each named parameter dictionary from archive config.json, call `generator.generate(config,n=128,seed=1729)` and the archive truth function, and verify observed schema, binary assignment, missingness mask where applicable, finite nonmissing values and the reference derivation. Record software versions. Keep shared-centre draw levels and n-dependent shift scaling intact. The archived generator and truth function were checked at $`n=128`$ and seed=1729 during migration; this is a generator/truth check, not an estimator benchmark. Future held-out seeds, evaluation tables and truths require separate private review.
