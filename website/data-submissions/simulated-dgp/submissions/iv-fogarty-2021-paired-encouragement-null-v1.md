# Matched-pair encouragement with a nonlinear baseline and a finite-population effect ratio

## Research question

- **Primary domain.** `iv`
- **Keywords.** Paired encouragement; Noncompliance; Finite population; Nonlinear baseline.
- **Question and intended use.** Can paired IV methods recover a null finite-population effect ratio and quantify its uncertainty in the presence of imperfect treatment uptake?
- **Behavior under test.** Precisely one person in each pair receives encouragement. Pair members share a strongly predictive nonlinear baseline. An analysis using the assignment unit can eliminate between-pair outcome variation.

## Study design and data source

- **Motivation and references.** Fogarty, Lee, Kelz and Keele (2021), [Biased Encouragements and Heterogeneous Effects in an Instrumental Variable Study of Emergency General Surgical Outcomes](https://doi.org/10.1080/01621459.2020.1863220), JASA 116, 1625–1636. See [author manuscript v2](https://arxiv.org/pdf/1909.09533v2), §3.1 Eq. (2), §6.3 and Supplement D.1, Table 5. D.1 repeats the symbol for the complier probability at the last class. The order of the class names and the explicit values in §6.3 give probabilities 0.58, 0.21 and 0.21 for compliers, never-takers and always-takers.
- **Population and sampling.** Select the 100-pair, five-covariate homogeneous setting with unbiased encouragement. One table contains a generated finite population with two members per pair. As an explicit adaptation, resample the entire type vector if nobody complies, retaining exactly the class of populations for which Eq. (2) defines a ratio. The source gives the nonzero-denominator assumption, while D.1 describes independent type draws. The rejected probability under the unconditioned law is $0.42^{2M}$ at $M$ pairs. All other draws are independent of this conditioning.

## DAG and identification

- **Variables and causal structure.** Use one vector node Z per pair for the complementary encouragement assignments, C for the two latent compliance types, A for both observed treatment uptakes, X for the shared covariates and Y for both observed outcomes. With the chosen null multiplier, treatment has zero effect on the outcome. The displayed graph applies to this one scenario.
- **DAG edges.** `Z -> A, C -> A, X -> Y`
- **Assumptions.** A fair coin within each pair assigns encouragement independently of the fixed potential outcomes and types. There is no interference or direct encouragement effect. Monotone uptake and at least one complier make the effect ratio interpretable as a finite-population complier effect. The conditioning induces dependence among the latent types across a finite table. It does not alter pair randomization.

## Variables and data-generating process

- **Variables and observed input.** A wide row gives `pair_id`, five shared columns `X1` through `X5` and, for each member, binary encouragement and treatment and a real outcome in `Z1,Z2,A1,A2,Y1,Y2`. The two slots are fixed before randomization. A method may reshape to two rows per pair while retaining the pair identifier. Only observable inputs are available.
- **Draw order and scenarios.** Draw all latent types subject to the table-level condition, then draw the shared covariates, fair encouragement and two independent outcome disturbances for each pair. Realized treatment and outcome use that member's own assignment. The unit of n in the interface is a pair.

### Structural equations

- **Structural parents.** `Z -> A, C -> A, X -> Y`

```math
(C_{ij})\sim\left[\prod_{i=1}^{M}\prod_{j=1}^{2}\operatorname{Categorical}(0.58,0.21,0.21)\right]\ \bigg|\ K>0,
\qquad K=\sum_{i,j}\mathbf1\{C_{ij}=c\}.
```

```math
X_{ih}\sim U(0,1),\qquad Z_{i1}\sim\operatorname{Bernoulli}(1/2),\qquad Z_{i2}=1-Z_{i1},\qquad
A_{ij}(z)=\mathbf1\{C_{ij}=t\}+z\mathbf1\{C_{ij}=c\},\qquad A_{ij}=A_{ij}(Z_{ij}).
```

```math
g(x)=10\sin(\pi x_1 x_2)+20(x_3-1/2)^2+10\exp(x_4)+5(x_5-1/2)^3,
\qquad \epsilon_{ij}\sim N(0,1),\qquad Y_{ij}(1)=Y_{ij}(0)=g(X_i)+\epsilon_{ij},\qquad Y_{ij}=Y_{ij}(Z_{ij}).
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $i,j,h,M$ | Pair, person, covariate and number of pairs | $i=1,\ldots,M$, $j=1,2$, $h=1,\ldots,5$. The proposed source-sized run has $M=100$. |
| $C_{ij},c,n,t$ | Latent type and its levels | Ordered categorical levels are complier $c$, never-taker $n$, always-taker $t$. Initial probabilities are 0.58, 0.21, 0.21. |
| $K$ | Total number of compliers | Retain a proposed type vector only if its count is positive. |
| $X_{ih},X_i,x$ | Shared baseline coordinates, vector and argument | Five independent uniforms per pair; the same vector is used by both members. $x$ is its value when evaluating $g$. |
| $Z_{ij},z$ | Observed encouragement and hypothetical assignment | One independent fair coin per pair, with the other member assigned its complement. $z$ is 0 or 1. |
| $A_{ij}(z),A_{ij}$ | Potential and observed uptake | Always-takers receive treatment, never-takers do not and compliers follow their encouragement. |
| $g,\pi$ | Shared baseline signal and mathematical constant | The displayed nonlinear function uses all five coordinates. $\pi$ is the circle constant. |
| $\epsilon_{ij}$ | Unobserved individual disturbance | Independent standard normal across people, independent of all other draws. Each person's two potential outcomes share the same disturbance. |
| $Y_{ij}(z),Y_{ij}$ | Potential and observed outcome | In D.1 the treated baseline plus disturbance is multiplied by $a$. Here $a=1$, so both encouragement states give the same outcome. |
| $\Gamma$ | Sensitivity parameter | Fixed at 1 in the selected setting; pair assignment is unbiased. |

## Data-generating process and estimand

- **Estimand.** Finite-population IV effect ratio. For the realized eligible table, divide the sum of the individual outcome differences under the two encouragement states by the corresponding sum of uptake differences. The denominator is $K$. This ratio measures outcome units per additional treatment uptake induced by encouragement.
- **Truth check.** At $a=1$ both potential outcomes of each person are equal. An independent check averages the encouraged-minus-unencouraged contrast over both assignments within a fixed pair, then aggregates the pairs. This recovers one half of the full-population difference totals in numerator and denominator alike. A single realization's Wald denominator may vanish even for a population with compliers.

## Benchmark comparison

- **Output and comparator.** Request a scalar effect ratio, with an optional 90% interval to match D.1. Use the ratio of sums of within-pair encouraged-minus-unencouraged differences as a point baseline. For intervals an optional reference is inversion of the paired randomization test of proportional effects at $\Gamma=1$.
- **Scoring and replication.** Propose 1,000 independently seeded tables at 100 pairs, shared across methods. Report signed bias, RMSE and the number of valid point estimates, alongside failures per attempted table. Record a zero observed first-stage denominator as a point-estimator failure, with no regeneration. Record coverage for every attempted interval (missing counts as uncovered), finite interval lengths and the fraction of unbounded or failed intervals separately. Label any exact randomization set as such. No clinical records or fitted results are needed for this design.

## Materials and access

- **Public materials.** The [accepted-manuscript record](https://dspace.mit.edu/entities/publication/562f9ce9-1729-4bb7-a5e2-025784cf0852) and journal publication document the design. Public settings above belong to the cited simulation. Author code and clinical data are not included.
- **Reproduction and protected materials.** The private review package contains independently written code, configuration, schema and truth checks. With the student tools, use `python collect.py check contributions/iv-fogarty-2021-paired-encouragement-null-v1 --run --n 100` for 200 people. The full archive, review seeds and any evaluation realizations can be shared with maintainers through their private channel.
