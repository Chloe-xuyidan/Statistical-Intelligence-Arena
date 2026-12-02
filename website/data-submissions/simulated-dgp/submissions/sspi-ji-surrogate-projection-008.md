# Prediction-assisted linear projection with nonlinear effect modification

## Research question

- **Primary domain.** semi_supervised
- **Keywords.** Interactions; Nonlinearity; Surrogate prediction
- **Question and intended use.** Estimate the coefficient of $X_1$ in the population least-squares projection of $Y$ on $X$ with an intercept in a candidate StatArena evaluation design.
- **Behavior under test.** Assess whether score-based adjustment improves inference for a projection slope under nonlinear effect modification.

## Study design and data source

- **Motivation and references.** Wenlong Ji, Lihua Lei and Tijana Zrnic (2026). [Predictions as surrogates: Revisiting surrogate outcomes in the age of AI](https://doi.org/10.1093/biomet/asag053). Biometrika, article asag053. Equations checked in author preprint arXiv:2501.09731v2. Appendix E.2, linear regression specification and Figure 9, preprint pp. 42–43. [Journal article](https://doi.org/10.1093/biomet/asag053) · [Version used](https://arxiv.org/pdf/2501.09731v2)
- **Population and sampling.** The two independent groups come from the same population and have fixed sample counts. The labeling rule uses the row order and is independent of covariates and outcomes. The source-based reference design has 2,000 labeled and 10,000 unlabeled units. The private configuration fixes the run settings.
- **Adaptations.** Rename the paper’s auxiliary feature vector A and prediction Y-hat to S and P. Use the source label and unlabeled counts with explicit outcome masking. Use the population moment identity in place of the paper’s Monte Carlo reference. The slope is unchanged by including an intercept since E[X]=0.

## DAG and identification

- **Variables and causal structure.** The arrows encode the sampling and measurement process. O denotes the masked output field(s).
- **DAG edges.** `Z -> X, Z -> S, S -> P, P -> Y, Y -> O, R -> O, X -> Y`
- **Assumptions.** The label indicator is fixed by position, so both groups share the same population. Feature-only and label-bearing units are independent conditional on any fixed population-level draw.

## Variables and data-generating process

- **Variables and observed input.** The estimator receives `X1`, `X2`, `X3`, `X4`, `X5`, `P`, `Y_obs`, `R`. An unavailable value in Y is encoded as zero alongside R=0. Always apply R when interpreting the masked field. P is produced by the fixed synthetic surrogate equation before label assignment. Any further fitted adjustment uses training folds with held-out scoring.
- **Draw order and scenarios.** Draw the variables in the equation order. There is one registered scenario with fixed settings. The run seed is a deterministic function of the replicate index.

### Structural equations

- **Structural parents.** `Z -> X, Z -> S, S -> P, P -> Y, Y -> O, R -> O, X -> Y`

```math
\begin{aligned}
Z_i,\xi_i,\nu_i\overset{\mathrm{ind}}{\sim}N_5(0,I_5),\quad X_i=Z_i+\xi_i,\ S_i=Z_i+\nu_i ,\\
P_i=S_{i1}+\sin(S_{i2})+S_{i3}S_{i4}+\eta_i,\quad (\eta_i,e_i)\sim N_2(0,I_2) ,\\
Y_i=X_i^\top\gamma+\sin(P_i)+P_i\mathrm{tanh}(X_{i2})+e_i,\quad \gamma=(1,-1,1,0,0)^\top ,\\
n_L=\max(1,\min(n-1,\lfloor n\lambda\rfloor)),\quad R_i=\mathbf{1}\{i\le n_L\} ,\\
Y_{i,\mathrm{obs}}=R_i Y_i.
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $i,n$ | Row index and number of rows | One row per independent unit. n counts the two samples together. |
| $Z_i,\xi_i,\nu_i$ | Latent Gaussian vectors | Independent standard Gaussian vectors. |
| $X_i,S_i$ | Baseline and auxiliary features | Only X is observed. The auxiliary vector is used to generate P. |
| $P_i,\eta_i,e_i$ | Predicted score and innovations | P is available for every unit. Both unit noises are independent of the feature vectors. |
| $Y_i,\gamma$ | Full response and linear coefficient | The response includes a product of the score and the hyperbolic tangent of the second baseline coordinate. |
| $\lambda,n_L,R_i$ | Label fraction, number of observed labels and label indicator | The private configuration fixes the fraction. R equals one for the first n_L rows and zero for the remainder. |
| $O$ | Output node in the diagram | Collects the masked fields listed below. |
| $Y_{i,\mathrm{obs}}$ | Masked measurement | Column `Y_obs` contains the measured value when R=1. The zero at R=0 is a placeholder. |

## Data-generating process and estimand

- **Estimand.** Linear projection slope. $\theta=\beta_1$, where $(\alpha,\beta)$ minimizes $E[(Y-a-X^\top b)^2]$ over all scalar intercepts $a$ and slope vectors $b$.
- **Truth check.** Gaussian integration by parts gives the slope $1+E[\cos(P)]/2$. The product term has zero covariance with $X_1$. Factor the characteristic function of $P$ and compare Gaussian quadrature with direct integration. Exact case-specific reference values and any fixed query are supplied in the private archive.

## Benchmark comparison

- **Output and comparator.** Report a scalar estimate and a 95% interval where supported. Use the coefficient of X1 in labeled-only ordinary least squares with an intercept as the baseline. Prediction-powered score adjustment with cross-fitting can use features and P for both samples, and computes score corrections on held-out labeled folds. Share the same observed tables and query parameters across methods.
- **Scoring and replication.** Use 1,000 independent attempted tables at the fixed reference settings. Report signed bias and RMSE among valid estimates. Summarize valid intervals by coverage and mean length. Divide the number of covering intervals by all attempts to report coverage accounting for failures. Include counts of failed point estimates and of invalid or missing intervals.

## Materials and access

- **Public materials.** [Journal article](https://doi.org/10.1093/biomet/asag053) · [Version used](https://arxiv.org/pdf/2501.09731v2). Linked papers remain under their publishers' or authors' terms.
- **Reproduction and protected materials.** The maintainer can extract `sspi-ji-surrogate-projection-008.zip`, install `requirements.txt` on Python 3.12, and replay the archived `collect.py check --run` using the recorded smoke settings. The full generator, scenario configuration, run seed schedule, observed smoke sample, reference calculation and manifest accompany the private review package.
