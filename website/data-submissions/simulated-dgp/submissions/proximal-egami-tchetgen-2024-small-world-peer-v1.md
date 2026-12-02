# Peer effects and double negative controls in a small-world network

## Research question

Can a double negative control estimator recover the effect of increasing a focal node's peer exposure from 0 to 1? In observed data, exposure is the mean baseline behavior of the node's immediate neighbors. The intervention holds the network and baseline variables fixed and changes exposure in the focal node's outcome equation.

## Study design and data source

- **Motivation and references.** The design follows the low-density SW-4 simulation equations in Supplementary Appendix E of [Egami and Tchetgen Tchetgen (2024)](https://doi.org/10.1093/jrsssb/qkad132) and Section 4 of the authors' manuscript. The initial node degree is 4, the rewiring probability is 0.15, the distance decay factor is 0.8 and the peer-effect coefficient is 0.3. The Python implementation samples replacement edges uniformly from available unordered pairs. Exact agreement with igraph for a given seed is not assumed.
- **Population and sampling.** Generate one network per replicate. Use 1,000 independent replicates at each of two network sizes, 1,000 and 2,000 nodes.

## DAG and identification

- **DAG edges.** `G -> X, G -> U, G -> A, G -> Z, G -> Degree, X -> W, X -> Y1, X -> Y, U -> W, U -> Y1, U -> Y, W -> Y1, W -> Y, Y1 -> Y, Y1 -> A, W -> Z, A -> Y`
- **Assumptions.** Consistency is defined for the specified neighborhood exposure mapping, which allows interference. The paper gives a double negative control bridge for the linear model. Inference must preserve the correspondence between node records and the graph and account for dependence across nodes.

## Variables and data-generating process

The observed node table contains `Node, Degree, X1, X2, X3, Y1, Z, W, A, Y`. Match it to the undirected edge list using Node. The replicate seed is `21161128 + 10000k + r`, where k indexes network size starting at zero and r ranges from 0 to 999. For verification, generate an observed network with 128 nodes and seed 20261128. The intervention simulation uses seed 930009 and 300,000 draws.

### Structural equations

- **Structural parents.** `G -> X, G -> U, G -> A, G -> Z, G -> Degree, X -> W, X -> Y1, X -> Y, U -> W, U -> Y1, U -> Y, W -> Y1, W -> Y, Y1 -> Y, Y1 -> A, W -> Z, A -> Y`

Start with an undirected ring on n nodes. Each node is connected to its four neighbors at offsets ±1 and ±2. Visit the original edges in sorted order. Independently select each edge with probability 0.15. For each selected edge, remove it and choose a replacement uniformly from the currently unconnected unordered pairs of distinct nodes. The removed pair is eligible again. If the resulting graph has an isolated node, redraw the graph. Use separate random streams for the graph and the node variables.

Let Nᵢ(s) be the set of nodes at shortest-path distance exactly s from node i. The distance-zero set contains i itself. In the table, meanₛ(v) is the arithmetic mean of v over Nᵢ(s) for the focal node i. An empty distance group contributes zero. Sᵢ denotes the sum of the three observed covariates at i. All node-level inputs u, x and ε are independent standard normal draws, independent of the graph.

| Variable at node i | Generation rule |
| --- | --- |
| Latent common cause Uᵢ | Sum 0.8<sup>s</sup> × meanₛ(u) over distances s ≥ 0. |
| Covariate X<sub>ik</sub> | For each k = 1, 2, 3, sum 0.8<sup>s</sup> × meanₛ(x<sub>·k</sub>) over distances s ≥ 0. |
| Negative control outcome Wᵢ | Uᵢ + 0.05 Sᵢ + ε<sub>i0</sub> |
| Baseline behavior Y<sub>i1</sub> | Uᵢ + 0.05 Wᵢ − Sᵢ + ε<sub>i1</sub> |
| Negative control exposure Zᵢ | Mean of W among the immediate neighbors of i. |
| Peer exposure Aᵢ | Mean of baseline behavior Y1 among the immediate neighbors of i. |
| Follow-up outcome Yᵢ | 0.3 Aᵢ + 0.2 Y<sub>i1</sub> + 3 Uᵢ + 0.05 Wᵢ − Sᵢ + ε<sub>i2</sub> |
| Node and Degree | Node is the zero-based index i. Degree counts the immediate neighbors of i. |

The arrows Y1 → A and W → Z represent averages of neighbors' variables. Nodes with overlapping neighborhoods can have correlated outcomes even conditional on the graph.

<details>
<summary>Network equations in mathematical notation</summary>

```math
U_i=\sum_{s\ge0}0.8^s\mathrm{avg}_{j\in N_i(s)}u_j,
\qquad X_{ik}=\sum_{s\ge0}0.8^s\mathrm{avg}_{j\in N_i(s)}x_{jk},\quad k=1,2,3.
```

```math
W_i=U_i+0.05\sum_k X_{ik}+\epsilon_{i0},
\qquad Y_{i1}=U_i+0.05W_i-\sum_k X_{ik}+\epsilon_{i1}.
```

```math
Z_i=\mathrm{avg}_{j\in N_i(1)}W_j,\qquad A_i=\mathrm{avg}_{j\in N_i(1)}Y_{j1}.
```

```math
Y_i=0.3A_i+0.2Y_{i1}+3U_i+0.05W_i-\sum_k X_{ik}+\epsilon_{i2}.
```

```math
\mathit{Node}_i=i,\qquad \mathit{Degree}_i=|N_i(1)|.
```

</details>

| Symbol | Type | Definition |
| --- | --- | --- |
| G | Observed graph | Undirected network supplied as a separate edge list keyed by Node |
| Node, Degree | Observed | Node index and number of immediate neighbors |
| X1, X2, X3 | Observed | Coordinates of the baseline covariate vector X |
| Y1, Y | Observed | The focal node's baseline behavior and follow-up outcome |
| W, Z | Observed | The focal node's auxiliary outcome and its neighbors' mean auxiliary outcome |
| A | Observed | Continuous peer exposure derived from neighbors' baseline behavior |
| U | Latent | Network-dependent common cause |
| i, j, n | Notation | Node indices from 0 through n − 1, and the number of nodes |
| s, k | Notation | Shortest-path distance and covariate index |
| u, x, ε | Notation | Independent standard normal inputs for the latent field, covariate fields and node disturbances |
| r, seed | Simulation | Replicate index within a sample size and random seed |

## Data-generating process and estimand

Hold the graph and baseline state fixed. In each focal node's follow-up outcome equation, set its peer exposure first to 1 and then to 0. The estimand is the mean over all n nodes of the expected difference Yᵢ(1) − Yᵢ(0) conditional on G. The intervention acts on the exposure term itself and does not require changing neighbors' observed behaviors.

The conditional mean outcome increases by **0.3** for a one-unit increase in exposure at every node. The graph-average reference effect is therefore **0.3**. The intervention simulation uses the same sampled network for the two exposure settings and independent follow-up disturbances in the two arms.

## Benchmark comparison

Compare network-aware double negative control GMM (generalized method of moments) with ordinary proxy-adjusted regression. Use network HAC standard errors or valid whole-network replication to construct intervals. Resampling individual nodes independently would discard the dependence induced by the graph.

Use the same simulated networks for all methods. Report bias, RMSE and failure rate separately by network size and give each size equal weight in the summary. For 95% intervals, also report coverage, mean length and the number of valid intervals.

## Materials and access

- **Public materials.** [Egami and Tchetgen Tchetgen (2024)](https://doi.org/10.1093/jrsssb/qkad132) and the [open manuscript, p. 28](https://arxiv.org/pdf/2109.01933#page=28).
- **Reproducibility materials.** The review package contains the generator and verification records under `contributions/proximal-egami-tchetgen-2024-small-world-peer-v1/`.
