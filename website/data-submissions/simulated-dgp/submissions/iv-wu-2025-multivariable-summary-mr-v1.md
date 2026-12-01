# Unequal instrument strength for three lipid exposures in summary-data Mendelian randomization

## Research question

- **Primary domain.** `iv`
- **Keywords.** Multivariable instrumental variables; Weak instruments; Summary associations; Correlated measurement errors.
- **Question and intended use.** Estimate the direct effect of a one-unit change in the first exposure on the outcome, fixing two other exposures. The first exposure has relatively weak instruments. This simulated design is a candidate for method evaluation.
- **Behavior under test.** Noise in the measured instrument associations is correlated across exposures. A scalar method using only the first exposure ignores the effects of the other two. A multivariable method must separate them with a full-rank but unevenly informative collection of instruments.

## Study design and data source

- **Motivation and references.** Wu, Kang and Ye (2025), [A more robust approach to multivariable Mendelian randomization](https://doi.org/10.1093/biomet/asaf053), *Biometrika* 112(4), asaf053. We used [arXiv:2402.00307v5](https://arxiv.org/html/2402.00307v5), §§2, 3.3 and 6, Table 1, and supplementary §S4.1. The middle setting weakens only the first exposure by a divisor of 5.5. The source fixes 145 real SNP profiles with SNP-specific errors and generates two-sample Gaussian summary estimates. The present adaptation uses a Gaussian distribution fitted to the standardized profiles and constant median standard errors. It retains the source's standardized second-moment matrix, sampling error correlations and causal slope vector. It produces new synthetic variants at any requested table size. Table 1's bias or coverage results do not carry over to this adaptation.
- **Population and sampling.** Each independent row is one synthetic genetic variant. The benchmark design size is 145 variants. A table of 145 rows is one simulated multivariable MR study. Rows represent variant-level associations. The model never receives records for individual GWAS participants. Separate studies receive separate random seeds.

## DAG and identification

- **Variables and causal structure.** The graph describes the summary-data generator. T is a latent standardized instrument-strength profile. G is the vector of true instrument–exposure associations. H is the true instrument–outcome association. A and Y are the observed exposure-association estimates and outcome-association estimate. The three components of A form one node with joint sampling errors. At the underlying exposure level, the model restricts the true outcome association to a linear combination of all three true exposure associations. No direct SNP-to-outcome effect is included.
- **DAG edges.** `T -> G, G -> A, G -> H, H -> Y`
- **Assumptions.** Valid instrument exogeneity and exclusion for all three exposures, a homogeneous linear direct-effect vector, positive full-rank second moments of the three latent associations, and independent variants are needed. Exposure GWAS sampling errors can correlate with each other. The exposure and outcome study errors are independent and independent of the underlying associations. Their covariance matrix is known and shared with each method.

## Variables and data-generating process

- **Variables and observed input.** Return four association estimates, the four corresponding standard errors and three pairwise sampling-error correlations. These are summary statistics. The absolute strength profiles and structural direct effects stay inside the generator. LDL-C, HDL-C and triglycerides supply the source exposure order, with systolic blood pressure providing the original outcome scale.
- **Draw order and scenarios.** For each variant draw its standardized profile T. Determine G and H. Draw a joint three-coordinate exposure sampling error and an independent outcome error. Export the measured association summaries and their uncertainty. The independent normal draws in different rows represent different synthetic SNPs.

### Structural equations

- **Structural parents.** `T -> G, G -> A, G -> H, H -> Y`

```math
T_j\sim N_3(m,C),\qquad S=\operatorname{diag}(s),\qquad G_j=S T_j,\qquad H_j=G_j^\top b.
```

```math
\epsilon_{Aj}\sim N_3(0,R),\quad\epsilon_{Yj}\sim N(0,1),\quad
A_j=G_j+S\epsilon_{Aj},\qquad Y_j=H_j+s_y\epsilon_{Yj}.
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $j,p$ | SNP index and number of variants | $j=1,\ldots,p$. Independent rows. Use $p=145$ in the reference comparison. |
| $T_j,m,C$ | Unobserved profile and its Gaussian location/covariance | $m=(0.172568438,-0.453961347,-0.292463441)$. The symmetric $C$ has upper triangle in row order $(2.275096793,-1.835135822,-5.335191432,82.766047796,14.487048499,59.580662373)$. The independent implementation uses full-precision moments. |
| $G_j,S,s$ | True unobserved exposure associations and fixed error scales | $s=(0.004,0.0043,0.0039)$, fixed median exposure standard errors. Return the three scales as sx1, sx2 and sx3. |
| $H_j,b$ | True unobserved outcome association and direct effects | The three coefficients correspond to LDL-C, HDL-C and triglycerides. The middle Table 1 design uses $b=(0.8,0.4,0)$. |
| $A_j,\epsilon_{Aj},R$ | Observed exposure association estimates and their Gaussian errors | Return the components of $A_j$ as bx1, bx2, bx3. $R$ has unit diagonal and entries $R_{12}=-0.1$, $R_{13}=-0.05$, $R_{23}=0.2$, returned as r12, r13, r23. Errors are independent of $T_j$. |
| $Y_j,s_y,\epsilon_{Yj}$ | Observed outcome association, fixed outcome SE, and independent normal error | Return $Y_j$ as by and $s_y=0.00231786$ as sy. This median outcome standard error is on the summary association scale. The error is independent of both the exposure errors and profile. |

## Data-generating process and estimand

- **Estimand.** Direct effect of the first exposure. $b_1$ gives the change in the mean outcome for a one-unit increase in exposure 1 with the other two exposures held fixed, under the linear structural restriction. This proposal scores the first coordinate of the authors' vector in measurement units of outcome per exposure unit.
- **Truth check.** In the population, the covariance of A minus its known sampling-error covariance equals the full-rank latent covariance. The cross-covariance of A and Y equals this latent covariance times the slope vector. Independently solve this three-dimensional linear system and retain the first coordinate. Verify the generator against all four observable means and all ten distinct second moments. As a calibration check, the adapted population standardized strength matrix scaled at 145 rows has minimum eigenvalue 21.8905, matching 21.9 reported for the source's fixed middle design after rounding.

## Benchmark comparison

- **Output and comparator.** Compare the first coordinate of a multivariable inverse-variance weighted regression of the outcome associations on all three exposure associations, with no intercept and weights equal to the inverse outcome sampling variances, against error-adjusted methods such as the source SRIVW. Each method receives the same 11-column table. Compare the scalar point estimate and, where available, its nominal 95% interval.
- **Scoring and replication.** Propose 1,000 independent synthetic studies of 145 variants, using shared tables across methods. Report attempted and finite outputs, bias and RMSE among finite estimates, interval coverage over all attempts, and length among finite ordered intervals. Count missing or malformed intervals as uncovered and report their rate separately. This is a proposed benchmark design; no estimator comparison has been run.

## Materials and access

- **Public materials.** Calibration used the [MVMR example data](https://github.com/WSpiller/MVMR/blob/2bdcfa64ee9980631bb363b0eefccc7cd6b54bd9/data/rawdat_mvmr.RData) and its [source documentation](https://github.com/WSpiller/MVMR/blob/2bdcfa64ee9980631bb363b0eefccc7cd6b54bd9/man/rawdat_mvmr.Rd). For each of 145 variants, divide each reported exposure association by its reported standard error, then divide only coordinate 1 by 5.5. Use the across-variant mean and covariance with divisor 145 for $m,C$, and take column medians for the four SEs. The MVMR package declares GPL-3. The proposal and independent implementation retain compact numerical moments and medians. The empirical variant table, SNP identifiers, package code and paper are available separately from their original sources.
- **Reproduction and protected materials.** The reviewer ZIP holds the Python generator, numeric calibration, schema, and verification hooks. Use the project student checker on the unpacked contribution. The underlying model, aggregate adaptation and source relationships are public. Reserved evaluation inputs, tables, seeds and reviewer materials follow the private review channel.
