# Semi-supervised prevalence with logistic effect modification

## Research question

- **Primary domain.** semi_supervised
- **Keywords.** Interactions; Nonlinearity
- **Question and intended use.** Estimate the prevalence $P(Y=1)$ in a candidate StatArena evaluation design.
- **Behavior under test.** Assess prevalence inference under a nonlinear binary outcome and a mixed continuous feature distribution.

## Study design and data source

- **Motivation and references.** Jessica Gronsbell and Tianxi Cai (2018). [Semi-supervised approaches to efficient evaluation of model prediction performance](https://doi.org/10.1111/rssb.12264). Journal of the Royal Statistical Society Series B 80(3), 579–594. Equations checked in author preprint arXiv:1711.05663v1. Section 4 setting 3, preprint p. 14. [Journal article](https://doi.org/10.1111/rssb.12264) · [Version used](https://arxiv.org/pdf/1711.05663v1)
- **Population and sampling.** The two independent groups come from the same population and have fixed sample counts. The labeling rule uses the row order and is independent of covariates and outcomes. The source-based reference design has 200 labeled and 20,000 unlabeled units. The private configuration fixes the run settings.
- **Adaptations.** Use one source grid combination and a fixed label count with explicit masking. Replace classifier accuracy and ROC quantities by binary prevalence. The generator does not fit a classifier or supply predictions.

## DAG and identification

- **Variables and causal structure.** The arrows encode the sampling and measurement process. O denotes the masked output field(s).
- **DAG edges.** `G -> X, B -> X, X -> Y, Y -> O, R -> O`
- **Assumptions.** The label indicator is fixed by position, so both groups share the same population. Feature-only and label-bearing units are independent conditional on any fixed population-level draw.

## Variables and data-generating process

- **Variables and observed input.** The estimator receives `X1`, `X2`, `X3`, `X4`, `X5`, `X6`, `X7`, `X8`, `X9`, `X10`, `Y_obs`, `R`. An unavailable value in Y is encoded as zero alongside R=0. Always apply R when interpreting the masked field. The source design supplies features for every row. Fit any auxiliary prediction within labeled training folds and use held-out scores for inference.
- **Draw order and scenarios.** Draw the variables in the equation order. There is one registered scenario with fixed settings. The run seed is a deterministic function of the replicate index.

### Structural equations

- **Structural parents.** `G -> X, B -> X, X -> Y, Y -> O, R -> O`

```math
\begin{aligned}
B_i\sim\operatorname{Binomial}(3,0.3),\quad G_i\sim N_p(0,3\rho\,\mathbf1\mathbf1^\top+3(1-\rho)I_p) ,\\
X_i=G_i+B_i\mathbf1,\quad z_i=-4+X_{i1}+X_{i2}+X_{i3}/2+X_{i4}/2 ,\\
Y_i\mid X_i\sim\operatorname{Bernoulli}\left(\operatorname{expit}(z_i+X_{i3}X_{i4})\right) ,\\
n_L=\max(1,\min(n-1,\lfloor n\lambda\rfloor)),\quad R_i=\mathbf{1}\{i\le n_L\} ,\\
Y_{i,\mathrm{obs}}=R_i Y_i.
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $i,n$ | Row index and number of rows | One row per independent unit. n counts the two samples together. |
| $G_i,B_i,\rho,p,\mathbf1$ | Gaussian component, shift and design parameters | The centered Gaussian and binomial shift are independent. The design has ten features. |
| $X_i,z_i$ | Features and working index | The first four coordinates enter the working index. |
| $Y_i,\operatorname{expit}$ | Binary outcome and inverse logit | A product term modifies the working index. |
| $\lambda,n_L,R_i$ | Label fraction, number of observed labels and label indicator | The private configuration fixes the fraction. R equals one for the first n_L rows and zero for the remainder. |
| $O$ | Output node in the diagram | Collects the masked fields listed below. |
| $Y_{i,\mathrm{obs}}$ | Masked measurement | Column `Y_obs` contains the measured value when R=1. The zero at R=0 is a placeholder. |

## Data-generating process and estimand

- **Estimand.** Population prevalence. $\theta=P(Y=1)$, a probability on the unit scale.
- **Truth check.** Condition on the discrete shift. Rotate the last two active coordinates into their sum and difference, then integrate the three independent normal drivers by Hermite quadrature and a bounded Legendre rule. Exact case-specific reference values and any fixed query are supplied in the private archive.

## Benchmark comparison

- **Output and comparator.** Report a scalar estimate and a 95% interval where supported. Use the labeled response fraction as the baseline. A cross-fitted semi-supervised estimator predicts the target score from X, then combines the predicted-score average with the held-out labeled residual-score average. Share the same observed tables and query parameters across methods.
- **Scoring and replication.** Use 1,000 independent attempted tables at the fixed reference settings. Report signed bias and RMSE among valid estimates. Summarize valid intervals by coverage and mean length. Divide the number of covering intervals by all attempts to report coverage accounting for failures. Include counts of failed point estimates and of invalid or missing intervals.

## Materials and access

- **Public materials.** [Journal article](https://doi.org/10.1111/rssb.12264) · [Version used](https://arxiv.org/pdf/1711.05663v1). Linked papers remain under their publishers' or authors' terms.
- **Reproduction and protected materials.** The maintainer can extract `sspi-gc-mixture-logistic-interaction-010.zip`, install `requirements.txt` on Python 3.12, and replay the archived `collect.py check --run` using the recorded smoke settings. The full generator, scenario configuration, run seed schedule, observed smoke sample, reference calculation and manifest accompany the private review package.
