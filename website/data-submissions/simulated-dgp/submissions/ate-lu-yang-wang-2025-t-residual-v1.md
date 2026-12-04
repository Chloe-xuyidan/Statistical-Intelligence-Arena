# Standardized independent t residuals with heterogeneous finite-population signals

## Research question

- **Primary domain.** `ate`
- **Keywords.** Heavy tails; Finite population; Effect heterogeneity
- **Question and intended use.** Evaluate regression adjustment with random dense signals and heavy-tailed standardized residuals.
- **Behavior under test.** Finite-population adjustment under heterogeneous arm signals, retaining the published dimension and normalization recipe.

## Study design and data source

Lu,Xin;Yang,Fan;Wang,Yuhao (2025), Debiased regression adjustment in completely randomized experiments with moderately high-dimensional covariates, Annals of Statistics53(4):1535–1558, [DOI10.1214/25-AOS2513](https://doi.org/10.1214/25-AOS2513). Reconstruction source [arxiv2309.02073v3](https://arxiv.org/pdf/2309.02073v3), June8,2025 §6.1 PDFp16–17. Select published alpha.02,p20,delta.25,gamma.5 independent-t-residual scenario; otherparameter grids and worstcase residual not counted here.

## DAG and identification

- **DAG edges.** `X -> Y, A -> Y`
- **Assumptions.** Consistency,no interference and uniform complete randomization conditional on frozen population identify the finite mean contrast. Drawcoefficients and residual vectors once and freeze; standardized population rows are dependent, not iid observations. Graph summarizes fixed covariate effects; independent disturbances remain in equations.

## Variables and data-generating process

One person per row, columnsX1..X20,A,Y only. Population seed1729 is implementation-specific and frozen; assignmentseed varies. Reconstructing population on eachcall from same seed preserves fixed population. Raw1000by1000matrix and full1000coefficients generated before truncation. No armmeans,coefficients,potentials,residuals or oracle output leaks to methods.

### Structural equations

- **Structural parents.** `X -> Y, A -> Y`

```math
\begin{aligned}
n&=1000,\quad p=20,\quad\delta=0.25,\quad\gamma=0.5,\\
\mathcal X_{ij},\beta_j,\Delta_j,\mu_0,\mu_1,\breve\epsilon_i(0),\breve\epsilon_i(1)&\overset{\mathrm{iid}}\sim t_3,\quad i,j=1,\ldots,n,\\
X&=\mathcal X_{[:,1:p]},\quad\beta_1=\beta_{[p]}+\delta\Delta_{[p]},\quad\beta_0=\beta_{[p]}-\delta\Delta_{[p]},\\
\overline v&=n^{-1}\sum_i v_i,\quad s(v)=\{n^{-1}\sum_i(v_i-\overline v)^2\}^{1/2},\quad\mathrm{Scale}(v)_i=(v_i-\overline v)/s(v),\\
Y_i(a)&=\mu_a+\mathrm{Scale}(X\beta_a)_i+\mathrm{Scale}(\breve\epsilon(a))_i/\sqrt\gamma,\quad a\in\{0,1\},\\
S&\sim\mathrm{Uniform}\{s\subseteq\{1,\ldots,n\}:|s|=350\},\quad A_i=\mathbf1\{i\in S\},\quad Y_i=A_iY_i(1)+(1-A_i)Y_i(0).
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
|---|---|---|
| $i,j,n,p$ | Person,coordinate,population size,selected dimension | n1000,raw1000by1000;selectfirst20columns. |
| $\mathcal X,X$ | Raw and observed matrices | Independent t3 entries;rawmatrix drawn once, observedfirst20columns. |
| $\beta,\Delta,\beta_a,\delta$ | Full coefficients,perturbation,arm coefficient and magnitude | Length1000 t3vectors;arm formulas above;delta.25. |
| $\mu_a,\breve\epsilon(a),\gamma$ | Arm means,raw residuals and noise scale | t3means and independent t3residuals;gamma.5;scaled residuals no longer iid across individuals. |
| $v,\overline v,s,\mathrm{Scale}$ | Generic vector,mean,SD and standardization | Denominator n,not n-1;vector-level operation across fixed population. |
| $a,Y_i(a),Y_i$ | Arm, potential and observed response | Both arms constructed and frozen before randomization;onlyselectedY exported. |
| $S,A_i$ | Complete subset and treatment | Uniform350of1000,independent of frozen population. |

## Data-generating process and estimand

- **Estimand.** ATE. $n^{-1}\sum_i[Y_i(1)-Y_i(0)]=\mu_1-\mu_0$, fixed-population treatment1 minus0. Developmentpopulationseed1729 yields1.1359003665573215 numerically; no universal seed-independent scalar is claimed.
- **Truth check.** All scaled vectors have meanzero. Independent scalar/fsum reconstruction verifies twoarms and explicit meancontrast without truth.py; checks include correct n normalization and arm-specific independent residuals.

## Benchmark comparison

Pointestimate and nominal95% interval, baseline unadjusted350versus650mean difference and randomization variance. Proposed10000conditional complete assignments use onefrozen population and report bias,RMSE,coverage,meanlength and failedattempts over10000 with reasons. Current contribution has only localverification,not a completedCIbenchmark. Same tables and inputs for eachmethod.

## Materials and access

Newly authored NumPy code,source linked,PDF notredistributed. Run python independent_verify.py and python verify.py. Logs preserve real execution; no paperR seed reproduction claimed. Independent review passed selectedsourcev3scenario; finaltypeset equivalence not independently checked. Protect officialevaluation seeds/tables through private review. ExistingLeiDing leverage-projected deterministic residual law differs from independent random standardized t residual plus densearm signals. Do not count merely changingp,delta,gamma as newDGP.

