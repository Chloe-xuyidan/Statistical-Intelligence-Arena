# Correlation with a MAR response under a centered skew-t law

## Research question

- **Primary domain.** missing_data
- **Keywords.** Nonlinearity; MAR; Response missingness
- **Question and intended use.** Estimate the full-data Pearson correlation $\operatorname{Corr}(X,Y)$ in a candidate StatArena evaluation design.
- **Behavior under test.** Assess correlation inference with skewed heavy-tailed measurements and a nonlinear MAR mechanism with certainty of recording in the tails.

## Study design and data source

- **Motivation and references.** Dong Wang and Song Xi Chen (2009). [Empirical likelihood for estimating equations with missing values](https://doi.org/10.1214/07-AOS585). Annals of Statistics 37(1), 490–517. Checked in the arXiv:0903.0726v1 journal reprint. Section 5.1, reprint p. 11, mechanism (a) and Table 1. [Journal article](https://doi.org/10.1214/07-AOS585) · [Version used](https://arxiv.org/pdf/0903.0726v1)
- **Population and sampling.** Rows are i.i.d. and the mask is drawn conditionally as given below. Under the stated MAR or MCAR law and positivity on the relevant support, the full-data target is identified from observed-data conditional laws. The proposed reference table has 200 units. The private configuration fixes the run settings.
- **Adaptations.** Use the Azzalini–Capitanio dispersion and shape as printed, then subtract the analytic mean to obtain the stated zero-mean pair. Select the source MAR mechanism (a). The printed response mean and correlation are 0.304 and 0.676. The explicit reconstruction gives different moments, which are documented in the private card.

## DAG and identification

- **Variables and causal structure.** The arrows encode the sampling and measurement process. O denotes the masked output field(s).
- **DAG edges.** `H -> X, H -> U, X -> Y, U -> Y, X -> R, Y -> O, R -> O`
- **Assumptions.** Recording depends only on the always-observed information named in the recording equation. The observation probability is positive almost surely on that support.

## Variables and data-generating process

- **Variables and observed input.** The estimator receives `X`, `Y_obs`, `R`. An unavailable value in Y is encoded as zero alongside R=0. Always apply R when interpreting the masked field. MAR recording probability varies with absolute X and equals one in the far tails.
- **Draw order and scenarios.** Draw the variables in the equation order. There is one registered scenario with fixed settings. The run seed is a deterministic function of the replicate index.

### Structural equations

- **Structural parents.** `H -> X, H -> U, X -> Y, U -> Y, X -> R, Y -> O, R -> O`

```math
\begin{aligned}
\Omega=\begin{pmatrix}1&0.955\\0.955&1\end{pmatrix},\quad \alpha=(4,1)^\top,\quad \delta=\Omega\alpha/\sqrt{1+\alpha^\top\Omega\alpha},\quad d=5 ,\\
A_i=\{H_{0i},W_i,Q_i\},\quad H_{0i}\sim N(0,1),\quad W_i\sim N_2(0,\Omega-\delta\delta^\top),\quad Q_i\sim\chi_d^2 ,\\
T_i=(\delta|H_{0i}|+W_i)\sqrt{d/Q_i},\quad c=\delta\sqrt{d/\pi}\,\Gamma((d-1)/2)/\Gamma(d/2),\quad (X_i,U_i)^\top=T_i-c ,\\
Y_i=U_i-1.2\min(X_i,0),\quad R_i\mid X_i\sim\operatorname{Bernoulli}\left(\min\{1,0.3+0.175|X_i|\}\right) ,\\
Y_{i,\mathrm{obs}}=R_i Y_i.
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $i,n$ | Row index and number of rows | One row per independent unit. n counts all units. |
| $\Omega,\alpha,\delta,d$ | Dispersion, shape, skew direction and degrees of freedom | Azzalini–Capitanio skew-t parameterization. |
| $A_i,H_{0i},W_i,Q_i,T_i,c,\Gamma$ | Latent variables and centering | H in the graph groups the independent drivers A. Subtract the analytic mean c from the skew-t draw T. Gamma is the gamma function. |
| $X_i,U_i,Y_i$ | Observed feature, latent coordinate and full response | The adjusted full response uses the negative part of X. The intermediate U is not observed. |
| $R_i$ | Observation flag | One means measured, zero means missing. |
| $O$ | Output node in the diagram | Collects the masked fields listed below. |
| $Y_{i,\mathrm{obs}}$ | Masked measurement | Column `Y_obs` contains the measured value when R=1. The zero at R=0 is a placeholder. |

## Data-generating process and estimand

- **Estimand.** Pearson correlation. $\theta=\operatorname{Corr}(X,Y)$ in the full-data law.
- **Truth check.** Compute skew-t means and covariances from the selected normal-scale mixture. Integrate truncated moments over the marginal skew-t and check with a separately simulated selection-based generator. The printed response mean and correlation differ from the values implied by this explicit reconstruction. Exact case-specific reference values and any fixed query are supplied in the private archive.

## Benchmark comparison

- **Output and comparator.** Report a scalar estimate and a 95% interval where supported. Use the Pearson correlation among rows with a recorded Y as the baseline. A comparison using inverse estimated observation probabilities weights the same complete-case estimating equation. Fit the propensity using the always-observed selection variables and R. Unconditional MCAR weights cancel when normalized. Share the same observed tables and query parameters across methods.
- **Scoring and replication.** Use 1,000 independent attempted tables at the fixed reference settings. Report signed bias and RMSE among valid estimates. Summarize valid intervals by coverage and mean length. Divide the number of covering intervals by all attempts to report coverage accounting for failures. Include counts of failed point estimates and of invalid or missing intervals.

## Materials and access

- **Public materials.** [Journal article](https://doi.org/10.1214/07-AOS585) · [Version used](https://arxiv.org/pdf/0903.0726v1). Linked papers remain under their publishers' or authors' terms.
- **Reproduction and protected materials.** The maintainer can extract `mdi-wc-centered-skew-t-correlation-004.zip`, install `requirements.txt` on Python 3.12, and replay the archived `collect.py check --run` using the recorded smoke settings. The full generator, scenario configuration, run seed schedule, observed smoke sample, reference calculation and manifest accompany the private review package.
