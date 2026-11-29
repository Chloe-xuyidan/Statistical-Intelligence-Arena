# Rerandomized experiments with a noisy analysis covariate

## Research question

- **Primary domain.** `ate`
- **Keywords.** Rerandomization; Covariate balance; Measurement error; Dependent assignment
- **Question and intended use.** How do effect estimates and intervals behave when the experimental designer rerandomizes on a stronger covariate than the one available to analysts? This is a candidate for evaluation.
- **Behavior under test.** Balance is enforced on the unexported design covariate. The noisy observed proxy limits subsequent adjustment. Ordinary independent Bernoulli assignment calculations do not reproduce the table-level design.

## Study design and data source

- **Motivation and references.** Li, X., and Ding, P. (2020). Rerandomization and regression adjustment. Journal of the Royal Statistical Society Series B: Statistical Methodology, 82(1), 241–268. DOI 10.1111/rssb.12353. Example 1 of §4.3.1, Eq. (19), journal pp. 252–253, Figure 1(b). Section 2 defines rerandomization. Use the source rho-zero scenario. Each table draws a fresh population and applies one accepted assignment instead of repeating assignments on a fixed population. A constant unit effect makes the population and finite-population contrasts equal. [Rerandomization and regression adjustment](https://doi.org/10.1111/rssb.12353) · [Simulation equations](https://escholarship.org/content/qt9327f9gj/qt9327f9gj.pdf#page=13)
- **Population and sampling.** A table contains independently drawn synthetic units followed by a joint treatment assignment. The source size is 1,000. The local generator supports even sizes of at least 128.

## DAG and identification

- **Variables and causal structure.** Nodes summarize table-level vectors. The unobserved design covariate X_latent affects the observed proxy X, the joint balance filter for A and the outcome Y. The intervention changes Y.
- **DAG edges.** `X_latent -> X, X_latent -> A, X_latent -> Y, A -> Y`
- **Assumptions.** The assignment is uniform on the accepted complete allocations conditional on the design vector. Equal arm sizes and arm-symmetric acceptance give each unit a marginal assignment probability of one half conditional on the drawn finite population. The table-level assignment need not be independent across rows. Assume consistency and no interference.

```mermaid
flowchart LR
  X_latent["X_latent (design covariate)"]
  X["X (observed analysis proxy)"]
  A["A (accepted treatment assignment)"]
  Y["Y (continuous outcome)"]
  X_latent --> X
  X_latent --> A
  X_latent --> Y
  A --> Y
```

## Variables and data-generating process

- **Variables and observed input.** One row per person. The analyst receives `X1`, the observed real proxy, binary treatment and real `Y`. The confidential design variable and trial allocations rejected by the balance rule are internal. The treatment drawn as $A$ is exported as the column `T`.
- **Draw order and scenarios.** Draw the covariates and potential outcomes, then repeatedly propose independent uniform half-size subsets until an allocation passes the design rule. The implementation reports a failure after 100,000 rejected proposals rather than relaxing the threshold. Each call generates one table from a local seeded random-number stream. The review run uses 1000 rows.

### Structural equations

- **Structural parents.** `X_latent -> X, X_latent -> A, X_latent -> Y, A -> Y`

```math
\begin{aligned}
X_{\mathrm{latent},i},\,\epsilon_{X,i},\,\epsilon_{Y,i}
 &\stackrel{\mathrm{ind}}{\sim}\mathcal{N}(0,1),\qquad{} X_i=X_{\mathrm{latent},i}+\epsilon_{X,i},\\
Y_i(0)&=2X_{\mathrm{latent},i}+\rho\epsilon_{X,i}+\sqrt{1-\rho^2}\,\epsilon_{Y,i},\\
Y_i(1)&=Y_i(0)+1, \qquad{} \rho=0,\qquad{} n_0=n_1=n/2,\\
\bar X_{\mathrm{latent},a}(S)&=\frac{1}{n_a}\sum_{i:\mathbf{1}\{i\in S\}=a}X_{\mathrm{latent},i},\\
M(S)&=\frac{\{\bar X_{\mathrm{latent},1}(S)-\bar X_{\mathrm{latent},0}(S)\}^2}
  {(1/n_1+1/n_0)s_X^2},\qquad{} c=F^{-1}_{\chi_1^2}(0.001),\\
S&\sim\mathrm{Uniform}\bigl(\{s\subseteq\{1,\ldots,n\}:\#s=n/2,\ M(s)\le c\}\bigr),\\
A_i&=\mathbf{1}\{i\in S\},\qquad{} Y_i=Y_i(A_i).
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $i,a,n,n_0,n_1$ | Unit index, arm index and group sizes | $a=0,1$, $i=1,\ldots,n$, and $n_0=n_1=n/2$. Source $n=1000$. |
| $X_{\mathrm{latent},i},X_i$ | True baseline and noisy proxy | The true baseline is standard normal. $X_i=X_{\mathrm{latent},i}+\epsilon_{X,i}$ is X1. |
| $\epsilon_{X,i},\epsilon_{Y,i},\rho$ | Measurement noise, outcome noise and correlation coefficient | Independent standard normals for the two noise terms and the baseline. The selected source coefficient $\rho$ is zero. |
| $s,S,A_i$ | Candidate and accepted index sets, observed treatment | Draw uniformly among acceptable subsets of size $n/2$. Map $A_i$ to T. |
| $\bar X_{\mathrm{latent},a}(S),s_X^2$ | Arm mean and overall sample variance of the design variable | The arm mean uses the treated set and its complement. $s_X^2$ uses divisor $n-1$. |
| $M,c,F_{\chi_1^2}$ | Squared Mahalanobis imbalance, threshold and chi-square CDF | $M$ is the mean gap squared divided by its complete-randomization variance. $c$ is the 0.001 quantile of chi-square with one degree of freedom. |
| $Y_i(a),Y_i$ | Potential and observed real outcomes | $Y_i(a)=2X_{\mathrm{latent},i}+\epsilon_{Y,i}+a$ at $\rho=0$. Export the selected outcome as Y. |

## Data-generating process and estimand

- **Estimand.** Population average treatment effect (PATE), $E[Y_i(1)-Y_i(0)]$. The source's finite-population average also equals this constant for each realized table.
- **Truth check.** Subtract the conditional potential outcomes, which differ by one for every unit. Independently recompute the observed covariate, observed outcome, treated count and chi-square cutoff from the original random draws.

## Benchmark comparison

- **Output and comparator.** Each method returns an estimate and nominal 95% interval using the stated observed columns. Compare the unadjusted difference in means and a linear adjustment using only the analyst's observed proxy. Assess interval calibration under rerandomization and label any complete-randomization variance formula used as a working comparator.
- **Scoring and replication.** For the proposed evaluation, attempt 1,000 independently seeded replicate tables of the selected scenario, using common tables for every method. Score signed bias and RMSE against the declared target. For nominal 95% intervals, also report empirical coverage and mean length among valid runs. Report failed, nonfinite or invalid runs over all attempts separately, with the reasons for exclusions. Keep evaluation assignments and the scoring truth separate from estimator inputs.

## Materials and access

- **Public materials.** The source and its supplement are linked under Study design and data source. Their stated sharing terms apply. The implementation was written separately with AI assistance.
- **Reproduction and protected materials.** The matching review package `ate-li-ding-2020-rerandomization-v1.zip` contains the full generator, configuration, schema, reference calculation, verification code and execution evidence. From the supplied student reference package, a reviewer can run `python collect.py check <extracted-case> --run --n 1000` using the private check's seed and the dependencies in `requirements.txt`. The public coefficients below are source settings. Any protected evaluation fixtures, release seeds, calibration overrides and result tables belong in private review.
