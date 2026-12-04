# Natural direct effect with a hidden mediator and Gaussian proxies in Model A

## Research question

- **Primary domain.** `proximal`
- **Keywords.** Hidden mediator; Natural direct effect; Proxy measurement; Linear Gaussian structure; Logistic treatment
- **Question and intended use.** Can proximal methods recover the population natural direct effect when the mediator is hidden but two proxy vectors are measured? This local contribution reconstructs Model (a) of Ghassami, Yang, Shpitser and Tchetgen Tchetgen (2025). It is a candidate for scientific review and later inference evaluation. Only Model A is included; the one- and five-dimensional versions are settings of the same mechanism, not distinct contributions. This package fixes the author's five-dimensional setting.
- **Behavior under test.** Recover the direct A-to-Y path while separating the hidden M-mediated paths, including M-to-W-to-Y. Model A has no hidden A-Y confounding, but mediation is still not directly observable. It differs from Model B, which removes A-to-Y and retains U confounding, and Model C, which retains both direct treatment and hidden confounding. The ordinary total effect cannot be substituted for the natural direct effect.

## Study design and data source

- **Motivation and references.** [Causal inference with hidden mediators](https://doi.org/10.1093/biomet/asae037), Amiremad Ghassami, Alan Yang, Ilya Shpitser and Eric Tchetgen Tchetgen, *Biometrika* 112(1), asae037, 2025 (first online 2024). The full text inspected is [arXiv:2111.02927v2](https://arxiv.org/abs/2111.02927v2), dated 2023-01-26, 26 pages: Model A/mediation and natural effects in Section 2.2 and Figure 2(a), PDF pp.3-4; proxy and bridge identification in Section 3.1, pp.6-7; Section 6, Figure 3 top row and Table 1 Model (a), pp.12-13; Gaussian recipe in Appendix C, pp.22-24. The final typeset journal supplement was not retrieved and is not claimed identical to this preprint. The exact implementation follows [linear_dgp.py](https://github.com/syanga/hidmed/blob/c80bbbed2ef7f89691e699112efc64771144b650/hidmed/linear_dgp.py) and [run.py](https://github.com/syanga/hidmed/blob/c80bbbed2ef7f89691e699112efc64771144b650/run.py), pinned commit c80bbbed2ef7f89691e699112efc64771144b650, 2024-06-07. Select job 1=(dim 5, setup a, coefficient seed 1). Preserve its fixed coefficient draw, positive-score logistic sampling, dimension scalings and covariance 0.5 I. The preprint's Appendix C prints opposite logistic sign, covariance 0.1 I and unscaled coefficient draws; these are version differences, not settings silently combined here. The runner also uses n=1250,2500,5000, 100 replicates and five folds, whereas the inspected preprint uses n=4000,6000,8000, 1000 replicates and two folds. No published finite-sample table is claimed reproduced. Full hashes and source-to-field mapping are in PROVENANCE.md.
- **Population and sampling.** One independent synthetic subject per row, with five baseline covariates, binary treatment, hidden two-dimensional M, two-dimensional W and Z, and scalar Y. Coefficients are drawn once as specified below and frozen; they are not redrawn per subject, table or method. The local formal check uses n=128 and seed 1729. Source-equivalence checks also use n=1250,2500,5000; a separate 200000-row moment audit assesses the generated distribution. These are mechanism checks. The proposed future benchmark attempts 100 independent tables per n in {1250,2500,5000}, with seed 2026120300+1000*k+r for k=0,1,2 and r=1,...,100; all methods receive the same observed table for a given run. No model fitting, confidence-interval experiment, cross-fitting or bootstrap benchmark has been executed here.

## DAG and identification

- **Variables and causal structure.** X is observed baseline information. A affects hidden M and Y directly. M affects W, Z and Y; W also affects Y. Z is a mediator proxy that does not cause Y. U is an unused draw with zero loadings and no edges. It is not an active latent confounder. M and U never appear in estimator input. The diagram describes the one declared multidimensional Model-A scenario. Independent disturbances remain in the equations.
- **DAG edges.** `X -> A, X -> M, X -> W, X -> Z, X -> Y, A -> M, A -> Z, A -> Y, M -> W, M -> Z, M -> Y, W -> Y`

```mermaid
flowchart LR
  X["X (baseline covariates)"]
  A["A (treatment)"]
  M["M (hidden mediator)"]
  W["W (outcome-side proxy)"]
  Z["Z (other mediator proxy)"]
  Y["Y (outcome)"]
  U["U (unused latent draw)"]
  X --> A
  X --> M
  X --> W
  X --> Z
  X --> Y
  A --> M
  A --> Z
  A --> Y
  M --> W
  M --> Z
  M --> Y
  W --> Y
```

- **Assumptions.** Iid subjects, consistency, no interference, treatment and mediator positivity, and the Model-A sequential/cross-world exchangeability of preprint Assumption 3. Proxy restrictions are Y independent of Z conditional on A,M,X and W independent of A,Z conditional on M,X (Assumption 7). For proximal identification use mediator-proxy completeness and outcome bridge existence (Assumption 8). Both 2-by-2 mediator-to-proxy loading matrices are full rank in the fixed Gaussian construction and an affine bridge is given below. Finite rank/bridge checks support this construction, without claiming a general completeness proof from data. Logistic treatment probabilities lie strictly between zero and one for finite X; no uniform overlap bound is claimed on Gaussian support. There is no deliberate assumption violation in this scenario.

## Variables and data-generating process

- **Variables and observed input.** The observed numeric table has exactly eleven columns: X1-X5 (continuous), A (binary), W1-W2, Z1-Z2 and Y (continuous). Every method receives those same columns. The hidden M1-M2, unused U, potential outcomes, propensity g, coefficient matrices, bridge coefficients and truth are evaluation-side material, not input features. schema.csv explicitly marks M1-M2 and U unobserved. This is an iid table rather than panel or repeated measurements.
- **Draw order and scenarios.** One scenario, `model_a_multidimensional`, is declared. The probability law has independent exogenous variables; for author-code replay the implementation draws epsilon_M, epsilon_Y, epsilon_Z, epsilon_W, X, unused U, then A, and computes M,W,Y,Z. This ordering is topological because all disturbances are drawn independently before their descendants. The source's coefficient-generation seed 1 is distinct from the user-selected dataset seed. generate uses a local NumPy RandomState(seed), retaining MT19937 and the original draw order while leaving global RNG state untouched. Replicate seeds create separate datasets; changing seed or n does not create another mechanism family.

### Structural equations

- **Structural parents.** `X -> A, X -> M, X -> W, X -> Z, X -> Y, A -> M, A -> Z, A -> Y, M -> W, M -> Z, M -> Y, W -> Y`

```math
\begin{aligned}
X_i&\sim\mathcal N_5(0,I_5),\qquad U_i\sim\mathcal N(0,0.5),\\
\epsilon_{M,i},\epsilon_{W,i},\epsilon_{Z,i}&\sim\mathcal N_2(0,0.5I_2),\qquad
\epsilon_{Y,i}\sim\mathcal N(0,0.5),\\
g(x)&=\{1+\exp(-xC_{XA})\}^{-1},\qquad
A_i\mid X_i\sim\mathrm{Bernoulli}\{g(X_i)\},\\
M_i&=X_iC_{XM}+A_iC_{AM}+\epsilon_{M,i},\\
W_i&=M_iC_{MW}+X_iC_{XW}+\epsilon_{W,i},\\
Y_i&=X_iC_{XY}+A_i c_{AY}+M_iC_{MY}+W_iC_{WY}+\epsilon_{Y,i},\\
Z_i&=M_iC_{MZ}+X_iC_{XZ}+A_iC_{AZ}+\epsilon_{Z,i},\\
C_{UA}&=C_{UY}=0.
\end{aligned}
```

All exogenous Gaussian draws and the treatment randomization disturbance are mutually independent, including independence across subjects. Vectors are rows; each coefficient multiplies on the right. U is retained only to preserve the source random-number schedule and has no causal children in Model A. M is hidden. An intervention fixes A and/or M; W then follows its displayed equation using that same unit's epsilon_W. Z may change under an A intervention but never enters Y.

```math
\begin{aligned}
\tau&=C_{MY}+C_{MW}C_{WY},\qquad
\lambda=C_{XY}+C_{XW}C_{WY}+C_{XM}\tau,\\
\mu_0(x)&=E\{Y(0)\mid X=x\}=x\lambda,\\
\mu_1(x)&=E\{Y(1)\mid X=x\}=x\lambda+c_{AY}+C_{AM}\tau,\\
m_{a,b}(x)&=E\{Y(a,M(b))\mid X=x\}
=x\lambda+a c_{AY}+b C_{AM}\tau,\\
\mathrm{NDE}&=E\{Y(1,M(0))-Y(0,M(0))\}=c_{AY},\\
\mathrm{NIE}&=E\{Y(1,M(1))-Y(1,M(0))\}=C_{AM}\tau,\\
\mathrm{ATE}&=c_{AY}+C_{AM}\tau,\\
b_W&=C_{MW}^{-1}\tau,\qquad
b_X=C_{XY}+C_{XW}C_{WY}-C_{XW}b_W,\\
h_a(w,x)&=a c_{AY}+xb_X+wb_W,\\
\theta_{a,b}&=E_X[E\{h_a(W,X)\mid A=b,X\}]
=E\{Y(a,M(b))\}.
\end{aligned}
```

Thus the Gaussian conditional-moment bridge obeys E[h_a(W,X)|Z,A=a,X]=E[Y|Z,A=a,X]. In particular theta_10=c_AY, theta_00=0, and theta_11=c_AY+C_AM tau. The equality theta_10=NDE follows from the zero baseline population mean; it does not identify these as the same functional in general.

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $i,n$ | Subject index and table size | $i=1,\ldots,n$ iid subjects per table; local check n=128. Proposed n=1250,2500,5000, matching the pinned runner, and 100 attempted replicates per size. |
| $X_i$ | Observed baseline row vector | Five independent standard Gaussian coordinates, columns X1-X5. |
| $U_i$ | Unused latent scalar | Variance 0.5; source draws it but both loadings are zero. Never exported. |
| $A_i$ | Observed binary treatment | Column A; generate from the positive-score logistic g(X). |
| $M_i$ | Hidden mediator row vector | Two coordinates, not exported. No hidden A-Y confounding is active. |
| $W_i,Z_i$ | Observed mediator proxies | Two coordinates each, W1-W2 and Z1-Z2; W also affects Y. |
| $Y_i$ | Observed scalar outcome | Column Y, arbitrary simulation outcome units. |
| $\epsilon_{M,i},\epsilon_{W,i},\epsilon_{Z,i},\epsilon_{Y,i}$ | Independent structural innovations | Each component has variance 0.5, standard deviation sqrt(0.5); no shared disturbances between equations. |
| $I_d,\mathcal N_d,\mathrm{Bernoulli}$ | Distribution notation | d-dimensional identity covariance, d-dimensional Gaussian and binary draw. |
| $x,w,a,b$ | Function arguments | x is a five-vector, w a two-vector, a and b are fixed treatment levels in {0,1}; in m_ab, a controls the outcome equation and b the mediator world. |
| $g(x)$ | Treatment propensity | Explicit fixed score: $[1+\exp\{-(0.10090251810597854x_1+0.1787996192816399x_2-0.11055915914811158x_3-0.12491397769200042x_4+0.12413851055761457x_5)\}]^{-1}$. |
| $\tau$ | All M-to-Y paths | $C_{MY}+C_{MW}C_{WY}$ includes both the direct M path and M-to-W-to-Y. |
| $\lambda,\mu_0,\mu_1,m_{a,b}$ | Explicit reduced means | $\mu_0(x)=1.4088170985730986x_1+0.04437564707626779x_2+1.0776671780911213x_3-0.1837662918074241x_4+1.2178876234610199x_5$; $\mu_1(x)=\mu_0(x)+1.259336930460013$; $m_{a,b}(x)=\mu_0(x)+0.8120149932386767a+0.44732193722133645b$. Numeric expansions are rounded binary64 evaluations; exact configured matrices determine the law. |
| $b_W,b_X,h_a$ | Outcome bridge | Solve the displayed two-dimensional linear system; $b_W=(3.3246625032985007,-3.9450154732614955)^T$. h is diagnostic/oracle material, never an observed column. |
| $\theta_{a,b}$ | Nested population mean | Average over the baseline X population, not the selected treatment group's X distribution. |
| NDE, NIE, ATE | Population contrasts | Primary NDE=0.8120149932386767; auxiliary NIE=0.44732193722133645 and ATE=1.259336930460013. |
| $\mathcal S(l,u)$ | Source signed-uniform coefficient sampler | Independent sign with probabilities 1/2 and independent Uniform(l,u) magnitude; supports [-u,-l] union [l,u]. Source l=0.5,u=1. Each coefficient block is drawn once at constructor level and is fixed across subjects/tables. |
| Coefficient seed and generation order | Exact source numeric setting | Legacy NumPy MT19937 seed 1, author run.py job 1. Draw XA,UA,XM,AM,XY,UY,MY,AY,WY,MZ,XZ,AZ,MW,XW in that order, then zero UA and UY. XA/UA draw S(0.2,0.4) divided by sqrt(input dimension); XM,XZ,XW draw S(0.5,1)/sqrt(5); MY,MZ,MW,WY draw S(0.5,1)/sqrt(2); AM,AY,AZ are unscaled S(0.5,1); XY is 2 S(0.5,1)/sqrt(5); the unused UY block is -3 S(0.5,1) before zeroing. All fixed realized entries follow below. |
| $C_{XA}$ | X to treatment logit; 5 by 1 | $\begin{bmatrix}0.10090251810597854\\0.1787996192816399\\-0.11055915914811158\\-0.12491397769200042\\0.12413851055761457\end{bmatrix}$ |
| $C_{UA}$ | Unused U to treatment, switched off; 1 by 1 | $\begin{bmatrix}-0.0\end{bmatrix}$ |
| $C_{XM}$ | X to hidden M; 5 by 2 | $\begin{bmatrix}-0.22973084976304634 & -0.3735278906963729\\-0.3169189882929801 & 0.34853364122421865\\-0.2549982715351821 & -0.2679036373537511\\0.40265872656720386 & -0.44011666808094224\\-0.29369057456558617 & -0.3784148408496837\end{bmatrix}$ |
| $C_{AM}$ | Treatment to hidden M; 1 by 2 | $\begin{bmatrix}0.9473033317519237 & -0.542522105684889\end{bmatrix}$ |
| $C_{XY}$ | X to Y; 5 by 1 | $\begin{bmatrix}0.7470828511827309\\0.712440558305078\\0.7475864393403896\\-0.6313707334370097\\0.5355610428819774\end{bmatrix}$ |
| $C_{UY}$ | Unused U to Y, switched off; 1 by 1 | $\begin{bmatrix}0.0\end{bmatrix}$ |
| $C_{MY}$ | Hidden M to Y; 2 by 1 | $\begin{bmatrix}-0.6486381267687791\\-0.36001927305642284\end{bmatrix}$ |
| $c_{AY}$ | Direct treatment to Y; 1 by 1 | $\begin{bmatrix}0.8120149932386767\end{bmatrix}$ |
| $C_{WY}$ | Outcome-side proxy W to Y; 2 by 1 | $\begin{bmatrix}-0.4590874141293513\\-0.5112857578806721\end{bmatrix}$ |
| $C_{MZ}$ | Hidden M to Z; 2 by 2 | $\begin{bmatrix}0.5194542626124707 & -0.38755541935478616\\0.6729429759126875 & -0.39579965069143314\end{bmatrix}$ |
| $C_{XZ}$ | X to Z; 5 by 2 | $\begin{bmatrix}0.35428017767811315 & 0.3501485740194453\\0.36088757900836393 & 0.4374946728717477\\-0.28196347166187063 & -0.27526341654179537\\-0.34288950649876193 & -0.4360194229678384\\-0.3338582745624258 & 0.3444887463900433\end{bmatrix}$ |
| $C_{AZ}$ | Treatment to Z; 1 by 2 | $\begin{bmatrix}0.5226728642873266 & 0.5699830595958573\end{bmatrix}$ |
| $C_{MW}$ | Hidden M to W; 2 by 2 | $\begin{bmatrix}-0.665785396888529 & -0.544750888619493\\0.5119383026530524 & 0.6689710530094256\end{bmatrix}$ |
| $C_{XW}$ | X to W; 5 by 2 | $\begin{bmatrix}-0.3662313714386687 & -0.25185166470302317\\0.37794123541025126 & 0.36844796677776814\\0.30274998399471276 & -0.3942708966045482\\0.3033297147510764 & -0.391935390787056\\-0.42068082199754775 & -0.22621610878128784\end{bmatrix}$ |


## Data-generating process and estimand

- **Estimand.** Pure natural direct effect (NDE). The target is E[Y(1,M(0))-Y(0,M(0))], averaging over the Model-A subject population, with treatment contrast 1 versus 0, baseline mediator world 0, and outcome scale Y. Y(a,m) incorporates the natural downstream W(m,X,epsilon_W); hold the same X and disturbances fixed across the two worlds. This cancels all mediated paths and leaves c_AY=0.8120149932386767. The auxiliary natural indirect effect is E[Y(1,M(1))-Y(1,M(0))]=0.44732193722133645, and ATE=1.259336930460013. Only NDE is the collection truth output. The preprint targets psi_1^{1,0}=theta_10 in its Model-A experiment; the author code true_psi returns c_AY. This agrees numerically here because theta_00=0. Selecting the NDE contrast is explicitly documented and does not relabel a general nested mean as an effect.
- **Truth check.** truth.py returns the stored c_AY scalar directly, with estimated_error=0 for absence of numerical integration or Monte Carlo approximation; the source-version/parameter reconstruction is a separate issue. Tolerance is 1e-10. verify.py derives path effects with 60-digit Decimal arithmetic, evaluates 4096 paired nested potential-outcome worlds using a different PCG64 stream, checks three zero-path special cases, and solves population observed-instrument bridge equations without using the truth result to construct the answer. The population moments yield bridge intercept 0.8120149932386604 and residual 4.44e-16, agreeing with NDE to about 1.63e-14. The fixed proxy determinants are 0.05520288153950749 and -0.1665123127462124. A 200000-row audit uses independently derived means/covariances, including Gaussian Stein integration of the logistic assignment. Its diagnostic uncertainty is separate from analytical truth precision. Independent derivations share the declared equations and coefficients; they are not independent-person replication. Full results are retained in checks/report.json and local_validation.json.

## Benchmark comparison

- **Output and comparator.** Each method estimates this scalar NDE and may return a nominal 95% interval. An observed-data baseline fits an affine outcome bridge separately in each treatment arm by moments E[(1,X,Z)^T(Y-h_a(W,X))|A=a]=0. Fit E[W|A=0,X] from observed controls, standardize the fitted h_1-h_0 over all sampled X and the fitted control-world W mean, and report that NDE estimate. This linear moment estimator is a comparator for the declared affine construction; record singular systems, near-empty arms and regularization choices. The source POR/PIPW/PMR approaches may be adapted to the same NDE contrast by estimating theta_10 and theta_00, using identical observed columns and declared nuisance fitting. A total-effect regression is a different target and cannot be scored as an NDE estimator. Neither M, true coefficients, g nor h is given to any comparator.
- **Scoring and replication.** The proposed comparison, not executed in this contribution, uses the 100 attempted tables per size and seed schedule above. Report NDE bias, RMSE, runtime and failure rate separately by size. Point metrics are calculated over finite successful estimates and shown with their denominator; missing/nonfinite/exceptional runs remain in the failure count out of 100. For 95% intervals report empirical coverage out of all 100 attempts, counting missing/failed intervals as noncoverage; show mean interval length over valid intervals with its own count. Do not silently replace failures or use oracle fallbacks. There is one scenario, so no scenario-weight ambiguity; if a combined size score is shown, weight each size 1/3 and retain size-level outputs. Pair methods on the same tables. This package reports mechanism validation only, not measured coverage, estimator ranking or PFN performance.

## Materials and access

- **Public materials.** The journal DOI, inspected versioned arXiv preprint and pinned author source above are the references. Author code is Apache-2.0 licensed; the full license, attribution and modification notice are included. No article PDF, author estimator library, raw personal data, model weights or large generated data bank is redistributed. This package adapts the attributed generator recipe, retains its numerical law and adds local RNG isolation, fixed JSON coefficients, observed-only exports and verification. AI assisted extraction, derivation, implementation and checks; no named scientific acceptance or independent human reproduction is claimed.
- **Reproduction and protected materials.** The local folder and ZIP are both named `proximal-ghassami-2025-hidden-natural-mediation-v1`. They contain the eight collection files, LICENSE, NOTICE.md, PROVENANCE.md, local_validation.json and checks/report.json plus checks/sample.json; the ZIP adds MANIFEST.json. Exact coefficients, source fingerprints, selected scenario, seeds and numerical results are available for review. There are no hidden evaluation assets in this contribution. From the student package root run `python3 -m pip install -r ../DGP/NP5/proximal-ghassami-2025-hidden-natural-mediation-v1/requirements.txt`, then `python3 collect.py check ../DGP/NP5/proximal-ghassami-2025-hidden-natural-mediation-v1 --run --n 128 --seed 1729`. To make a new snapshot after edits, run `python3 collect.py pack ../DGP/NP5/proximal-ghassami-2025-hidden-natural-mediation-v1 --out ../DGP/NP5/proximal-ghassami-2025-hidden-natural-mediation-v1-new.zip`. The separate proposal follows the current seven-section template. The official proposal checker has been run locally against this Markdown; no PR preview is claimed checked because no PR was created. Local generation and validation are complete; scientific review, independent-person reproduction and duplicate-family approval remain pending. No GitHub upload or external submission has been performed.
