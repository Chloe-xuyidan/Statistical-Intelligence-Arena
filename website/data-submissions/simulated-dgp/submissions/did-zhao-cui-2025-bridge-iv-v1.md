# Instrumented DiD with bridge-distributed latent confounding

## Research question

- **Primary domain.** `did`
- **Keywords.** Repeated cross-sections; Instrumented DiD; Heterogeneous treatment effect; Bridge distribution
- **Question and intended use.** Estimate the population ATE in a two-period repeated cross-section with endogenous treatment.
- **Behavior under test.** The instrument affects the treatment trend. Its direct effect on the untreated outcome is constant across time, so it cancels in the trend contrast. The treatment effect varies with the two observed covariates.

## Study design and data source

- **Motivation and references.** Zhao and Cui (2025), [A semiparametric instrumented difference-in-differences approach to policy learning](https://doi.org/10.1093/biomet/asaf043), Section 6, and the [authors’ simulation](https://github.com/panzhaooo/policy-learning-instrumented-DiD/blob/11f92f2c29316810531935985a981b567b8abab5/simulation/main.R). The simulation laws match the main design. The scalar target is the population mean of the conditional effect used in the policy problem.
- **Population and sampling.** Draw independent individuals and retain one time period for each. The main design uses 5,000 rows. The second configuration uses 1,000 rows from the same law.

## DAG and identification

- **Variables and causal structure.** Each period-specific latent variable affects its period’s treatment and outcome. The graph shows both period-specific mechanisms and the time indicator that selects each row’s observed fields.
- **DAG edges.** `X -> A0, X -> A1, X -> Y0, X -> Y1, Z -> A0, Z -> A1, Z -> Y0, Z -> Y1, U0 -> A0, U1 -> A1, U0 -> Y0, U1 -> Y1, A0 -> Y0, A1 -> Y1, A0 -> A, A1 -> A, T -> A, Y0 -> Y, Y1 -> Y, T -> Y`
- **Assumptions.** Consistency and independent repeated cross-sections apply. The instrument and time indicators are independent of the covariates and latent draws. The conditional treatment effect is stable across time and depends only on X. The treatment trend contrast is nonzero at finite X, but it can be small in the tails. The direct instrument terms cancel on the untreated trend scale.

```mermaid
flowchart LR
  X["X (observed covariates)"]
  Z["Z (instrument)"]
  T["T (time)"]
  U0["U0 (latent baseline cause)"]
  U1["U1 (latent follow-up cause)"]
  A0["A0 (baseline treatment)"]
  A1["A1 (follow-up treatment)"]
  Y0["Y0 (baseline outcome)"]
  Y1["Y1 (follow-up outcome)"]
  A["A (observed treatment)"]
  Y["Y (observed outcome)"]
  X --> A0
  X --> A1
  X --> Y0
  X --> Y1
  Z --> A0
  Z --> A1
  Z --> Y0
  Z --> Y1
  U0 --> A0
  U1 --> A1
  U0 --> Y0
  U1 --> Y1
  A0 --> Y0
  A1 --> Y1
  A0 --> A
  A1 --> A
  T --> A
  Y0 --> Y
  Y1 --> Y
  T --> Y
```

## Variables and data-generating process

- **Variables and observed input.** Supply `X1`, `X2`, `Z`, `T`, `A` and `Y`. The estimator sees only the period indexed by `T` for each individual.
- **Draw order and scenarios.** Draw covariates, instrument, time and two independent bridge variables. Draw the two treatments conditionally independently, then draw the independent outcome errors and retain the observed period. Both configurations use the same coefficients and distributions below and target the population ATE of −5. The Python generator uses `section6_main` at 5,000 rows. The NumPy generator uses `source_section6_ate_target` at 1,000 rows.

### Structural equations

- **Structural parents.** `X -> A0, X -> A1, X -> Y0, X -> Y1, Z -> A0, Z -> A1, Z -> Y0, Z -> Y1, U0 -> A0, U1 -> A1, U0 -> Y0, U1 -> Y1, A0 -> Y0, A1 -> Y1, A0 -> A, A1 -> A, T -> A, Y0 -> Y, Y1 -> Y, T -> Y`

```math
\begin{aligned}
X_1,X_2\overset{\mathrm{iid}}{\sim}\mathcal N(0,1),\qquad
Z,T\overset{\mathrm{iid}}{\sim}\mathrm{Bernoulli}(1/2)\\
B_t\sim\mathrm{Uniform}(0,1),\quad U_t=2\log\tan(\pi B_t/2),\quad t=0,1\\
f_U(u)=\frac{1}{2\pi\cosh(u/2)},\qquad q(v)=\{1+\exp(-v)\}^{-1}\\
s(X)=1.5X_1+2X_2-0.5\\
p_0=q(2-7Z+0.2U_0+2X_1),\qquad
p_1=q(-1.5+5Z-0.15U_1+1.5X_2)\\
A_t\mid X,Z,U_t\sim\mathrm{Bernoulli}(p_t),\qquad
\epsilon_t\overset{\mathrm{iid}}{\sim}\mathcal N(0,1)\\
Y_0=200+10[A_0s(X)+0.5U_0+2Z+1.5X_1+2X_2]+\epsilon_0\\
Y_1=240+10[A_1s(X)+0.5U_1+2Z+2X_1+1.5X_2]+\epsilon_1\\
A=(1-T)A_0+TA_1,\qquad Y=(1-T)Y_0+TY_1.
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`X=(X_1,X_2),Z,T`$ | Covariates, instrument and observed period | The covariates are independent standard normals. Both indicators have probability 0.5 independently. |
| $`t,B_t,U_t,f_U,u,\pi`$ | Period, uniform draw, bridge confounder, density and constant | Two independent bridge draws with shape 0.5, supported on the real line. Redraw an exact machine zero of the uniform variate. |
| $`q,v,p_t,A_t`$ | Logistic function, its argument, treatment probability and treatment | All coefficients are shown in the equations. Draw treatments independently given their parents. |
| $`s,Y_t,\epsilon_t`$ | Effect function, period outcome and error | Outcome intercepts 200 and 240, slope multiplier 10. Outcome innovations are independent of each other and of all other draws. |
| $`A,Y`$ | Observed treatment and outcome | Binary treatment indicator and continuous outcome, both selected by T. |

## Data-generating process and estimand

- **Estimand.** ATE. $`\mathbb E[Y_t(1)-Y_t(0)]`$ at either period over the entire standard-normal covariate population in outcome units.
- **Truth check.** Changing treatment in either conditional outcome mean gives $`10s(X)=15X_1+20X_2-5`$. Averaging over the two centered covariates gives −5.

## Benchmark comparison

- **Output and comparator.** Compare an instrumented DiD estimator based on the integrated conditional Wald contrast with the same ratio computed from unadjusted observed cell means. The adjusted method fits outcome and treatment regressions given instrument, time and covariates, forms the two trend contrasts and averages their ratio over observed covariates.
- **Scoring and replication.** Use 1,000 proposed replicate tables at each of the two row counts and identical inputs across methods. Report bias and RMSE among finite point estimates and the fraction of all attempts with a missing or invalid estimate. For 95% intervals, report coverage and length among valid intervals along with the interval failure fraction.

## Materials and access

- **Public materials.** The repository contains the [simulation generator](../../../../dgp-submissions/registry/generators/did-zhao-cui-2025-bridge-iv-v1.py) and [package](../../../../dgp-submissions/incoming/did-zhao-cui-2025-bridge-iv-v1.zip); [second implementation generator](../../../../dgp-submissions/registry/generators/did-zhao-cui-2025-instrumented-v1.py) and [package](../../../../dgp-submissions/incoming/did-zhao-cui-2025-instrumented-v1.zip).
- **Reproduction and protected materials.** Load `scenarios[].parameters` for the 5,000-row setting from the [configuration](../../../../dgp-submissions/registry/drafts/did-zhao-cui-2025-bridge-iv-v1.json) and call its generator twice with `n=5000, seed=123`. Load `scenarios[].parameters` for the 1,000-row setting from the [configuration](../../../../dgp-submissions/registry/drafts/did-zhao-cui-2025-instrumented-v1.json) and call its generator twice with `n=1000, seed=123`. Compare all columns on rerun and use the calculation above to check the target. The seed is for this reproduction check.
