# Staggered adoption with additive two-way fixed-effects outcomes

## Research question

- **Primary domain.** did
- **Keywords.** Staggered adoption; Additive two-way fixed effects; Sharp null; Unit-level treatment selection; Parallel trends.
- **Question and intended use.** This is a candidate benchmark design for a sharp-null DiD task with multiple states adopting at different years. It implements the additive untreated potential-outcome mechanism in Section 6, equation (14), of Ben-Michael, Feller and Rothstein (2022), with dimensions calibrated to their teacher collective-bargaining application. The implementation uses an independent local recalibration because the article does not publish its exact equation-(14) parameter object.
- **Behavior under test.** The design tests whether DiD methods recover a zero average treatment effect when adoption is staggered and selection depends on a persistent unit effect, while untreated outcomes have a common additive calendar trend. Differencing removes the time-invariant state effect and the common year effects satisfy parallel trends. The article compares uniform-weight DiD with partially pooled synthetic controls under this data-generating process.

## Study design and data source

- **Motivation and references.** The primary source is Eli Ben-Michael, Avi Feller and Jesse Rothstein, [“Synthetic controls with staggered adoption”](https://doi.org/10.1111/rssb.12448), *Journal of the Royal Statistical Society: Series B (Statistical Methodology)*, 84(2), 351–381 (2022). Section 6, equation (14), printed page 373 / PDF page 23, gives the additive untreated outcome model, zero-mean normalization and variance-calibration recipe. Printed page 374 / PDF page 24 gives the sharp null, N=49, T=39, adoption hazard and fixed application treatment times. The [authors' augsynth tutorial at commit 7e70072232fe75057aa8b5d7af08c7e1aef53ae8](https://github.com/ebenmichael/augsynth/blob/7e70072232fe75057aa8b5d7af08c7e1aef53ae8/vignettes/multisynth-vignette.Rmd) links the Paglayan panel and specifies 1959–1997 after excluding Washington, DC and Wisconsin. The data source is [Paglayan (2019), Harvard Dataverse, DOI 10.7910/DVN/WGWMAV](https://doi.org/10.7910/DVN/WGWMAV), file `Paglayan Dataset.tab`, persistent ID `doi:10.7910/DVN/WGWMAV/3UHTLP`.

  The article says to estimate equation (14) using untreated observations but does not give the resulting parameter vector. This contribution interprets untreated observations as the 1,086 untreated state-year cells in the 49-state panel, including pre-adoption periods for eventual adopters. It refits additive state and year effects, then uses the sample variance of its 49 recentered state effects and residual SSE divided by 999 degrees of freedom. These are a documented local recalibration, not claimed to be the authors' original exact settings. The Dataverse record says use information is limited; the raw TSV is not redistributed, and sharing the derived settings requires rights review.
- **Population and sampling.** The source-calibrated panel has 49 state-like units and 39 annual outcomes from 1959 through 1997. Each table row is one independently generated unit and contains the full 39-year trajectory, so n counts units rather than unit-year cells. The fixed adoption opportunities are 1965, 1966, 1968, 1969, 1970, 1971, 1972, 1973, 1974, 1975, 1976, 1978, 1984 and 1987. At each opportunity, each not-yet-treated unit faces a hazard depending on its latent unit effect. The local hazard and unit-effect variance imply 29.30 treated units in expectation at N=49, close to the article's “around 30.” Rows are independent; outcomes within a row share a state effect and are not independent repeated observations.

## DAG and identification

- **Variables and causal structure.** `U` is an unobserved persistent state effect. It shifts each state's untreated outcomes and determines its treatment hazard. `G` is first treatment year, with zero for never treated. `T` is the fixed calendar-year index, `A_t` is absorbing treatment status and `Y_t` is the outcome. In the registered sharp-null scenario the treatment effect is exactly zero, so there is no substantive `A_t -> Y_t` arrow. Nonzero effects in the verifier are special-case diagnostics and are not contributed scenarios.
- **DAG edges.** `U -> G, U -> Y, G -> A, T -> A, T -> Y`
- **Assumptions.** Consistency, no anticipation, no interference between states, independent state-level sampling and independent mean-zero outcome innovations are assumed. Adoption follows the specified hazard at the fixed opportunities. Untreated outcomes have a common additive year effect and a time-invariant state effect, so untreated changes are common across states and the DiD parallel-trends condition holds. The logistic hazard is interior for finite U; this design does not assert a uniform overlap bound over the unbounded Gaussian support.

```mermaid
flowchart LR
  U["U (latent state effect)"] --> G["G (first adoption year)"]
  U --> Y["Y (annual outcome)"]
  G --> A["A (treatment status)"]
  T["T (calendar year)"] --> A
  T --> Y
```

## Variables and data-generating process

- **Variables and observed input.** The returned numeric table contains `unit_id`, `G`, `A_1959`–`A_1997` and `Y_1959`–`Y_1997`. `unit_id` is an arbitrary row identifier. `G=0` means never treated; finite G is the adoption year and is redundant with the full treatment history. The latent unit effect and all disturbances are internal to the generator. No individual counterfactual outcome or truth label is returned.
- **Draw order and scenarios.** The one named scenario is `section6_equation14_sharp_null_recalibrated`. For each unit, draw one U and 39 independent outcome innovations. In increasing order over the fixed opportunities, draw independent assignment uniforms for units not yet treated and set G at the first successful draw. Form the absorbing treatment path and observed outcomes. The contributed scenario fixes tau=0. The package check uses n=128 solely to exercise the interface; the source-calibrated size is N=49 and T=39.

### Structural equations

- **Structural parents.** `U -> G, U -> Y, G -> A, T -> A, T -> Y`

For independent units `i=1,...,N` and years `t=1959,...,1997`, draw the latent effect and outcome innovations, then generate untreated potential outcomes:

```math
\begin{aligned}
U_i &\overset{\mathrm{iid}}{\sim}\mathcal{N}(0,\widehat{\sigma}_U^2),\\
\epsilon_{it} &\overset{\mathrm{iid}}{\sim}\mathcal{N}(0,\widehat{\sigma}_\epsilon^2),\\
Y_{it}(\infty) &= c+U_i+\gamma_t+\epsilon_{it}.
\end{aligned}
```

For each fixed opportunity `g` in ascending order, a unit that has not yet adopted receives an independent treatment draw:

```math
\begin{aligned}
p_i &= \mathrm{expit}(-2.7-U_i),\\
R_{ig}\mid U_i,G_i=0 &\sim\mathrm{Bernoulli}(p_i),\\
G_i &= g \quad\text{at the first opportunity with }R_{ig}=1,\\
G_i &= 0 \quad\text{if every opportunity draw is zero.}
\end{aligned}
```

Treatment is absorbing, and the registered source scenario is the sharp null:

```math
\begin{aligned}
A_{it} &= \mathbb{1}(G_i>0,\ t\geq G_i),\\
Y_{it}(s) &= Y_{it}(\infty)+s\tau,\qquad \tau=0,\\
Y_{it} &= Y_{it}(A_{it})=Y_{it}(\infty).
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| `i`, `N`, `n` | Unit index and table size | Independent state-like units; source N=49. The local collection check requests n=128. |
| `t`, `T` | Calendar year and panel length | t=1959,...,1997; T=39. |
| `U_i` | Latent state effect | Normal with mean zero and local variance 0.04035092317339833; shared across all years for unit i; affects adoption and outcome level. |
| `c` | Outcome intercept | 8.54708318948253 from the local untreated-cell fixed-effects refit. |
| `gamma_t` | Fixed calendar effect | For 1959,...,1997 in order: `[-0.7835043037682519, -0.7093778425437651, -0.6659269547886562, -0.6254209098906947, -0.5934012445845753, -0.5654252507070319, -0.47818500565708527, -0.41737412932477663, -0.32475159599143893, -0.31959198165896446, -0.21715697035306475, -0.21975490260565628, -0.12087691876727086, -0.11781217933314242, -0.04372515872266075, -0.07729209401570564, -0.04867665944037386, 0.028323567660455684, 0.06083313908903426, 0.08422476261033524, 0.16073373761033027, 0.13718563761033303, 0.1326830376103344, 0.15655448761033464, 0.19305653761033548, 0.2522648359881121, 0.2877560026547798, 0.31419972487700204, 0.3278405226244362, 0.3729779638009061, 0.3988413755656113, 0.4126657285067885, 0.3949780814479644, 0.3951587873303176, 0.4041325814479644, 0.43319834615384634, 0.4439430814479637, 0.45472775791855274, 0.4819744049773765]`; its mean is zero. |
| `epsilon_it` | Outcome innovation | Independent across units and years; Normal(0, 0.006908399089110132). |
| `H` | Adoption opportunities | {1965,1966,1968,1969,1970,1971,1972,1973,1974,1975,1976,1978,1984,1987}, from the selected application panel. |
| `theta0`, `theta1` | Adoption-logit coefficients | theta0=-2.7, theta1=-1.0, as reported for equation (14). |
| `G_i` | First adoption year | First successful opportunity draw; zero denotes never treated. |
| `R_ig` | Adoption assignment draw | Bernoulli(expit(theta0+theta1 U_i)), independent across units and opportunities while G_i=0. |
| `A_it` | Treatment status | 1(G_i>0 and t>=G_i). |
| `tau` | Constant treatment effect | Zero in the registered sharp-null scenario; nonzero only in verifier special cases. |
| `ATT_{0:9}` | Average effect over event times | Equal average across eventually treated units and k=0,...,9; exact truth 0. |
| `unit_variance`, `error_variance` | Local calibration scales | Fit on 1,086 untreated cells with 49 state and 39 year effects and an intercept. State-effect sample variance uses ddof=1; residual df=999. |
| `seed` | Local random stream | One NumPy default_rng(seed) per table; local check seed 1729. |

The authors' paper provides the panel dimensions, sharp null, adoption coefficients and the instruction to estimate variances from untreated observations. The exact estimates above are local recalibration outputs, not source-reported values. `calibration.json` and `recalibrate.py` document the data hash and calculation.

## Data-generating process and estimand

- **Estimand.** `ATT_{0:9}`. Let J be the number of eventually treated units. The target is the equally weighted average across those units and the first ten event times, k=0,...,9. From `Y_it(s)=Y_it(infinity)+s*tau` with the registered `tau=0`, `ATT_{0:9}=0` outcome units exactly.
- **Truth check.** `truth.py` returns the exact structural value and zero numerical error. `verify.py` independently subtracts the potential-outcome expressions at rational test values, verifies sharp-null invariance to treatment reassignment and exercises nonzero treatment-path special cases. It also compares simulated adoption proportions with a separate Gauss-Hermite integration of the logistic hazard and checks within-panel covariance summaries. These checks do not prove identification or interval coverage.

## Benchmark comparison

- **Output and comparator.** Each estimator receives the same full panel and returns an estimate of `ATT_{0:9}`. The primary comparator is the paper's equation-(9) DiD estimator with uniform weights over donor units, averaging two-period contrasts across each treated unit's pre-treatment lags. Partially pooled synthetic control can be included as an additional method. All methods use the same generated panel.
- **Scoring and replication.** A proposed follow-up is 1,000 attempted panels at N=49, T=39, with paired inputs across methods and reproducible table seeds. Report bias, RMSE, and, for interval methods, 95% coverage and interval length. Report attempts, successful fits, invalid intervals and failures; do not silently replace failed runs. This replication count is a proposed evaluation setting, not a recovered author setting. No estimator comparisons, bootstrap or coverage experiments are part of this local DGP contribution.

## Materials and access

- **Public materials.** The [journal article](https://doi.org/10.1111/rssb.12448), [pinned author tutorial](https://github.com/ebenmichael/augsynth/blob/7e70072232fe75057aa8b5d7af08c7e1aef53ae8/vignettes/multisynth-vignette.Rmd) and [Harvard Dataverse project](https://doi.org/10.7910/DVN/WGWMAV) document the mechanism and calibration input. The raw TSV and publisher PDFs are excluded. Dataverse notes limited use information; review sharing terms for derived settings before public redistribution.
- **Reproduction and protected materials.** Install the mechanism's `requirements.txt`; from the student reference-pack root run `python3 collect.py check ../DGP/ND1/did-ben-michael-2022-staggered-twfe-v1 --run --n 128 --seed 1729`. The contribution folder contains the eight collection files, calibration provenance and local check evidence. No author parameter file, private test bank or raw data is included. AI assisted source transcription, implementation and documentation. A local machine PASS is not scientific acceptance.
