# Spatial image mediator with radial activation and subject-specific spatial noise

## Research question

- **Primary domain.** `mediation`
- **Keywords.** Source-grounded mechanism; Linear structural model; No treatment mediator interaction
- **Question and intended use.** Estimate the precisely defined indirect effect below. Candidate for scientific review; no benchmark acceptance is claimed.
- **Behavior under test.** A two-dimensional spatial image mediator with overlapping nonlinear radial activation maps, 66-dimensional within-subject spatial noise,400 pixel errors and observed confounders. This is a new source and family, unlike the retained 1D AR1, independent trait pairs, directed mediator graph or latent subgroup models. Coefficient images vary over location, while outcome regression is linear; spatial radial construction alone is not labeled nonlinear outcome regression.

## Study design and data source

- **Motivation and references.** [Xu, Y., Johnson, T. D., Heitzeg, M. and Kang, J. (2026). Bayesian Image Mediation Analysis. Journal of the American Statistical Association, published online 27 March 2026.](https://doi.org/10.1080/01621459.2026.2613465) Locator: Published article Sections 2 and 5; PMC13215687. Exact implemented fixed case: author BIMA commit 3f06e4f1224a827935e756bc4ed22ae0c320a5e4, docs/small_example.R lines 1-71 and R/help_functions_for_testing.R lines 20-89. BayesGPfit commit 33b35f48c76e84d59f958365002c5d659feb05df, R/fastGPfit.R grid and eigenfunction functions, src/GPlib.cpp lines 282-318,439-448. Use the exact author-package one-region worked example (20x20 pixels), not a claim to reproduce every published simulation table. Rename exposure X to A and observed confounders to C1,C2. One subject is one wide numeric row; pixels are not independent sampling units. Retain the author helper coefficient projection, soft threshold, beta image multiplier 1.5, all noise scales, and dataset-level uniform nuisance coefficient draws. Preserve the author code unscaled pixel sum in Y; do not silently replace it with the article normalized 1/p sum. The target is the unit-contrast NIE of this explicitly specified code version. Python RNG and QR basis orientation need not match R bitwise. The Hermite polynomial column span, orthogonal projector QQ^T, projected coefficients and isotropic subject-noise covariance are invariant to basis orientation and nonzero column rescaling. An independent weighted-Legendre/SVD route checks this equivalence. No author software or paper PDF is redistributed.
- **Population and sampling.** One independent subject per wide row conditional on table-level nuisance draws. The author helper draws zeta_M,zeta_Y once per table, so rows are exchangeable with shared random nuisance coefficients before conditioning. Spatial correlation occurs within each subject image, not by treating400 pixels as400 subjects. Source n=300; small check n=128.

## DAG and identification

- **Variables and causal structure.** The observed columns and their roles are specified below. Each equation uses its listed substantive parents. Disturbances appear only in the equations. The edge list represents the union over declared scenarios; a zero coefficient removes its arrow.
- **DAG edges.** `C -> M, C -> Y, A -> M, A -> Y, M -> Y`
- **Assumptions.** Consistency, no interference and structural interventions on the entire image mediator. Exposure independent of C and all noise roots; observed C controls mediator-outcome confounding. Independent subject-level mediator and outcome disturbances conditional on the table nuisance coefficients; cross-world independence follows from this structural model. Gaussian exposure and full-rank pixel error covariance provide positivity for the unit contrast. The article normalized integral and this author-code pixel sum must be distinguished.

## Variables and data-generating process

- **Variables and observed input.** Every estimator receives only C1,C2,A,M1 through M400,Y. Fixed grid coordinates are documented above; no individual latent noise or counterfactual labels are observed. The schema gives binary or real-valued support. No oracle nuisance functions, individual counterfactuals, noise draws, or effect labels are output.
- **Draw order and scenarios.** Draw in the displayed order, using a local NumPy random generator. The check uses n=128 and seed=1729 for every declared scenario, plus a second seed for variation and the original seed for reproducibility. Scenario definitions: {"author_one_region": {"setting": "author_one_region"}}. Coefficients are not re-drawn per row. Zero-path scenarios remain scenarios of the same family.

### Structural equations

- **Structural parents.** `C -> M, C -> Y, A -> M, A -> Y, M -> Y`

```math
\begin{aligned}
s_j\in\{-1,-1+2/19,\ldots,1\}^2,\quad p=400,\quad j=1,\ldots,p,\\
S_v(x)=\mathrm{sign}(x)(|x|-v)_+,\\
f_\alpha(s)=2\log\{1+S_{1.2}(2-\|s-(-0.1,-0.1)\|^2)^2\},\\
f_\beta(s)=2\log\{1+S_1(2-\|s-(0.3,0.3)\|^2)^2\},\\
c=\sqrt{0.01^2+2(0.01)(10)},\quad u_j=6s_j,\\
F_{j,(r,t)}=e^{-c\|u_j\|^2}H_r(\sqrt{2c}u_{j1})H_t(\sqrt{2c}u_{j2}),\quad r+t\le10,\\
Q=\mathrm{orth}(F)\in\mathbb R^{400\times66},\quad P=QQ^T,\\
\alpha=S_{0.5}(Pf_\alpha),\quad\beta=S_{0.5}(1.5Pf_\beta),\\
\zeta_Y\sim U(-2,2)^2,\quad\zeta_M\sim U(-0.02,0.02)^2,\\
C_i\sim N_2(0,25I_2),\quad A_i\sim N(0,25),\quad\theta_i\sim N_{66}(0,0.01I_{66}),\\
\eta_i=Q\theta_i,\quad\epsilon_{M,i}\sim N_{400}(0,4I_{400}),\quad\epsilon_{Y,i}\sim N(0,0.01),\\
M_i=\alpha A_i+\mathbf1_{400}\zeta_M^TC_i+\eta_i+\epsilon_{M,i},\\
Y_i=\beta^TM_i+0.01A_i+\zeta_Y^TC_i+\epsilon_{Y,i}.
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $s_j,\,j,\,p$ | Fixed observed pixel coordinates and ordering | $20\times20$ uniform grid on $[-1,1]^2$; $j=1+i_x+20i_y$, with $i_x,i_y\in\{0,\ldots,19\}$. The observed $M_j$ corresponds to $s_j$. One wide row per subject. |
| $S_v,\,(x)_+$ | Soft threshold and positive part | $S_v(x)=\mathrm{sign}(x)\max(\lvert x\rvert-v,0)$, applied elementwise. Use $v=1.2$ and $v=1$ for the input images, and $v=0.5$ after projection. |
| $f_\alpha,\,f_\beta,\,\alpha,\,\beta$ | Fixed activation images and final path coefficients | Radial formulas from `docs/small_example.R`; the author helper multiplies the $\beta$ input image by $1.5$ before projection. These are fixed inputs, with no learned parameters. |
| $H_r,\,H_t,\,r,\,t,\,F,\,Q,\,P,\,c,\,u$ | Spatial basis and projector | Physicists Hermite polynomials, with $r,t\ge0$ and $r+t\le10$ ($66$ directions). Set $c=\sqrt{0.2001}$ and $u=6s$. The columns of $Q$ are an orthonormal basis for the column space of $F$; $P=QQ^T$. Fixed across all rows and replications. |
| $\zeta_Y,\,\zeta_M$ | Dataset-level nuisance coefficient vectors | Each vector has $2$ independent entries. Draw $\zeta_Y$ from $U(-2,2)^2$ and $\zeta_M$ from $U(-0.02,0.02)^2$, once per table; all rows share those draws. This retains the original helper behavior. |
| $C_i,\,A_i$ | Observed confounders and exposure | Independent $N(0,25)$ entries. The vector $C_i$ has dimension $2$; $A_i$ is continuous, with no binary recoding. |
| $\theta_i,\,\eta_i$ | Subject-level spatial noise | $\theta_i\sim N_{66}(0,0.01I_{66})$ independently across subjects, and $\eta_i=Q\theta_i$ has covariance $0.01P$. This spatial noise has $66$ basis directions and no direct arrow to $Y$. |
| $\epsilon_{M,i},\,\epsilon_{Y,i}$ | Independent measurement and outcome errors | Pixel errors have standard deviation $2$; outcome errors have standard deviation $0.1$. Independent of the preceding roots, across subjects and across pixel measurement errors. |
| $M_i,\,Y_i,\,\mathbf{1}_{400},\,I_d$ | Observed image, scalar outcome and constants | The observed $M_i$ contains $400$ pixels. The outcome $Y_i$ uses the unscaled sum $\beta^TM_i$, exactly as in the author helper. The vector $\mathbf{1}_{400}$ contains ones; $I_d$ is the identity matrix. |
| $i,\,n$ | Sampling level | The source worked example uses $n=300$; the executable check uses $n=128$ and seed $1729$. Conditional on the table-level $\zeta$ draws, subjects are iid. All $400$ pixel values remain in one row. |

## Data-generating process and estimand

- **Estimand.** Joint NIE. $E[Y(1,M(1))-Y(1,M(0))]=\sum_{j=1}^{400}\alpha_j\beta_j$ for a unit exposure contrast 0 to1 in the author-code unscaled-pixel model, averaged over its nuisance draws.
- **Truth check.** Holding C, $\eta$ and all disturbances fixed, $M(1)-M(0)=\alpha$ and the outcome difference is $\beta^T\alpha$ for every subject and every dataset nuisance draw. Hence the population NIE is the finite sum, not divided by400. The article also defines a normalized spatial integral; that is a different scale and is not substituted for this code target. See truth.py for the main calculation and verify.py for the separate structural calculation. Numerical validation is not independent-person reproduction or scientific approval.

## Benchmark comparison

- **Output and comparator.** Return the scalar joint NIE on the declared unscaled sum scale and a95% interval; optionally report the400 pixel effects alpha_j beta_j. Compare the source BIMA spatial mediation estimator with a correlated-mediator model and a nonspatial sparse reference, all receiving the same C,A,M,Y. A400-mediator unregularized fit is not a correctly specified feasible baseline at n=300. Proposed evaluation:1000 attempted replicates, common seeds/tables, bias, RMSE,95% coverage, interval length and failure rate; retain failures in the attempted denominator. No estimator-performance experiment has been executed.
- **Scoring and replication.** No bootstrap, PFN training, interval comparison or empirical coverage claim is included in this contribution. Numerical verification tolerances are fixed before checks, not relaxed after failures.

## Materials and access

- **Public materials.** Source article above and its cited public preprint/full text. No paper PDF, copyrighted author code, raw personal records or protected evaluation tables are included. The code is independently written with AI assistance; source sharing terms require maintainer review.
- **Reproduction and protected materials.** Unzip the standalone mechanism ZIP, install requirements.txt, and run the supplied student harness from its root: `python collect.py check PATH_TO_MECHANISM --run --n 128 --seed 1729`. All declared scenarios must pass. Source files, config.json, schema.csv, checks/report.json and MANIFEST.json accompany each ZIP. There are no hidden official test assets. Submit one proposal per PR and transfer its ZIP to the maintainer through the agreed channel. Scientific review and independent-person reproduction remain pending.
