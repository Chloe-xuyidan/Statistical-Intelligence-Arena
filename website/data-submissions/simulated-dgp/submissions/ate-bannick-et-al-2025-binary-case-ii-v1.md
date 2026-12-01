# Nonlinear binary risks with a two-to-one randomized allocation

## Research question

- **Primary domain.** `ate`
- **Keywords.** Binary outcomes; Unequal allocation; Nonlinearity; Model misspecification
- **Question and intended use.** How much precision can adjustment recover for a risk difference when the two response surfaces have different nonlinear forms and one arm is smaller? This is a candidate for evaluation.
- **Behavior under test.** An interaction-heavy logistic risk and a quadratic probability produce different types of misspecification for working logistic regressions.

## Study design and data source

- **Motivation and references.** Bannick, M. S., Shao, J., Liu, J., Du, Y., Yi, Y., and Ye, T. (2025). A general form of covariate adjustment in clinical trials under covariate-adaptive randomization. Biometrika, 112(3), asaf029. DOI 10.1093/biomet/asaf029. Section 6, Case II, author manuscript PDF pp. 12–13, using the simple-randomization option and the contrast from original arm 1 to arm 2. Select simple randomization from the source options. Recode source arm 1 as 0 and arm 2 as 1. Generate the observed Bernoulli outcome using the assigned arm's marginal risk. [A general form of covariate adjustment in clinical trials under covariate-adaptive randomization](https://doi.org/10.1093/biomet/asaf029) · [Simulation equations](https://arxiv.org/pdf/2306.10213#page=12)
- **Population and sampling.** One person per row, with independent features and assignments under simple randomization. The source reports simulation results at $`n=1,000`$. Allocation probabilities are 2/3 for source arm 1 and 1/3 for source arm 2.

## DAG and identification

- **Variables and causal structure.** The covariate vector X, including its binary component, enters the two response risks. Randomized treatment A has no baseline parents. The observed risk depends on A.
- **DAG edges.** `X -> Y, A -> Y`
- **Assumptions.** Simple randomization is independent of the four covariates and the potential responses. Both arms have nonzero allocation probability. Assume consistency and no interference. Only the marginal response probabilities in each arm are needed for PATE.

```mermaid
flowchart LR
  X["X (baseline covariates)"]
  A["A (randomized treatment)"]
  Y["Y (binary response)"]
  X --> Y
  A --> Y
```

## Variables and data-generating process

- **Variables and observed input.** One row per randomized person. `X1` to `X3` are real on the source bounded interval and `X4` is binary. Treatment and outcome `Y` are binary. The treatment drawn as $A$ is exported as the column `T`.
- **Draw order and scenarios.** Draw three continuous predictors and the independent binary modifier. Assign the arm by simple randomization and generate a Bernoulli outcome with its conditional risk. Each call generates one table from a local seeded random-number stream. The review run uses 1000 rows.

### Structural equations

- **Structural parents.** `X -> Y, A -> Y`

```math
\begin{aligned}
X_{i1},X_{i2},X_{i3}&\stackrel{\mathrm{ind}}{\sim}\mathrm{Uniform}(-5,5),
& X_{i4}&\sim\mathrm{Bernoulli}(0.5),\\
g(u)&=\{1+\exp(-u)\}^{-1},
& A_i&\sim\mathrm{Bernoulli}(1/3),\quad{} A_i\perp X_i,\\
\mu_0(X_i)&=g\bigl\{0.2-0.5X_{i1}+0.5X_{i2}+X_{i3}+0.2X_{i4}
       +X_{i1}(X_{i2}+X_{i3})\\
       &\quad{}-0.2X_{i1}^2X_{i4}-0.02X_{i1}^2(1-X_{i4})\bigr\},\\
\mu_1(X_i)&=1-0.02(X_{i1}^2+X_{i2}^2),
&Y_i\mid (X_i,A_i=a)&\sim\mathrm{Bernoulli}\{\mu_a(X_i)\}.
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $i,a,X_i,X_{ij}$ | Participant, arm and covariate vector and entries | $a=0$ denotes paper arm 1 and $a=1$ paper arm 2. X1–X3 are independent uniforms on $[-5,5]$ and X4 is independent Bernoulli with probability 0.5. |
| $g,u$ | Logistic link and argument | $g(u)=(1+\exp(-u))^{-1}$. |
| $A_i$ | Simple randomized treatment | Independent Bernoulli with probability 1/3. Export as T. |
| $\mu_0,\mu_1,\mu_a$ | The two source risks and their selection by arm | The logistic risk is fully expanded above with intercept 0.2, linear and interaction terms and a quadratic penalty depending on X4. The other risk is $1-0.02(X_{i1}^2+X_{i2}^2)$. |
| $Y_i$ | Observed binary outcome | Draw the Bernoulli response with the risk for the assigned arm. |

## Data-generating process and estimand

- **Estimand.** Population average treatment effect (PATE), the marginal risk difference $E[\mu_1(X)-\mu_0(X)]$, original arm 2 minus original arm 1.
- **Truth check.** Integrate the quadratic risk analytically using $E[X_{ij}^2]=25/3$. Integrate the logistic risk over three uniform variables and the two equally probable values of X4. An independent check analytically integrates over X3 using the logistic antiderivative before two-dimensional quadrature.

## Benchmark comparison

- **Output and comparator.** Each method returns an estimate and nominal 95% interval using the stated observed columns. Use the unadjusted arm-risk difference as the baseline. Compare covariate-adjusted AIPW using the randomized allocation probability and arm-wise working logistic regressions.
- **Scoring and replication.** For the proposed evaluation, attempt 1,000 independently seeded replicate tables of the selected scenario, using common tables for every method. Score signed bias and RMSE against the declared target. For nominal 95% intervals, also report empirical coverage and mean length among valid runs. Report failed, nonfinite or invalid runs over all attempts separately, with the reasons for exclusions. Keep evaluation assignments and the scoring truth separate from estimator inputs.

## Materials and access

- **Public materials.** The source and its supplement are linked under Study design and data source. Their stated sharing terms apply. The implementation was written separately with AI assistance.
- **Reproduction and protected materials.** The matching review package `ate-bannick-et-al-2025-binary-case-ii-v1.zip` contains the full generator, configuration, schema, reference calculation, verification code and execution evidence. From the supplied student reference package, a reviewer can run `python collect.py check <extracted-case> --run --n 1000` using the private check's seed and the dependencies in `requirements.txt`. The public coefficients below are source settings. Any protected evaluation fixtures, release seeds, calibration overrides and result tables belong in private review.
