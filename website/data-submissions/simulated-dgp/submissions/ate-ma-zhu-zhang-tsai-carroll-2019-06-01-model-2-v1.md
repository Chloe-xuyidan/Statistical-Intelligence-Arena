# 线性处理评分与交叉乘积结果

## Research question

- **Primary domain.** `ate`
- **Keywords.** Correlated Gaussian covariates; Nonlinear outcome; Constant effect
- **Question and intended use.** Migrate this documented mechanism as an ATE evaluation candidate, retaining every scenario within its mechanism family. Scientific acceptance remains pending.
- **Behavior under test.** Recover the population intervention contrast under the covariate, assignment and outcome structure below. Source versions with distinct mechanisms are retained separately.

## Study design and data source

- **Motivation and references.** [Shujie Ma, Liping Zhu, Zhiwei Zhang, Chih-Ling Tsai and Raymond J. Carroll (2019). A robust and efficient approach to causal inference based on sparse sufficient dimension reduction. The Annals of Statistics 47(3):1505–1535. DOI 10.1214/18-AOS1722](https://doi.org/10.1214/18-AOS1722). Inherited locator: Section 7.2, PDF p.14 / journal p.1518, unnumbered Models 1 and 2 and shared X/noise paragraph; Section 7.3 PDF p.17 / journal p.1521 confirms ATE=1; collected Model 2. These are legacy source claims, not new verification of the original paper.
- **Population and sampling.** independent individual; Independent individuals; AR(1) Gaussian covariance within each individual. Outcome errors and treatment randomization use independent local draws.. Scenario settings are preserved below. A proposed n=128 smoke check is distinct from the cited paper sample sizes and estimator experiments.
- **Source adaptations.** Rename source treatment D or W to A; observed conditional law unchanged. Independent Python/NumPy implementation; no source estimator fitting or reported performance tables are reproduced.

## DAG and identification

- **Variables and causal structure.** X groups the observed baseline coordinates. Independent disturbances with one child are omitted from the diagram. Equations retain source notation. Source treatment W, where present, corresponds to A in the graph.
- **DAG edges.** `X -> A, X -> Y, A -> Y`
- **Assumptions.** Consistency and no interference across independent individuals. Treatment independent of outcome error conditional on observed X; source conditional exchangeability. Positive probability for each treatment at every finite X; no trimming or new clipping.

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
X\sim \mathcal{N}_{20}(0,\Sigma), \Sigma[j,k]=0.5^{\lvert j-k\rvert}
```

```math
p(X)=\mathrm{expit}((X_{1}+X_{2}+X_{3})/2)
```

```math
A\mid X\sim \mathrm{Bernoulli}(p).
```

```math
Y=A+(X_{1}+2)\cdot (X_{2}+X_{3}+2)+\varepsilon
```

```math
\varepsilon\sim \mathcal{N}(0,1)
```

The following inherited equations and conditions are retained explicitly, including prose that is not represented by a display-math block:

- X~N_20(0,Sigma), Sigma[j,k]=0.5**abs(j-k); independent individuals.
- p(X)=expit((X1+X2+X3)/2); A|X~Bernoulli(p).
- Y=A+(X1+2)*(X2+X3+2)+epsilon; epsilon~N(0,1), independent across individuals and of X/assignment randomness.

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| i,n | Individual index and table size | i=1,...,n; independent rows under the declared factorization. |
| A,W,a,Y | Treatment aliases, intervention and observed outcome | A=W when the source uses W for treatment; a in {0,1}; Y is the outcome under assigned treatment. |
| exp,log,expit | Functions | Natural exponential/logarithm; expit(z)=1/(1+exp(-z)). |
| X_j,j,Sigma | Observed Gaussian coordinates and covariance | j=1,...,20; X~N_20(0,Sigma); Sigma_jk=0.5^\|j-k\|. |
| p(X),mu_a(X) | Propensity and arm mean | p=expit((X1+X2+X3)/2); mu_a=a+(X1+2)(X2+X3+2). |
| epsilon | Outcome noise | Independent N(0,1); Y=mu_A(X)+epsilon. |
| `X1` | covariate | {'dtype': 'float', 'min': '', 'max': '', 'observed': 'true'}; law below. |
| `X2` | covariate | {'dtype': 'float', 'min': '', 'max': '', 'observed': 'true'}; law below. |
| `X3` | covariate | {'dtype': 'float', 'min': '', 'max': '', 'observed': 'true'}; law below. |
| `X4` | covariate | {'dtype': 'float', 'min': '', 'max': '', 'observed': 'true'}; law below. |
| `X5` | covariate | {'dtype': 'float', 'min': '', 'max': '', 'observed': 'true'}; law below. |
| `X6` | covariate | {'dtype': 'float', 'min': '', 'max': '', 'observed': 'true'}; law below. |
| `X7` | covariate | {'dtype': 'float', 'min': '', 'max': '', 'observed': 'true'}; law below. |
| `X8` | covariate | {'dtype': 'float', 'min': '', 'max': '', 'observed': 'true'}; law below. |
| `X9` | covariate | {'dtype': 'float', 'min': '', 'max': '', 'observed': 'true'}; law below. |
| `X10` | covariate | {'dtype': 'float', 'min': '', 'max': '', 'observed': 'true'}; law below. |
| `X11` | covariate | {'dtype': 'float', 'min': '', 'max': '', 'observed': 'true'}; law below. |
| `X12` | covariate | {'dtype': 'float', 'min': '', 'max': '', 'observed': 'true'}; law below. |
| `X13` | covariate | {'dtype': 'float', 'min': '', 'max': '', 'observed': 'true'}; law below. |
| `X14` | covariate | {'dtype': 'float', 'min': '', 'max': '', 'observed': 'true'}; law below. |
| `X15` | covariate | {'dtype': 'float', 'min': '', 'max': '', 'observed': 'true'}; law below. |
| `X16` | covariate | {'dtype': 'float', 'min': '', 'max': '', 'observed': 'true'}; law below. |
| `X17` | covariate | {'dtype': 'float', 'min': '', 'max': '', 'observed': 'true'}; law below. |
| `X18` | covariate | {'dtype': 'float', 'min': '', 'max': '', 'observed': 'true'}; law below. |
| `X19` | covariate | {'dtype': 'float', 'min': '', 'max': '', 'observed': 'true'}; law below. |
| `X20` | covariate | {'dtype': 'float', 'min': '', 'max': '', 'observed': 'true'}; law below. |
| `A` | treatment | {'dtype': 'binary', 'min': '0', 'max': '1', 'observed': 'true'}; law below. |
| `Y` | outcome | {'dtype': 'float', 'min': '', 'max': '', 'observed': 'true'}; law below. |
| `dimension` | Fixed scenario parameter | 20 |
| `rho` | Fixed scenario parameter | 0.5 |
| `noise_sd` | Fixed scenario parameter | 1.0 |
| `treatment_effect` | Fixed scenario parameter | 1.0 |
| `propensity_scale` | Fixed scenario parameter | 0.5 |
| `outcome_shift` | Fixed scenario parameter | 2.0 |

Scenario dictionaries (inherited public settings, not newly chosen parameters):

- `original`: {"dimension": 20, "rho": 0.5, "noise_sd": 1.0, "treatment_effect": 1.0, "propensity_scale": 0.5, "outcome_shift": 2.0}. Truth: 1.0. Both arms share the same nonlinear baseline, so E[Y|X,A=1]-E[Y|X,A=0]=1 identically and population ATE=1.

## Data-generating process and estimand

- **Estimand.** ATE: $E[Y(1)-Y(0)]$, the average intervention contrast over the full specified population, on the original outcome scale. ATE = E[Y(1)-Y(0)] in the full original covariate population; binary treatment 1 versus 0.
- **Truth check.** Use the scenario-specific derivations and numerical reference values above. References are inherited public teaching values, not claims of completed benchmark estimation. Distinguish exact constant contrasts from quadrature approximations and verify convergence for the latter.

## Benchmark comparison

- **Output and comparator.** Proposed scalar ATE with optional 95% interval. Compare outcome-regression standardization, IPW and cross-fitted AIPW using identical observed inputs; freeze nuisance learners before evaluation. For missing covariates use a method justified by the documented missingness model and label complete-case estimates as diagnostics. Randomized designs may use difference in means. No performance is asserted.
- **Scoring and replication.** Unexecuted editorial proposal: 1000 independent tables per inherited scenario at its source reference n when supplied, otherwise n=500. Report bias, RMSE, valid-interval coverage and length with Monte Carlo uncertainty separately by scenario. Count all missing, nonfinite and errored estimates as failures out of all attempts; give valid-result denominators.  Do not pool scenarios or equate a generator smoke check with a method benchmark.

## Materials and access

- **Public materials.** [record](../../../../dgp-submissions/registry/drafts/ate-ma-zhu-zhang-tsai-carroll-2019-06-01-model-2-v1.json); [draft](../../../../dgp-submissions/registry/drafts/ate-ma-zhu-zhang-tsai-carroll-2019-06-01-model-2-v1.md); [generator](../../../../dgp-submissions/registry/generators/ate-ma-zhu-zhang-tsai-carroll-2019-06-01-model-2-v1.py); [archive](../../../../dgp-submissions/incoming/ate-ma-zhu-zhang-tsai-carroll-2019-06-01-model-2-v1.zip). Preserve existing attribution and sharing terms; no new license is asserted.
- **Reproduction and protected materials.** In an isolated Python/NumPy environment without credentials, select each named parameter dictionary from archive config.json, call `generator.generate(config,n=128,seed=1729)` and the archive truth function, and verify observed schema, binary assignment, missingness mask where applicable, finite nonmissing values and the reference derivation. Record software versions. Keep shared-centre draw levels and n-dependent shift scaling intact. This is a proposed check recipe, not a claim that it was executed in this migration. Future held-out seeds, evaluation tables and truths require separate private review.
