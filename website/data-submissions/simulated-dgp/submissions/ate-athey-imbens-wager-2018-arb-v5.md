# LaLonde-inspired misspecified treatment assignment with heterogeneous treatment effects

## Research question

- **Primary domain.** `ate`
- **Keywords.** High dimensional covariates; Covariate-dependent assignment
- **Question and intended use.** Migrate this documented mechanism as an ATE evaluation candidate, retaining every scenario within its mechanism family. Scientific acceptance remains pending.
- **Behavior under test.** Recover the population intervention contrast under the covariate, assignment and outcome structure below. Source versions with distinct mechanisms are retained separately.

## Study design and data source

- **Motivation and references.** [Athey, S., Imbens, G. W. and Wager, S. (2018). Approximate residual balancing: Debiased inference of average treatment effects in high dimensions. Journal of the Royal Statistical Society: Series B (Statistical Methodology), 80(4), 597-623. DOI: 10.1111/rssb.12268.](https://doi.org/10.1111/rssb.12268). Inherited locator: Section 5.2, unnumbered paragraph beginning 'To test the robustness of all the methods considered, we also ran a misspecified simulation'; printed p. 618, electronic-reprint PDF p. 22/27. Table 5 on printed p. 619, PDF p. 23/27 gives $`n\in\{400,1000\}`$, $`p\in\{100,200,400,800,1600\}`$; the paragraph itself has no numbered equation. Figure 2(b) on printed p. 616 illustrates the setting. ATE target and population truth are derived from the source outcome equation rather than reported numerically by the authors. Author R package balanceHD is cited in the article, but no code commit was run or claimed. Publisher-listed Supporting Information is described as proofs; its PDF was not accessible during this task. The selected configuration is retained from the archived implementation; deviations are described below.
- **Population and sampling.** individual; Individuals are iid under the implementation. Within an individual, X_j coordinates are independent standard Gaussian. The treatment W depends on X1 through $`\theta(X_1)`$; the outcome depends on the first ten covariates and the treatment-modified term $`\theta(X_1)(2W-1)/2`$. Outcome errors are drawn independently by implementation assumption; no clustering, repeated measures or interference. Scenario settings are preserved below. A proposed $`n=128`$ smoke check is distinct from the cited paper sample sizes and estimator experiments.
The five mechanism descriptions were also checked against [the authors’ preprint, Section 5.2](https://arxiv.org/html/1604.07125v4#S5.SS2). The archived journal-based configuration remains authoritative for the retained dimension and coefficient norms.

- **Source adaptations.** Select one source-listed Table 5 setting, $`n=400`$ and $`p=1600`$, because the collection checker requires a fixed observed-column schema across all configurations; the paper also reports $`n=1000`$ and $`p\in\{100,200,400,800\}`$, which are documented but not separately implemented as scenarios in this contribution. Make the population ATE target explicit by defining potential outcomes from the source's observed-outcome equation and holding X and epsilon fixed across interventions. The paper highlights that ATT exceeds overall ATE but does not provide an analytic numerical ATE value in this paragraph. Compute $`\mathbb{E}[\theta(X_1)]`$ using Gauss-Hermite quadrature and independently verify with composite Simpson integration; this derives truth from the source DGP rather than copying a reported estimate. The source specifies $`\epsilon\sim N(0,1)`$ but does not spell out every cross-independence relation in the misspecified-setting paragraph. The executable implementation draws epsilon independently of X and W and iid across individuals; this additional convention remains pending scientific confirmation. Use a local NumPy RNG and vectorized sampling; this reproduces the specified distributions, not the original authors' random-number sequence.

## DAG and identification

- **Variables and causal structure.** X groups the observed baseline coordinates. Independent disturbances with one child are omitted from the diagram. Equations retain source notation. Source treatment W, where present, corresponds to A in the graph.
- **DAG edges.** `X -> A, X -> Y, A -> Y`
- **Assumptions.** Consistency: the observed Y equals the potential outcome corresponding to observed W. The potential-outcome interpretation keeps the same X and the same outcome disturbance epsilon under $`W=0`$ and $`W=1`$. For this implementation, epsilon is sampled independently of X and W and across individuals; the source paragraph states its $`N(0,1)`$ marginal but does not enumerate every cross-independence relation, so this implementation assumption awaits scientific confirmation. Treatment is generated conditionally on X through the source probability $`1-\exp(-\theta(X_1))`$; this is strictly between 0 and 1 in exact arithmetic for finite X1, although numerical probabilities can round to boundary values at extreme inputs. Individuals are iid in the implementation; covariate coordinates are mutually independent as specified by $`X\sim N_p(0,I_p)`$. There is no interference.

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

The generator evaluates the softplus with `logaddexp` and the Bernoulli probability as `-expm1(-theta_i)` for numerical stability. The treatment intensity is latent. The outcome error independence convention is described above.

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`i,j,n,p`$ | Individual and coordinate indices; sample size and dimension | $i=1,\ldots,n$, $j=1,\ldots,1600$ and $p=1600$. Source $n=400$, proposed public check $n=128$. |
| $`X_i,X_{ij},I_p`$ | Observed baseline vector, coordinate and identity covariance | Independent rows from $N_p(0,I_p)$, with independent standard-normal coordinates. Columns X1 through X1600. |
| $`\theta_i`$ | Deterministic treatment intensity and effect | $\log(1+\exp(-2-2X_{i1}))/0.915$. This intensity is internal. |
| $`A_i,W_i,w`$ | Treatment aliases and intervention | $A_i=W_i$ and $`w\in\{0,1\}`$. The Bernoulli probability is $1-\exp(-\theta_i)$. |
| $`\epsilon_i`$ | Outcome disturbance | Independent $N(0,1)$ across rows and independent of covariates and assignment randomness, an inherited implementation convention. |
| $`Y_i,Y_i(w)`$ | Observed and potential outcome | $Y_i(w)=\sum_{j=1}^{10}X_{ij}+\theta_i(w-1/2)+\epsilon_i$ and $Y_i=Y_i(W_i)$. |
| $`\mu_0(X),\mu_1(X)`$ | Conditional arm means | $\sum_{j=1}^{10}X_j-\theta(X_1)/2$ and $\sum_{j=1}^{10}X_j+\theta(X_1)/2$, respectively. |
| $\exp,\log$ | Mathematical functions | Natural exponential and logarithm. |

### Scenario settings

Only `n400_p1600` is implemented. The two arrays bearing the `source_table5` prefix document the paper's wider sample-size and dimension grids. The submitted generator fixes the covariate dimension at 1,600 and takes the number of rows from the calling interface.

Scenario `n400_p1600`.

```json
{
  "source_n": 400,
  "p": 1600,
  "theta_intercept": -2.0,
  "theta_x1_coefficient": -2.0,
  "theta_scale_denominator": 0.915,
  "outcome_first_p": 10,
  "outcome_effect_half_scale": 0.5,
  "outcome_noise_sd": 1.0,
  "source_table5_n_grid": [
    400,
    1000
  ],
  "source_table5_p_grid": [
    100,
    200,
    400,
    800,
    1600
  ],
  "source_replications": 400,
  "selected_from_source_grid": true
}
```

## Data-generating process and estimand

- **Estimand.** ATE: $E[Y(1)-Y(0)]$, the average intervention contrast over the full specified population, on the original outcome scale. Population average treatment effect $`\mathbb{E}[Y(1)-Y(0)]`$ in the synthetic superpopulation defined by Section 5.2's misspecified setting, comparing intervention $`W=1`$ with $`W=0`$ while holding the same pre-treatment X and outcome error fixed. The individual effect is $`\theta(X_1)`$, so $`\mathrm{ATE}=\mathbb{E}[\theta(X_1)]`$. This is not $`\mathrm{ATT}=\mathbb{E}[\theta(X_1)\mid W=1]`$.
- **Truth check.** For binary interventions $w$, $Y_i(w)=\sum_{j=1}^{10}X_{ij}+\theta_i(w-1/2)+\epsilon_i$. The unit effect is $\theta_i$, and the population ATE is $\mathbb{E}[\theta_i]\approx0.38941678711815697$. Compute this standard-normal expectation with 64- and 128-node Gauss–Hermite quadrature. Independently check it by composite Simpson integration over $[-10,10]$ in `verify.py`. The reported numerical error measures agreement under quadrature refinement.

## Benchmark comparison

- **Output and comparator.** Return a scalar population ATE. Use the same observed table for all methods. Assign row i (starting at zero) to fold i modulo 5; fit nuisances on the other four folds and predict only held-out rows. Standardize covariates using training-fold means and standard deviations; leave zero-variance columns at zero. Fit ridge logistic propensity regression (unpenalized intercept, penalty (1/2) times the squared coefficient norm added to the mean negative log likelihood) and clip fitted probabilities to $`[0.01,0.99]`$. Fit separate ridge least-squares outcome regressions by treatment arm (unpenalized intercept; mean squared loss divided by 2 plus squared coefficient norm divided by 2). Compute standardization as the mean predicted arm difference, IPW as the mean of $`\frac{AY}{e}-\frac{(1-A)Y}{1-e}`$, and AIPW as the mean of the predicted arm difference plus $`\frac{A(Y-\mu_1)}{e}-\frac{(1-A)(Y-\mu_0)}{1-e}`$. The penalty, folds and clipping are explicit editorial comparator choices, not oracle inputs or claims of correctly specified nuisances. In particular, linear nuisance regressions may be misspecified here. Fail a method if a training fold lacks either arm, optimization does not converge, or predictions are nonfinite; do not silently retry. Optional AIPW intervals use the held-out score standard deviation divided by $`\sqrt n`$, with normal critical value 1.96; their coverage is an empirical question. No estimator experiment has been executed.
- **Scoring and replication.** Unexecuted editorial proposal: 1000 independent tables per inherited scenario at its source reference n when supplied, otherwise $`n=500`$. Report bias, RMSE, valid-interval coverage and length with Monte Carlo uncertainty separately by scenario. Report point metrics over finite estimates with their denominator. Count missing, nonfinite or errored estimates out of all 1000 attempts as failures. Report interval coverage and mean length over valid intervals with their denominator, and separately report all-attempt coverage counting invalid or missing intervals as noncoverage. Do not count invalid intervals as successful outputs.  Do not pool scenarios or equate a generator smoke check with a method benchmark.

## Materials and access

- **Public materials.** [record](../../../../dgp-submissions/registry/drafts/ate-athey-imbens-wager-2018-arb-v5.json); [draft](../../../../dgp-submissions/registry/drafts/ate-athey-imbens-wager-2018-arb-v5.md); [generator](../../../../dgp-submissions/registry/generators/ate-athey-imbens-wager-2018-arb-v5.py); [archive](../../../../dgp-submissions/incoming/ate-athey-imbens-wager-2018-arb-v5.zip). Preserve existing attribution and sharing terms; no new license is asserted.
- **Reproduction and protected materials.** In an isolated Python/NumPy environment without credentials, select each named parameter dictionary from archive config.json, call `generator.generate(config,n=128,seed=1729)` and the archive truth function, and verify observed schema, binary assignment, missingness mask where applicable, finite nonmissing values and the reference derivation. Record software versions. Preserve all declared draw levels and sample-size-dependent parameters. This is a proposed check recipe, not a claim that it was executed in this migration. Future held-out seeds, evaluation tables and truths require separate private review.
