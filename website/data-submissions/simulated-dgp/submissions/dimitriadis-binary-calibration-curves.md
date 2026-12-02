# Pointwise binary calibration across smooth, kinked and stepped curves

## Research question

- **Primary domain.** nonparametric_regression
- **Keywords.** Calibration; Monotonicity; Discontinuity
- **Question and intended use.** How well can a method recover event risk for a forecast of one half across five calibration shapes?
- **Behavior under test.** Some shapes agree exactly at the query while differing throughout its neighborhood. In the wave family, increasing the shape parameter eventually violates monotonicity.

## Study design and data source

- **Motivation and references.** Section 5 of the versioned Dimitriadis et al. preprint supplies the five curves and the uniform design. Its band experiment uses 1,000 repetitions, nominal 95% coverage and a rounding scheme with $`K=1{,}000`$. Here the observed forecast is continuous and the target is one scalar probability. [Honest calibration assessment for binary outcome predictions](https://arxiv.org/abs/2203.04065v2)
- **Population and sampling.** Each independent unit supplies a forecast and a binary realization. The proposed comparison uses the source sample sizes of 512, 1,024, 2,048, 4,096, 8,192, 16,384 and 32,768 rows per table.

## DAG and identification

- **Variables and causal structure.** Forecast X determines the Bernoulli probability through the selected calibration curve.
- **DAG edges.** `X -> Y`
- **Assumptions.** Use the specified pointwise version of the probability curve. At an internal step boundary the target is its right-continuous value. This convention matters because a continuous forecast assigns zero mass to an individual boundary.

```mermaid
flowchart LR
  X["X (forecast)"]
  Y["Y (binary event)"]
  X --> Y
```

## Variables and data-generating process

- **Variables and observed input.** The observed columns are `X` (forecast between 0 and 1) and `Y` (binary event indicator). Supply the query coordinates separately to every estimator. Methods receive the observed table and query. Use the generating functions and reference values to score their estimates.
- **Draw order and scenarios.** Fix one shape and s for a whole table. Draw each unrounded forecast uniformly, then draw its binary response. Use tenths from 0 to 0.9 for monomial, 0 to 1 for S-shaped and kink, and 0.1 to 1 for step and wave (all ranges inclusive). The three $`s=0`$ settings produce the identity and share one benchmark cell. At $`s=1`$ the kink anchors coincide in their horizontal coordinate; take the left-continuation slope for x below one and assign probability one at the endpoint.

### Structural equations

- **Structural parents.** `X -> Y`

```math
\begin{aligned}
X_i&\sim\mathrm{Uniform}(0,1), & Y_i\mid X_i=x&\sim\mathrm{Bernoulli}(p_s(x)),\\
p_s^{\mathrm{monomial}}(x)&=x^{1-s}, &
p_s^{\mathrm{S}}(x)&=\frac{x^{1+s}}{x^{1+s}+(1-x)^{1+s}},\\
a&=0.2+0.8s, &
p_s^{\mathrm{kink}}(x)&=\begin{cases}
1 & x=1,\\
0.2x/a & x\le a,\ x\lt1,\\
0.2+0.8(x-a)/(1-a) & a\lt x\lt1,
\end{cases}\\
k&=15-10s, &
p_s^{\mathrm{step}}(x)&=\frac{\lfloor kx\rfloor+\mathbf{1}\{x\ne1\}}{k},\\
p_s^{\mathrm{wave}}(x)&=0.5-(2s-1)(x-0.5)+8s(x-0.5)^3 .
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`i,X_i,Y_i`$ | Row, forecast, binary response | Independent pairs with unit-uniform X and the selected Bernoulli response. |
| $`s,p_s`$ | Shape parameter and conditional event probability | Use the table-specific family and tenth-grid given above; $`s=0.5`$ is the default for every family. |
| $`a,k`$ | Kink location and integer step count | Derived from s. The step has 5 to 14 equal-width intervals. |
| $`x`$ | Forecast argument | The benchmark query is 0.5 for every setting. |

## Data-generating process and estimand

- **Estimand.** Pointwise conditional mean. $`p_s(0.5)=E[Y\mid X=0.5]`$ on the probability scale.
- **Truth check.** The monomial truth is $`2^{s-1}`$. Both the S-shape and wave give 0.5 at every setting. For the kink, substitute 0.5 into the branch determined by a; the $`s=1`$ value is 0.1. The staircase gives $`(\lfloor k/2\rfloor+1)/k`$. At $`s=0.5`$ the respective values for monomial, S-shape, kink, step and wave are $`1/\sqrt2,1/2,1/6,3/5,1/2`$. Wave curves have a decreasing region for $`s\gt0.5`$.

## Benchmark comparison

- **Output and comparator.** Return one finite point estimate on the response scale at each query. Use the mean outcome of the nearest $`k=\lceil\sqrt n\rceil`$ rows in Euclidean distance on the observed predictor coordinates. Break distance ties by input order.
- **Scoring and replication.** Attempt 200 tables for each distinct sampling law at each specified size. Use the same tables across methods and across queries within a law. For this proposed run use replicate indices 1 through 200 as seeds. Report signed bias and RMSE for each query over finite estimates, with the number of valid estimates and failures out of 200. Count exceptions, missing predictions and nonfinite estimates as failures. Report the unweighted mean of cell RMSEs and the overall failure fraction separately. A cell with zero successes has undefined RMSE and makes the aggregate RMSE undefined. Use 50 distinct shape settings per size after counting the common identity once. Show wave results separately for monotone and nonmonotone settings.

## Materials and access

- **Public materials.** The source references above describe the simulation design. Reviewers with repository access can obtain the implementation and settings from the following archives. [binary-monomial](../../../../dgp-submissions/incoming/nri-dimitriadis-2023-binary-monomial-v1.zip) · [binary-s-shape](../../../../dgp-submissions/incoming/nri-dimitriadis-2023-binary-s-shape-v1.zip) · [binary-kink](../../../../dgp-submissions/incoming/nri-dimitriadis-2023-binary-kink-v1.zip) · [binary-step](../../../../dgp-submissions/incoming/nri-dimitriadis-2023-binary-step-v1.zip) · [binary-wave](../../../../dgp-submissions/incoming/nri-dimitriadis-2023-binary-wave-v1.zip)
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
