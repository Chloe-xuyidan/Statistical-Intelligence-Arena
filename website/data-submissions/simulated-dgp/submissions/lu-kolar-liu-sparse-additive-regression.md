# Pointwise regression with four active coordinates among 600

## Research question

- **Primary domain.** nonparametric_regression
- **Keywords.** High-dimensionality; Sparsity; Nonlinearity
- **Question and intended use.** Can an estimator recover the full response mean when hundreds of weakly correlated covariates compete with four active ones?
- **Behavior under test.** The shared covariate factor makes even inactive predictors marginally informative. A full-dimensional neighborhood can be sparse despite the additive mean.

## Study design and data source

- **Motivation and references.** Lu, Kolar and Liu study bands for centered additive components. This evaluation uses the uncentered response law of Example 5.1 in the preprint and introduces a complete 600-coordinate query. [Kernel Meets Sieve](https://arxiv.org/abs/1503.02978v2)
- **Population and sampling.** Sample independent predictor vectors and real responses. The source uses 400, 500 and 600 observations. The proposed comparison uses 400, 500 and 600 rows per table.

## DAG and identification

- **Variables and causal structure.** The common factor H induces dependence between the active and inactive covariate blocks V and W. Only V enters the response equation.
- **DAG edges.** `H -> V, H -> W, V -> Y`
- **Assumptions.** Centered response noise is independent of the latent common factor and all coordinate-specific draws. The mean is continuous at the query.

```mermaid
flowchart LR
  H["H (shared latent factor)"]
  V["V (four active covariates)"]
  W["W (596 inactive covariates)"]
  Y["Y (response)"]
  H --> V
  H --> W
  V --> Y
```

## Variables and data-generating process

- **Variables and observed input.** Columns `X1` through `X600` form the vector X (active block V, coordinates 1–4, and inactive block W, coordinates 5–600). Y is the observed response. H is a latent scalar shared within each row. Supply the query coordinates separately to every estimator. Methods receive the observed table and query. Use the generating functions and reference values to score their estimates.
- **Draw order and scenarios.** Draw one common factor per row, then 600 idiosyncratic uniforms, then the Gaussian response error. Use one query with every coordinate equal to one half.

### Structural equations

- **Structural parents.** `H -> V, H -> W, V -> Y`

```math
\begin{aligned}
H_i,D_{ij}&\stackrel{\mathrm{ind}}{\sim}\mathrm{Uniform}(0,1), &X_{ij}&=(D_{ij}+0.3H_i)/1.3,\\
s(u)&=\sin(2\pi u), &c(u)&=\cos(2\pi u),\\
f_1(u)&=6[0.1s(u)+0.2c(u)+0.3s(u)^2+0.4c(u)^3+0.5s(u)^3],\\
f_2(u)&=3(2u-1)^2, & f_3(u)&=5u, & f_4(u)&=4s(u)/(2-s(u)),\\
Y_i&=\sum_{j=1}^4 f_j(X_{ij})+\epsilon_i, &\epsilon_i&\sim N(0,1.5^2).
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`i,j`$ | Row and coordinate | Independent rows, 600 coordinates per row. |
| $`H_i,D_{ij},X_{ij}`$ | Covariate primitives and observation | Independent unit uniforms before the shared-factor transform, with $`t=0.3`$. |
| $`s,c,f_1,f_2,f_3,f_4`$ | Trigonometric basis and active components | The four functions above are added without centering or an intercept. |
| $`Y_i,\epsilon_i`$ | Response and disturbance | Independent Gaussian noise with SD 1.5. |

## Data-generating process and estimand

- **Estimand.** Pointwise conditional mean. $`E[Y\mid X=(0.5,\ldots,0.5)]`$ in response units.
- **Truth check.** At one half, sine vanishes and cosine equals −1. The four components are −3.6, 0, 2.5 and 0, giving −1.1.

## Benchmark comparison

- **Output and comparator.** Return one finite point estimate on the response scale at each query. Use a ridge regression on all 600 predictors with an unpenalized intercept. Minimize the sum of squared errors plus the sum of squared slope coefficients, using the original unit scale.
- **Scoring and replication.** Attempt 200 tables for each distinct sampling law at each specified size. Use the same tables across methods and across queries within a law. For this proposed run use replicate indices 1 through 200 as seeds. Report signed bias and RMSE for each query over finite estimates, with the number of valid estimates and failures out of 200. Count exceptions, missing predictions and nonfinite estimates as failures. Report the unweighted mean of cell RMSEs and the overall failure fraction separately. A cell with zero successes has undefined RMSE and makes the aggregate RMSE undefined.

## Materials and access

- **Public materials.** The source references above describe the simulation design. Reviewers with repository access can obtain the implementation and settings from the following archives. [highdim-sparse-additive](../../../../dgp-submissions/incoming/nri-lu-2020-highdim-sparse-additive-v1.zip)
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
