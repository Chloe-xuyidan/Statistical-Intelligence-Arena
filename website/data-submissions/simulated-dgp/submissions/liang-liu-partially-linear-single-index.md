# Partially linear regression with a three-variable sine index

## Research question

- **Primary domain.** nonparametric_regression
- **Keywords.** Single index; Nonlinearity
- **Question and intended use.** How accurately can a method combine a smooth common index with an alternating binary predictor?
- **Behavior under test.** The three continuous inputs affect the mean through their sum. Queries sharing the same index isolate the additive binary shift.

## Study design and data source

- **Motivation and references.** Model (4.2) supplies the sine link and deterministic allocation. The four complete point queries are evaluation choices. [Estimation and testing for partially linear single-index models](https://arxiv.org/pdf/1211.3509v1)
- **Population and sampling.** Independently draw continuous covariates and noise conditional on the fixed design. The proposed comparison uses 50, 100 and 200 rows per table.

## DAG and identification

- **Variables and causal structure.** The continuous vector Z determines the nonlinear index term and binary X shifts the conditional mean. The index is a deterministic function of Z.
- **DAG edges.** `Z -> Y, X -> Y`
- **Assumptions.** Both binary strata have full continuous support. Conditional on parity and Z, the noise has zero mean.

```mermaid
flowchart LR
  Z["Z (design covariates)"]
  Y["Y (response)"]
  X["X (binary predictor)"]
  Z --> Y
  X --> Y
```

## Variables and data-generating process

- **Variables and observed input.** Observed columns are `Z1`, `Z2`, `Z3` (vector Z), `X` (binary) and `Y` (continuous). Row parity fixes X. Supply the query coordinates separately to every estimator. Methods receive the observed table and query. Use the generating functions and reference values to score their estimates.
- **Draw order and scenarios.** Assign odd rows $`X=0`$ and even rows $`X=1`$ using one-based indexing. Draw three independent unit uniforms and an independent Gaussian innovation for each row. All four queries use this same law. The first two hold Z fixed and switch the binary predictor at the query.

### Structural equations

- **Structural parents.** `Z -> Y, X -> Y`

```math
\begin{aligned}
Z_{ij}&\sim\mathrm{Uniform}(0,1),\quad j=1,2,3, & X_i&=(i-1)\bmod 2,\\
t_i&=(Z_{i1}+Z_{i2}+Z_{i3})/\sqrt{3}, & h(t)&=\sin\!\left(\pi\frac{t-0.3912}{1.3409-0.3912}\right),\\
Y_i&=h(t_i)+0.3X_i+\epsilon_i, &\epsilon_i&\sim N(0,0.1^2).
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`i,j`$ | Indices | Row and continuous coordinate. |
| $`Z_{ij},X_i`$ | Continuous and binary inputs | Unit uniform coordinates and alternating allocation. |
| $`t_i,h`$ | Index and link | Unit index weights $`1/\sqrt3`$ on each coordinate; apply the sine on the full index support, including outside $`[0.3912,1.3409]`$. |
| $`Y_i,\epsilon_i`$ | Response and disturbance | Binary increment 0.3 and independent noise SD 0.1. |

## Data-generating process and estimand

- **Estimand.** Pointwise conditional mean. $`E[Y\mid Z=z,X=x]`$ at each complete query in response units.
- **Truth check.** For (Z,X) equal to ((.2,.5,.9),0), ((.2,.5,.9),1), ((.3,.4,.5),0) and ((.68,.75,.8),1), substitution gives 0.9818328784, 1.2818328784, 0.8402560393 and 0.4757580968, respectively.

## Benchmark comparison

- **Output and comparator.** Return one finite point estimate on the response scale at each query. Use the mean outcome of the nearest $`k=\lceil\sqrt n\rceil`$ rows in Euclidean distance on the observed predictor coordinates. Break distance ties by input order.
- **Scoring and replication.** Attempt 200 tables for each distinct sampling law at each specified size. Use the same tables across methods and across queries within a law. For this proposed run use replicate indices 1 through 200 as seeds. Report signed bias and RMSE for each query over finite estimates, with the number of valid estimates and failures out of 200. Count exceptions, missing predictions and nonfinite estimates as failures. Report the unweighted mean of cell RMSEs and the overall failure fraction separately. A cell with zero successes has undefined RMSE and makes the aggregate RMSE undefined.

## Materials and access

- **Public materials.** The source references above describe the simulation design. Reviewers with repository access can obtain the implementation and settings from the following archives. [liangliu-2010-singleindex](../../../../dgp-submissions/incoming/nri-liangliu-2010-singleindex-v1.zip)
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
