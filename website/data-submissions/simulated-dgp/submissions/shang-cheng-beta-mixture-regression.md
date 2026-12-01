# Gaussian regression on a two-peak beta-density curve

## Research question

- **Primary domain.** nonparametric_regression
- **Keywords.** Nonlinearity; Local curvature
- **Question and intended use.** How does local smoothing perform at a high peak and on its rising flank?
- **Behavior under test.** A narrow beta density and a broader component produce sharply different curvatures at nearby queries.

## Study design and data source

- **Motivation and references.** Shang and Cheng use this Gaussian regression in Case (I). The two scalar queries are selected here for point estimation. [Local and global asymptotic inference in smoothing spline models](https://arxiv.org/abs/1212.6788v3)
- **Population and sampling.** Sample independent pairs with a continuous design and response. The proposed comparison uses 500 rows per table.

## DAG and identification

- **Variables and causal structure.** The covariate Z enters the response through a fixed sum of beta densities.
- **DAG edges.** `Z -> Y`
- **Assumptions.** The continuous response mean is identified by the joint law on the interior under independent centered noise.

```mermaid
flowchart LR
  Z["Z (design coordinate)"]
  Y["Y (response)"]
  Z --> Y
```

## Variables and data-generating process

- **Variables and observed input.** Z is the observed unit-interval covariate and Y the real outcome. The columns are `Z` and `Y`. Supply the query coordinates separately to every estimator. Methods receive the observed table and query. Use the generating functions and reference values to score their estimates.
- **Draw order and scenarios.** Draw each predictor and then its response independently across rows. Both query settings use the same beta-mixture response function and the same noise distribution. Evaluate that function at 0.50 and 0.64.

### Structural equations

- **Structural parents.** `Z -> Y`

```math
\begin{aligned}
Z_i&\sim\mathrm{Uniform}(0,1), & b_{a,b}(z)&=z^{a-1}(1-z)^{b-1}/\mathrm B(a,b),\\
g(z)&=0.6 b_{30,17}(z)+0.4 b_{3,11}(z), & Y_i&=g(Z_i)+\epsilon_i,\quad \epsilon_i\sim N(0,0.05^2).
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`Z_i,Y_i,\epsilon_i`$ | Row-level input, response and independent error | Unit-uniform design and Gaussian error with SD 0.05. |
| $`g,b_{a,b},\mathrm B`$ | Regression curve, beta density and beta normalizer | Weights 0.6 and 0.4 apply to shape pairs $`(30,17)`$ and $`(3,11)`$, respectively. |

## Data-generating process and estimand

- **Estimand.** Pointwise conditional mean. $`g(z)=E[Y\mid Z=z]`$ in response units.
- **Truth check.** Evaluate the weighted beta densities directly. The means at 0.50 and 0.64 are 0.5910281637 and 3.4062583173.

## Benchmark comparison

- **Output and comparator.** Return one finite point estimate on the response scale at each query. Use the mean outcome of the nearest $`k=\lceil\sqrt n\rceil`$ rows in Euclidean distance on the observed predictor coordinates. Break distance ties by input order.
- **Scoring and replication.** Attempt 200 tables for each distinct sampling law at each specified size. Use the same tables across methods and across queries within a law. For this proposed run use replicate indices 1 through 200 as seeds. Report signed bias and RMSE for each query over finite estimates, with the number of valid estimates and failures out of 200. Count exceptions, missing predictions and nonfinite estimates as failures. Report the unweighted mean of cell RMSEs and the overall failure fraction separately. A cell with zero successes has undefined RMSE and makes the aggregate RMSE undefined.

## Materials and access

- **Public materials.** The source references above describe the simulation design. Reviewers with repository access can obtain the implementation and settings from the following archives. [shangcheng-2013-spline](../../../../dgp-submissions/incoming/nri-shangcheng-2013-spline-v1.zip)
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
