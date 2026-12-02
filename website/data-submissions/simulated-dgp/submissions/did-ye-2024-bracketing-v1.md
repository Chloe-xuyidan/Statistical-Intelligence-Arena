# Four-period DiD with parallel and bracketed untreated trends

## Research question

- **Primary domain.** `did`
- **Keywords.** Nonparallel trends; Partial identification; Four-period panel
- **Question and intended use.** Compare DiD estimators and ATT bounds with two control groups and a known last-period treatment effect.
- **Behavior under test.** In Setting I the same untreated trends hold across groups. In Setting II the treated group’s untreated trend lies between the two control trends period by period.

## Study design and data source

- **Motivation and references.** Ye, Keele, Hasegawa and Small (2024), [A Negative Correlation Strategy for Bracketing in Difference-in-Differences](https://doi.org/10.1080/01621459.2023.2252576). Settings I and II use the mean profiles of [arXiv version 3](https://arxiv.org/abs/2006.02423v3), with the treatment shift applied only to the treated group as in the simulation code.
- **Population and sampling.** One row has four measurements from a fixed group. At 1,000 rows the design assigns 200, 500 and 300 rows to groups a, b and treated. For other sizes use the largest remainder rule with ties resolved in that order. Innovations are independent conditional on the groups.

## DAG and identification

- **Variables and causal structure.** Group and time determine treatment status. Group-specific untreated means change over time. The graph covers all four periods.
- **DAG edges.** `G -> A, T -> A, G -> Y, T -> Y, A -> Y`
- **Assumptions.** Consistency, no interference and no anticipation apply. Parallel trends point-identify the last-period ATT in Setting I. Setting II identifies bounds under the bracketing assumption.

```mermaid
flowchart LR
  G["G (design group)"]
  T["T (measurement period)"]
  A["A (treatment exposure)"]
  Y["Y (outcome)"]
  G --> A
  T --> A
  G --> Y
  T --> Y
  A --> Y
```

## Variables and data-generating process

- **Variables and observed input.** The two-setting generator supplies `G` (0, 1, 2 for groups a, b and treated) and `Y1` through `Y4`. The Case II code generator stores `C` (0 for treated, 1 for b, 2 for a), a binary treated indicator `G` and the same four outcomes as `Y_pre001` and `Y_post001` through `Y_post003`. Recode the group and outcomes before comparison.
- **Draw order and scenarios.** For each setting below, allocate the 1,000 rows to groups a, b and treated in counts of 200, 500 and 300. Draw four independent standard normal innovations per row and apply the common treatment shifts after period 1. The author-code implementation of Setting II generates cells by group and period and packs them into wide rows by within-group ordinal.

### Structural equations

- **Structural parents.** `G -> A, T -> A, G -> Y, T -> Y, A -> Y`

```math
\begin{aligned}
(p_a,p_b,p_{\mathrm{trt}})=(0.2,0.5,0.3),\qquad n_g=\lfloor np_g\rfloor+r_g\\
r_g\in\{0,1\},\qquad \sum_g r_g=n-\sum_g\lfloor np_g\rfloor\\
(\delta_1,\delta_2,\delta_3,\delta_4)=(0,2,3,1),\qquad
A_{it}=\mathbf1\{G_i=\mathrm{trt},\ t\gt1\}\\
Y_{it}=\mu_{G_i,t}+A_{it}\delta_t+\epsilon_{it},\qquad
\epsilon_{it}\overset{\mathrm{iid}}{\sim}\mathcal N(0,1).
\end{aligned}
```

| Setting and configuration | Untreated means, group a | Untreated means, group b | Untreated means, treated group |
| --- | --- | --- | --- |
| I, `case1_parallel` | $`(10, 11, 9, 8)`$ | $`(4, 5, 3, 2)`$ | $`(3, 4, 2, 1)`$ |
| II, `case2_partial` and author-code `baseline` | $`(10, 11, 10, 11)`$ | $`(4, 6, 2, 3)`$ | $`(3, 4, 0, 1)`$ |

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`i,t,g,G_i,n`$ | Row, period, group and sample size | Index t runs from 1 to 4. The group is fixed across a row. |
| $`p_g,n_g,r_g`$ | Allocation share, count and remainder increment | Fixed proportions and largest remainders in the two-setting generator. Setting II code uses the exact counts 200, 500 and 300. |
| $`A_{it},\delta_t,\mu_{g,t}`$ | Exposure, treatment shift and untreated mean | No period-1 effect. Rates are on the outcome difference scale, with group profiles listed above. |
| $`Y_{it},\epsilon_{it}`$ | Observed outcome and innovation | Independent standard normal cell noise across rows and periods. |

## Data-generating process and estimand

- **Estimand.** ATT. $`\mathbb E[Y_{i4}(1)-Y_{i4}(0)\mid G_i=\mathrm{trt}]`$ in outcome units at period 4.
- **Truth check.** The shift between the two treated-group potential outcome means is $`\delta_4=1`$ in both settings. The author-code implementation also uses the Setting II means and the same period-4 contrast.

## Benchmark comparison

- **Output and comparator.** Compare last-period ATT interval estimation with the reference bracketing method and ordinary DiD using each control group. All methods receive the same group indicator and four outcomes.
- **Scoring and replication.** Use 1,000 proposed replicates per mean profile with 1,000 rows each. Either implementation of Setting II supplies the same observed-data law. Report 95% coverage and mean interval length for valid intervals, and separately report failed or missing intervals over all attempts. For the ordinary DiD point estimates also report bias and RMSE among finite estimates.

## Materials and access

- **Public materials.** The repository contains the [simulation generator](../../../../dgp-submissions/registry/generators/did-ye-2024-bracketing-v1.py) and [package](../../../../dgp-submissions/incoming/did-ye-2024-bracketing-v1.zip); [second implementation generator](../../../../dgp-submissions/registry/generators/did-ye-2024-code-case2-gaussian-bracketing-v1.py) and [package](../../../../dgp-submissions/incoming/did-ye-2024-code-case2-gaussian-bracketing-v1.zip).
- **Reproduction and protected materials.** Load `scenarios[].parameters` for each listed scenario from the [configuration](../../../../dgp-submissions/registry/drafts/did-ye-2024-bracketing-v1.json) and call its generator twice with `n=1000, seed=123`. Load `scenarios[].parameters` for the fixed-count Case II from the [configuration](../../../../dgp-submissions/registry/drafts/did-ye-2024-code-case2-gaussian-bracketing-v1.json) and call its generator twice with `n=1000, seed=123`. Compare all columns on rerun and use the calculation above to check the target. The seed is for this reproduction check.
