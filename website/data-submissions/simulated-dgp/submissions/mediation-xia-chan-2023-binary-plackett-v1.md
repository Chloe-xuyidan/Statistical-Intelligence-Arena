# Natural direct effect with a Plackett copula

## Research question

- **Primary domain.** `mediation`
- **Keywords.** binary mediator; Treatment–mediator interaction; Plackett copula; Natural direct effect
- **Question and intended use.** Estimate the natural direct effect while the mediator is held to its control potential value and the intermediate variable follows each outcome treatment. This design is a candidate for evaluation.
- **Behavior under test.** Both post-treatment quantities share a generator draw and affect the outcome. The absence of a mediator–confounder product in the outcome makes the mean target depend only on their marginal potential means.

## Study design and data source

- **Motivation and references.** Section 4.1 of the accepted manuscript supplies the binary margins and copula. The benchmark preserves those conditional laws and the definition of the natural direct effect. [Xia and Chan (2023), Identification, Semiparametric Efficiency, and Quadruply Robust Estimation in Mediation Analysis with Treatment-Induced Confounding](https://doi.org/10.1080/01621459.2021.1990765)
- **Population and sampling.** Independent individuals. The source setting uses 1,500 rows.

## DAG and identification

- **Variables and causal structure.** `X` is the standard normal baseline covariate, `A` is the binary treatment, `M` is the binary mediator, `Y` is the continuous outcome, `C` is the binary treatment-induced confounder, and `X_joint` is the latent common generator draw.
- **DAG edges.** `X -> A, X -> M, X -> Y, A -> M, A -> Y, M -> Y, X -> C, A -> C, C -> Y, X_joint -> M, X_joint -> C`
- **Assumptions.** Consistency, no interference, pointwise treatment positivity and exchangeability conditional on X. The copula supplies conditional dependence. For this benchmark, the additive role of M and C in the outcome mean allows each potential marginal to be averaged separately.

```mermaid
flowchart LR
  X["X (standard normal baseline covariate)"]
  A["A (binary treatment)"]
  M["M (binary mediator)"]
  Y["Y (continuous outcome)"]
  C["C (binary treatment-induced confounder)"]
  X_joint["X_joint (latent common generator draw)"]
  X --> A
  X --> M
  X --> Y
  A --> M
  A --> Y
  M --> Y
  X --> C
  A --> C
  C --> Y
  X_joint --> M
  X_joint --> C
```

## Variables and data-generating process

- **Variables and observed input.** One row per individual. Columns are X, A, C, M and Y. The latent copula draw stays internal.
- **Draw order and scenarios.** Draw X and A, followed by the joint mediator and confounder and then Y.

### Structural equations

- **Structural parents.** `X -> A, X -> M, X -> Y, A -> M, A -> Y, M -> Y, X -> C, A -> C, C -> Y, X_joint -> M, X_joint -> C`

```math
\begin{aligned}
X&\sim\mathcal N(0,1),\qquad A\mid X\sim\mathrm{Bern}\{p_A(X)\},\\
p_A(x)&=\sigma(-0.2+0.3x),\qquad
p_M(a,x)=\sigma(-0.3-0.2a+0.5x),\\
p_C(a,x)&=\sigma(-0.2-0.1a+0.3x),\qquad \omega(a,x)=\exp(1-2a+3x),\\
q(1-p_M-p_C+q)&=\omega(p_M-q)(p_C-q),\\
q&\in[\max(0,p_M+p_C-1),\,\min(p_M,p_C)],\\
(M,C)\mid X,A&=\begin{cases}
(1,1) & X_{\mathrm{joint}}\lt q,\\
(1,0) & q\le X_{\mathrm{joint}}\lt p_M,\\
(0,1) & p_M\le X_{\mathrm{joint}}\lt p_M+p_C-q,\\
(0,0) & p_M+p_C-q\le X_{\mathrm{joint}},
\end{cases}\quad X_{\mathrm{joint}}\sim\mathrm{Unif}(0,1),\\
Y&=1+3A+6X+(6+2A)M+(3+4A)C+\epsilon_Y,\qquad \epsilon_Y\sim\mathcal N(0,4^2).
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
| $`p_A`$ | Assignment propensity | Conditional treatment probability above. |
| $`\epsilon_Y`$ | Outcome disturbance | Draw independently of all other random variables. |
| $`p_M`$ | Mediator success probability | The binary mediator marginal law. |
| $`C`$ | Treatment-induced confounder | The generated C and M are dependent conditional on A and X. Their structural drivers are shown above. |
| $`X_{\mathrm{joint}}`$ | Latent joint driver | The DAG label X_joint maps to this independent exogenous draw. |
| $`p_C,\omega,q`$ | Confounder marginal, odds ratio, and joint success probability | Evaluate the margins and odds ratio at A,X. The simulator solves for q by bisection and uses the product of marginal probabilities at odds ratio one. |

## Data-generating process and estimand

- **Estimand.** Natural direct effect (NDE). The population mean difference with M held at its control potential value. Write $`Y(a,m)`$ with C evaluated at its treatment-a potential value.

```math
\psi=\mathbb{E}\left[Y(1,M(0))-Y(0,M(0))\right].
```

- **Truth check.** Average $`3+3\{p_C(1,X)-p_C(0,X)\}+4p_C(1,X)+2p_M(0,X)`$ over the standard normal X. The 96-node quadrature value is approximately 5.4954757582. Outcome additivity in M and C makes this contrast a function of marginal potential means.

## Benchmark comparison

- **Output and comparator.** Return a point estimate and interval. Compare with parametric standardization using the observed treatment-specific conditional means of C and M and an additive outcome regression with A-by-C and A-by-M interactions.
- **Scoring and replication.** The proposed comparison attempts 1,000 independently seeded tables per fixed scenario at each listed sample size (1,500 individuals). Use the same table for each method within a replicate. Report bias and RMSE among finite point estimates and the fraction of missing or invalid estimates over all attempts. For 95% intervals, report coverage and mean length among valid intervals along with the interval failure fraction.

## Materials and access

- **Public materials.** The article and any linked supplements are available from their hosts under their stated access terms.
- **Reproduction and protected materials.** Extract the simulation package and load the scenario parameters from `config.json`. Call `generate(parameters, n=128, seed=1729)` and `truth(parameters)` in the supplied code. The linked package is for repository review. Keep the configuration and reference value on the evaluation side. [Simulation package](../../../../dgp-submissions/incoming/mediation-xia-chan-2023-binary-plackett-v1.zip).
