# Geodesic DiD for univariate truncated Gaussian distributions

## Research question

- **Primary domain.** `did`
- **Keywords.** Distribution-valued outcome; Wasserstein geometry; treatment-by-time scale change; truncated Gaussian; two-period panel.
- **Question and intended use.** Can a distributional DiD method recover the magnitude of a post-treatment geodesic average treatment effect on the treated (GATT) when treatment changes the scale of a random truncated Gaussian distribution? This is a locally reproducible candidate for evaluation, using the univariate mechanism in Zhou et al. and a fixed scalar query for the current collection interface.
- **Behavior under test.** Recover a population effect in distribution shape under geodesic parallel trends while distinguishing a Wasserstein barycenter from a distribution obtained by plugging in an average location. Treating the quantile coordinates as independent units, or scoring a scalar mean ATT against a distributional GATT length, changes the question.

## Study design and data source

- **Motivation and references.** The source is Zhou, Y., Kurisu, D., Otsu, T., and Müller, H.-G. (2026), [Geodesic difference-in-differences](https://doi.org/10.1093/biomet/asag054), *Biometrika*, asag054, advance accepted manuscript, published online 11 September 2026. Reconstruction uses [arXiv:2501.17436v2](https://arxiv.org/abs/2501.17436v2), Section 5.1–5.2 (PDF pages 18–20), Definition 2 and Assumption 2 (page 12), and Supplement S.3.2 (page 44). The [author simulation](https://github.com/yidongzhou/geodesic-did/blob/6c7237af41226a2d68071c1f54d6e65339297fcb/simulations/mea.R) and [estimator representation](https://github.com/yidongzhou/geodesic-did/blob/6c7237af41226a2d68071c1f54d6e65339297fcb/R/gdd.R) are pinned to commit `6c7237af41226a2d68071c1f54d6e65339297fcb`.
- **Population and sampling.** Units are iid and observed before and after treatment; group membership is independently Bernoulli(0.25). Each period's outcome is a univariate distribution. One table row is one unit, with its group indicator and both distribution representations. The source uses n=50,200,1000 and 500 Monte Carlo replicates per size. Local checking generates one n=128 table with seed 1729, plus the deterministic replay and verification calls described below.

The manuscript says that 100 observations are sampled independently from each distribution. The pinned simulation instead supplies 101 deterministic quantiles including the two support endpoints. This contribution follows the latter and marks that measurement choice as an adaptation to the manuscript. A second adaptation is to use the actual random-location population barycenters: the paper and reference code use fixed-location truncated Gaussians, which do not generally equal those barycenters. The generator itself is preserved. The scalar query is GATT length for the finite representation, rather than the paper's full geodesic target. None of these choices is presented as an author-confirmed correction.

## DAG and identification

- **Variables and causal structure.** A is the observed treatment-group indicator. X0 and X1 are unobserved pre/post Gaussian location parameters, independent of A and each other. Y0 and Y1 denote observed distribution-valued outcomes, represented by 101 coordinates apiece. X0 determines Y0; X1 and post-period treatment determine Y1. There are no baseline confounding covariates, spillovers, clusters, staggered timing, or arrows from a latent location into treatment. Disturbances are specified in the equations.
- **DAG edges.** `X0 -> Y0, X1 -> Y1, A -> Y1`
- **Assumptions.** Consistency, no anticipation, no interference, iid units, common measurement and geometry across groups, and 0<Pr(A=1)<1. Under the actual generating law, treatment is independent of both location disturbances. Consequently the treated and control pre-period barycenters coincide, as do their untreated post-period barycenters. Geodesic parallel trends then follows because transporting the control pre-to-post change from the same pre-period barycenter ends at the control post barycenter. The geometry is univariate 2-Wasserstein, with the optimal-transport construction of Supplement S.3.2. This argument applies to the equal-mass 101-point representation used here.

```mermaid
flowchart LR
X0["X0 (unobserved pre-period location)"] --> Y0["Y0 (observed pre-period distribution)"]
X1["X1 (unobserved post-period location)"] --> Y1["Y1 (observed post-period distribution)"]
A["A (treatment group)"] --> Y1
```

## Variables and data-generating process

- **Variables and observed input.** Each generated row contains `A`, `Y0Q000`–`Y0Q100`, and `Y1Q000`–`Y1Q100`: 203 numeric columns. Outcome coordinates are in [-3,3]. The two outcome vectors are equal-mass discrete measures, each assigning mass 1/101 to every coordinate. Their coordinates are related observations of one distribution, not separate experimental units. X0, X1, counterfactual distributions, oracle functions, and target values are withheld from the observed table. There are zero baseline covariates; 202 outcome coordinates are not high-dimensional confounders.
- **Draw order and scenarios.** Draw all A values, then independent pre-period and post-period location disturbances. Form the locations, scales, and exact truncated-normal quantiles. Return the two observed outcome vectors. The only declared scenario is `source_quantile_grid`: source coefficients and support remain fixed. The beta=0 configuration used inside verification is a special-case check, not another contributed DGP. NumPy PCG64 uses the supplied seed and does not reproduce R's random sequence bit for bit.

### Structural equations

- **Structural parents.** `X0 -> Y0, X1 -> Y1, A -> Y1`

For independent units i, periods t in {0,1}, potential treatment a in {0,1}, and grid indices j=0,...,100, generate in the following order:

```math
A_i\sim\mathrm{Bernoulli}(0.25),\qquad
\epsilon_{i0},\epsilon_{i1}\stackrel{\mathrm{iid}}{\sim}N(0,1),
\qquad A_i\perp(\epsilon_{i0},\epsilon_{i1}).
```

```math
X_{i0}=\epsilon_{i0},\qquad X_{i1}=1+\epsilon_{i1},\qquad
\sigma_t(a)=1+at,\qquad
Y_{it}(a)=\mathrm{TN}_{[-3,3]}(X_{it},\sigma_t(a)).
```

Y here denotes a probability distribution with pre-truncation Gaussian location and scale. Using the same post location in its two potentials specifies a coupling; only the actual observed potential is returned. Define the truncated Gaussian quantile function for 0<p<1 by

```math
Q(p;\mu,\sigma)=\mu+\sigma\Phi^{-1}\left[
\Phi\left(\frac{-3-\mu}{\sigma}\right)+p\left\{
\Phi\left(\frac{3-\mu}{\sigma}\right)-\Phi\left(\frac{-3-\mu}{\sigma}\right)
\right\}\right],\quad Q(0;\mu,\sigma)=-3,\quad Q(1;\mu,\sigma)=3.
```

The observed coordinates and their interpretation as measures are

```math
\begin{aligned}
&p_j=j/100,\quad j=0,\ldots,100,\qquad
Y_{it,j}=Q\!\left(p_j;\,X_{it},\,1+A_i t\right),\quad t\in\{0,1\},\\
&Y_{i0,j}=Q(p_j;X_{i0},1),\qquad
Y_{i1,j}=Q(p_j;X_{i1},1+A_i),\qquad
\widetilde Y_{it}=\frac{1}{101}\sum_{j=0}^{100}\delta_{Y_{it,j}}.
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| i, n | Unit index and independent sample size | i=1,...,n; source n=50,200,1000; local n=128 |
| t, a, j | Time, treatment level, quantile-grid index | t,a in {0,1}; j=0,...,100; post treatment acts only at t=1 |
| A_i | Observed group indicator | Bernoulli(0.25), independent of all location disturbances |
| epsilon_i0, epsilon_i1 | Independent unobserved disturbances | N(0,1), independent across units and times |
| X_i0, X_i1 | Unobserved Gaussian kernel locations | X_i0=epsilon_i0; X_i1=1+epsilon_i1; not supplied to methods |
| alpha1, alpha2, beta, location_sd | Source mechanism coefficients | All equal 1; sigma_t(a)=alpha1+beta*a*t, X_it=alpha2*t+location_sd*epsilon_it |
| sigma_t(a) | Gaussian kernel scale before truncation | 1+a*t; observed pre scale=1; post scale=1+A_i |
| lower, upper | Common support bounds | -3 and 3, respectively; fixed in both groups and periods |
| TN, Phi, Q | Truncated Gaussian law, normal CDF, quantile function | TN is N(mu,sigma^2) conditioned on [-3,3]; Phi is the N(0,1) CDF; Q is the explicit inverse above |
| p_j, M | Fixed probabilities and number of intervals | M=100, p_j=j/100; includes both support endpoints |
| Y_it(a) | Distribution-valued potential outcome | TN with location X_it and scale 1+a*t; not a scalar measurement |
| Y_it,j | Observed quantile coordinates | The Q formulas above; stored with j padded to three digits |
| delta_x, tilde Y_it | Point mass and observed discrete measure | delta_x puts unit mass at x; tilde Y assigns 1/101 to each coordinate |
| W2 | Univariate 2-Wasserstein metric | For equal-mass sorted vectors x,z: W2(x,z)=sqrt(sum_j(x_j-z_j)^2/101) |
| epsilon, phi | Generic post-location disturbance and its density | epsilon~N(0,1); phi(e)=exp(-e^2/2)/sqrt(2*pi) |
| q_a,j | Post-period population barycenter coordinates | Integral Q(p_j;1+e,1+a)*phi(e) de |
| nu_d,t(0), nu_d,t(1) | Group-time potential-outcome barycenters | W2 Fréchet means conditional on A=d; d in {0,1}; observed pre means are equal across d |
| Gamma_alpha,beta | Geodesic transport | The monotone optimal-transport map from alpha to beta applied to the base measure; Gamma_alpha,beta(alpha)=beta |
| s, gamma(s) | Position along the GATT geodesic | s in [0,1]; coordinates (1-s)q_0,j+s*q_1,j |
| L101 | Scalar query and scoring target | W2 length between the post-period potential barycenters; defined below |
| GH orders, Simpson settings | Reproducible numerical integration | GH=64,96,128; independent Simpson=180,360 panels on [-9,9], CDF bisection=49 steps |
| r, seed | Proposed replicate index and RNG seed | r=0,...,499; seed=1729+r for each sample-size cell; local check seed=1729 |

The table's coefficients, support, assignment probability and grid are from the pinned source simulation. The scalar query, corrected population-reference calculation, and local seed stream are contribution choices. Exact endpoints have equal mass with all other coordinates. The resulting metric is exact for the finite representation; it is not asserted to equal the continuous-distribution W2 integral.

## Data-generating process and estimand

- **Estimand.** GATT length for the 101-point representation (L101). The treated population's counterfactual and treated post-period barycenters have coordinates q_0,j and q_1,j, respectively. Because A is independent of epsilon, their unconditional location integrals equal the conditional-on-A=1 integrals. Define

```math
q_{a,j}=\int_{-\infty}^{\infty}Q(p_j;1+e,1+a)\phi(e)\,de,
\qquad
L_{101}=\left[\frac{1}{101}\sum_{j=0}^{100}(q_{1,j}-q_{0,j})^2\right]^{1/2}.
```

L101 is nonnegative and in outcome units. The original full GATT is the geodesic with coordinates (1-s)q_0,j+s*q_1,j; the scalar length summarizes its magnitude and loses direction. It differs from ordinary scalar mean ATT, the average of unit-specific distances, and the full continuous-distribution effect.

- **Truth check.** Average the unit quantile functions over the random location using Gauss–Hermite orders 64,96,128, then take the exact 101-coordinate norm. The reference is L101=0.6174778142385294, with an order-change diagnostic of about 9.61e-11. A separately implemented truncated-CDF bisection followed by Simpson integration on [-9,9] gives 0.6174778142385161, differing by about 1.33e-14. Normal tail mass outside that interval is below 2.3e-19; the order diagnostic is not a rigorous uniform error bound. Setting beta=0 gives exactly zero.

The source shortcut substitutes location=1 before forming the quantiles. It gives grid length approximately 0.6471238600648425; it is not used as the ground truth for this random-location law. This distinction is documented in `card.md`, the metadata, and the executable verification report. It requires scientific review, rather than being hidden behind a local PASS.

## Benchmark comparison

- **Output and comparator.** All methods receive the same A and 202 observed outcome coordinates for each replicate. A geodesic-DiD method estimates the transported counterfactual and treated post endpoints, then reports their W2 distance as an L101 estimate. A simple treated-post versus control-post empirical barycenter comparison is an appropriate baseline under this mechanism's independent assignment. A mean-only DiD may be reported for its own scalar-mean target as a diagnostic, but must not be scored against L101 as if the targets were interchangeable. No method receives latent locations or oracle curves. If full endpoints are returned, secondary endpoint W2 errors can be reported separately.
- **Scoring and replication.** Propose 500 attempted replications at each n=50,200,1000, seed=1729+r for r=0,...,499, using paired tables across methods. Report L101 bias, RMSE, runtime, and failure rate. For methods returning 95% intervals, report empirical coverage and interval length for L101. Report each sample-size cell separately; any aggregate uses equal weight across the three cells. Empty treatment arms, nonmonotone distributions, nonfinite values, missing results, and fit errors count as failures, without regenerating favorable treatment assignments. Present attempted and successful counts, successful-fit metrics with their denominators, and failures divided by all attempts. The 500-replicate comparison and coverage evaluation are proposed, not executed by this local contribution.

## Materials and access

- **Public materials.** The DOI, arXiv v2, and immutable author-code links above identify the public sources. The author's code has an [MIT license](https://github.com/yidongzhou/geodesic-did/blob/6c7237af41226a2d68071c1f54d6e65339297fcb/LICENSE), preserved in `LICENSE.md`. Article rights are separate: the local PDF metadata gives the arXiv nonexclusive distribution license. The article PDF, original R files, and any real data are excluded from the contribution. AI assisted with reconstruction, derivation, coding and documentation; no named scientific acceptance or independent human reproduction is claimed.
- **Reproduction and protected materials.** The mechanism directory contains the generator, scalar truth, independent verification, configuration, schema, metadata, license and source card. The ZIP adds fresh `checks/` evidence and the per-file SHA-256 manifest. From the task2 workspace, run the following with Python 3.10+ and NumPy installed in that same interpreter:

```bash
python3 DGP_学生参考包/collect.py check DGP/D3/did-zhou-2026-geodesic-univariate-truncated-gaussian-v1 --run --n 128 --seed 1729
```

This checks all declared scenarios; the harness generates the same-seed table twice and a seed+1 table for replay and change checks. Sample evidence retains only the first eight rows plus full-table hashes. There are no protected data or hidden test assets in this local teaching-sized package. The supplied ZIP and exact settings can be reviewed locally. No GitHub PR or upload is performed. Acceptance of the 101-point measurement convention, the scalar magnitude query, and the corrected population-reference definition remains a maintainer scientific decision.
