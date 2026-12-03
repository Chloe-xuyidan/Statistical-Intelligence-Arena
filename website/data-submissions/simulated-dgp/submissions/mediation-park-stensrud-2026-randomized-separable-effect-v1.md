# Randomized conditional separable effect with a terminal-event proxy

## Research question

- **Primary domain.** `mediation`
- **Keywords.** Conditional separable effect; Treatment components; Truncation by death; Proximal mediation
- **Question and intended use.** Candidate for evaluation. Estimate the conditional separable outcome-path effect in the randomized trial. The primary domain is mediation because the estimand isolates a pathway of the treatment; proximal identification is the framework used to recover it.
- **Behavior under test.** Checks whether observed proxy and intermediate variables recover a separable mediation-path contrast despite latent confounding and outcome truncation.

## Study design and data source

- **Motivation and references.** Park, C., Stensrud, M. J. and Tchetgen Tchetgen, E. J. (2026). Proximal causal inference for conditional separable effects. Journal of the Royal Statistical Society Series B 88(4), 1385–1406. [Publisher](https://doi.org/10.1093/jrsssb/qkag051) and [version or supplement](https://arxiv.org/html/2402.11020v6). Simulation Section 6 and Supplement A.9.1 in author manuscript v6, experimental setting with T=1. Compare the author's experimental R sampler at commit 35760c4, lines 76–135. [Experimental author code](https://github.com/qkrcks0218/PCSE/blob/35760c4b441a5fe8881b9fc5683e7fc52d6695f9/Section6_Simulation/1.Est_PMMR_Exp.R#L76-L135). Use the author's survival probability cap of 0.99. Use the arm-specific intermediate state in each hazard as specified in the manuscript. The author's R implementation instead passes the arm-1 state to the arm-0 hazard at line 101. The benchmark follows the manuscript for that assignment. Output a zero placeholder Y0 for undefined outcomes and retain event indicator D. Rename X_T to V. Use one simulated subject per row. The earlier StatArena case uses the observational setting. This experimental setting randomizes treatment, generates Z independently of A given baseline and U, and includes Z in both event hazards.
- **Population and sampling.** Independent synthetic subjects. Proposed comparison tables contain 500 individuals. W and Z are baseline proxies. V is a five-vector measured before the terminal event is assessed.

## DAG and identification

- **Variables and causal structure.** X and U cause both baseline proxies W and Z, intermediate state V, and the relevant outcomes. Treatment A is randomized and sets both components. A_D causes V and D. X, U, Z and V also cause D. A_Y, W, X, U and V enter survivor Y. D determines whether Y is recorded in Y0.
- **DAG edges.** `X -> W, U -> W, X -> Z, U -> Z, A -> A_Y, A -> A_D, A_D -> V, X -> V, U -> V, A_D -> D, X -> D, U -> D, V -> D, Z -> D, A_Y -> Y, W -> Y, X -> Y, U -> Y, V -> Y, D -> Y0, Y -> Y0`
- **Assumptions.** A is randomized independently of baseline states. Component consistency holds in the observed regime A_Y=A_D=A. Partial isolation means that changing A_Y leaves D and V unchanged. W and Z supply proxies for U, with Z also entering the terminal-event mechanism. Identification from the observed table requires the experimental-setting bridge, proxy exclusions, completeness and positivity conditions. The capped version retains the structural contrast. Bridge formulas specific to the uncapped law require separate verification.

## Variables and data-generating process

- **Variables and observed input.** One row per subject. Supply X1–X5, A, W, Z, V1–V5, D and Y0. D=1 denotes the terminal event and makes Y undefined. Y0 is zero by convention in those rows, and U is hidden.
- **Draw order and scenarios.** Draw shared baselines and U, then W, A and Z, then V, D and survivor Y. Use the randomized setting, including the proxy effect on the terminal event.

### Structural equations

- **Structural parents.** `X -> W, U -> W, X -> Z, U -> Z, A -> A_Y, A -> A_D, A_D -> V, X -> V, U -> V, A_D -> D, X -> D, U -> D, V -> D, Z -> D, A_Y -> Y, W -> Y, X -> Y, U -> Y, V -> Y, D -> Y0, Y -> Y0`

```math
\begin{aligned}
(U,X_1,\ldots,X_5)&\sim\mathcal N_6(0,I_6),\\
W\mid X,U &\sim\mathcal N\left(0.1\sum_{j=1}^5X_j+2U,1\right),\\
A &\sim\mathrm{Bernoulli}(0.5),\quad A_Y=A_D=A,\\
Z\mid X,U &\sim\mathcal N\left(0.1\sum_{j=1}^5X_j-1.5U,1\right),\\
V_j\mid A_D,X,U &\sim\mathcal N\left(0.015(2A_D-1)+0.02X_j+0.05U,1\right),\\
\ell_0 &= -0.5+0.075Z+0.01\sum_{j=1}^5(X_j+2V_j)+0.1U,\\
\ell_1 &= -0.5-0.15Z+0.01\sum_{j=1}^5(X_j-2V_j)-0.2U,\\
D\mid A_D,X,V,U,Z &\sim\mathrm{Bernoulli}\left\{1-\exp\left(\min(\log(0.99),\ell_{A_D})\right)\right\},\\
Y\mid D=0,A_Y,W,X,V,U &\sim\mathcal N\left(2+2A_Y+0.1W+0.01\sum_{j=1}^5(5X_j+2V_j)+1.5U,1\right),\\
Y0 &= \begin{cases}Y,&D=0,\\0,&D=1.\end{cases}
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $U,X,X_j,I_6,j$ | Latent baseline, five measured baselines, identity and coordinate index | Six independent standard normals. |
| $A,A_Y,A_D$ | Observed and component treatments | Binary. A is randomized with probability 0.5. Components equal the observed assignment and are separated under interventions. |
| $W,Z,V,V_j$ | Proxies and intermediate state | The Gaussian laws in the equations specify their full means and unit conditional variances. V innovations are independent across coordinates. |
| $D,\ell_0,\ell_1$ | Terminal event and log-survival scores | Event is binary. The two explicit scores above use distinct arm coefficients. Exponentiated survival probabilities above 0.99 are capped at 0.99. |
| $Y,Y0$ | Survivor outcome and encoded record | For fixed W, X, V and U among survivors, the outcome arm means are the displayed expression with intercept 2 at arm 0 and 4 at arm 1. Y0 is zero when the outcome is undefined. |

## Data-generating process and estimand

- **Estimand.** CSE. $\psi=E[Y^{1,0}-Y^{0,0}\mid D^0=0]$. Among subjects who would survive under the event component set to zero, vary the outcome component from 0 to 1. This measures the outcome pathway on the units of Y.
- **Truth check.** Subtract the conditional survivor outcome means at fixed event component, proxies and covariate history. This gives a constant difference. Verify by averaging paired differences under the corresponding survival weights.

## Benchmark comparison

- **Output and comparator.** Return a CSE estimate with optional interval. Compare with the paper's experimental proxy bridge approach and with a survivor CSE estimator treating measured proxies as ordinary covariates.
- **Scoring and replication.** Attempt 250 shared independent tables per scenario. The reviewer records one independent seed per scenario and replicate and shares the same observed table across methods. Score bias and RMSE among finite estimates and give the failure count out of all attempts. For nominal 95% intervals, report coverage with its valid-interval denominator, average length and valid interval rate. Report metrics by scenario. This comparison is proposed.

## Materials and access

- **Public materials.** [Publisher](https://doi.org/10.1093/jrsssb/qkag051) and [version or supplement](https://arxiv.org/html/2402.11020v6). Use the publisher's sharing terms.
- **Reproduction and protected materials.** The reviewer ZIP contains code, schema, settings, oracle and check records. Use the student collection tool: `python collect.py check <case-directory> --run --n 128 --seed <audit-seed>`. The private report records the smoke-test seed and the numerical reference. Keep official evaluation seeds and tables in the private review channel.
