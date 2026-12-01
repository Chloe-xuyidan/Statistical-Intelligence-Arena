# A randomized offer with misclassified treatment receipt

## Research question

- **Primary domain.** `iv`
- **Keywords.** One-sided noncompliance, treatment misclassification, randomized encouragement, risk difference.
- **Question and intended use.** Estimate the effect of treatment on survival among compliers when participants report treatment with error. Compare methods that adjust the first stage for known reporting accuracy.

## Study design and data source

- **Motivation and references.** Jiang and Ding (Biometrika 2020) give a one-sided measurement-error model in §5 and use vitamin A supplementation as Example 3 in §7. Here the published table calibrates a synthetic population. The original trial randomized villages. The benchmark draws independent individuals and fixes reporting accuracy. [Measurement errors in the binary instrumental variable model](https://doi.org/10.1093/biomet/asz060) · [Article and supplement](https://escholarship.org/content/qt5tq1v641/qt5tq1v641_noSplash_25ba8e7d247e449be14e2505b1a2a96e.pdf)
- **Population and sampling.** The six printed counts in supplement Table 1(c) are the complete source inputs. In the offered arm 9,663 recorded users survived and 12 died, while 2,385 recorded nonusers survived and 34 died. In the control arm 11,514 survived and 74 died, all recorded as nonusers. The design fixes offered-arm sensitivity and specificity at 0.95 and 0.90. These are chosen calibration values. No individual-level trial records enter the generator. The single scenario generates one table per seed with independent offer, class and binary sampling errors across individuals.

## DAG and identification

- **Variables and causal structure.** `Z` is the observed offer, `A` true receipt, `C` latent type, `Y` survival, and `A_obs` observed receipt. Control-arm recording is fixed to zero. Thus Z can affect recording at fixed true receipt. The offer affects survival through receipt.
- **DAG edges.** `Z -> A, C -> A, C -> Y, A -> Y, Z -> A_obs, A -> A_obs`
- **Assumptions.** Randomized offer independent of class and potential outcomes, consistency, exclusion of a direct offer effect on survival, and no interference in this individual-level adaptation. One-sided access and positive compliance. True and recorded receipt are both zero without the offer. In the offered arm, recording errors are independent of survival conditional on true treatment. Public sensitivity 0.95 and specificity 0.90 have a positive Youden index.

## Variables and data-generating process

- **Variables and observed input.** Each method receives `Z,A_obs,Y` and two additional columns, `record_sensitivity,record_specificity`, containing the same known constants on every row. True treatment and compliance class stay in the generator. Outcome and receipt are binary, and survival is coded one. Population risks calibrate the generator; estimators fit their model to the sampled table.
- **Draw order and scenarios.** Draw the offer and class, determine actual treatment, then independently draw survival and recorded treatment conditional on the structural parents. The known measurement matrix has determinant 0.85. Its inverse applied to the offered-arm cell probabilities, followed by the control-arm mixture equation, supplies the probabilities below.

### Structural equations

- **Structural parents.** `Z -> A, C -> A, C -> Y, A -> Y, Z -> A_obs, A -> A_obs`

```math
Z_i\sim\operatorname{Bernoulli}(12094/23682),\qquad C_i\sim\operatorname{Bernoulli}(\pi),\qquad Z_i\perp C_i,\qquad A_i=Z_i C_i.
```

```math
\pi=\frac{84656}{102799},\qquad
P(Y_i=1\mid C_i,A_i)=
\begin{cases}
17826/18143 & C_i=0,\ A_i=0,\\
488529999/490496864 & C_i=1,\ A_i=0,\\
1143/1144 & C_i=1,\ A_i=1 .
\end{cases}
```

```math
P(A_{\mathrm{obs},i}=1\mid Z_i,A_i,Y_i,C_i)=Z_i\{s A_i+(1-t)(1-A_i)\},\qquad s=0.95,\quad t=0.90 .
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $i$ | Synthetic individual | Independently generated row; original aggregate calibration came from a village-randomized trial. |
| $P,\operatorname{Bernoulli}(p),\perp$ | Probability, a binary draw and independence | Each binary draw has probability $p$ of being one. Fresh independent uniforms implement the stated conditional draws. |
| $Z_i$ | Observed offer | Independent of compliance class and potential outcomes. Assignment probability uses the published aggregate fraction. |
| $C_i,\pi$ | Latent compliance indicator and prevalence | Value one means the person takes treatment only if offered. Prevalence comes from inversion of the recording matrix. |
| $A_i$ | Latent true receipt | Offer times compliance. Without access, receipt is zero. |
| $Y_i$ | Observed survival | Binary survival at 12 months. The three reachable cell risks above reproduce the empirical table. |
| $A_{\mathrm{obs},i}$ | Recorded treatment | The column `A_obs` is binary. No control-arm participant can be recorded as treated. |
| $s,t$ | Offered-arm sensitivity and specificity | Fixed benchmark choices, exported as record_sensitivity and record_specificity on every row. The recording draw is independent of survival conditional on offer and actual treatment. |

## Data-generating process and estimand

- **Estimand.** CACE. Survival probability under treatment minus survival probability under control in the superpopulation of individuals who take treatment if offered, in probability units. If the recorded offered-arm uptake fraction is p, then true complier prevalence is (p+t−1)/(s+t−1). Divide the difference in arm-specific survival probabilities by this calibrated first stage.
- **Truth check.** As a second route, recover the probability masses of true treated and untreated survivors by inverting the encouraged-arm recording matrix. The resulting never-taker survival risk also applies in the control arm by exclusion. Subtract its contribution to control survival to recover untreated complier survival, then compare it to treated complier survival. Enumerating the latent classes must reconstruct every cell in the published table.

## Benchmark comparison

- **Output and comparator.** A scalar survival probability difference. Use the corrected Wald ratio with the two public accuracy constants, and compare with the ordinary Wald ratio based on recorded receipt as a sensitivity diagnostic. Both methods see the same observed records.
- **Scoring and replication.** Proposed evaluation uses 1,000 independent tables of 23,682 individuals, paired across methods. Report bias and RMSE for finite estimates and counts of attempts, failures and returned intervals. Empty instrument arms and zero corrected first stages are failures. For nominal 95% intervals, report mean length among valid intervals and coverage over all attempts, with failed intervals counted as misses. The design has one scenario. Large tables help estimate rare mortality.

## Materials and access

- **Public materials.** Article and supplement links above document the source model and the aggregate counts. The reconstruction is independently written. Sharing covers the proposed synthetic mechanism, with no participant records distributed.
- **Reproduction and protected materials.** The reviewer ZIP contains the configuration, generator, truth derivation and sample checks. Run the student tool's `check --run` command with the sample size and seed recorded in the package. Evaluation seeds, future test tables and unpublished variants remain within project review.
