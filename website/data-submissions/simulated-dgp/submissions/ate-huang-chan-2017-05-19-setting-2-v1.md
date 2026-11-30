# 变换观测特征与潜在正态线性结果

## Research question

- **Primary domain.** `ate`
- **Keywords.** Transformed covariates; Nonlinear propensity; Recoverable latent coordinates
- **Question and intended use.** Migrate this documented mechanism as an ATE evaluation candidate, retaining every scenario within its mechanism family. Scientific acceptance remains pending.
- **Behavior under test.** Recover the population intervention contrast under the covariate, assignment and outcome structure below. Source versions with distinct mechanisms are retained separately.

## Study design and data source

- **Motivation and references.** [Ming-Yueh Huang and Kwun Chuen Gary Chan (2017). Joint sufficient dimension reduction and estimation of conditional and average treatment effects. Biometrika, 104(3):583–596. DOI 10.1093/biomet/asx028](https://doi.org/10.1093/biomet/asx028). Inherited locator: Supplement asx028_supp.pdf Section 3.1, PDF/printed p.4, unnumbered Setting 1 and Setting 2 paragraphs; Section 3.4 PDF/printed p.6 for both reported ATEs = 1; main article Section 2.1 PDF p.3 / journal p.585 for estimand and assumptions; collected second setting. These are legacy source claims, not new verification of the original paper.
- **Population and sampling.** independent individual; Three observed covariates affect assignment/outcomes. Do not add +10 to X2 and do not square X4: those are different Kang–Schafer variants, not this source. Internal Z1–Z3 are not learner inputs. Noise definition is inherited from the immediately preceding sentence; this explicit scope interpretation is flagged for human review. Independent treatment/noise random draws conditional on covariates; no clusters or panel structure.. Scenario settings are preserved below. A proposed n=128 smoke check is distinct from the cited paper sample sizes and estimator experiments.
- **Source adaptations.** Source treatment indicator is named A in the observed output; no scientific change. Independently implemented Python/NumPy sampler; source estimator fitting and large simulation replications are outside this collection task. Setting 2 epsilon definitions are read as inherited from Setting 1 in the same paragraph; this explicitly documented scope reading needs human confirmation.

## DAG and identification

- **Variables and causal structure.** X groups the observed baseline coordinates. Independent disturbances with one child are omitted from the diagram. Source latent normals Z can be denoted X_latent; for identification the outcome-relevant Z1=2 log(X1), Z2=X2(1+X1^2) are recoverable from observed X. The displayed graph is the equivalent observed-coordinate outcome representation. Equations retain source notation. Source treatment W, where present, corresponds to A in the graph.
The DAG represents the equivalent observed-coordinate model: Z1=2log(X1) and Z2=X2(1+X1²), so Y(1)=1+2log(X1)+epsilon1 and Y(0)=X2(1+X1²)+epsilon0. Internal Gaussian generation therefore does not add an unobserved outcome parent in this reduced representation.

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

- **Variables and observed input.** One row per sampled individual, with observed columns X1,...,X10,A,Y only. All Z variables are latent generation variables, excluded from estimator input. Potential outcomes, latent variables, noise, oracle propensity and truth are withheld from estimators. W is the legacy treatment column where retained by code, with a one-to-one rename to A for analysis.
- **Draw order and scenarios.** Follow the conditional sampling laws below; all source independence conventions and shared draws are preserved in the adaptations. Each scenario fixes its parameter dictionary across replicate tables.  Normalizations are deterministic, not additional coefficient draws.

### Structural equations

- **Structural parents.** `X -> A, X -> Y, A -> Y`

```math
Z_{1},\ldots ,Z_{10}\overset{\mathrm{iid}}{\sim} \mathcal{N}(0,1).
```

```math
X_{1}=\exp(Z_{1}/2)
```

```math
X_{2}=Z_{2}/(1+\exp(Z_{1}))
```

```math
X_{3}=(Z_{1}\cdot Z_{3}/25+3/5)^{3}
```

```math
X_{4},\ldots ,X_{10}=Z_{4},\ldots ,Z_{10}.
```

```math
p(X)=\mathrm{expit}(X_{1}-X_{2}+X_{3})
```

```math
A\mid X\sim \mathrm{Bernoulli}(p).
```

```math
Y^{(1)}=1+Z_{1}+\varepsilon_{1}
```

```math
Y^{(0)}=Z_{2}+\varepsilon_{0}
```

```math
\varepsilon_0,\varepsilon_1\overset{\mathrm{iid}}\sim N(0,0.1),\quad (\varepsilon_0,\varepsilon_1)\perp(Z,A).
```

```math
Y=A\cdot Y^{(1)}+(1-A)\cdot Y^{(0)}.
```

The following inherited equations and conditions are retained explicitly, including prose that is not represented by a display-math block:

- Z1,...,Z10 iid N(0,1).
- X1=exp(Z1/2); X2=Z2/(1+exp(Z1)); X3=(Z1*Z3/25+3/5)**3; X4,...,X10=Z4,...,Z10.
- p(X)=expit(X1-X2+X3); A|X~Bernoulli(p).
- Y(1)=1+Z1+epsilon1; Y(0)=Z2+epsilon0; epsilon0,epsilon1 as defined in the same paragraph, N(0,1/10) independently; Y=A*Y(1)+(1-A)*Y(0).

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| i,n | Individual index and table size | i=1,...,n; independent rows under the declared factorization. |
| A,W,a,Y | Treatment aliases, intervention and observed outcome | A=W when the source uses W for treatment; a in {0,1}; Y is the outcome under assigned treatment. |
| exp,log,expit | Functions | Natural exponential/logarithm; expit(z)=1/(1+exp(-z)). |
| Z_j,X_j,j | Latent normal and observed transformed coordinates | j=1,...,10; independent Z_j~N(0,1); X1=exp(Z1/2); X2=Z2/(1+exp(Z1)); X3=(Z1 Z3/25+0.6)^3; Xj=Zj for j>=4. |
| p(X),mu_0,mu_1 | Propensity and arm means | p(X)=expit(X1-X2+X3); mu0(X)=X2(1+X1^2); mu1(X)=1+2log(X1). |
| epsilon_0,epsilon_1 | Potential-outcome noises | Independent N(0,0.1), where 0.1 is variance; independent of covariates and assignment randomness. |
| `X1` | covariate | {'dtype': 'float', 'min': '0', 'max': '', 'observed': 'true'}; law below. |
| `X2` | covariate | {'dtype': 'float', 'min': '', 'max': '', 'observed': 'true'}; law below. |
| `X3` | covariate | {'dtype': 'float', 'min': '', 'max': '', 'observed': 'true'}; law below. |
| `X4` | covariate | {'dtype': 'float', 'min': '', 'max': '', 'observed': 'true'}; law below. |
| `X5` | covariate | {'dtype': 'float', 'min': '', 'max': '', 'observed': 'true'}; law below. |
| `X6` | covariate | {'dtype': 'float', 'min': '', 'max': '', 'observed': 'true'}; law below. |
| `X7` | covariate | {'dtype': 'float', 'min': '', 'max': '', 'observed': 'true'}; law below. |
| `X8` | covariate | {'dtype': 'float', 'min': '', 'max': '', 'observed': 'true'}; law below. |
| `X9` | covariate | {'dtype': 'float', 'min': '', 'max': '', 'observed': 'true'}; law below. |
| `X10` | covariate | {'dtype': 'float', 'min': '', 'max': '', 'observed': 'true'}; law below. |
| `A` | treatment | {'dtype': 'binary', 'min': '0', 'max': '1', 'observed': 'true'}; law below. |
| `Y` | outcome | {'dtype': 'float', 'min': '', 'max': '', 'observed': 'true'}; law below. |
| `Z1` | latent | {'dtype': 'float', 'min': '', 'max': '', 'observed': 'false'}; law below. |
| `Z2` | latent | {'dtype': 'float', 'min': '', 'max': '', 'observed': 'false'}; law below. |
| `Z3` | latent | {'dtype': 'float', 'min': '', 'max': '', 'observed': 'false'}; law below. |
| `Z1,...,Z10` | internal pre-transformation Gaussian coordinates | {'observed': False}; law below. |
| `dimension` | Fixed scenario parameter | 10 |
| `noise_sd` | Fixed scenario parameter | 0.31622776601683794 |
| `propensity_coefficients` | Fixed scenario parameter | [1.0, -1.0, 1.0] |
| `intercept_treated` | Fixed scenario parameter | 1.0 |
| `intercept_control` | Fixed scenario parameter | 0.0 |
| `transform_divisor` | Fixed scenario parameter | 25.0 |
| `transform_offset` | Fixed scenario parameter | 0.6 |

Scenario dictionaries (inherited public settings, not newly chosen parameters):

- `original`: {"dimension": 10, "noise_sd": 0.31622776601683794, "propensity_coefficients": [1.0, -1.0, 1.0], "intercept_treated": 1.0, "intercept_control": 0.0, "transform_divisor": 25.0, "transform_offset": 0.6}. Truth: 1.0. E[Z1]=E[Z2]=0, so ATE=1. Conditional means in observed coordinates are 1+2*log(X1) and X2*(1+X1**2). Thus mean exchangeability can be stated given observed X; latent generation does not imply hidden confounding here.

## Data-generating process and estimand

- **Estimand.** ATE: $E[Y(1)-Y(0)]$, the average intervention contrast over the full specified population, on the original outcome scale. E[Y(1)-Y(0)] in the full declared covariate population; treatment 1 versus 0; population, not sample-conditional, target.
- **Truth check.** Use the scenario-specific derivations and numerical reference values above. References are inherited public teaching values, not claims of completed benchmark estimation. Distinguish exact constant contrasts from quadrature approximations and verify convergence for the latter.

## Benchmark comparison

- **Output and comparator.** Proposed scalar ATE with optional 95% interval. Compare outcome-regression standardization, IPW and cross-fitted AIPW using identical observed inputs; freeze nuisance learners before evaluation. For missing covariates use a method justified by the documented missingness model and label complete-case estimates as diagnostics. Randomized designs may use difference in means. No performance is asserted.
- **Scoring and replication.** Unexecuted editorial proposal: 1000 independent tables per inherited scenario at its source reference n when supplied, otherwise n=500. Report bias, RMSE, valid-interval coverage and length with Monte Carlo uncertainty separately by scenario. Count all missing, nonfinite and errored estimates as failures out of all attempts; give valid-result denominators.  Do not pool scenarios or equate a generator smoke check with a method benchmark.

## Materials and access

- **Public materials.** [record](../../../../dgp-submissions/registry/drafts/ate-huang-chan-2017-05-19-setting-2-v1.json); [draft](../../../../dgp-submissions/registry/drafts/ate-huang-chan-2017-05-19-setting-2-v1.md); [generator](../../../../dgp-submissions/registry/generators/ate-huang-chan-2017-05-19-setting-2-v1.py); [archive](../../../../dgp-submissions/incoming/ate-huang-chan-2017-05-19-setting-2-v1.zip). Preserve existing attribution and sharing terms; no new license is asserted.
- **Reproduction and protected materials.** In an isolated Python/NumPy environment without credentials, select each named parameter dictionary from archive config.json, call `generator.generate(config,n=128,seed=1729)` and the archive truth function, and verify observed schema, binary assignment, missingness mask where applicable, finite nonmissing values and the reference derivation. Record software versions. Keep shared-centre draw levels and n-dependent shift scaling intact. This is a proposed check recipe, not a claim that it was executed in this migration. Future held-out seeds, evaluation tables and truths require separate private review.
