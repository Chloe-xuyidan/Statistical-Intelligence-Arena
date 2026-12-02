# Pointwise regression at peaks, shoulders and asymmetric oscillations

## Research question

- **Primary domain.** nonparametric_regression
- **Keywords.** Nonlinearity; Local curvature; Smoothing bias
- **Question and intended use.** How accurately can a smoother estimate the height of a narrow peak or follow a sine curve that attenuates on only one side?
- **Behavior under test.** The pointwise bias depends on which feature falls inside a neighborhood. Separate noise settings change conditional variance while holding the mean fixed.

## Study design and data source

- **Motivation and references.** Calonico, Cattaneo and Farrell (CCF) compare local polynomial inference in Section 4 and Supplement S.II.7. Their Models 4–6 use the three Hall–Horowitz means from Section 3.1. The CCF study uses $`n=500`$ and 5,000 repetitions; Hall and Horowitz use $`n=100,200,400`$ and 1,000 repetitions. This evaluation uses scalar queries. [On the Effect of Bias Estimation on Coverage Accuracy in Nonparametric Inference](https://doi.org/10.1080/01621459.2017.1285776) · [A simple bootstrap method for constructing nonparametric confidence bands for functions](https://doi.org/10.1214/13-AOS1137)
- **Population and sampling.** Independent pairs share a single mean curve and error SD within a table. The proposed comparison uses 500 rows per table.

## DAG and identification

- **Variables and causal structure.** The curve label and noise scale are fixed within a table. The observed covariate determines the conditional response mean.
- **DAG edges.** `X -> Y`
- **Assumptions.** The uniform design has positive density at every query. Independent centered errors and continuity of the chosen mean specify its value at a fixed interior point.

```mermaid
flowchart LR
  X["X (design coordinate)"]
  Y["Y (response)"]
  X --> Y
```

## Variables and data-generating process

- **Variables and observed input.** The observed input consists of one continuous predictor `X` and a real response `Y`. Supply the query coordinates separately to every estimator. Methods receive the observed table and query. Use the generating functions and reference values to score their estimates.
- **Draw order and scenarios.** Draw each predictor from a uniform distribution on $`[-1,1]`$, then generate its Gaussian response conditional on the predictor. Choose a curve, SD and query **only** from the following settings.

| Source setting | Mean | Error SD | Query locations |
| --- | --- | --- | --- |
| CCF Model 1 | $`m_1`$ | 1 | $`G=\{-2/3,-1/3,0,1/3,2/3\}`$ |
| CCF Model 2 | $`m_2`$ | 1 | 0 |
| CCF Model 3 | $`m_3`$ | 1 | $`G`$ |
| CCF Model 4 | $`m_4=g_1`$ | 1 | 0 |
| CCF Model 5, also distributed as the asymmetric-sine design | $`m_5=g_2`$ | 1 | $`G`$ |
| CCF Model 6 | $`m_6=g_3`$ | 1 | $`G`$ |
| Hall–Horowitz Gaussian bump | $`g_1`$ | 0.2, 0.5, 1 | Each of −0.30, −0.15, 0, 0.15, 0.30 at every SD |
| Hall–Horowitz three-curve comparison | $`g_1,g_2,g_3`$ | 1, 0.5, 0.2 respectively | 0, 0.3, 0.5 respectively |

The five bump locations select points discussed in Section 3.2. The three-curve comparison selects three curve–noise cells and one query per cell. The asymmetric-sine package uses a different random-number implementation for the same five Model 5 targets.

### Structural equations

- **Structural parents.** `X -> Y`

```math
\begin{aligned}
X_i&\sim\mathrm{Uniform}(-1,1), & \epsilon_i&\sim N(0,1), & Y_i&=m_j(X_i)+\sigma\epsilon_i,\\
m_1(x)&=\sin(4x)+2e^{-64x^2}, &m_2(x)&=2x+2e^{-64x^2},\\
m_3(x)&=0.3e^{-4(2x+1)^2}+0.7e^{-16(2x-1)^2},\\
m_4(x)&=x+5\phi(10x), &\phi(u)&=e^{-u^2/2}/\sqrt{2\pi},\\
m_5(x)&=\frac{\sin(3\pi x/2)}{1+18x^2(\mathrm{sgn}(x)+1)}, &
m_6(x)&=\frac{\sin(\pi x/2)}{1+2x^2(\mathrm{sgn}(x)+1)}.
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`i,X_i,Y_i,\epsilon_i`$ | Row, design coordinate, response and innovation | Independent uniform predictors and independent standard-normal innovations. |
| $`j,m_j`$ | Curve label and conditional mean | Six functions above; $`g_1=m_4`$, $`g_2=m_5`$ and $`g_3=m_6`$ in Hall–Horowitz notation. |
| $`\sigma`$ | Response noise SD | Table-specific SD from the source-setting table. |
| $`\phi,\mathrm{sgn}`$ | Density and sign functions | Standard-normal density and conventional sign with value zero at zero. |
| $`G,x`$ | Evaluation points and predictor argument | Use only the designated query points for each curve and SD. |

## Data-generating process and estimand

- **Estimand.** Pointwise conditional mean. $`E[Y\mid X=q]=m_j(q)`$ in response units for each designated query q.
- **Truth check.** Substitute the query into the applicable curve. For Models 1–6 the zero-query values are $`2,2,0.3e^{-4}+0.7e^{-16},5/\sqrt{2\pi},0,0`$. At the Hall–Horowitz sine queries, $`g_2(0.3)\approx0.2329453633`$ and $`g_3(0.5)=\sqrt2/4`$. The conditional noise SD changes precision while leaving these means fixed.

## Benchmark comparison

- **Output and comparator.** Return one finite point estimate on the response scale at each query. Use the mean outcome of the nearest $`k=\lceil\sqrt n\rceil`$ rows in Euclidean distance on the observed predictor coordinates. Break distance ties by input order.
- **Scoring and replication.** Attempt 200 tables for each distinct sampling law at each specified size. Use the same tables across methods and across queries within a law. For this proposed run use replicate indices 1 through 200 as seeds. Report signed bias and RMSE for each query over finite estimates, with the number of valid estimates and failures out of 200. Count exceptions, missing predictions and nonfinite estimates as failures. Report the unweighted mean of cell RMSEs and the overall failure fraction separately. A cell with zero successes has undefined RMSE and makes the aggregate RMSE undefined. Score each of the 38 distinct curve–SD–query cells once, including one copy of the shared Gaussian-bump center and one copy of each shared asymmetric-sine query.

## Materials and access

- **Public materials.** The source references above describe the simulation design. Reviewers with repository access can obtain the implementation and settings from the following archives. [sine-gaussian-bump](../../../../dgp-submissions/incoming/nri-calonico-2018-sine-gaussian-bump-v1.zip) · [linear-gaussian-bump](../../../../dgp-submissions/incoming/nri-calonico-2018-linear-gaussian-bump-v1.zip) · [two-gaussian-peaks](../../../../dgp-submissions/incoming/nri-calonico-2018-two-gaussian-peaks-v1.zip) · [damped-sine](../../../../dgp-submissions/incoming/nri-calonico-2018-damped-sine-v1.zip) · [calonico-2018-asymmetric-sine](../../../../dgp-submissions/incoming/nri-calonico-2018-asymmetric-sine-v1.zip) · [hall-horowitz-2013-gaussian-bump](../../../../dgp-submissions/incoming/nri-hall-horowitz-2013-gaussian-bump-v1.zip) · [hallhorowitz-2013-band](../../../../dgp-submissions/incoming/nri-hallhorowitz-2013-band-v1.zip)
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
