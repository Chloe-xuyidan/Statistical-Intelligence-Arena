# Mediation functional with residual-dependent missing confounders

## Research question

- **Primary domain.** `mediation`
- **Keywords.** Nonlinear confounding; Treatment–mediator interaction; Nonignorable missingness; Shadow variables
- **Question and intended use.** Estimate the average outcome when treatment is set to 1 and the mediator follows its control potential value. This design is a candidate for evaluation.
- **Behavior under test.** The observation pattern depends on the latent mediator and outcome disturbances. The external shadows retain information about the masked baseline covariates.

## Study design and data source

- **Motivation and references.** The preprint arXiv:2402.05384, Section 5, supplies the complete-data law and DGP1’s residual-dependent observation law with two external shadows. Section 2.1 defines the mediation functional. [Shan, Li and Ai (2026), Efficient Nonparametric Inference for Mediation Analysis with Nonignorable Missing Confounders](https://doi.org/10.1080/01621459.2026.2654218)
- **Population and sampling.** Independent individuals. Section 5 uses $`n=1{,}000`$ and $`n=2{,}000`$ for the missing-data experiments.

## DAG and identification

- **Variables and causal structure.** `X` groups three baseline covariates, `A` is the binary treatment, `M` is the continuous mediator, `Y` is the continuous outcome, `R` is the two-coordinate covariate observation pattern, `X_obs0` contains the masked baseline inputs, `X_shadow` is the latent shared Gaussian drivers, `X_M` is the latent mediator disturbance shared with response, `X_Y` is the latent outcome disturbance shared with response, and `Z` is the external shadow variables.
- **DAG edges.** `X -> A, X -> M, X -> Y, A -> M, A -> Y, M -> Y, X -> R, A -> R, X -> X_obs0, R -> X_obs0, X_shadow -> X, X_shadow -> Z, X_M -> M, X_M -> R, X_Y -> Y, X_Y -> R`
- **Assumptions.** The complete-data law satisfies consistency, no interference, treatment exchangeability and the cross-world conditions under independent structural disturbances. Identification from the exported columns also requires the paper’s shadow-variable independence and completeness conditions.

```mermaid
flowchart LR
  X["X (three baseline covariates)"]
  A["A (binary treatment)"]
  M["M (continuous mediator)"]
  Y["Y (continuous outcome)"]
  R["R (two-coordinate covariate observation pattern)"]
  X_obs0["X_obs0 (masked baseline inputs)"]
  X_shadow["X_shadow (latent shared Gaussian drivers)"]
  X_M["X_M (latent mediator disturbance shared with response)"]
  X_Y["X_Y (latent outcome disturbance shared with response)"]
  Z["Z (external shadow variables)"]
  X --> A
  X --> M
  X --> Y
  A --> M
  A --> Y
  M --> Y
  X --> R
  A --> R
  X --> X_obs0
  R --> X_obs0
  X_shadow --> X
  X_shadow --> Z
  X_M --> M
  X_M --> R
  X_Y --> Y
  X_Y --> R
```

## Variables and data-generating process

- **Variables and observed input.** One row per individual. The columns are R1, R2, X1_obs0, X2_obs0, X3, T, M and Y, plus Z1 and Z2. T is A in the equations. The mask preserves whether a filled value was observed.
- **Draw order and scenarios.** Draw baseline and treatment, then M and Y. Form the response index and draw the response pattern. Generate external shadows from the baseline normals and their independent errors. The single `dgp1_auxiliary_shadow` scenario uses a response index that includes the mediator and outcome disturbances, with two observed external shadows. Both evaluation sample sizes use this same law.

### Structural equations

- **Structural parents.** `X -> A, X -> M, X -> Y, A -> M, A -> Y, M -> Y, X -> R, A -> R, X -> X_obs0, R -> X_obs0, X_shadow -> X, X_shadow -> Z, X_M -> M, X_M -> R, X_Y -> Y, X_Y -> R`

```math
\begin{aligned}
X_j&=\Phi(X_{\mathrm{shadow},j}),\quad j=1,2,\qquad X_3\sim\mathrm{Bern}(0.5),\\
X_{\mathrm{shadow},1},X_{\mathrm{shadow},2}&\overset{\mathrm{ind}}{\sim}\mathcal N(0,1),\\
A\mid X&\sim\mathrm{Bern}\{\sigma(0.1+X_1^2-X_2+0.2X_3)\},\\
M&=-1+A-AX_1^2+4X_1^2-\sin X_2+X_3+\epsilon_M,\\
Y&=-1+A+(3A-1.5)M+AX_1+5\sin X_1-2X_2^2+X_3+\epsilon_Y,\\
\epsilon_M,\epsilon_Y&\overset{\mathrm{ind}}{\sim}\mathcal N(0,1),\\
V&=3X_1+X_2-X_3+0.5A\epsilon_M+0.1\epsilon_Y,\\
\Pr(R=(1,1)\mid V)&=\frac{e^V}{e^V+3},\\
\Pr(R=r\mid V)&=\frac{1}{e^V+3},\quad r\in\{(1,0),(0,1),(0,0)\},\\
X_{j,\mathrm{obs0}}&=R_jX_j,\quad j=1,2,\\
Z_j&=\Phi(0.6X_{\mathrm{shadow},j}+0.8\epsilon_{Z,j}),\quad
\epsilon_{Z,j}\overset{\mathrm{ind}}{\sim}\mathcal N(0,1),\quad j=1,2.
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`X`$ | Pretreatment covariate | The baseline law appears in the equations. |
| $`A`$ | Binary treatment | One for treatment and zero for control. |
| $`M`$ | Mediator | Scalar mediator, with law specified above. |
| $`Y`$ | Outcome | Outcome scale and conditional law appear in the equations. |
| $`\sigma`$ | Logistic inverse link | $`\sigma(u)=(1+e^{-u})^{-1}`$. |
| $`\mathrm{Bern}(p)`$ | Bernoulli draw | One with probability $`p`$ and zero otherwise. |
| $`X_1,X_2,X_3`$ | Baseline coordinates | The first two are continuous. X3 is binary and independent of the other baseline draws. |
| $`\epsilon_M,\epsilon_Y`$ | Shared structural disturbances | Independent standard normal draws. DAG nodes X_M and X_Y map to these two terms, which also enter the response index. |
| $`\Phi`$ | Standard normal CDF | Transforms independent standard normals to the two uniform baselines. |
| $`X_{\mathrm{shadow},j}`$ | Latent baseline driver | For each $`j=1,2`$ draw one independent standard normal. The draw enters both the corresponding baseline coordinate and the external shadow variable. |
| $`V,R,r`$ | Response index, joint indicator and its realization | Draw a single four-category response pattern per individual. Each incomplete pattern has the same probability and three is fixed by the number of those patterns. |
| $`R_j,X_{j,\mathrm{obs0}}`$ | Mask and transported covariate | A zero response flag selects a zero transport fill. |
| $`Z_j,\epsilon_{Z,j}`$ | External shadow and its disturbance | Independent residual normal added on the probit scale. The correlation of the two Gaussian arguments is 0.6 for each j. The two shadow draws use separate errors. |

## Data-generating process and estimand

- **Estimand.** Mediation functional (MF). A nested population mean on the original continuous outcome scale, averaged over the full baseline distribution.

```math
\theta=\mathbb{E}[Y(1,M(0))].
```

- **Truth check.** Take expectations through the full-data equations. Use $`\mathbb{E}[X_j]=1/2`$, $`\mathbb{E}[X_j^2]=1/3`$ and $`\mathbb{E}[\sin X_j]=1-\cos(1)`$ for the uniform coordinates, and $`\mathbb E[X_3]=1/2`$. The reference is 3.1922752628.

## Benchmark comparison

- **Output and comparator.** Return a point estimate and interval. Compare with the paper’s sieve estimator using Z1 and Z2 as external shadows. Fit all methods using the exported masks and observed values.
- **Scoring and replication.** The proposed comparison attempts 1,000 independently seeded tables per fixed scenario at each listed sample size (1,000 and 2,000 individuals). Use the same table for each method within a replicate. Report bias and RMSE among finite point estimates and the fraction of missing or invalid estimates over all attempts. For 95% intervals, report coverage and mean length among valid intervals along with the interval failure fraction.

## Materials and access

- **Public materials.** The article and any linked supplements are available from their hosts under their stated access terms. [Author preprint, version 2](https://arxiv.org/abs/2402.05384v2)
- **Reproduction and protected materials.** Extract the simulation package and load the scenario parameters from `config.json`. Call `generate(parameters, n=128, seed=1729)` and `truth(parameters)` in the supplied code. The linked package is for repository review. Keep the configuration and reference value on the evaluation side. [Simulation package](../../../../dgp-submissions/incoming/mediation-shan-li-ai-2026-missing-confounders-aux-shadow-v1.zip).
