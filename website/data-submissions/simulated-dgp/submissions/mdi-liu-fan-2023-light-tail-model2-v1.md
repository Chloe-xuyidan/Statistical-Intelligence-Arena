# Outcome mean with a beta-distributed observation probability

## Research question

- **Primary domain.** `missing_data`
- **Keywords.** Missing at random; Weak overlap; Skewed outcome
- **Question and intended use.** Use this simulation to compare full-data mean estimators when only a subset of outcomes is observed.
- **Behavior under test.** The largest inverse weights occur at small observation probabilities, where the conditional outcome mean is highest. The disturbance is skewed.

## Study design and data source

- **Motivation and references.** Liu, Y. and Fan, Y. (2023), [Biased-sample empirical likelihood weighting for missing data problems: an alternative to inverse probability weighting](https://doi.org/10.1093/jrsssb/qkac006), Section 3, Example 1, Model 2, and Table 1. The propensity score is drawn directly and is the fully observed predictor.
- **Population and sampling.** Rows are independent draws from the full-data population. The source sample sizes are 2000 and 5,000 repetitions per size.

## DAG and identification

- **Variables and causal structure.** `P` denotes the fully observed response score. `Y` is the full response. The recorded field `Y_observed` is a deterministic function of the full response and the observation indicator.
- **DAG edges.** `P -> Y, P -> D, Y -> Y_obs, D -> Y_obs`
- **Assumptions.** The outcome and observation indicator are independent given `P`. The score lies in $`(0,1)`$ almost surely and has no positive lower bound. Average the respondents' conditional mean over the full distribution of `P` to identify the target.

```mermaid
flowchart LR
  P["P (response score)"]
  Y["Y (full outcome)"]
  D["D (observation indicator)"]
  Y_obs["Y_obs (recorded response)"]
  P --> Y
  P --> D
  Y --> Y_obs
  D --> Y_obs
```

## Variables and data-generating process

- **Variables and observed input.** Supply one row per individual with P, `D` and `Y_observed`. Use `D` to mask zero placeholders on unobserved rows.
- **Draw order and scenarios.** Draw the response score, generate the outcome, draw the observation indicator using a separate random draw, and apply the mask. The coefficients stay fixed as the sample size changes.

### Structural equations

- **Structural parents.** `P -> Y, P -> D, Y -> Y_obs, D -> Y_obs`

```math
\begin{aligned}
V\sim\mathrm{Uniform}(0,1),\quad \gamma=2.5,\quad P=V^{1/(\gamma-1)}\\
m(P)=1-P,\quad \epsilon\sim\chi^2_4,\quad Y=m(P)+(\epsilon-4)/\sqrt{8}\\
p(P)=P\\
D\mid P\sim\mathrm{Bernoulli}(p(P)),\quad Y_{\mathrm{obs}}=DY.
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`P`$ | Fully observed response score and its value | The beta shape is 1.5 and the chi-square law has four degrees of freedom. The standardized noise enters at scale one. |
| $`m,p`$ | Outcome mean and observation probability | The two functions are given in the equations. |
| $`\epsilon`$ | Outcome disturbance | Chi-square with four degrees of freedom, independent of the response score and the observation draw. |
| $`Y,Y_{\mathrm{obs}}`$ | Full and recorded responses | Continuous response in outcome units. The recorded outcome is zero when unobserved. |
| $`D`$ | Observation indicator | The observation column is `D`. It is 1 for respondents. |
| $`V,\gamma`$ | Independent uniform draw and shape parameter | $`V\sim\mathrm{Uniform}(0,1)`$ and $`\gamma=2.5`$. |

## Data-generating process and estimand

- **Estimand.** Full-data population outcome mean. $`\theta=\mathbb E[Y]`$ averaged over all individuals before masking, in outcome units.
- **Truth check.** Beta mean and centered chi-square noise gives the population reference.

```math
\theta=1-\mathbb E[P]=1-(\gamma-1)/\gamma=0.4.
```

## Benchmark comparison

- **Output and comparator.** Compare the respondent mean with regression imputation using linear least squares on the observed response probability. Fit the regression on respondents. Average their observed outcomes together with predicted outcomes for nonrespondents, using the full row count.
- **Scoring and replication.** Use the same tables for both methods across 5,000 proposed attempts per size (2000). Report bias and RMSE among finite estimates and the failure fraction across all attempts. For methods returning 95% intervals, also report coverage and mean length among valid intervals and the fraction of missing or invalid intervals.

## Materials and access

- **Public materials.** The [generator](../../../../dgp-submissions/registry/generators/mdi-liu-fan-2023-light-tail-model2-v1.py) and [simulation package](../../../../dgp-submissions/incoming/mdi-liu-fan-2023-light-tail-model2-v1.zip) are available in this repository.
- **Reproduction and protected materials.** Load `scenarios[0].parameters` from the [configuration](../../../../dgp-submissions/registry/drafts/mdi-liu-fan-2023-light-tail-model2-v1.json). Call `generate(config, n=2000, seed=123)` twice and compare all columns. Check the observation mask, then verify the population mean from the equations.
