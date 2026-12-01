# Sample-average treatment effects with leverage-dependent finite populations

## Research question

- **Primary domain.** `ate`
- **Keywords.** High-dimensional covariates; Leverage scores; Complete randomization; Finite-population inference
- **Question and intended use.** How reliable is covariate adjustment for a finite-population treatment contrast when the response is constructed from high-dimensional leverage scores? This is a candidate for evaluation.
- **Behavior under test.** The source constructs a nonlinear residual from all rows of the realized design matrix. Case-level scientific review is needed to approve this design-aware SATE track and the information available to competing methods.

## Study design and data source

- **Motivation and references.** Lei, L., and Ding, P. (2021). Regression adjustment in completely randomized experiments with a diverging number of covariates. Biometrika, 108(4), 815–828. DOI 10.1093/biomet/asaa103. The leverage construction is Eq. (16) in §4.4 and Figure 2, with the projection argument in supplementary §C.2, PDF p. 44. Section 4 gives the simulation setup. Draw one fresh finite population per table and perform one complete assignment on it. The source repeats assignments within each fixed population. Use 45 columns as in the 2,000-unit gamma-one-half scenario and hold this dimension fixed for alternate smoke sizes. [Regression adjustment in completely randomized experiments with a diverging number of covariates](https://doi.org/10.1093/biomet/asaa103) · [Simulation equations](https://arxiv.org/pdf/1806.07585#page=10)
- **Population and sampling.** A table is a realized finite population. Raw features have independent Student t draws, but centering and the leverage residual couple units through the full design matrix. The fraction treated is one fifth. Use $`n=2,000`$ and $`p=45`$ for the source scenario.

## DAG and identification

- **Variables and causal structure.** The nodes summarize entire vectors or matrices. The observed centered design X determines the leverage residual used in Y. Complete assignment A is independent of X. Treatment selects a different multiple of the residual.
- **DAG edges.** `X -> Y, A -> Y`
- **Assumptions.** Use uniform complete randomization conditional on the fixed population. The centered feature matrix has full column rank and the leverage projection leaves a nonzero residual. Assume consistency and no interference in treatment. The outcome construction depends on the full baseline matrix. Given the construction and full X, the paired outcomes are reconstructible. Review whether the proposed evaluation should admit this information structure.

```mermaid
flowchart LR
  X["X (centered covariate matrix)"]
  A["A (complete treatment assignment)"]
  Y["Y (continuous outcomes)"]
  X --> Y
  A --> Y
```

## Variables and data-generating process

- **Variables and observed input.** One row per randomized unit. The complete table contains `X1` to `X45`, binary treatment and real `Y`. Leverage scores, residuals and paired potential outcomes are internal columns. The treatment drawn as $A$ is exported as the column `T`.
- **Draw order and scenarios.** Draw and center the raw Student matrix. Form the leverage projection and residualize its diagonal on the centered features and an intercept. Scale the residual and partition units by complete randomization. Each call generates one table from a local seeded random-number stream. The review run uses 2000 rows.

### Structural equations

- **Structural parents.** `X -> Y, A -> Y`

```math
\begin{aligned}
Z_{ij}&\overset{\mathrm{iid}}{\sim}t_2,\qquad{}
X_{ij}=Z_{ij}-n^{-1}\sum_{\ell=1}^n Z_{\ell j},\qquad{} p=\lceil 2000^{1/2}\rceil=45,\\
H&=X(X^\top X)^{-1}X^\top,\qquad{}
h_i=H_{ii},\qquad{} \bar h=n^{-1}\sum_{i=1}^n h_i,\\
r&=(I_n-H)(h-\bar h\mathbf{1}_n),\qquad{}
\epsilon_Y=\frac{r}{(r^\top r/n)^{1/2}},\\
Y_i(a)&=(1+a)\epsilon_{Y,i},\qquad{}
k=\lfloor n/5\rfloor,\quad{} S\sim\mathrm{Uniform}\bigl(\{s\subseteq\{1,\ldots,n\}:\#s=k\}\bigr),\\
A_i&=\mathbf{1}\{i\in S\},\qquad{} Y_i=Y_i(A_i).
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $i,j,\ell,n,p,a$ | Unit, feature, summation index, dimensions and arm | $n=2000$ and $p=\lceil n^{1/2}\rceil=45$ at the source design. The implementation keeps $p=45$ and requires $n\ge p+2$. |
| $Z_{ij},t_2,X_{ij},X$ | Raw draw, Student law, centered entry and design matrix | Independent Student draws with 2 degrees of freedom. Center each column using all $n$ rows. Only X is observed. |
| $H,h_i,h,\bar h,I_n,\mathbf{1}_n$ | Hat matrix, diagonal entry and vector, diagonal mean, identity and ones | $H=X(X^\top X)^{-1}X^\top$ is computed by orthogonal QR, with $h_i=H_{ii}$. |
| $r,\epsilon_Y,\epsilon_{Y,i}$ | Leverage residual and scaled vector and entry | Subtract its intercept and covariate projection. Normalize the positive-oriented residual to mean square one. This disturbance is deterministic given X. |
| $k,s,S,A_i$ | Treated count, candidate and realized set, and treatment | Draw a uniform subset of size $k=\lfloor n/5\rfloor$, independent of X. Map its indicator to T. |
| $Y_i(a),Y_i$ | Paired and observed outcomes | $Y_i(0)=\epsilon_{Y,i}$ and $Y_i(1)=2\epsilon_{Y,i}$. Export only the selected arm as Y. |

## Data-generating process and estimand

- **Estimand.** Sample average treatment effect (SATE), $n^{-1}\sum_i[Y_i(1)-Y_i(0)]$ within the realized finite population. Treat this as a design-based SATE candidate pending the maintainer's eligibility decision.
- **Truth check.** The contrast equals the mean of $\epsilon_Y$, which is zero because the residual is orthogonal to the intercept. The verifier independently uses a pseudoinverse and an explicit affine regression to reconstruct the residual and check observed responses, the treated count and the implied SATE.

## Benchmark comparison

- **Output and comparator.** Each method returns an estimate and nominal 95% interval using the stated observed columns. Use a finite-population difference in means with a Neyman variance estimate as the baseline. A design-aware comparator can use debiased covariate adjustment from the source. Define method access and acceptance of the SATE task before running a benchmark comparison.
- **Scoring and replication.** For the proposed evaluation, attempt 1,000 independently seeded replicate tables of the selected scenario, using common tables for every method. Score signed bias and RMSE against the declared target. For nominal 95% intervals, also report empirical coverage and mean length among valid runs. Report failed, nonfinite or invalid runs over all attempts separately, with the reasons for exclusions. Keep evaluation assignments and the scoring truth separate from estimator inputs.

## Materials and access

- **Public materials.** The source and its supplement are linked under Study design and data source. Their stated sharing terms apply. The implementation was written separately with AI assistance.
- **Reproduction and protected materials.** The matching review package `ate-lei-ding-2021-leverage-residual-v1.zip` contains the full generator, configuration, schema, reference calculation, verification code and execution evidence. From the supplied student reference package, a reviewer can run `python collect.py check <extracted-case> --run --n 2000` using the private check's seed and the dependencies in `requirements.txt`. The public coefficients below are source settings. Any protected evaluation fixtures, release seeds, calibration overrides and result tables belong in private review.
