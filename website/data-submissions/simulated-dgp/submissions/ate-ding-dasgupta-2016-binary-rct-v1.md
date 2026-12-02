# ATE with fixed binary potential outcomes and balanced complete randomization

## Research question

- **Primary domain.** `ate`
- **Keywords.** Randomized treatment; Binary outcome; Finite population; Sampling without replacement; Complete randomization
- **Question and intended use.** Migrate the existing binary-outcome randomization design as a teaching and evaluation candidate for a scalar ATE. Retain all twelve parameter scenarios under one mechanism ID; this is not twelve new contributions. Formal scientific acceptance remains pending.
- **Behavior under test.** Estimate an average risk difference when potential outcomes are fixed and heterogeneous, while treatment assignments are dependent because treatment counts are fixed. Vary the association of the two potential outcomes without treating the units as independent Bernoulli draws from a superpopulation.

## Study design and data source

- **Motivation and references.** Ding and Dasgupta (2016), [A Potential Tale of Two-by-Two Tables From Completely Randomized Experiments](https://doi.org/10.1080/01621459.2014.995796). The legacy record cites [arXiv v1](https://arxiv.org/abs/1501.02389v1), Sections 2.1–2.2 and Section 6, Table 5, for the fixed potential-outcome cells. Preserve the submitted balanced allocation and the additional simple-random-sampling stage used by its interface. These are explicitly inherited adaptations; no claim is made to reproduce the paper's complete allocation grid or Appendix E cases.
- **Population and sampling.** A fixed population of $`N=200`$ units has binary potential outcomes specified by four cell counts. Select n distinct units uniformly without replacement, with n even and $`2\le n\le200`$, and randomize exactly $`n/2`$ selected units to treatment. At $`n=200`$ this uses the whole population. At $`n\lt200`$ the target remains the original population ATE, with expectation taken over both sampling and randomization. Rows are not iid. Proposed evaluation uses $`n=200`$ and $`n=128`$ as separate sample-size settings.

## DAG and identification

- **Variables and causal structure.** A is the randomized treatment and Y the observed binary outcome. The diagram records the treatment effect within a selected unit. Each unit's fixed pair of potential outcomes is internal, not an observed covariate or a shared cause of assignment and outcome. The graph does not encode the cross-unit fixed-allocation constraint; that constraint is specified in the joint assignment distribution below. There are no baseline covariates or independent outcome disturbances to draw.
- **DAG edges.** `A -> Y`
- **Assumptions.** Consistency, no interference, a fixed finite population, simple random sampling independent of the fixed potential outcomes, and uniform complete randomization within the selected sample. Every population unit has equal inclusion probability and each selected unit has treatment probability one half. Identification is design-based and averages over sampling and assignment, not over an invented iid outcome model.

```mermaid
flowchart LR
  A["A (randomized treatment)"] --> Y["Y (binary outcome)"]
```

## Variables and data-generating process

- **Variables and observed input.** Each observed row contains only binary A and Y for a selected unit. The paired potential outcomes and their cell memberships are not given to estimators. The sample size and balanced allocation design are known.
- **Draw order and scenarios.** Construct the fixed population in cell order (1,1), (1,0), (0,1), (0,0), where each pair denotes $`(Y(1),Y(0))`$. Uniformly select n units without replacement, uniformly select $`n/2`$ of those units for treatment, and reveal the corresponding outcomes. Cell counts and allocation rules remain fixed within each scenario across replicates. The twelve legacy scenario IDs and counts are preserved below.

### Structural equations

- **Structural parents.** `A -> Y`

```math
\begin{aligned}
N_{ab}&=\#\{i:Y_i(1)=a,\ Y_i(0)=b\},\quad a,b\in\{0,1\},\quad \sum_{a,b}N_{ab}=N=200,\\
\Pr(S=s)&=\binom{200}{n}^{-1},\quad s\subseteq\{1,\ldots,200\},\quad |s|=n,\\
\Pr(A_S=\boldsymbol a\mid S)&=\binom{n}{n/2}^{-1},\quad \boldsymbol a\in\{0,1\}^n,\quad\sum_{i\in S}a_i=n/2,\\
Y_i&=A_iY_i(1)+(1-A_i)Y_i(0),\quad i\in S,\\
\tau&=\frac{1}{200}\sum_{i=1}^{200}\{Y_i(1)-Y_i(0)\}=\frac{N_{10}-N_{01}}{200}.
\end{aligned}
```

Assignment vectors not satisfying the fixed treated count have probability zero. No Gaussian or Bernoulli outcome noise is added.

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $i,N$ | Population unit and size | $i=1,\ldots,200$; $`N=200`$ in every scenario. |
| $a,b,N_{ab}$ | Binary potential-outcome values and cell counts | The pair is ordered as $`(Y(1),Y(0))`$; counts are in the scenario table below. |
| $Y_i(1),Y_i(0)$ | Fixed potential outcomes | Construct the population by repeating the four ordered pairs according to the counts; no per-replicate redrawing. |
| $n,S,s$ | Sample size, sampled set and its realization | Uniform subset of size n; even n between 2 and 200 inclusive. |
| $A_S,\boldsymbol a,A_i$ | Joint assignment vector, realization and individual assignment | Exactly $`n/2`$ selected units treated, the remainder controls; assignments are dependent across units. |
| $Y_i$ | Observed binary outcome | The assigned potential outcome, exported in column Y. |
| $\tau$ | ATE on the risk-difference scale | Exact population cell-count contrast above. |
| $N_1,N_0$ | Legacy full-population allocation parameters | Both equal 100; for a subsample the actual treated and control counts are $`n/2`$, not 100. |

Each scenario fixes the four finite-population cell counts in the table. Within every scenario, the two proposed sample sizes select different numbers of units from the same 200-unit population and retain the same population ATE.

| Legacy scenario ID | N11 | N10 | N01 | N00 |
| --- | --- | --- | --- | --- |
| case01_independent_null | 50 | 50 | 50 | 50 |
| case02_independent_positive | 30 | 70 | 30 | 70 |
| case03_independent_positive | 30 | 90 | 20 | 60 |
| case04_independent_negative | 80 | 20 | 80 | 20 |
| case05_independent_negative | 60 | 20 | 90 | 30 |
| case06_positive_association_null | 60 | 40 | 40 | 60 |
| case07_positive_association | 50 | 50 | 30 | 70 |
| case08_positive_association | 50 | 70 | 30 | 50 |
| case09_positive_association | 40 | 110 | 10 | 40 |
| case10_positive_association_negative | 70 | 30 | 50 | 50 |
| case11_positive_association_negative | 50 | 30 | 70 | 50 |
| case12_positive_association_negative | 30 | 10 | 110 | 50 |

## Data-generating process and estimand

- **Estimand.** ATE: $\tau=200^{-1}\sum_{i=1}^{200}[Y_i(1)-Y_i(0)]$, the risk difference for the original fixed population of 200 units. For subsamples the realized sample average effect is not substituted for this target.
- **Truth check.** Apply $(N_{10}-N_{01})/200$ to each row of the scenario table. The twelve values in order are 0, 0.2, 0.35, -0.3, -0.35, 0, 0.1, 0.2, 0.5, -0.1, -0.2 and -0.5. Cross-check against the archived config and truth.py. The difference of observed arm means is unbiased for this target over the declared two-stage design. The values are inherited public teaching references, not newly disclosed held-out benchmark truths.

## Benchmark comparison

- **Output and comparator.** Use the difference in observed treatment and control means as the baseline scalar estimate. Compare proposed interval methods against a Neyman-style interval based on the sum of arm sample-variance terms divided by arm sizes, explicitly accounting for the declared sampling design. For finite-population variances $`S_1^2,S_0^2,S_\tau^2`$ defined with denominator $`N-1`$, the exact sampling-and-randomization variance is $`\frac{S_1^2}{n/2}+\frac{S_0^2}{n/2}-\frac{S_\tau^2}{N}`$. The usual plug-in Neyman variance omits the unidentifiable final term and is conservative in expectation; this does not guarantee finite-sample coverage of a normal/Wald interval. Oracle paired potential outcomes are not available to methods. No estimator performance is asserted by this migration.
- **Scoring and replication.** Proposed, unexecuted plan: 1000 independent sampling/randomization replicates per scenario and per n in {128,200}; fix the population and vary only sampling and assignment. Report bias, RMSE, 95% coverage, average interval length and failures separately for each scenario/sample size, with Monte Carlo uncertainty. Do not replace the original-population truth by a sample-specific truth. This comparison plan is an editorial addition, not a report of completed legacy experiments.
 For point-estimation metrics, use finite returned estimates and report their denominator; count missing, nonfinite or errored estimates as failures out of all 1000 attempts. For intervals, count invalid or missing intervals separately and report coverage and length over valid intervals with that denominator. Do not silently exclude failures or pool scenarios.

## Materials and access

- **Public materials.** Preserve the [legacy draft](../../../../dgp-submissions/registry/drafts/ate-ding-dasgupta-2016-binary-rct-v1.md), [JSON record](../../../../dgp-submissions/registry/drafts/ate-ding-dasgupta-2016-binary-rct-v1.json), [generator](../../../../dgp-submissions/registry/generators/ate-ding-dasgupta-2016-binary-rct-v1.py) and [original ZIP](../../../../dgp-submissions/incoming/ate-ding-dasgupta-2016-binary-rct-v1.zip). The paper and legacy artifacts retain their existing attribution and sharing terms; this proposal does not redistribute paper text or grant a new code license.
- **Reproduction and protected materials.** In an isolated Python/NumPy working directory, select one entry from the ZIP's config.json `scenarios`, call `generator.generate(config,n=128,seed=1729)` and `truth.truth(config)`, and check that A sums to 64, both columns are binary, and the truth matches the cell-count identity. Repeat at $`n=200`$, where A sums to 100, and across the twelve scenarios. Record software versions. The check seed is a suggested public reproducibility setting; future held-out seeds, generated evaluation tables and scoring references must be managed separately through private review.
