# Staggered adoption with random calendar AR3 coefficients under a sharp null

## Research question

- **Primary domain.** did
- **Keywords.** Staggered adoption; Outcome-history selection; Time-varying autoregression; Common random coefficients; Sharp null; Recalibrated adaptation
- **Question and intended use.** How do difference-in-differences and partially pooled synthetic-control estimators recover the average post-adoption effect when treatment is selected from recent outcome histories and the untreated outcome dynamics change across calendar time? This is a source-based candidate mechanism for local scientific review, using the random-effects AR(3) design family in Ben-Michael, Feller and Rothstein (2022). It is a newly calibrated adaptation, not an exact reconstruction of their simulation parameters. The target is the equal-unit, equal-event-time ATT over the first 11 post-adoption periods.
- **Behavior under test.** The sharp null fixes every treatment effect at zero, while the three-lag adoption hazard can select units with different subsequent untreated trends. Common time-specific random slopes make pooled balance insufficient in some realizations. This design tests the effect of history selection and changing dynamics on estimation and interval coverage. It does not impose ordinary unconditional parallel trends. The separate additive and factor-model designs from the same paper are outside this contribution.

## Study design and data source

- **Motivation and references.** [Synthetic controls with staggered adoption](https://doi.org/10.1111/rssb.12448), Eli Ben-Michael, Avi Feller and Jesse Rothstein, *JRSS-B* 84(2), 351–381 (2022), Section 6, printed pp. 373–374, Eq. (16), specifies hierarchical AR(3), 8 times the estimated random-coefficient standard deviation, 49 units, 39 periods, the application adoption dates, the logit history-selection rule and a sharp null. Section 2, pp. 355–357, defines the event-time target and time-indexed AR coefficients. The [author-hosted journal PDF](https://jesse-rothstein.com/wp-content/uploads/2022/04/Ben-Michael_Feller_Rothstein_jrsssb_84_2_351.pdf) was inspected. The 2022 volume year is used despite online publication in December 2021.

  The calibration data are Agustina Paglayan's [Replication Data for Public-Sector Unions and the Size of Government](https://doi.org/10.7910/DVN/WGWMAV), [data file 3UHTLP](https://doi.org/10.7910/DVN/WGWMAV/3UHTLP), Dataverse file `3131596`. The author [augsynth data vignette](https://github.com/ebenmichael/augsynth/blob/7e70072232fe75057aa8b5d7af08c7e1aef53ae8/vignettes/multisynth-vignette.md) documents the 1959–1997 filter and DC/WI exclusion. The inspected current and 2022 repository trees did not provide the Section 6 calibration script. Exact author coefficients, preprocessing, initialization and random-effect covariance were not recovered.

  The [author's simulation presentation](https://ebenmichael.github.io/assets/research/ocis.pdf#page=52) specifies `rho_t ~ N(rho_bar, Sigma)`, with a full covariance matrix. The current package instead uses independent calendar-year random slopes with diagonal covariance. This is a known structural discrepancy. A full-covariance refit using the current local centering and untreated-cell rule produced extreme trajectories and no never-treated units in the collector seed, so it is not used as a substitute for the unavailable author parameters. The author script, fitted `mu_rho`, `Sigma`, innovation variance, preprocessing and initialization remain necessary for an author-parameter reproduction.

  The current runnable package is explicitly a local reconstruction: it centers log expenditures using untreated cells, fits diagonal calendar-year random AR slopes by REML, and initializes the first three outcomes from an aggregate Gaussian fitted across all 49 states. Its fixed values and implementation are in `config.json`, `calibration.json` and `calibrate.py`; they are not attributed to the authors. The working mixed-model calibration treats lagged predictors as given and is not claimed to be the exact longitudinal likelihood.
- **Population and sampling.** A synthetic state panel represents log per-pupil educational expenditure dynamics. Each output row is one complete 39-period unit history; `n` is the number of units. The source-sized configuration uses `n=49`, corresponding to 1,911 unit-time observations; the collection smoke check uses `n=128` unit trajectories. Conditional on the common calendar coefficient path, unit initial histories and disturbances are independent; units are dependent marginally through those shared coefficients and repeated observations within a unit are serially dependent. Independent seeds generate independent panels. No actual state records are returned.

## DAG and identification

- **Variables and causal structure.** The diagram shows a single eligible adoption period, repeated in chronological order. `X1,X2,X3` are the three lagged observed outcomes; `X_latent` is the current panel-wide AR coefficient vector. `A_prev` is the preceding observed treatment status. `B` is the internal candidate adoption draw, and `A` is current absorbing treatment status. `Y` is the current observed outcome. At other periods candidate adoption is fixed at zero. Previous Y values become later X values; this is a time-unrolled graph rather than a causal cycle. The final observed `G` is the deterministic first period with `A=1`, encoded as 0 if no adoption occurs. There is no `A -> Y` edge in this sharp-null scenario.
- **DAG edges.** `X1 -> B, X2 -> B, X3 -> B, B -> A, A_prev -> A, X1 -> Y, X2 -> Y, X3 -> Y, X_latent -> Y`

```mermaid
flowchart LR
  X1["X1 (one-period outcome lag)"] --> B["B (candidate adoption)"]
  X2["X2 (two-period outcome lag)"] --> B
  X3["X3 (three-period outcome lag)"] --> B
  B --> A["A (current treatment)"]
  A_prev["A_prev (past treatment)"] --> A
  X1 --> Y["Y (current outcome)"]
  X2 --> Y
  X3 --> Y
  X_latent["X_latent (shared current AR slopes)"] --> Y
```

- **Assumptions.** Consistency, no anticipation and no interference between units apply to the intervention. The registered sharp null states that every potential-onset outcome path equals the never-treated path. This makes the simulator's treatment contrasts exactly known; it does not establish observational identification under unrestricted alternatives. Conditional on the coefficient path and past outcomes, adoption uses an independent uniform and current/future innovation draws are independent of that decision. Ordinary unconditional parallel trends is intentionally not imposed: selection uses recent outcomes and outcome dynamics vary across time. Positive mathematical hazards have no uniform overlap bound; finite panels may have no treated units or no usable donors. No exact SCM balance, asymptotic approximation, unconditional iid unit sampling or CI validity is asserted by the collection checks.

## Variables and data-generating process

- **Variables and observed input.** Methods receive exactly `unit_id,G,A01,Y01,...,A39,Y39`. Outcomes are centered natural-log expenditure measurements with real support. Treatment columns are binary and absorbing, `unit_id` is a synthetic integer label, and `G` is a 1-based onset or the finite never-treated sentinel 0. There is no outcome missingness. Each period `t` maps to year `1958+t`; converting the wide table to long form must retain the unit and calendar indices. Latent coefficients, innovations, candidate hazards, full counterfactual arrays, target values and individual effects are not method inputs. The three active predictors at any adoption/outcome step are outcome lags, not 39 independent baseline covariates.
- **Draw order and scenarios.** There is one scenario, `recalibrated_sharp_null`. The fixed parameters below are not redrawn across tables. A nonnegative integer seed is split into three independent PCG64 streams by `SeedSequence(seed).spawn(3)`: calendar coefficients, unit initial histories/outcome innovations, and adoption uniforms. Draw the 36×3 coefficients, then the `n` Gaussian initial histories and `n×36` Gaussian innovations, recursively compute outcomes, and sweep the 14 allowed adoption times. Computing the full outcome path before adoption is equivalent to chronological drawing under this sharp null because adoption never changes outcomes. There is no stationarity truncation, path clipping, cohort-size enforcement, overlap clipping or rejection/resampling of inconvenient panels. Different seeds or unit counts are not additional mechanism families.

### Structural equations

- **Structural parents.** `X1 -> B, X2 -> B, X3 -> B, B -> A, A_prev -> A, X1 -> Y, X2 -> Y, X3 -> Y, X_latent -> Y`

The source calendar and hazard coefficients are retained. The following centering, fitted coefficients, diagonal covariance and Gaussian initial distribution are local reconstructed settings; the author presentation specifies a full covariance `Sigma`, so the diagonal covariance is a known discrepancy. Let `C` be a fixed source-data calibration constant. In calibration only, for untreated source cells,

```math
\begin{aligned}
C&=8.308750296593,\qquad y^{\mathrm{cal}}_{it}=\log(\mathrm{expenditure}_{it})-C,\\
y^{\mathrm{cal}}_{it}&=\sum_{\ell=1}^3(\mu_\ell+b_{t\ell})y^{\mathrm{cal}}_{i,t-\ell}+\epsilon^{\mathrm{cal}}_{it},\\
b_{t\ell}&\sim N(0,s_\ell^2),\qquad \epsilon^{\mathrm{cal}}_{it}\sim N(0,\sigma^2).
\end{aligned}
```

The likelihood treats predictors as given; independent random slopes are grouped by year, with no fixed intercept. The source panel has 939 untreated cells with three available lags in 36 years. Refit once to obtain the following fixed parameter vectors:

```math
\begin{aligned}
\mu&=(0.8386579619517582,\ 0.4145981121584605,\ -0.26157682372603414)^\top,\\
s&=(0.011698431113114421,\ 0.03999171465031392,\ 0.10862295378996308)^\top,\\
\sigma&=0.05787662814642028,\\
m_0&=(-0.5451714108787149,\ -0.4710449496542253,\ -0.42759406189912313)^\top,\\
V_0&=\begin{pmatrix}
0.06097040656375381&0.06019415166386092&0.05860315253275991\\
0.06019415166386092&0.06103680118545505&0.05951560568094708\\
0.05860315253275991&0.05951560568094708&0.05867292081922855
\end{pmatrix}.
\end{aligned}
```

The simulated probability law is:

```math
\begin{aligned}
(Y_{i1},Y_{i2},Y_{i3})^\top&\overset{\mathrm{iid}}\sim N_3(m_0,V_0),\\
\xi_{t\ell}&\overset{\mathrm{iid}}\sim N(0,1),\qquad
\rho_{t\ell}=\mu_\ell+8s_\ell\xi_{t\ell},\quad t=4,\ldots,39,\ \ell=1,2,3,\\
\epsilon_{it}&\overset{\mathrm{iid}}\sim N(0,\sigma^2),\\
X_{\ell,it}&=Y_{i,t-\ell},\qquad X_{\mathrm{latent},t}=(\rho_{t1},\rho_{t2},\rho_{t3})^\top,\\
\mu_a(x;r)&=r_1x_1+r_2x_2+r_3x_3,\qquad a\in\{0,1\},\\
Y_{it}(\infty)&=\mu_0(X_{it};\rho_t)+\epsilon_{it},\qquad t=4,\ldots,39.
\end{aligned}
```

Here each `rho_t` is shared by all units; it is independent across calendar periods and independent of every initial-history, outcome-innovation and adoption draw. Both arm means are identical; no intercept or treatment term is added to the AR recursion. Initial histories are iid across units and independent of all later draws. Random coefficients have unbounded Gaussian support and no stability filtering.

```math
\mathcal S=\lbrace 7,8,10,11,12,13,14,15,16,17,18,20,26,29\rbrace.
```

```math
\theta_0=\log(0.04),\qquad \theta_1=-2,\qquad
\mathrm{expit}(z)=\frac{1}{1+e^{-z}}.
```

```math
H_{it}=X_{1,it}+X_{2,it}+X_{3,it},\qquad
g(x)=\mathrm{expit}\bigl(\log(0.04)-2(x_1+x_2+x_3)\bigr).
```

```math
\epsilon_{A,it}\overset{\mathrm{iid}}\sim U(0,1),\qquad
B_{it}=\mathbf 1\bigl(\epsilon_{A,it}\lt g(X_{it})\bigr),\quad t\in\mathcal S.
```

```math
B_{it}=0\quad(t\notin\mathcal S),\qquad A_{i0}=0,\qquad
A_{it}=A_{i,t-1}+(1-A_{i,t-1})B_{it}.
```

```math
G_i=\min\lbrace t:A_{it}=1\rbrace\quad\text{if adoption occurs};\qquad
G_i=0\quad\text{otherwise}.
```

```math
Y_{it}(u)=Y_{it}(\infty)\quad\text{for every intervention onset }u,\qquad
Y_{it}=Y_{it}(G_i).
```

The adoption uniforms are independent across units and eligible periods and of every outcome draw. The outcome label `Y(G_i)` uses `G_i=0` to denote the never-treated path for storage only. Drawing candidate `B` values for already-treated units is harmless because the recurrence ignores them. The implementation returns factual Y under the null. Its stable expit can round to 0/1 for extreme finite-precision histories; it does not deliberately clip probabilities.

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| `i,n` | Synthetic unit and table size | `i=1,...,n`; one wide row per complete trajectory. Source size 49, collector size 128. `unit_id=i`. |
| `t,T`, `ell`, calendar year | Period, horizon and lag | `t=1,...,39`, `T=39`, `ell=1,2,3`; year=`1958+t`. |
| `y_cal`, expenditure, `C` | Calibration response and centering | Source `lnppexpend-C`; `C=8.308750296593` is the untreated-cell mean, fixed once. Raw expenditures and source records are not shipped. Centering is a local choice. |
| `mu,b,s`, `epsilon_cal` | Working mixed-model quantities | No fixed intercept, three fixed slopes and independent Gaussian calendar-year random slopes; residual Normal with variance `sigma^2`. Numeric fitted values are above; 939 cells, 36 years; diagonal REML reconstruction. |
| `m0,V0` | Initial-history parameters | Numeric vector/matrix above; fitted mean and unbiased covariance of centered first-three-year observations over all 49 states. Fixed, newly reconstructed. |
| `Y_i1,Y_i2,Y_i3` | Initial observed history | Gaussian `N_3(m0,V0)`, independent across units and of later disturbances. Columns `Y01,Y02,Y03`. |
| `xi`, `rho`, `X_latent` | Random calendar slopes | `xi~N(0,1)`; `rho_tl=mu_l+8*s_l*xi_tl`, unbounded; common across units within a time, independent across times/lags. Not exported. 8 is the article's SD multiplier, not a variance multiplier. |
| `sigma,epsilon_it` | Outcome innovation scale and draw | `sigma=0.05787662814642028`; independent Normal innovations across units/times and independent of coefficient, initial and adoption draws. |
| `X1,X2,X3`, `X_it` | Observed outcome lags | `X_l,it=Y_i,t-l`; a three-vector constructed from the complete observed Y history, not extra exported columns. |
| `x,r,mu_a(x;r)` | Conditional mean function and arguments | Real lag values `x`, calendar coefficients `r`; both arm means equal `r1*x1+r2*x2+r3*x3`. No additional term. |
| `S`, `theta0,theta1` | Eligible adoption periods and coefficients | Exact set above, derived from 14 distinct source adoption years; `log(0.04),-2` are source settings. No empirical cohort-size constraints. |
| `H,g,expit` | Lag-sum predictor and adoption link | `H=x1+x2+x3`; `g(x)=1/[1+exp(-log(0.04)+2*(x1+x2+x3))]`. Mathematical support `(0,1)`, no uniform overlap bound. |
| `epsilon_A,B` | Adoption disturbance and candidate | Independent Uniform draw at each eligible unit/time; Bernoulli threshold; `B=0` otherwise; internal candidate never exported. |
| `A_prev,A_it,G_i` | Absorbing treatment and first onset | Recurrence above with `A_i0=0`. Observed columns `A01`–`A39`; `G` records first onset, 0 means never in the panel. |
| `u,Y_it(u),Y_it(infinity),Y_it` | Potential onset and observed outcome | All onset paths identical under the sharp null; factual columns `Y01`–`Y39` contain centered log outcomes. Potential arrays are internal to verification. |
| `J,k,K,ATT_k,ATT` | Target indices and averages | `J` is realized treated count, `k=0,...,K`, `K=10`. Equal treated-unit and event-time weighting; definition below applies when `J>0`. |
| `seed`, streams | Reproducibility rule | Nonnegative integer seed, PCG64, three spawned streams in coefficient/outcome/adoption order; seed 1729 for collection, 20261204 for independent diagnostics. |

## Data-generating process and estimand

- **Estimand.** ATT. For `J=sum_i 1{G_i>0}>0`,

  ```math
  \mathrm{ATT}_k=\frac1J\sum_{i:G_i>0}\{Y_{i,G_i+k}(G_i)-Y_{i,G_i+k}(\infty)\},\quad k=0,\ldots,10,
  \qquad \mathrm{ATT}=\frac1{11}\sum_{k=0}^{10}\mathrm{ATT}_k=0.
  ```

  The contrast is adoption at the unit's actual onset versus never adoption, on the centered natural-log scale. All allowable onsets are at most 29, so the 11-event-time horizon fits within 39 periods. Weights do not favor earlier adopters with more calendar follow-up. Every potential contrast is zero by construction. A realized panel with `J=0` has no empirical ATT; retain it as a design failure. The constant-zero contrast law does not authorize claiming a valid DiD estimator under unrestricted alternatives.
- **Truth check.** `truth.py` returns analytic value 0 and approximation error 0. `verify.py` independently solves a 39×39 lower-triangular system and compares with sequential recursion, reconstructs hazard thresholds by a different logistic calculation, checks treatment timing/absorption and the exact observable set, evaluates every eligible onset under common exogenous draws, and checks the zero-AR white-noise special case. The executed 49-unit diagnostic at seed 20261204 gives maximum trajectory disagreement `2.4869e-14`, hazard disagreement `8.8818e-16`, and zero intervention contrasts. These routes share the documented config, NumPy RNG and null premise; they do not validate unavailable author calibration or CI coverage. The rebuilt calibration is also checked by direct covariance blocks versus a profiled low-rank likelihood, differing by `1.59e-12` in the objective and `8.05e-15` in fixed slopes.

  The fixed 32-seed audit at `n=49` found 0 empty-treated panels, 11 panels with no never-treated units, and maximum absolute centered outcome about `3368.965`. These are retained failures/limitations of the reconstructed inflated-Gaussian law, not source-paper results. Unbounded random slopes can yield explosive finite-horizon paths and extreme hazards. The checker tests finite draws on specified seeds, not global path stability.

## Benchmark comparison

- **Output and comparator.** The prospective comparison follows Eq. (9) in the paper. For treated unit `j` with onset `G_j`, event time `k=0,...,10`, selected pre-onset count `L_j`, and fixed donor set `D_jK={i:G_i=0 or G_i>G_j+K}`, define uniform donor weights `gamma_ij=1/|D_jK|` and

  ```math
  \widehat{\tau}^{\mathrm{DiD}}_{jk}
  =\frac{1}{L_j}\sum_{\ell=1}^{L_j}\left[
  (Y_{j,G_j+k}-Y_{j,G_j-\ell})
  -\frac{1}{|D_{jK}|}\sum_{i\in D_{jK}}
  (Y_{i,G_j+k}-Y_{i,G_j-\ell})\right].
  ```

  Average these unit estimates equally, `ATT_hat_k = J^-1 sum_{j:G_j>0} tau_hat_jk`, then average event times equally, `ATT_hat = (K+1)^-1 sum_{k=0}^K ATT_hat_k`. The donor set remains fixed through the 11-period window and includes only never-treated or not-yet-treated-through-`G_j+K` units. Prespecify `L_j` for all methods before estimator evaluation. Also compare partially pooled SCM with intercept shifts: separate SCM (`nu=0`), fully pooled SCM (`nu=1`), and one prespecified partial-pooling rule/heuristic, all using the same observed histories. No method receives latent coefficients, innovations or target labels. A zero-returning oracle is not a competing estimator. This package implements the mechanism and checks only; it does not fit these estimators.
- **Scoring and replication.** Proposed evaluation: 1,000 attempted panels at `n=49,T=39`, seeds 1–1000, one common table per seed for all methods, with the single registered scenario weighted 1. Report bias, RMSE, mean absolute error, method failure rate and successful-run denominators; event-time results remain separate from the equal-event-time overall ATT. For nominal 95% intervals report coverage and mean length. Retain panels with empty treated groups, missing donor sets, numerical instability or absent estimates in attempted-replicate failure counts; do not redraw or exclude them silently. Count missing/invalid intervals as noncoverage for attempted-replicate coverage and additionally report conditional coverage among successful intervals. Distinguish design failures shared by all methods from method-specific optimization failures. These are planned comparisons, not completed results. Actual execution is the bounded generator/analytic checks and the `n=128,seed=1729` collection check, with additional source-size verification. No PFN, full bootstrap or 1,000-panel estimator experiment was run.

## Materials and access

- **Public materials.** The linked journal article, [versioned preprint record](https://arxiv.org/abs/1912.03290), Paglayan dataset/file DOI and version-pinned author vignette provide the source trail. Article PDF SHA-256 is `31fde53b3ea3e3fa3346c83c9c2cb40a0182ee6e0410b116522abea0d1ba91e1`; the downloaded source table hash is `c0dba64d5809103d25c365ab488501eb96d61257fb774bfaac25f1f65b4daa96`. Raw data, article PDFs and author code are excluded. Dataverse metadata gives limited information on permitted use, so no blanket redistribution license is inferred. The generator and calibration scripts are independently authored implementations; source-data and software rights and independent mechanism counting remain for scientific review. AI assisted source reading, code and drafting, without signing an independent-person reproduction or scientific acceptance.
- **Reproduction and protected materials.** The sibling `did-ben-michael-2022-staggered-random-ar3-v1.zip` contains eight standard files, aggregate `calibration.json`, optional `calibrate.py`, actual `checks/report.json` and `checks/sample.json`, and a per-file SHA-256 manifest. The adjacent contribution directory exposes the same sources. Python 3.12.14 with NumPy 2.3.5 was used. From the project root containing `DGP/` and `DGP_学生参考包/`, run:

  ```bash
  python3 DGP_学生参考包/collect.py check DGP/ND3/did-ben-michael-2022-staggered-random-ar3-v1 --run --n 128 --seed 1729
  ```

  Use `generate(config,49,seed)` for a source-sized panel, where `config` is the selected scenario object. Generation requires only NumPy; optional recalibration needs SciPy 1.16.3 and an externally obtained source table: `python3 calibrate.py /path/to/paglayan.tab --out /path/to/rebuilt-calibration.json`. Rebuilding does not automatically change registered parameters. All implemented settings and seeds are available locally for maintainer review; no protected official test bank has been constructed. This proposal is prepared locally; no PR, upload or GitHub branch is created. Author-exact calibration, panel-interface approval, source-use rights and independent scientific review remain unresolved.
