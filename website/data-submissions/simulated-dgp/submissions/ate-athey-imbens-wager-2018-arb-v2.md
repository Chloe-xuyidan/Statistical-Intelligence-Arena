# Average treatment effect in the many-cluster high-dimensional linear design

## Research question

- **Primary domain.** `ate`
- **Keywords.** High dimensional covariates; Shared random cluster centres
- **Question and intended use.** Migrate this documented mechanism as an ATE evaluation candidate, retaining every scenario within its mechanism family. Scientific acceptance remains pending.
- **Behavior under test.** Recover the population intervention contrast under the covariate, assignment and outcome structure below. Source versions with distinct mechanisms are retained separately.

## Study design and data source

- **Motivation and references.** [Athey, S., Imbens, G. W. and Wager, S. (2018). Approximate residual balancing: Debiased inference of average treatment effects in high dimensions. Journal of the Royal Statistical Society: Series B (Statistical Methodology), 80(4), 597–623. DOI: 10.1111/rssb.12268.](https://doi.org/10.1111/rssb.12268). Inherited locator: Section 5.2 “Simulation designs”, unnumbered many-cluster layout paragraph, printed pp. 616–617; article PDF reader pp. 20–21 of 27 (zero-based page indices 19–20). Table 2 and its footnote on printed p. 617 specify n=800, p=4000, ||beta||_2=3 and 400 replications. No source equation number is assigned to the DGP paragraph. Electronic reprint actually read: https://file-lianxh.oss-cn-shenzhen.aliyuncs.com/Refs/Spring2024/Athey_2018_Approximate_Residual_Balancing.pdf. Author implementation is stated to be in R package balanceHD, but this contribution does not use an author-code snapshot or commit. The selected configuration is retained from the archived implementation; deviations are described below.
- **Population and sampling.** individual within one simulated dataset; twenty latent cluster centres are generated once per dataset/replication; Conditional on the generated centre vectors, individual cluster labels, treatment assignments, covariate noise and outcome errors are sampled independently according to the specified laws. Marginally, rows are dependent because individuals can share randomly generated cluster centres. No interference is added. Scenario settings are preserved below. A proposed n=128 smoke check is distinct from the cited paper sample sizes and estimator experiments.
The five mechanism descriptions were also checked against [the authors’ preprint, Section 5.2](https://arxiv.org/html/1604.07125v4#S5.SS2). The archived journal-based configuration remains authoritative for the retained dimension and coefficient norms.

- **Source adaptations.** Translate the observed outcome equation Y_i = (C_i + Z_i)^T beta + W_i + epsilon_i into the potential-outcome representation Y_i(w) = X_i^T beta + w + epsilon_i, holding pretreatment X_i and the same additive error fixed, to state the ATE target explicitly. For executable sampling, treat the individual cluster-label draws, Z_i draws, W_i assignment draws conditional on cluster, and epsilon_i draws as mutually independent where not linked by the specified conditional law. The source paragraph specifies cluster-centre independence and W probabilities by centre group, but does not spell out every cross-variable independence clause; this convention remains pending scientific confirmation. Represent eta=0.1 and eta=0.25 crossed with the four source beta profiles as eight named scenarios under one mechanism family. Same-family parameter combinations are not separate DGP families. Use the collection interface generate(config, n, seed) and expose only observed X1..Xp, W and Y. Smoke-check n=128 is a package validation run, not a replacement for the paper Table 2 sample size n=800.

## DAG and identification

- **Variables and causal structure.** X groups the observed baseline coordinates. Independent disturbances with one child are omitted from the diagram. X_centers is the shared set of 20 random centres, X_latent the row-specific label K. Rows are independent conditional on centres, not marginally independent. Equations retain source notation. Source treatment W, where present, corresponds to A in the graph.
- **DAG edges.** `X_centers -> X, X_latent -> X, X_latent -> A, X -> Y, A -> Y`
- **Assumptions.** Consistency: the observed outcome is Y=Y(W). Potential outcomes are defined by Y(w)=X^T beta + w + epsilon for w in {0,1}; this is the explicit structural interpretation of the paper’s observed outcome equation. Conditional exchangeability given observed X follows under the implementation convention that epsilon is independent of cluster assignment, treatment randomization and covariate noise; this independence is not fully enumerated in the source paragraph and requires scientific confirmation. Positivity: for eta in {0.1,0.25}, the treatment probability conditional on latent cluster is eta or 1-eta, hence bounded in [eta, 1-eta]; the marginal propensity conditional on X is a mixture in the same interval. No interference: one individual’s potential outcome does not depend on other individuals’ treatment assignments. Shared random cluster centres create across-unit dependence in the sampling distribution, not causal interference.

```mermaid
flowchart LR
  A["A (treatment)"]
  X["X (baseline covariates)"]
  X_centers["X_centers (shared cluster centres)"]
  X_latent["X_latent (latent cluster label)"]
  Y["Y (outcome)"]
  X_centers --> X
  X_latent --> X
  X_latent --> A
  X --> Y
  A --> Y
```

## Variables and data-generating process

- **Variables and observed input.** One row per sampled individual, with only the observed columns in the table below. Potential outcomes, latent variables, noise, oracle propensity and truth are withheld from estimators. W is the legacy treatment column where retained by code, with a one-to-one rename to A for analysis.
- **Draw order and scenarios.** Follow the conditional sampling laws below; all source independence conventions and shared draws are preserved in the adaptations. Each scenario fixes its parameter dictionary across replicate tables. Draw the shared centre set once per table. Normalizations are deterministic, not additional coefficient draws.

### Structural equations

- **Structural parents.** `X_centers -> X, X_latent -> X, X_latent -> A, X -> Y, A -> Y`

```math
\begin{aligned}
&p=4000,\quad c_k\overset{iid}\sim N_p(0,I_p),\quad k=1,\ldots,20\quad\text{once per table}.\\
&K_i\sim\mathrm{Uniform}\{1,\ldots,20\},\quad C_i=c_{K_i},\quad Z_i\sim N_p(0,I_p),\quad X_i=C_i+Z_i.\\
&A_i\mid K_i\sim\mathrm{Bernoulli}\big(\eta\mathbf1(K_i\le10)+(1-\eta)\mathbf1(K_i>10)\big),\quad\eta\in\{0.1,0.25\}.\\
&r_j=\begin{cases}j^{-1/2}&\text{dense},\\(j+9)^{-1}&\text{harmonic},\\10\mathbf1(j\le10)+\mathbf1(10\lt j\le100)&\text{moderately sparse},\\\mathbf1(j\le10)&\text{very sparse}.\end{cases}\\
&\beta=3r/\|r\|_2.\\
&\epsilon_i\sim N(0,1),\quad \epsilon_i\perp\text{all other draws},\qquad Y_i=X_i^T\beta+A_i+\epsilon_i.
\end{aligned}
```

The following inherited equations and conditions are retained explicitly, including prose that is not represented by a display-math block:

- Latent many-cluster centres: For k=1,...,20, c_k ~ Normal_p(0, I_p); centre vectors are mutually independent. p=4000 in the Table 2 reference setting.
- Individual centre assignment: K_i ~ Uniform{1,...,20}; C_i=c_{K_i}. Cluster labels are drawn independently across individuals conditional on the centre set.
- Treatment assignment: W_i | K_i=k ~ Bernoulli(eta) for k=1,...,10; W_i | K_i=k ~ Bernoulli(1-eta) for k=11,...,20; eta in {0.1,0.25}.
- Covariate noise and observed covariates: Z_i ~ Normal_p(0,I_p); X_i=C_i+Z_i. The source writes Z_i~N(0,I_p); explicit cross-individual and cross-variable independence conventions used in the implementation are disclosed in adaptations.
- Outcome noise: epsilon_i ~ Normal(0,1), so variance=1. Cross-independence from Z, centres and W is an implementation convention not fully enumerated by the source paragraph.
- Observed outcome: Y_i = X_i^T beta + W_i + epsilon_i, corresponding to the source notation Y_i=(C_i+Z_i) beta + W_i + epsilon_i.
- Dense beta profile: Raw beta_j proportional to j^(-1/2), j=1,...,p; rescale to ||beta||_2=3.
- Harmonic beta profile: Raw beta_j proportional to 1/(j+9), j=1,...,p; equivalently (1/10,1/11,...,1/(p+9)); rescale to ||beta||_2=3.
- Moderately sparse beta profile: Raw beta=(10 repeated 10 times, 1 repeated 90 times, 0 repeated p-100 times); rescale to ||beta||_2=3.
- Very sparse beta profile: Raw beta=(1 repeated 10 times, 0 repeated p-10 times); rescale to ||beta||_2=3.
- Potential outcomes and true target: Structural interpretation for w in {0,1}: Y_i(w)=X_i^T beta+w+epsilon_i, so ATE=E[Y(1)-Y(0)]=1.

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| i,n | Individual index and table size | i=1,...,n; rows conditionally independent given the shared centres. |
| A,W,a,Y | Treatment aliases, intervention and observed outcome | A=W when the source uses W for treatment; a in {0,1}; Y is the outcome under assigned treatment. |
| exp,log,expit | Functions | Natural exponential/logarithm; expit(z)=1/(1+exp(-z)). |
| X_i,X_ij,j,p | Observed vector, coordinate and dimension | j=1,...,4000; p=4000; observed columns X1,...,X4000. |
| epsilon_i | Outcome disturbance | N(0,1), independent across rows and of all other draws under the inherited implementation convention. |
| Y_i(a),mu_a(X) | Potential outcome and arm mean | Y_i(a)=X_i^T beta_Y+c a+epsilon_i; mu_a(X)=X^T beta_Y+c a, with c=1; beta_Y=beta denotes the outcome coefficient vector. |
| $\beta,r_j,\lVert\cdot\rVert_2$ | Outcome coefficients, raw profile, Euclidean norm | beta_j=3 r_j/sqrt(sum r_l^2). Dense r_j=j^(-1/2); harmonic r_j=1/(j+9); moderately sparse r_j=10 for j<=10, 1 for 11<=j<=100, else 0; very sparse r_j=1 for j<=10, else 0. |
| Z_i,I_p | Covariate innovations and identity matrix | Z_i~N_p(0,I_p), independent across rows and of other random draws; X_i=C_i+Z_i. |
| k,K_i,c_k,C_i | Centre index, row label, shared centre and selected centre | k=1,...,20; independent c_k~N_p(0,I_p) drawn once per table; K_i uniform on 1,...,20 per row; C_i=c_(K_i). |
| eta | Cluster assignment probability | eta in {0.1,0.25}; P(A_i=1\|K_i)=eta for K_i<=10 and 1-eta otherwise. All rows share the centre set; redraw per replicate table. |
| X1 through X4000 | Observed covariates | Coordinate laws above; 4000 observed columns. |
| `n_reference` | Fixed scenario parameter | 800 |
| `p` | Fixed scenario parameter | 4000 |
| `center_count` | Fixed scenario parameter | 20 |
| `centers_first_group` | Fixed scenario parameter | 10 |
| `eta` | Fixed scenario parameter | 0.1; 0.25 |
| `beta_profile` | Fixed scenario parameter | dense; harmonic; moderately_sparse; very_sparse |
| `beta_l2_norm` | Fixed scenario parameter | 3.0 |
| `center_mean` | Fixed scenario parameter | 0.0 |
| `center_sd` | Fixed scenario parameter | 1.0 |
| `z_mean` | Fixed scenario parameter | 0.0 |
| `z_sd` | Fixed scenario parameter | 1.0 |
| `epsilon_mean` | Fixed scenario parameter | 0.0 |
| `epsilon_sd` | Fixed scenario parameter | 1.0 |
| `treatment_effect` | Fixed scenario parameter | 1.0 |
| `source_replications` | Fixed scenario parameter | 400 |

Scenario dictionaries (inherited public settings, not newly chosen parameters):

The eight settings cross the two treatment probabilities for the first centre group with the four outcome coefficient profiles defined above. Each table redraws the centres from the same law. The population ATE is 1 for every setting.

- `eta_01_dense`: {"n_reference": 800, "p": 4000, "center_count": 20, "centers_first_group": 10, "eta": 0.1, "beta_profile": "dense", "beta_l2_norm": 3.0, "center_mean": 0.0, "center_sd": 1.0, "z_mean": 0.0, "z_sd": 1.0, "epsilon_mean": 0.0, "epsilon_sd": 1.0, "treatment_effect": 1.0, "source_replications": 400}. Truth: 1.0. Exact algebraic potential-outcome contrast. For each fixed X and shared epsilon, Y(1)-Y(0)=(X^T beta+1+epsilon)-(X^T beta+epsilon)=1; no numerical integration or Monte Carlo is required.
- `eta_01_harmonic`: {"n_reference": 800, "p": 4000, "center_count": 20, "centers_first_group": 10, "eta": 0.1, "beta_profile": "harmonic", "beta_l2_norm": 3.0, "center_mean": 0.0, "center_sd": 1.0, "z_mean": 0.0, "z_sd": 1.0, "epsilon_mean": 0.0, "epsilon_sd": 1.0, "treatment_effect": 1.0, "source_replications": 400}. Truth: 1.0. Exact algebraic potential-outcome contrast. For each fixed X and shared epsilon, Y(1)-Y(0)=(X^T beta+1+epsilon)-(X^T beta+epsilon)=1; no numerical integration or Monte Carlo is required.
- `eta_01_moderately_sparse`: {"n_reference": 800, "p": 4000, "center_count": 20, "centers_first_group": 10, "eta": 0.1, "beta_profile": "moderately_sparse", "beta_l2_norm": 3.0, "center_mean": 0.0, "center_sd": 1.0, "z_mean": 0.0, "z_sd": 1.0, "epsilon_mean": 0.0, "epsilon_sd": 1.0, "treatment_effect": 1.0, "source_replications": 400}. Truth: 1.0. Exact algebraic potential-outcome contrast. For each fixed X and shared epsilon, Y(1)-Y(0)=(X^T beta+1+epsilon)-(X^T beta+epsilon)=1; no numerical integration or Monte Carlo is required.
- `eta_01_very_sparse`: {"n_reference": 800, "p": 4000, "center_count": 20, "centers_first_group": 10, "eta": 0.1, "beta_profile": "very_sparse", "beta_l2_norm": 3.0, "center_mean": 0.0, "center_sd": 1.0, "z_mean": 0.0, "z_sd": 1.0, "epsilon_mean": 0.0, "epsilon_sd": 1.0, "treatment_effect": 1.0, "source_replications": 400}. Truth: 1.0. Exact algebraic potential-outcome contrast. For each fixed X and shared epsilon, Y(1)-Y(0)=(X^T beta+1+epsilon)-(X^T beta+epsilon)=1; no numerical integration or Monte Carlo is required.
- `eta_025_dense`: {"n_reference": 800, "p": 4000, "center_count": 20, "centers_first_group": 10, "eta": 0.25, "beta_profile": "dense", "beta_l2_norm": 3.0, "center_mean": 0.0, "center_sd": 1.0, "z_mean": 0.0, "z_sd": 1.0, "epsilon_mean": 0.0, "epsilon_sd": 1.0, "treatment_effect": 1.0, "source_replications": 400}. Truth: 1.0. Exact algebraic potential-outcome contrast. For each fixed X and shared epsilon, Y(1)-Y(0)=(X^T beta+1+epsilon)-(X^T beta+epsilon)=1; no numerical integration or Monte Carlo is required.
- `eta_025_harmonic`: {"n_reference": 800, "p": 4000, "center_count": 20, "centers_first_group": 10, "eta": 0.25, "beta_profile": "harmonic", "beta_l2_norm": 3.0, "center_mean": 0.0, "center_sd": 1.0, "z_mean": 0.0, "z_sd": 1.0, "epsilon_mean": 0.0, "epsilon_sd": 1.0, "treatment_effect": 1.0, "source_replications": 400}. Truth: 1.0. Exact algebraic potential-outcome contrast. For each fixed X and shared epsilon, Y(1)-Y(0)=(X^T beta+1+epsilon)-(X^T beta+epsilon)=1; no numerical integration or Monte Carlo is required.
- `eta_025_moderately_sparse`: {"n_reference": 800, "p": 4000, "center_count": 20, "centers_first_group": 10, "eta": 0.25, "beta_profile": "moderately_sparse", "beta_l2_norm": 3.0, "center_mean": 0.0, "center_sd": 1.0, "z_mean": 0.0, "z_sd": 1.0, "epsilon_mean": 0.0, "epsilon_sd": 1.0, "treatment_effect": 1.0, "source_replications": 400}. Truth: 1.0. Exact algebraic potential-outcome contrast. For each fixed X and shared epsilon, Y(1)-Y(0)=(X^T beta+1+epsilon)-(X^T beta+epsilon)=1; no numerical integration or Monte Carlo is required.
- `eta_025_very_sparse`: {"n_reference": 800, "p": 4000, "center_count": 20, "centers_first_group": 10, "eta": 0.25, "beta_profile": "very_sparse", "beta_l2_norm": 3.0, "center_mean": 0.0, "center_sd": 1.0, "z_mean": 0.0, "z_sd": 1.0, "epsilon_mean": 0.0, "epsilon_sd": 1.0, "treatment_effect": 1.0, "source_replications": 400}. Truth: 1.0. Exact algebraic potential-outcome contrast. For each fixed X and shared epsilon, Y(1)-Y(0)=(X^T beta+1+epsilon)-(X^T beta+epsilon)=1; no numerical integration or Monte Carlo is required.

## Data-generating process and estimand

- **Estimand.** ATE: $E[Y(1)-Y(0)]$, the average intervention contrast over the full specified population, on the original outcome scale. Superpopulation average effect of the intervention setting W from 0 to 1, holding the pretreatment covariate vector X fixed in the potential outcomes, under the many-cluster DGP. This is a population ATE, not an estimator RMSE or finite-sample treatment-group contrast.
- **Truth check.** Use the scenario-specific derivations and numerical reference values above. References are inherited public teaching values, not claims of completed benchmark estimation. Distinguish exact constant contrasts from quadrature approximations and verify convergence for the latter.

## Benchmark comparison

- **Output and comparator.** Return a scalar population ATE. Use the same observed table for all methods. Assign row i (starting at zero) to fold i modulo 5; fit nuisances on the other four folds and predict only held-out rows. Standardize covariates using training-fold means and standard deviations; leave zero-variance columns at zero. Fit ridge logistic propensity regression (unpenalized intercept, penalty (1/2) times the squared coefficient norm added to the mean negative log likelihood) and clip fitted probabilities to [0.01,0.99]. Fit separate ridge least-squares outcome regressions by treatment arm (unpenalized intercept; mean squared loss divided by 2 plus squared coefficient norm divided by 2). Compute standardization as the mean predicted arm difference, IPW as the mean of A*Y/e-(1-A)*Y/(1-e), and AIPW as the mean of the predicted arm difference plus A*(Y-mu1)/e-(1-A)*(Y-mu0)/(1-e). The penalty, folds and clipping are explicit editorial comparator choices, not oracle inputs or claims of correctly specified nuisances. In particular, linear nuisance regressions may be misspecified here. Fail a method if a training fold lacks either arm, optimization does not converge, or predictions are nonfinite; do not silently retry. Optional AIPW intervals use the held-out score standard deviation divided by sqrt(n), with normal critical value 1.96; their coverage is an empirical question. No estimator experiment has been executed.
The interval is conditional on the shared center set within each table; evaluate its unconditional performance over independently redrawn center sets across tables.
- **Scoring and replication.** Unexecuted editorial proposal: 1000 independent tables per inherited scenario at its source reference n when supplied, otherwise n=500. Report bias, RMSE, valid-interval coverage and length with Monte Carlo uncertainty separately by scenario. Report point metrics over finite estimates with their denominator. Count missing, nonfinite or errored estimates out of all 1000 attempts as failures. Report interval coverage and mean length over valid intervals with their denominator, and separately report all-attempt coverage counting invalid or missing intervals as noncoverage. Do not count invalid intervals as successful outputs. Redraw shared centres per table. Do not pool scenarios or equate a generator smoke check with a method benchmark.

## Materials and access

- **Public materials.** [record](../../../../dgp-submissions/registry/drafts/ate-athey-imbens-wager-2018-arb-v2.json); [draft](../../../../dgp-submissions/registry/drafts/ate-athey-imbens-wager-2018-arb-v2.md); [generator](../../../../dgp-submissions/registry/generators/ate-athey-imbens-wager-2018-arb-v2.py); [archive](../../../../dgp-submissions/incoming/ate-athey-imbens-wager-2018-arb-v2.zip). Preserve existing attribution and sharing terms; no new license is asserted.
- **Reproduction and protected materials.** In an isolated Python/NumPy environment without credentials, select each named parameter dictionary from archive config.json, call `generator.generate(config,n=128,seed=1729)` and the archive truth function, and verify observed schema, binary assignment, missingness mask where applicable, finite nonmissing values and the reference derivation. Record software versions. Preserve all declared draw levels and sample-size-dependent parameters. This is a proposed check recipe, not a claim that it was executed in this migration. Future held-out seeds, evaluation tables and truths require separate private review.
