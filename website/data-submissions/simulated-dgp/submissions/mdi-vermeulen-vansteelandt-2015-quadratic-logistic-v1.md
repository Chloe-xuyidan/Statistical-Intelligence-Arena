# Outcome mean with a quadratic response and logistic observation

## Research question

- **Primary domain.** `missing_data`
- **Keywords.** Missing at random; Quadratic outcome; Double robustness
- **Question and intended use.** Use this simulation to compare full-data mean estimators when only a subset of outcomes is observed.
- **Behavior under test.** A linear fit to observed responses misses the quadratic mean. The observation model has a single linear term.

## Study design and data source

- **Motivation and references.** Vermeulen, K. and Vansteelandt, S. (2015), [Bias-reduced doubly robust estimation](https://doi.org/10.1080/01621459.2014.958155), Section 4.1, Scenario 1 with the observation coefficient equal to one. The simulation uses the quadratic regression and the logistic response law with coefficient one.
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

- **Variables and observed input.** Supply one row per individual with X, `R` and `Y_observed`. Use `R` to mask zero placeholders on unobserved rows.
- **Draw order and scenarios.** For each row, draw the Gaussian predictor and independent outcome error. Use the quadratic outcome mean and the logistic response law with coefficient one. Draw the response indicator and apply the mask. Use this same law and estimate the same full-data outcome mean at each benchmark size of 200 or 1,000 rows.

### Structural equations

- **Structural parents.** `X -> Y, X -> R, Y -> Y_obs, R -> Y_obs`

```math
\begin{aligned}
X\sim\mathcal N(0,1),\quad m(x)=x^2\\
Y=m(X)+\epsilon,\quad \epsilon\sim\mathcal N(0,1),\quad p(x)=\{1+\exp(-x)\}^{-1}\\
R\mid X\sim\mathrm{Bernoulli}(p(X)),\quad Y_{\mathrm{obs}}=RY.
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`X`$, $`x`$ | Fully observed covariates and its value | The quadratic coefficient and the observation logit slope both equal 1. |
| $`m,p`$ | Outcome mean and observation probability | The two functions are given in the equations. |
| $`\epsilon`$ | Outcome disturbance | Standard normal, independent of the covariates and the observation draw. |
| $`Y,Y_{\mathrm{obs}}`$ | Full and recorded responses | Continuous response in outcome units. The recorded outcome is zero when unobserved. |
| $`R`$ | Observation indicator | The observation column is `R`. It is 1 for respondents. |

## Data-generating process and estimand

- **Estimand.** Full-data population outcome mean. $`\theta=\mathbb E[Y]`$ averaged over all individuals before masking, in outcome units.
- **Truth check.** Unit variance of the centered Gaussian covariate gives the population reference.

```math
\theta=\mathbb E[X^2]=1.
```

## Benchmark comparison

- **Output and comparator.** Compare the respondent mean with regression imputation using least squares with the covariate and its square. Fit the regression on respondents. Average their observed outcomes together with predicted outcomes for nonrespondents, using the full row count.
- **Scoring and replication.** Use the same tables for both methods across 1,000 proposed attempts per size (200 and 1000). Report bias and RMSE among finite estimates and the failure fraction across all attempts. For methods returning 95% intervals, also report coverage and mean length among valid intervals and the fraction of missing or invalid intervals.

## Materials and access

- **Public materials.** The [generator](../../../../dgp-submissions/registry/generators/mdi-vermeulen-vansteelandt-2015-quadratic-logistic-v1.py) and [simulation package](../../../../dgp-submissions/incoming/mdi-vermeulen-vansteelandt-2015-quadratic-logistic-v1.zip) are available in this repository.
- **Reproduction and protected materials.** Load `scenarios[0].parameters` from the [configuration](../../../../dgp-submissions/registry/drafts/mdi-vermeulen-vansteelandt-2015-quadratic-logistic-v1.json). Call `generate(config, n=200, seed=123)` twice and compare all columns. Check the observation mask, then verify the population mean from the equations.
