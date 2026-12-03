# Randomized indirect effect under a sharp null with intermediate confounding

## Research question

- **Primary domain.** `mediation`
- **Keywords.** Randomized interventional indirect effect; Sharp mediational null
- **Question and intended use.** Candidate for evaluation. Estimate the randomized interventional indirect effect in a design whose individual-level nested natural indirect effects are exactly zero.
- **Behavior under test.** Check that the estimator targets the randomized mediator contrast even when individual-level mediation is absent.

## Study design and data source

- **Motivation and references.** Miles, C. H. (2023). On the causal interpretation of randomised interventional indirect effects. Journal of the Royal Statistical Society Series B 85(4), 1154–1172. [Publisher](https://doi.org/10.1093/jrsssb/qkad066) and [version or supplement](https://arxiv.org/html/2203.00245#A4). Section 4, Theorem 1, and supporting material Section S4, proof of Theorem 1. Turn the article's symbolic counterexample into a tabular evaluation case by fixing the two Bernoulli rates in the reviewer configuration. There is no estimator comparison in the source counterexample. Theorem 1 uses a measured, exposure-induced common cause. Its structural law differs from the arm-dependent latent response types of Theorem 3.
- **Population and sampling.** Independent synthetic individuals, with 1000 rows proposed per table.

## DAG and identification

- **Variables and causal structure.** A causes L, M and Y. L causes M and Y and M causes Y.
- **DAG edges.** `A -> L, A -> M, L -> M, A -> Y, L -> Y, M -> Y`
- **Assumptions.** A is randomized. Conditional on observed post-treatment L and A, the mediator and outcome structural errors have no residual common cause. Both binary mediator levels remain possible in each L and A stratum. L is affected by A and confounds the M–Y relationship. The source's RIIE is identified by summing over L under A=1. The natural indirect effect is recorded only as a known structural null.

## Variables and data-generating process

- **Variables and observed input.** Binary columns A, L, M and Y. All disturbance variables are internal.
- **Draw order and scenarios.** Draw independent treatment, L and M innovations, then compute L, M and Y in that order.

### Structural equations

- **Structural parents.** `A -> L, A -> M, L -> M, A -> Y, L -> Y, M -> Y`

```math
\begin{aligned}
\epsilon_A &\sim\mathrm{Bernoulli}(1/2),\quad
\epsilon_L\sim\mathrm{Bernoulli}(\pi),\quad \epsilon_M\sim\mathrm{Bernoulli}(\beta),\\
A &=\epsilon_A,\qquad L=A\epsilon_L+(1-A)(1-\epsilon_L),\\
M &=(A+L-AL)\epsilon_M+(1-A)(1-L)(1-\epsilon_M),\\
Y &=(1-A)LM+A(L+M-LM).
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $A,L,M,Y$ | Exposure, intermediate confounder, mediator and outcome | All binary and observed. |
| $\epsilon_A,\epsilon_L,\epsilon_M,\pi,\beta$ | Independent Bernoulli innovations | Treatment probability is 1/2. The two interior rates $\pi$ and $\beta$ are fixed privately, with $\beta\ne1/2$. |
| $a,m,\ell$ | Treatment, mediator and intermediate assignments | The fixed-L mediator mean is $\beta$ if $a=1$ or $\ell=1$, and $1-\beta$ otherwise. The outcome arm means with fixed $m$ and $\ell$ are $\ell m$ at 0 and $\ell+m-\ell m$ at 1. |

## Data-generating process and estimand

- **Estimand.** RIIE. $\psi=E[Y(1,G_1)-Y(1,G_0)]$, where $G_a$ is an independent draw from the population distribution of $M(a)$. Treatment in Y stays at 1. Report a population risk difference.
- **Truth check.** The proof yields $\pi(1-\pi)(2\beta-1)$. Independently standardize over the treated distribution of L and over the two treatment-specific marginal mediator laws.

## Benchmark comparison

- **Output and comparator.** Compare with a saturated observed-data plug-in using mediator probabilities from each randomized arm and outcome means conditional on A, L and M, averaged over treated L.
- **Scoring and replication.** Attempt 250 shared independent tables per scenario. The reviewer records one independent seed per scenario and replicate and shares the same observed table across methods. Score bias and RMSE among finite estimates and give the failure count out of all attempts. For nominal 95% intervals, report coverage with its valid-interval denominator, average length and valid interval rate. Report metrics by scenario. This comparison is proposed.

## Materials and access

- **Public materials.** [Publisher](https://doi.org/10.1093/jrsssb/qkad066) and [version or supplement](https://arxiv.org/html/2203.00245#A4). Use the publisher's sharing terms.
- **Reproduction and protected materials.** The reviewer ZIP contains code, schema, settings, oracle and check records. Use the student collection tool: `python collect.py check <case-directory> --run --n 128 --seed <audit-seed>`. The private report records the smoke-test seed and the numerical reference. Keep official evaluation seeds and tables in the private review channel.
