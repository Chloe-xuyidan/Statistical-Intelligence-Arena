# Equal-weight DiD mechanism under common factors and AR(1) residuals

## Research question

- **Primary domain.** `did`
- **Keywords.** Difference-in-differences; common factors; AR(1); single treated unit; counterfactual proxy; conformal inference
- **Question and intended use.** When the untreated outcome of the treated unit equals an equal-weight average of control outcomes plus a stationary residual, can a method recover the policy effect of a single treated unit in the final period and quantify uncertainty reasonably when the residual is serially correlated? This proposal is the new D8 mechanism for T04, for local reproduction and subsequent review. The 8 parameter scenarios together count as one mechanism.
- **Behavior under test.** Compare effect estimation and inference when the raw outcome is stationary or trending and the residual is independent or AR(1). A correct equal-weight proxy eliminates the common factors but cannot eliminate the treated unit's own residual. A trend in the raw outcome does not imply a trend in the residual of the correct proxy; residual stationarity does not imply exchangeability either.

## Study design and data source

- **Motivation and references.** Victor Chernozhukov, Kaspar Wüthrich, Yinchu Zhu (2021), "An Exact and Robust Conformal Inference Method for Counterfactual and Synthetic Controls," *Journal of the American Statistical Association*, 116(536), 1849-1864, [DOI 10.1080/01621459.2021.1920957](https://doi.org/10.1080/01621459.2021.1920957). The concrete generating basis is **DGP1** in Appendix G of the [author manuscript arXiv:1712.09089v10](https://arxiv.org/abs/1712.09089v10), PDF pages 54-56 (printed pages 53-55), and Tables I.1-I.4 (PDF pages 97-100). Section 2.1 gives the policy-effect framework; Section 2.3.1 (PDF page 12) gives the DiD equal-weight counterfactual proxy. The paper explicitly lists DGP1 as the mechanism under which DiD is correctly specified.
- **Population and sampling.** Each independent simulation generates 1 treated unit, J=20 control units, T0=20 pre-treatment periods and 1 post-treatment period, i.e. one complete 21-by-21 outcome panel. Panels are independent; within a panel the cross-unit common factors and time AR(1) dependence are retained. The numeric interface encodes one complete panel per row, and n denotes the number of panels / simulation replicates; unit-time records are not treated as iid rows. The formal local collection check uses n=128, seed=1729. The full inference comparison plans to attempt 5000 panels per scenario, matching the paper's replicate count, and has not yet been run.

This contribution belongs to `adapted_from_source`. J=T0=20 is one common parameter cell across the paper's four zero-effect tables; only the equal-weight DGP1 is collected and DGP2-4 are not implemented. The four tau=0 scenarios use the paper's stationary/trending factor and rho=0/0.6 combinations. The four tau=1 scenarios are explicitly labeled local effect extensions; the paper's power figure uses J=50, T0=19, so this contribution does not claim to reproduce that figure.

The appendix does not specify AR initial values; here the treated residual and each control error are independently initialized to N(0,1), so that AR states are stationary from period one; the raw normal disturbances throughout are mutually independent. This initial value and independence construction is disclosed as a reproduction supplement and is not reported in the name of any author simulation-code default. The implementation is independently written Python/NumPy code.

The checked local PDF has 102 pages, a first-page date of May 25, 2022, and an arXiv footer of v10 / 20 May 2021, recorded as the file actually displays; it is an author manuscript, not the typeset journal file. Its SHA-256 is `5ca99bed3ca8170d3f988c02deb231fb24883bb61aafe080089dd0106cf0320f`.

## DAG and identification

- **Variables and causal structure.** `X1`, `X2` correspond to the unobserved common factors F1, F2; `C` is the 20-dimensional observed control-outcome vector at the same time point; `A` is the fixed policy status of the designated treated unit; `Y` is that unit's observed outcome. The graph represents the substantive variables at each period, and the `C -> Y` edge corresponds to the structural equation in which control outcomes generate the treated outcome. Time indices and fixed loadings are design parameters; AR disturbances and their cross-period dependence are written in the equations. This graph does not assert cross-period independence, nor does it treat latent factors as observed covariates.
- **DAG edges.** `X1 -> C, X2 -> C, C -> Y, A -> Y`

```mermaid
flowchart LR
    X1["X1 (unobserved common factor F1)"] --> C["C (observed control outcomes)"]
    X2["X2 (unobserved common factor F2)"] --> C
    C --> Y["Y (observed treated outcome)"]
    A["A (fixed policy status)"] --> Y
```

- **Assumptions.** No policy effect before treatment; all control units are never treated; the policy does not change factors, control outcomes or error paths; consistency holds. The policy is implemented fixed at period 21 and is not determined by errors or outcomes. The identifying structure is that the treated unit's untreated outcome equals the equal-weight control proxy plus a stationary zero-mean u, so the treated group and the equal-weight control group share the same untreated expected trend. Under b=1 this equal-weight relationship still holds, with no deliberate violation of parallel trends. Under rho_u=0 the residual is iid; under rho_u=0.6 the residual is stationary and correlated, without the general iid exchangeability. Multiple complete panels are evaluation replicates only, and each panel should be analyzed separately by methods.

## Variables and data-generating process

- **Variables and observed input.** `generate(config,n,seed)` returns 442 finite numeric columns of length n: the administrative index `panel_id`, and the 441 continuous outcomes `y_j01_t01` through `y_j21_t21`. j=01 is the treated unit, j=02,...,21 are controls; t=01,...,20 are pre-treatment and t=21 is post-treatment. Column names restore the unit, time and fixed treatment path; the method side does not use panel_id as a predictor. Every method receives the same panels and the J, T0 and unit/time labels. At fitting time methods do not read the scenario name, the generating config, tau, rho, b, F1/F2, u/epsilon, unobserved potential outcomes or reference truth. Control outcomes under no treatment are themselves observed data. Full column-by-column types and roles are in schema.csv.
- **Draw order and scenarios.** Each independent panel first draws initial values, then the disturbances of the two factors, the control AR innovations and the treated residual innovations; AR states are recursed, control outcomes are generated, the treated unit's untreated baseline is computed, and tau is added at period 21. The two factors are shared across controls at the same time point in the same panel. Raw sampling is mutually independent across panels. J=20, T0=20, T*=1 are fixed, and the 8 scenarios are:

| Scenario | Factor-mean parameter b | $\rho_u=\rho_\epsilon$ | $\tau$ | Source |
| --- | --- | --- | --- | --- |
| `stationary_iid_null` (default) | 0 | 0 | 0 | Selected cell of paper Table I.1 |
| `stationary_ar06_null` | 0 | 0.6 | 0 | Selected cell of paper Table I.2 |
| `trending_iid_null` | 1 | 0 | 0 | Selected cell of paper Table I.3 |
| `trending_ar06_null` | 1 | 0.6 | 0 | Selected cell of paper Table I.4 |
| `stationary_iid_tau1` | 0 | 0 | 1 | Local effect extension |
| `stationary_ar06_tau1` | 0 | 0.6 | 1 | Local effect extension |
| `trending_iid_tau1` | 1 | 0 | 1 | Local effect extension |
| `trending_ar06_tau1` | 1 | 0.6 | 1 | Local effect extension |

### Structural equations

- **Structural parents.** `X1 -> C, X2 -> C, C -> Y, A -> Y`

Below, r indexes independent panels. All initial values, z1, z2, xi, v are mutually independent standard-normal raw random quantities; AR-state correlation is induced by the recursion. The b=1 trend enters factor means only through the fixed time index.

```math
r=1,\ldots,n,\qquad j=2,\ldots,21,\qquad
t=1,\ldots,21,\qquad J=T_0=20,\qquad T=T_0+T_\ast=21,\quad T_\ast=1.
```

```math
u_{r0}\sim N(0,1),\qquad \epsilon_{rj0}\sim N(0,1),\qquad
z_{1rt},z_{2rt},\xi_{rjt},v_{rt}\overset{ind}{\sim}N(0,1).
```

```math
X_{1rt}=F_{1rt}=z_{1rt},\qquad
X_{2rt}=F_{2rt}=bt+z_{2rt},\qquad b\in\{0,1\}.
```

```math
\epsilon_{rjt}=\rho_\epsilon\epsilon_{rj,t-1}
+\sqrt{1-\rho_\epsilon^2}\xi_{rjt},\qquad
u_{rt}=\rho_u u_{r,t-1}+\sqrt{1-\rho_u^2}v_{rt},
\qquad \rho_u=\rho_\epsilon\in\{0,0.6\}.
```

```math
\lambda_{1j}=\lambda_{2j}=\frac{j-1}{20},\qquad
C_{rjt}=Y_{rjt}
=\lambda_{1j}+F_{1rt}+\lambda_{2j}F_{2rt}+\epsilon_{rjt},
\qquad j=2,\ldots,21.
```

```math
w_j=\frac1{20},\qquad A_t=\mathbf1\{t>20\},\qquad
B_{rt}=\frac1{20}\sum_{j=2}^{21}C_{rjt}+u_{rt},\qquad
Y_{r1t}(a)=B_{rt}+a\tau,\quad a\in\{0,1\}.
```

```math
Y_{rt}=Y_{r1t}(A_t)
=\frac1{20}\sum_{j=2}^{21}C_{rjt}+u_{rt}+A_t\tau,
\qquad \tau\in\{0,1\}.
```

B is an algebraic shorthand used to define the potential outcome; the final equation already expands it, and the graph's Y refers to the treated unit's observed outcome. Error initial values, recursion and equations are held identical under intervention, changing only the designated unit's current-period A.

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| `r`, `n` | Panel index and independent replicate count | Each r forms one row; check n=128; n does not change J or T. |
| `j`, `J` | Unit index and control count | j=1 is the treated unit; j=2,...,21 are the 20 controls; J=20. |
| `t`, `T0`, `T*`, `T` | Time, pre/post period counts, total periods | t=1,...,21; T0=20, T*=1, T=21. |
| `F1`, `X1`, `z1` | First common factor, graph alias and disturbance | F1=X1=z1, iid N(0,1); not exported. |
| `F2`, `X2`, `z2`, `b` | Second common factor, graph alias, disturbance and trend | F2=X2=bt+z2; z2 iid N(0,1); b=0/1; not exported. |
| `epsilon_j0`, `u_0` | Control error and treated residual initial values | Independent N(0,1), independent of subsequent draws; not exported. |
| `xi`, `v` | Unit-time AR standard innovations | Mutually independent N(0,1); multiplied by sqrt(1-rho^2) respectively; not exported. |
| `epsilon`, `rho_epsilon` | Control AR error and its correlation | Stationary variance 1; rho_epsilon=0 or 0.6; not exported. |
| `u`, `rho_u` | Equal-weight proxy residual and its correlation | Stationary variance 1; rho_u=rho_epsilon; not exported. |
| `lambda1_j`, `lambda2_j` | Fixed intercept and factor loading | Both equal (j-1)/20, taking 0.05,...,1; not randomly drawn. |
| `C`, `Y_jt` (j>=2) | Observable control outcomes | Real-valued; correspond to y_j02_t01,...,y_j21_t21. |
| `w_j` | DiD proxy weight | Fixed 1/20, the public comparator definition, no weight-learning oracle. |
| `A_t`, `a` | Implemented treatment indicator and potential intervention level | A_t=0 (t<=20) or 1 (t=21); control treatment is always 0; a in {0,1}. |
| `B_t` | Treated unit untreated baseline | Equal-weight C plus u; algebraic shorthand, not exported. |
| `Y`, `Y_1t` | Treated unit observed outcome | Real-valued; correspond to y_j01_t01,...,y_j01_t21. |
| `Y_1t(a)` | Treated unit potential outcome | B_t+a*tau; not exported. |
| `tau` | Final-period fixed additive effect | tau=0 is the source null, tau=1 is the local extension; not a method input. |
| `panel_id` | Administrative index | 1,...,n; observable integer, ignored at fitting. |

Each panel consumes 504 standard normals from PCG64(seed) in the order u0 (1), epsilon initial values (20), F1 (21), F2 centered disturbances (21), xi (420, control-major then time), v (21). Replaying the same seed, config and n reproduces the same table; changing only tau preserves all raw draws. The wide-table encoding is used to support the current numeric interface and does not change panel dependence. Both the covariate dimension and the effective covariate dimension are 0; this design has no nonlinear response or treatment-effect heterogeneity, and repeated-outcome counts are not called high-dimensional confounding.

## Data-generating process and estimand

- **Estimand.** The policy effect of the single treated unit in the final period. For fixed treated unit j=1, T=21, `theta_T = Y_1T(1)-Y_1T(0) = tau` holds on every generated path; hence taking expectation over the independent-panel distribution still gives tau. The contrast is this unit's final period treated versus untreated, the unit and outcome are the same, and the pre-treatment effect is zero. It is not replaced here by a general-population ATT.
- **Truth check.** For the same B_T, (B_T+tau)-B_T=tau, so truth.py returns value=tau, estimated_error=0. The truth does not depend on MC, sample means, fitted results or finite-sample DiD estimation, and the tolerance is 1e-10. The default-scenario truth is 0 and the other four local effect scenarios have truth 1.

Independent verification starts from the public equations and reconstructs every outcome from the finite convolution x_t=rho^t*x_0+sqrt(1-rho^2)*sum_{s=1}^t rho^(t-s)*z_s, which is compared against the generator's recursive algorithm (5 panels, seed=104729, error threshold 2e-12). The paired tau=0/1 check affects only the treated unit's final period; the observed residual is verified to equal exactly u_t+A_t*tau. The reference implementation does not reuse the generator's AR or parameter helper functions, but shares PCG64 and the explicit sampling order, and this shared scope is documented in verify.py.

The observable DiD baseline is tauhat=R_21-mean(R_1,...,R_20), where R_t=Y_1t-mean_j(C_jt). Under this mechanism R_t=u_t+A_t*tau, hence E(tauhat)=tau. Let the coefficient vector be a_D=(-1/20,...,-1/20,1) and the residual covariance matrix Sigma_st=rho_u^|s-t|; then Var(tauhat)=a_D' Sigma a_D. The standalone scalar form is:

```math
V=1+\frac{T_0+2\sum_{h=1}^{T_0-1}(T_0-h)\rho_u^h}{T_0^2}
-\frac{2}{T_0}\sum_{h=1}^{T_0}\rho_u^h.
```

Here h is a positive-integer lag and V is the single-panel DiD variance; at rho=0, V=1.05, and at rho=0.6, V is approximately 1.031256169767. The two formulas cross-check each other. verify.py additionally uses 4096 independent panels with seed=8675309 to check the observed DiD mean and variance, residual variance and lag covariances, and control-outcome means and covariances, with a tolerance of 8 corresponding Gaussian standard errors. These are generating-mechanism diagnostics and do not support a claim that any interval method attains coverage.

## Benchmark comparison

- **Output and comparator.** The full inference comparison described below is a plan; the local delivery implements generation and truth verification. The point-estimation baseline is the above pre-treatment fitted mean-difference DiD. Inference comparison can use the DiD counterfactual proxy from the paper's Section 2.3.1 combined with a conformal residual test: for each candidate effect, first subtract that value from the treated unit's final period, fit the DiD intercept over all T null-imputed periods, then use all T=21 cyclic shift permutations per Section 2.2 with S=absolute final-period residual, where p is the proportion of permutation statistics no smaller than the observed statistic; reject at alpha=0.1 for p<=0.1. The full-period intercept fit under the null must not be mixed with the point estimate's pre-treatment intercept. One can additionally compare the paper's canonical SC and constrained Lasso (K=1) proxies, using the same null imputation, observed inputs and permutation rule. Methods return a point estimate, the p value of the zero-effect test, the 90% effect interval/set obtained by inverting the test, and run status. u, rho or other oracle information must not be passed to methods; equal weighting at 1/J is the definition of DiD itself.
- **Scoring and replication.** 5000 complete panels are pre-registered to be attempted per scenario. Index s=0,...,3 by (b,rho)=(0,0),(0,0.6),(1,0),(1,0.6), and replicate r=1,...,5000 uses seed=20261203+10000*s+r, n=1; paired tau=0/1 scenarios share a seed. All methods use the same panel; inference is done independently per panel, and merging data across replicates to obtain artificially narrow intervals is forbidden. Point estimates report bias and RMSE; tests report size for null scenarios and power for nonzero scenarios; intervals report nominal 90% coverage, length and Monte Carlo standard errors. First report the four source null scenarios and the four local extensions separately, then aggregate by equal weight within each group, avoiding counting multiple scenarios as multiple mechanisms.

Interval inversion is a numerical step in the later comparison, planned to start on [-8,8] with step 0.01, doubling outward and refining endpoints to 0.001 when the edge is reached; if the pre-set maximum range [-128,128] is reached and still touches the edge, it is marked as boundary-unresolved, and grid endpoints are not treated as finite confidence bounds. When the acceptance set is disconnected, all components are retained, coverage is judged by set membership, and length is the sum of component lengths. This grid rule is a local comparison plan and is not attributed to any paper default.

All attempts retain status. Exceptions, invalid p values, non-convergence, NaN and missing values are all recorded as failures, and failure rates are reported; bias/RMSE also report the number of successful samples. Primary size/power uses all attempts as the denominator, failures do not count as rejections, and rejection rates conditional on successful samples are additionally reported; primary coverage uses all attempts as denominator, failures count as uncovered, and success-conditional coverage is additionally reported. Lengths are computed only over successful valid sets with the denominator made explicit; an empty acceptance set counts as coverage failure with length 0, an unbounded set has infinite length and is listed separately, and silent deletion is not done. The current ZIP does not contain these fitting methods or claim that their comparison has been completed.

## Materials and access

- **Public materials.** The journal DOI and fixed-version author manuscript are above; the local PDF is at paper/D09_Chernozhukov2021_JASA_ConformalInference_DiD.pdf. The contribution folder and ZIP provide collection.json, card.md, config.json, schema.csv, generator.py, truth.py, verify.py, requirements.txt and checks/report.json, checks/sample.json. The ZIP additionally carries the student-package-generated MANIFEST.json recording full file hashes. The source paper is cited only and is not redistributed in the ZIP; no third-party code or real data is copied. The new code is an AI-assisted independent implementation, and no additional public distribution license is specified on the user's behalf.
- **Reproduction and protected materials.** Python 3.12.14, numpy==2.3.5 was the local verification environment. requirements.txt pins NumPy, and the contribution code requires only Python>=3.10 plus that dependency. There are no confidential parameters, external training data or API dependencies; full parameters, sampling order, seeds, the truth program and small-sample evidence are all delivered locally. checks/sample.json keeps per scenario the first 8 rows of the n=128 check and is not a complete formal evaluation dataset. To regenerate, first prepare the dependency, then from the task2 root run:

```bash
python3 DGP_学生参考包/collect.py check DGP/D8/did-chernozhukov-2021-equal-weight-ar1-v1 --run --n 128 --seed 1729
python3 DGP_学生参考包/collect.py pack DGP/D8/did-chernozhukov-2021-equal-weight-ar1-v1 --out DGP/D8/did-chernozhukov-2021-equal-weight-ar1-v1.zip
```

When a same-named ZIP already exists, pack refuses to overwrite it, so rerun the pack with a different output path. To run a scenario independently, import generate, truth, verify inside the contribution directory and select that scenario object from config.json; no manual parameter entry is needed. The method side in evaluation receives only the observed panel and fixed design labels.

Only the local contribution, proposal, verification and packaging were completed this time; no GitHub branch, commit, PR or remote upload was created. A student-package pass status only means that local format, replay and the listed checks succeeded; the full inference comparison has not been run.
