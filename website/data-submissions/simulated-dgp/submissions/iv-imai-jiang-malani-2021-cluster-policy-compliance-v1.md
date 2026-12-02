# Cluster-randomized encouragement with policy-specific noncompliance

## Research question

- **Primary domain.** `iv`
- **Keywords.** Two-stage randomized encouragement; Partial interference; Clustered treatment gains; Noncompliance.
- **Question and intended use.** Estimate the mean direct effect of treatment receipt for people who comply with encouragement under the high-encouragement policy, averaging over newly sampled clusters and individuals.
- **Behavior under test.** The cluster policy changes uptake, including uptake among unencouraged subjects. Fixed offer counts make the individual offers dependent, and gains from treatment share a cluster component. The chosen D.1 case isolates a design and uncertainty problem. Its independent gain and compliance draws also permit the population treatment-receipt contrast to equal the target.

## Study design and data source

- **Motivation and references.** Imai, Jiang and Malani, *JASA* 116 (2021), 632–644, [journal record](https://doi.org/10.1080/01621459.2020.1775612). The [published article, §3.3 and Theorem 3](https://imai.fas.harvard.edu/research/files/spillover.pdf) defines a finite-population complier average direct effect (CADE). [Author supplement, §D.1, Eq. A14, Figure A1, PDF pp. 26–27](https://imai.fas.harvard.edu/research/files/spillover-supp.pdf#page=26) gives compliance probabilities, treatment-gain hierarchy and both stages of randomization. The source fixes potential outcomes for design-based inference. The benchmark redraws populations and targets the superpopulation mean gain. A common uniform rank couples the source's two policy-specific type margins; the supplement does not specify their joint law.
- **Population and sampling.** The scored study has 50 independent latent clusters of 50 persons each. One person's pretreatment status and potential outcomes cannot affect people in another cluster. First randomize policy across clusters in equal numbers, then uniformly choose 30 or 20 people for encouragement in each cluster. Cluster and individual effects are freshly sampled for each study. An individual is one row. No empirical records enter the simulation.

## DAG and identification

- **Variables and causal structure.** G is the observed high/low encouragement policy, Z the observed individual offer and A the observed treatment receipt. Latent U determines compliance for both policies. B is the shared cluster gain deviation and Y is the observed outcome. The displayed arrows are individual-level causal parents at the stated cluster policy; dependence between people from sampling fixed-size assignment vectors and sharing B is defined in the equations. The numerical cluster label indexes membership.
- **DAG edges.** `G -> Z, G -> A, Z -> A, U -> A, A -> Y, B -> Y`
- **Assumptions.** Known randomization at both stages, consistency, partial interference across independent clusters, policy-specific monotone uptake under individual encouragement, positive first stage, and exclusion through own treatment receipt in D.1. Holding the policy fixed leaves no peer-receipt path into an individual's outcome. Averaging over newly sampled clusters and persons gives a population Wald ratio within the high policy. The treatment gain is independent of the compliance rank.

## Variables and data-generating process

- **Variables and observed input.** Each method receives `cluster,G,Z,A,Y`. G, Z and A are binary, Y is continuous in outcome units, and cluster is a group identifier. Potential treatment receipts, compliance ranks, potential outcomes and cluster effects stay internal.
- **Draw order and scenarios.** Fix the ICC of the individual treatment gain at 0.2. Draw the two assignment vectors, independent of latent population variables. Draw individual ranks, cluster gain deviations, baseline levels and personal gain noise, then use the assigned offer and policy in the threshold rule to compute actual treatment $A_{ij}$. The potential outcome $Y_{ij}(d)$ gives the response at treatment status $d\in\lbrace 0,1\rbrace{}$. Evaluate it at $d=A_{ij}$ to obtain the observed response. The sole scoring size is 2,500 rows. For an interface requesting a different positive row count, form the smallest even number of size-50 clusters accommodating that count, with at least 50 clusters. Keep a simple random sample of the requested rows without replacement, independent of the study variables. A thinned table can therefore show incomplete quotas.

### Structural equations

- **Structural parents.** `G -> Z, G -> A, Z -> A, U -> A, A -> Y, B -> Y`

```math
(G_1,\ldots,G_J)\sim\mathrm{Uniform}\{g\in\{0,1\}^J:\sum_jg_j=J/2\},
\qquad (Z_{1j},\ldots,Z_{mj})\mid G_j\sim\mathrm{Uniform}\{z\in\{0,1\}^m:\sum_i z_i=20+10G_j\}.
```

```math
U_{ij}\sim\mathrm{Uniform}(0,1),\quad l_g=0.3-0.2g,\quad
A_{ij}(z,g)=\mathbf{1}\{U_{ij}\ge l_g+0.6(1-z)\},\quad A_{ij}=A_{ij}(Z_{ij},G_j).
```

```math
B_j\sim N(0,0.2),\quad \epsilon_{0ij}\sim N(0,1),\quad \epsilon_{1ij}\sim N(0,0.8),
\quad d\in\{0,1\},\quad Y_{ij}(d)=\epsilon_{0ij}+d(1+B_j+\epsilon_{1ij}).
```

```math
Y_{ij}=Y_{ij}(A_{ij})=\epsilon_{0ij}+A_{ij}(1+B_j+\epsilon_{1ij}).
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $j,i,J,m$ | Indexing and sampling | Cluster $j=1,\ldots,J$, subject $i=1,\ldots,m$; the scored study has $J=m=50$. Cluster IDs in the table start at zero. |
| $G_j,g,Z_{ij},z$ | Randomized policy and offer | A high policy has $g=1$, a low policy $g=0$. Assign half the clusters high. Independently across clusters given policy, assign exactly 30 or 20 offers. A bold assignment vector is uniform among those with its stated count. |
| $U_{ij},l_g$ | Latent rank and cutoff | Ranks are independent across people. Low/high lower cutoffs are .3/.1; the upper cutoff is .6 higher. A rank below the lower cutoff never takes treatment. A rank at or above the lower cutoff and below the upper cutoff complies. A rank at or above the upper cutoff always takes treatment. |
| $A_{ij}(z,g),A_{ij}$ | Potential and actual treatment receipt | Evaluate the threshold rule at the assigned offer $z=Z_{ij}$ and policy $g=G_j$. Its indicator is one exactly when the individual's rank reaches or exceeds that threshold. The resulting $A_{ij}$ is observed. |
| $B_j,\epsilon_{0ij},\epsilon_{1ij}$ | Cluster gain, untreated level, personal gain deviation | All independent across the listed components, independent of assignment and ranks, with the variances shown. B is shared by all members of one cluster. The gain variance is 1 and its intraclass correlation is 0.2. |
| $d,Y_{ij}(d),Y_{ij}$ | Treatment status, potential outcome and observed outcome | In the potential outcome, $d=0$ means untreated and $d=1$ means treated. After computing actual receipt, substitute $d=A_{ij}$ to obtain $Y_{ij}=Y_{ij}(A_{ij})$. Own treatment adds mean gain 1 plus cluster and individual deviations; peer uptake has no direct effect in this D.1 setting. |

## Data-generating process and estimand

- **Estimand.** Superpopulation high-policy complier average direct effect. The target is $E[Y(1)-Y(0)\mid A(1,1)>A(0,1)]$, in outcome units, with receipt changed from 0 to 1 and the policy held high. This marginalizes over cluster effects, within-cluster variation and compliance ranks. The target first samples a person uniformly from equal-size clusters and then conditions on that person's high-policy compliance. In a realized study the implied cluster weights among compliers depend on how many compliers each cluster contains. A realized finite study has its own average potential gain among high-policy compliers; that average fluctuates and is outside the defined scoring target.
- **Truth check.** The high-policy complier interval is $[.1,.7)$ and the independent gain has mean 1. Equivalently the high-policy uptake probabilities conditional on offer/no offer are .9/.3, with corresponding outcome means .9/.3. Their reduced-form-to-first-stage ratio is 1. A reviewer can also check these means and the covariance of residuals for two treated members of one cluster, equal to .2.

## Benchmark comparison

- **Output and comparator.** Report a scalar in outcome units and optionally a nominal 95% interval. A design-aware comparator averages within-cluster encouraged-minus-unencouraged mean outcome contrasts over high-policy clusters and divides by the corresponding average uptake contrast. For a superpopulation interval, let each high-policy cluster supply one outcome/uptake contrast pair and use its between-cluster covariance in a delta-method interval for the ratio. Every method uses the same observed table and knows the two-stage design.
- **Scoring and replication.** Propose 1,000 independently regenerated tables with 2,500 people each. Give all methods identical tables per replicate. Report bias, RMSE, failures and the attempted and usable counts; mark undefined ratios or nonfinite outputs as failures. For intervals report coverage and mean length for valid intervals plus unconditional coverage over attempted intervals with failures counted as uncovered. The source's randomization-based coverage for fixed finite-population CADE addresses a different reference value.

## Materials and access

- **Public materials.** The journal and supplement links above document the design. The explanations and implementation are independent reconstructions. Rights in the source papers remain with their holders.
- **Reproduction and protected materials.** The reviewer archive contains the Python generator, scenario, declared columns and independent truth checks. Place the contribution under its slug in the supplied student toolkit and run `python collect.py check contributions/iv-imai-jiang-malani-2021-cluster-policy-compliance-v1 --run --n 128`. For the complete source-scale design request `--n 2500`. Deliver reserved evaluation seeds and any generated evaluation tables to the maintainer through the agreed review channel.

