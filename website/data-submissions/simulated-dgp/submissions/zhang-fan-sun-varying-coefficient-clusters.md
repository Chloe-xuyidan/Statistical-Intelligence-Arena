# Population regression with cluster-specific random slopes

## Research question

- **Primary domain.** nonparametric_regression
- **Keywords.** Cluster dependence; Varying coefficients
- **Question and intended use.** How accurately can a method estimate the mean for a new cluster from individuals nested within observed clusters?
- **Behavior under test.** A common random slope couples outcomes within a cluster. The population target averages over those slopes.

## Study design and data source

- **Motivation and references.** Section 5 specifies a varying intercept in addition to the terms in display (1.4). This design includes that intercept. The paper uses 100 clusters. Here the row budget fixes the number of individuals. [A semiparametric model for cluster data](https://arxiv.org/pdf/0908.3382v1)
- **Population and sampling.** Draw independent covariate and random-effect vectors for successive clusters. Cluster sizes share a terminal row budget. The proposed comparison uses 750 rows per table.

## DAG and identification

- **Variables and causal structure.** The individual modifier U and cluster attributes Z change the slopes on individual covariates X. Latent cluster slopes B are shared across members.
- **DAG edges.** `U -> Y, X -> Y, Z -> Y, B -> Y`
- **Assumptions.** Cluster slopes have mean zero and are independent of attributes, sizes and individual covariates. Integrate out the random slope for the new-cluster query.

```mermaid
flowchart LR
  U["U (individual modifier)"]
  Y["Y (response)"]
  X["X (individual covariates)"]
  Z["Z (cluster attributes)"]
  B["B (latent cluster slopes)"]
  U --> Y
  X --> Y
  Z --> Y
  B --> Y
```

## Variables and data-generating process

- **Variables and observed input.** Each row contains an observed `cluster` ID, a modifier `U`, covariates `X1`–`X3` (X), cluster attributes `Z1`, `Z2` (Z) and `Y`. B is a latent slope vector shared by cluster members. Supply the query coordinates separately to every estimator. Methods receive the observed table and query. Use the generating functions and reference values to score their estimates.
- **Draw order and scenarios.** With r individuals left, set the next cluster size to r if r is below 12. Otherwise draw the size as the integer part of $`6+2\lvert V\rvert`$, where $`V\sim N(0,1)`$. Use r if that draw would leave fewer than six individuals. Draw Z and B once per cluster, then U, X and the response error for each member.

### Structural equations

- **Structural parents.** `U -> Y, X -> Y, Z -> Y, B -> Y`

```math
\begin{aligned}
Z_g&\sim N(0,I_2), & B_g&\sim N(0,0.25 I_3), & X_{gi}&\sim N(0,I_3), & U_{gi}&\sim\mathrm{Uniform}(0,1),\\
s(u)&=\sin(2\pi u), & h(u,z)&=s(u)+z_1\cos(2\pi u)+z_2\sin(\pi u),\\
m(u,x,z)&=s(u)(1+z_1+z_2)+h(u,z)\sum_{j=1}^3 x_j,\\
Y_{gi}&=m(U_{gi},X_{gi},Z_g)+X_{gi}^{\mathsf T}B_g+\epsilon_{gi}, & \epsilon_{gi}&\sim N(0,0.5^2).
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`g,i,j`$ | Indices | Cluster, member and individual covariate coordinate. |
| $`Z_g,B_g,X_{gi},U_{gi}`$ | Cluster and individual draws | Independent primitive draws with dimensions, distributions and sharing specified above; $`I_d`$ is the d-dimensional identity. |
| $`s,h,m`$ | Intercept, common fixed slope and population response mean | Use the three displayed functions for every cluster. |
| $`Y_{gi},\epsilon_{gi}`$ | Observed response and disturbance | Independent measurement error SD 0.5. |

## Data-generating process and estimand

- **Estimand.** Pointwise conditional mean. $`E[Y\mid U=0.25,X=(0,0,0),Z=(0,0)]`$ for a member of a new cluster.
- **Truth check.** The two zero vectors remove all slope and attribute terms. The population mean is $`\sin(\pi/2)=1`$. At nonzero covariates the full mean also includes both individual and cluster terms.

## Benchmark comparison

- **Output and comparator.** Return one finite point estimate on the response scale at each query. Use the mean outcome of the nearest $`k=\lceil\sqrt n\rceil`$ rows in Euclidean distance on the observed predictor coordinates. Break distance ties by input order. Use U, X and Z as predictors. Retain cluster ID for grouping and exclude its numeric label from distances.
- **Scoring and replication.** Attempt 200 tables for each distinct sampling law at each specified size. Use the same tables across methods and across queries within a law. For this proposed run use replicate indices 1 through 200 as seeds. Report signed bias and RMSE for each query over finite estimates, with the number of valid estimates and failures out of 200. Count exceptions, missing predictions and nonfinite estimates as failures. Report the unweighted mean of cell RMSEs and the overall failure fraction separately. A cell with zero successes has undefined RMSE and makes the aggregate RMSE undefined.

## Materials and access

- **Public materials.** The source references above describe the simulation design. Reviewers with repository access can obtain the implementation and settings from the following archives. [zhangfansun-2009-clustervc](../../../../dgp-submissions/incoming/nri-zhangfansun-2009-clustervc-v1.zip)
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
