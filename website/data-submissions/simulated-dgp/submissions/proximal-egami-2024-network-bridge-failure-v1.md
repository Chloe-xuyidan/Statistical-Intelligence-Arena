# Two latent network confounders with one proxy pair and outcome bridge failure

## Research question

- **Primary domain.** proximal
- **Keywords.** Network dependence; Causal peer effects; Double negative controls; Completeness failure; Outcome confounding bridge failure; Robustness stress test
- **Question and intended use.** Can methods quantify a continuous causal peer effect when two unobserved network processes drive the proxy and outcomes through incompatible loading ratios? This is a local, source-grounded robustness candidate. The structural ACPE is known, while the usual proximal outcome-bridge identification assumption is deliberately false. Admission and independent-family counting require scientific review.
- **Behavior under test.** A method may solve observed proxy moment equations and still target the wrong causal effect. Test sensitivity to the source's small, moderate and large violations while holding the causal coefficient, network generator, noise laws and measured covariates fixed. The six density/severity settings are scenarios of one mechanism. This differs from the previously collected one-confounder Appendix E.1 mechanism; it does not supply nine new ordinary identifiable proximal designs.

## Study design and data source

- **Motivation and references.** Naoki Egami and Eric J. Tchetgen Tchetgen (2024), [Identification and estimation of causal peer effects using double negative controls for unmeasured network confounding](https://doi.org/10.1093/jrsssb/qkad132), JRSS-B 86(2), 487–511. Main Section 3.1 equation (8), p.497 defines the fixed-network ACPE; Section 3.2 Assumption 2.3 and equation (9), p.498 defines the latent bridge. The [author supplement](https://naokiegami.com/paper/dnc_peer_SI.pdf), Appendix E.3 p.35, supplies all five generating laws, the three violation settings and the n=1000, 2000-replicate design. Table A3 p.36 reports source results. Appendix E.1 pp.30–31 supplies small-world rewiring probability 0.15, degree 4 or 8 and causal coefficient 0.3. The supplement was inspected on 2026-12-04; its SHA-256 is `3f0ff70d31aae6dbf2996c7e7b4094d0ed66e5403b3125fb827853f9c076ede3`. No author simulation software was obtained or executed.
- **Population and sampling.** Each table is one synthetic n-node undirected graph with a baseline and followup per node. The source E.3 sample size is n=1000, used for the final local generation check. Conditional on the graph, five independent Gaussian fields have network covariance KKᵀ; local errors are independent. Rows are dependent nodes, not independent subjects. Replicate complete graphs and data together. Implement only the two synthetic small-world branches, omitting Add Health records. A one-dimensional lattice, Python igraph version, isolate handling, random streams and numeric graph encoding are explicit reconstruction choices, not claimed original R settings.

## DAG and identification

- **Variables and causal structure.** Use graph-level vector nodes: `X_latent1` and `X_latent2` are unobserved network fields; `X` is the vector of three observed network fields; `W` is the vector C; `Y1` is baseline behavior; `A` is neighbors' mean baseline behavior; `Z` is neighbors' mean C; `Y` maps to followup column Y2; `G` is the observed graph. Arrows between vector nodes include cross-node maps, not same-person iid arrows. G is drawn independently of all primitive Gaussian draws but is a parent of the filtered fields because K depends on G; the two latent fields and three X fields are mutually independent conditional on G. G is also a parent of both peer aggregations through H. Thus both edge lists cover the full generative graph, while the estimand conditions on G. There are no contemporaneous Y-to-Y feedback cycles.
- **DAG edges.** `G -> X_latent1, G -> X_latent2, G -> X, X_latent1 -> W, X_latent2 -> W, X -> W, X_latent1 -> Y1, X_latent2 -> Y1, W -> Y1, X -> Y1, G -> A, G -> Z, Y1 -> A, W -> Z, A -> Y, Y1 -> Y, X_latent1 -> Y, X_latent2 -> Y, W -> Y, X -> Y`
- **Assumptions.** Consistency applies to the scalar peer-exposure mapping. With no self-loops and independent local disturbances, latent ignorability and the negative-control exclusions are induced conditional on both latent components, X and G. The usual outcome confounding bridge h(W,a,X) does not exist in any registered scenario: fixing a,X, the conditional W law depends only on U1+bU2, while the conditional Y mean has a different latent direction. This is the source's Assumption 2.3/completeness failure experiment. Known simulator truth must not be presented as identification from observed inputs under ordinary proximal assumptions. Adding Y1 as a second outcome proxy or imposing new structural restrictions would define a different identification strategy and must be declared. Do not apply iid standard errors or iid row bootstrap.

## Variables and data-generating process

- **Variables and observed input.** `generate(config,n,seed)` returns exactly 138 finite numeric columns: node_id; X1,X2,X3; Y1; W; A; Z; Y2; graph_chunk_bits; and graph_chunk_000 through graph_chunk_127. Scientific variables other than node_id and graph metadata have real support. Exposure is A, outcome is Y2; W=C so C is not duplicated. Neither U field, their primitive innovations, K, intervention outcomes nor truth is supplied to methods. All methods receive the same observed table. Network methods decode G first. IDs and bitsets are not regression covariates; there are six non-exposure scientific inputs X1,X2,X3,Y1,W,Z. The private diagnostic helper's second result is audit-only.
- **Draw order and scenarios.** Draw a complete graph first, then independent fields, local errors, C, Y1, A and Z, finally Y2. Each Gaussian innovation is drawn once per node and field; all such draws are mutually independent conditional on G, with covariance induced only by K and structural maps. Set d=4 or 8 and (b,v,w) to small=(0.1,0.005,0.005), moderate=(0.25,0.0125,0.0125), large=(0.5,0.025,0.025). These cross to six named scenarios, default sw4_small. Parameters stay fixed throughout each table. Graph seeds use private Python random.Random(seed); numeric innovations use NumPy PCG64(SeedSequence([seed,1])) in order U1~,U2~,X1~,X2~,X3~, then e0,e1,e2. Repeat calls with the same seed reproduce the table. Original lattice dimension and seed were unspecified: use igraph 0.11.9/C igraph 0.10.16, a one-dimensional ring, and redraw the entire graph for isolates up to 100 times, otherwise fail. This no-isolate conditioning is a declared adaptation; disconnected components remain allowed. igraph rewires both endpoints. No distance truncation or normalization beyond per-shell means is applied.

### Structural equations

- **Structural parents.** `G -> X_latent1, G -> X_latent2, G -> X, X_latent1 -> W, X_latent2 -> W, X -> W, X_latent1 -> Y1, X_latent2 -> Y1, W -> Y1, X -> Y1, G -> A, G -> Z, Y1 -> A, W -> Z, A -> Y, Y1 -> Y, X_latent1 -> Y, X_latent2 -> Y, W -> Y, X -> Y`

All formulas below condition on the drawn G. Independent disturbances are specified here rather than as diagram nodes.

$$
G\sim\mathrm{IGraphWS}(n,d/2,0.15),\qquad
H_{ij}=\frac{G_{ij}}{\sum_jG_{ij}},\qquad
\mathcal N(i;s)=\{j:d_G(i,j)=s\},\quad \mathcal N(i;0)=\{i\},
\qquad
K_{ij}=\begin{cases}0.8^{d_G(i,j)}/|\mathcal N(i;d_G(i,j))|,&j\text{ reachable},\\0,&\text{otherwise}.\end{cases}
$$

$$
\widetilde U_{jk},\widetilde X_{j\ell},\epsilon_{j0},\epsilon_{j1},\epsilon_{j2}
\overset{\mathrm{mutually\ independent}}\sim N(0,1),\quad k=1,2,\quad\ell=1,2,3;
\qquad U_k=K\widetilde U_k,\quad X_\ell=K\widetilde X_\ell,\quad S_i=\sum_{\ell=1}^3X_{i\ell}.
$$

$$
C_i=U_{i1}+bU_{i2}+0.05S_i+\epsilon_{i0},\qquad W_i=C_i.
$$

$$
Y_{i1}=U_{i1}+vU_{i2}+0.05C_i-S_i+\epsilon_{i1}.
$$

$$
A_i=\sum_jH_{ij}Y_{j1},\qquad Z_i=\sum_jH_{ij}C_j.
$$

$$
Y_i\equiv Y_{i2}=0.3A_i+0.2Y_{i1}+3U_{i1}+wU_{i2}+0.05C_i-S_i+\epsilon_{i2}.
$$

$$
Y_{i2}(a)=0.3a+3.26U_{i1}+\alpha_2U_{i2}-1.197S_i
+0.06\epsilon_{i0}+0.2\epsilon_{i1}+\epsilon_{i2},
\qquad \alpha_2=0.2v+w+0.06b=0.12b,
\qquad \mu_i(a\mid G)=E[Y_{i2}(a)\mid G]=0.3a.
$$

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| i,j; n | Node indices and table size | i,j=1,…,n; source E.3 n=1000. Code IDs are 0-based. Generator supports d+1≤n≤4096; collection checker caps n≤2048. |
| G; IGraphWS; d | Observed graph and sampling function | Python igraph Watts_Strogatz(dim=1,size=n,nei=d/2,p=0.15,loops=False,multiple=False), d∈{4,8}; min degree must be positive, at most 100 whole-graph draws. No true-network data. |
| H | Peer averaging operator | H_ij=G_ij/degree_i, degree_i=ΣjG_ij>0. No self-loops. |
| d_G(i,j); N(i;s); s | Graph distance, shell, shell index | Shortest path, exact integer shell s≥0; self at s=0; empty shells and unreachable vertices contribute zero. |
| K; ζ | Conditional network filter, decay | K_ij=ζ^d/size of the corresponding shell, ζ=0.8; all reachable distances included, no cutoff. |
| k; ℓ | Field indices | k=1,2 latent fields; ℓ=1,2,3 observed fields. |
| U~jk; X~jℓ | Primitive latent/covariate innovations | Independent N(0,1) per node and field, independent of G and all ε. |
| X_latent1=U1; X_latent2=U2 | Two unobserved network confounders | U_k=K U~k; independent fields given G, each with covariance KKᵀ; withheld from estimators. |
| X=(X1,X2,X3); S | Observed covariates and their sum | Each Xℓ=K X~ℓ; S_i=X_i1+X_i2+X_i3. Conditional fields are independent; node rows within each field are dependent. |
| εi0,εi1,εi2 | Local disturbances | Independent N(0,1) across nodes and types and of all fields and G. |
| b; v; w | Fixed severity-specific latent loadings | Small (0.1,0.005,0.005); moderate (0.25,0.0125,0.0125); large (0.5,0.025,0.025), Appendix E.3 p.35. Thus v=w=0.05b. |
| C; W | Auxiliary variable and outcome proxy | C_i=U_i1+bU_i2+0.05S_i+εi0; W=C, observed column W only. |
| Y1 | Baseline focal behavior | Y_i1=U_i1+vU_i2+0.05C_i−S_i+εi1; observed column Y1. |
| A; Z | Exposure and negative-control exposure | A=H Y1; Z=H C. Continuous support; both observed. |
| Y=Y2; τ | Followup and structural peer slope | Y_i2=0.3A_i+0.2Y_i1+3U_i1+wU_i2+0.05C_i−S_i+εi2; τ=0.3 fixed in all source scenarios. |
| α2 | Expanded U2 loading | α2=0.2v+w+0.06b=0.12b; 0.012/0.030/0.060 at increasing severity. |
| a,a′; Y_i2(a) | Scalar exposure interventions and potential outcomes | a=1,a′=0; replace A_i by a while keeping the baseline history and external realization fixed. |
| μi(a given G) | Marginal arm mean given graph | Integrate all centered fields and noises: μi(a given G)=0.3a, hence μi(1)=0.3 and μi(0)=0; not a conditional mean given observed X. |
| h(W,a,X) | Usual latent outcome bridge | Would equate E[Y2 given A=a,U1,U2,X,G] and E[h(W,a,X) given A=a,U1,U2,X,G]; deliberately nonexistent here. |
| t; δ | Latent shift and mismatch | Shift U1 by bt and U2 by −t leaves W law fixed, changes conditional mean by δt; δ=3.26b−α2=3.14b, 0.314/0.785/1.570. |
| θ | ACPE target | Network average E[Y_i2(1)−Y_i2(0) given G]=0.3. |
| graph_chunk_k; graph_chunk_bits | Lossless structural metadata | 128 unsigned 32-bit chunks per row; bit r in chunk k is G[i,32k+r]; unused positions zero. Metadata ranges: k=0,…,127 and r=0,…,31; width column=32. Decode before network analysis; never use chunks as nuisance covariates. |
| seed; R; r_rep | Reproducibility and proposed replication | Source proposes R=2000 complete tables per setting; planned seed=20261204+10000q+r_rep, scenario q=0,…,5 in config order and r_rep=0,…,1999. Paired methods receive identical tables; these 2000-replicate evaluations are not executed here. |

## Data-generating process and estimand

- **Estimand.** ACPE. $\theta(1,0\mid G)=n^{-1}\sum_{i=1}^nE\{Y_{i2}(1)-Y_{i2}(0)\mid G\}=0.3$. Units are followup outcome units per one-unit increase in the scalar first-order peer exposure. This is the source focal-node exposure-mapping intervention, not simultaneous arbitrary assignment of every neighbor behavior. The truth remains 0.3 after averaging over simulated graphs.
- **Truth check.** `truth(config)` calculates τ(a−a′) with exact rational decimal arithmetic and reports the final floating conversion error (about 1.11×10^−17). Shared-exogenous structural interventions and an independently expanded equation verify the same contrast, including zero-effect and equal-intervention special cases. Separately, the latent shift (U1,U2)→(U1+bt,U2−t) leaves W|a,U,X invariant while changing the target mean by δt. Thus h(W,a,X) cannot satisfy the latent bridge for the full conditional latent support; independent neighbor ε1 prevents A from perfectly revealing both latent dimensions. The diagnostic uses the specified model, not a generic dimensionality argument. Exact Gaussian population observed moments on a fixed diagnostic graph can be solved but yield a peer coefficient different from 0.3: this is not an identification proof or finite-sample performance experiment. `verify` uses n=64, seed=91073, independent graph distances, scalar reconstruction and separate loadings; it shares production primitive draws for some cross-checks, as documented. It does not certify all alternative identification frameworks.

## Benchmark comparison

- **Output and comparator.** Propose a scalar ACPE estimate and, if available, a declared 95% interval or an explicit failure/assumption warning. Compare the source-style linear DNC bridge/GMM using regressors (1,A,W,X) and instruments (1,A,Z,X), OLS adjusting for Y1,W,X, and a DiD-style network comparator. These methods share all observed inputs; their choices of working model differ. If intervals are produced, use network-HAC procedures with the source Parzen kernel and analytic bandwidth 2 versus its specified default rule. Since E.3 violates bridge existence, do not promise consistency or nominal coverage. Simulator U, counterfactuals and truth remain inaccessible to all methods; diagnostic Gaussian moments are oracle audit calculations, not an input to any comparator.
- **Scoring and replication.** The proposed study uses n=1000, 2000 attempted whole-network replicates in each of six scenarios (12,000 tables), with paired method inputs and seeds in the table above. Report signed and absolute mean bias, empirical standard deviation, RMSE, and bias/SD/RMSE divided by |0.3|; for intervals report empirical coverage at nominal 95% and mean length. Report all scenarios separately, plus an equal-weight macro summary over six settings. Never redraw a failed estimator replicate or drop failures to improve results: record attempted/successful counts, failure reasons and rates; compute point metrics on finite successful outputs with denominators explicit, report success-conditional coverage and an all-attempt coverage counting missing intervals as uncovered, and interval lengths only for valid intervals. If no outputs succeed, metrics are unavailable rather than zero. Graph draw-limit failures are separately logged. Independent complete networks, not nodes, define replicates. This large benchmark and the Table A3 reproduction remain a proposal; only local generator, truth, schema and mechanism checks were run.

## Materials and access

- **Public materials.** The linked journal article and author supplement identify scientific sources and retain their owners' terms. This contribution contains no copied article, author simulation code, Add Health records, real network, credentials or model weights. Graph/codec routines are adapted from the earlier local P5 implementation; E.3 structural equations and checks were independently implemented with AI assistance. A public license on the user's behalf is not granted by local generation. Source settings are distinguished from explicit reconstruction choices throughout.
- **Reproduction and protected materials.** The adjacent local archive `proximal-egami-2024-network-bridge-failure-v1.zip` contains collection.json, card.md, config.json, schema.csv, generator.py, truth.py, verify.py, requirements.txt, validation_summary.json, the official checks/report.json and checks/sample.json, and MANIFEST.json. Install the pinned requirements using Python≥3.11, then from the project root run the command below. The final official report checks all six scenarios at the source n=1000, seed=1729. Revisions require a new full check and a newly named archive. Full graph metadata are preserved, but downstream network-codec approval, scientific family counting and scientific acceptance remain pending. No formal hidden evaluation table bank is created. The local archive and seed recipe are available for review; no GitHub operation or external submission is performed.

```bash
python3 -m pip install -r DGP/NP9/proximal-egami-2024-network-bridge-failure-v1/requirements.txt
python3 -B DGP_学生参考包/collect.py check DGP/NP9/proximal-egami-2024-network-bridge-failure-v1 --run --n 1000 --seed 1729
```
