# Binary mediation with a mediator-dependent response pattern

## Research question

- **Primary domain.** `mediation`
- **Keywords.** Binary mediator; Binary outcome; Missing not at random; Dependent response indicators
- **Question and intended use.** Candidate for evaluation. Estimate the complete-data natural indirect effect when both the mediator and outcome can be missing.
- **Behavior under test.** Tests recovery when missingness of the binary mediator depends on its value and causes a change in the probability of observing Y.

## Study design and data source

- **Motivation and references.** Zuo, S., Ghosh, D., Ding, P. and Yang, F. (2025). Mediation analysis with the mediator and outcome missing not at random. Journal of the American Statistical Association 120(550), 794–804. [Publisher](https://doi.org/10.1080/01621459.2024.2359132) and [version or supplement](https://arxiv.org/html/2212.05577#A5). Published Section 5.1, setup A, missingness Assumption 2, and author version Table S1, non-null setting A.II. Relabel T as A. Encode missing M and Y with zero placeholders and distinct response flags. Keep the source binary full-data laws and dependent response structure. The repository already includes setting C.III with continuous M and Y and Y determining its own response probability. Here both M and Y are binary, and the mediator response flag drives retrieval of Y. This A.II setting uses binary mediator and outcome, and the mediator response flag is a parent of the outcome response flag. The E.IV case instead uses a nominal mediator with direct arrows into both response flags.
- **Population and sampling.** Independent individuals. Proposed sample size is 1000 per table, as in the source.

## DAG and identification

- **Variables and causal structure.** X and A cause M and Y. M causes Y. The propensity to observe M depends on X, A and M. The propensity to observe Y depends on X, A and R_M. Observed proxies M0 and Y0 encode the response-masked variables.
- **DAG edges.** `X -> M, A -> M, X -> Y, A -> Y, M -> Y, X -> R_M, A -> R_M, M -> R_M, R_M -> R_Y, A -> R_Y, X -> R_Y, R_M -> M0, M -> M0, R_Y -> Y0, Y -> Y0`
- **Assumptions.** Randomized A, consistency and independent disturbances given the listed parent nodes. Positivity holds for each finite baseline value. Outcome response depends on mediator response, A and X. It has no direct dependence on the complete-data Y or M after conditioning on its stated parents. Recovery from the observed record uses the source Assumption 2 and its completeness condition.

## Variables and data-generating process

- **Variables and observed input.** X is continuous, and A, R_M, R_Y, M0 and Y0 are binary. Use M0 only if R_M=1 and Y0 only if R_Y=1. The true full-data M and Y are internal.
- **Draw order and scenarios.** Draw X, randomized A, complete-data M and Y, then R_M and R_Y, then apply the mask. Test the source non-null A.II case.

### Structural equations

- **Structural parents.** `X -> M, A -> M, X -> Y, A -> Y, M -> Y, X -> R_M, A -> R_M, M -> R_M, R_M -> R_Y, A -> R_Y, X -> R_Y, R_M -> M0, M -> M0, R_Y -> Y0, Y -> Y0`

```math
\begin{aligned}
X &\sim \mathcal N(0,1), \qquad A\sim\mathrm{Bernoulli}(0.5),\\
M\mid A,X &\sim\mathrm{Bernoulli}\{g(A+X)\},\\
Y\mid M,A,X &\sim\mathrm{Bernoulli}\{g(-M+A-AM+X)\},\\
R_M\mid M,A,X &\sim\mathrm{Bernoulli}\{g(0.3+2M+A+X)\},\\
R_Y\mid R_M,A,X &\sim\mathrm{Bernoulli}\{g(0.4+R_M+A+X)\},\\
M0 &=R_M M,\quad Y0=R_Y Y.
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $X,A,M,Y$ | Baseline, treatment, mediator and outcome | A is binary and independent of Gaussian X. M and Y are complete-data binary variables. |
| $R_M,R_Y,M0,Y0$ | Response flags and masked inputs | Binary. An indicated zero is a genuine observation only when the corresponding response flag is one. |
| $g(t),t$ | Logistic transform and argument | $g(t)=1/(1+\exp(-t))$. All displayed coefficients are fixed. |
| $a,m,x$ | Pinned treatment, mediator and covariate | Mediator means at arms 0 and 1 are $g(x)$ and $g(1+x)$. Outcome means at arms 0 and 1 for fixed m are $g(x-m)$ and $g(1+x-2m)$. |

## Data-generating process and estimand

- **Estimand.** NIE. $\tau=E[Y(1,M(1))-Y(1,M(0))]$ on the binary-outcome risk difference scale before imposing the response process.
- **Truth check.** For each x, compute the treated-arm risk slope $g(x-1)-g(x+1)$ and the mediator mean change $g(x+1)-g(x)$. Integrate the product over standard normal X. Compare 64- and 128-node Gauss–Hermite evaluation and independently check with composite Simpson integration of the full nested probability expression.

## Benchmark comparison

- **Output and comparator.** Provide NIE and optional 95% interval. Compare complete-case logistic mediation against the source parametric likelihood with explicit response models when available.
- **Scoring and replication.** Attempt 250 shared independent tables per scenario. The reviewer records one independent seed per scenario and replicate and shares the same observed table across methods. Score bias and RMSE among finite estimates and give the failure count out of all attempts. For nominal 95% intervals, report coverage with its valid-interval denominator, average length and valid interval rate. Report metrics by scenario. This comparison is proposed.

## Materials and access

- **Public materials.** [Publisher](https://doi.org/10.1080/01621459.2024.2359132) and [version or supplement](https://arxiv.org/html/2212.05577#A5). Use the publisher's sharing terms.
- **Reproduction and protected materials.** The reviewer ZIP contains code, schema, settings, oracle and check records. Use the student collection tool: `python collect.py check <case-directory> --run --n 128 --seed <audit-seed>`. The private report records the smoke-test seed and the numerical reference. Keep official evaluation seeds and tables in the private review channel.
