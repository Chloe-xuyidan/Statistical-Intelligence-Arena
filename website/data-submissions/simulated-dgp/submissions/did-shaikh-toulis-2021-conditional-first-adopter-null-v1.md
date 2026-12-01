# First-adopter conditional randomization with autoregressive outcomes

## Research question

- **Primary domain.** `did`
- **Keywords.** Staggered adoption; Conditional randomization; Autoregression
- **Question and intended use.** Evaluate size for a first-adopter randomization test when adoption depends on a unit covariate.
- **Behavior under test.** Treatment timing depends on the observed covariate and the analysis conditions on an experiment with an adoption before the horizon. Outcomes also depend on that covariate.

## Study design and data source

- **Motivation and references.** Shaikh and Toulis (2021), [Randomization Tests in Observational Studies With Staggered Adoption of Treatment](https://doi.org/10.1080/01621459.2021.1974458), `4 author simulation code, `4.2 first-adopter design. The generator recalibrates the horizon for each experiment and conditions the whole experiment on successful adoption.
- **Population and sampling.** Every accepted experiment contains 25 units and 1,000 outcome observations per unit. The units share the horizon. Rejection acts on the entire calibration and analysis experiment.

## DAG and identification

- **Variables and causal structure.** The design nodes describe the accepted experiments. `T` contains the latent adoption times and `G` marks their first adopter. Conditioning on `S < H` changes the joint design distribution. The outcome panel is generated after that choice.
- **DAG edges.** `X -> T, T -> S, T -> G, S -> K, H -> K, J -> Y, X -> Y, Y_prev -> Y`
- **Assumptions.** The sampling law specifies the Cox adoption hazards. The null holds for every intervention path, with no anticipation or interference. Grid membership is computed from the observed first time and calibrated horizon.

```mermaid
flowchart LR
  H["H (calibrated horizon)"]
  X["X (unit covariates)"]
  T["T (adoption times)"]
  S["S (first adoption time)"]
  G["G (first adopter)"]
  K["K (pre-period count)"]
  J["J (grid index)"]
  Y_prev["Y_prev (previous outcome)"]
  Y["Y (current outcome)"]
  X --> T
  T --> S
  T --> G
  S --> K
  H --> K
  J --> Y
  X --> Y
  Y_prev --> Y
```

## Variables and data-generating process

- **Variables and observed input.** Supply `G`, covariate `X1`, `Tmax`, `first_adoption`, `pre_last_index` and `Y_t0001` through `Y_t1000`. The last three design fields are constant across rows. The other adoption times and calibration panels are latent.
- **Draw order and scenarios.** Draw 10,000 independent calibration panels. Take the largest within-panel 15th percentile of adoption times using linear quantile interpolation. Draw a fresh panel with the same law and redraw both parts if its earliest adoption is at or after the horizon. Once accepted, simulate outcomes on indices 1 to 1,000.

### Structural equations

- **Structural parents.** `X -> T, T -> S, T -> G, S -> K, H -> K, J -> Y, X -> Y, Y_prev -> Y`

```math
\begin{aligned}
X_{bi}^{c},X_i\overset{\mathrm{ind}}{\sim}\mathrm{Uniform}(-10,10),\qquad
\lambda(x)=\exp(1+0.5x)\\
T_{bi}^{c}\mid X_{bi}^{c}\sim\mathrm{Exp}(\lambda(X_{bi}^{c})),\qquad
T_i\mid X_i\sim\mathrm{Exp}(\lambda(X_i))\\
H=\max_{1\le b\le10000} Q_{0.15}(T_{b1}^{c},\ldots,T_{b,25}^{c}),\qquad
S=\min_{1\le i\le25}T_i\\
\text{Accept the experiment when }S\lt H,\qquad
G_i=\mathbf1\{i=\arg\min_\ell T_\ell\}\\
u_j=\frac{(j-1)H}{999},\qquad K=\sum_{j=1}^{1000}\mathbf1\{u_j\le S\}\\
Y_{i0}=0,\qquad
Y_{ij}(a)=0.2Y_{i,j-1}(a)+0.5X_i+0.5\sqrt j+\epsilon_{ij}\\
\epsilon_{ij}\overset{\mathrm{iid}}{\sim}\mathcal N(0,0.15^2),\qquad
Y_{ij}=Y_{ij}(G_i\mathbf1\{j\gt K\}).
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`b,i,\ell,j`$ | Calibration, unit and grid indices | 10,000 calibration panels, 25 units per panel and 1,000 analysis grid points. The index j starts at 1. |
| $`X_{bi}^{c},X_i,T_{bi}^{c},T_i,\lambda`$ | Covariates, latent adoption times and rate | Draw calibration and analysis panels independently before accepting. Conditional on covariates, all exponential draws are independent, with the second equation using rate. |
| $`Q_{0.15},H,S`$ | Linear sample quantile, horizon and first adoption | Maximum of calibration quantiles, and minimum of analysis adoption times. The output records H and S. |
| $`G_i,u_j,K`$ | First-adopter indicator, grid time and pre-period count | One row has $`G=1`$. The equally spaced time grid spans 0 to H, with 1 through 999 pre-period grid points on acceptance. |
| $`Y_{ij}(a),Y_{ij},\epsilon_{ij},a`$ | Potential and observed outcome and innovation | Assignment path a can vary after adoption. All paths have the same innovations; innovation draws are independent of accepted design and outcomes follow an index-time recursion. |

## Data-generating process and estimand

- **Estimand.** Conditional first-adopter ATT. Let $`i_*=\arg\min_i T_i`$ and contrast treatment paths 1 and 0 for that first adopter after adoption. The target is $`\mathbb E[(1000-K)^{-1}\sum_{j=K+1}^{1000}\{Y_{i_*j}(1)-Y_{i_*j}(0)\}\mid S\lt H]`$ in outcome units.
- **Truth check.** The recurrence has the same initial value and innovations under both treatment paths. The difference is zero at each post-adoption grid point, so the conditional ATT and the realized average treatment effect for those cells equal 0.

## Benchmark comparison

- **Output and comparator.** Test the sharp null using the first-adopter pre/post contrast and the Cox risk-set probabilities evaluated at the specified coefficient 0.5. Compare a uniform randomization test using the same statistic and observed candidate adopters.
- **Scoring and replication.** Over 1,000 proposed independent accepted panels, report the rejection fraction at level 0.05, counting failures separately across all attempted tests. Hold the observed panel fixed across the candidate assignments in each test.

## Materials and access

- **Public materials.** The repository contains the [simulation generator](../../../../dgp-submissions/registry/generators/did-shaikh-toulis-2021-conditional-first-adopter-null-v1.py) and [package](../../../../dgp-submissions/incoming/did-shaikh-toulis-2021-conditional-first-adopter-null-v1.zip).
- **Reproduction and protected materials.** Load `scenarios[].parameters` for each listed scenario from the [configuration](../../../../dgp-submissions/registry/drafts/did-shaikh-toulis-2021-conditional-first-adopter-null-v1.json) and call its generator twice with `n=25, seed=123`. Compare all columns on rerun and use the calculation above to check the target. The seed is for this reproduction check.
