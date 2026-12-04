# Population intervention indirect effect under generalized front-door identification

## Research question

- **Primary domain.** `mediation`
- **Keywords.** Generalized front door; Hidden exposure–outcome confounding; Treatment–mediator interaction
- **Question and intended use.** Candidate for evaluation. Estimate the population intervention indirect effect while retaining natural treatment.
- **Behavior under test.** Tests mediation estimation with an unobserved exposure–outcome confounder and effect modification by treatment.

## Study design and data source

- **Motivation and references.** Fulcher, I. R., Shpitser, I., Marealle, S. and Tchetgen Tchetgen, E. J. (2020). Robust inference on population indirect causal effects: The generalized front door criterion. Journal of the Royal Statistical Society Series B 82(1), 199–214. [Publisher](https://doi.org/10.1111/rssb.12345) and [version or supplement](https://pmc.ncbi.nlm.nih.gov/articles/PMC7845925/). Published Section 4.1, setting (b) with C3 left out, and Section 2.3, Lemma 1, equation (3). Treat the source C3-omitted analysis as the observed schema. Rename the source mediator Z to M and C1 through C3 to X1 through X3. Keep the source sample size of 1000 per comparison table. The proposed replicate count differs from the paper.
- **Population and sampling.** Independent synthetic subjects, with 1000 observations per proposed table.

## DAG and identification

- **Variables and causal structure.** X1 and X2 are observed causes of A, M and Y. X3 is a latent cause of A and Y. A affects M and Y, and M affects Y.
- **DAG edges.** `X1 -> X2, X1 -> A, X2 -> A, X3 -> A, X1 -> M, X2 -> M, A -> M, X1 -> Y, X2 -> Y, X3 -> Y, A -> Y, M -> Y`
- **Assumptions.** Consistency and independent subjects. No unmeasured exposure–mediator or mediator–outcome confounding conditional on the relevant treatment and observed baseline variables. X3 may confound exposure and outcome. Both treatment arms have positive probability in each observed stratum and the mediator supports overlap.

## Variables and data-generating process

- **Variables and observed input.** Each row contains the binary X1, X2 and A, the continuous mediator M and continuous outcome Y. X3 is hidden.
- **Draw order and scenarios.** Generate X1, X2 conditional on X1 and independent X3, followed by A, M and Y. Use the single source setting with X3 suppressed.

### Structural equations

- **Structural parents.** `X1 -> X2, X1 -> A, X2 -> A, X3 -> A, X1 -> M, X2 -> M, A -> M, X1 -> Y, X2 -> Y, X3 -> Y, A -> Y, M -> Y`

```math
\begin{aligned}
X1 &\sim \mathrm{Bernoulli}(0.6), \quad X3 \sim \mathrm{Bernoulli}(0.3),\\
X2\mid X1 &\sim \mathrm{Bernoulli}\{g(1+0.5X1)\},\\
A\mid X1,X2,X3 &\sim \mathrm{Bernoulli}\{g(0.5+0.2X1+0.4X2+0.5X1X2+0.2X3)\},\\
\epsilon_M &\sim \mathcal N(0,4), \qquad \epsilon_Y\sim \mathcal N(0,1),\\
M &= 1+A-2X1+2X2+8X1X2+\epsilon_M,\\
Y &= 1+2A+2M-8AM+3X1+X2+X1X2+X3+\epsilon_Y.
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $X1,X2,X3$ | Binary baselines | X3 is independent of the first two and hidden from the methods. |
| $A,M,Y$ | Treatment, mediator and outcome | Binary treatment, real-valued mediator and outcome. |
| $g(t),t$ | Logistic transform and real argument | $g(t)=1/(1+\exp(-t))$. All stated coefficients are fixed. |
| $\epsilon_M,\epsilon_Y$ | Independent residuals | Independent from baseline and treatment. Gaussian with variances 4 and 1. |
| $a,m$ | Fixed arm and mediator | Mediator mean at $a$ is $1+a-2X1+2X2+8X1X2$. Outcome means at arms 0 and 1 with mediator $m$ are $1+2m+3X1+X2+X1X2+X3$ and $3-6m+3X1+X2+X1X2+X3$. |

## Data-generating process and estimand

- **Estimand.** PIIE. $\psi(0)=E[Y(A,M(A))-Y(A,M(0))]$. Compare the natural outcome with a mediator intervention setting the mediator to its control counterfactual while keeping natural treatment. The units are those of Y.
- **Truth check.** The change in mediator mean is A and the mediator slope is $(2-8A)$, yielding $-6A$. Enumerate the eight baseline strata for $-6P(A=1)$. Independently subtract the unreduced mean outcomes, with and without the mediator intervention.

## Benchmark comparison

- **Output and comparator.** Return a PIIE point estimate and optional interval. Compare with observed-data g-computation for the generalized front door, fitting saturated stratum-specific treatment, mediator means and arm-specific linear outcome models.
- **Scoring and replication.** Attempt 250 shared independent tables per scenario. The reviewer records one independent seed per scenario and replicate and shares the same observed table across methods. Score bias and RMSE among finite estimates and give the failure count out of all attempts. For nominal 95% intervals, report coverage with its valid-interval denominator, average length and valid interval rate. Report metrics by scenario. This comparison is proposed.

## Materials and access

- **Public materials.** [Publisher](https://doi.org/10.1111/rssb.12345) and [version or supplement](https://pmc.ncbi.nlm.nih.gov/articles/PMC7845925/). Use the publisher's sharing terms.
- **Reproduction and protected materials.** The reviewer ZIP contains code, schema, settings, oracle and check records. Use the student collection tool: `python collect.py check <case-directory> --run --n 128 --seed <audit-seed>`. The private report records the smoke-test seed and the numerical reference. Keep official evaluation seeds and tables in the private review channel.
