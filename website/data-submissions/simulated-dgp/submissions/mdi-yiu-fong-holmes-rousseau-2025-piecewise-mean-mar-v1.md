# Outcome mean with a piecewise response and a jump in observation probability

## Research question

- **Primary domain.** `missing_data`
- **Keywords.** Missing at random; Piecewise outcome; Heteroskedasticity
- **Question and intended use.** Use this simulation to compare full-data mean estimators when only a subset of outcomes is observed.
- **Behavior under test.** Negative covariate values have a lower response probability. The outcome mean changes form at −0.5, 0 and 0.5, and the outcome variance varies over the support.

## Study design and data source

- **Motivation and references.** Yiu, S., Fong, E., Holmes, C. and Rousseau, J. (2025), [Semiparametric posterior corrections](https://doi.org/10.1093/jrsssb/qkaf005), Section 6.2 and Table 2. The regression design is attributed to Kennedy (2023) and Györfi et al. (2002).
- **Population and sampling.** Rows are independent draws from the full-data population. The source sample sizes are 500 and 1000 and 2000.

## DAG and identification

- **Variables and causal structure.** `X` denotes the fully observed covariates. `Y` is the full response. The recorded field `Y_observed` is a deterministic function of the full response and the observation indicator.
- **DAG edges.** `X -> Y, X -> R, Y -> Y_obs, R -> Y_obs`
- **Assumptions.** The outcome and observation indicator are independent given `X`. The response probabilities are 0.1 and 0.9. The generator uses 0.9 at zero, a convention at a point of zero probability. Average the respondents' conditional mean over the full distribution of `X` to identify the target.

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
- **Draw order and scenarios.** For each row, draw the uniform predictor and independent Gaussian outcome error. Select the outcome mean by the predictor interval and scale its noise by the cosine function. Draw the response indicator with probability 0.1 below zero and 0.9 otherwise, then apply the mask. Use this same law and estimate the same full-data outcome mean at each benchmark size of 500, 1,000 or 2,000 rows.

### Structural equations

- **Structural parents.** `X -> Y, X -> R, Y -> Y_obs, R -> Y_obs`

```math
\begin{aligned}
X\sim\mathrm{Uniform}(-1,1),\quad \epsilon\sim\mathcal N(0,1)\\
m(x)=\begin{cases}
(x+2)^2/2, & -1\le x\lt -0.5,\\
x/2+0.875, & -0.5\le x\lt 0,\\
-5(x-0.2)^2+1.075, & 0\le x\lt 0.5,\\
x+0.125, & 0.5\le x\le1,
\end{cases}\\
s(x)=0.2-0.1\cos(2\pi x),\quad Y=m(X)+s(X)\epsilon\\
p(x)=\begin{cases}0.1,&x\lt0,\\0.9,&x\ge0.\end{cases}\\
R\mid X\sim\mathrm{Bernoulli}(p(X)),\quad Y_{\mathrm{obs}}=RY.
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`X`$, $`x`$ | Fully observed covariates and its value | The knots are −0.5, 0 and 0.5. The conditional standard deviation varies from 0.1 to 0.3. |
| $`m,p`$ | Outcome mean and observation probability | The two functions are given in the equations. |
| $`\epsilon`$ | Outcome disturbance | Standard normal, independent of the covariates and the observation draw. |
| $`Y,Y_{\mathrm{obs}}`$ | Full and recorded responses | Continuous response in outcome units. The recorded outcome is zero when unobserved. |
| $`R`$ | Observation indicator | The observation column is `R`. It is 1 for respondents. |
| $`s,\pi`$ | Outcome standard deviation and circle constant | Frequency $`2\pi`$ in the standard deviation. |

## Data-generating process and estimand

- **Estimand.** Full-data population outcome mean. $`\theta=\mathbb E[Y]`$ averaged over all individuals before masking, in outcome units.
- **Truth check.** Integration of the four mean branches gives the population reference.

```math
\theta=\frac12\int_{-1}^1 m(x)\,dx=\frac{27}{32}=0.84375.
```

## Benchmark comparison

- **Output and comparator.** Compare the respondent mean with regression imputation using piecewise quadratic least squares with knots at −0.5, 0 and 0.5. Fit the regression on respondents. Average their observed outcomes together with predicted outcomes for nonrespondents, using the full row count.
- **Scoring and replication.** Use the same tables for both methods across 1,000 proposed attempts per size (500 and 1000 and 2000). Report bias and RMSE among finite estimates and the failure fraction across all attempts. For methods returning 95% intervals, also report coverage and mean length among valid intervals and the fraction of missing or invalid intervals.

## Materials and access

- **Public materials.** The [generator](../../../../dgp-submissions/registry/generators/mdi-yiu-fong-holmes-rousseau-2025-piecewise-mean-mar-v1.py) and [simulation package](../../../../dgp-submissions/incoming/mdi-yiu-fong-holmes-rousseau-2025-piecewise-mean-mar-v1.zip) are available in this repository.
- **Reproduction and protected materials.** Load `scenarios[0].parameters` from the [configuration](../../../../dgp-submissions/registry/drafts/mdi-yiu-fong-holmes-rousseau-2025-piecewise-mean-mar-v1.json). Call `generate(config, n=500, seed=123)` twice and compare all columns. Check the observation mask, then verify the population mean from the equations.
