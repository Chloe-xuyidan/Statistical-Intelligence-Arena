# Semi-supervised mean with heavy-tailed features and outcomes

## Research question

- **Primary domain.** semi_supervised
- **Keywords.** Nonlinearity
- **Question and intended use.** Estimate the marginal mean $E[Y]$ in a candidate StatArena evaluation design.
- **Behavior under test.** Assess precision and interval coverage when covariates and responses have finite means and infinite variances.

## Study design and data source

- **Motivation and references.** Anru Zhang, Lawrence D. Brown and T. Tony Cai (2019). [Semi-supervised inference: General theory and estimation of means](https://doi.org/10.1214/18-AOS1756). Annals of Statistics 47(5), 2538–2566. Equations checked in arXiv:1606.07268v2. Section 4 setting 2, preprint pp. 18–20 and Table 1. [Journal article](https://doi.org/10.1214/18-AOS1756) · [Version used](https://arxiv.org/pdf/1606.07268v2)
- **Population and sampling.** The two independent groups come from the same population and have fixed sample counts. The labeling rule uses the row order and is independent of covariates and outcomes. The source-based reference design has 100 labeled and 1,000 unlabeled units. The private configuration fixes the run settings.
- **Adaptations.** Normalize the source proportional density exactly and draw it by rejection sampling. Use median and quantiles of absolute error as primary point metrics because the response variance is infinite. Use a fixed label count and an explicit observation flag.

## DAG and identification

- **Variables and causal structure.** The arrows encode the sampling and measurement process. O denotes the masked output field(s).
- **DAG edges.** `X -> Y, Y -> O, R -> O`
- **Assumptions.** The label indicator is fixed by position, so both groups share the same population. Feature-only and label-bearing units are independent conditional on any fixed population-level draw.

## Variables and data-generating process

- **Variables and observed input.** The estimator receives `X1`, `X2`, `X3`, `X4`, `X5`, `X6`, `X7`, `X8`, `X9`, `X10`, `Y_obs`, `R`. An unavailable value in Y is encoded as zero alongside R=0. Always apply R when interpreting the masked field. The source design supplies features for every row. Fit any auxiliary prediction within labeled training folds and use held-out scores for inference.
- **Draw order and scenarios.** Draw the variables in the equation order. There is one registered scenario with fixed settings. The run seed is a deterministic function of the replicate index.

### Structural equations

- **Structural parents.** `X -> Y, Y -> O, R -> O`

```math
\begin{aligned}
X_{ij},e_i\overset{\mathrm{ind}}{\sim} P_3,\quad f_3(t)=\frac{3\sqrt3}{4\pi(1+|t|^3)} ,\\
Y_i=\sum_{j=1}^{p}\{\sin(X_{ij})+X_{ij}\}+e_i/2 ,\\
n_L=\max(1,\min(n-1,\lfloor n\lambda\rfloor)),\quad R_i=\mathbf{1}\{i\le n_L\} ,\\
Y_{i,\mathrm{obs}}=R_i Y_i.
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $i,n$ | Row index and number of rows | One row per independent unit. n counts the two samples together. |
| $X_{ij},p$ | Baseline coordinates | Ten independent coordinates. |
| $P_3,f_3,t$ | Symmetric heavy-tailed law and density | Finite first absolute moment and infinite second moment. |
| $Y_i,e_i$ | Full response and innovation | Innovation is independent of all features. |
| $\lambda,n_L,R_i$ | Label fraction, number of observed labels and label indicator | The private configuration fixes the fraction. R equals one for the first n_L rows and zero for the remainder. |
| $O$ | Output node in the diagram | Collects the masked fields listed below. |
| $Y_{i,\mathrm{obs}}$ | Masked measurement | Column `Y_obs` contains the measured value when R=1. The zero at R=0 is a placeholder. |

## Data-generating process and estimand

- **Estimand.** Population mean. $\theta=E[Y]$ under the specified full-data population.
- **Truth check.** The normalized density is symmetric and its first absolute moment is finite. Each summand in the response is odd. Numerical normalization and paired integration check the analytic result. Exact case-specific reference values and any fixed query are supplied in the private archive.

## Benchmark comparison

- **Output and comparator.** Report a scalar estimate and a 95% interval where supported. Use the labeled response sample mean as the baseline. A cross-fitted semi-supervised estimator predicts the target score from X, then combines the predicted-score average with the held-out labeled residual-score average. Share the same observed tables and query parameters across methods.
- **Scoring and replication.** Use 1,000 independent attempted tables at the fixed reference settings. Report median absolute error and empirical quantiles of absolute error. Report sample RMSE descriptively because the outcome has infinite variance. Summarize valid intervals by coverage and mean length. Divide the number of covering intervals by all attempts to report coverage accounting for failures. Include counts of failed point estimates and of invalid or missing intervals.

## Materials and access

- **Public materials.** [Journal article](https://doi.org/10.1214/18-AOS1756) · [Version used](https://arxiv.org/pdf/1606.07268v2). Linked papers remain under their publishers' or authors' terms.
- **Reproduction and protected materials.** The maintainer can extract `sspi-zbc-heavy-tail-002.zip`, install `requirements.txt` on Python 3.12, and replay the archived `collect.py check --run` using the recorded smoke settings. The full generator, scenario configuration, run seed schedule, observed smoke sample, reference calculation and manifest accompany the private review package.
