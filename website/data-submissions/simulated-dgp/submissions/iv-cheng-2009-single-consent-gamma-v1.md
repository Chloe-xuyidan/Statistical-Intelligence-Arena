# Single-consent randomized encouragement with Gamma outcome mixtures

## Research question

- **Primary domain.** `iv`
- **Keywords.** One-sided noncompliance; Randomized encouragement; Gamma mixtures.
- **Question and intended use.** Estimate the average effect of receiving treatment among people who would take it when encouraged. This is a candidate for scientific review.
- **Behavior under test.** Only the encouraged arm reveals compliance type from uptake. In the unencouraged arm, the outcomes of untreated compliers and never-takers form a skewed mixture. This tests recovery of a mean effect when a normal model for the mixture components is misspecified.

## Study design and data source

- **Motivation and references.** Cheng, Small, Tan and Ten Have (2009), [Efficient nonparametric estimation of causal effects in randomized trials with noncompliance](https://doi.org/10.1093/biomet/asn056), *Biometrika* 96, 19–36. The [journal PDF](https://statweb.rutgers.edu/ztan/Publication/Cheng-et-al-2009.pdf#page=10), §§3.1 and 4, pp. 28–29, Table 4, gives the single-consent design and G1 Gamma setting. The proposal selects G1 and calls the paper's randomized assignment R by the name Z. Scoring conventions and the independent implementation are benchmark adaptations.
- **Population and sampling.** Each row is an independent trial participant drawn from a superpopulation with one-sided access. The source uses 100 or 500 people per dataset and 1,000 replicates at each size. Public source parameters are documented below; no empirical records are used.

## DAG and identification

- **Variables and causal structure.** The independent roots are Z (observed assignment to encouragement) and C (latent compliance type). A is observed treatment uptake. C affects uptake and the distribution of outcomes, so an unadjusted comparison by treatment can mix different types. Z acts on Y through A.
- **DAG edges.** `Z -> A, C -> A, C -> Y, A -> Y`
- **Assumptions.** Random assignment is independent of potential outcomes and compliance type. Assignment has positive probability in both arms. Participants satisfy consistency, no interference and exclusion of a direct encouragement effect. Treatment is inaccessible without encouragement, and a positive fraction comply. These conditions identify the complier mean effect through the population Wald ratio.

## Variables and data-generating process

- **Variables and observed input.** Every method receives the same three columns: Z and A are binary, and Y is a positive continuous outcome in arbitrary units. The latent compliance class is unavailable to methods. There are no observed adjustment covariates.
- **Draw order and scenarios.** Generate assignment and compliance type independently for each person, determine uptake, and sample that person's observed outcome from the distribution for the realized treatment and compliance type. Only G1 is included.

### Structural equations

- **Structural parents.** `Z -> A, C -> A, C -> Y, A -> Y`

```math
Z_i\sim\mathrm{Bernoulli}(1/2),\qquad C_i\sim\mathrm{Bernoulli}(1/2),\qquad Z_i\perp C_i,\qquad A_i=Z_i C_i.
```

```math
\mu_i=\begin{cases}
3 & C_i=0,\ A_i=0,\\
1 & C_i=1,\ A_i=0,\\
2 & C_i=1,\ A_i=1,
\end{cases}
\qquad
Y_i\mid C_i,A_i\sim\mathrm{Gamma}\bigl(k_i=\mu_i^2/v,\ \theta_i=v/\mu_i\bigr),\qquad v=1.
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $i$ | Participant | Each row uses fresh independent random draws. |
| $Z_i$ | Encouragement | Observed binary assignment, with probability 1/2 of encouragement. |
| $C_i$ | Compliance type | Unobserved, with probability 1/2 of being a complier and 1/2 of being a never-taker. |
| $A_i$ | Actual treatment | Observed product of assignment and compliance. The combination C=0, A=1 has zero probability. |
| $\mu_i$ | Reachable conditional mean | Never-taker untreated 3, complier untreated 1, complier treated 2, in outcome units. |
| $v$ | Common conditional variance | Fixed at one outcome unit squared. |
| $k_i,\theta_i$ | Gamma shape and scale | Never-taker (9,1/3), untreated complier (1,1), treated complier (4,1/2). The second parameter is a scale. |
| $Y_i$ | Outcome | Observed positive Gamma draw with the indicated parameters. |

## Data-generating process and estimand

- **Estimand.** CACE. $E[Y(1)-Y(0)\mid A(1)=1,A(0)=0]$, the population effect of receiving versus not receiving treatment among compliers. Here $A(z)$ denotes potential uptake under encouragement $z$ and $Y(a)$ denotes the potential outcome under actual treatment $a$. This mean difference only needs the marginal means in the two complier cells.
- **Truth check.** Subtract the two published complier outcome means. Independently enumerate the observable mixture within each encouragement arm and divide the difference in mean outcomes by the difference in mean uptake. A reviewer can also compare the empirical three-cell outcome distributions with the exact Erlang cumulative distribution functions and their mixture.

## Benchmark comparison

- **Output and comparator.** Compare a scalar effect estimate against the ordinary Wald ratio using only Z, A and Y. A source-inspired second comparator is the approximate maximum empirical likelihood estimator. If an estimator returns an interval, use nominal 95% coverage.
- **Scoring and replication.** Propose 1,000 independently seeded tables at each source size (100 and 500). At each size, use identical tables for all methods. Report signed bias and RMSE across finite estimates, a separate failure fraction over all attempts, and the number of attempted and usable outputs. For finite, ordered intervals report average length and report coverage both conditional on valid intervals and over all attempted intervals, counting missing or malformed intervals as uncovered. If a Wald denominator vanishes, record the failure. Report the two sizes separately. This comparison is proposed.

## Materials and access

- **Public materials.** The DOI and author-hosted paper above identify the published simulation. This proposal links the article and gives an independently worded description; reuse of the paper and any authors' material remains subject to their terms.
- **Reproduction and protected materials.** The reviewer ZIP contains the independent Python generator, configuration, schema and truth/verification functions. With the student toolkit, run `python collect.py check contributions/iv-cheng-2009-single-consent-gamma-v1 --run --n 128`. The public proposal shares the literature's settings; the reviewer package and any reserved benchmark seeds or generated evaluation tables belong in the agreed private review channel.
