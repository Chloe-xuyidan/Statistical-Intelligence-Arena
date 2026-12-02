# Two-period panel with covariate-specific untreated trends

## Research question

- **Primary domain.** `did`
- **Keywords.** Conditional parallel trends; Doubly robust DiD; Shared unit effect
- **Question and intended use.** Compare panel ATT estimators when treatment and untreated trends depend on the same observed covariates.
- **Behavior under test.** The treatment groups can have different unadjusted trends even though they share an untreated trend conditional on the transformed covariates.

## Study design and data source

- **Motivation and references.** Sant’Anna and Zhao (2020), [Doubly Robust Difference-in-Differences Estimators](https://psantanna.com/files/SantAnna_Zhao_DRDID.pdf), Section 4.1, DGP1. The simulation supplies one wide panel row per individual and uses population moments to standardize the covariates.
- **Population and sampling.** Draw independent individuals with one pre-period and one post-period outcome each. The paper uses 1,000 individuals per replicate.

## DAG and identification

- **Variables and causal structure.** `D` is a group label at baseline. Its role in the shared latent term `V` does not represent baseline treatment. The graph shows the zero-effect setting.
- **DAG edges.** `X_raw -> Z, Z -> D, D -> V, Z -> V, V -> Y_pre, V -> Y_post, Z -> Y_pre, Z -> Y_post`
- **Assumptions.** Consistency, no anticipation and no interference apply. The expected untreated change conditional on the observed covariates is `f(Z)` in both groups. Logistic assignment gives pointwise overlap at finite covariate values.

```mermaid
flowchart LR
  X_raw["X_raw (latent Gaussian covariates)"]
  Z["Z (transformed covariates)"]
  D["D (treated group)"]
  V["V (latent unit outcome term)"]
  Y_pre["Y_pre (baseline outcome)"]
  Y_post["Y_post (post-period outcome)"]
  X_raw --> Z
  Z --> D
  D --> V
  Z --> V
  V --> Y_pre
  V --> Y_post
  Z --> Y_pre
  Z --> Y_post
```

## Variables and data-generating process

- **Variables and observed input.** Supply `Z1` through `Z4`, `D`, `Y_pre` and `Y_post`. Raw Gaussian draws, the shared unit outcome term and the unobserved potential outcome stay outside the estimator inputs.
- **Draw order and scenarios.** Draw Gaussian covariates, transform and standardize them, then draw assignment and the shared term. Finally draw the baseline error and the two post-period errors independently. Use the DGP1 setting with `att_shift=0`.

### Structural equations

- **Structural parents.** `X_raw -> Z, Z -> D, D -> V, Z -> V, V -> Y_pre, V -> Y_post, Z -> Y_pre, Z -> Y_post`

```math
\begin{aligned}
X_{\mathrm{raw}}\sim\mathcal N(0,I_4),\qquad U\sim\mathrm{Uniform}(0,1)\\
\widetilde Z_1=\exp(X_{\mathrm{raw},1}/2),\qquad
\widetilde Z_2=10+\frac{X_{\mathrm{raw},2}}{1+\exp(X_{\mathrm{raw},1})}\\
\widetilde Z_3=(0.6+X_{\mathrm{raw},1}X_{\mathrm{raw},3}/25)^3,\qquad
\widetilde Z_4=(20+X_{\mathrm{raw},2}+X_{\mathrm{raw},4})^2\\
Z_j=\frac{\widetilde Z_j-m_j}{s_j},\qquad
f(Z)=210+27.4Z_1+13.7(Z_2+Z_3+Z_4)\\
g(Z)=0.75(-Z_1+0.5Z_2-0.25Z_3-0.1Z_4),\qquad
D=\mathbf{1}\{U\le [1+\exp(-g(Z))]^{-1}\}\\
\epsilon_V,\epsilon_0,\epsilon_{10},\epsilon_{11}\overset{\mathrm{iid}}{\sim}\mathcal N(0,1),\qquad V=Df(Z)+\epsilon_V\\
Y_{\mathrm{pre}}=f(Z)+V+\epsilon_0,\qquad
Y_1(a)=2f(Z)+V+\epsilon_{1a},\qquad Y_{\mathrm{post}}=Y_1(D).
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`X_{\mathrm{raw}},I_4,U`$ | Baseline covariates, identity matrix and assignment draw | Four independent standard normals and an independent uniform draw. |
| $`\widetilde Z_j,Z_j,j`$ | Transformed and standardized coordinates | Index j from 1 to 4. Standardization uses the transformed population moments. |
| $`m_j,s_j`$ | Population means and standard deviations | $`m=(e^{1/8},10,0.21888,402)`$ and $`s^2=(e^{1/2}-e^{1/4},0.29337903585809294,0.0019832832,3208)`$. The second variance is from 120-node Gauss–Hermite integration of the squared logistic factor. |
| $`f,g,D`$ | Outcome function, assignment score and group | The score determines the probability of $`D=1`$. The outcome function enters both periods. |
| $`\epsilon_V,\epsilon_0,\epsilon_{1a},V`$ | Unit disturbance, period innovations and shared term | Independent standard normal disturbances also independent of the Gaussian covariates and assignment draw. The unit term is fixed when contrasting interventions. |
| $`Y_{\mathrm{pre}},Y_1(a),Y_{\mathrm{post}},a`$ | Outcomes and post-period treatment state | Outcomes are continuous. The intervention state is 0 or 1 and observed post-period treatment equals D. |

## Data-generating process and estimand

- **Estimand.** ATT. $`\mathbb E[Y_1(1)-Y_1(0)\mid D=1]`$ in outcome units among treated individuals at the post-period.
- **Truth check.** The shared terms cancel in the post-period contrast and the two errors have mean zero conditional on group. The population ATT is 0.

## Benchmark comparison

- **Output and comparator.** Compare panel doubly robust DiD from Section 4.1 of the reference with unadjusted two-group DiD, using the same observed panel and the same target.
- **Scoring and replication.** Use 1,000 proposed replicate tables per setting and identical inputs across methods. Report bias and RMSE among finite point estimates and the fraction of all attempts with a missing or invalid estimate. For 95% intervals, report coverage and length among valid intervals along with the interval failure fraction.

## Materials and access

- **Public materials.** The repository contains the [simulation generator](../../../../dgp-submissions/registry/generators/did-santanna-zhao-2020-panel-dgp1-v1.py) and [package](../../../../dgp-submissions/incoming/contributions.zip).
- **Reproduction and protected materials.** Load `scenarios[].parameters` for each listed scenario from the [configuration](../../../../dgp-submissions/registry/drafts/did-santanna-zhao-2020-panel-dgp1-v1.json) and call its generator twice with `n=1000, seed=123`. Compare all columns on rerun and use the calculation above to check the target. The seed is for this reproduction check.
