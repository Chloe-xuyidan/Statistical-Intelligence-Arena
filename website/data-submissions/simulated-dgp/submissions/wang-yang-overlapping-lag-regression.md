# Additive regression on 30 overlapping lagged covariates

## Research question

- **Primary domain.** nonparametric_regression
- **Keywords.** Serial dependence; Heteroscedasticity; Additivity
- **Question and intended use.** How well can a smoother estimate the sum of 30 nonlinear contributions from overlapping windows?
- **Behavior under test.** Adjacent rows share 29 covariates and the innovation variance varies with the average absolute lag.

## Study design and data source

- **Motivation and references.** Example 6.2 supplies the sine components and heteroscedastic multiplier. The lag subscripts admit a shared-stream implementation, which this design specifies explicitly. Both queries and the full-mean evaluation are benchmark choices. [Spline-backfitted kernel smoothing of nonlinear additive autoregression model](https://arxiv.org/pdf/math/0612677v5)
- **Population and sampling.** One ordered table consists of consecutive windows from a single stream. Separate tables use independent streams. The proposed comparison uses 500 rows per table.

## DAG and identification

- **Variables and causal structure.** A shared covariate stream Z supplies overlapping windows X. Each window determines the conditional mean and the signed noise multiplier for its response.
- **DAG edges.** `Z -> X, X -> Y`
- **Assumptions.** Innovations are independent of the covariate stream. Windows at least 30 time steps apart are independent.

```mermaid
flowchart LR
  Z["Z (covariate stream)"]
  X["X (lag window)"]
  Y["Y (response)"]
  Z --> X
  X --> Y
```

## Variables and data-generating process

- **Variables and observed input.** The stream Z supplies the observed lag vector X, stored as `X1` through `X30` from newest to oldest. `Y` is the current response. Supply the query coordinates separately to every estimator. Methods receive the observed table and query. Use the generating functions and reference values to score their estimates.
- **Draw order and scenarios.** Generate $`n+29`$ iid standard normal draws conditioned to lie in $`[-2.5,2.5]`$ by rejection sampling. Form consecutive windows in lag order and generate independent standard-normal response innovations. The zero vector and the first-coordinate query are two evaluations of this same time-series law.

### Structural equations

- **Structural parents.** `Z -> X, X -> Y`

```math
\begin{aligned}
X_{tj}&=Z_{t-j},\quad j=1,\ldots,30, & L(x)&=\frac1{30}\sum_{j=1}^{30}|x_j|,\\
m(x)&=\sum_{j=1}^{30}\sin(\pi x_j/2.5), & a(x)&=0.1\frac{\sqrt{30}}{2}\frac{5-e^{L(x)}}{5+e^{L(x)}},\\
Y_t&=m(X_t)+a(X_t)\epsilon_t, & \epsilon_t&\sim N(0,1).
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`t,j,Z,X`$ | Time, lag and underlying stream | Use indices 30 through $`n+29`$ for t and start the stream index at zero. Each row records 30 lags. |
| $`L,m,a`$ | Average absolute lag, mean and signed noise multiplier | Use the formulas above, including division by 2 outside the square root. The conditional variance is $`a(x)^2`$ even when the multiplier is negative. |
| $`Y_t,\epsilon_t`$ | Response and innovation | A fresh Gaussian innovation per window. |

## Data-generating process and estimand

- **Estimand.** Pointwise conditional mean. $`E[Y_t\mid X_t=x]`$ in response units at the zero vector and at (1.25,0,…,0).
- **Truth check.** All components vanish at the origin. Moving the first coordinate to 1.25 adds $`\sin(\pi/2)`$, so the two means are 0 and 1.

## Benchmark comparison

- **Output and comparator.** Return one finite point estimate on the response scale at each query. Use additive least squares with an intercept and the first three polynomial powers of each observed coordinate. Use the minimum-norm solution if columns are dependent. Keep the table in chronological order.
- **Scoring and replication.** Attempt 200 tables for each distinct sampling law at each specified size. Use the same tables across methods and across queries within a law. For this proposed run use replicate indices 1 through 200 as seeds. Report signed bias and RMSE for each query over finite estimates, with the number of valid estimates and failures out of 200. Count exceptions, missing predictions and nonfinite estimates as failures. Report the unweighted mean of cell RMSEs and the overall failure fraction separately. A cell with zero successes has undefined RMSE and makes the aggregate RMSE undefined.

## Materials and access

- **Public materials.** The source references above describe the simulation design. Reviewers with repository access can obtain the implementation and settings from the following archives. [wangyang-2007-hdadditive](../../../../dgp-submissions/incoming/nri-wangyang-2007-hdadditive-v1.zip)
- **Reproduction and protected materials.** In a fresh directory extract one linked ZIP, use Python 3.12 with its listed dependencies, and run the following from the extracted directory. Repeat with each configuration to check the full grid. The sample seed below is for reproduction.

```python
import json
from generator import generate
from truth import truth
from verify import verify

with open("config.json") as config_file:
    settings = json.load(config_file)
config = settings["scenarios"][settings["default_scenario"]]
columns = generate(config, n=128, seed=1729)
assert all(len(values) == 128 for values in columns.values())
assert verify(config)["passed"]
print(list(columns), truth(config)["value"])
```
