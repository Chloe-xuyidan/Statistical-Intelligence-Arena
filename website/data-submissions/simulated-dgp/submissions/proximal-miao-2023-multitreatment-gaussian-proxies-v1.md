# Proximal inference for six continuous treatments with two Gaussian confounders

## Research question

- **Primary domain.** proximal
- **Keywords.** Multiple continuous treatments; Two latent confounders; Gaussian proxies; Linear outcome bridge; Source-version comparison.
- **Question and intended use.** Can proximal inference recover the controlled one-unit effect of a confounded treatment when six continuous treatments share two unobserved confounders, with two treatment-inducing and two outcome-inducing proxies? This local candidate reconstructs the PI1 design in Section 6.1 of Miao et al. and selects its third treatment coefficient as a scalar evaluation target. It is one mechanism family; its two documented coefficient settings are scenarios, not two contributions.
- **Behavior under test.** Correlated treatments and unobserved confounding bias ordinary outcome regression. PI1 has enough proxy dimensions to recover the linear bridge and all six treatment coefficients. The target coordinate is affected by both latent confounders. This differs from a single-treatment, single-confounder proximal task without requiring a high-dimensional, nonlinear, or interaction label.

## Study design and data source

- **Motivation and references.** Wang Miao, Wenjie Hu, Elizabeth L. Ogburn, and Xiao-Hua Zhou (2023), [*Identifying Effects of Multiple Treatments in the Presence of Unmeasured Confounding*](https://doi.org/10.1080/01621459.2021.2023551), *Journal of the American Statistical Association* 118(543), 1953–1967. The inspected [author-hosted advance-publication PDF](https://www.eogburn.com/uploads/2/2/9/5/22951880/identifying_effects_of_multiple_treatments_in_the_presence_of_unmeasured_confounding.pdf) has an online publication date of 28 February 2022; 2023 is the final volume year. Section 6.1, equations (18)–(19), the PI1 entry, and Figure 2 are on article page 10/PDF page 11 including the cover; the discussion continues on article page 11. The [author code archive](https://math.pku.edu.cn/teachers/mwfy/Attachments/MultipletreatmentsCodes.zip) supplies `Jul232021/simu1_aux_All.R` (`gene.aux`, PI1 selection and parameter block) and `routineFun.R` (`esti.pi`). This proposal preserves the mathematical population and explicitly distinguishes the paper's last factor loading from the downloaded code's value. The scalar query, NumPy implementation and local seed schedule are contribution choices.
- **Population and sampling.** Each row is one iid synthetic individual from the source's Gaussian superpopulation. There are no clusters, repeated measurements or interference. Each table has n individuals and 15 observed columns. The source main comparison has n=1000 and n=2000, with 1000 attempted repetitions; its code also includes n=10000. The local collection check uses n=128 and seed 1729 for each scenario. An additional n=65536 fixed-seed moment diagnostic checks the generator, without fitting estimators or running a coverage experiment.

## DAG and identification

- **Variables and causal structure.** Use A for the six treatments (the paper's X), X for the two latent confounders (the paper's U), C for original Z1–Z4, Zp for original Z5,Z6, W for the two outcome proxies, and Y for the outcome. Original Z column names are retained in the released table. C and Zp are independent exogenous Gaussian variables that cause A; X causes A, W and Y. A causes Y. There is no W-to-Y structural arrow: W appears in an estimating bridge, not the structural outcome. This vector-level DAG is identical in both scenarios; matrix zero entries specify absent coordinate-level edges, including the absence of X-to-A1.
- **DAG edges.** `X -> A, X -> W, X -> Y, C -> A, Zp -> A, A -> Y`

```mermaid
flowchart LR
  X["X (two latent confounders)"]
  C["C (four conditioning covariates)"]
  Zp["Zp (two treatment proxies)"]
  A["A (six continuous treatments)"]
  W["W (two outcome proxies)"]
  Y["Y (outcome)"]
  X --> A
  X --> W
  X --> Y
  C --> A
  Zp --> A
  A --> Y
```

- **Assumptions.** Consistency, well-defined joint treatment interventions, iid individuals and no interference apply. Latent exchangeability holds conditional on X and C in the stated independent-disturbance construction. Continuous-treatment positivity means a positive density over R^6, supplied by the I6 treatment-noise covariance; it does not mean a density is bounded by one. PI1 uses the restrictions W independent of (A,Zp) conditional on (X,C), and Y independent of Zp conditional on (A,X,C). An explicit outcome bridge exists: h(W,A,C)=sum_j A_j+(W1+W2)/2. Its conditional expectation equation follows because E[W|X,A,C,Zp]=2X. The two-dimensional conditional Gaussian proxy covariance has rank two and the observed population linear moment system has rank twelve in both configurations. These support identification for the registered linear Gaussian mechanism; finite code checks are not a proof of general nonparametric completeness for other mechanisms. The exclusion-violation setting elsewhere in Section 6.1 and the insufficient-proxy PI2 comparison are outside this contribution.

## Variables and data-generating process

- **Variables and observed input.** Estimators receive `Y,Z1,Z2,Z3,Z4,Z5,Z6,A1,A2,A3,A4,A5,A6,W1,W2`. They also receive the common query a0=0 and a1=e3. All columns are continuous with real support. C maps to Z1–Z4, Zp to Z5,Z6, and W to W1,W2. The two components of X are generated internally and never released. No true nuisance, individual effect, counterfactual, or truth column is supplied. There are eight active observed non-treatment inputs and six treatment coordinates, so the collection metadata records dimension=effective_dimension=8; treatment coordinates are counted separately. All structural equations are linear and additive; no nonlinear link or interaction is introduced.
- **Draw order and scenarios.** All parameters are fixed within a scenario. For every individual draw X, then (C,Zp), treatment noise, outcome noise and proxy noise; compute A, Y and W. Every primitive block is independent of the others and of all other individuals. The default `paper_pi1` scenario sets k=-1 from the displayed manuscript matrix. `author_code_pi1` sets k=-1.5, the final loading in `simu1_aux_All.R` line 97 after transposition to equation orientation. No other distribution or query changes. These are source-version scenarios, not an extra mechanism. The R eta at lines 98–100 agrees with the paper after transposing its row-vector convention. Bitwise agreement with R's MASS/L'Ecuyer random stream is not claimed.

### Structural equations

- **Structural parents.** `X -> A, X -> W, X -> Y, C -> A, Zp -> A, A -> Y`

The vector aliases above are used consistently below. In the source notation,
X here is U and A here is the source treatment vector X. Superscript T denotes
transpose. The equations give the full population law, including both k settings.

```math
\begin{aligned}
X_i&\sim N_2(0,I_2),& C_i&\sim N_4(0,I_4),& Zp_i&\sim N_2(0,I_2),\\
\epsilon_{A,i}&\sim N_6(0,I_6),&
\epsilon_{Y,i}&\sim N(0,1),&
\epsilon_{W,i}&\sim N_2(0,I_2).
\end{aligned}
```

All six primitive blocks on this display are mutually independent within
individual i and across individuals.

```math
\begin{aligned}
\alpha(k)&=\begin{pmatrix}0&0\\1&0\\1.5&1\\2&-2\\2.5&1\\2&k\end{pmatrix},\\
[\eta_C\ \eta_{Zp}]&=\begin{pmatrix}
1&0&0&0&0&0\\0&1&0&0&0&1\\0&0&1&0&0&0\\
0&0&0&1&0&0\\0&0&0&0&1&0\\1&0&0&0&0&1
\end{pmatrix},\\
A_i&=\alpha(k)X_i+\eta_C C_i+\eta_{Zp}Zp_i+\epsilon_{A,i},\\
Y_i&=\beta^\top A_i+\delta_Y X_i+\epsilon_{Y,i},\\
W_i&=\delta_W X_i+\epsilon_{W,i},\\
\beta&=(1,1,1,1,1,1)^\top,\qquad
\delta_Y=(1,1),\qquad \delta_W=2I_2,\\
k&\in\{-1,-1.5\}.
\end{aligned}
```

The default scenario `paper_pi1` fixes k=-1; `author_code_pi1` fixes k=-1.5.

The structural response and interventional marginal mean for a complete
treatment vector a are explicit:

```math
\begin{aligned}
m(a,x)&=a_1+a_2+a_3+a_4+a_5+a_6+x_1+x_2,\\
Y_i(a)&=m(a,X_i)+\epsilon_{Y,i},\\
\mu(a)&=E\{Y_i(a)\}=a_1+a_2+a_3+a_4+a_5+a_6,\\
a^{(0)}&=(0,0,0,0,0,0)^\top,\qquad
a^{(1)}=(0,0,1,0,0,0)^\top,\\
m(a^{(0)},x)&=x_1+x_2,\qquad
m(a^{(1)},x)=1+x_1+x_2,\\
\mu(a^{(0)})&=0,\qquad \mu(a^{(1)})=1.
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| i,n | Individual index and table size | i=1,...,n independently per table; source n=1000,2000; local smoke n=128. |
| j | Treatment coordinate | j=1,...,6. |
| X_i,x | Latent confounder vector and its argument | Source U=(U1,U2); N2(0,I2); absent from released columns. |
| C_i | Conditioning covariates | Source (Z1,Z2,Z3,Z4); N4(0,I4); mapped to the same four observed column names. |
| Zp_i | Treatment-proxy pair | Source (Z5,Z6); N2(0,I2); observed columns Z5,Z6. |
| A_i,a | Six continuous treatments and joint intervention | Source X1–X6 renamed A1–A6; full real support with loading matrices above. |
| W_i | Outcome-proxy pair | W1=2X1+epsilon_W1 and W2=2X2+epsilon_W2, with X latent here. |
| Y_i,Y_i(a) | Observed outcome and potential outcome | Observed Y follows its structural equation; Y_i(a) replaces the entire A vector by a. |
| epsilon_A,i | Six treatment disturbances | Independent N6(0,I6), one per individual; standard deviations all one. |
| epsilon_Y,i | Outcome disturbance | Independent N(0,1), one per individual. |
| epsilon_W,i | Two proxy disturbances | Independent N2(0,I2), one per individual. |
| I_d,d | Identity covariance and dimension | d=2,4,6 as shown; no estimated or random covariance parameters. |
| alpha(k),k | 6-by-2 latent-to-treatment loading | Entire matrix above; k=-1 in the paper default and -1.5 in the code variant; fixed per scenario. |
| eta_C,eta_Zp | Treatment loading of C and Zp | First four and last two columns of the displayed 6-by-6 matrix; fixed source coefficients. |
| beta | Treatment effect vector | Six ones, fixed from Section 6.1; not redrawn. |
| delta_Y,delta_W | Latent-to-outcome/proxy loadings | (1,1) and 2I2, fixed source coefficients. |
| m(a,x) | Structural mean | Explicit sum of all six treatment levels and both latent components; not an observed regression mean. |
| mu(a) | Interventional marginal mean | Explicit sum of all six treatment levels after integrating centered latent X. |
| a^(0),a^(1),e3 | Shared query vectors | Zero vector and third standard basis vector, fixed contribution query. |
| h(w,a,c),w,c | Outcome bridge and proxy/covariate arguments | h=sum_j a_j+(w1+w2)/2; no c term; bridge only, no W-to-Y structural arrow. |
| H,R,theta | Population verification system | H=(A,C,Zp), R=(A,C,W), theta=(beta,0_4,1/2,1/2); E[H R^T]theta=E[H Y]. Means are zero. |
| psi_3 | Primary scalar causal target | mu(a^(1))-mu(a^(0))=beta3=1, in outcome units. |

## Data-generating process and estimand

- **Estimand.** Controlled one-unit effect. $\psi_3=E[Y\{\mathrm{do}(A=e_3)\}-Y\{\mathrm{do}(A=0_6)\}]=\beta_3=1$. All other treatment coordinates are zero under both interventions. The population is the registered iid synthetic superpopulation. This scalar selects the confounded third coordinate from the paper's six-dimensional coefficient target; it is neither a binary-treatment ATE nor a fitted association. The six source coefficient truths remain (1,1,1,1,1,1).
- **Truth check.** Analytically subtract the two structural responses with common latent X and outcome disturbance: the difference is exactly one, for either k. `truth.py` returns that contrast with zero analytic approximation error. `verify.py` separately evaluates a 12-by-12 Gauss–Hermite rule over the structural responses and solves the exact observed population PI1 moments E[H R^T]theta=E[H Y], recovering all six treatment coefficients and bridge proxy coefficients (1/2,1/2). It also checks zero treatment paths, identical interventions, proxy exclusions, conditional rank, explicit scalar generator equations and theoretical Gaussian population moments. The moment audit uses 65536 draws and reports standardized sampling discrepancies, not a Monte Carlo approximation to truth. The routes share the declared model and are by the same contributor; no independent-person scientific review is claimed. Numerical comparison tolerance is 1e-10.

## Benchmark comparison

- **Output and comparator.** Each method receives the same 15-column table, variable-role map and fixed intervention query, with no latent or truth columns. PI1 uses the source two-stage procedure: with intercepts regress W on A,C,Zp, then regress Y on A,C,the fitted W; return the third treatment coefficient. The source OLS comparator regresses Y on all six A and all six original Z; it receives the same released table and intentionally ignores W, matching the paper's baseline. Both produce a scalar estimate of psi_3. Optional all-six coefficient diagnostics must be reported separately. The source's Aux/IV comparisons are context, not additional generated mechanisms. The source bootstrap coverage table is for Aux1/Aux2, so this collection does not claim PI1 interval results from that table.
- **Scoring and replication.** Proposed, not executed: for each of the two scenarios and n=1000,2000, attempt 1000 paired replicate tables, for 4000 unique tables total, sharing each table across methods. Use zero-based scenario index s and size index t in listed order and replicate r=0,...,999, with seed=20261203+100000*s+10000*t+r. Report bias, absolute bias and RMSE relative to psi_3=1, plus finite-estimate counts, singular-system failures, exceptions and elapsed time. Keep every attempted replicate in the ledger; do not redraw successful replacements. Report each scenario/size cell separately; an optional summary uses weight 1/4 per cell and is explicitly conditional on each method's successful estimates, alongside its failure rate. If intervals are added in a later study, prespecify the method and report nominal 95% coverage, mean length and failures; failed intervals count as noncoverage in an all-attempts coverage summary. No estimator comparison, bootstrap or interval coverage study has been run for this local package.

## Materials and access

- **Public materials.** The DOI, author-hosted article and author code archive are linked above. The article is copyrighted and the retrieved author archive has no license file; this package redistributes neither the PDF nor R programs nor archived author results. It contains an independent NumPy implementation of the cited equations. `PROVENANCE.md` records inspected filenames, exact source locators, SHA-256 values, the paper/code loading difference, and the 2026-12-03 retrieval date. Source sharing rights do not imply rights to redistribute the authors' software. AI assisted extraction, coding, documents and checks; named scientific review is pending.
- **Reproduction and protected materials.** The local folder and identically named ZIP contain `collection.json`, `card.md`, `config.json`, `schema.csv`, `generator.py`, `truth.py`, `verify.py`, `requirements.txt`, `PROVENANCE.md` and generated check evidence. From the student-package root, install that folder's requirements and run `python3 collect.py check /path/to/proximal-miao-2023-multitreatment-gaussian-proxies-v1 --run --n 128 --seed 1729`. It checks both scenarios. `checks/report.json` contains the actual environment, truth values, algorithmic diagnostics and source hashes; `checks/sample.json` contains eight-row previews and hashes of the checked n=128 tables. The ZIP has a per-file SHA-256 manifest. No human records, protected study parameters, model weights, article PDFs or large simulated data bank are included. These are local review materials only; no GitHub branch, PR, message or remote submission is created. Machine PASS is not scientific acceptance.
