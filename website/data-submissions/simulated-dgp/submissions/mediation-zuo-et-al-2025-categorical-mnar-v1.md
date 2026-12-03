# Three-category mediator with nonignorable mediator and outcome response

## Research question

- **Primary domain.** `mediation`
- **Keywords.** Three-category mediator; Binary outcome; Shared MNAR mechanism
- **Question and intended use.** Candidate for evaluation. Estimate a natural indirect risk difference through a nominal mediator when both response indicators depend on its hidden level.
- **Behavior under test.** Uses opposing outcome effects for the two nonzero mediator categories, under missingness depending on the complete mediator rather than the two recorded response statuses driving each other.

## Study design and data source

- **Motivation and references.** Zuo, S., Ghosh, D., Ding, P. and Yang, F. (2025). Mediation analysis with the mediator and outcome missing not at random. Journal of the American Statistical Association 120(550), 794–804. [Publisher](https://doi.org/10.1080/01621459.2024.2359132) and [version or supplement](https://arxiv.org/html/2212.05577#A5). Author supplement Section S5, Table S1, setting E.IV with categorical M and binary Y, applying the published article's Assumption 4. The public earlier setting C.III uses continuous M and Y and a different response graph. Relabel treatment T as A. Use zero placeholders with response flags to keep a numeric table. Keep the source coefficients and the source E.IV response graph. The A.II case uses a binary mediator and a response-flag arrow. In this E.IV setting the mediator has three levels and both flags depend directly on the true mediator.
- **Population and sampling.** Independent individuals. Proposed sample size is 1000 per table, as in the source.

## DAG and identification

- **Variables and causal structure.** A and X cause M and Y. M affects Y and both response indicators. Both missingness models also depend on A and X. M0 and Y0 are the recorded mask products.
- **DAG edges.** `X -> M, A -> M, X -> Y, A -> Y, M -> Y, X -> R_M, A -> R_M, M -> R_M, M -> R_Y, A -> R_Y, X -> R_Y, R_M -> M0, M -> M0, R_Y -> Y0, Y -> Y0`
- **Assumptions.** A is randomized with pointwise positivity and the usual consistency. Independent structural innovations implement the stated complete-data law. Conditionally on M, A and X, the two response variables are independent of each other and of the outcome. Both depend on the full M and can hide its level. Recovery from the released table uses the observed-data identification or model restrictions in the source's Assumption 4.

## Variables and data-generating process

- **Variables and observed input.** One row per individual. Expose X, A, R_M, R_Y, M0 and Y0. M0 is an integer in 0, 1, 2. Y0 is binary. The complete individual M and Y are internal.
- **Draw order and scenarios.** Generate X, A, categorical M and binary Y, then draw the two flags independently conditional on A, X and M. Use the single E.IV source scenario.

### Structural equations

- **Structural parents.** `X -> M, A -> M, X -> Y, A -> Y, M -> Y, X -> R_M, A -> R_M, M -> R_M, M -> R_Y, A -> R_Y, X -> R_Y, R_M -> M0, M -> M0, R_Y -> Y0, Y -> Y0`

```math
\begin{aligned}
X &\sim \mathcal N(0,1),\quad A\sim\mathrm{Bernoulli}(0.5),\\
M\mid A,X &\sim\mathrm{Categorical}\left(\frac{1}{1+2e^{A+X}},
 \frac{e^{A+X}}{1+2e^{A+X}},\frac{e^{A+X}}{1+2e^{A+X}}\right),\\
Y\mid M,A,X &\sim\mathrm{Bernoulli}\{g(A+X+(1+A)(\mathbf 1(M=1)-\mathbf 1(M=2)))\},\\
R_M\mid M,A,X &\sim\mathrm{Bernoulli}\{g(A+X+2\mathbf 1(M>0))\},\\
R_Y\mid M,A,X &\sim\mathrm{Bernoulli}\{g(A+X+2\mathbf 1(M>0))\},\\
M0 &= R_M M,\quad Y0=R_Y Y.
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $X,A,M,Y$ | Baseline, treatment, mediator and outcome | Gaussian baseline independent of binary A, nominal M in 0, 1 and 2, and binary outcome. |
| $g(t),t$ | Logistic link and real argument | $g(t)=1/(1+\exp(-t))$. All coefficients are fixed as displayed. |
| $R_M,R_Y,M0,Y0$ | Independent conditionally binary response flags and output masks | Respect both flags when interpreting zeros. For both flags, logit response rates for mediator categories 0, 1 and 2 equal A+X, A+X+2 and A+X+2. |
| $a,m,x$ | Fixed treatment, mediator and baseline | The arm-specific category probabilities are the displayed categorical law with $A=a$ and $X=x$. The outcome arm means are $g(x+\mathbf 1(m=1)-\mathbf 1(m=2))$ at 0 and $g(1+x+2\mathbf 1(m=1)-2\mathbf 1(m=2))$ at 1. |

## Data-generating process and estimand

- **Estimand.** NIE. $\tau=E[Y(1,M(1))-Y(1,M(0))]$ on the complete-data binary-risk difference scale, integrating over the standard normal baseline and a three-category mediator.
- **Truth check.** Use the three mediator probabilities at each arm and evaluate the three corresponding treated outcome risks. Integrate their weighted contrast over X with Gauss–Hermite quadrature. An independent Simpson calculation averages the two nonzero category risks first and uses a collapsed probability for these two categories.

## Benchmark comparison

- **Output and comparator.** Return NIE and optional 95% interval. Compare a complete-case multinomial and logistic plug-in with the source E.IV likelihood using both indicators.
- **Scoring and replication.** Attempt 250 shared independent tables per scenario. The reviewer records one independent seed per scenario and replicate and shares the same observed table across methods. Score bias and RMSE among finite estimates and give the failure count out of all attempts. For nominal 95% intervals, report coverage with its valid-interval denominator, average length and valid interval rate. Report metrics by scenario. This comparison is proposed.

## Materials and access

- **Public materials.** [Publisher](https://doi.org/10.1080/01621459.2024.2359132) and [version or supplement](https://arxiv.org/html/2212.05577#A5). Use the publisher's sharing terms.
- **Reproduction and protected materials.** The reviewer ZIP contains code, schema, settings, oracle and check records. Use the student collection tool: `python collect.py check <case-directory> --run --n 128 --seed <audit-seed>`. The private report records the smoke-test seed and the numerical reference. Keep official evaluation seeds and tables in the private review channel.
