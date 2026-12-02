# Semi-supervised mean with correlated lognormal features

## Research question

- **Primary domain.** semi_supervised
- **Keywords.** Nonlinearity
- **Question and intended use.** Estimate the marginal response mean $E[Y]$ in a candidate StatArena evaluation design.
- **Behavior under test.** Assess semi-supervised mean inference when a 100-dimensional skewed design has only three active features and estimation needs nonlinear adjustment.

## Study design and data source

- **Motivation and references.** Yuqian Zhang and Jelena Bradic (2022). [High-dimensional semi-supervised learning: in search of optimal inference of the mean](https://doi.org/10.1093/biomet/asab042). Biometrika 109(2), 387–403. Equations checked in the published article. Section 5.1, Model 5, journal p. 399 and Figure 5. Covariance given in Model 3, p. 398. [Journal article](https://doi.org/10.1093/biomet/asab042) · [Version used](https://academic.oup.com/biomet/article/109/2/387/6370142)
- **Population and sampling.** The two independent groups come from the same population and have fixed sample counts. The labeling rule uses the row order and is independent of covariates and outcomes. The source-based reference design has 200 labeled and 2,000 unlabeled units. The private configuration fixes the run settings.
- **Adaptations.** Use one sample size from Figure 5 and the 10:1 unlabeled-to-labeled ratio. Interpret the displayed log term as a squared natural logarithm. Generate the correlated lognormal design by exponentiating the corresponding Gaussian vector. Keep the original mean target. Use the fixed label count and an explicit observation flag.

## DAG and identification

- **Variables and causal structure.** The arrows encode the sampling and measurement process. O denotes the masked output field(s).
- **DAG edges.** `Z -> X, X -> Y, Y -> O, R -> O`
- **Assumptions.** The label indicator is fixed by position, so both groups share the same population. Feature-only and label-bearing units are independent conditional on any fixed population-level draw.

## Variables and data-generating process

- **Variables and observed input.** The estimator receives `X1` through `X100`, `Y_obs`, `R`. An unavailable value in Y is encoded as zero alongside R=0. Always apply R when interpreting the masked field. The source design supplies features for every row. Fit any auxiliary prediction within labeled training folds and use held-out scores for inference.
- **Draw order and scenarios.** Draw the variables in the equation order. There is one registered scenario with fixed settings. The run seed is a deterministic function of the replicate index.

### Structural equations

- **Structural parents.** `Z -> X, X -> Y, Y -> O, R -> O`

```math
\begin{aligned}
Z_i\sim N_{p-1}(0,C),\quad p=101,\quad C_{jj}=1-1/(2p),\quad C_{jk}=1/(2p)\ (j\ne k) ,\\
X_{ij}=\exp(Z_{ij}),\quad j=1,\ldots,p-1 ,\\
Y_i=\sum_{j=1}^{3}\bigl\{[\log(1+X_{ij})]^2+0.1\bigr\}+e_i,\quad e_i\sim N(0,0.25) ,\\
n_L=\max(1,\min(n-1,\lfloor n\lambda\rfloor)),\quad R_i=\mathbf{1}\{i\le n_L\} ,\\
Y_{i,\mathrm{obs}}=R_i Y_i.
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $i,n$ | Row index and number of rows | One row per independent unit. n counts the two samples together. |
| $Z_i,C,p,j,k$ | Latent Gaussian feature vector, covariance and indices | There are 100 feature coordinates. C gives the covariance on the log scale. |
| $X_i$ | Observed lognormal features | All features are observed. The first three affect the conditional response mean. |
| $Y_i,e_i,\exp,\log$ | Response, noise and transforms | Use natural logarithms and independent Gaussian noise with standard deviation 0.5. |
| $\lambda,n_L,R_i$ | Label fraction, number of observed labels and label indicator | The private configuration fixes the fraction. R equals one for the first n_L rows and zero for the remainder. |
| $O$ | Output node in the diagram | Collects the masked fields listed below. |
| $Y_{i,\mathrm{obs}}$ | Masked measurement | Column `Y_obs` contains the measured value when R=1. The zero at R=0 is a placeholder. |

## Data-generating process and estimand

- **Estimand.** Population mean. $\theta=E[Y]$ under the specified full-data population.
- **Truth check.** Independence of the outcome noise and additivity reduce the population mean to three identical one-dimensional Gaussian expectations. Check Gaussian quadrature by independently integrating the marginal normal density. Exact case-specific reference values and any fixed query are supplied in the private archive.

## Benchmark comparison

- **Output and comparator.** Report a scalar estimate and a 95% interval where supported. Use the labeled response sample mean as the baseline. A cross-fitted semi-supervised estimator predicts the target score from X, then combines the predicted-score average with the held-out labeled residual-score average. Share the same observed tables and query parameters across methods.
- **Scoring and replication.** Use 1,000 independent attempted tables at the fixed reference settings. Report signed bias and RMSE among valid estimates. Summarize valid intervals by coverage and mean length. Divide the number of covering intervals by all attempts to report coverage accounting for failures. Include counts of failed point estimates and of invalid or missing intervals.

## Materials and access

- **Public materials.** [Journal article](https://doi.org/10.1093/biomet/asab042) · [Version used](https://academic.oup.com/biomet/article/109/2/387/6370142). Linked papers remain under their publishers' or authors' terms.
- **Reproduction and protected materials.** The maintainer can extract `sspi-zb-lognormal-log-square-004.zip`, install `requirements.txt` on Python 3.12, and replay the archived `collect.py check --run` using the recorded smoke settings. The full generator, scenario configuration, run seed schedule, observed smoke sample, reference calculation and manifest accompany the private review package.
