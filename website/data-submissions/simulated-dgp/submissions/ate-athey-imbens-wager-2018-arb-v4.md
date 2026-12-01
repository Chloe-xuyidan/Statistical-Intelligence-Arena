# Moderately sparse two-stage ATE DGP with index-shifted outcome coefficients

## Research question

- **Primary domain.** `ate`
- **Keywords.** High dimensional covariates; Covariate-dependent assignment
- **Question and intended use.** Migrate this documented mechanism as an ATE evaluation candidate, retaining every scenario within its mechanism family. Scientific acceptance remains pending.
- **Behavior under test.** Recover the population intervention contrast under the covariate, assignment and outcome structure below. Source versions with distinct mechanisms are retained separately.

## Study design and data source

- **Motivation and references.** [Athey, S., Imbens, G. W. and Wager, S. (2018). Approximate residual balancing: Debiased inference of average treatment effects in high dimensions. Journal of the Royal Statistical Society: Series B (Statistical Methodology), 80(4), 597-623. DOI: 10.1111/rssb.12268.](https://doi.org/10.1111/rssb.12268). Inherited locator: Section 5.2, paragraph headed by the unnumbered “moderately sparse two-stage” simulation description; electronic reprint PDF page 22/27 (printed page 618) for the shifted-index and treatment-logistic definition. Coefficient shapes are in the equation labelled eq:betas in Section 5.2, PDF page 21/27 (printed page 617), with dense/harmonic/moderately sparse/very sparse definitions. Table 4 and its footnote: PDF page 23/27 (printed page 619), n=600, p=2000, ||beta_Y||_2=1, 400 replications, rho in {0.5,0.9}. The equation is not assigned a visible numbered equation in the reprint; paragraph and source label are used instead. Author software repository https://github.com/swager/balanceHD was cited in the article, but no repository code commit was used or claimed. The selected configuration is retained from the archived implementation; deviations are described below.
- **Population and sampling.** individual; Individuals are independent. Within each individual, X coordinates have AR(1) Gaussian correlation Sigma_ij=rho^|i-j|. W depends on the first 100 X coordinates through a logistic link. Outcome noise is independent across individuals and independent of X and W by implementation assumption; no interference. Scenario settings are preserved below. A proposed n=128 smoke check is distinct from the cited paper sample sizes and estimator experiments.
The five mechanism descriptions were also checked against [the authors’ preprint, Section 5.2](https://arxiv.org/html/1604.07125v4#S5.SS2). The archived journal-based configuration remains authoritative for the retained dimension and coefficient norms.

- **Source adaptations.** Generate the AR(1)-correlated Gaussian covariates by the equivalent Gaussian innovation recursion; this preserves the specified joint distribution but not the authors’ random-number sequence. Implement the paper-specified index permutation k_j = 23*(j-1) mod p in zero-based array form, then normalize each outcome coefficient profile to the Table 4 norm ||beta_Y||_2=1. Make the ATE target explicit through the potential-outcome representation Y(w)=X^T beta_Y + 0.5*w + epsilon, implied by the source outcome equation. For executable sampling, draw outcome errors independently of X and W and across individuals; the two-stage paragraph specifies standard Gaussian outcome noise but does not enumerate every cross-independence relation. This additional independence convention is pending scientific confirmation.

## DAG and identification

- **Variables and causal structure.** X groups the observed baseline coordinates. Independent disturbances with one child are omitted from the diagram. Equations retain source notation. Source treatment W, where present, corresponds to A in the graph.
- **DAG edges.** `X -> A, X -> Y, A -> Y`
- **Assumptions.** Consistency: the observed outcome equals Y(W). The structural outcome error is independent of pretreatment X and treatment assignment W under this implementation, so conditional exchangeability holds given the full X vector; the complete cross-independence statement is not fully enumerated in the source paragraph and remains for scientific review. For every finite X the specified logistic probability is strictly between 0 and 1; because the Gaussian support is unbounded, no uniform propensity-score bound away from 0 and 1 is claimed. Individuals are independently sampled from the superpopulation; there is no interference.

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
&p=2000,\quad\rho\in\{0.5,0.9\},\quad X_i\sim N_p(0,\Sigma),\quad\Sigma_{jk}=\rho^{|j-k|}.\\
&k_j=23(j-1)\bmod p,\quad j=1,\ldots,p.\\
&r_j=\begin{cases}(1+k_j)^{-1/2}&\text{dense},\\(10+k_j)^{-1}&\text{harmonic},\\10\mathbf1(k_j<10)+\mathbf1(10\le k_j<100)&\text{moderately sparse},\\\mathbf1(k_j<10)&\text{very sparse}.\end{cases}\\
&\beta_Y=r/\|r\|_2,\quad A_i\mid X_i\sim\mathrm{Bernoulli}\left(\mathrm{expit}\left(\sum_{j=1}^{100}X_{ij}/40\right)\right).\\
&\epsilon_i\sim N(0,1),\quad Y_i=X_i^T\beta_Y+0.5A_i+\epsilon_i.
\end{aligned}
```

The following inherited equations and conditions are retained explicitly, including prose that is not represented by a display-math block:

- Covariates: X_i ~ Normal_p(0,Sigma), Sigma_ij=rho^|i-j|; rho in {0.5,0.9}, p=2000.
- Equivalent Gaussian recursion used in implementation: X_i1=Z_i1; X_ij=rho*X_i,j-1 + sqrt(1-rho^2)*Z_ij for j=2,...,p, where innovations Z_ij are iid Normal(0,1). This is distributionally equivalent to the source covariance, not the same random draw sequence.
- Index permutation: k_j = (23*(j-1)) mod p. Construct raw profile b_{k_j} according to one of the four source profiles, then beta_Y=raw/sqrt(sum_j raw_j^2), so ||beta_Y||_2=1.
- Dense outcome profile: raw_j = 1/sqrt(1+k_j), k_j=(23*(j-1)) mod p.
- Harmonic outcome profile: raw_j = 1/(10+k_j), k_j=(23*(j-1)) mod p.
- Moderately sparse outcome profile: raw_j=10 if k_j<10; raw_j=1 if 10<=k_j<100; raw_j=0 if k_j>=100; k_j=(23*(j-1)) mod p.
- Very sparse outcome profile: raw_j=1 if k_j<10, otherwise 0; k_j=(23*(j-1)) mod p.
- Treatment assignment: W_i | X_i ~ Bernoulli(expit(sum_{j=1}^{100} X_ij/40)); equivalently P(W_i=1|X_i)=1/[1+exp(-sum_{j=1}^{100} X_ij/40)].
- Observed outcome: Y_i = X_i^T beta_Y + 0.5 W_i + epsilon_i, epsilon_i ~ Normal(0,1), independent under the implementation convention.
- Target / potential outcomes: Y_i(w)=X_i^T beta_Y + 0.5w + epsilon_i, w in {0,1}; ATE=E[Y_i(1)-Y_i(0)]=0.5.

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| i,n | Individual index and table size | i=1,...,n; independent rows under the declared factorization. |
| A,W,a,Y | Treatment aliases, intervention and observed outcome | A=W when the source uses W for treatment; a in {0,1}; Y is the outcome under assigned treatment. |
| exp,log,expit | Functions | Natural exponential/logarithm; expit(z)=1/(1+exp(-z)). |
| X_i,X_ij,j,p | Observed vector, coordinate and dimension | j=1,...,2000; p=2000; observed columns X1,...,X2000. |
| epsilon_i | Outcome disturbance | N(0,1), independent across rows and of all other draws under the inherited implementation convention. |
| Y_i(a),mu_a(X) | Potential outcome and arm mean | Y_i(a)=X_i^T beta_Y+c a+epsilon_i; mu_a(X)=X^T beta_Y+c a, with c=0.5; beta_Y denotes the outcome coefficient vector. |
| Sigma,rho,Z_ij | Covariance, correlation and innovations | rho in {0.5,0.9}; Sigma_jk=rho^\|j-k\|; independent Z_ij~N(0,1); X_i1=Z_i1 and X_ij=rho X_i,j-1+sqrt(1-rho^2)Z_ij. |
| k_j,raw_j,beta_Y | Permuted index and normalized coefficient profile | k_j=23(j-1) mod p; raw_j=(1+k_j)^(-1/2), (10+k_j)^(-1), 10 if k_j<10 / 1 if 10<=k_j<100 / 0 otherwise, or indicator(k_j<10). beta_Y=raw/\|\|raw\|\|_2; treatment probability expit(sum_(j=1)^100 X_ij/40). |
| X1 through X2000 | Observed covariates | Coordinate laws above; 2000 observed columns. |
| `n_reference` | Fixed scenario parameter | 600 |
| `p` | Fixed scenario parameter | 2000 |
| `rho` | Fixed scenario parameter | 0.5; 0.9 |
| `beta_y_model` | Fixed scenario parameter | dense; harmonic; moderately_sparse; very_sparse |
| `beta_y_norm` | Fixed scenario parameter | 1.0 |
| `index_multiplier` | Fixed scenario parameter | 23 |
| `treatment_n_terms` | Fixed scenario parameter | 100 |
| `treatment_denominator` | Fixed scenario parameter | 40.0 |
| `treatment_effect` | Fixed scenario parameter | 0.5 |
| `outcome_noise_sd` | Fixed scenario parameter | 1.0 |
| `source_replications` | Fixed scenario parameter | 400 |

Scenario dictionaries (inherited public settings, not newly chosen parameters):

The eight settings cross the four outcome coefficient profiles defined above with the two AR(1) correlations. The correlation changes the covariate law and the selected coefficient profile changes the baseline outcome. The population ATE is 0.5 for every setting.

- `dense_rho_0_5`: {"n_reference": 600, "p": 2000, "rho": 0.5, "beta_y_model": "dense", "beta_y_norm": 1.0, "index_multiplier": 23, "treatment_n_terms": 100, "treatment_denominator": 40.0, "treatment_effect": 0.5, "outcome_noise_sd": 1.0, "source_replications": 400}. Truth: 0.5. Analytical potential-outcome contrast. From Y(w)=X^T beta_Y + 0.5*w + epsilon, Y(1)-Y(0)=0.5 for every X and common epsilon, hence population ATE=0.5. estimated_error=0 because no numerical integration or Monte Carlo truth approximation is used.
- `dense_rho_0_9`: {"n_reference": 600, "p": 2000, "rho": 0.9, "beta_y_model": "dense", "beta_y_norm": 1.0, "index_multiplier": 23, "treatment_n_terms": 100, "treatment_denominator": 40.0, "treatment_effect": 0.5, "outcome_noise_sd": 1.0, "source_replications": 400}. Truth: 0.5. Analytical potential-outcome contrast. From Y(w)=X^T beta_Y + 0.5*w + epsilon, Y(1)-Y(0)=0.5 for every X and common epsilon, hence population ATE=0.5. estimated_error=0 because no numerical integration or Monte Carlo truth approximation is used.
- `harmonic_rho_0_5`: {"n_reference": 600, "p": 2000, "rho": 0.5, "beta_y_model": "harmonic", "beta_y_norm": 1.0, "index_multiplier": 23, "treatment_n_terms": 100, "treatment_denominator": 40.0, "treatment_effect": 0.5, "outcome_noise_sd": 1.0, "source_replications": 400}. Truth: 0.5. Analytical potential-outcome contrast. From Y(w)=X^T beta_Y + 0.5*w + epsilon, Y(1)-Y(0)=0.5 for every X and common epsilon, hence population ATE=0.5. estimated_error=0 because no numerical integration or Monte Carlo truth approximation is used.
- `harmonic_rho_0_9`: {"n_reference": 600, "p": 2000, "rho": 0.9, "beta_y_model": "harmonic", "beta_y_norm": 1.0, "index_multiplier": 23, "treatment_n_terms": 100, "treatment_denominator": 40.0, "treatment_effect": 0.5, "outcome_noise_sd": 1.0, "source_replications": 400}. Truth: 0.5. Analytical potential-outcome contrast. From Y(w)=X^T beta_Y + 0.5*w + epsilon, Y(1)-Y(0)=0.5 for every X and common epsilon, hence population ATE=0.5. estimated_error=0 because no numerical integration or Monte Carlo truth approximation is used.
- `moderately_sparse_rho_0_5`: {"n_reference": 600, "p": 2000, "rho": 0.5, "beta_y_model": "moderately_sparse", "beta_y_norm": 1.0, "index_multiplier": 23, "treatment_n_terms": 100, "treatment_denominator": 40.0, "treatment_effect": 0.5, "outcome_noise_sd": 1.0, "source_replications": 400}. Truth: 0.5. Analytical potential-outcome contrast. From Y(w)=X^T beta_Y + 0.5*w + epsilon, Y(1)-Y(0)=0.5 for every X and common epsilon, hence population ATE=0.5. estimated_error=0 because no numerical integration or Monte Carlo truth approximation is used.
- `moderately_sparse_rho_0_9`: {"n_reference": 600, "p": 2000, "rho": 0.9, "beta_y_model": "moderately_sparse", "beta_y_norm": 1.0, "index_multiplier": 23, "treatment_n_terms": 100, "treatment_denominator": 40.0, "treatment_effect": 0.5, "outcome_noise_sd": 1.0, "source_replications": 400}. Truth: 0.5. Analytical potential-outcome contrast. From Y(w)=X^T beta_Y + 0.5*w + epsilon, Y(1)-Y(0)=0.5 for every X and common epsilon, hence population ATE=0.5. estimated_error=0 because no numerical integration or Monte Carlo truth approximation is used.
- `very_sparse_rho_0_5`: {"n_reference": 600, "p": 2000, "rho": 0.5, "beta_y_model": "very_sparse", "beta_y_norm": 1.0, "index_multiplier": 23, "treatment_n_terms": 100, "treatment_denominator": 40.0, "treatment_effect": 0.5, "outcome_noise_sd": 1.0, "source_replications": 400}. Truth: 0.5. Analytical potential-outcome contrast. From Y(w)=X^T beta_Y + 0.5*w + epsilon, Y(1)-Y(0)=0.5 for every X and common epsilon, hence population ATE=0.5. estimated_error=0 because no numerical integration or Monte Carlo truth approximation is used.
- `very_sparse_rho_0_9`: {"n_reference": 600, "p": 2000, "rho": 0.9, "beta_y_model": "very_sparse", "beta_y_norm": 1.0, "index_multiplier": 23, "treatment_n_terms": 100, "treatment_denominator": 40.0, "treatment_effect": 0.5, "outcome_noise_sd": 1.0, "source_replications": 400}. Truth: 0.5. Analytical potential-outcome contrast. From Y(w)=X^T beta_Y + 0.5*w + epsilon, Y(1)-Y(0)=0.5 for every X and common epsilon, hence population ATE=0.5. estimated_error=0 because no numerical integration or Monte Carlo truth approximation is used.

## Data-generating process and estimand

- **Estimand.** ATE: $E[Y(1)-Y(0)]$, the average intervention contrast over the full specified population, on the original outcome scale. Population average treatment effect E[Y(1)-Y(0)] under the Section 5.2 moderately sparse two-stage DGP, comparing the intervention W=1 with W=0 while holding the same pretreatment X and outcome disturbance fixed.
- **Truth check.** Use the scenario-specific derivations and numerical reference values above. References are inherited public teaching values, not claims of completed benchmark estimation. Distinguish exact constant contrasts from quadrature approximations and verify convergence for the latter.

## Benchmark comparison

- **Output and comparator.** Return a scalar population ATE. Use the same observed table for all methods. Assign row i (starting at zero) to fold i modulo 5; fit nuisances on the other four folds and predict only held-out rows. Standardize covariates using training-fold means and standard deviations; leave zero-variance columns at zero. Fit ridge logistic propensity regression (unpenalized intercept, penalty (1/2) times the squared coefficient norm added to the mean negative log likelihood) and clip fitted probabilities to [0.01,0.99]. Fit separate ridge least-squares outcome regressions by treatment arm (unpenalized intercept; mean squared loss divided by 2 plus squared coefficient norm divided by 2). Compute standardization as the mean predicted arm difference, IPW as the mean of A*Y/e-(1-A)*Y/(1-e), and AIPW as the mean of the predicted arm difference plus A*(Y-mu1)/e-(1-A)*(Y-mu0)/(1-e). The penalty, folds and clipping are explicit editorial comparator choices, not oracle inputs or claims of correctly specified nuisances. In particular, linear nuisance regressions may be misspecified here. Fail a method if a training fold lacks either arm, optimization does not converge, or predictions are nonfinite; do not silently retry. Optional AIPW intervals use the held-out score standard deviation divided by sqrt(n), with normal critical value 1.96; their coverage is an empirical question. No estimator experiment has been executed.
- **Scoring and replication.** Unexecuted editorial proposal: 1000 independent tables per inherited scenario at its source reference n when supplied, otherwise n=500. Report bias, RMSE, valid-interval coverage and length with Monte Carlo uncertainty separately by scenario. Report point metrics over finite estimates with their denominator. Count missing, nonfinite or errored estimates out of all 1000 attempts as failures. Report interval coverage and mean length over valid intervals with their denominator, and separately report all-attempt coverage counting invalid or missing intervals as noncoverage. Do not count invalid intervals as successful outputs.  Do not pool scenarios or equate a generator smoke check with a method benchmark.

## Materials and access

- **Public materials.** [record](../../../../dgp-submissions/registry/drafts/ate-athey-imbens-wager-2018-arb-v4.json); [draft](../../../../dgp-submissions/registry/drafts/ate-athey-imbens-wager-2018-arb-v4.md); [generator](../../../../dgp-submissions/registry/generators/ate-athey-imbens-wager-2018-arb-v4.py); [archive](../../../../dgp-submissions/incoming/ate-athey-imbens-wager-2018-arb-v4.zip). Preserve existing attribution and sharing terms; no new license is asserted.
- **Reproduction and protected materials.** In an isolated Python/NumPy environment without credentials, select each named parameter dictionary from archive config.json, call `generator.generate(config,n=128,seed=1729)` and the archive truth function, and verify observed schema, binary assignment, missingness mask where applicable, finite nonmissing values and the reference derivation. Record software versions. Preserve all declared draw levels and sample-size-dependent parameters. This is a proposed check recipe, not a claim that it was executed in this migration. Future held-out seeds, evaluation tables and truths require separate private review.
