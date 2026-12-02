# Outcome mean in the continuous Kang–Schafer design

## Research question

- **Primary domain.** `missing_data`
- **Keywords.** Missing at random; Double robustness; Gaussian predictors
- **Question and intended use.** Use this simulation to compare full-data mean estimators when only a subset of outcomes is observed.
- **Behavior under test.** The same four Gaussian variables govern the outcome and observation, with different coefficients in the two models.

## Study design and data source

- **Motivation and references.** Rotnitzky, A., Lei, Q., Sued, M. and Robins, J. M. (2012), [Improved double-robust estimation in missing data and causal inference models](https://pmc.ncbi.nlm.nih.gov/articles/PMC3635709/), Section 5, first continuous-outcome experiment, and Table 1. The study credits Kang and Schafer (2007). The table provides the original Gaussian covariates, which correspond to X in the equations. The transformed predictors used for misspecified working models are outside the input table.
- **Population and sampling.** Rows are independent draws from the full-data population. The source sample sizes are 200 and 1000 and 1,000 repetitions per size.

## DAG and identification

- **Variables and causal structure.** `X` denotes the fully observed covariates. `Y` is the full response. The recorded field `Y_observed` is a deterministic function of the full response and the observation indicator.
- **DAG edges.** `X -> Y, X -> R, Y -> Y_obs, R -> Y_obs`
- **Assumptions.** The outcome and observation indicator are independent given `X`. The response probability is positive at each finite covariate value, with infimum zero on the Gaussian support. Average the respondents' conditional mean over the full distribution of `X` to identify the target.

```mermaid
flowchart LR
  X["X (covariates)"]
  Y["Y (full outcome)"]
  R["R (observation indicator)"]
  Y_obs["Y_obs (recorded response)"]
  X --> Y
  X --> R
  Y --> Y_obs
  R --> Y_obs
```

## Variables and data-generating process

- **Variables and observed input.** Supply one row per individual with L1 through L4, `A` and `Y_observed`. Use `A` to mask zero placeholders on unobserved rows.
- **Draw order and scenarios.** For each row, draw four independent Gaussian predictors and the outcome error. Use the original predictor vector for both the linear outcome mean and the observation logit, and apply the response mask. Use this same law and estimate the same full-data outcome mean at each benchmark size of 200 or 1,000 rows.

### Structural equations

- **Structural parents.** `X -> Y, X -> R, Y -> Y_obs, R -> Y_obs`

```math
\begin{aligned}
X=(X_1,\ldots,X_4),\quad X_j\overset{\mathrm{iid}}{\sim}\mathcal N(0,1)\\
m(x)=210+27.4x_1+13.7(x_2+x_3+x_4)\\
Y=m(X)+\epsilon,\quad \epsilon\sim\mathcal N(0,1)\\
p(x)=\{1+\exp[-(-x_1+0.5x_2-0.25x_3-0.1x_4)]\}^{-1}\\
R\mid X\sim\mathrm{Bernoulli}(p(X)),\quad Y_{\mathrm{obs}}=RY.
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`X,X_j,j`$, $`x`$ | Fully observed covariates and its value | Indices $`j=1,\ldots,4`$. The intercept is 210 and slopes are 27.4, 13.7, 13.7 and 13.7. |
| $`m,p`$ | Outcome mean and observation probability | The two functions are given in the equations. |
| $`\epsilon`$ | Outcome disturbance | Standard normal, independent of the covariates and the observation draw. |
| $`Y,Y_{\mathrm{obs}}`$ | Full and recorded responses | Continuous response in outcome units. The recorded outcome is zero when unobserved. |
| $`R`$ | Observation indicator | The observation column is `A`. It is 1 for respondents. |

## Data-generating process and estimand

- **Estimand.** Full-data population outcome mean. $`\theta=\mathbb E[Y]`$ averaged over all individuals before masking, in outcome units.
- **Truth check.** Centered Gaussian moments gives the population reference.

```math
\theta=210+27.4\mathbb E[X_1]+13.7\sum_{j=2}^{4}\mathbb E[X_j]=210.
```

## Benchmark comparison

- **Output and comparator.** Compare the respondent mean with regression imputation using linear least squares on the four Gaussian covariates. Fit the regression on respondents. Average their observed outcomes together with predicted outcomes for nonrespondents, using the full row count.
- **Scoring and replication.** Use the same tables for both methods across 1,000 proposed attempts per size (200 and 1000). Report bias and RMSE among finite estimates and the failure fraction across all attempts. For methods returning 95% intervals, also report coverage and mean length among valid intervals and the fraction of missing or invalid intervals.

## Materials and access

- **Public materials.** The [generator](../../../../dgp-submissions/registry/generators/mdi-rotnitzky-lei-sued-robins-2012-continuous-first-v1.py) and [simulation package](../../../../dgp-submissions/incoming/mdi-rotnitzky-lei-sued-robins-2012-continuous-first-v1.zip) are available in this repository.
- **Reproduction and protected materials.** Load `scenarios[0].parameters` from the [configuration](../../../../dgp-submissions/registry/drafts/mdi-rotnitzky-lei-sued-robins-2012-continuous-first-v1.json). Call `generate(config, n=200, seed=123)` twice and compare all columns. Check the observation mask, then verify the population mean from the equations.
