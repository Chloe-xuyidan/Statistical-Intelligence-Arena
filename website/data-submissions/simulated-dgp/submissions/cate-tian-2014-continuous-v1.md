# Tian et al.: Continuous CATE with sparse nonlinear effect modification

## Research question

- **Primary domain.** cate
- **Keywords.** High dimensionality; Randomized treatment; Effect heterogeneity; Nonlinearity; Correlated covariates; Sparse interactions
- **Question and intended use.** Can estimators recover a fixed-profile conditional average treatment effect when only four of many observed covariates modify treatment and the baseline response is nonlinear? This is a candidate for evaluation.
- **Behavior under test.** The four scenarios vary prognostic signal strength and covariate correlation while holding the treatment contrast fixed. The design tests robustness to nonlinear effect modification, correlated predictors, and regularization in a small randomized study. It does not test high-dimensional confounding.

## Study design and data source

- **Motivation and references.** [Tian et al. (2014), JASA 109(508), 1517–1532](https://doi.org/10.1080/01621459.2014.951443); [PMC4338439 author manuscript](https://pmc.ncbi.nlm.nih.gov/articles/PMC4338439/), Section 3.1, Equation (11), Settings 1–4; [earlier author PDF](https://tibshirani.su.domains/ftp/JASA.complete-new.pdf), pp. 21–23, Equation (12). The specified manuscript supplies the Gaussian covariance, treatment assignment, squared baseline, interaction coefficients, noise and four settings. Tables 1–2 label correlated settings 0.5, whereas the numbered settings specify 1/3; this proposal uses the latter. Unlisted baseline coefficients are interpreted as zero, not explicitly enumerated in the source. The fixed query and 0/1 treatment coding are benchmark adaptations. The Gaussian common-factor sampler is an equivalent implementation, not recovered author code. Exact PMC PDF page, separate supplement and author experiment commit remain missing.
- **Population and sampling.** A synthetic randomized-trial population, one independent individual per row, no interference. Source table size 100, with 50 or 1000 covariates. The fixed-schema collection tool requires the same observed columns in all scenarios, so this version implements all four settings at $`p=1000`$ only. The $`p=50`$ branch remains outside this version, not a new family. The software check uses 128 rows per setting.

## DAG and identification

- **Variables and causal structure.** X is a vector-valued node representing all observed baseline covariates X1 through X1000. Only X1 through X10 enter the outcome equation; X1 through X4 modify the treatment effect. Correlations within X are represented by the Gaussian innovations, not by causal arrows between covariates. A is randomized independently of X and Y is a continuous outcome. Disturbances are specified in the equations, not separate DAG nodes. The same graph represents Settings 1–4. T is a deterministic recoding of A.
- **DAG edges.** `X -> Y, A -> Y`
- **Assumptions.** Consistency, randomized treatment independent of covariates and potential outcomes, positivity with probability 0.5, independent individuals and no interference. The outcome innovation is independent of treatment and covariates. No deliberate identification violation.

## Variables and data-generating process

- **Variables and observed input.** One individual per row. All 1000 real-valued X columns, binary A and continuous Y are observed (1002 columns). Common and coordinate Gaussian innovations, outcome noise, signed recoding T, baseline, arm means and reference effects are not exported. Inactive covariates may correlate with active covariates in Settings 2 and 4.
- **Draw order and scenarios.** Independently for each row draw one common Gaussian innovation and 1000 independent coordinate innovations, combine to form X, draw randomized A, recode T, draw outcome noise, then evaluate the outcome. Settings 1–4 vary the baseline denominator k and the common off-diagonal covariance rho. The table gives the setting pairs. All other generation parameters are fixed. Each replicate receives a local RNG with its own seed. No random coefficient draws. The same query is used in every setting; exact query and seeds remain private.

| Source setting | Baseline denominator k | Off-diagonal covariance rho |
| --- | ---: | ---: |
| 1 | 6 | 0 |
| 2 | 6 | 1/3 |
| 3 | 3 | 0 |
| 4 | 3 | 1/3 |

### Structural equations

- **Structural parents.** `X -> Y, A -> Y`

$$
\epsilon_{C,i}\sim N(0,1),\quad \epsilon_{X,ij}\sim N(0,1).
$$

$$
X_{ij}=\sqrt{\rho}\epsilon_{C,i}+\sqrt{1-\rho}\epsilon_{X,ij},\quad j=1,\ldots,p.
$$

$$
A_i\sim B(1,0.5),\quad T_i=2A_i-1.
$$

$$
b(x)=(2+x_3+x_4+x_5+x_6+x_7+x_8+x_9+x_{10})^2/(4k).
$$

$$
g(x)=0.4+0.8(x_1-x_2+x_3-x_4+x_1x_2).
$$

$$
\epsilon_{Y,i}\sim N(0,1).
$$

$$
Y_i=b(X_i)+T_i g(X_i)+\sqrt{2}\epsilon_{Y,i}.
$$

$$
\mu_1(x)=(2+x_3+x_4+x_5+x_6+x_7+x_8+x_9+x_{10})^2/(4k)+0.4+0.8(x_1-x_2+x_3-x_4+x_1x_2).
$$

$$
\mu_0(x)=(2+x_3+x_4+x_5+x_6+x_7+x_8+x_9+x_{10})^2/(4k)-0.4-0.8(x_1-x_2+x_3-x_4+x_1x_2).
$$

All innovations are mutually independent across rows and indices, except that the same common innovation is reused across the coordinates of a row. A is drawn independently of all innovations. The common innovation generates covariance, not hidden confounding; the DAG uses a single vector-valued X node and does not assert independent coordinates. T is only a recoding of A, not a separate substantive node. The outcome is continuous and conditionally Gaussian. The source settings are fixed across rows within a table.

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $i$, $j$ | Row and coordinate indices | $i=1,\ldots,n$; $j=1,\ldots,p$. |
| $n$, $p$ | Table size and covariate count | Source $n=100$, $p=50$ or $1000$; this contribution fixes $p=1000$ across all four settings. Smoke check $n=128$. |
| $N(m,v)$, $B(m,q)$ | Distribution notation | Normal with mean m and variance v; binomial with trial count m and probability q. |
| $\epsilon_{C,i}$ | Common Gaussian innovation | Independent $N(0,1)$ per row; not observed. |
| $\epsilon_{X,ij}$ | Coordinate Gaussian innovation | Independent $N(0,1)$ per row and coordinate; not observed. |
| $\rho$ | Common off-diagonal covariance | 0 in Settings 1 and 3; 1/3 in Settings 2 and 4, following Section 3.1 prose. |
| $X_i$, $X_{ij}$, $x$, $x_j$ | Observed covariate vector, coordinate and realized profile | X1 through X1000; real-valued; variance 1 per coordinate and covariance rho between distinct coordinates. |
| $A_i$, $a$ | Randomized treatment and intervention | $B(1,0.5)$, independent of X; 0 or 1. |
| $T_i$ | Original signed treatment | $2A_i-1$, derived internally, not an extra column. |
| $k$ | Baseline scale denominator | 6 in Settings 1 and 2; 3 in Settings 3 and 4. Thus source intercept is $1/\sqrt{k}$ and each coefficient on X3 through X10 is $1/(2\sqrt{k})$. Other baseline coefficients are interpreted as zero, pending confirmation. |
| $b(x)$ | Squared baseline | $(2+x_3+x_4+x_5+x_6+x_7+x_8+x_9+x_{10})^2/(4k)$. |
| $g(x)$ | Signed-treatment coefficient | $0.4+0.8(x_1-x_2+x_3-x_4+x_1x_2)$. |
| $\epsilon_{Y,i}$ | Outcome innovation | Independent $N(0,1)$; noise standard deviation $\sqrt{2}$ from Eq. (11). |
| $Y_i$ | Observed continuous outcome | $b(X_i)+T_i g(X_i)+\sqrt{2}\epsilon_{Y,i}$, in synthetic outcome units. |
| $\mu_1(x)$ | Treatment-arm mean | $(2+x_3+x_4+x_5+x_6+x_7+x_8+x_9+x_{10})^2/(4k)+0.4+0.8(x_1-x_2+x_3-x_4+x_1x_2)$. |
| $\mu_0(x)$ | Control-arm mean | $(2+x_3+x_4+x_5+x_6+x_7+x_8+x_9+x_{10})^2/(4k)-0.4-0.8(x_1-x_2+x_3-x_4+x_1x_2)$. |
| $Y(a)$ | Potential outcome | Replace A with a and T with $2a-1$ in the outcome equation. |
| $x^*$ | Fixed evaluation profile | Length 1000, finite; introduced for the scalar benchmark, supplied privately to reviewers and equally to all methods at evaluation. |
| $\tau(x)$ | CATE function | $1.6(0.5+x_1-x_2+x_3-x_4+x_1x_2)$. |

## Data-generating process and estimand

- **Estimand.** CATE (conditional average treatment effect), $`\tau(x^*)=E[Y(1)-Y(0)\mid X=x^*]`$, treatment $`A=1`$ versus control $`A=0`$ in the synthetic population at the shared query profile, measured in outcome units. This corresponds to the source $`T=+1`$ versus $`T=-1`$ contrast. Randomization identifies it by the conditional arm mean difference.
- **Truth check.** Subtract the two arm means: the squared baseline cancels and the contrast is twice g(x). Equivalently, the source gives the same expression immediately before Figure 3. Exact rational evaluation at the private profile and a separate 60-digit Decimal arm-mean calculation agree; the private package also checks analytic zero and origin profiles, invariance to nonmodifiers, covariance factor algebra and a 32-row reconstruction. The routes share equations and config; replay also shares RNG and draw order. No independent human replication or Monte Carlo truth is claimed.

## Benchmark comparison

- **Output and comparator.** Return one scalar CATE estimate at the shared query. A proposed comparator is ridge regression of the modified outcome $2(2A_i-1)Y_i$ on all measured covariates with an unpenalized intercept and standardized features, selecting the penalty by five-fold cross-validation within each training table. The conditional expectation of this modified outcome equals CATE under randomization. The linear working model is intentionally potentially misspecified, as in the source. Ridge avoids the nonuniqueness of unregularized OLS when p exceeds n. Every method receives the same observed table and query; no oracle feature selection or nuisance values.
- **Scoring and replication.** Proposed, not run: 500 attempted independent tables per scenario at $`n=100`$, equal scenario weights of 1/4. Use distinct deterministic seeds derived from a private master seed and scenario/replicate indices, sharing each table across methods. Report per-scenario and equally weighted bias and RMSE (aggregate squared errors before square root), success counts and failure rates. For methods returning intervals, report nominal 95% coverage and mean length among valid intervals and all-attempt coverage counting missing or invalid intervals as noncoverage. No retries or silent exclusions; point metrics use finite successful estimates and are undefined if none succeed. This scalar scoring is an adaptation of the source rank-based comparison, not a replication of the published method comparison.

## Materials and access

- **Public materials.** [Tian et al. (2014), JASA 109(508), 1517–1532](https://doi.org/10.1080/01621459.2014.951443); [PMC4338439 author manuscript](https://pmc.ncbi.nlm.nih.gov/articles/PMC4338439/), Section 3.1, Equation (11), Settings 1–4; [earlier author PDF](https://tibshirani.su.domains/ftp/JASA.complete-new.pdf), pp. 21–23, Equation (12). Link only; no author code, paper PDF or patient data is redistributed. Source/code sharing rights remain to be verified. The published design coefficients are summarized for review.
- **Reproduction and protected materials.** Private ZIP `cate-tian-2014-continuous-v1.zip` contains collection.json, card.md, config.json, schema.csv, generator.py, truth.py, verify.py, requirements.txt and check evidence with a SHA-256 manifest. In the student collection tool root, extract the contribution into `contributions/cate-tian-2014-continuous-v1` and run `python collect.py check contributions/cate-tian-2014-continuous-v1 --run --n 128 --seed PRIVATE_CHECK_SEED` using the actual seed from the private report. Only execute reviewed local code. Python 3.10+ standard library implementation; actual environment is recorded in the report. All four settings passed the local collection check. Exact query, reference value, seeds and generated sample evidence are supplied through the agreed private channel. Scientific acceptance, deduplication, omitted baseline coefficient interpretation, correlation discrepancy, separate supplement, author commit and sharing rights are pending.
