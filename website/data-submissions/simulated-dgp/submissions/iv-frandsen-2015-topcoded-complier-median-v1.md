# Latent complier median contrast with endogenous treatment and a fixed upper censoring point

## Research question

- **Primary domain.** `iv`
- **Keywords.** Right censoring; Complier quantiles; Endogenous treatment; Heteroskedasticity.
- **Question and intended use.** How does treatment shift the median latent outcome among people whose treatment choice responds to a randomized offer? This is a candidate for evaluation.
- **Behavior under test.** Individuals with lower untreated outcomes are more likely to take treatment. Treatment also increases the outcome variance, and top-coding removes information about its upper tail. A comparison of the two observed treatment groups mixes selection and treatment effects.

## Study design and data source

- **Motivation and references.** Brigham R. Frandsen (2015), *Treatment Effects With Censoring and Endogeneity*, JASA 110(512), 1745–1752. The sampling law and target below follow Section 5, pp. 13–14 and Table 1 row 3 of the AEA conference manuscript. Section 2 gives the observation rule and Section 3 the identification argument. The implementation selects one source setting, renames treatment from D to A and uses an independently written Python sampler. The journal citation was verified. A formula-by-formula comparison against the published full text remains open. [Journal record](https://doi.org/10.1080/01621459.2015.1017577) · [AEA manuscript, PDF ID 9096](https://www.aeaweb.org/conference/2015/retrieve.php?pdfid=9096&tk=2tYT2Qie)
- **Population and sampling.** Each table samples independent individuals from a synthetic superpopulation. Source Tables 1–2 use 1,000 rows per table and 500 repetitions. The small reproducibility run uses 128 rows. The censoring limit is common and known to every method.

## DAG and identification

- **Variables and causal structure.** The randomized offer Z affects actual treatment A. The unobserved untreated level X_latent affects both A and the uncensored realized outcome Y_star. Top-coding Y_star gives observed Y. The gain and treatment-selection disturbances are independent.
- **DAG edges.** `Z -> A, X_latent -> A, X_latent -> Y_star, A -> Y_star, Y_star -> Y`
- **Assumptions.** Consistency and no interference relate treatment receipt to its corresponding potential outcome. The instrument is randomized independently of potential outcomes and treatment choices. It only affects outcomes through treatment. A common selection disturbance gives monotonicity, and the nonsingular Gaussian selection distribution puts positive mass inside the complier interval. Under these conditions the two complier arm CDFs are identified below the known censoring point. Both arm medians are interior to that range and have positive densities.

## Variables and data-generating process

- **Variables and observed input.** Estimators receive one row per subject with Z and A coded 0/1 and continuous Y top-coded at 2; the public censoring limit is available to everyone. All draws used to construct potential outcomes, both potential treatments and the complier indicator stay private. A censoring flag is determined by equality to the known limit up to probability-zero ties.
- **Draw order and scenarios.** Generate independent roots per individual, assign treatment using its offer-dependent threshold, realize the corresponding outcome and apply the cap. One fixed source scenario, `conference_table1_row3`, is retained. All parameters are fixed at the table level.

### Structural equations

- **Structural parents.** `Z -> A, X_latent -> A, X_latent -> Y_star, A -> Y_star, Y_star -> Y`

```math
Z_i\sim\mathrm{Bernoulli}(1/2),\qquad X_{\mathrm{latent},i},\epsilon_{A,i},\epsilon_{Y,i}\ \stackrel{\mathrm{ind}}{\sim}\ \mathcal N(0,1).
```

```math
A_i(z)=\mathbf{1}\{X_{\mathrm{latent},i}+\epsilon_{A,i}\leq 3(z-1/2)\},\qquad A_i=A_i(Z_i).
```

```math
Y_{\mathrm{star},i}(a)=X_{\mathrm{latent},i}+a(1+\epsilon_{Y,i}),\qquad
Y_{\mathrm{star},i}=Y_{\mathrm{star},i}(A_i),\qquad
Y_i=\min\{Y_{\mathrm{star},i},2\}.
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $i$ | Subject | Independently drawn row within a table. |
| $Z_i,z$ | Random offer and its possible level | Observed Bernoulli with probability 0.5; assigned independently of all three Gaussian roots. |
| $X_{\mathrm{latent},i}$ | Untreated potential outcome | Unobserved standard Gaussian root; selection loading 1. |
| $\epsilon_{A,i},\epsilon_{Y,i}$ | Selection noise and gain noise | Mutually independent standard normal roots, independent of the untreated level and offer. |
| $A_i(z), A_i,a$ | Potential treatment under each offer, observed treatment and treatment level | Binary; offer-specific selection thresholds are −1.5 and +1.5. |
| $Y_{\mathrm{star},i}(a),Y_{\mathrm{star},i}$ | Latent arm outcome and its realized value | Individual treatment gain has mean 1 and standard deviation 1. |
| $Y_i$ | Recorded outcome | Real-valued, right-censored at the fixed design limit 2. |

## Data-generating process and estimand

- **Estimand.** Complier median treatment effect. The target is the difference between the latent treated and untreated marginal medians conditional on a person taking treatment under offer 1 and declining it under offer 0, measured in original outcome units. The quantile level is 0.5.
- **Truth check.** Compliers occupy the interval (−1.5, 1.5] of the selection score. After conditioning on this interval, simultaneous sign reversal of the Gaussian roots preserves their distribution apart from a zero-probability boundary. Consequently the two latent arm distributions are centered symmetrically at 0 and at the mean gain. One independent check conditions on the selection score, integrates the conditional Gaussian CDF for each arm over the complier interval and numerically solves each median. A separate simulation diagnostic uses only observed data to check offer-group differences of indicators below those medians.

## Benchmark comparison

- **Output and comparator.** Compare scalar estimates with a plug-in censored IV quantile estimator: take arm-specific differences between randomized offer groups of the indicators for treatment arm and outcome below each threshold, normalize by the corresponding first-stage difference, and invert each resulting complier CDF at 0.5 below the cap. Report the treated minus untreated median. All methods get the same observed table and the public cap.
- **Scoring and replication.** Proposed comparison: 500 paired tables of 1,000 subjects, one source scenario, one equally weighted table per replicate. Preassign independent table streams, share each realized table across methods and keep evaluation seeds private. Report bias and RMSE on successful tables plus failed/attempted counts and failure reasons. A zero first stage, unrecoverable arm median below the cap, or nonfinite estimate is a failed run. For 95% intervals report interval length among returned intervals and coverage with missing intervals counted as noncovering. The package verifies the DGP; comparative scores are prospective.

## Materials and access

- **Public materials.** The source links above identify the literature and the exact manuscript version used. All source parameters disclosed here are published teaching-design values from the selected conference setting. The implementation is newly written from the model description. Source article files, author code and individual data are excluded from the package.
- **Reproduction and protected materials.** A reviewer can install the declared NumPy dependency, run `generate(config, n, seed)` with the smoke-run settings recorded in the ZIP, and call `truth(config)` and `verify(config)`. A separate contribution ZIP provides the generator, schema, configuration, card, checks and manifest to project reviewers. Sharing permissions, concordance with the journal equations and scientific acceptance remain for review. The older Wei proposal combines random covariate-dependent censoring with stratum-specific log-time models; Lee's existing proposal targets the mean effect on a censored response and draws the instrument conditionally on an ordinal covariate. This design uses a fixed cap and computes a latent marginal quantile contrast among compliers.
