# Baseline proxy survival inference under dependent right censoring

## Research question

- **Primary domain.** `proximal`
- **Keywords.** Dependent right censoring; Proximal survival analysis; Baseline proxies; Event survival probability; Gaussian deconvolution
- **Question and intended use.** Can an estimator recover the marginal probability of surviving beyond a fixed time when measured covariates leave residual dependence between failure and censoring? This contribution reconstructs the baseline-proxy simulation in Ying (2024), Section 5.2. The target is the full-event survival probability `P(T>0.5)`, rather than observed follow-up survival or a treatment effect.
- **Behavior under test.** A latent prognostic factor affects both failure and censoring rates and is measured imperfectly by two Gaussian proxies. Conventional independence assumptions applied to the measured variables can leave informative censoring. The mechanism permits a comparison of proximal event-inducing, censoring-inducing and doubly robust survival estimators against conventional survival analyses on the same observed records.

## Study design and data source

- **Source.** [Andrew Ying (2024), *Proximal survival analysis to handle dependent right censoring*](https://doi.org/10.1093/jrsssb/qkae037), *Journal of the Royal Statistical Society Series B: Statistical Methodology* 86(5), 1414–1434; published online 16 May 2024. The supplied PDF is the corresponding [arXiv:2208.07014v2](https://arxiv.org/abs/2208.07014v2), dated 9 January 2024, with 37 pages including appendices. Section 5.2 on PDF/printed pp. 19–20 gives the complete simulation law, query time and comparison. Section 5.1 on pp. 17–19 gives the concrete estimator models; Appendices A and C on pp. 28–29 and 37 discuss compatibility. The published journal page's Section 5.2 equations were also checked and agree with the numerical law transcribed here.
- **Sampling and population.** One row is one independent synthetic subject. A measured baseline variable `X` and a latent baseline variable `U` are independent clipped normal draws. Two baseline proxies are followed by independent event and censoring innovations conditional on `(X,U)`. The source Table 1 reports `n=1500,3000` and 1000 Monte Carlo replicates with 20 multiplier bootstrap draws. The paragraph after Table 1 mentions only `n=1500`; the proposed comparison preserves both table sizes and reports them separately. There is a single registered scenario, `paper_main`. Sample-size changes do not create new mechanisms.
- **Author-code version difference.** The paper links the [author repository](https://github.com/andrewyyp/Proximal_Survival_Analysis). The inspected version is commit [b83324ae5347a232580317ca47c6588141c288b4](https://github.com/andrewyyp/Proximal_Survival_Analysis/tree/b83324ae5347a232580317ca47c6588141c288b4), dated 1 June 2023. Its `data_generating.R` defaults differ from the paper, and its `simulation.R` driver uses `N=500,B=1`. The local implementation consistently uses the published simulation equations, with the following comparison retained for review.

| Setting | Registered published-paper law | Inspected author-code default |
| --- | --- | --- |
| Clipped-normal means and SDs of `X,U` | `0.6,0.45` | `1.5,0.35` |
| Coefficients of `Z` on `(1,X,U)` | `(1.4,0.3,-0.9)` | `(0.2,0.3,0.8)` |
| Coefficients of `W` on `(1,X,U)` | `(0.6,-0.2,0.5)` | `(0.2,0.5,0.8)` |
| Censoring rate on `(1,X,U)` | `(0.1,0.25,1.0)` | `(0.1,0.35,0.9)` |
| Event rate on `(1,X,U)` | `(0.25,0.3,0.6)` | `(0.25,0.3,0.7)` |

The old defaults are not additional scenarios in this package. Conditional generation and censoring conventions are clarified by that code, but a seed-identical reproduction or reproduction of the old driver's numerical results is not claimed. No SEER-Medicare observations are used.

## DAG and identification

- **DAG edges.** `X -> Z, U -> Z, X -> W, U -> W, X -> T, U -> T, X -> Cs, U -> Cs, Cs -> C, T -> O, C -> O, T -> D, C -> D`

`X` and `U` precede the proxies and the time-to-event outcomes. The graph below gives the structural parents of the registered law. `T` is the full event time, `C_star` the stochastic censoring time, `C` the administratively capped censoring time, `time` the actual follow-up, and `delta` the observed event indicator.

The graph uses the short aliases `Cs=C_star`, `O=time`, and `D=delta`. In the equations, the corresponding quantities are `C_i^*`, `\widetilde T_i`, and `\Delta_i`. These aliases denote the same variables, not additional generated columns.

```mermaid
flowchart LR
    X["X (observed baseline covariate)"] --> Z["Z (censoring proxy)"]
    U["U (latent prognosis)"] --> Z
    X --> W["W (event proxy)"]
    U --> W
    X --> T["T (full event time)"]
    U --> T
    X --> Cs["Cs (stochastic censoring time)"]
    U --> Cs
    Cs --> C["C (capped censoring time)"]
    T --> O["O (observed follow-up time)"]
    C --> O
    T --> D["D (observed event indicator)"]
    C --> D
```

Independent normal disturbances enter the four baseline/proxy equations, and independent exponential disturbances enter `T,C_star`. There are no direct proxy-to-event or proxy-to-censor arrows in this specific simulation. The labels event-inducing and censoring-inducing describe their roles in the proximal identification framework; they do not assert additional arrows absent from the source equations.

- **Assumptions.** Subjects are independent and the coarsening relationship is observed correctly. Conditional on `(X,U)`, event and stochastic censoring times are independent, and the proxy disturbances are independent of each other and of the event/censoring disturbances. Marginally, and generally after conditioning only on measured `(X,Z,W)`, latent risk induces dependent censoring. Proximal identification invokes suitable bridge existence and completeness/relevance conditions. The nonzero Gaussian proxy loadings and explicit conditional expectation identities below describe the intended proxy information; they are not a numerical proof of every infinite-dimensional assumption in the source theory.
- **Time horizon.** The target time `eta=0.5` precedes administrative censoring at `3`. For every finite `(X,U)` and `0<=t<=eta`, the probability of remaining uncensored is positive. Since `X,U` have unbounded positive support, a uniform global lower bound is not asserted. The contribution does not claim full-event identification beyond time `3`. The finite-target version in the source's Remark 2 can derive `time_D=min(time,eta)` and `delta_D=I(time>eta or (delta=1 and time<=eta))` from the same observed table.

## Variables and data-generating process

- **Observed inputs.** Estimators receive exactly `X,Z,W,time,delta`, in that order. `U`, complete event time `T`, complete censoring time `C`, true rates, noise draws, oracle bridges and the reference probability are not exported by `generate`. The three baseline inputs count as `dimension=effective_dimension=3`. The two remaining columns are the observed survival response. This is a low-dimensional mechanism with nonlinear clipping, survival links and coarsening, and no product interaction terms.
- **Draw order.** For each table instantiate a local NumPy `Generator(PCG64(seed))`. Draw four independent standard-normal vectors in order `epsilon_X,epsilon_U,epsilon_Z,epsilon_W`, followed by two independent unit-rate exponential vectors `E_C,E_T`. Form `X,U,Z,W`, event/censor rates, full times and the coarsened response. All subject-level disturbances and disturbance types are mutually independent. The same `seed,n,config` and environment reproduce the table. The Python random stream is not claimed to match R's stream.

### Structural equations

- **Structural parents.** `X -> Z, U -> Z, X -> W, U -> W, X -> T, U -> T, X -> Cs, U -> Cs, Cs -> C, T -> O, C -> O, T -> D, C -> D`

For each independent subject `i=1,...,n`,

```math
\epsilon_{Xi},\epsilon_{Ui},\epsilon_{Zi},\epsilon_{Wi}
\overset{\mathrm{ind}}\sim N(0,1),\qquad
E_{Ci},E_{Ti}\overset{\mathrm{ind}}\sim\mathrm{Exp}(\text{rate}=1),
```

with all six types independent, and

```math
X_i=\max(0,0.6+0.45\epsilon_{Xi}),\qquad
U_i=\max(0,0.6+0.45\epsilon_{Ui}),
```

```math
Z_i=1.4+0.3X_i-0.9U_i+0.25\epsilon_{Zi},
\qquad W_i=0.6-0.2X_i+0.5U_i+0.25\epsilon_{Wi},
```

```math
\lambda_{Ti}=0.25+0.3X_i+0.6U_i,
\qquad \lambda_{Ci}=0.1+0.25X_i+U_i,
```

```math
T_i=E_{Ti}/\lambda_{Ti},\qquad C_i^*=E_{Ci}/\lambda_{Ci},
\qquad C_i=\min(C_i^*,3),
```

```math
\widetilde T_i=\min(T_i,C_i),\qquad
\Delta_i=\mathbb 1(T_i\le C_i).
```

Thus for `t>=0`,

```math
P(T_i>t\mid X_i,U_i)=e^{-(0.25+0.3X_i+0.6U_i)t},
```

```math
P(C_i>t\mid X_i,U_i)=
\begin{cases}
e^{-(0.1+0.25X_i+U_i)t},&0\le t<3,\\
0,&t\ge3.
\end{cases}
```

The `max` operation retains an atom at zero; it is not rejection sampling from a positive truncated normal. The `min` operation retains administrative censoring at exactly `3`. Neither operation is replaced by a smooth approximation.

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| `i,n` | Subject index and sample size | Independent subjects; source table sizes `1500,3000`; local collector smoke size `128`. |
| `epsilon_X,epsilon_U,epsilon_Z,epsilon_W` | Gaussian innovations | Independent `N(0,1)` draws; baseline SD `0.45`, proxy SD `0.25`. |
| `E_C,E_T` | Time innovations | Independent unit-rate exponentials, independent of all Gaussian innovations. |
| `X,U` | Measured baseline and latent prognosis | Independent `max(N(0.6,0.45^2),0)` variables; each has zero mass `Phi(-4/3)`. Only `X` is observed. |
| `Z,W` | Censoring and event proxies | Means `1.4+0.3X-0.9U` and `0.6-0.2X+0.5U`; independent Gaussian residuals. |
| `lambda_T,lambda_C` | Conditional rates | `0.25+0.3X+0.6U` and `0.1+0.25X+U`; strictly positive on baseline support. |
| `T,C_star,C` | Full event, stochastic censoring, capped censoring times | `T=E_T/lambda_T`; `C_star=E_C/lambda_C`; `C=min(C_star,3)`; internal variables. |
| `time,delta` | Observed follow-up and failure indicator | `time=min(T,C)`, `delta=I(T<=C)`; no full times for censored subjects are supplied. |
| `eta,theta` | Query and primary target | `eta=0.5`; `theta=P(T>eta)=0.6743287475754518`; no treatment contrast. |
| `Phi,mu,sigma,L_V(s)` | Normal CDF and clipped-normal Laplace function | `mu=0.6,sigma=0.45`; function explicitly defined below. |
| `r,F_eta,Q` | Remaining time and proxy deconvolution functions | `r=eta-t`; explicit time-indexed functions below; audit identities, not extra input columns. |
| `seed` | Local table random-stream identifier | Collector seed `1729`; diagnostic seed `271828`; complete settings in `config.json`. |

## Data-generating process and estimand

The target is the marginal full-event survival probability

```math
\theta=P(T>0.5)=E[e^{-0.5(0.25+0.3X+0.6U)}].
```

It is dimensionless, with time in arbitrary source simulation units. Observed follow-up survival `P(time>0.5)` includes censoring survival and is a different quantity. No intervention, exposure arm mean or treatment effect is introduced into this survival-only design.

For `V=max(N(mu,sigma^2),0)`, completing the square on its positive part gives

```math
L_V(s)=E[e^{-sV}]
=\Phi(-\mu/\sigma)
+e^{-\mu s+\sigma^2s^2/2}\Phi(\mu/\sigma-\sigma s).
```

The first term is the mass at zero. Independence of `X,U` yields the full marginal function

```math
S_T(t)=e^{-0.25t}L_X(0.3t)L_U(0.6t),\qquad
\theta=e^{-0.125}L_X(0.15)L_U(0.30)
=0.6743287475754518258375061400\ldots.
```

`truth.py` evaluates this expression with Decimal precision 75 and 65 using an integrated normal-density power series. The returned float is `0.6743287475754518`; its error diagnostic includes precision agreement, conversion error and a small series allowance. It is about `2.24e-17` for the registered setting. This is an accuracy diagnostic, not a general interval-arithmetic bound. The independent verifier integrates the normal density directly with Simpson quadrature split at the clipping boundary. The finer 16384-step integral agrees within approximately `3.33e-16`, with a 8192/16384-step difference about `6.44e-15`; the omitted normal-tail allowance is below `3.05e-23`.

An independent Gaussian-moment derivation gives, for `r=eta-t` and `0<=t<=eta`,

```math
F_\eta(t,W,X)=\exp\{0.47r-0.045r^2-0.54rX-1.2rW\},
\quad E[F_\eta(t,W,X)\mid X,U]=e^{-\lambda_T r},
```

```math
Q(t,Z,X)=\exp\{(149/90)t-(25/648)t^2+(7/12)tX-(10/9)tZ\},
\quad E[Q(t,Z,X)\mid X,U]=e^{\lambda_C t}.
```

Therefore

```math
E[F_\eta(0,W,X)]=\theta,
\qquad E[\mathbb 1(\widetilde T>\eta)Q(\eta,Z,X)]=\theta.
```

The latter uses only observed records once `Q` is supplied, because independent censoring conditional on `(X,U)` cancels its conditional inverse survival. `F_eta(eta)=1` and `Q(0)=1`. These numerical functions are derived for implementation checks; they are not claimed as coefficients printed in the paper and are not supplied as oracle inputs. The identities do not replace the full source bridge-process and estimator theory.

The verifier checks the independent integral, source coefficients, observed-only output, coarsening, administrative cap, clipped-normal mass, rate parameterization, proxy equations, innovation diagnostics, the above expectation and endpoint identities, and limiting cases. It uses 200000 independent subjects at seed `271828` with a predeclared seven-standard-error Monte Carlo diagnostic threshold. All Monte Carlo errors are reported separately from analytical truth precision. Shared generator draws are acknowledged; distinct density integration and proxy-moment calculations provide additional computational routes. The local collection check also verifies exact same-seed replay and different-seed sample changes.

## Benchmark comparison

- **Common inputs and outputs.** All scored methods receive the same five-column table. Each should return an estimate of `theta`, its estimated standard error and a 95% confidence interval. The source proximal comparators are PEE, PCE and PDRE from Section 5.1, using estimated event/censor bridge processes. Conventional comparisons are a doubly robust estimator assuming conditional independent censoring given `(X,Z,W)` and Kaplan–Meier assuming independent censoring. The paper's `DRE-truth` observes `(X,U)` and is an oracle diagnostic; it is excluded from the equal-information ranking unless a separately labelled oracle track is defined. This package does not export `U` to make that diagnostic feasible for ordinary methods.
- **Finite-horizon analysis.** Use `time_D,delta_D` for the fixed target where appropriate, following the source's Remark 2. Do not treat censored subjects' unknown event labels as zeros. The covariate and two proxies are baseline measurements; a method requiring time-varying longitudinal inputs needs a separate mechanism and interface. Source Section 5.1's bridge notation should be implemented consistently with its defining event/censor equations; the old code defaults and driver settings cannot be silently substituted for the paper configuration.
- **Replication and scoring plan.** For each `n` in `{1500,3000}`, attempt 1000 independently seeded tables, reusing each table across all methods. A concrete proposed table-seed map is `seed=202612010000+10000*j+r`, where `j=0,1` indexes size and `r=0,...,999` indexes replicate. For methods using the paper's random weighting bootstrap, predeclare 20 independent exponential multiplier draws and a separate bootstrap seed stream. Record signed bias, RMSE, empirical SD, average estimated SE, 95% coverage, mean interval length, and generation/method failures. Show valid and attempted denominators; report attempted-run coverage counting failed intervals as noncoverage. Do not silently discard unstable fits, change tolerance or replace failed datasets. Report sizes separately; any later aggregate needs predeclared weights.
- **Executed scope.** This contribution implements and verifies the DGP and target. The 1000-replicate fitted-estimator comparison, 20-draw multiplier bootstrap and coverage experiment are proposed and have not been run. The source's reported numbers are not presented as local results. No PFN training is part of this task.

## Materials and access

The contribution directory and matching ZIP contain the eight required mechanism files, a check report and sample evidence. The proposal is a separate Markdown file. The observed generator is self-contained with NumPy; its dependency record pins `numpy==2.3.5`, verified with CPython 3.12.14. This dependency requires Python 3.11 or later. No SEER-Medicare account, author-specific file path, R installation or external dataset is needed.

From the task root, install the contribution requirements in the chosen environment and run:

```bash
python3 -m pip install -r DGP/P6/proximal-ying-2024-dependent-censoring-v1/requirements.txt
python3 -B DGP_学生参考包/collect.py check DGP/P6/proximal-ying-2024-dependent-censoring-v1 --run --n 128 --seed 1729
```

The collector caps its `--n` argument at 2048; the generator itself supports the original `n=3000` through direct calls. The hook receives a scenario parameter object from `config.json`, not the entire configuration file. `generate_with_diagnostics` is an audit-only helper; its latent return values must not enter a scored method. The local report records actual execution, source hashes and numerical checks. Technical PASS remains separate from named scientific review and independent reproduction.

The registered source relationship is `adapted_from_source`: the paper law and query are preserved, while independent Python code, observed-only export and a new reference calculation adapt the implementation and packaging. The inspected public author repository contains no root LICENSE file. This package redistributes neither author R/C++ code nor article/supplement PDFs, restricted records or third-party binaries; linked materials remain under their owners' terms. AI assistance was used to inspect sources, compare versions, derive reference and proxy identities, and write the implementation and documentation. All deliverables are local, with no remote repository write or submission.
