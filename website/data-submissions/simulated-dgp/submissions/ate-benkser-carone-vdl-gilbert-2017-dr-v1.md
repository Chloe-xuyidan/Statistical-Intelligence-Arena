# Binary-outcome observational ATE design with nonlinear treatment and outcome regressions

## Research question

- **Primary domain.** `ate`
- **Keywords.** Binary outcome; Logistic interaction; Bounded overlap
- **Question and intended use.** Migrate this documented mechanism as an ATE evaluation candidate, retaining every scenario within its mechanism family. Scientific acceptance remains pending.
- **Behavior under test.** Recover the population intervention contrast under the covariate, assignment and outcome structure below. Source versions with distinct mechanisms are retained separately.

## Study design and data source

- **Motivation and references.** [Benkeser, D., Carone, M., van der Laan, M. J. and Gilbert, P. B. (2017). Doubly robust nonparametric inference on the average treatment effect. Biometrika 104(4), 863–880. DOI: 10.1093/biomet/asx053.](https://doi.org/10.1093/biomet/asx053). Inherited locator: Section 5.1, 'Data-generating mechanism and crossvalidation set-up'; PMC full-text HTML lines 301–304; printed journal pages approximately 870–871. Equations are unnumbered in the prose. PDF page number not visually verified in this run. Exact expressions transcribed from PMC full-text text rendering.. These are legacy source claims, not new verification of the original paper.
- **Population and sampling.** individual; iid individuals; within individual, A depends on W and Y depends on (A,W); W1 and W2 are mutually independent as specified in Section 5.1.. Scenario settings are preserved below. A proposed n=128 smoke check is distinct from the cited paper sample sizes and estimator experiments.
- **Source adaptations.**

## DAG and identification

- **Variables and causal structure.** X groups the observed baseline coordinates. Independent disturbances with one child are omitted from the diagram. Equations retain source notation. Source W1,W2 correspond to observed X1,X2 in the graph; A is treatment.
- **DAG edges.** `X -> A, X -> Y, A -> Y`
- **Assumptions.** Consistency and well-defined binary treatment interventions. Conditional exchangeability: (Y(0),Y(1)) independent of A given W. Positivity: 0 < P(A=1|W=w) < 1 on the support of W; here the expit probability is strictly between zero and one for every finite w in the bounded support. Independent sampling of individuals; no interference.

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

- **Variables and observed input.** One row per sampled individual, with only the observed columns in the table below. Potential outcomes, latent variables, noise, oracle propensity and truth are withheld from estimators. The treatment column is A; W=(W1,W2) denotes the baseline covariate vector.
- **Draw order and scenarios.** Follow the conditional sampling laws below; all source independence conventions and shared draws are preserved in the adaptations. Each scenario fixes its parameter dictionary across replicate tables.  Normalizations are deterministic, not additional coefficient draws.

### Structural equations

- **Structural parents.** `X -> A, X -> Y, A -> Y`

```math
W_{1} \sim \mathrm{Uniform}(-2, 2)
```

```math
W_{2} \sim \mathrm{Bernoulli}(1/2)
```

```math
A \mid  W=(w_{1},w_{2}) \sim \mathrm{Bernoulli}(g_{0}(w_{1},w_{2}))
```

```math
g_{0}(w_{1},w_{2})=\mathrm{expit}(-w_{1} + 2\cdot w_{1}\cdot w_{2})
```

```math
Y \mid  A=\text{ a },W=w \sim \mathrm{Bernoulli}(\mathrm{Qbar0}(\text{ a },w))
```

```math
\mathrm{Qbar0}(\text{ a },w)=\mathrm{expit}(0.2\cdot \text{ a } - w_{1} + 2\cdot w_{1}\cdot w_{2})
```

The following inherited equations and conditions are retained explicitly, including prose that is not represented by a display-math block:

- Baseline covariate W1: W1 ~ Uniform(-2, 2)
- Baseline covariate W2: W2 ~ Bernoulli(1/2), independent of W1
- Treatment assignment: A | W=(w1,w2) ~ Bernoulli(g0(w1,w2)); g0(w1,w2)=expit(-w1 + 2*w1*w2)
- Binary outcome: Y | A=a,W=w ~ Bernoulli(Qbar0(a,w)); Qbar0(a,w)=expit(0.2*a - w1 + 2*w1*w2)

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| i,n | Individual index and table size | i=1,...,n; independent rows under the declared factorization. |
| A,a,Y | Treatment, intervention and observed outcome | a in {0,1}; Y is the outcome under assigned A. |
| W,w | Covariate vector and its argument | W=(W1,W2); W is not treatment. |
| exp,log,expit | Functions | Natural exponential/logarithm; expit(z)=1/(1+exp(-z)). |
| W_1,W_2,X | Baseline variables and graph alias | W1 uniform(-2,2), W2 Bernoulli(1/2), independently; X=(W1,W2). |
| g_0,Qbar_0,mu_a | Propensity and binary arm mean | g0(w)=expit(-w1+2w1w2); mu_a(w)=Qbar0(a,w)=expit(0.2a-w1+2w1w2). Independent conditional Bernoulli assignment and outcome draws. |
| `W1` | baseline_covariate | {'dtype': 'float', 'min': '-2', 'max': '2', 'observed': 'true'}; law below. |
| `W2` | baseline_covariate | {'dtype': 'integer', 'min': '0', 'max': '1', 'observed': 'true'}; law below. |
| `A` | treatment | {'dtype': 'integer', 'min': '0', 'max': '1', 'observed': 'true'}; law below. |
| `Y` | outcome | {'dtype': 'integer', 'min': '0', 'max': '1', 'observed': 'true'}; law below. |
| `w1_low` | Fixed scenario parameter | -2.0 |
| `w1_high` | Fixed scenario parameter | 2.0 |
| `w2_probability` | Fixed scenario parameter | 0.5 |
| `treatment_intercept` | Fixed scenario parameter | 0.0 |
| `treatment_w1` | Fixed scenario parameter | -1.0 |
| `treatment_w1w2` | Fixed scenario parameter | 2.0 |
| `outcome_intercept` | Fixed scenario parameter | 0.0 |
| `outcome_treatment` | Fixed scenario parameter | 0.2 |
| `outcome_w1` | Fixed scenario parameter | -1.0 |
| `outcome_w1w2` | Fixed scenario parameter | 2.0 |
| `description` | Fixed scenario parameter | Section 5.1 source DGP; nuisance-estimation scenarios I/II/III change which nuisance estimator is consistent, not the underlying data-generating law. |

Scenario dictionaries (inherited public settings, not newly chosen parameters):

- `section51_original`: {"w1_low": -2.0, "w1_high": 2.0, "w2_probability": 0.5, "treatment_intercept": 0.0, "treatment_w1": -1.0, "treatment_w1w2": 2.0, "outcome_intercept": 0.0, "outcome_treatment": 0.2, "outcome_w1": -1.0, "outcome_w1w2": 2.0, "description": "Section 5.1 source DGP; nuisance-estimation scenarios I/II/III change which nuisance estimator is consistent, not the underlying data-generating law."}. Truth: 0.03802642731065545. Integrate Qbar(1,w)-Qbar(0,w) over W1~Uniform(-2,2) and W2~Bernoulli(1/2), using Gauss-Legendre quadrature; independently verify with composite Simpson integration.

## Data-generating process and estimand

- **Estimand.** ATE: $E[Y(1)-Y(0)]$, the average intervention contrast over the full specified population, on the original outcome scale. Population risk difference under interventions setting A=1 versus A=0, averaged over the source covariate distribution W=(W1,W2).
- **Truth check.** Use the scenario-specific derivations and numerical reference values above. References are inherited public teaching values, not claims of completed benchmark estimation. Distinguish exact constant contrasts from quadrature approximations and verify convergence for the latter.

## Benchmark comparison

- **Output and comparator.** Proposed scalar ATE with optional 95% interval. Compare outcome-regression standardization, IPW and cross-fitted AIPW using identical observed inputs; freeze nuisance learners before evaluation. For missing covariates use a method justified by the documented missingness model and label complete-case estimates as diagnostics. Randomized designs may use difference in means. No performance is asserted.
- **Scoring and replication.** Unexecuted editorial proposal: 1000 independent tables per inherited scenario at its source reference n when supplied, otherwise n=500. Report bias, RMSE, valid-interval coverage and length with Monte Carlo uncertainty separately by scenario. Count all missing, nonfinite and errored estimates as failures out of all attempts; give valid-result denominators.  Do not pool scenarios or equate a generator smoke check with a method benchmark.

## Materials and access

- **Public materials.** [record](../../../../dgp-submissions/registry/drafts/ate-benkser-carone-vdl-gilbert-2017-dr-v1.json); [draft](../../../../dgp-submissions/registry/drafts/ate-benkser-carone-vdl-gilbert-2017-dr-v1.md); [generator](../../../../dgp-submissions/registry/generators/ate-benkser-carone-vdl-gilbert-2017-dr-v1.py); [archive](../../../../dgp-submissions/incoming/ate-benkser-carone-vdl-gilbert-2017-dr-v1.zip). Preserve existing attribution and sharing terms; no new license is asserted.
- **Reproduction and protected materials.** In an isolated Python/NumPy environment without credentials, select each named parameter dictionary from archive config.json, call `generator.generate(config,n=128,seed=1729)` and the archive truth function, and verify observed schema, binary assignment, missingness mask where applicable, finite nonmissing values and the reference derivation. Record software versions. Keep shared-centre draw levels and n-dependent shift scaling intact. This is a proposed check recipe, not a claim that it was executed in this migration. Future held-out seeds, evaluation tables and truths require separate private review.
