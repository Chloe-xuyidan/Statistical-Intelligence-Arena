# Sparse two-stage high-dimensional treatment assignment with Gaussian AR(1) covariates

## Research question

- **Primary domain.** `ate`
- **Keywords.** High dimensional covariates; Covariate-dependent assignment
- **Question and intended use.** Migrate this documented mechanism as an ATE evaluation candidate, retaining every scenario within its mechanism family. Scientific acceptance remains pending.
- **Behavior under test.** Recover the population intervention contrast under the covariate, assignment and outcome structure below. Source versions with distinct mechanisms are retained separately.

## Study design and data source

- **Motivation and references.** [Athey, S., Imbens, G. W. and Wager, S. (2018). Approximate residual balancing: Debiased inference of average treatment effects in high dimensions. Journal of the Royal Statistical Society: Series B (Statistical Methodology), 80(4), 597–623. DOI: 10.1111/rssb.12268.](https://doi.org/10.1111/rssb.12268). Inherited locator: Section 5.2, unnumbered paragraph headed by the sparse two-stage setting, electronic-reprint PDF reader pp. 21–22/27 (zero-based indices 20–21), printed pp. 617–618; Table 3 and its footnote on printed p. 618 give n=1000, p=2000, rho=0.5, and 400 replications. The paragraph contains no numbered equations. Supplementary file is listed as proofs, but the publisher download returned HTTP 403 in this run. The paper cites the balanceHD R package, but no author-code commit was used or pinned. The selected configuration is retained from the archived implementation; deviations are described below.
- **Population and sampling.** Individual; reference experiment n=1000 and p=2000.; The implementation samples individuals independently. Within each individual, X coordinates are correlated with Cov(X_ij,X_ik)=rho^|j-k|; W depends on X and latent epsilon_1; Y depends on X, W and epsilon_2. No within-person repeated measures, clusters, panels or interference. Cross-independence beyond the paper's stated error independence is an implementation assumption recorded above. Scenario settings are preserved below. A proposed n=128 smoke check is distinct from the cited paper sample sizes and estimator experiments.
The five mechanism descriptions were also checked against [the authors’ preprint, Section 5.2](https://arxiv.org/html/1604.07125v4#S5.SS2). The archived journal-based configuration remains authoritative for the retained dimension and coefficient norms.

- **Source adaptations.** Generate X from the specified Gaussian Toeplitz covariance using an AR(1) Gaussian recursion; this is distribution-equivalent to drawing a multivariate normal with Sigma_ij=rho^|i-j|, but not the same pseudorandom sequence. Independently sample covariate rows and the two standard-normal errors. The source states that epsilon_i1 and epsilon_i2 are independent standard Gaussian, but does not enumerate every cross-independence relation with X and across i; this executable factorization is an explicit implementation convention pending scientific review. State the benchmark target explicitly as population ATE. The paper's observed outcome equation has a constant additive treatment term 0.5, so its corresponding population ATE and ATT both equal 0.5 under the potential-outcome interpretation Y_i(w)=X_i^T beta_Y+0.5 w+epsilon_i2.

## DAG and identification

- **Variables and causal structure.** X groups the observed baseline coordinates. Independent disturbances with one child are omitted from the diagram. Equations retain source notation. Source treatment W, where present, corresponds to A in the graph.
- **DAG edges.** `X -> A, X -> Y, A -> Y`
- **Assumptions.** Consistency and well-defined treatment interventions W=0 and W=1. No interference: one individual's potential outcomes do not depend on other individuals' treatment assignments. Treatment exchangeability conditional on X under the implementation convention that epsilon_1 is independent of epsilon_2 and X; then W is independent of both potential outcomes conditional on X. Pointwise positivity holds for finite X because the logistic probability is strictly between 0 and 1 after integrating over epsilon_1. Uniform overlap is not guaranteed on unbounded Gaussian support and is a scientific review item. The outcome disturbance epsilon_2 is shared across the two potential outcomes for each individual; this potential-outcome coupling follows the structural observed-outcome equation.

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
\begin{aligned}
&p=2000,\quad X_i\sim N_p(0,\Sigma),\quad\Sigma_{jk}=0.5^{|j-k|}.\\
&r_{Y,j}=j^{-2},\quad r_{W,j}=j^{-2}\ (\text{very-sparse label})\ \text{or}\ j^{-1/2}\ (\text{dense}).\\
&\beta_Y=s_Y r_Y/\|r_Y\|_2,\quad\beta_W=s_W r_W/\|r_W\|_2,\quad(s_Y,s_W)\in\{1,4\}^2.\\
&\epsilon_{i1},\epsilon_{i2}\overset{iid}\sim N(0,1),\quad\theta_i=X_i^T\beta_W+\epsilon_{i1},\quad A_i\mid\theta_i\sim\mathrm{Bernoulli}((1+e^{\theta_i})^{-1}).\\
&Y_i=X_i^T\beta_Y+0.5A_i+\epsilon_{i2}.
\end{aligned}
```

The following inherited equations and conditions are retained explicitly, including prose that is not represented by a display-math block:

- Covariates: X_i ~ Normal_p(0,Sigma), Sigma_jk=rho^|j-k|; Table 3 uses rho=0.5, p=2000.
- Latent first-stage index: theta_i = X_i^T beta_W + epsilon_i1.
- Treatment assignment: W_i | theta_i ~ Bernoulli(1/(1+exp(theta_i))) = Bernoulli(expit(-theta_i)).
- Outcome: Y_i = X_i^T beta_Y + 0.5 W_i + epsilon_i2.
- Structure coefficient profile: beta_Y,j proportional to 1/j^2 for j=1,...,p; Table 3 varies ||beta_Y||_2 in {1,4}.
- Very-sparse-labeled propensity profile: beta_W,j proportional to 1/j^2 for j=1,...,p; Table 3 varies ||beta_W||_2 in {1,4}. All coordinates are technically nonzero.
- Dense propensity profile: beta_W,j proportional to 1/sqrt(j) for j=1,...,p; Table 3 varies ||beta_W||_2 in {1,4}.
- Noise: epsilon_i1 and epsilon_i2 are independent standard Gaussian errors; implementation samples N(0,1) independently from X and across individuals as an explicit convention.
- Estimand: Y_i(w)=X_i^T beta_Y+0.5 w+epsilon_i2; ATE=E[Y_i(1)-Y_i(0)]=0.5.

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| r_Y,r_W,s_Y,s_W | Raw coefficient profiles and norms | r_Y,j=j^-2; r_W,j=j^-2 or j^-1/2; s_Y,s_W each 1 or 4, fixed per scenario. |
| i,n | Individual index and table size | i=1,...,n; independent rows under the declared factorization. |
| A,W,a,Y | Treatment aliases, intervention and observed outcome | A=W when the source uses W for treatment; a in {0,1}; Y is the outcome under assigned treatment. |
| exp,log,expit | Functions | Natural exponential/logarithm; expit(z)=1/(1+exp(-z)). |
| X_i,X_ij,j,p | Observed vector, coordinate and dimension | j=1,...,2000; p=2000; observed columns X1,...,X2000. |
| epsilon_i | Outcome disturbance (alias epsilon_i2) | N(0,1), independent across rows and of all other draws under the inherited implementation convention. |
| Y_i(a),mu_a(X) | Potential outcome and arm mean | Y_i(a)=X_i^T beta_Y+c a+epsilon_i; mu_a(X)=X^T beta_Y+c a, with c=0.5; beta_Y denotes the outcome coefficient vector. |
| Sigma,rho | Covariance and correlation | Sigma_jk=0.5^\|j-k\|; X_i~N_p(0,Sigma). |
| beta_Y,beta_W | Outcome and propensity coefficient vectors | beta_Y proportional to j^(-2), normalized to norm 1 or 4; beta_W proportional to j^(-2) or j^(-1/2), normalized to norm 1 or 4. All eight profile/norm combinations are retained. |
| theta_i,epsilon_i1,epsilon_i2 | First-stage index and independent noises | theta_i=X_i^T beta_W+epsilon_i1; both noises independent N(0,1), independent of X and across rows. epsilon_i2 is the outcome noise; P(A_i=1\|theta_i)=expit(-theta_i). |
| X1 through X2000 | Observed covariates | Coordinate laws above; 2000 observed columns. |
| `n_reference` | Fixed scenario parameter | 1000 |
| `p` | Fixed scenario parameter | 2000 |
| `rho` | Fixed scenario parameter | 0.5 |
| `beta_y_profile` | Fixed scenario parameter | inverse_square |
| `beta_y_norm` | Fixed scenario parameter | 1.0; 4.0 |
| `beta_w_profile` | Fixed scenario parameter | very_sparse; dense |
| `beta_w_norm` | Fixed scenario parameter | 1.0; 4.0 |
| `theta_noise_sd` | Fixed scenario parameter | 1.0 |
| `outcome_noise_sd` | Fixed scenario parameter | 1.0 |
| `treatment_effect` | Fixed scenario parameter | 0.5 |
| `beta_index_start` | Fixed scenario parameter | 1 |

Scenario dictionaries (inherited public settings, not newly chosen parameters):

The eight settings cross the two treatment coefficient profiles with the two treatment coefficient norms and the two outcome coefficient norms. In each ID, `bw` denotes the treatment coefficient norm and `by` denotes the outcome coefficient norm. The population ATE is 0.5 for every setting.

- `prop_very_sparse_bw1_by1`: {"n_reference": 1000, "p": 2000, "rho": 0.5, "beta_y_profile": "inverse_square", "beta_y_norm": 1.0, "beta_w_profile": "very_sparse", "beta_w_norm": 1.0, "theta_noise_sd": 1.0, "outcome_noise_sd": 1.0, "treatment_effect": 0.5, "beta_index_start": 1}. Truth: 0.5. Analytic structural contrast; Y_i(1)=X_i^T beta_Y+0.5+epsilon_i2 and Y_i(0)=X_i^T beta_Y+epsilon_i2, hence difference 0.5 exactly. estimated_error is zero because no numerical integration or simulation is used.
- `prop_very_sparse_bw1_by4`: {"n_reference": 1000, "p": 2000, "rho": 0.5, "beta_y_profile": "inverse_square", "beta_y_norm": 4.0, "beta_w_profile": "very_sparse", "beta_w_norm": 1.0, "theta_noise_sd": 1.0, "outcome_noise_sd": 1.0, "treatment_effect": 0.5, "beta_index_start": 1}. Truth: 0.5. Analytic structural contrast; Y_i(1)=X_i^T beta_Y+0.5+epsilon_i2 and Y_i(0)=X_i^T beta_Y+epsilon_i2, hence difference 0.5 exactly. estimated_error is zero because no numerical integration or simulation is used.
- `prop_very_sparse_bw4_by1`: {"n_reference": 1000, "p": 2000, "rho": 0.5, "beta_y_profile": "inverse_square", "beta_y_norm": 1.0, "beta_w_profile": "very_sparse", "beta_w_norm": 4.0, "theta_noise_sd": 1.0, "outcome_noise_sd": 1.0, "treatment_effect": 0.5, "beta_index_start": 1}. Truth: 0.5. Analytic structural contrast; Y_i(1)=X_i^T beta_Y+0.5+epsilon_i2 and Y_i(0)=X_i^T beta_Y+epsilon_i2, hence difference 0.5 exactly. estimated_error is zero because no numerical integration or simulation is used.
- `prop_very_sparse_bw4_by4`: {"n_reference": 1000, "p": 2000, "rho": 0.5, "beta_y_profile": "inverse_square", "beta_y_norm": 4.0, "beta_w_profile": "very_sparse", "beta_w_norm": 4.0, "theta_noise_sd": 1.0, "outcome_noise_sd": 1.0, "treatment_effect": 0.5, "beta_index_start": 1}. Truth: 0.5. Analytic structural contrast; Y_i(1)=X_i^T beta_Y+0.5+epsilon_i2 and Y_i(0)=X_i^T beta_Y+epsilon_i2, hence difference 0.5 exactly. estimated_error is zero because no numerical integration or simulation is used.
- `prop_dense_bw1_by1`: {"n_reference": 1000, "p": 2000, "rho": 0.5, "beta_y_profile": "inverse_square", "beta_y_norm": 1.0, "beta_w_profile": "dense", "beta_w_norm": 1.0, "theta_noise_sd": 1.0, "outcome_noise_sd": 1.0, "treatment_effect": 0.5, "beta_index_start": 1}. Truth: 0.5. Analytic structural contrast; Y_i(1)=X_i^T beta_Y+0.5+epsilon_i2 and Y_i(0)=X_i^T beta_Y+epsilon_i2, hence difference 0.5 exactly. estimated_error is zero because no numerical integration or simulation is used.
- `prop_dense_bw1_by4`: {"n_reference": 1000, "p": 2000, "rho": 0.5, "beta_y_profile": "inverse_square", "beta_y_norm": 4.0, "beta_w_profile": "dense", "beta_w_norm": 1.0, "theta_noise_sd": 1.0, "outcome_noise_sd": 1.0, "treatment_effect": 0.5, "beta_index_start": 1}. Truth: 0.5. Analytic structural contrast; Y_i(1)=X_i^T beta_Y+0.5+epsilon_i2 and Y_i(0)=X_i^T beta_Y+epsilon_i2, hence difference 0.5 exactly. estimated_error is zero because no numerical integration or simulation is used.
- `prop_dense_bw4_by1`: {"n_reference": 1000, "p": 2000, "rho": 0.5, "beta_y_profile": "inverse_square", "beta_y_norm": 1.0, "beta_w_profile": "dense", "beta_w_norm": 4.0, "theta_noise_sd": 1.0, "outcome_noise_sd": 1.0, "treatment_effect": 0.5, "beta_index_start": 1}. Truth: 0.5. Analytic structural contrast; Y_i(1)=X_i^T beta_Y+0.5+epsilon_i2 and Y_i(0)=X_i^T beta_Y+epsilon_i2, hence difference 0.5 exactly. estimated_error is zero because no numerical integration or simulation is used.
- `prop_dense_bw4_by4`: {"n_reference": 1000, "p": 2000, "rho": 0.5, "beta_y_profile": "inverse_square", "beta_y_norm": 4.0, "beta_w_profile": "dense", "beta_w_norm": 4.0, "theta_noise_sd": 1.0, "outcome_noise_sd": 1.0, "treatment_effect": 0.5, "beta_index_start": 1}. Truth: 0.5. Analytic structural contrast; Y_i(1)=X_i^T beta_Y+0.5+epsilon_i2 and Y_i(0)=X_i^T beta_Y+epsilon_i2, hence difference 0.5 exactly. estimated_error is zero because no numerical integration or simulation is used.

## Data-generating process and estimand

- **Estimand.** ATE: $E[Y(1)-Y(0)]$, the average intervention contrast over the full specified population, on the original outcome scale. E[Y(1)-Y(0)] under interventions setting W=1 versus W=0 in the superpopulation defined by the sparse two-stage DGP; use the same pre-treatment X and epsilon_2 for both potential outcomes.
- **Truth check.** Use the scenario-specific derivations and numerical reference values above. References are inherited public teaching values, not claims of completed benchmark estimation. Distinguish exact constant contrasts from quadrature approximations and verify convergence for the latter.

## Benchmark comparison

- **Output and comparator.** Return a scalar population ATE. Use the same observed table for all methods. Assign row i (starting at zero) to fold i modulo 5; fit nuisances on the other four folds and predict only held-out rows. Standardize covariates using training-fold means and standard deviations; leave zero-variance columns at zero. Fit ridge logistic propensity regression (unpenalized intercept, penalty (1/2) times the squared coefficient norm added to the mean negative log likelihood) and clip fitted probabilities to [0.01,0.99]. Fit separate ridge least-squares outcome regressions by treatment arm (unpenalized intercept; mean squared loss divided by 2 plus squared coefficient norm divided by 2). Compute standardization as the mean predicted arm difference, IPW as the mean of A*Y/e-(1-A)*Y/(1-e), and AIPW as the mean of the predicted arm difference plus A*(Y-mu1)/e-(1-A)*(Y-mu0)/(1-e). The penalty, folds and clipping are explicit editorial comparator choices, not oracle inputs or claims of correctly specified nuisances. In particular, linear nuisance regressions may be misspecified here. Fail a method if a training fold lacks either arm, optimization does not converge, or predictions are nonfinite; do not silently retry. Optional AIPW intervals use the held-out score standard deviation divided by sqrt(n), with normal critical value 1.96; their coverage is an empirical question. No estimator experiment has been executed.
- **Scoring and replication.** Unexecuted editorial proposal: 1000 independent tables per inherited scenario at its source reference n when supplied, otherwise n=500. Report bias, RMSE, valid-interval coverage and length with Monte Carlo uncertainty separately by scenario. Report point metrics over finite estimates with their denominator. Count missing, nonfinite or errored estimates out of all 1000 attempts as failures. Report interval coverage and mean length over valid intervals with their denominator, and separately report all-attempt coverage counting invalid or missing intervals as noncoverage. Do not count invalid intervals as successful outputs.  Do not pool scenarios or equate a generator smoke check with a method benchmark.

## Materials and access

- **Public materials.** [record](../../../../dgp-submissions/registry/drafts/ate-athey-imbens-wager-2018-arb-v3.json); [draft](../../../../dgp-submissions/registry/drafts/ate-athey-imbens-wager-2018-arb-v3.md); [generator](../../../../dgp-submissions/registry/generators/ate-athey-imbens-wager-2018-arb-v3.py); [archive](../../../../dgp-submissions/incoming/ate-athey-imbens-wager-2018-arb-v3.zip). Preserve existing attribution and sharing terms; no new license is asserted.
- **Reproduction and protected materials.** In an isolated Python/NumPy environment without credentials, select each named parameter dictionary from archive config.json, call `generator.generate(config,n=128,seed=1729)` and the archive truth function, and verify observed schema, binary assignment, missingness mask where applicable, finite nonmissing values and the reference derivation. Record software versions. Preserve all declared draw levels and sample-size-dependent parameters. This is a proposed check recipe, not a claim that it was executed in this migration. Future held-out seeds, evaluation tables and truths require separate private review.
