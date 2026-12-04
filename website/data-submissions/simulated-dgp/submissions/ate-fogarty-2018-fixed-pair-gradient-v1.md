# Fixed-covariate paired experiment with a treatment-effect gradient

- **Primary domain.** ATE
- **Keywords.** Effect heterogeneity; paired randomization; fixed design

## Research question

Can methods recover the average treatment effect across a fixed covariate grid under matched-pair randomization and a linear effect gradient? This source-grounded teaching candidate tests correct handling of within-pair allocation dependence.

## Study design and data source

Fogarty (2018), On mitigating the analytical limitations of finely stratified experiments, JRSS-B80(5):1035–1056, DOI https://doi.org/10.1111/rssb.12290. Reconstruction follows author preprint https://arxiv.org/pdf/1706.06469 v1, §7.3 PDFp17, with allocation law §2. There are80 fixed individuals, forty perfectly covariate-matched pairs. The source compares pairs and quartets; only pairs and directly observed x are registered here. Interface n counts individual rows and must80. Covariates remain fixed between calls; disturbances and assignments redraw. NumPy draws are distributional reproduction, not R-bitwise replay.

## DAG and identification

- **DAG edges.** `X -> Y, A -> Y`

X is a fixed covariate, A treatment, Y outcome. Pair membership is supplied as design information. Assignment independently randomizes one member per pair, ensuring positivity and exchangeability by design. Assume consistency and no interference. The two assignment indicators within a pair are complementary; individuals cannot be treated as independent draws.

## Variables and data-generating process

Methods receive80 rows containing pair_id, X, A, Y. Potential outcomes and disturbances are excluded. Set fixed covariates first, draw iid outcome disturbances, then independent fair pair allocation coins. Share each unit's disturbance between its two potential outcomes.

### Structural equations

- **Structural parents.** `X -> Y, A -> Y`

```math
\begin{aligned}
X_{2k-1}=X_{2k}&=k/4,\quad k=1,\ldots,40,\\
\epsilon_j&\overset{\mathrm{iid}}\sim\mathcal N(0,100),\quad j=1,\ldots,80,\\
Y_j(0)&=20X_j+\epsilon_j,\qquad Y_j(1)=100+30X_j+\epsilon_j,\\
A_{2k-1}&\sim\operatorname{Bernoulli}(0.5),\qquad A_{2k}=1-A_{2k-1},\\
Y_j&=A_jY_j(1)+(1-A_j)Y_j(0).
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| k, j | Pair and individual indices | k=1..40; j=1..80; each pair comprises2k−1 and2k. |
| X | Fixed observed covariate | k/4 repeated twice, from.25 to10. |
| epsilon | Unit disturbance | Mean0, variance100; independent across units and of allocation; shared across potential arms. |
| Y(0), Y(1) | Potential outcomes | Explicit means20X and100+30X; coefficients fixed in source§7.3. |
| A | Binary treatment | Fair independent coin across40 pairs, exactly one treated within each. |
| Y | Observed outcome | Potential outcome selected by A. |
| pair_id | Observed design label | Consecutive integers1..40, each appearing twice. |

## Data-generating process and estimand

Target the average across the80 fixed covariate units: mean{Y(1)−Y(0)}=100+10mean(X)=151.25. Shared disturbances cancel, so realized finite-population and conditional mean effects coincide. This is not a Gaussian superpopulation target. truth.py computes the grid mean; verify.py separately enumerates80 counterfactual contrasts without importing truth.py. No approximation error applies.

## Benchmark comparison

Return a point estimate and optionally nominal95% CI. Compare a paired difference estimator with regression adjustment using identical rows and pair labels. On independent replicated assignments/disturbances, report bias, RMSE, interval coverage/length and every failure. A proposed1000 attempted replicates would be an evaluation plan; this contribution has run contract checks only and claims no completed CI benchmark.

## Materials and access

Original paper and author preprint are linked above. Newly authored generator.py, truth.py, verify.py, config.json and schema.csv are provided separately for review. Run python verify.py in that directory for a bounded check using NumPy. No source PDF or original code redistributed; source reuse license not established. Source fidelity requires independent reviewer signoff. Pair/quartet variants and transformed covariate variants are not counted as extra mechanisms.
