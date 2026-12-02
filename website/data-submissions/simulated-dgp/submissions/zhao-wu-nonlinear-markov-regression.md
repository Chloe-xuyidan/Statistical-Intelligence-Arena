# One-step mean in a sinusoidal autoregression

## Research question

- **Primary domain.** nonparametric_regression
- **Keywords.** Serial dependence; Nonlinearity
- **Question and intended use.** Can a method estimate a one-step conditional mean from one dependent sequence?
- **Behavior under test.** One row’s response is the next row’s covariate. Independent replicate trajectories quantify repeated-sample error.

## Study design and data source

- **Motivation and references.** Model 1 of Section 5 specifies the conditional mean and Gaussian innovation. The initial state, burn-in and two scalar queries are implementation choices. [Confidence bands in nonparametric time series regression](https://arxiv.org/pdf/0808.1010v1)
- **Population and sampling.** One table is a single ordered trajectory after burn-in. The proposed comparison uses 500 rows per table.

## DAG and identification

- **Variables and causal structure.** The preceding state (Yprev) becomes the observed lag X and sets the conditional mean of the next state Y.
- **DAG edges.** `Yprev -> X, X -> Y`
- **Assumptions.** New innovations are independent of earlier states. The map has Lipschitz constant 0.9. The conditional mean holds at every step, including after finite burn-in.

```mermaid
flowchart LR
  Yprev["Yprev (previous state)"]
  X["X (observed lag)"]
  Y["Y (current state)"]
  Yprev --> X
  X --> Y
```

## Variables and data-generating process

- **Variables and observed input.** The columns `X` and `Y` record consecutive states. Yprev is the previous outcome, X its deterministic copy, and Y the current state. Supply the query coordinates separately to every estimator. Methods receive the observed table and query. Use the generating functions and reference values to score their estimates.
- **Draw order and scenarios.** Start the chain at zero, discard 1,000 transitions and retain the next n adjacent pairs in order. The scenarios differ only in the point where the transition mean is evaluated.

### Structural equations

- **Structural parents.** `Yprev -> X, X -> Y`

```math
Y_0=0,\qquad X_t=Y_{t-1},\qquad Y_t=0.9\sin(X_t)+0.4\epsilon_t,\qquad \epsilon_t\stackrel{\mathrm{iid}}{\sim}N(0,1).
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`t,X_t,Y_t`$ | Transition index and adjacent states | Keep transitions 1001 through 1000+n. |
| $`\epsilon_t`$ | Independent state innovation | Standard-normal draw multiplied by 0.4. |
| $`0.9`$ | Sine amplitude | Fixed for every transition. |

## Data-generating process and estimand

- **Estimand.** Pointwise conditional mean. $`E[Y_t\mid X_t=x]`$ at $`x=0`$ and $`x=0.5`$ in state units.
- **Truth check.** The zero-query mean is 0 and the positive-query mean is $`0.9\sin(0.5)\approx0.4314829847`$.

## Benchmark comparison

- **Output and comparator.** Return one finite point estimate on the response scale at each query. Use the mean outcome of the nearest $`k=\lceil\sqrt n\rceil`$ rows in Euclidean distance on the observed predictor coordinates. Break distance ties by input order.
- **Scoring and replication.** Attempt 200 tables for each distinct sampling law at each specified size. Use the same tables across methods and across queries within a law. For this proposed run use replicate indices 1 through 200 as seeds. Report signed bias and RMSE for each query over finite estimates, with the number of valid estimates and failures out of 200. Count exceptions, missing predictions and nonfinite estimates as failures. Report the unweighted mean of cell RMSEs and the overall failure fraction separately. A cell with zero successes has undefined RMSE and makes the aggregate RMSE undefined.

## Materials and access

- **Public materials.** The source references above describe the simulation design. Reviewers with repository access can obtain the implementation and settings from the following archives. [zhao-wu-2008-ar1scb](../../../../dgp-submissions/incoming/nri-zhao-wu-2008-ar1scb-v1.zip)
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
