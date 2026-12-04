# Peer-mediated spillover in cluster-randomized trials

- **Domain.** Causal Mediation Analysis
- **Keywords.** Partial interference, cluster randomization, multiple mediators, spillover mediation, cluster-level aggregation

## Research question

- **Question.** How much of the treatment effect on one member is transmitted through the first mediator of other members of that cluster?
- **Statistical behavior.** Changing peers’ first mediators changes the outcome through the cluster mean, even with the focal member’s first mediator held fixed. This tests estimators that account for partial interference and weight randomized clusters equally.

## Study design and data source

- **Motivation and references.** Ohnishi, Y. and Li, F. (2026). A Bayesian Nonparametric Approach to Mediation and Spillover Effects with Multiple Mediators in Cluster-Randomized Trials. Journal of the American Statistical Association 121(553), 716–728. [Publisher](https://doi.org/10.1080/01621459.2025.2544366) and [author manuscript, Appendix F](https://arxiv.org/html/2411.03489v2#A6). Use Appendix F.1–F.3.3 Scenario 1 from the authors’ April 2025 version. Retain the stated cluster-size law, mediator means and covariance, and linear Gaussian outcome. Factor the Gaussian covariance into shared and member-specific innovations. Store a complete cluster in one wide row, with the cluster size identifying occupied slots. Register a single target and obtain its reference analytically.
- **Sampling and scale.** Generate 100 independent randomized clusters per comparison table. Retain variable group sizes and both mediator values for all members. There is one row per cluster, with up to 60 member slots. The cluster, rather than the person, is the randomization and sampling unit.

## DAG and identification

- **DAG edges.** `N -> V, V -> X, N -> M, V -> M, X -> M, A -> M, U -> M, N -> Q, M -> Q, N -> Y, V -> Y, X -> Y, A -> Y, M -> Y, Q -> Y, B -> Y`
- **Assumptions.** Independent clusters, partial interference within clusters, randomized assignment with probability 0.5 and consistency. Outcome disturbances are independent of mediator innovations conditional on the observed baselines and size. The additive outcome satisfies the source’s effect homogeneity condition. Given those baselines and size, Gaussian mediator innovations in different treatment arms for different members have zero covariance and are independent, as required by the source’s cross-world peer assumption. The arrows represent variable blocks, and the cluster mean combines mediator values from the whole group.

## Variables and data-generating process

- **Variables and observed input.** Release `N`, `V`, `A` and 60 sets of `X1`, `X2`, `M1`, `M2` and `Y` member columns, for 303 numeric fields. Columns use a two-digit member suffix, such as `M1_01`. Slots after `N` contain padding zero and must be masked using `N`. No actual member is dropped. Cluster means are computed from occupied slots. Random effects and potential mediators stay internal.
- **Draw order and scenarios.** For each cluster, draw its size and baseline, treatment, member baselines, and shared and independent Gaussian innovations. Form both potential mediator vectors, select the observed arm, compute group means and draw the observed outcome. Use only the baseline linear Gaussian Scenario 1.

### Structural equations

- **Structural parents.** `N -> V, V -> X, N -> M, V -> M, X -> M, A -> M, U -> M, N -> Q, M -> Q, N -> Y, V -> Y, X -> Y, A -> Y, M -> Y, Q -> Y, B -> Y`

```math
\begin{aligned}
P(N_i=n)&=1/41,\quad n\in\{20,\ldots,60\},\quad A_i\sim\mathrm{Bernoulli}(0.5),\\
V_i\mid N_i&\sim\mathcal N(3N_i/50,1),\\
X_{1ij}\mid V_i&\sim\mathcal N(-V_i,4),\qquad X_{2ij}\sim\mathcal N(0,1),\\
\mu_{ij}(a)&=1.5\{ -2+2a+(0.5+0.5a)N_i/50
                             +0.5(X_{1ij}-X_{2ij}+V_i)\},\\
R&=\begin{pmatrix}
1&0.08&0.05&0.05\\
0.08&1&0.05&0.05\\
0.05&0.05&1&0.08\\
0.05&0.05&0.08&1
\end{pmatrix},\qquad C=0.1I_4,\\
U_i&\sim\mathcal N_4(0,C),\qquad
\epsilon_{ij}\sim\mathcal N_4(0,R-C),\\
\boldsymbol M_{ij}&=
\big(M_{1ij}(1),M_{1ij}(0),M_{2ij}(1),M_{2ij}(0)\big)^{\mathsf T}\\
&=\big(\mu_{ij}(1),\mu_{ij}(0),-\mu_{ij}(1),-\mu_{ij}(0)\big)^{\mathsf T}
+U_i+\epsilon_{ij},\\
M_{kij}&=M_{kij}(A_i),\quad
Q_{ki}=N_i^{-1}\sum_{j=1}^{N_i} M_{kij},\quad k=1,2,\\
B_i&\sim\mathcal N(0,1),\qquad \eta_{ij}\sim\mathcal N(0,1),\\
Y_{ij}&=1+A_i+(0.5+0.5A_i)N_i/50+0.5(Q_{1i}-Q_{2i})\\
&\quad +M_{1ij}-M_{2ij}+0.5(X_{1ij}-X_{2ij}+V_i)+B_i+\eta_{ij}.
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $i,j,k,n$ | Cluster, member, mediator and cluster-size value | Members range from $1$ to $N_i$, mediators from $1$ to $2$, and $n$ from $20$ to $60$. |
| $N_i,V_i,A_i,a$ | Cluster size, observed baseline, assignment and fixed arm | Discrete uniform size, Gaussian baseline as displayed and independent randomized binary assignment. The fixed arm is 0 or 1. |
| $X_{1ij},X_{2ij}$ | Two observed member baselines | Draw independently conditional on $V_i$ from the displayed Gaussian laws. |
| $R,C,I_4$ | Same-member covariance, distinct-member covariance and identity | The mediator variance is 1. $C=0.1I_4$ uses the four-dimensional identity. The within-member residual covariance is $R-C$. |
| $U_i,\epsilon_{ij}$ | Shared and member-specific mediator disturbances | Independent Gaussian vectors with covariances $C$ and $R-C$. The shared draw is reused for every member in the cluster. |
| $\boldsymbol M_{ij},M_{kij}(a),M_{kij},\mu_{ij}(a),Q_{ki}$ | Potential mediator vector, arm value, observed mediator, arm mean and cluster mean | At arm 0, the first mediator mean is $1.5\{-2+N_i/100+0.5(X_{1ij}-X_{2ij}+V_i)\}$. At arm 1, it is $1.5\{N_i/50+0.5(X_{1ij}-X_{2ij}+V_i)\}$. The second mediator has the negative mean at each arm. |
| $B_i,\eta_{ij},Y_{ij}$ | Cluster outcome intercept, individual outcome error and observed outcome | Independent unit-variance Gaussian innovations. At fixed member mediators, cluster means and baselines, the conditional mean over both innovations is the displayed expression without $B_i+\eta_{ij}$. Its arm 0 intercept and size terms are $1+N_i/100$, and its arm 1 terms are $2+N_i/50$. |

## Data-generating process and estimand

- **Estimand.** The target is the cluster-average exit spillover mediation effect through the first mediator, $\mathrm{ESME}_{\mathrm C}^{(1)}$ in Section 2.2. For each focal member, compare the treated outcome with all first mediators under arm 1 to the treated outcome with only the peers' first mediators under arm 0. Keep the focal first mediator and all second mediators under arm 1. Average within each cluster, then give each cluster equal weight. The effect is treated peers minus control peers in outcome units.
- **Truth check.** Because the conditional mean difference of each peer's first mediator is $1.5(2+N_i/100)$ and only the first mediator's cluster mean changes, the conditional outcome contrast is $0.5(1-1/N_i)\,1.5(2+N_i/100)$. The oracle averages this expression over the 41 equally likely cluster sizes. Independently check it by substituting the treated and mixed peer vectors into the complete linear outcome equation with paired antithetic draws. The contrast is zero if the first cluster-mean coefficient is zero or the cluster has no peers.

## Benchmark comparison

- **Methods and outputs.** Compare a peer-aware linear g-computation estimator using the two cluster mediator means and member covariates with a peer-blind outcome regression using member mediators only. For the latter, switching peers at fixed own mediators leaves the fitted outcome unchanged. Both report a point estimate for the same target. The peer-aware model includes the treatment-by-size term and uses a cluster bootstrap for nominal 95% intervals.
- **Scoring and replication.** Propose 100 independent tables with 100 clusters per table, shared by the methods. Report bias and RMSE among finite estimates, attempted-table failure counts, and cluster-bootstrap interval coverage and length among valid intervals. A method cannot count the padded slots as people or resample people as independent units.

## Materials and access

- **Public materials.** [Journal article](https://doi.org/10.1080/01621459.2025.2544366) and [authors’ Appendix F](https://arxiv.org/html/2411.03489v2#A6) are read through their hosts. No paper or author code is redistributed.
- **Reproduction and protected materials.** The private review ZIP includes the independently written Python generator, fixed configuration, full column schema, truth code and run evidence. Keep evaluation seeds and scenario reference files in the review channel.
