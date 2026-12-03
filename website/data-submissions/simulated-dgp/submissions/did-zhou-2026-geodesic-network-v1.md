# Geodesic DiD with a 10-Node Network Outcome

## Research question

- **Primary domain.** `did`
- **Keywords.** Network outcome; weighted stochastic block model; graph Laplacian; geodesic ATT
- **Question and intended use.** This source-grounded simulation candidate studies a two-period DiD estimand when each unit's outcome is an undirected weighted network. It follows the network simulation in Zhou, Kurisu, Otsu, and Müller (2026), with two communities and a ten-node graph.
- **Behavior under test.** The design tests whether an estimator can recover a treatment-induced displacement of a network-valued population mean while respecting the graph's block structure and the DiD comparison of group-specific pre/post changes. It compares geodesic DiD for Laplacian outcomes with a conventional edgewise DiD summary.

## Study design and data source

- **Motivation and references.** The source is Section 5.4 of [Zhou et al., “Geodesic difference-in-differences”](https://doi.org/10.1093/biomet/asag054), *Biometrika*, asag054, published online 11 September 2026. The selected manuscript is [arXiv:2501.17436v2](https://arxiv.org/abs/2501.17436v2), revised 30 August 2026, PDF page 22. The authors' public [replication repository](https://github.com/yidongzhou/geodesic-did) provides `simulations/net.R`. The source supplies m1=m2=5, theta=(0.5,0.2,0.5), pd=0.25, alpha1=alpha2=alpha3=beta=1, and Uniform[-1,1] present-edge noise. This proposal retains that network mechanism and uses an independent Python implementation. Its one scalar target is an explicit summary of the source's geodesic-valued GATT because the student collection interface records scalar truth.
- **Population and sampling.** The unit is an individual observed once before and once after treatment timing. D is fixed across periods; individuals are iid, with treated probability 0.25. Each period contains a separately generated weighted graph on ten nodes. Conditional on D and time, edge indicators and edge noise are independent across the 45 unordered node pairs, and the two periods are independently drawn. The paper's network simulation uses sample sizes 50, 200, and 1,000, with 500 repetitions per size.

## DAG and identification

- **Variables and causal structure.** D is the fixed treated-group indicator, T is the pre/post period, and Y0 and Y1 are the observed graph-Laplacian outcomes. For each unordered pair, B is the edge-presence draw and epsilon is its edge-weight disturbance. D indexes the source's group-conditional edge law, including a group-level baseline offset; that offset is not the post-treatment effect. The target treatment increment is the D-by-post coefficient beta.
- **DAG edges.** `D -> Y0, D -> Y1, T -> Y0, T -> Y1, B -> Y0, B -> Y1`
- **Assumptions.** The treated group begins treatment between periods and the control group remains untreated. The untreated population Fréchet-mean trend is parallel across groups, since the alpha2 time increment is shared. Consistency assigns the observed network to its group/time cell; units do not interfere. Treated and control probabilities are both positive. The outcome space is the convex linear space of graph Laplacians equipped with the Frobenius metric, so the geodesic between cell means is a straight interpolation.

The graph abbreviates the full collection of period-specific edge-presence indicators by B; it does not reuse one Bernoulli draw across periods. Independent edge-weight disturbances remain in the structural equations. T denotes the fixed pre/post index.

```mermaid
flowchart LR
    D["D (treatment group)"] --> Y0["Y0 (pre-period network outcome)"]
    D --> Y1["Y1 (post-period network outcome)"]
    T["T (period index)"] --> Y0
    T --> Y1
    B["B (period-specific edge indicators)"] --> Y0
    B --> Y1
```

## Variables and data-generating process

- **Variables and observed input.** One row is one individual. The observed columns are D, 45 pre-period edge weights, and 45 post-period edge weights. These edge weights reconstruct a symmetric adjacency matrix and then its graph Laplacian. D is binary; edge weights are finite nonnegative real values. Methods do not receive the block labels as columns, the edge indicators/noise as separate oracle columns, counterfactual graphs, population cell means, or the target.
- **Draw order and scenarios.** Fix ten node labels with nodes 1–5 in block 1 and 6–10 in block 2. Draw D~Bernoulli(0.25). For each t=0,1 and each j<k, draw B_it,jk~Bernoulli(theta_zjzk) and epsilon_it,jk~Uniform[-1,1] independently conditional on D. Then set W_it,jk=B_it,jk*(alpha1+alpha2*t+alpha3*D_i+beta*D_i*t+epsilon_it,jk), and construct the period Laplacian. Use alpha1=alpha2=alpha3=beta=1, theta11=theta22=0.5, theta12=theta21=0.2. This proposal contains the source network setting only; the sample-size grid and replicate count govern the proposed benchmark comparison.

### Structural equations

- **Structural parents.** `D -> Y0, D -> Y1, T -> Y0, T -> Y1, B -> Y0, B -> Y1`

Let z_j=1 for j=1,...,5 and z_j=2 for j=6,...,10. Let P_jk=theta_zjzk for j!=k and P_jj=0, with theta11=theta22=0.5 and theta12=theta21=0.2.

```math
D_i\sim\mathrm{Bernoulli}(0.25),\qquad B_{it,jk}\sim\mathrm{Bernoulli}(\theta_{z_j,z_k}),\qquad \epsilon_{it,jk}\sim\mathrm{Uniform}[-1,1],\quad j<k,\ t\in\{0,1\}.
```

```math
W_{it,jk}=B_{it,jk}\{1+t+D_i+D_it+\epsilon_{it,jk}\},\qquad (Y_{it})_{jk}=-W_{it,jk}\ (j\ne k),\qquad (Y_{it})_{jj}=\sum_{k\ne j}W_{it,jk}.
```

Conditional on D_i, all edge-presence indicators and disturbances are independent over unordered pairs and periods. The graph is undirected, so W_ijkt=W_it,kj and Y_it is symmetric. Define L(P)=diag(P1)-P. The equation table covers all variables and constants.

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| i, t | Individual and period | i=1,...,n; t=0 pre, t=1 post. |
| D_i | Fixed group indicator | Bernoulli(0.25), unchanged between periods. |
| z_j | Node block | 1 for nodes 1–5; 2 for nodes 6–10. |
| theta_ab | Block-specific edge probability | 0.5 within either block; 0.2 between blocks. |
| B_it,jk | Edge presence | Bernoulli(theta_zjzk), independently drawn for each unordered edge and period. |
| epsilon_it,jk | Edge noise | Uniform[-1,1], independent across edges and periods. |
| W_it,jk | Edge weight | B*(alpha1+alpha2*t+alpha3*D+beta*D*t+epsilon). |
| Y_it | Observed network outcome | Symmetric graph Laplacian: off-diagonal -W, diagonal row sum of edge weights. |
| alpha1, alpha2, alpha3, beta | Source coefficients | All equal 1; beta is the treatment-by-post increment. |
| L(P) | Block-probability Laplacian | diag(P*1)-P; P has block-specific probabilities off diagonal and zero diagonal. |

## Data-generating process and estimand

- **Estimand.** Frobenius length of the network geodesic GATT path. The source GATT connects the untreated counterfactual post mean for treated units, `nu_prime_11=nu_10+(nu_01-nu_00)`, to the observed treated post mean `nu_11`. The local scalar target is `||nu_11-nu_prime_11||_F`.
- **Truth check.** The source equations give `nu_00=alpha1*L(P)`, `nu_01=(alpha1+alpha2)*L(P)`, `nu_10=(alpha1+alpha3)*L(P)`, and `nu_11=(alpha1+alpha2+alpha3+beta)*L(P)`. Thus `nu_prime_11=(alpha1+alpha2+alpha3)*L(P)` and the displacement is `beta*L(P)`. Each node has degree `4*0.5+5*0.2=3`; the Frobenius norm squared is `10*3^2+2*(20*0.5^2+25*0.2^2)=102`, so the registered truth is `sqrt(102)=10.099504938362077`. The Python truth routine constructs the Laplacian; the verification routine independently uses the block edge and degree counts.

## Benchmark comparison

- **Output and comparator.** Methods return the scalar Frobenius length of the estimated GATT path using the same observed D and edge columns. Compare the authors' geodesic DiD estimator for network Laplacians with an edgewise Euclidean DiD baseline, applying the same Frobenius summary. The block probability labels and target are not method inputs.
- **Scoring and replication.** Use the source sample sizes 50, 200, and 1,000, with 500 attempted replicate tables per size and the same generated tables for each method. Report bias and RMSE for path length; if interval methods are evaluated, report 95% coverage and mean interval length. Report all failed or missing fits by method and sample size. These full comparisons are proposed and have not been run in this DGP contribution.

## Materials and access

- **Public materials.** The [journal record](https://doi.org/10.1093/biomet/asag054), [arXiv version 2](https://arxiv.org/abs/2501.17436v2), and [author replication repository](https://github.com/yidongzhou/geodesic-did) identify the source and reproduce its network simulation. The paper is under the Oxford Standard Journals Publication Model; its PDF is not redistributed. The public code repository is MIT-licensed; this contribution's Python generator and checks are independently written.
- **Reproduction and protected materials.** From the student-package root, run `python3 collect.py check ../DGP/D5/did-zhou-2026-geodesic-network-v1 --run --n 128 --seed 1729`. The package contains the generator, scalar truth, independent checks, parameter configuration, and observed-column schema. This CPU smoke check is not the source's 500-replicate estimator experiment or a scientific acceptance decision.
