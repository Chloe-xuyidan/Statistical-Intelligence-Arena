# Peer effects and double negative controls in a small-world network

## Research question

- **Primary domain.** `proximal`
- **Keywords.** Peer exposure; Network interference; Small-world network; Double negative controls
- **Question and intended use.** Can double negative controls recover the follow-up effect of increasing a focal node’s peer exposure from 0 to 1 when neighbors share baseline characteristics? This is a candidate for benchmark evaluation.
- **Behavior under test.** Assess recovery of the node-average exposure effect and interval coverage under dependence between connected nodes. Inference must account for the graph because node outcomes within a network are correlated.

## Study design and data source

- **Motivation and references.** The design follows the low-density SW-4 simulation equations in Supplementary Appendix E of [Egami and Tchetgen Tchetgen (2024)](https://doi.org/10.1093/jrsssb/qkad132) and Section 4 of the authors' manuscript. The graph and node-level equations below give the published SW-4 parameters. The Python implementation samples replacement edges uniformly from available unordered pairs. Exact agreement with igraph for a given seed is not assumed.
- **Population and sampling.** Generate one network per replicate. Use 1,000 independent replicates at each of two network sizes, 1,000 and 2,000 nodes.

## DAG and identification

- **Variables and causal structure.** G is the observed undirected graph. Node identifies a vertex and Degree counts its neighbors. X1 through X3 are baseline covariates. X_latent is a hidden node field. W is an auxiliary outcome, Y1 is baseline behavior, Z is the neighbors’ mean W, A is their mean Y1, and Y is the follow-up outcome. The fields, exposures and outcomes are continuous.
- **DAG edges.** `G -> X, G -> X_latent, G -> A, G -> Z, G -> Degree, X -> W, X -> Y1, X -> Y, X_latent -> W, X_latent -> Y1, X_latent -> Y, W -> Y1, W -> Y, Y1 -> Y, Y1 -> A, W -> Z, A -> Y`
- **Assumptions.** Consistency is defined for the specified neighborhood exposure mapping, which allows interference. The paper gives a double negative control bridge for the linear model. Inference must preserve the correspondence between node records and the graph and account for dependence across nodes.

## Variables and data-generating process

- **Variables and observed input.** One row per node. Supply the undirected edge list as a second input, with endpoints keyed to `Node`. The estimator receives `Node`, `Degree`, `X1`, `X2`, `X3`, `Y1`, `Z`, `W`, `A`, `Y`. Node IDs run from 0 to n − 1 and Degree from 1 to n − 1. The hidden node field, covariates, proxy measurements, baseline behavior, exposure and follow-up outcome take real values. Continuous measurements use simulation units.
- **Draw order and scenarios.** Start with a ring with edges at offsets ±1 and ±2. Visit each original edge in sorted order, independently selecting it with probability 0.15. Remove each selected edge and draw uniformly from currently unconnected unordered pairs of distinct nodes, including the just-removed pair. Redraw the graph if any node is isolated. Use a separate stream for the node innovations. Construct distance-weighted fields, W and Y1, then neighbor averages Z and A, then Y. Draw a new graph for every replicate. Use 1,000 independent replicates at each of `n` = 1,000 and 2,000. Keep the generating law fixed across replicates.

### Structural equations

- **Structural parents.** `G -> X, G -> X_latent, G -> A, G -> Z, G -> Degree, X -> W, X -> Y1, X -> Y, X_latent -> W, X_latent -> Y1, X_latent -> Y, W -> Y1, W -> Y, Y1 -> Y, Y1 -> A, W -> Z, A -> Y`

```math
N_i(s)=\{j:d_G(i,j)=s\}
```

```math
\mathrm{avg}_{j\in N_i(s)}v_j=\frac{\sum_{j\in N_i(s)} v_j}{\max(1,\lvert N_i(s)\rvert)}
```

```math
\epsilon_{Lj},\epsilon_{Xjk},\epsilon_{i0},\epsilon_{i1},\epsilon_{i2}\overset{\mathrm{iid}}{\sim} N(0,1)
```

```math
X_{\mathrm{latent},i}=\sum_{s\ge0}.8^s\mathrm{avg}_{j\in N_i(s)}\epsilon_{Lj}
```

```math
X_{ik}=\sum_{s\ge0}.8^s\mathrm{avg}_{j\in N_i(s)}\epsilon_{Xjk}
```

```math
W_i=X_{\mathrm{latent},i}+.05\sum_{k=1}^3 X_{ik}+\epsilon_{i0}
```

```math
Y_{i1}=X_{\mathrm{latent},i}+.05W_i-\sum_{k=1}^3 X_{ik}+\epsilon_{i1}
```

```math
Z_i=\mathrm{avg}_{j\in N_i(1)}W_j
```

```math
A_i=\mathrm{avg}_{j\in N_i(1)}Y_{j1}
```

```math
Y_i=.3A_i+.2Y_{i1}+3X_{\mathrm{latent},i}+.05W_i-\sum_{k=1}^3 X_{ik}+\epsilon_{i2}
```

```math
\mathrm{Node}_i=i
```

```math
\mathrm{Degree}_i=\lvert N_i(1)\rvert
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`G`$ | Observed graph | Undirected four-neighbor ring with replacement-edge probability 0.15 and positive final degree, generated as specified under draw order. |
| $`i,j,s,k`$ | Indices | Vertices $`i,j=0,\ldots,n-1`$, shortest-path distance $`s=0,1,\ldots`$, and covariate coordinate $`k=1,2,3`$. |
| $`N_i(s)`$ | Distance shell | $`N_i(s)=\{j:d_G(i,j)=s\}`$. The graph distance $`d_G`$ counts edges on a shortest path. Unreachable nodes belong to no finite shell. |
| $`\mathrm{avg}_{j\in N_i(s)}v_j`$ | Shell mean | $`\mathrm{avg}_{j\in N_i(s)}v_j=\frac{\sum_{j\in N_i(s)} v_j}{\max(1,\lvert N_i(s)\rvert)}`$. For any node field $`v`$, an empty shell contributes zero. The distance-zero mean is $`v_i`$. |
| $`\epsilon_{Lj},\epsilon_{Xjk},\epsilon_{i0},\epsilon_{i1},\epsilon_{i2}`$ | Independent Gaussian innovations | $`\epsilon_{Lj},\epsilon_{Xjk},\epsilon_{i0},\epsilon_{i1},\epsilon_{i2}\overset{\mathrm{iid}}{\sim} N(0,1)`$. Each component has the stated variance and is independent of the other exogenous draws. |
| $`X_{\mathrm{latent},i}`$ | Hidden field | $`X_{\mathrm{latent},i}=\sum_{s\ge0}.8^s\mathrm{avg}_{j\in N_i(s)}\epsilon_{Lj}`$. |
| $`X_{ik}`$ | Observed field | $`X_{ik}=\sum_{s\ge0}.8^s\mathrm{avg}_{j\in N_i(s)}\epsilon_{Xjk}`$. |
| $`W_i`$ | Auxiliary outcome | $`W_i=X_{\mathrm{latent},i}+.05\sum_{k=1}^3 X_{ik}+\epsilon_{i0}`$. |
| $`Y_{i1}`$ | Baseline behavior | $`Y_{i1}=X_{\mathrm{latent},i}+.05W_i-\sum_{k=1}^3 X_{ik}+\epsilon_{i1}`$. |
| $`Z_i`$ | Exposure proxy | $`Z_i=\mathrm{avg}_{j\in N_i(1)}W_j`$. |
| $`A_i`$ | Peer exposure | $`A_i=\mathrm{avg}_{j\in N_i(1)}Y_{j1}`$. |
| $`Y_i`$ | Follow-up outcome | $`Y_i=.3A_i+.2Y_{i1}+3X_{\mathrm{latent},i}+.05W_i-\sum_{k=1}^3 X_{ik}+\epsilon_{i2}`$. |
| $`\mathrm{Node}_i`$ | Node ID | $`\mathrm{Node}_i=i`$. |
| $`\mathrm{Degree}_i`$ | Number of immediate neighbors | $`\mathrm{Degree}_i=\lvert N_i(1)\rvert`$. |
| $`a`$ | Intervention value | Use 0 or 1 on the treatment or exposure scale. |
| $`n`$ | Scenario size | 1,000 independent replicates at each of `n` = 1,000 and 2,000. Count nodes per graph. |
| Fixed parameters | Calibration | Low-density SW-4 setting in Egami and Tchetgen Tchetgen, Supplementary Appendix E. All scenarios use the displayed parameters. |

## Data-generating process and estimand

- **Estimand.** Graph-conditional average peer exposure effect. For a sampled graph G with n nodes, the target is $`\frac{1}{n}\sum_{i=0}^{n-1}\mathbb{E}[Y_i(1)-Y_i(0)\mid G]`$, with the sum over all n nodes. Yᵢ(a) is the focal node’s follow-up outcome when its exposure input is set to a. Compare 1 with 0 on the outcome scale, holding the graph and baseline state fixed across interventions.
- **Truth check.** Take the difference of the focal node’s conditional outcome means at the two exposure values, then average over nodes. For a simulation check, evaluate both settings on the same sampled network and baseline state with independent follow-up disturbances in the two arms.

## Benchmark comparison

- **Output and comparator.** Compare network-aware double negative control GMM (generalized method of moments) with ordinary proxy-adjusted regression. Use network HAC standard errors or valid whole-network replication to construct intervals. Resampling individual nodes independently would discard the dependence induced by the graph. Each method receives the same observed inputs and returns one scalar point estimate per replicate, optionally with lower and upper endpoints of a 95% confidence interval.
- **Scoring and replication.** Use 1,000 independent replicates at each of `n` = 1,000 and 2,000. Compute bias and root mean squared error against the intervention reference across finite point estimates separately at each size, weighting the two size-specific scores equally in the summary. Count errors, missing estimates and nonfinite estimates as failures out of all attempted replicates. For methods reporting intervals, report coverage and mean length among valid intervals and count missing, nonfinite or reversed intervals separately.

## Materials and access

- **Public materials.** [Egami and Tchetgen Tchetgen (2024)](https://doi.org/10.1093/jrsssb/qkad132) and the [open manuscript, p. 28](https://arxiv.org/pdf/2109.01933#page=28). Publications and linked code retain their respective sharing terms.
- **Reproduction and protected materials.** In the private review package, open `contributions/proximal-egami-tchetgen-2024-small-world-peer-v1/`, install the dependencies with `python -m pip install -r requirements.txt`, then run `python verify.py`. It regenerates the 128-row verification table, checks its columns, finiteness and seed reproducibility, and compares simulated interventions with the analytic reference. Each row is a node in the verification network. Keep the full generator, configurations, evaluation seeds, held-out tables and reference results in private review.
