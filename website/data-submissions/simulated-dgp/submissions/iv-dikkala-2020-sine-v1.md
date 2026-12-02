# Structural mean contrast with a sine response and an endogenous continuous treatment

## Research question

- **Primary domain.** `iv`
- **Keywords.** Instrumental variables; Unobserved confounding; Continuous treatment; Nonlinearity; Sine response
- **Question and intended use.** Migrate the legacy sine IV design as a teaching and evaluation candidate for the mean outcome contrast between treatment levels 0.5 and 0. This preserves the original record and raw-unit adaptation; it is not an additional mechanism contribution or a completed estimator benchmark.
- **Behavior under test.** Recover a nonlinear structural response when an unobserved common cause affects treatment and outcome. The observed conditional mean given treatment differs from the intervention response, so ordinary regression adjustment on treatment alone does not recover the target.

## Study design and data source

- **Motivation and references.** Dikkala et al. (2020), [Minimax Estimation of Conditional Moment Models](https://proceedings.neurips.cc/paper/2020/hash/8fcd9e5482a62a5fa130468f4cf641ef-Abstract.html), with [supplement](https://proceedings.neurips.cc/paper/2020/file/8fcd9e5482a62a5fa130468f4cf641ef-Supplemental.pdf), Appendix J. The operational source is the [pinned author code](https://github.com/microsoft/AdversarialGMM/blob/691fbe0761ee5b40dbc4e38317946a7193186af2/mliv/dgps.py), sine function at lines 53–54 and Gaussian-location branch at lines 154–163. Preserve one instrument, one treatment, strength 0.6, and the code's standard deviations 2, 2, 0.1 and 0.1. The legacy submission omits the sample-dependent outcome centering/scaling at lines 89–95 and 163 and evaluates a scalar contrast rather than a full response surface. It is a code-based adaptation, not a literal reproduction of every paper setting.
- **Population and sampling.** Independent individuals with one Gaussian instrument Z1, real-valued treatment A and real-valued outcome Y. The unobserved Gaussian common cause is independent of the instrument. The legacy generator accepts positive integer n. Proposed evaluation uses $`n=1000`$; a generation check uses n=128. Neither setting implies that estimator comparisons have already been run.

## DAG and identification

- **Variables and causal structure.** Z1 is an observed instrument, A is treatment, Y is outcome, and X_latent is the unobserved common cause (U in the legacy code). Z1 affects A only. X_latent affects both A and Y. The two independent disturbances are excluded from the diagram and described below; X_latent is not an observed adjustment variable.
- **DAG edges.** `Z1 -> A, X_latent -> A, X_latent -> Y, A -> Y`
- **Assumptions.** Consistency and no interference; instrument independence from X_latent and outcome noise; exclusion of a direct instrument effect on Y; and a nonzero first-stage coefficient. The structural conditional moment is $\mathbb{E}[Y-h(A)\mid Z1]=0$. Recovering an unrestricted h also requires injectivity/completeness of the conditional expectation operator in the chosen function class. Here the nondegenerate Gaussian location first stage supplies the usual Gaussian completeness setting; use the continuous response version for point evaluation. This is not a binary-treatment LATE design and does not invoke monotonic compliance.

```mermaid
flowchart LR
  Z1["Z1 (instrument)"] --> A["A (continuous treatment)"]
  X_latent["X_latent (unobserved common cause)"] --> A
  X_latent --> Y["Y (outcome)"]
  A --> Y
```

## Variables and data-generating process

- **Variables and observed input.** One row per individual with real-valued columns Z1, P and Y exported by the legacy generator. In this proposal, A denotes the source column P; this is a notation mapping only. X_latent and the disturbances remain internal. Methods receive only observed columns, their roles and the intervention levels; no true structural response or latent variable is supplied as an input column.
- **Draw order and scenarios.** Independently draw Z1, X_latent and the two disturbances, then compute A and Y. The single `code_scale_alpha06_raw` setting fixes the first-stage instrument coefficient at 0.6. Intervention levels 0 and 0.5 specify the contrast for scoring. All coefficients are fixed across datasets; there is no sample normalization. The covariance between treatment and structural outcome error is induced by their shared X_latent.

### Structural equations

- **Structural parents.** `Z1 -> A, X_latent -> A, X_latent -> Y, A -> Y`

```math
\begin{aligned}
Z1_i&\sim N(0,4),\quad X_{\mathrm{latent},i}\sim N(0,4),\\
\epsilon_{A,i}&\sim N(0,0.01),\quad \epsilon_{Y,i}\sim N(0,0.01),\\
A_i&=0.6Z1_i+0.4X_{\mathrm{latent},i}+\epsilon_{A,i},\\
h(a)&=\sin(a),\quad Y_i=\sin(A_i)+X_{\mathrm{latent},i}+\epsilon_{Y,i},\\
Y_i(a)&=\sin(a)+X_{\mathrm{latent},i}+\epsilon_{Y,i},\quad m(a)=\mathbb{E}[Y_i(a)]=\sin(a).
\end{aligned}
```

All four exogenous draws are mutually independent and independent across individuals; the second argument of each Normal law above is its variance.

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`i,n`$ | Individual index and sample size | $`i=1,\ldots,n`$; n is a positive integer, with 1000 proposed for evaluation. |
| $`Z1_i`$ | Observed instrument | Mean 0, standard deviation 2; column Z1. |
| $`X_{\mathrm{latent},i}`$ | Unobserved common cause | Mean 0, standard deviation 2; named U in the archived generator; not exported. |
| $`\epsilon_{A,i},\epsilon_{Y,i}`$ | Independent disturbances | Each has mean 0 and standard deviation 0.1; code names delta and zeta. |
| $`A_i,a`$ | Observed treatment and intervention level | Real-valued source column P, denoted A in this proposal; first-stage coefficients 0.6 and 0.4. |
| $`h(a),m(a)`$ | Structural response and marginal intervention mean | Both equal $`\sin(a)`$ for this centered additive-error model. |
| $`Y_i,Y_i(a)`$ | Observed and potential outcomes | Explicit equations above; only observed Y is exported. |
| $`a_L,a_H`$ | Contrast endpoints | $`a_L=0`$, $`a_H=0.5`$, inherited from the legacy config. |
| $`\theta`$ | Target contrast | $`m(a_H)-m(a_L)`$ on the raw outcome scale. |

## Data-generating process and estimand

- **Estimand.** Structural mean contrast: $`\theta=\mathbb{E}[Y(0.5)-Y(0)]=m(0.5)-m(0)`$. It is a scalar intervention contrast on the unstandardized outcome scale, not an observed conditional-mean difference or a constant linear slope.
- **Truth check.** The centered common cause and noise cancel in expectation, giving $`\theta=\sin(0.5)-\sin(0)=0.479425538604203`$. Check independently by integrating cosine over [0,0.5]. Also check the instrument moment: $`Y-\sin(A)=X_{\mathrm{latent}}+\epsilon_Y`$ has conditional mean zero given Z1. This public legacy contrast is a teaching reference, not a new protected test truth.

## Benchmark comparison

- **Output and comparator.** Proposed comparison: estimate the scalar contrast with a regularized sieve IV estimator, using treatment-basis functions instrumented by functions of Z1. Include linear 2SLS as an explicitly misspecified comparator, not as a valid estimator of an arbitrary nonlinear contrast. All methods use the same observed columns and endpoint queries; tuning must not use oracle h or X_latent.
- **Scoring and replication.** Proposed, unexecuted plan: 1000 independent datasets at n=1000, with seeds fixed in advance and paired datasets across methods. Report bias, RMSE and failure rate. If 95% intervals are supplied, report coverage, mean interval length, valid-run counts and Monte Carlo uncertainty; include all attempts in failure summaries. This evaluation plan is an editorial addition and is not claimed to have been executed in the legacy package.
 For point-estimation metrics, use finite returned estimates and report their denominator; count missing, nonfinite or errored estimates as failures out of all 1000 attempts. For intervals, count invalid or missing intervals separately and report coverage and length over valid intervals with that denominator. Do not silently exclude failures or pool scenarios.

## Materials and access

- **Public materials.** Preserve links to the [legacy draft](../../../../dgp-submissions/registry/drafts/iv-dikkala-2020-sine-v1.md), [JSON record](../../../../dgp-submissions/registry/drafts/iv-dikkala-2020-sine-v1.json), [generator](../../../../dgp-submissions/registry/generators/iv-dikkala-2020-sine-v1.py) and [original ZIP](../../../../dgp-submissions/incoming/contributions.zip). The relevant archive prefix is `contributions/iv-dikkala-2020-sine-v1/`. The pinned author repository declares the MIT license; this proposal links to it without redistributing its code or the paper. Original attribution and legacy review status remain applicable.
- **Reproduction and protected materials.** In an isolated Python/NumPy working directory, read config.json under the archive prefix, select `scenarios["code_scale_alpha06_raw"]`, call `generator.generate(config,n=128,seed=1729)` and `truth.truth(config)`, then compare against the analytic expression above. Record software versions; do not normalize the returned Y. Formal scientific acceptance and estimator-performance evaluation remain pending. Future held-out run seeds, generated tables and scoring references belong in a separate private review channel.


**Migration reproduction check (2026-12-01).** All 1 archived scenario entries mapped to this proposal were rerun at n=128, seeds 1729 and 1730, using reviewed generator/truth code in separate temporary directories with a cleared environment and no credentials. Checks passed for observed-only schema, finite values, row counts, same-seed reproduction, different-seed change, unchanged configurations and agreement with the archived target values. Python 3.12.5, NumPy 2.5.5 and SciPy 1.18.1 were available; exact runtime versions and file hashes are retained in the migration evidence. No archived verify.py, author estimator or coverage experiment was executed. These checks are not independent-person scientific acceptance.
