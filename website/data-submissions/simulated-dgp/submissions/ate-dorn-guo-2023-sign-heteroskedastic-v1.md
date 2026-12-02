# Sign-driven heteroskedastic responses under observational assignment

## Research question

- **Primary domain.** `ate`
- **Keywords.** Discontinuous conditional mean; Heteroskedasticity; Degenerate conditional variance; Sharp null
- **Question and intended use.** Can marginal-effect estimation remain calibrated when the observed outcome has discontinuous conditional means and vanishing conditional variance in a part of the covariate space? This is a candidate for evaluation.
- **Behavior under test.** The outcome and noise scale jump at sign changes. The conditional outcome is deterministic in one sign region even though treatment is stochastic throughout the covariate support.

## Study design and data source

- **Motivation and references.** Dorn, J., and Guo, K. (2023). Sharp Sensitivity Analysis for Inverse Propensity Weighting via Quantile Balancing. Journal of the American Statistical Association, 118(544), 2645–2657. DOI 10.1080/01621459.2022.2069572. DGP2 in §5.1, Eq. (30), article p. 2653 and manuscript PDF p. 13. The 2024 published correction supplies the scale used here. Use the corrected observed law and specify an unconfounded potential-outcome completion with a common disturbance. The original comparison uses a sensitivity region at $`\Lambda=2`$. The point PATE is for the stated completion. [Sharp Sensitivity Analysis for Inverse Propensity Weighting via Quantile Balancing](https://doi.org/10.1080/01621459.2022.2069572) · [Simulation equations](https://arxiv.org/pdf/2102.04543#page=13) · [Published correction](https://doi.org/10.1080/01621459.2024.2402959)
- **Population and sampling.** Each individual has five independent uniform features. The covariate cube bounds the treatment index. Draw rows independently.

## DAG and identification

- **Variables and causal structure.** X affects assignment A and both the location and scale of Y. The chosen potential-outcome completion has no causal arrow from A to Y.
- **DAG edges.** `X -> A, X -> Y`
- **Assumptions.** The outcome disturbance is drawn independently of X and A. Conditional exchangeability, consistency, no interference and bounded propensity overlap identify the population effect under this completion. The source's sensitivity model permits further confounding.

```mermaid
flowchart LR
  X["X (uniform baseline covariates)"]
  A["A (treatment assignment)"]
  Y["Y (continuous response)"]
  X --> A
  X --> Y
```

## Variables and data-generating process

- **Variables and observed input.** One row per subject. `X1` through `X5` are continuous uniform features, treatment is binary, and `Y` is real. Only the observed response and covariates enter the estimator. The treatment drawn as $A$ is exported as the column `T`.
- **Draw order and scenarios.** Draw the uniform features, then Bernoulli treatment and independent Gaussian noise. Evaluate the corrected sign-based conditional mean and scale in the common response equation. Each call generates one table from a local seeded random-number stream. The review run uses 1000 rows.

### Structural equations

- **Structural parents.** `X -> A, X -> Y`

```math
\begin{aligned}
X_{ij}&\overset{\mathrm{iid}}{\sim}\mathrm{Uniform}(-1,1),\quad{} j=1,\ldots,5,\\
e(X_i)&=\{1+\exp[-(X_{i1}+\cdots+X_{i5})/\sqrt{5}]\}^{-1},
& A_i\mid X_i&\sim\mathrm{Bernoulli}\{e(X_i)\},\\
\mu(X_i)&=1.5\,\mathrm{sign}(X_{i1})+\mathrm{sign}(X_{i2}),\\
\sigma(X_i)&=\{2+\mathrm{sign}(X_{i3})+\mathrm{sign}(X_{i4})\}/2,\\
\epsilon_{Y,i}&\sim\mathcal{N}(0,1),\quad{} \epsilon_{Y,i}\perp(X_i,A_i),\\
Y_i&=\mu(X_i)+\sigma(X_i)\epsilon_{Y,i},&
Y_i(1)&=Y_i(0)=Y_i.
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $i,j,X_i,X_{ij}$ | Individual, feature and covariate vector or entry | Five independent uniforms on $[-1,1]$, observed as X1 through X5. |
| $e(X_i),A_i$ | Propensity and observed treatment | The log odds are the sum of the five features divided by $\sqrt{5}$. Map the Bernoulli assignment to T. |
| $\mathrm{sign},\mu,\sigma$ | Sign function, conditional location and corrected standard deviation | Use signs −1, 0 and 1 for negative, zero and positive arguments. $\mu=1.5\mathrm{sign}(X_1)+\mathrm{sign}(X_2)$. $\sigma=(2+\mathrm{sign}(X_3)+\mathrm{sign}(X_4))/2$. |
| $\epsilon_{Y,i},Y_i,Y_i(1),Y_i(0)$ | Outcome disturbance and responses | Independent standard normal multiplied by the corrected scale. At zero scale the response equals the location. Use the same response in both arms. |

## Data-generating process and estimand

- **Estimand.** Population average treatment effect (PATE), $E[Y_i(1)-Y_i(0)]$ for the specified unconfounded structural completion.
- **Truth check.** The conditional means coincide. Averaging the four sign cells of X1 and X2 gives zero for each arm mean. Check the contrast via sign-cell integration and independently replay the outcome, including the zero-scale rows.

## Benchmark comparison

- **Output and comparator.** Each method returns an estimate and nominal 95% interval using the stated observed columns. Use cross-fitted AIPW with estimated arm means and propensity as a point-effect baseline. A flexible outcome comparator can include interactions with sign-based basis terms.
- **Scoring and replication.** For the proposed evaluation, attempt 1,000 independently seeded replicate tables of the selected scenario, using common tables for every method. Score signed bias and RMSE against the declared target. For nominal 95% intervals, also report empirical coverage and mean length among valid runs. Report failed, nonfinite or invalid runs over all attempts separately, with the reasons for exclusions. Keep evaluation assignments and the scoring truth separate from estimator inputs.

## Materials and access

- **Public materials.** The source and its supplement are linked under Study design and data source. Their stated sharing terms apply. The implementation was written separately with AI assistance.
- **Reproduction and protected materials.** The matching review package `ate-dorn-guo-2023-sign-heteroskedastic-v1.zip` contains the full generator, configuration, schema, reference calculation, verification code and execution evidence. From the supplied student reference package, a reviewer can run `python collect.py check <extracted-case> --run --n 1000` using the private check's seed and the dependencies in `requirements.txt`. The public coefficients below are source settings. Any protected evaluation fixtures, release seeds, calibration overrides and result tables belong in private review.
