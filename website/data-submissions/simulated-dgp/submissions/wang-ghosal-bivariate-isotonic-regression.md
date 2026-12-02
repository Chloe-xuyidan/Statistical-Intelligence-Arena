# Monotone response surfaces on the unit square

## Research question

- **Primary domain.** nonparametric_regression
- **Keywords.** Monotonicity; Interactions
- **Question and intended use.** Can an estimator recover a bivariate monotone surface at its center when curvature and coordinate interactions vary?
- **Behavior under test.** Equal center values for some curves coexist with different slopes and curvatures. Shape restrictions use information beyond nearby observations.

## Study design and data source

- **Motivation and references.** Section 5.2 supplies five surfaces and standard-normal errors. The center query comes from a separate example in Section 3.5, whose smaller noise level is not used here. [Coverage of credible intervals in Bayesian multivariate isotonic regression](https://arxiv.org/abs/2211.12566v1)
- **Population and sampling.** Rows are independent. The proposed comparison uses 500 rows per table.

## DAG and identification

- **Variables and causal structure.** Both design coordinates enter each response surface. Their joint response includes an interaction in the product-based settings.
- **DAG edges.** `X1 -> Y, X2 -> Y`
- **Assumptions.** Each function is continuous and coordinatewise nondecreasing. The design has positive density in a neighborhood of the query.

```mermaid
flowchart LR
  X1["X1 (first coordinate)"]
  Y["Y (response)"]
  X2["X2 (second coordinate)"]
  X1 --> Y
  X2 --> Y
```

## Variables and data-generating process

- **Variables and observed input.** The observed `X1`, `X2` are continuous design coordinates and `Y` is a real response. Supply the query coordinates separately to every estimator. Methods receive the observed table and query. Use the generating functions and reference values to score their estimates.
- **Draw order and scenarios.** Draw the two independent uniform coordinates, then one independent Gaussian error. Select one of five surfaces for each entire table. The predictor distribution, error variance and query at $`(0.5,0.5)`$ are shared.

### Structural equations

- **Structural parents.** `X1 -> Y, X2 -> Y`

```math
\begin{aligned}
X_{i1},X_{i2}&\stackrel{\mathrm{ind}}{\sim}\mathrm{Uniform}(0,1), & Y_i&=f_k(X_{i1},X_{i2})+\epsilon_i,\quad \epsilon_i\sim N(0,1),\\
(f_1,f_2,f_3,f_4,f_5)(u,v)&=\left((u+v)^2,\sqrt{u+v},uv,e^{u+v},e^{uv}\right).
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`X_{i1},X_{i2},Y_i,\epsilon_i`$ | Coordinates, outcome and error in row i | Independent unit uniforms and independent standard-normal noise. |
| $`f_k,u,v`$ | Surface and its input coordinates | One function k from 1 to 5, fixed within the table. |

## Data-generating process and estimand

- **Estimand.** Pointwise conditional mean. $`E[Y\mid X_1=0.5,X_2=0.5]`$ in response units.
- **Truth check.** At the center the sum is 1 and the product is $`\tfrac14`$.

| Surface | Conditional mean function | Mean at $`(0.5,0.5)`$ |
| --- | --- | ---: |
| $`f_1`$ | $`(x_1+x_2)^2`$ | 1 |
| $`f_2`$ | $`\sqrt{x_1+x_2}`$ | 1 |
| $`f_3`$ | $`x_1x_2`$ | $`\tfrac14`$ |
| $`f_4`$ | $`e^{x_1+x_2}`$ | $`e`$ |
| $`f_5`$ | $`e^{x_1x_2}`$ | $`e^{1/4}`$ |

## Benchmark comparison

- **Output and comparator.** Return one finite point estimate on the response scale at each query. Use the mean outcome of the nearest $`k=\lceil\sqrt n\rceil`$ rows in Euclidean distance on the observed predictor coordinates. Break distance ties by input order.
- **Scoring and replication.** Attempt 200 tables for each distinct sampling law at each specified size. Use the same tables across methods and across queries within a law. For this proposed run use replicate indices 1 through 200 as seeds. Report signed bias and RMSE for each query over finite estimates, with the number of valid estimates and failures out of 200. Count exceptions, missing predictions and nonfinite estimates as failures. Report the unweighted mean of cell RMSEs and the overall failure fraction separately. A cell with zero successes has undefined RMSE and makes the aggregate RMSE undefined.

## Materials and access

- **Public materials.** The source references above describe the simulation design. Reviewers with repository access can obtain the implementation and settings from the following archives. [wangghosal-2023-isotonic](../../../../dgp-submissions/incoming/nri-wangghosal-2023-isotonic-v1.zip)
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
