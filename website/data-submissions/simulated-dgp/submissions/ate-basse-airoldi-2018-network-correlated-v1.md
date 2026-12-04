# Network-correlated normal outcomes with a constant treatment shift

## Research question

- **Primary domain.** `ate`
- **Keywords.** Dependence; network correlation.
- **Question and intended use.** Estimate a constant ATE when shared pretreatment neighborhoods induce outcome correlation. Assess procedures which preserve graph-level sampling and randomization.

## Study design and data source

Basse,G.W. and Airoldi,E.M.(2018). Model-assisted design of experiments in the presence of network-correlated outcomes. Biometrika105(4):849–858, https://doi.org/10.1093/biomet/asy036 . Actual source https://arxiv.org/pdf/1507.00803 v4 18May2017, section2.1–2.2 Eq2–4 PDFp8; AppendixB.2 p33. B2 specifies ERedgeprobability.15,mu1,sigma2,gamma1,tau1 and balanced complete randomization comparator. N500 is an explicitly introduced design size, informed by adjacent C1, not claimed as B2 originalN. Final typeset equivalence has not been independently established.

## DAG and identification

- **DAG edges.** `G -> Y, X -> Y, A -> Y`

Nodes denote full graph, covariate and response tables. Assignment is randomized independently of the fixed science table, giving consistency, positivity and identification. Outcomes depend on other units' baseline covariates but never their treatments; there is no treatment interference. Independent-node inference is inappropriate because shared neighborhoods correlate responses. The graph is known before intervention.

## Variables and data-generating process

Draw one undirected ERgraph, add selfloops, draw independent baseline X values, then independent outcome errors conditional on graphandX. Construct both potential arms once and freeze. Vary independent assignment seed to choose exactly250of500treated. Methods receive graph matrix and node table node_id,X,A,Y. Internal arm arrays are evaluator-only and never learner inputs; oracle neighbor sums are not exported.

### Structural equations

- **Structural parents.** `G -> Y, X -> Y, A -> Y`

```math
\begin{aligned}
G_{ij}&=G_{ji}\sim\operatorname{Bernoulli}(0.15),\quad i<j,\quad G_{ii}=1,\\
X_j&\overset{\mathrm{iid}}{\sim}\mathcal N(1,4),\quad \epsilon_i\overset{\mathrm{iid}}{\sim}\mathcal N(0,1),\\
Y_i(0)&=\sum_{j=1}^{500}G_{ij}X_j+\epsilon_i,\quad Y_i(1)=Y_i(0)+1,\\
A&\sim\operatorname{Uniform}\{a\in\{0,1\}^{500}:\sum_i a_i=250\},\\
Y_i&=A_iY_i(1)+(1-A_i)Y_i(0).
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| i,j,N | Nodes and networksize | i,j1–500; N500 introduced size |
| G | Extended adjacency | Independent uppertriangle Bernoulli.15, mirrored, diagonal1 |
| X | Observable pretreatment node covariates | Independent Normal mean1variance4, SD2; independent ofgraph |
| epsilon | Unit error | Independent standardNormal, independent ofgraphandX |
| Y(0),Y(1),Y | Arms and observed response | Neighborhoodsum pluserror; treatedarm constantshift1 |
| A,a | Allocation vector and realization | Uniform250of500; independent offixedscience table |
| 0.15,1,4,250 | Sourceparameters and adaptation | Edgeprobability,mu/tau/gamma1,sigma²4 fromB2;250 balancedallocation forintroducedN500 |

## Data-generating process and estimand

- **Estimand.** ATE. Fixed-network finite-population mean N^-1 sum[Y_i(1)−Y_i(0)]=1, treatment1minus0; also1 under averaging over graphandscience tables.
- **Truth check.** Constant unitwise shift yields exact1 for everygraphandrealization. Independent reviewer code reconstructs neighborhood sums by literal loops and verifies graph, armshift, randomizationand frozenpopulation separately from truth.py.

## Benchmark comparison

Compare a difference-in-means estimate with a documented network-aware baseline using the same observed graphandnodes. Report bias/RMSE and attemptedruns/failures. Forintervals specify95% nominalcoverage andlength, respecting whether graphandpotential outcomes are fixed or regenerated. No fullCIbenchmark or originalrestrictedoptimaldesign replication is claimed.

## Materials and access

New Python/NumPy implementation only. Run python verify.py and python independent_verify.py from mechanismdirectory. population(500,1729) creates evaluator-only arms; assign(population,2718) returns observed graphandnodes; separate seeds preserve repeatedrandomization ofone science table. Independent implementation checks passed, humanacceptance pending. No originalsourcePDF redistributed. Sourceversion, introducedN and no-treatmentinterference limitation remain documented in SOURCE_REVIEW.md and INDEPENDENT_REVIEW.md.
