# ATE with one confounder subject to nonrandom missingness

## Research question

- **Primary domain.** `ate`
- **Keywords.** MNAR confounder; Masked covariates; Heterogeneous effects
- **Question and intended use.** Migrate this documented mechanism as an ATE evaluation candidate, retaining every scenario within its mechanism family. Scientific acceptance remains pending; this is a parametric MNAR stress-test candidate, not a certified nonparametric identification benchmark.
- **Behavior under test.** Recover the population intervention contrast under the covariate, assignment and outcome structure below. Source versions with distinct mechanisms are retained separately.

## Study design and data source

Additional accessible source: [public preprint, Section 5.2](https://arxiv.org/html/1702.03951v3).

- **Motivation and references.** [Yang, S., Wang, L. and Ding, P. (2019). Causal inference with confounders missing not at random. Biometrika, 106(4), 875-888. DOI: 10.1093/biomet/asz048.](https://doi.org/10.1093/biomet/asz048). Inherited locator: Section 5.2, One confounder subject to missingness; journal pages 884-885; electronic PDF reader pages 10-11 of 27. DGP equations are unnumbered prose. Section 2.1 defines ATE and Assumptions 1-2; Section 2.3 defines Assumption 6 (outcome-independent missingness). Supplementary material: 13-page PDF, S1 diagrams, S2 proofs, S3 estimator details, S4 Bayesian estimation; no additional parameter values for Section 5.2 were identified.. These are legacy source claims, not new verification of the original paper.
- **Population and sampling.** Individual; Independent and identically distributed full-data individuals. Within an individual, X1 and X2 affect treatment, potential outcomes and the missingness indicator. R1 is generated conditional on A and the complete X; observed X1 is masked according to R1. No interference or clustering.. Scenario settings are preserved below. A proposed n=128 smoke check is distinct from the cited paper sample sizes and estimator experiments.
- **Source adaptations.** Section 5.2 specifies the marginal laws X1 ~ Normal(1,1) and X2 ~ Bernoulli(0.5), but does not explicitly state their joint dependence. For the executable candidate, X1 and X2 are generated independently; the paper's approximate 67% response-rate report is consistent with this convention but does not uniquely prove it. Maintainer/scientific confirmation is requested. The paper specifies marginal laws epsilon(0) ~ Normal(0,1) and epsilon(1) ~ Normal(0,1), but Section 5.2 does not state all cross-independence relations. The executable implementation draws the errors independently of each other and X; this extra joint-law convention remains pending scientific confirmation. The collection worker accepts only finite numeric observed columns. To preserve the missingness pattern without NaN/Inf output, the exported X1 column uses 0.0 as a sentinel when R1=0 and exports R1 explicitly; when R1=1, X1 retains its generated value. This is an interface encoding, not an imputation, and must be interpreted jointly with R1. Use analytic ATE truth and CPU smoke checks instead of reproducing the paper's full 2,000-replicate simulation study, 100 imputed datasets, or 500-replicate bootstrap variance calculations.

## DAG and identification

- **Variables and causal structure.** X groups the full baseline coordinates, with X1 unavailable whenever R1=0. Independent disturbances with one child are omitted from the diagram. X is the full baseline vector, R is R1, and X_obs denotes masked covariates. Observed-data identification requires the source missingness assumptions; ordinary complete-case adjustment does not suffice. Equations retain source notation. Treatment is A; no treatment-column renaming is needed.
- **DAG edges.** `X -> A, X -> Y, A -> Y, X -> R, A -> R, X -> X_obs, R -> X_obs`
- **Assumptions.** Consistency: observed outcome Y = A Y(1) + (1-A)Y(0). Conditional exchangeability in the full data: {Y(0),Y(1)} independent of A conditional on X=(X1,X2), as Assumption 1 in Section 2.1 states; this follows from the declared simulator convention of independent potential-outcome errors conditional on X and the treatment law depending only on X. Pointwise treatment positivity from the logistic assignment law. With the stated unbounded Gaussian support, a uniform bound c1 <= P(A=1|X) <= c2 as in Assumption 2 is not established and in fact cannot hold globally for this logistic form. Outcome-independent missingness: R1 is independent of Y conditional on (A,X), consistent with Assumption 6. R1 may depend on the missing confounder X1 itself, so the missingness is not at random. Full-data individuals are iid as described in Section 2.2. X1-X2 joint independence and cross-independence of potential-outcome errors are implementation conventions, not fully specified in the Section 5.2 paragraph, and require scientific confirmation. Assumption 7 in Section 2.3 requires a uniform positive lower bound on the probability of complete observation. With unbounded X1 and the stated missingness logit, no such uniform lower bound is guaranteed. Assumption 8 (bounded completeness) also needs separate mathematical review. The known analytic oracle does not by itself establish identification assumptions for estimators.

```mermaid
flowchart LR
  A["A (treatment)"]
  R["R (covariate response indicator)"]
  X["X (baseline covariates)"]
  X_obs["X_obs (observed masked covariates)"]
  Y["Y (outcome)"]
  X --> A
  X --> Y
  A --> Y
  X --> R
  A --> R
  X --> X_obs
  R --> X_obs
```

## Variables and data-generating process

- **Variables and observed input.** One row per sampled individual, with only the observed columns in the table below. Potential outcomes, latent variables, noise, oracle propensity and truth are withheld from estimators. The actual observed columns are X1, X2, A, Y and R1.
- **Draw order and scenarios.** Follow the conditional sampling laws below; all source independence conventions and shared draws are preserved in the adaptations. Each scenario fixes its parameter dictionary across replicate tables.  Draw independent X1,X2 and potential-outcome errors, then A, Y, R1 and the masked X1 column.

### Structural equations

- **Structural parents.** `X -> A, X -> Y, A -> Y, X -> R, A -> R, X -> X_obs, R -> X_obs`

```math
X_{1} \sim \mathcal{N}(\text{ mean }=1, \text{ variance }=1)
```

```math
X_{2} \sim \mathrm{Bernoulli}(0.5)
```

```math
Y^{(0)} = 0.5 + 2\cdot X_{1} + X_{2} + \varepsilon(0), \varepsilon(0) \sim \mathcal{N}(0,1)
```

```math
Y^{(1)} = 3\cdot X_{1} + 2\cdot X_{2} + \varepsilon(1), \varepsilon(1) \sim \mathcal{N}(0,1)
```

```math
A \mid  X_{1},X_{2} \sim \mathrm{Bernoulli}(\pi)
```

```math
\mathrm{logit}(\pi) = 1.25 - 0.5\cdot X_{1} - 0.5\cdot X_{2}
```

```math
R_{1} \mid  X_{1},X_{2},A \sim \mathrm{Bernoulli}(p)
```

```math
\mathrm{logit}(p) = -2 + 2\cdot X_{1} + A\cdot (1.5 + X_{2})
```

```math
R_{1}=1 \mathrm{means} X_{1} \text{ observed }
```

```math
Y = A\cdot Y^{(1)} + (1-A)\cdot Y^{(0)}
```

```math
\mathrm{ATE}=\mathbb{E}[Y^{(1)}-Y^{(0)}]=-0.5 + 1\cdot \mathbb{E}[X_{1}] + 1\cdot \mathbb{E}[X_{2}] = -0.5+1+0.5=1
```

The following inherited equations and conditions are retained explicitly, including prose that is not represented by a display-math block:

- Baseline continuous confounder: X1 ~ Normal(mean=1, variance=1)
- Baseline binary confounder: X2 ~ Bernoulli(0.5)
- Potential outcome under control: Y(0) = 0.5 + 2*X1 + X2 + epsilon(0), epsilon(0) ~ Normal(0,1)
- Potential outcome under treatment: Y(1) = 3*X1 + 2*X2 + epsilon(1), epsilon(1) ~ Normal(0,1)
- Treatment assignment: A | X1,X2 ~ Bernoulli(pi); logit(pi) = 1.25 - 0.5*X1 - 0.5*X2
- Missingness indicator: R1 | X1,X2,A ~ Bernoulli(p); logit(p) = -2 + 2*X1 + A*(1.5 + X2); R1=1 means X1 observed
- Observed outcome: Y = A*Y(1) + (1-A)*Y(0)
- Target truth: ATE=E[Y(1)-Y(0)]=-0.5 + 1*E[X1] + 1*E[X2] = -0.5+1+0.5=1

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $i,n$ | Individual and table size | Independent individuals i=1,...,n under the declared factorization. Source sizes 400,800,1600; proposed smoke check 128. |
| $X_1,X_2$ | Continuous and binary baseline confounders | X1~N(1,1), X2~Bernoulli(0.5), independently under the explicitly inherited implementation adaptation. |
| $A,\pi$ | Treatment and its probability | A given X is Bernoulli(pi); pi=expit(1.25-0.5X1-0.5X2). |
| $Y(0),Y(1),Y$ | Potential and observed outcomes | Y(0)=0.5+2X1+X2+epsilon0; Y(1)=3X1+2X2+epsilon1; Y=A Y(1)+(1-A)Y(0). |
| $\epsilon(0),\epsilon(1)$ | Potential-outcome disturbances | Independent N(0,1), independently of X and assignment randomness; cross-independence is an inherited implementation adaptation. |
| $\mu_0,\mu_1$ | Arm means | mu0(X)=0.5+2X1+X2; mu1(X)=3X1+2X2. |
| $R_1,p,R$ | Covariate response indicator, response probability and DAG alias | R=R1; R1~Bernoulli(p) given X,A; p=expit(-2+2X1+A(1.5+X2)); 1 means X1 observed. |
| $X_{obs}$ | Available baseline information | X2 is always observed; X1 is available only if R1=1, otherwise encoded as zero with R1=0. This zero is a missing-value sentinel, not an imputation. R1,A,Y are observed. |
| $\operatorname{logit},\operatorname{expit}$ | Link and inverse link | logit(p)=log(p/(1-p)); expit(z)=1/(1+exp(-z)). |

Scenario dictionaries (inherited public settings, not newly chosen parameters):

- `paper_section_5_2`: {"source_section": "Section 5.2, One confounder subject to missingness", "paper_reference_sample_sizes": [400, 800, 1600], "paper_monte_carlo_replicates": 2000, "paper_mi_datasets": 100, "paper_bootstrap_replicates": 500, "x1_mean": 1.0, "x1_variance": 1.0, "x2_probability": 0.5, "y0_intercept": 0.5, "y0_x1": 2.0, "y0_x2": 1.0, "y1_intercept": 0.0, "y1_x1": 3.0, "y1_x2": 2.0, "error_variance": 1.0, "treatment_intercept": 1.25, "treatment_x1": -0.5, "treatment_x2": -0.5, "missing_intercept": -2.0, "missing_x1": 2.0, "missing_a": 1.5, "missing_a_x2": 1.0, "paper_reported_response_rate_approx": 0.67, "joint_law_convention": "Independent X1 and X2 for executable candidate; Section 5.2 gives marginals but no explicit joint-dependence statement. Pending confirmation.", "potential_outcome_error_convention": "epsilon0 and epsilon1 drawn independently of each other and X; marginals are source-defined, cross-independence is an implementation convention pending confirmation.", "positivity_review_note": "On unbounded Gaussian support, logistic treatment and missingness probabilities are pointwise in (0,1) but no uniform lower/upper bounds follow; formal Assumptions 2 and 7 need scientific review."}. Truth: 1.0. Analytic coefficient contrast. Y(1)-Y(0)=-0.5 + X1 + X2 + epsilon(1)-epsilon(0); using E[X1]=1, E[X2]=0.5 and zero-mean errors gives ATE=1. The numerical error is zero conditional on the stated error mean assumptions.

## Data-generating process and estimand

- **Estimand.** ATE: $E[Y(1)-Y(0)]$, the average intervention contrast over the full specified population, on the original outcome scale. Population average effect of intervening to set treatment A from 0 (control) to 1 (active), averaged over the full pre-treatment covariate distribution before missingness: E[Y(1)-Y(0)].
- **Truth check.** Use the scenario-specific derivations and numerical reference values above. References are inherited public teaching values, not claims of completed benchmark estimation. Distinguish exact constant contrasts from quadrature approximations and verify convergence for the latter.

## Benchmark comparison

- **Output and comparator.** Report scalar ATE from the parametric observed-data likelihood approach described in Section 4.2 of the linked paper, adapted here to the Section 5.2 DGP, with independent Gaussian X1 and Bernoulli X2, logistic treatment and response models, and treatment-specific linear Gaussian outcome models. Estimate their coefficients; do not supply the true coefficients or missing X1. For R1=0 integrate the product f(X1,X2) f(A|X) f(Y|A,X) P(R1=0|A,X) over X1; for R1=1 use the corresponding full-data density and response probability. Compute the fitted population average arm contrast. This requires numerical quadrature and optimization; report nonconvergence or failed quadrature as failures, not estimates. As an immediately computable diagnostic, report the difference of observed arm means using all rows, explicitly labeled confounded. Ordinary IPW/AIPW on the zero-sentinel X1 is not an admissible primary comparator. No claim of generic MNAR identification or completed estimator implementation is made.
- **Scoring and replication.** Unexecuted editorial proposal: 1000 independent tables per inherited scenario at its source reference n when supplied, otherwise n=500. Report bias, RMSE, valid-interval coverage and length with Monte Carlo uncertainty separately by scenario. Count all missing, nonfinite and errored estimates as failures out of all attempts; give valid-result denominators.  Do not pool scenarios or equate a generator smoke check with a method benchmark.

## Materials and access

- **Public materials.** [record](../../../../dgp-submissions/registry/drafts/ate-yang-wang-ding-2019-mnar-confounder-v1.json); [draft](../../../../dgp-submissions/registry/drafts/ate-yang-wang-ding-2019-mnar-confounder-v1.md); [generator](../../../../dgp-submissions/registry/generators/ate-yang-wang-ding-2019-mnar-confounder-v1.py); [archive](../../../../dgp-submissions/incoming/ate-yang-wang-ding-2019-mnar-confounder-v1.zip). Preserve existing attribution and sharing terms; no new license is asserted.
- **Reproduction and protected materials.** In an isolated Python/NumPy environment without credentials, select each named parameter dictionary from archive config.json, call `generator.generate(config,n=128,seed=1729)` and the archive truth function, and verify observed schema, binary assignment, missingness mask where applicable, finite nonmissing values and the reference derivation. Record software versions. Interpret zero X1 values jointly with R1; do not treat the sentinel as an imputation. The archived generator and truth function were checked at n=128 and seed=1729 during migration; this is a generator/truth check, not an estimator benchmark. Future held-out seeds, evaluation tables and truths require separate private review.
