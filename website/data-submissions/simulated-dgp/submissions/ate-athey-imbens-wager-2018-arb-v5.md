# LaLonde-inspired misspecified treatment assignment with heterogeneous treatment effects

## Research question

- **Primary domain.** `ate`
- **Keywords.** High dimensional covariates; Covariate-dependent assignment
- **Question and intended use.** Migrate this documented mechanism as an ATE evaluation candidate, retaining every scenario within its mechanism family. Scientific acceptance remains pending.
- **Behavior under test.** Recover the population intervention contrast under the covariate, assignment and outcome structure below. Source versions with distinct mechanisms are retained separately.

## Study design and data source

- **Motivation and references.** [Athey, S., Imbens, G. W. and Wager, S. (2018). Approximate residual balancing: Debiased inference of average treatment effects in high dimensions. Journal of the Royal Statistical Society: Series B (Statistical Methodology), 80(4), 597-623. DOI: 10.1111/rssb.12268.](https://doi.org/10.1111/rssb.12268). Inherited locator: Section 5.2, unnumbered paragraph beginning 'To test the robustness of all the methods considered, we also ran a misspecified simulation'; printed p. 618, electronic-reprint PDF p. 22/27. Table 5 on printed p. 619, PDF p. 23/27 gives n={400,1000}, p={100,200,400,800,1600}; the paragraph itself has no numbered equation. Figure 2(b) on printed p. 616 illustrates the setting. ATE target and population truth are derived from the source outcome equation rather than reported numerically by the authors. Author R package balanceHD is cited in the article, but no code commit was run or claimed. Publisher-listed Supporting Information is described as proofs; its PDF was not accessible during this task. The selected configuration is retained from the archived implementation; deviations are described below.
- **Population and sampling.** individual; Individuals are iid under the implementation. Within an individual, X_j coordinates are independent standard Gaussian. The treatment W depends on X1 through theta(X1); the outcome depends on X1-X10 and the treatment-modified term theta(X1)(2W-1)/2. Outcome errors are drawn independently by implementation assumption; no clustering, repeated measures or interference. Scenario settings are preserved below. A proposed n=128 smoke check is distinct from the cited paper sample sizes and estimator experiments.
The five mechanism descriptions were also checked against [the authors’ preprint, Section 5.2](https://arxiv.org/html/1604.07125v4#S5.SS2). The archived journal-based configuration remains authoritative for the retained dimension and coefficient norms.

- **Source adaptations.** Select one source-listed Table 5 setting, n=400 and p=1600, because the collection checker requires a fixed observed-column schema across all configurations; the paper also reports n=1000 and p=100, 200, 400 and 800, which are documented but not separately implemented as scenarios in this contribution. Make the population ATE target explicit by defining potential outcomes from the source's observed-outcome equation and holding X and epsilon fixed across interventions. The paper highlights that ATT exceeds overall ATE but does not provide an analytic numerical ATE value in this paragraph. Compute E[theta(X1)] using Gauss-Hermite quadrature and independently verify with composite Simpson integration; this derives truth from the source DGP rather than copying a reported estimate. The source specifies epsilon ~ Normal(0,1) but does not spell out every cross-independence relation in the misspecified-setting paragraph. The executable implementation draws epsilon independently of X and W and iid across individuals; this additional convention remains pending scientific confirmation. Use a local NumPy RNG and vectorized sampling; this reproduces the specified distributions, not the original authors' random-number sequence.

## DAG and identification

- **Variables and causal structure.** X groups the observed baseline coordinates. Independent disturbances with one child are omitted from the diagram. Equations retain source notation. Source treatment W, where present, corresponds to A in the graph.
- **DAG edges.** `X -> A, X -> Y, A -> Y`
- **Assumptions.** Consistency: the observed Y equals the potential outcome corresponding to observed W. The potential-outcome interpretation keeps the same X and the same outcome disturbance epsilon under W=0 and W=1. For this implementation, epsilon is sampled independently of X and W and across individuals; the source paragraph states its Normal(0,1) marginal but does not enumerate every cross-independence relation, so this implementation assumption awaits scientific confirmation. Treatment is generated conditionally on X through the source probability 1-exp(-theta(X1)); this is strictly between 0 and 1 in exact arithmetic for finite X1, although numerical probabilities can round to boundary values at extreme inputs. Individuals are iid in the implementation; covariate coordinates are mutually independent as specified by X~Normal_p(0,I_p). There is no interference.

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
&p=1600,\quad X_i\sim N_p(0,I_p),\quad\theta_i=\log(1+\exp(-2-2X_{i1}))/0.915.\\
&A_i\mid X_i\sim\mathrm{Bernoulli}(1-\exp(-\theta_i)),\quad\epsilon_i\sim N(0,1).\\
&Y_i=\sum_{j=1}^{10}X_{ij}+\theta_i(A_i-1/2)+\epsilon_i.
\end{aligned}
```

The following inherited equations and conditions are retained explicitly, including prose that is not represented by a display-math block:

- Covariates: X_i ~ Normal_p(0,I_p), p=1600 in the selected Table 5 setting; all coordinates are independent standard normal.
- Latent treatment intensity: theta_i = log(1 + exp(-2 - 2 X_i1)) / 0.915; implement with stable softplus logaddexp. theta_i is latent and is not returned as an observed column.
- Treatment assignment: W_i | X_i ~ Bernoulli(1 - exp(-theta_i)); equivalently P(W_i=1|X_i)= -expm1(-theta_i) for stable numeric evaluation. This is the source's misspecified-setting mechanism, not an assumed logistic regression.
- Observed outcome: Y_i = sum_{j=1}^{10} X_ij + theta_i (2 W_i - 1)/2 + epsilon_i; epsilon_i ~ Normal(0,1). Cross-independence of epsilon is an implementation assumption pending review.
- Potential outcomes / ATE: Y_i(w)=sum_{j=1}^{10} X_ij + theta_i(2w-1)/2 + epsilon_i, w in {0,1}; Y_i(1)-Y_i(0)=theta_i; ATE=E[theta(X1)]≈0.389416787118157.

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $i,j,n,p$ | Individual and coordinate indices; sample size and dimension | i=1,...,n; j=1,...,1600; p=1600. Source n=400, proposed public check n=128. |
| $X_i,X_{ij},I_p$ | Observed baseline vector, coordinate and identity covariance | Independent rows from N(0,I_p); independent standard-normal coordinates. Columns X1,...,X1600. |
| $\theta_i$ | Deterministic treatment intensity and effect | log(1+exp(-2-2 X_i1))/0.915; internal, not supplied as an observed column. |
| $A_i,W_i,w$ | Treatment aliases and intervention | A_i=W_i; w in {0,1}; Bernoulli probability 1-exp(-theta_i). |
| $\epsilon_i$ | Outcome disturbance | Independent N(0,1) across rows and independent of covariates and assignment randomness, an inherited implementation convention. |
| $Y_i,Y_i(w)$ | Observed and potential outcome | Y_i(w)=sum from j=1 to 10 of X_ij + theta_i(w-1/2)+epsilon_i; Y_i=Y_i(W_i). |
| $\mu_0(X),\mu_1(X)$ | Conditional arm means | sum from j=1 to 10 of X_j minus/plus log(1+exp(-2-2X_1))/(2*0.915), respectively. |
| $\exp,\log$ | Mathematical functions | Natural exponential and logarithm. |

Scenario dictionaries (inherited public settings, not newly chosen parameters):

Only `n400_p1600` is implemented. The two arrays bearing the `source_table5` prefix document the paper's wider sample-size and dimension grids. The submitted generator fixes the covariate dimension at 1,600 and takes the number of rows from the calling interface.

- `n400_p1600`: {"source_n": 400, "p": 1600, "theta_intercept": -2.0, "theta_x1_coefficient": -2.0, "theta_scale_denominator": 0.915, "outcome_first_p": 10, "outcome_effect_half_scale": 0.5, "outcome_noise_sd": 1.0, "source_table5_n_grid": [400, 1000], "source_table5_p_grid": [100, 200, 400, 800, 1600], "source_replications": 400, "selected_from_source_grid": true}. Truth: 0.38941678711815697. One-dimensional standard-normal expectation evaluated using 64- and 128-node Gauss-Hermite quadrature. A separately implemented composite Simpson integral over the standard-normal density on [-10,10] is used in verify.py. The reported error is a quadrature convergence diagnostic, not a formal uniform error bound.

## Data-generating process and estimand

- **Estimand.** ATE: $E[Y(1)-Y(0)]$, the average intervention contrast over the full specified population, on the original outcome scale. Population average treatment effect E[Y(1)-Y(0)] in the synthetic superpopulation defined by Section 5.2's misspecified setting, comparing intervention W=1 with W=0 while holding the same pre-treatment X and outcome error fixed. The individual effect is theta(X1), so ATE=E[theta(X1)]. This is not ATT=E[theta(X1)|W=1].
- **Truth check.** Use the scenario-specific derivations and numerical reference values above. References are inherited public teaching values, not claims of completed benchmark estimation. Distinguish exact constant contrasts from quadrature approximations and verify convergence for the latter.

## Benchmark comparison

- **Output and comparator.** Return a scalar population ATE. Use the same observed table for all methods. Assign row i (starting at zero) to fold i modulo 5; fit nuisances on the other four folds and predict only held-out rows. Standardize covariates using training-fold means and standard deviations; leave zero-variance columns at zero. Fit ridge logistic propensity regression (unpenalized intercept, penalty (1/2) times the squared coefficient norm added to the mean negative log likelihood) and clip fitted probabilities to [0.01,0.99]. Fit separate ridge least-squares outcome regressions by treatment arm (unpenalized intercept; mean squared loss divided by 2 plus squared coefficient norm divided by 2). Compute standardization as the mean predicted arm difference, IPW as the mean of A*Y/e-(1-A)*Y/(1-e), and AIPW as the mean of the predicted arm difference plus A*(Y-mu1)/e-(1-A)*(Y-mu0)/(1-e). The penalty, folds and clipping are explicit editorial comparator choices, not oracle inputs or claims of correctly specified nuisances. In particular, linear nuisance regressions may be misspecified here. Fail a method if a training fold lacks either arm, optimization does not converge, or predictions are nonfinite; do not silently retry. Optional AIPW intervals use the held-out score standard deviation divided by sqrt(n), with normal critical value 1.96; their coverage is an empirical question. No estimator experiment has been executed.
- **Scoring and replication.** Unexecuted editorial proposal: 1000 independent tables per inherited scenario at its source reference n when supplied, otherwise n=500. Report bias, RMSE, valid-interval coverage and length with Monte Carlo uncertainty separately by scenario. Report point metrics over finite estimates with their denominator. Count missing, nonfinite or errored estimates out of all 1000 attempts as failures. Report interval coverage and mean length over valid intervals with their denominator, and separately report all-attempt coverage counting invalid or missing intervals as noncoverage. Do not count invalid intervals as successful outputs.  Do not pool scenarios or equate a generator smoke check with a method benchmark.

## Materials and access

- **Public materials.** [record](../../../../dgp-submissions/registry/drafts/ate-athey-imbens-wager-2018-arb-v5.json); [draft](../../../../dgp-submissions/registry/drafts/ate-athey-imbens-wager-2018-arb-v5.md); [generator](../../../../dgp-submissions/registry/generators/ate-athey-imbens-wager-2018-arb-v5.py); [archive](../../../../dgp-submissions/incoming/ate-athey-imbens-wager-2018-arb-v5.zip). Preserve existing attribution and sharing terms; no new license is asserted.
- **Reproduction and protected materials.** In an isolated Python/NumPy environment without credentials, select each named parameter dictionary from archive config.json, call `generator.generate(config,n=128,seed=1729)` and the archive truth function, and verify observed schema, binary assignment, missingness mask where applicable, finite nonmissing values and the reference derivation. Record software versions. Preserve all declared draw levels and sample-size-dependent parameters. This is a proposed check recipe, not a claim that it was executed in this migration. Future held-out seeds, evaluation tables and truths require separate private review.
