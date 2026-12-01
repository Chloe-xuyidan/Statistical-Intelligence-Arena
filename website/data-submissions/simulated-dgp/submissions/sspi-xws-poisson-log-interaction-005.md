# Semi-supervised count mean with a nonlinear log rate

## Research question

- **Primary domain.** semi_supervised
- **Keywords.** Interactions; Nonlinearity
- **Question and intended use.** Estimate the marginal count mean $E[Y]$ in a candidate StatArena evaluation design.
- **Behavior under test.** Assess inference with discrete outcomes, a nonlinear log-rate and many zero counts.

## Study design and data source

- **Motivation and references.** Zichun Xu, Daniela Witten and Ali Shojaie (2026). [Semiparametrically efficient semi-supervised statistical inference](https://doi.org/10.1093/biomet/asag050). Biometrika, article asag050. Equations checked in author preprint arXiv:2502.17741v2. Section 8.2 setting 1, preprint pp. 20–21. [Journal article](https://doi.org/10.1093/biomet/asag050) · [Version used](https://arxiv.org/pdf/2502.17741v2)
- **Population and sampling.** The two independent groups come from the same population and have fixed sample counts. The labeling rule uses the row order and is independent of covariates and outcomes. The source-based reference design has 1,000 labeled and 9,000 unlabeled units. The private configuration fixes the run settings.
- **Adaptations.** Use one source label fraction and the same independent full-data law in both samples. Represent unmeasured outcomes as zero with an explicit observation flag. Use the marginal count mean in place of the paper’s working GLM coefficient target.

## DAG and identification

- **Variables and causal structure.** The arrows encode the sampling and measurement process. O denotes the masked output field(s).
- **DAG edges.** `X -> Y, Y -> O, R -> O`
- **Assumptions.** The label indicator is fixed by position, so both groups share the same population. Feature-only and label-bearing units are independent conditional on any fixed population-level draw.

## Variables and data-generating process

- **Variables and observed input.** The estimator receives `X1`, `X2`, `Y_obs`, `R`. An unavailable value in Y is encoded as zero alongside R=0. Always apply R when interpreting the masked field. The source design supplies features for every row. Fit any auxiliary prediction within labeled training folds and use held-out scores for inference.
- **Draw order and scenarios.** Draw the variables in the equation order. There is one registered scenario with fixed settings. The run seed is a deterministic function of the replicate index.

### Structural equations

- **Structural parents.** `X -> Y, Y -> O, R -> O`

```math
\begin{aligned}
X_{i1},X_{i2}\overset{\mathrm{ind}}{\sim}U(0,1) ,\\
h(x)=-1.70x_1x_2-6.94x_1x_2^2-1.35x_1^2x_2+2.28x_1^2x_2^2 ,\\
Y_i\mid X_i\sim\operatorname{Poisson}(\exp\{h(X_i)\}) ,\\
n_L=\max(1,\min(n-1,\lfloor n\lambda\rfloor)),\quad R_i=\mathbf{1}\{i\le n_L\} ,\\
Y_{i,\mathrm{obs}}=R_i Y_i.
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $i,n$ | Row index and number of rows | One row per independent unit. n counts the two samples together. |
| $X_i=(X_{i1},X_{i2}),x$ | Baseline covariates and evaluation point | Two independent unit-uniform features. |
| $h$ | Conditional signal | Interaction polynomial in the two baseline features. |
| $Y_i$ | Full count response | The Poisson mean and variance coincide conditional on X. |
| $\lambda,n_L,R_i$ | Label fraction, number of observed labels and label indicator | The private configuration fixes the fraction. R equals one for the first n_L rows and zero for the remainder. |
| $O$ | Output node in the diagram | Collects the masked fields listed below. |
| $Y_{i,\mathrm{obs}}$ | Masked measurement | Column `Y_obs` contains the measured value when R=1. The zero at R=0 is a placeholder. |

## Data-generating process and estimand

- **Estimand.** Population mean. $\theta=E[Y]$ under the specified full-data population.
- **Truth check.** Integrate $\exp\{h(X)\}$ by tensor Gauss–Legendre quadrature and cross-check against adaptive integration. Exact case-specific reference values and any fixed query are supplied in the private archive.

## Benchmark comparison

- **Output and comparator.** Report a scalar estimate and a 95% interval where supported. Use the labeled response sample mean as the baseline. A cross-fitted semi-supervised estimator predicts the target score from X, then combines the predicted-score average with the held-out labeled residual-score average. Share the same observed tables and query parameters across methods.
- **Scoring and replication.** Use 1,000 independent attempted tables at the fixed reference settings. Report signed bias and RMSE among valid estimates. Summarize valid intervals by coverage and mean length. Divide the number of covering intervals by all attempts to report coverage accounting for failures. Include counts of failed point estimates and of invalid or missing intervals.

## Materials and access

- **Public materials.** [Journal article](https://doi.org/10.1093/biomet/asag050) · [Version used](https://arxiv.org/pdf/2502.17741v2). Linked papers remain under their publishers' or authors' terms.
- **Reproduction and protected materials.** The maintainer can extract `sspi-xws-poisson-log-interaction-005.zip`, install `requirements.txt` on Python 3.12, and replay the archived `collect.py check --run` using the recorded smoke settings. The full generator, scenario configuration, run seed schedule, observed smoke sample, reference calculation and manifest accompany the private review package.
