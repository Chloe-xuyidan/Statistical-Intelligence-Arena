# Proximal indirect comparison with source outcomes missing at random

## Research question

- **Primary domain.** proximal
- **Keywords.** Transportability; Missing at random; Shifted latent effect modifiers; Outcome masking; Multiple robustness.
- **Question and intended use.** Can a target-population average treatment effect be recovered when unobserved effect modifiers shift between randomized trials and source-trial outcomes are selectively missing? This local evaluation candidate implements the observation mechanism in Supplement S6.3 of Su et al. (2026), using the complete-data law from Section 5.1. Proximal inference is the primary domain because proxies identify transport of the effect across trials; missing-data adjustment is an additional observation layer.
- **Behavior under test.** The observation probability depends on treatment, baseline covariates and both proxy vectors. Complete-case analysis can therefore change the source population and its bridge relations. The intended comparison tests whether the MAR extension accounts for outcome selection while transporting the effect to the entire target population.

## Study design and data source

- **Motivation and references.** Zehao Su, Helene C. Rytgaard, Henrik Ravn and Frank Eriksson (2026), [Proximal indirect comparison](https://doi.org/10.1093/biomet/asaf044), *Biometrika* 113(1), asaf044. The equations were inspected in [arXiv:2405.10773v2](https://arxiv.org/abs/2405.10773v2), dated 4 June 2025: Section 5.1, PDF pp. 10–11, defines the complete-data law; S6.1, PDF pp. 36–37 (printed S19–S20), defines MAR and the observed record; S6.3, PDF pp. 41–42 (printed S24–S25), defines the observation probability and experiments 14–19. The journal year determines the contribution ID. Equation equivalence with the final journal version has not been independently checked. No parameter was filled from an assumed conventional setting.
- **Population and sampling.** Each row is one iid synthetic individual in a pooled source/target population. The total row count is n, with random source and target counts. S=1 denotes the source trial; S=0 denotes the target trial, whose probability is about 0.646329. There are three baseline coordinates, three latent effect-modifier coordinates, and two three-dimensional proxy vectors. The source comparison uses total n in {1000,2000} and 1000 attempted replicates. The delivered collection check uses n=128 and seed=1729; separate numerical verifier draws are specified below. All rows are independent; there are no panels, networks, clusters or interference.

This contribution shares its complete-data law, target, and `mechanism_family_id` with `proximal-su-2026-indirect-comparison-v1`. Its addition is the published source-outcome MAR mechanism. Whether this observation-law extension merits a separate mechanism count is pending scientific review. The six nuisance-model settings in experiments 14–19 describe estimator working models and are not six additional DGPs.

## DAG and identification

- **Variables and causal structure.** X is the observed baseline vector; X_latent is the unobserved vector denoted U in the source. They determine trial membership S and proxy vectors Z and W. Source treatment A is randomized independently with probability 0.5. X, X_latent, W and A determine the complete outcome Y. Z has no direct effect on Y. X,Z,W,A determine source observation R; there is no direct Y-to-R or X_latent-to-R edge. Delta is the stored source-observation indicator. A_obs,Z_obs,Y_obs are deterministic availability encodings. The graph describes the source law and a compatible potential-outcome extension; the target record observes only X and W. Values of source-only variables in target rows are not measurements or actual target treatment assignments.
- **DAG edges.** `X -> S, X_latent -> S, X -> Z, X_latent -> Z, X -> W, X_latent -> W, X -> Y, X_latent -> Y, W -> Y, A -> Y, X -> R, Z -> R, W -> R, A -> R, S -> Delta, R -> Delta, S -> A_obs, A -> A_obs, S -> Z_obs, Z -> Z_obs, S -> Y_obs, R -> Y_obs, Y -> Y_obs`
- **Assumptions.** Consistency, source randomization, source treatment positivity and target-supported trial participation positivity are required. The conditional treatment contrast given (X,X_latent) is transportable. The full source law has valid adjustment/reweighting proxies: (Z,W,X_latent) is independent of A given X,S=1; Z is independent of W given X,X_latent,S=1 and of Y given A,X,X_latent,S=1; W is independent of S given X,X_latent. Bridge existence and the relevant identification/completeness conditions are required. In addition, R is independent of complete Y conditional on Z,W,A,X,S=1, with positive observation probability on source support, as in S6.1 Assumption S5. These full-data proxy relations need not survive restriction to complete cases. Logistic observation probabilities are strictly positive at finite covariates, but Gaussian proxies make the observation probability lack a uniform positive lower bound on the entire support; the bounded-nuisance sufficient conditions in S6.2 are not certified here.

```mermaid
flowchart LR
  X["X (baseline covariates)"] --> S["S (trial indicator)"]
  X_latent["X_latent (hidden effect modifiers)"] --> S
  X --> Z["Z (source reweighting proxy)"]
  X_latent --> Z
  X --> W["W (adjustment proxy)"]
  X_latent --> W
  X --> Y["Y (complete outcome)"]
  X_latent --> Y
  W --> Y
  A["A (source randomized treatment)"] --> Y
  X --> R["R (source observation)"]
  Z --> R
  W --> R
  A --> R
  S --> Delta["Delta (stored observation mask)"]
  R --> Delta
  S --> A_obs["A_obs (stored treatment)"]
  A --> A_obs
  S --> Z_obs["Z_obs (stored source proxy)"]
  Z --> Z_obs
  S --> Y_obs["Y_obs (stored masked outcome)"]
  R --> Y_obs
  Y --> Y_obs
```

## Variables and data-generating process

- **Variables and observed input.** The 13 returned numeric columns are S,Delta,X1–X3,W1–W3,A,Z1–Z3,Y. Returned A,Z,Y store A_obs,Z_obs,Y_obs in the equations. For S=0, only X,W and trial membership are substantively observed: A,Z,Delta,Y are zero placeholders. For S=1, A,X,W,Z and Delta are observed; Y is a measured outcome only when Delta=1. In all other cells, stored Y=0 means unavailable, not a measured zero. Methods must apply both masks and cannot infer measurement availability from Y's numerical value. No X_latent, complete missing outcome, individual treatment effect, oracle propensity or reference truth is returned.
- **Draw order and scenarios.** Generate a Gaussian baseline score and latent uniforms; transform the score to X; draw S; draw W for all individuals; draw A and Z for source rows; draw their complete Y; draw R using a new conditional Bernoulli draw, then encode the observed record. W can be generated before A and Z because their innovations are conditionally independent. Only `supplement_s6_3_mar` is declared, with all paper coefficients fixed as below. Missingness changes no upstream draw. `generate(config,n,seed)` uses a local NumPy RNG, one seed per table and no random table-level coefficients. Verifier-only limiting cases do not add contributed scenarios.

### Structural equations

- **Structural parents.** `X -> S, X_latent -> S, X -> Z, X_latent -> Z, X -> W, X_latent -> W, X -> Y, X_latent -> Y, W -> Y, A -> Y, X -> R, Z -> R, W -> R, A -> R, S -> Delta, R -> Delta, S -> A_obs, A -> A_obs, S -> Z_obs, Z -> Z_obs, S -> Y_obs, R -> Y_obs, Y -> Y_obs`

For iid individuals i and coordinates j=1,2,3, the baseline and selection law is

```math
\begin{aligned}
\epsilon_{X,i}&\sim\mathcal N_3(0,\Sigma),\qquad
\Sigma_{jj}=1,\quad\Sigma_{jk}=0.25\ (j\ne k),\\
X_{ij}&=\Phi(\epsilon_{X,ij}),\qquad
X_{\mathrm{latent},ij}\overset{\mathrm{iid}}\sim\mathrm{Uniform}(-1,0),
\quad X_{\mathrm{latent},i}\perp\epsilon_{X,i},\\
g(x,u)&=\mathrm{expit}\left(-0.625+0.5\sum_{j=1}^3 x_j+0.5\sum_{j=1}^3 u_j\right),\\
S_i\mid X_i,X_{\mathrm{latent},i}&\sim\mathrm{Bernoulli}\{g(X_i,X_{\mathrm{latent},i})\}.
\end{aligned}
```

For all rows W is observed. The conditional laws of A,Z,Y below apply to source rows S=1; the same arm means define the compatible target potential-outcome contrast. Source-only quantities need not be drawn on target rows.

```math
\begin{aligned}
\epsilon_{W,i},\epsilon_{Z,i}&\overset{\mathrm{ind}}\sim\mathcal N_3(0,0.25I_3),\qquad
\epsilon_{Y,i}\sim\mathcal N(0,0.5^2),\\
W_i&=X_i+X_{\mathrm{latent},i}+\epsilon_{W,i},\\
A_i\mid X_i,S_i=1&\sim\mathrm{Bernoulli}(0.5),\\
Z_i&=X_i+X_{\mathrm{latent},i}+\epsilon_{Z,i},\\
\mu_0(w,x,u)&=0.5+\sum_{j=1}^3u_j+\sum_{j=1}^3x_j+\sum_{j=1}^3w_j,\\
\mu_1(w,x,u)&=-0.5+2\sum_{j=1}^3u_j+\sum_{j=1}^3x_j+2\sum_{j=1}^3w_j,\\
Y_i&=\mu_{A_i}(W_i,X_i,X_{\mathrm{latent},i})+\epsilon_{Y,i}.
\end{aligned}
```

The independent Gaussian innovations are independent of baseline scores, latent uniforms and trial-selection randomization; source treatment is independent of the proxies and outcome disturbance. Conditional Bernoulli sampling for R uses an additional independent uniform disturbance. The source-specific observation and numeric encoding are

```math
\begin{aligned}
\pi(z,w,a,x)&=\mathrm{expit}\left(0.1\sum_{j=1}^3z_j+0.1\sum_{j=1}^3w_j+0.7a+0.3\sum_{j=1}^3x_j\right),\\
R_i\mid Z_i,W_i,A_i,X_i,S_i=1&\sim\mathrm{Bernoulli}\{\pi(Z_i,W_i,A_i,X_i)\},\\
\Delta_i&=S_iR_i,\qquad
A_{\mathrm{obs},i}=\begin{cases}A_i&S_i=1,\\0&S_i=0,\end{cases}\qquad
Z_{\mathrm{obs},i}=\begin{cases}Z_i&S_i=1,\\0&S_i=0,\end{cases}\\
Y_{\mathrm{obs},i}&=\begin{cases}Y_i&S_i=1,\ R_i=1,\\0&\text{otherwise}.\end{cases}
\end{aligned}
```

Products involving a source-only variable mean a gated record, not multiplication of an undefined value. There is no extra observation-logit intercept and no clipping. MAR concerns Y conditional on the listed source predictors; R is not independent of Y marginally.

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| i, j, n | Individual, coordinate, total table size | iid rows i=1,…,n; j=1,2,3; local n=128, proposed evaluation n=1000 or 2000. |
| X, X1–X3 | Observed baseline vector | Xij=Phi(epsilon_X,ij), uniform (0,1) marginals with Gaussian-copula dependence. |
| X_latent, u | Hidden effect-modifier vector and its argument | Source notation U1–U3; independent Uniform(-1,0) coordinates, independent of baseline Gaussian scores; never exported. |
| epsilon_X, Sigma | Baseline score and covariance | Normal_3(0,Sigma), diagonal 1 and off-diagonal 0.25; fixed Section 5.1 setting. |
| Phi | Standard normal CDF | Phi(t)=integral from minus infinity to t of exp(-v²/2)/sqrt(2pi) dv; applied coordinatewise. |
| expit | Logistic link | expit(t)=1/(1+exp(-t)). |
| S, g | Source indicator and source-selection probability | S=1 source, S=0 target; g(x,u) has intercept -0.625 and coefficients 0.5 on each xj and uj, as displayed. |
| W, w | Adjustment proxy and argument | Three coordinates, X+X_latent+epsilon_W; observed in both trials. |
| Z, z | Reweighting proxy and argument | Three coordinates, X+X_latent+epsilon_Z in the source; target cells unavailable. |
| epsilon_W, epsilon_Z, I3 | Proxy innovations and identity matrix | Independent Normal_3(0,0.25 I3), giving coordinate SD 0.5; I3 is the 3-by-3 identity. |
| A, a | Source treatment and argument | Bernoulli(0.5), independent source randomization; target-trial stored zero is not a treatment assignment. |
| Y, mu0, mu1 | Complete outcome and arm means | Continuous outcome on an arbitrary simulation scale; explicit arm means displayed above, with A-by-U and A-by-W effect modification. |
| epsilon_Y | Complete outcome innovation | Normal(0,0.5²), independent; complete missing source outcomes are never returned. |
| R, pi | Source observation and its probability | R=1 means measured source Y; logit has intercept 0, coefficients 0.1 on each Zj and Wj, 0.7 on A, and 0.3 on each Xj; fixed S6.3 setting. |
| Delta | Stored observation column | S times R; source missing outcomes and target rows have Delta=0. |
| A_obs, Z_obs, Y_obs | Numeric availability encodings | Stored under A,Z1–Z3,Y; zero placeholders for unavailable cells; Y measured only when S=Delta=1. |
| x, u, w, z | Function arguments | Realizations of the corresponding three-dimensional vectors; all coefficient sums run over j=1,2,3. |
| alpha, p0 | Target-population probability | alpha=P(S=0); p0(x,u)=1-g(x,u); numerical alpha about 0.646328543298786. |
| theta | Target ATE | E[Y(1)-Y(0) conditional on S=0], defined below; unchanged by outcome coarsening. |
| h, q | Verification bridge functions | h(w,x)=-1+2 sum(w)-sum(x); q(z,x)=exp(0.53125-0.5 sum(z)); oracle functions used in checks, never output columns. |
| V, fV | Reduced latent sum and integration density | V=-sum(X_latent) in [0,3]; fV(v)=(1/2) sum over k=0,…,3 of (-1)^k binom(3,k)(v-k)_+². |
| (t)_+ | Positive part | max(t,0), used in fV. |
| RNG, seed | Reproducible table randomization | Local NumPy default_rng; collection seed 1729; verification seeds and draw counts given below; tested with NumPy 2.3.5. |

All scientific coefficients and noise scales in the structural laws come from Section 5.1/S6.3 of the inspected source version. The finite placeholders, Python RNG, numerical integration orders and verification seeds are implementation choices.

## Data-generating process and estimand

- **Estimand.** ATE. The full target-population mean effect of source treatment 1 versus 0 is

```math
\begin{aligned}
\theta&=E\{Y(1)-Y(0)\mid S=0\}\\
&=E\left[-1+\sum_{j=1}^3X_{\mathrm{latent},j}+\sum_{j=1}^3W_j\,\middle|\,S=0\right]\\
&=\frac{E\left[p_0(X,X_{\mathrm{latent}})\left\{-1+2\sum_{j=1}^3X_{\mathrm{latent},j}+\sum_{j=1}^3X_j\right\}\right]}{E\{p_0(X,X_{\mathrm{latent}})\}}.
\end{aligned}
```

The estimand is on the continuous outcome scale and includes the entire target population. It is not a complete-case effect, nor the additional active-versus-active parameter involving treatment -1 from the paper's clinical application. R affects observation only, so it leaves this full-data target unchanged.

- **Truth check.** `truth.py` integrates baseline Gaussian scores by product Gauss–Hermite quadrature and V by piecewise Gauss–Legendre integration on [0,1],[1,2],[2,3] against fV. Fine orders (32,96) give **theta=-2.6489954259112825**. Comparing with (24,64) gives estimated_error=5.734301922188934e-10, a numerical convergence diagnostic rather than a rigorous error bound. Registered tolerance is 1e-7. No observation-model coefficient appears in this calculation.

`verify.py` separately draws 500000 complete baseline/latent/proxy records with seed 20261204, samples actual target membership, and subtracts structural arm means on shared W. It checks agreement within six estimated Monte Carlo standard errors. Other checks cover the analytic no-shift value -2.5, the zero-treatment-path value 0, observed-table masking, source MAR probability residuals and the h/q bridge identities. The MAR diagnostic uses n=120000, seed=641729; coarsening limits use n=4096, seed=43021. These larger internal checks retain only numerical summaries and never release their complete records.

## Benchmark comparison

- **Output and comparator.** Proposed methods return a target ATE point estimate and, where available, a nominal 95% confidence interval. Compare the S6.2 multiply robust MAR proximal estimator with complete-case use of the full-data proximal estimator and an MAR-adjusted X-only transport estimator. All receive the same 13-column masked table; the X-only baseline deliberately omits proxies in its working models. Target A/Z/Y placeholders are excluded, and missing source Y is never supplied. Known functions used in verification are not fitted-estimator inputs.
- **Scoring and replication.** The proposed evaluation follows the source sample sizes n=1000,2000 with 1000 attempted tables per n and nuisance setting. A reproducible proposed seed schedule is 1000000+10000*k+r, k=0,1 for n=1000,2000 and r=1,…,1000; reuse each table for all methods and all six nuisance settings. Give each setting equal weight in any optional aggregate, and report results separately by n and setting. Report bias, RMSE, average estimated SE, 95% empirical coverage and mean interval length. Always report attempted counts, successful estimates, invalid intervals and fitting failures; give metrics among valid outputs and coverage counting failed intervals as noncoverage, alongside success-conditional coverage. No failed table is silently replaced.

Experiments 14–19 correspond to the source's nominally correct models; q/pi misspecified; q/mu misspecified; h/pi misspecified; h/mu misspecified; and all four misspecified. The source itself notes that the true conditional outcome regression mu has no simple closed form, so even the nominally correct outcome working model may be misspecified. These are proposed estimator comparisons; no estimator fits, bootstrap or coverage experiment was run for this local mechanism contribution.

## Materials and access

- **Public materials.** The [article](https://doi.org/10.1093/biomet/asaf044) supplies the journal identity; the [inspected v2 manuscript and supplement](https://arxiv.org/abs/2405.10773v2) supply the exact laws. The inspected PDF SHA-256 is `1f6557031bcb933ec4beceb2c17529f964239649f3d60489a8c755d42efe7414`. No PDF, author software or real patient data is included. Article rights remain with the respective rightsholders; this package is a separate local implementation, and no blanket redistribution license for third-party materials is asserted.
- **Reproduction and protected materials.** The sibling folder `proximal-su-2026-transport-missing-outcome-v1/` contains the eight collection files and `checks/`; its sibling ZIP includes them and a per-file SHA-256 manifest. Verified environment: CPython 3.12.14, NumPy 2.3.5. Install the contribution's requirements, then, from the student reference-pack root, run `python3 collect.py check ../DGP/NP7/proximal-su-2026-transport-missing-outcome-v1 --run --n 128 --seed 1729`. The local truth, verification details and check summaries are review evidence, not method inputs. No hidden official test bank or protected study records are included. AI assisted source transcription, coding and documentation. Local execution does not establish scientific acceptance; the observation-law contribution's independent counting and named scientific review remain pending. All artifacts are prepared locally, with no PR or upload performed.
