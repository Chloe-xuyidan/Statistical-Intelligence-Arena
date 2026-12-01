# Two-cluster high-dimensional linear outcome design for average treatment effects

## Research question

- **Primary domain.** `ate`
- **Keywords.** High dimensional covariates; Covariate-dependent assignment
- **Question and intended use.** Migrate this documented mechanism as an ATE evaluation candidate, retaining every scenario within its mechanism family. Scientific acceptance remains pending.
- **Behavior under test.** Recover the population intervention contrast under the covariate, assignment and outcome structure below. Source versions with distinct mechanisms are retained separately.

## Study design and data source

- **Motivation and references.** [Athey, S., Imbens, G. W. and Wager, S. (2018). Approximate residual balancing: Debiased inference of average treatment effects in high dimensions. Journal of the Royal Statistical Society: Series B (Statistical Methodology), 80(4), 597–623. https://doi.org/10.1111/rssb.12268.](https://doi.org/10.1111/rssb.12268). Inherited locator: Section 5.2, “Simulation designs”, printed journal pages 616–617; electronic reprint PDF viewer pages 20–21 of 27 (zero-based page indices 19–20). The two-cluster DGP and beta profiles are prose equations and are not numbered. Table 1 footnote on printed p. 616 gives n=500, p=2000, ||beta||_2=2, and 400 replications. Publisher page lists rssb12268-sup-0001-SupInfo.pdf as “Proofs”, but downloading that supplement returned HTTP 403 in this session; its contents were not read and remain an open source-review item. No author code commit was used; the DGP below is an independent NumPy implementation. Author software repository: https://github.com/swager/balanceHD. The selected configuration is retained from the archived implementation; deviations are described below.
- **Population and sampling.** individual observation; published Table 1 uses n=500 individuals and p=2000 features; Rows are sampled independently. Within a row, Z coordinates are independent standard normals, but observed X coordinates are marginally dependent through the shared two-valued cluster indicator C; W is associated with C and X. No interference or repeated-measure structure is added. Scenario settings are preserved below. A proposed n=128 smoke check is distinct from the cited paper sample sizes and estimator experiments.
The five mechanism descriptions were also checked against [the authors’ preprint, Section 5.2](https://arxiv.org/html/1604.07125v4#S5.SS2). The archived journal-based configuration remains authoritative for the retained dimension and coefficient norms.

- **Source adaptations.** The source specifies the joint law using W~Bernoulli(0.5) and P(C=0|W=0)=0.8, P(C=0|W=1)=0.2. The generator samples the mathematically equivalent factorization P(C=0)=0.5, P(W=1|C=0)=0.2, P(W=1|C=delta)=0.8 so the cluster variable can be treated as pretreatment; the implied joint distribution is unchanged. All four source beta profiles crossed with both source delta profiles are represented as eight named scenarios of one mechanism family; they are not claimed as eight independent mechanism families. The function accepts the collector-supplied n and applies the paper’s delta scaling formula using that n. The published Table 1 setting is n=500, p=2000; the required n=128 run is only a smoke check and not a reproduction of the 400-replication experiment. The mechanism is implemented independently in Python/NumPy; no code from the authors’ R repository is imported or redistributed.

## DAG and identification

- **Variables and causal structure.** X groups the observed baseline coordinates. Independent disturbances with one child are omitted from the diagram. X_latent is the unobserved two-cluster membership/centre C; C affects Y only through observed X. Equations retain source notation. Source treatment W, where present, corresponds to A in the graph.
- **DAG edges.** `X_latent -> X, X_latent -> A, X -> Y, A -> Y`
- **Assumptions.** Consistency and well-defined treatment interventions W=0 and W=1. No interference between individuals; individuals are sampled independently under the implemented superpopulation DGP. The implementation samples Z and epsilon independently of the pretreatment cluster C and treatment W. The paper states the marginal distributions and conditional cluster probabilities but does not provide a separate explicit cross-variable independence clause in the two-cluster paragraph; confirm this interpretation during scientific review. The observed features X=C+Z and the outcome equation are the declared pretreatment-feature and structural outcome model; pointwise treatment positivity holds for the Gaussian-mixture covariate support, but a uniform overlap bound is not claimed for all X.

```mermaid
flowchart LR
  A["A (treatment)"]
  X["X (baseline covariates)"]
  X_latent["X_latent (latent cluster label)"]
  Y["Y (outcome)"]
  X_latent --> X
  X_latent --> A
  X --> Y
  A --> Y
```

## Variables and data-generating process

- **Variables and observed input.** One row per sampled individual, with only the observed columns in the table below. Potential outcomes, latent variables, noise, oracle propensity and truth are withheld from estimators. W is the legacy treatment column where retained by code, with a one-to-one rename to A for analysis.
- **Draw order and scenarios.** Follow the conditional sampling laws below; all source independence conventions and shared draws are preserved in the adaptations. Each scenario fixes its parameter dictionary across replicate tables.  Normalizations are deterministic, not additional coefficient draws.

### Structural equations

- **Structural parents.** `X_latent -> X, X_latent -> A, X -> Y, A -> Y`

```math
\begin{aligned}
&p=2000,\quad C_i\in\{0,\delta\},\quad P(C_i=0)=1/2,\quad Z_i\sim N_p(0,I_p),\quad X_i=C_i+Z_i.\\
&P(A_i=1\mid C_i=0)=0.2,\quad P(A_i=1\mid C_i=\delta)=0.8.\\
&\delta_j=4/\sqrt n\ (\text{dense}),\quad\delta_j=(40/\sqrt n)\mathbf1(j\equiv1\pmod {10})\ (\text{sparse}).\\
&r_j=\begin{cases}j^{-1/2}&\text{dense},\\(j+9)^{-1}&\text{harmonic},\\10\mathbf1(j\le10)+\mathbf1(10\lt j\le100)&\text{moderately sparse},\\\mathbf1(j\le10)&\text{very sparse}.\end{cases}\\
&\beta=2r/\|r\|_2.\\
&\epsilon_i\sim N(0,1),\quad \epsilon_i\perp\text{all other draws},\qquad Y_i=X_i^T\beta+A_i+\epsilon_i.
\end{aligned}
```

The following inherited equations and conditions are retained explicitly, including prose that is not represented by a display-math block:

- Observed covariate construction: X_i = C_i + Z_i, with C_i in {0, delta}; Z_i ~ Normal_p(0, I_p). The paper’s outcome equation uses (C_i+Z_i)^T beta.
- Treatment marginal and cluster assignment as stated in source: W_i ~ Bernoulli(0.5); P(C_i=0 | W_i=0)=0.8 and P(C_i=0 | W_i=1)=0.2.
- Equivalent implementation factorization: P(C_i=0)=0.5; P(W_i=1 | C_i=0)=0.2; P(W_i=1 | C_i=delta)=0.8. This reproduces the source joint law by Bayes’ rule.
- Outcome/noise: Y_i = X_i^T beta + W_i + epsilon_i; epsilon_i ~ Normal(0,1). Z_i ~ Normal_p(0,I_p), with iid standard-normal coordinates. Independent errors and independent rows are implementation assumptions to be confirmed against the source wording.
- Between-cluster vector, dense: delta = (4 / sqrt(n)) * 1_p.
- Between-cluster vector, sparse: delta_j = (40 / sqrt(n)) * 1{j = 1 mod 10}, for j=1,...,p.
- Beta profiles: Dense: beta proportional to (1, 1/sqrt(2), ..., 1/sqrt(p)); harmonic: beta proportional to (1/10, 1/11, ..., 1/(p+9)); moderately sparse: (10 repeated 10 times, 1 repeated 90 times, then 0); very sparse: (1 repeated 10 times, then 0). Each vector is rescaled to ||beta||_2=2.
- Estimand and truth: Y_i(w)=X_i^T beta + w + epsilon_i, w in {0,1}; ATE=E[Y_i(1)-Y_i(0)]=1.

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| i,n | Individual index and table size | i=1,...,n; independent rows under the declared factorization. |
| A,W,a,Y | Treatment aliases, intervention and observed outcome | A=W when the source uses W for treatment; a in {0,1}; Y is the outcome under assigned treatment. |
| exp,log,expit | Functions | Natural exponential/logarithm; expit(z)=1/(1+exp(-z)). |
| X_i,X_ij,j,p | Observed vector, coordinate and dimension | j=1,...,2000; p=2000; observed columns X1,...,X2000. |
| epsilon_i | Outcome disturbance | N(0,1), independent across rows and of all other draws under the inherited implementation convention. |
| Y_i(a),mu_a(X) | Potential outcome and arm mean | Y_i(a)=X_i^T beta_Y+c a+epsilon_i; mu_a(X)=X^T beta_Y+c a, with c=1; beta_Y=beta denotes the outcome coefficient vector. |
| $\beta,r_j,\lVert\cdot\rVert_2$ | Outcome coefficients, raw profile, Euclidean norm | beta_j=2 r_j/sqrt(sum r_l^2). Dense r_j=j^(-1/2); harmonic r_j=1/(j+9); moderately sparse r_j=10 for j<=10, 1 for 11<=j<=100, else 0; very sparse r_j=1 for j<=10, else 0. |
| Z_i,I_p | Covariate innovations and identity matrix | Z_i~N_p(0,I_p), independent across rows and of other random draws; X_i=C_i+Z_i. |
| C_i,delta | Latent centre and separation vector | C_i=0 or delta with equal probability; treatment probability is 0.2 or 0.8, respectively. Dense delta_j=4/sqrt(n); sparse delta_j=40/sqrt(n) for j=1 mod 10 and 0 otherwise. n is the actual supplied table size. |
| X1 through X2000 | Observed covariates | Coordinate laws above; 2000 observed columns. |
| `n_reference` | Fixed scenario parameter | 500 |
| `p` | Fixed scenario parameter | 2000 |
| `beta_profile` | Fixed scenario parameter | dense; harmonic; moderately_sparse; very_sparse |
| `beta_l2_norm` | Fixed scenario parameter | 2.0 |
| `delta_profile` | Fixed scenario parameter | delta_dense; delta_sparse |
| `delta_dense_multiplier` | Fixed scenario parameter | 4.0 |
| `delta_sparse_multiplier` | Fixed scenario parameter | 40.0 |
| `delta_sparse_period` | Fixed scenario parameter | 10 |
| `cluster_zero_probability` | Fixed scenario parameter | 0.5 |
| `treatment_probability_if_cluster_zero` | Fixed scenario parameter | 0.2 |
| `treatment_probability_if_cluster_delta` | Fixed scenario parameter | 0.8 |
| `source_cluster_zero_given_control` | Fixed scenario parameter | 0.8 |
| `source_cluster_zero_given_treated` | Fixed scenario parameter | 0.2 |
| `source_treatment_marginal_probability` | Fixed scenario parameter | 0.5 |
| `z_sd` | Fixed scenario parameter | 1.0 |
| `epsilon_sd` | Fixed scenario parameter | 1.0 |
| `treatment_effect` | Fixed scenario parameter | 1.0 |

Scenario dictionaries (inherited public settings, not newly chosen parameters):

The eight settings cross the two cluster-shift profiles with the four outcome coefficient profiles defined above. The shift changes the covariate and assignment relationship, and the coefficient profile changes the baseline outcome. The population ATE is 1 for every setting.

- `delta_dense_dense`: {"n_reference": 500, "p": 2000, "beta_profile": "dense", "beta_l2_norm": 2.0, "delta_profile": "delta_dense", "delta_dense_multiplier": 4.0, "delta_sparse_multiplier": 40.0, "delta_sparse_period": 10, "cluster_zero_probability": 0.5, "treatment_probability_if_cluster_zero": 0.2, "treatment_probability_if_cluster_delta": 0.8, "source_cluster_zero_given_control": 0.8, "source_cluster_zero_given_treated": 0.2, "source_treatment_marginal_probability": 0.5, "z_sd": 1.0, "epsilon_sd": 1.0, "treatment_effect": 1.0}. Truth: 1.0. Analytical potential-outcome contrast. Under Y(w)=X^T beta + tau*w + epsilon, E[Y(1)-Y(0)]=tau; the paper’s coefficient of W is 1. No Monte Carlo or quadrature is used.
- `delta_dense_harmonic`: {"n_reference": 500, "p": 2000, "beta_profile": "harmonic", "beta_l2_norm": 2.0, "delta_profile": "delta_dense", "delta_dense_multiplier": 4.0, "delta_sparse_multiplier": 40.0, "delta_sparse_period": 10, "cluster_zero_probability": 0.5, "treatment_probability_if_cluster_zero": 0.2, "treatment_probability_if_cluster_delta": 0.8, "source_cluster_zero_given_control": 0.8, "source_cluster_zero_given_treated": 0.2, "source_treatment_marginal_probability": 0.5, "z_sd": 1.0, "epsilon_sd": 1.0, "treatment_effect": 1.0}. Truth: 1.0. Analytical potential-outcome contrast. Under Y(w)=X^T beta + tau*w + epsilon, E[Y(1)-Y(0)]=tau; the paper’s coefficient of W is 1. No Monte Carlo or quadrature is used.
- `delta_dense_moderately_sparse`: {"n_reference": 500, "p": 2000, "beta_profile": "moderately_sparse", "beta_l2_norm": 2.0, "delta_profile": "delta_dense", "delta_dense_multiplier": 4.0, "delta_sparse_multiplier": 40.0, "delta_sparse_period": 10, "cluster_zero_probability": 0.5, "treatment_probability_if_cluster_zero": 0.2, "treatment_probability_if_cluster_delta": 0.8, "source_cluster_zero_given_control": 0.8, "source_cluster_zero_given_treated": 0.2, "source_treatment_marginal_probability": 0.5, "z_sd": 1.0, "epsilon_sd": 1.0, "treatment_effect": 1.0}. Truth: 1.0. Analytical potential-outcome contrast. Under Y(w)=X^T beta + tau*w + epsilon, E[Y(1)-Y(0)]=tau; the paper’s coefficient of W is 1. No Monte Carlo or quadrature is used.
- `delta_dense_very_sparse`: {"n_reference": 500, "p": 2000, "beta_profile": "very_sparse", "beta_l2_norm": 2.0, "delta_profile": "delta_dense", "delta_dense_multiplier": 4.0, "delta_sparse_multiplier": 40.0, "delta_sparse_period": 10, "cluster_zero_probability": 0.5, "treatment_probability_if_cluster_zero": 0.2, "treatment_probability_if_cluster_delta": 0.8, "source_cluster_zero_given_control": 0.8, "source_cluster_zero_given_treated": 0.2, "source_treatment_marginal_probability": 0.5, "z_sd": 1.0, "epsilon_sd": 1.0, "treatment_effect": 1.0}. Truth: 1.0. Analytical potential-outcome contrast. Under Y(w)=X^T beta + tau*w + epsilon, E[Y(1)-Y(0)]=tau; the paper’s coefficient of W is 1. No Monte Carlo or quadrature is used.
- `delta_sparse_dense`: {"n_reference": 500, "p": 2000, "beta_profile": "dense", "beta_l2_norm": 2.0, "delta_profile": "delta_sparse", "delta_dense_multiplier": 4.0, "delta_sparse_multiplier": 40.0, "delta_sparse_period": 10, "cluster_zero_probability": 0.5, "treatment_probability_if_cluster_zero": 0.2, "treatment_probability_if_cluster_delta": 0.8, "source_cluster_zero_given_control": 0.8, "source_cluster_zero_given_treated": 0.2, "source_treatment_marginal_probability": 0.5, "z_sd": 1.0, "epsilon_sd": 1.0, "treatment_effect": 1.0}. Truth: 1.0. Analytical potential-outcome contrast. Under Y(w)=X^T beta + tau*w + epsilon, E[Y(1)-Y(0)]=tau; the paper’s coefficient of W is 1. No Monte Carlo or quadrature is used.
- `delta_sparse_harmonic`: {"n_reference": 500, "p": 2000, "beta_profile": "harmonic", "beta_l2_norm": 2.0, "delta_profile": "delta_sparse", "delta_dense_multiplier": 4.0, "delta_sparse_multiplier": 40.0, "delta_sparse_period": 10, "cluster_zero_probability": 0.5, "treatment_probability_if_cluster_zero": 0.2, "treatment_probability_if_cluster_delta": 0.8, "source_cluster_zero_given_control": 0.8, "source_cluster_zero_given_treated": 0.2, "source_treatment_marginal_probability": 0.5, "z_sd": 1.0, "epsilon_sd": 1.0, "treatment_effect": 1.0}. Truth: 1.0. Analytical potential-outcome contrast. Under Y(w)=X^T beta + tau*w + epsilon, E[Y(1)-Y(0)]=tau; the paper’s coefficient of W is 1. No Monte Carlo or quadrature is used.
- `delta_sparse_moderately_sparse`: {"n_reference": 500, "p": 2000, "beta_profile": "moderately_sparse", "beta_l2_norm": 2.0, "delta_profile": "delta_sparse", "delta_dense_multiplier": 4.0, "delta_sparse_multiplier": 40.0, "delta_sparse_period": 10, "cluster_zero_probability": 0.5, "treatment_probability_if_cluster_zero": 0.2, "treatment_probability_if_cluster_delta": 0.8, "source_cluster_zero_given_control": 0.8, "source_cluster_zero_given_treated": 0.2, "source_treatment_marginal_probability": 0.5, "z_sd": 1.0, "epsilon_sd": 1.0, "treatment_effect": 1.0}. Truth: 1.0. Analytical potential-outcome contrast. Under Y(w)=X^T beta + tau*w + epsilon, E[Y(1)-Y(0)]=tau; the paper’s coefficient of W is 1. No Monte Carlo or quadrature is used.
- `delta_sparse_very_sparse`: {"n_reference": 500, "p": 2000, "beta_profile": "very_sparse", "beta_l2_norm": 2.0, "delta_profile": "delta_sparse", "delta_dense_multiplier": 4.0, "delta_sparse_multiplier": 40.0, "delta_sparse_period": 10, "cluster_zero_probability": 0.5, "treatment_probability_if_cluster_zero": 0.2, "treatment_probability_if_cluster_delta": 0.8, "source_cluster_zero_given_control": 0.8, "source_cluster_zero_given_treated": 0.2, "source_treatment_marginal_probability": 0.5, "z_sd": 1.0, "epsilon_sd": 1.0, "treatment_effect": 1.0}. Truth: 1.0. Analytical potential-outcome contrast. Under Y(w)=X^T beta + tau*w + epsilon, E[Y(1)-Y(0)]=tau; the paper’s coefficient of W is 1. No Monte Carlo or quadrature is used.

## Data-generating process and estimand

- **Estimand.** ATE: $E[Y(1)-Y(0)]$, the average intervention contrast over the full specified population, on the original outcome scale. Population average treatment effect E[Y(1)-Y(0)] for an intervention setting W from 0 to 1 while holding each unit’s pretreatment X fixed; the two-cluster linear outcome equation gives Y(w)=X^T beta + w + epsilon and hence ATE=1.
- **Truth check.** Use the scenario-specific derivations and numerical reference values above. References are inherited public teaching values, not claims of completed benchmark estimation. Distinguish exact constant contrasts from quadrature approximations and verify convergence for the latter.

## Benchmark comparison

- **Output and comparator.** Return a scalar population ATE. Use the same observed table for all methods. Assign row i (starting at zero) to fold i modulo 5; fit nuisances on the other four folds and predict only held-out rows. Standardize covariates using training-fold means and standard deviations; leave zero-variance columns at zero. Fit ridge logistic propensity regression (unpenalized intercept, penalty (1/2) times the squared coefficient norm added to the mean negative log likelihood) and clip fitted probabilities to [0.01,0.99]. Fit separate ridge least-squares outcome regressions by treatment arm (unpenalized intercept; mean squared loss divided by 2 plus squared coefficient norm divided by 2). Compute standardization as the mean predicted arm difference, IPW as the mean of A*Y/e-(1-A)*Y/(1-e), and AIPW as the mean of the predicted arm difference plus A*(Y-mu1)/e-(1-A)*(Y-mu0)/(1-e). The penalty, folds and clipping are explicit editorial comparator choices, not oracle inputs or claims of correctly specified nuisances. In particular, linear nuisance regressions may be misspecified here. Fail a method if a training fold lacks either arm, optimization does not converge, or predictions are nonfinite; do not silently retry. Optional AIPW intervals use the held-out score standard deviation divided by sqrt(n), with normal critical value 1.96; their coverage is an empirical question. No estimator experiment has been executed.
- **Scoring and replication.** Unexecuted editorial proposal: 1000 independent tables per inherited scenario at its source reference n when supplied, otherwise n=500. Report bias, RMSE, valid-interval coverage and length with Monte Carlo uncertainty separately by scenario. Report point metrics over finite estimates with their denominator. Count missing, nonfinite or errored estimates out of all 1000 attempts as failures. Report interval coverage and mean length over valid intervals with their denominator, and separately report all-attempt coverage counting invalid or missing intervals as noncoverage. Do not count invalid intervals as successful outputs.  Do not pool scenarios or equate a generator smoke check with a method benchmark.

## Materials and access

- **Public materials.** [record](../../../../dgp-submissions/registry/drafts/ate-athey-imbens-wager-2018-arb-v1.json); [draft](../../../../dgp-submissions/registry/drafts/ate-athey-imbens-wager-2018-arb-v1.md); [generator](../../../../dgp-submissions/registry/generators/ate-athey-imbens-wager-2018-arb-v1.py); [archive](../../../../dgp-submissions/incoming/ate-athey-imbens-wager-2018-arb-v1.zip). Preserve existing attribution and sharing terms; no new license is asserted.
- **Reproduction and protected materials.** In an isolated Python/NumPy environment without credentials, select each named parameter dictionary from archive config.json, call `generator.generate(config,n=128,seed=1729)` and the archive truth function, and verify observed schema, binary assignment, missingness mask where applicable, finite nonmissing values and the reference derivation. Record software versions. Preserve all declared draw levels and sample-size-dependent parameters. This is a proposed check recipe, not a claim that it was executed in this migration. Future held-out seeds, evaluation tables and truths require separate private review.
