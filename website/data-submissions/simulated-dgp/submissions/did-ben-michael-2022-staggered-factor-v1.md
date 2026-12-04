# Staggered adoption with a two-factor interactive outcome process

## Research question

- **Primary domain.** `did`
- **Keywords.** Staggered adoption; interactive fixed effects; latent time-varying factors; logistic treatment selection; DiD parallel-trends stress test; sharp null.
- **Question and intended use.** Does a DiD estimator recover a zero average treatment effect when adoption timing depends on a latent unit effect and two latent factor loadings, while those loadings also generate time-varying outcome trends? This is a source-grounded benchmark candidate for studying staggered panel designs.
- **Behavior under test.** The sharp null makes the target known, while heterogeneous latent trends challenge the parallel-trends approximation used by ordinary DiD. The same observed panel can be given to DiD and staggered synthetic-control methods.

## Study design and data source

- **Motivation and references.** Ben-Michael, Feller, and Rothstein (2022), [*Synthetic Controls with Staggered Adoption*](https://doi.org/10.1111/rssb.12448), *JRSS-B*, 84(2), 351–381, Section 6, equation (15), printed pages 373–374. The paper calibrates its factor model to the teacher collective-bargaining application and compares DiD with partially pooled SCM. The calibration input is Paglayan (2018), [Harvard Dataverse DOI 10.7910/DVN/WGWMAV](https://doi.org/10.7910/DVN/WGWMAV), file persistent identifier `doi:10.7910/DVN/WGWMAV/3UHTLP`. The article text describes a `gsynth` fit, but its fitted factor paths, loading covariance, residual variance, and runnable fitting script were not recovered from the article/repository materials available here. This proposal uses a documented deterministic rank-two re-estimation from the public panel.
- **Population and sampling.** Each row is one independently sampled state-like unit. The source-calibrated panel has 49 units and 39 annual periods, 1959–1997; 32 units ever adopt and 17 are never treated. Observed cohort sizes are 2, 2, 2, 4, 6, 3, 1, 1, 2, 2, 3, 1, 2, and 1 across the 14 listed adoption years. The unit effect and two factor loadings are drawn jointly; outcome errors and adoption randomizations are independent across units. Within-unit outcomes are dependent through the shared unit terms and factor paths. One smoke-check table is generated at the source size, n=49.

## DAG and identification

- **Variables and causal structure.** The time-invariant unit effect `u_i` and loading vector `phi_i` affect both treatment adoption and outcomes. Fixed calendar time determines the shared period effect and indexes the common factors `mu_t`. Treatment is absorbing. The sharp null removes any causal arrow from treatment to outcome.
- **DAG edges.** `U -> D, U -> Y, P -> D, P -> Y, T -> D, T -> Y, M -> Y`

```mermaid
flowchart LR
  U["U (unit effect)"] --> D["D (absorbing treatment)"]
  U --> Y["Y (outcome)"]
  P["P (two unit loadings)"] --> D
  P --> Y
  T["T (calendar year)"] --> D
  T --> Y
  M["M (two common factors)"] --> Y
```

- **Assumptions.** Units are iid from the calibrated Gaussian superpopulation; there is no cross-unit interference; unit and outcome disturbances are independent across units; assignment follows the registered sequential hazard; treatment is absorbing. The target truth is known because treatment has no effect. The interactive term `phi_i^T mu_t` creates unit-specific trends, and selection depends on `phi_i`, so the usual parallel-trends condition for a simple DiD comparison does not generally hold. This is intentionally a DiD stress test, not a claim that the observed-data DiD estimand is identified by parallel trends.

## Variables and data-generating process

- **Variables and observed input.** The generated table contains `unit_id`, the 39 binary columns `D_1959`–`D_1997`, and 39 continuous columns `Y_1959`–`Y_1997`. It has one row per unit; the wide layout preserves panel dependence while keeping one independent sampling unit per row. Methods receive no latent effects, loadings, counterfactual outcomes, or truth column.
- **Draw order and scenarios.** Draw `(u_i,phi_i1,phi_i2)` jointly from the calibrated three-dimensional normal distribution. Use the fixed 39-row `time_effects` and `factor_paths` in the config. At each distinct observed eligible adoption year, assign not-yet-treated units with the stated probability and carry treatment forward. Draw 39 independent outcome errors per unit and construct outcomes. The released source-calibrated setting is one named scenario; changing n is a sample-size extension. The package check uses n=49 and seed 1729.

### Structural equations

- **Structural parents.** `U -> D, U -> Y, P -> D, P -> Y, T -> D, T -> Y, M -> Y`

The short graph IDs map to the equation symbols as follows: U is `u_i`, P is `phi_i`, T is calendar year `t`, M is `mu_t`, D is `D_it`, and Y is `Y_it`. The graph summarizes the complete absorbing assignment path at a given calendar year; its D node includes earlier adoption opportunities. It does not assert independence across periods. U and P are drawn jointly with the covariance below. Independent draw disturbances remain in the equations and are omitted from the substantive graph. There is no treatment-to-outcome edge under the sharp null.

Draw the three unit-level latent terms jointly and independently across units. The calibrated covariance used by this contribution is

```math
\begin{aligned}
(u_i,\phi_{i1},\phi_{i2})^\top&\overset{\mathrm{iid}}\sim\mathcal N_3(0,\widehat\Sigma),\\
\widehat\Sigma&=\begin{pmatrix}
0.05149240010785679 & -0.05518864355402804 & 0.028049053352286076 \\
-0.05518864355402805 & 0.3926939772298503 & -0.015382400869435806 \\
0.02804905335228608 & -0.015382400869435804 & 0.08302023471253915
\end{pmatrix}.
\end{aligned}
```

These are the contribution’s re-estimated parameters, not numeric values reported by the article. The matrix entries are copied from the existing config at stored precision. At each eligible adoption year, use an independent uniform to determine a candidate adoption. The first success starts an absorbing treatment path:

```math
\begin{aligned}
\mathcal H&=\{1965,1966,1968,1969,1970,1971,1972,1973,1974,1975,1976,1978,1984,1987\},\\
\mathrm{expit}(x)&=\frac{1}{1+e^{-x}},\qquad
\theta_0=-2.7,\quad\theta_1=-1,\\
\pi_i&=\mathrm{expit}\{\theta_0+\theta_1(u_i+\phi_{i1}+\phi_{i2})\},\\
\epsilon_{A,ig}&\overset{\mathrm{iid}}\sim\mathrm{Uniform}(0,1),\qquad
R_{ig}=\mathbb 1\{\epsilon_{A,ig}<\pi_i\},\quad g\in\mathcal H,\\
G_i&=\begin{cases}\min\{g\in\mathcal H:R_{ig}=1\},&\text{if any success occurs},\\
\infty,&\text{otherwise},\end{cases}\\
D_{it}&=\mathbb 1\{G_i\le t\},\qquad t\in\{1959,\ldots,1997\}.
\end{aligned}
```

The adoption uniforms are independent across units and eligible years and independent of the joint unit-level Gaussian draws and every outcome disturbance. Candidate successes after the first adoption have no effect. G is an internal first-adoption notation and is not an exported column. Outcomes follow the registered sharp-null law:

```math
\begin{aligned}
\alpha&=8.535819709393254,\qquad
\sigma^2=0.0022854844129635813,\\
\epsilon_{it}&\overset{\mathrm{iid}}\sim\mathcal N(0,\sigma^2),\\
Y_{it}(\infty)&=\alpha+u_i+\lambda_t+\phi_{i1}\mu_{t1}+\phi_{i2}\mu_{t2}+\epsilon_{it},\\
Y_{it}(1)&=Y_{it}(0)=Y_{it}(\infty),\qquad Y_{it}=Y_{it}(\infty).
\end{aligned}
```

Outcome disturbances are independent across units and years and independent of the unit-level draws and adoption uniforms. The Normal parameter `sigma^2` is the variance. The fixed intercept, covariance, residual variance, time effects and factor paths below are copied from `config.json` without recalibration. The 39 triples list `(lambda_t,mu_t1,mu_t2)` at full stored precision, so the law is reproducible without the raw panel.

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| `i,n` | Unit index and table size | Independent unit rows; source-calibrated size n=49. |
| `T,t` | Calendar year | Integers 1959–1997; 39 periods within each unit. |
| `U,u_i` | Unit effect | First coordinate of the jointly Gaussian unit vector. |
| `P,phi_i` | Two-dimensional unit loading | Last two coordinates of the same Gaussian vector; drives both adoption and heterogeneous trends. |
| `M,mu_t` | Common time-varying factors | Fixed 39-by-2 array, listed jointly with time effects below. |
| `lambda_t` | Common period effect | Fixed 39-element array, listed below. |
| `epsilon_it,sigma^2` | Outcome disturbance and variance | Independent Gaussian draws; variance 0.0022854844129635813. |
| `D,D_it` | Treatment indicator | Absorbing binary path; adoption is considered only in H. |
| `Y,Y_it,Y_it(a),a` | Factual outcome and arm-indexed potential outcome | a=0 or 1; both equal the never-treated outcome under the sharp null. |
| `H,g` | Eligible adoption years and one such year | The exact 14-year set is in the adoption equation. |
| `pi_i,expit` | Adoption probability and logistic link | The same unit-specific probability applies at each eligible opportunity before adoption. |
| `epsilon_A,R_ig` | Adoption uniform and candidate success | Independent Uniform(0,1); Bernoulli threshold as stated above. |
| `G_i` | Internal first-adoption year | First successful eligible year, infinity if no success; not exported. |
| `theta0,theta1` | Adoption-score coefficients | -2.7 and -1, respectively, from Section 6. |
| `Sigma_hat` | Joint covariance of unit effect and loadings | Matrix above, re-estimated from untreated cells; details in `calibration.py` and `config.json`. |
| `alpha` | Outcome intercept | 8.535819709393254, re-estimated during calibration. |
| `lambda_1959,mu_1959` | Fixed calibration for 1959 | `(-0.7722408236789673, 0.20471912194721065, 0.22902266098561772)` |
| `lambda_1960,mu_1960` | Fixed calibration for 1960 | `(-0.6981143624544774, 0.20371097079570516, 0.20529429920093648)` |
| `lambda_1961,mu_1961` | Fixed calibration for 1961 | `(-0.6546634746993756, 0.19817795858359785, 0.18715465126566472)` |
| `lambda_1962,mu_1962` | Fixed calibration for 1962 | `(-0.6141574298014164, 0.19571965138671038, 0.1620810882569983)` |
| `lambda_1963,mu_1963` | Fixed calibration for 1963 | `(-0.5821377644952939, 0.19510150546509722, 0.1390582310635437)` |
| `lambda_1964,mu_1964` | Fixed calibration for 1964 | `(-0.5541617706177429, 0.22218612454312517, 0.13430706761688882)` |
| `lambda_1965,mu_1965` | Fixed calibration for 1965 | `(-0.467092204444135, 0.22177335998351186, -0.007437873087027138)` |
| `lambda_1966,mu_1966` | Fixed calibration for 1966 | `(-0.4090041031936808, 0.2355313410403792, -0.05880205376284468)` |
| `lambda_1967,mu_1967` | Fixed calibration for 1967 | `(-0.3154389157266067, 0.14262939646880754, -0.07036227175304804)` |
| `lambda_1968,mu_1968` | Fixed calibration for 1968 | `(-0.31109460069380224, 0.13395975902787555, -0.12918841333584632)` |
| `lambda_1969,mu_1969` | Fixed calibration for 1969 | `(-0.21296234852743778, 0.08545512863412914, -0.09919974182077443)` |
| `lambda_1970,mu_1970` | Fixed calibration for 1970 | `(-0.21325508108434943, 0.11766392984552917, -0.10923249120014879)` |
| `lambda_1971,mu_1971` | Fixed calibration for 1971 | `(-0.11564355920694547, 0.05984202709868472, -0.09169405835281066)` |
| `lambda_1972,mu_1972` | Fixed calibration for 1972 | `(-0.11184110884510441, 0.13269824916755354, -0.13667357407372846)` |
| `lambda_1973,mu_1973` | Fixed calibration for 1973 | `(-0.04056564890097652, 0.04834537866160946, -0.11692999844088536)` |
| `lambda_1974,mu_1974` | Fixed calibration for 1974 | `(-0.0754113006277977, 0.10787969560510795, -0.18916561308691862)` |
| `lambda_1975,mu_1975` | Fixed calibration for 1975 | `(-0.046626554713296894, 0.11384571284167978, -0.17377220177823588)` |
| `lambda_1976,mu_1976` | Fixed calibration for 1976 | `(0.018981393133697306, 0.11986993301395904, -0.20018196103417138)` |
| `lambda_1977,mu_1977` | Fixed calibration for 1977 | `(0.05678360932036738, 0.06875910249316894, -0.12696327747286498)` |
| `lambda_1978,mu_1978` | Fixed calibration for 1978 | `(0.09042299196408678, 0.05930201063211356, 0.012787984222773347)` |
| `lambda_1979,mu_1979` | Fixed calibration for 1979 | `(0.16173197154983673, 0.010538170013147535, -0.044230833435087664)` |
| `lambda_1980,mu_1980` | Fixed calibration for 1980 | `(0.14555906616856115, 0.018096922973328898, 0.06361395062823934)` |
| `lambda_1981,mu_1981` | Fixed calibration for 1981 | `(0.14566908840263787, -0.06071456722407373, 0.1676421937843189)` |
| `lambda_1982,mu_1982` | Fixed calibration for 1982 | `(0.1751773423870131, -0.1098737955922798, 0.27412233291253424)` |
| `lambda_1983,mu_1983` | Fixed calibration for 1983 | `(0.21137866977155348, -0.1507548229218963, 0.28749077334668005)` |
| `lambda_1984,mu_1984` | Fixed calibration for 1984 | `(0.25937510130982927, -0.18265262895035037, 0.26480842435250024)` |
| `lambda_1985,mu_1985` | Fixed calibration for 1985 | `(0.2926866279112119, -0.1865625512443963, 0.2405713913569287)` |
| `lambda_1986,mu_1986` | Fixed calibration for 1986 | `(0.3172928528371645, -0.19751762118804053, 0.22702022625527749)` |
| `lambda_1987,mu_1987` | Fixed calibration for 1987 | `(0.3266565686299495, -0.19848832963364876, 0.12659921603704757)` |
| `lambda_1988,mu_1988` | Fixed calibration for 1988 | `(0.36523978719331757, -0.18803676383258658, 0.038701627570509954)` |
| `lambda_1989,mu_1989` | Fixed calibration for 1989 | `(0.3857626515431311, -0.20967643768129635, -0.011477310932952452)` |
| `lambda_1990,mu_1990` | Fixed calibration for 1990 | `(0.3956609507617532, -0.20260600365017356, -0.06470478954956688)` |
| `lambda_1991,mu_1991` | Fixed calibration for 1991 | `(0.37790194117058523, -0.19008248038290423, -0.07448572298465089)` |
| `lambda_1992,mu_1992` | Fixed calibration for 1992 | `(0.37552473778835294, -0.20138541453402378, -0.09785219173994102)` |
| `lambda_1993,mu_1993` | Fixed calibration for 1993 | `(0.38092409411507894, -0.17676284124173275, -0.15924329133648815)` |
| `lambda_1994,mu_1994` | Fixed calibration for 1994 | `(0.41055768395956954, -0.17409138577573086, -0.1541716471743702)` |
| `lambda_1995,mu_1995` | Fixed calibration for 1995 | `(0.419122755405447, -0.15707634312626406, -0.19302982706000096)` |
| `lambda_1996,mu_1996` | Fixed calibration for 1996 | `(0.42704494413798066, -0.1600997339421983, -0.22602274520071097)` |
| `lambda_1997,mu_1997` | Fixed calibration for 1997 | `(0.45495622225028115, -0.1494237293004359, -0.22545423024338554)` |

## Data-generating process and estimand

- **Estimand.** Average post-adoption treatment effect on treated units, `ATT_post`. For each treated unit, average `Y_it(1)-Y_it(0)` over its post-adoption periods, then average over treated units. The sharp null makes every unit-period contrast zero, so `ATT_post=0` outcome units.
- **Truth check.** `truth.py` returns the exact algebraic value 0. `verify.py` independently reconstructs a seeded panel from the registered equations and compares all treatment and outcome columns with the generator output. It separately computes the sharp-null contrast and checks absorbing assignment, eligible dates, calibration dimensions and covariance positive semidefiniteness.

## Benchmark comparison

- **Output and comparator.** Proposed, not executed: compare four estimators on the same wide panels: uniform-weight DiD, partially pooled SCM across its pooling parameter, partially pooled SCM with an intercept, and a directly fitted rank-two factor model. Figure 7 in the source also includes these four estimators and calls the fitted factor model an oracle comparator for its two-way fixed-effects and factor-model designs. This contribution will fit the factor model from the observed panel; methods will not receive latent effects or true factor loadings.
- **Scoring and replication.** Proposed, not executed: attempt 1,000 paired panels at n=49. For replicate r=0,...,999 use seed 20261204+r and give the same panel to every estimator. Report bias, absolute bias and RMSE relative to 0 among successful fits, plus attempted count, successful count, exceptions, convergence failures and failure rate. Keep all attempts in the failure-rate denominator; do not silently replace failed fits. No estimator comparison, bootstrap or coverage run is included in this package.

## Materials and access

- **Public materials.** The paper is linked by DOI above. The calibration input is the public Paglayan panel in Harvard Dataverse, DOI 10.7910/DVN/WGWMAV, file `doi:10.7910/DVN/WGWMAV/3UHTLP`. The 39-period calibration arrays and covariance are embedded in the contribution config; raw observations and the article PDF are not included.
- **Reproduction and protected materials.** The package contains the generator, truth, verifier, schema, exact config, and `calibration.py`. To regenerate calibration values, download the named Dataverse TSV separately and run `python3 calibration.py /path/to/Paglayan.tsv --out calibration.json`. To check the package from the task root, run `python3 DGP_学生参考包/collect.py check DGP/ND2/did-ben-michael-2022-staggered-factor-v1 --run --n 49 --seed 1729`. The documented factor fit is an adaptation because the article’s original fitted gsynth object and a runnable reproduction script were not recovered from the materials available here.
