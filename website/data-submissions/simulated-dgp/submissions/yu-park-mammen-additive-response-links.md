# Binary and count regression with a shared additive predictor

## Research question

- **Primary domain.** nonparametric_regression
- **Keywords.** Additivity; Nonlinearity; Non-Gaussian responses
- **Question and intended use.** How does recovery of a nonlinear predictor translate to probability and count units?
- **Behavior under test.** The same latent predictor enters different inverse links, changing the strength of the signal and the conditional variance.

## Study design and data source

- **Motivation and references.** Section 5 specifies a sine in the generating predictor and later shows a cosine in a normalized component. This design follows the explicit generating equation, using independent design $`j=1`$ and a new center-of-quadrant query. [Smooth backfitting in generalized additive models](https://arxiv.org/pdf/0803.1922v1)
- **Population and sampling.** Sample independent individuals. The proposed comparison uses 100 and 500 rows per table.

## DAG and identification

- **Variables and causal structure.** Both coordinates enter an additive predictor. The response family determines the link from that predictor to the conditional mean.
- **DAG edges.** `X1 -> Y, X2 -> Y`
- **Assumptions.** Both covariates have strictly positive density near the query. The specified conditional distribution identifies its response-scale mean.

```mermaid
flowchart LR
  X1["X1 (first coordinate)"]
  Y["Y (response)"]
  X2["X2 (second coordinate)"]
  X1 --> Y
  X2 --> Y
```

## Variables and data-generating process

- **Variables and observed input.** Observed columns are `X1`, `X2` (covariates) and `Y` (binary or nonnegative integer response). Supply the query coordinates separately to every estimator. Methods receive the observed table and query. Use the generating functions and reference values to score their estimates.
- **Draw order and scenarios.** Independently sample each coordinate from a standard normal conditioned on $`[-1,1]`$. For each table choose one response family, then draw each outcome independently given its coordinates.

### Structural equations

- **Structural parents.** `X1 -> Y, X2 -> Y`

```math
\begin{aligned}
\eta(x)&=\sin(\pi x_1)+0.5[x_2+\sin(\pi x_2)],\\
Y_i\mid X_i=x&\sim\mathrm{Bernoulli}\!\left((1+e^{-\eta(x)})^{-1}\right)
\quad\mathrm{or}\quad \mathrm{Poisson}\!\left(e^{\eta(x)}\right).
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`X_i,x`$ | Two-dimensional row design and possible value | Independent truncated standard-normal coordinates with common bounds $`[-1,1]`$. |
| $`\eta,Y_i`$ | Additive predictor and response | Coefficients 1 and 0.5, frequency π and the table-specific response family above. |

## Data-generating process and estimand

- **Estimand.** Pointwise conditional mean. $`E[Y\mid X=(0.5,0.5)]`$ as a probability or expected count.
- **Truth check.** The shared additive predictor is 1.75 at the query. The scenario determines the response law and the scale of the target.

| Scenario | Conditional response law | Mean at the query |
| --- | --- | ---: |
| Binary event | $`\mathrm{Bernoulli}\{1/(1+e^{-\eta(x)})\}`$ | 0.8519528020 |
| Count | $`\mathrm{Poisson}\{e^{\eta(x)}\}`$ | 5.7546026760 |

## Benchmark comparison

- **Output and comparator.** Return one finite point estimate on the response scale at each query. Use the mean outcome of the nearest $`k=\lceil\sqrt n\rceil`$ rows in Euclidean distance on the observed predictor coordinates. Break distance ties by input order.
- **Scoring and replication.** Attempt 200 tables for each distinct sampling law at each specified size. Use the same tables across methods and across queries within a law. For this proposed run use replicate indices 1 through 200 as seeds. Report signed bias and RMSE for each query over finite estimates, with the number of valid estimates and failures out of 200. Count exceptions, missing predictions and nonfinite estimates as failures. Within each response family, report the unweighted mean of cell RMSEs and the overall failure fraction separately. A cell with zero successes has undefined RMSE and makes the aggregate RMSE undefined. Report probability and count errors separately because their units differ.

## Materials and access

- **Public materials.** The source references above describe the simulation design. Reviewers with repository access can obtain the implementation and settings from the following archives. [yuparkmammen-2008-binarygam](../../../../dgp-submissions/incoming/nri-yuparkmammen-2008-binarygam-v1.zip)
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
