# Tian et al.: Binary CATE under sparse nonlinear treatment interactions

## Research question

- **Primary domain.** cate
- **Keywords.** Binary outcome; High dimensionality; Randomized treatment; Effect heterogeneity; Nonlinearity; Correlated covariates
- **Question and intended use.** Can estimators recover the conditional event-probability difference at a fixed profile in a high-dimensional randomized study with a nonlinear latent response? Candidate for evaluation.
- **Behavior under test.** Sparse signed-treatment interactions, a squared baseline and a Gaussian threshold produce a nonlinear risk difference; baseline strength affects the risk contrast even with an unchanged signed-treatment coefficient. Correlated predictors and p greater than n challenge regularization. No high-dimensional confounding is present.

## Study design and data source

- **Motivation and references.** [Tian et al. (2014), JASA 109(508), 1517–1532](https://doi.org/10.1080/01621459.2014.951443); [PMC4338439 author manuscript](https://pmc.ncbi.nlm.nih.gov/articles/PMC4338439/), Section 3.2, Equation (12), referring to Section 3.1 Settings 1–4; [March 8, 2014 author PDF](https://tibshirani.su.domains/ftp/JASA.complete-new.pdf), p.24 Equation (13), pp.21–22 parameters. Section 3.2 explicitly inherits the four settings from Section 3.1. Direct PMC access encountered a CAPTCHA; the indexed manuscript supplies Eq. (12) and its inheritance statement, cross-checked against the earlier author's PDF. The numbered settings specify $`\rho=1/3`$ for correlated cases, whereas published result tables label them 0.5; use the prose settings, pending confirmation. Unlisted baseline coefficients are interpreted as zero, not explicitly enumerated by the source. The fixed profile, scalar scoring and treatment recoding are adaptations. Gaussian common-factor draws implement the source covariance; author RNG, exact PMC PDF page, separate publisher supplement and experiment commit remain missing.
- **Population and sampling.** Synthetic randomized-trial population, independent individuals, no interference. Source $`n=100`$ and $`p=50`$ or 1000. This contribution fixes $`p=1000`$ so all four settings share an identical observation schema; the $`p=50`$ branch is outside this version, not a new family. Local smoke test $`n=128`$ per setting.

## DAG and identification

- **Variables and causal structure.** X is the vector of observed baseline covariates X1 through X1000; X1 through X10 affect the latent response. A is randomized independently of X. Y is the binary outcome. T is a deterministic recoding of A and L is an unobserved continuous score, both internal; substantive arrows represent their contracted paths. Disturbances appear in the equations. The graph applies to all four settings. Within-vector covariance does not imply arrows between covariates.
- **DAG edges.** `X -> Y, A -> Y`
- **Assumptions.** Consistency, randomized treatment independent of potential outcomes and covariates, positivity (0.5 in each arm), independent individuals and no interference. Outcome innovation independent of X and A. No intentional violation of identification assumptions. Using one shared outcome innovation to define both potential outcomes is an implementation choice irrelevant to the marginal conditional risk contrast.

## Variables and data-generating process

- **Variables and observed input.** One row per individual with X1 through X1000 (real-valued), A and Y (binary), totaling 1002 columns. The common factor, coordinate and outcome innovations, T, L, arm probabilities and truth are not learner inputs. Inactive covariates may correlate with active coordinates.
- **Draw order and scenarios.** For each independent row, draw common and coordinate normal innovations, form X, randomize A, recode T, draw the outcome innovation, compute the latent score and threshold it. Settings 1–4 vary the baseline denominator k and the common off-diagonal covariance rho. The table gives the setting pairs. No random coefficients. Each table has a local RNG. Same fixed profile across all settings; exact profile and seeds supplied privately.

| Source setting | Baseline denominator k | Off-diagonal covariance rho |
| --- | ---: | ---: |
| 1 | 6 | 0 |
| 2 | 6 | 1/3 |
| 3 | 3 | 0 |
| 4 | 3 | 1/3 |

### Structural equations

- **Structural parents.** `X -> Y, A -> Y`

$$
\epsilon_{C,i}\sim N(0,1),\quad \epsilon_{X,ij}\sim N(0,1).
$$

$$
X_{ij}=\sqrt{\rho}\epsilon_{C,i}+\sqrt{1-\rho}\epsilon_{X,ij},\quad j=1,\ldots,p.
$$

$$
A_i\sim B(1,0.5),\quad T_i=2A_i-1.
$$

$$
b(x)=(2+x_3+x_4+x_5+x_6+x_7+x_8+x_9+x_{10})^2/(4k).
$$

$$
g(x)=0.4+0.8(x_1-x_2+x_3-x_4+x_1x_2).
$$

$$
\epsilon_{Y,i}\sim N(0,1).
$$

$$
L_i=b(X_i)+T_i g(X_i)+\sqrt{2}\epsilon_{Y,i}.
$$

$$
Y_i=I(L_i\geq 0).
$$

$$
\mu_1(x)=\Phi((b(x)+g(x))/\sqrt{2}).
$$

$$
\mu_0(x)=\Phi((b(x)-g(x))/\sqrt{2}).
$$

All primitive Gaussian innovations and randomized treatment draws are independent within and across rows, except that a single common innovation is reused across coordinates of each row. The common factor represents covariance within the vector X, not confounding. T and L are internal transformations; the DAG contracts them into the substantive edges. The binary response uses a Gaussian threshold, not a logistic link. Each setting is fixed throughout a table.

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $i$, $j$ | Individual and coordinate indices | $i=1,\ldots,n$; $j=1,\ldots,p$. |
| $n$, $p$ | Table size and baseline dimension | Source $`n=100`$ and $`p=50`$ or 1000. Fixed schema uses $`p=1000`$ in all four settings; smoke check $`n=128`$. |
| $N(m,v)$, $B(m,q)$ | Distribution notation | Normal with mean m and variance v; binomial with trial count m and success probability q. |
| $\epsilon_{C,i}$ | Common Gaussian innovation | Independent $N(0,1)$ per row; internal only. |
| $\epsilon_{X,ij}$ | Coordinate innovation | Independent $N(0,1)$ per row and coordinate; internal only. |
| $\rho$ | Common off-diagonal covariance | 0 in Settings 1 and 3; 1/3 in Settings 2 and 4, following Section 3.1 prose. |
| $X_i$, $X_{ij}$, $x$, $x_j$ | Observed baseline vector, coordinate, realized profile | X1 through X1000, real-valued; variance 1 per coordinate, covariance rho between distinct coordinates. |
| $A_i$, $a$ | Observed treatment and intervention | $B(1,0.5)$ independently of X; 0 or 1. |
| $T_i$ | Source signed treatment | $2A_i-1$; internal recoding. |
| $k$ | Baseline scale denominator | 6 in Settings 1 and 2, 3 in Settings 3 and 4. Source intercept $1/\sqrt{k}$ and coefficient $1/(2\sqrt{k})$ on X3 through X10. Other baseline coefficients interpreted as zero pending author-code confirmation. |
| $b(x)$ | Squared baseline | $(2+x_3+x_4+x_5+x_6+x_7+x_8+x_9+x_{10})^2/(4k)$. |
| $g(x)$ | Signed-treatment coefficient | $0.4+0.8(x_1-x_2+x_3-x_4+x_1x_2)$. |
| $\epsilon_{Y,i}$ | Outcome innovation | Independent $N(0,1)$; source noise scale $\sqrt{2}$. |
| $L_i$ | Latent continuous score | $b(X_i)+T_i g(X_i)+\sqrt{2}\epsilon_{Y,i}$; not observed. |
| $I(c)$ | Indicator | One if condition c holds, zero otherwise. |
| $Y_i$ | Observed binary outcome | $I(L_i\geq 0)$; 0 or 1, dimensionless. |
| $\Phi(t)$ | Standard normal CDF | $P(G\leq t)$ for $G\sim N(0,1)$; deterministic function, not an extra draw. |
| $\mu_1(x)$ | Treated event probability | $\Phi(((2+x_3+x_4+x_5+x_6+x_7+x_8+x_9+x_{10})^2/(4k)+0.4+0.8(x_1-x_2+x_3-x_4+x_1x_2))/\sqrt{2})$. |
| $\mu_0(x)$ | Control event probability | $\Phi(((2+x_3+x_4+x_5+x_6+x_7+x_8+x_9+x_{10})^2/(4k)-0.4-0.8(x_1-x_2+x_3-x_4+x_1x_2))/\sqrt{2})$. |
| $Y(a)$ | Potential binary outcome | Replace A by a and T by $2a-1$ before applying the threshold. |
| $x^*$ | Fixed evaluation profile | Finite vector of length 1000; benchmark adaptation, shared with methods at evaluation and available privately to reviewers. |
| $\tau(x)$ | Risk-difference CATE | $\Phi((b(x)+g(x))/\sqrt{2})-\Phi((b(x)-g(x))/\sqrt{2})$. |

## Data-generating process and estimand

- **Estimand.** CATE (conditional average treatment effect), $`\tau(x^*)=E[Y(1)-Y(0)\mid X=x^*]`$, equivalently $`P(Y(1)=1\mid X=x^*)-P(Y(0)=1\mid X=x^*)`$. Contrast $`A=1`$ versus $`A=0`$, or source $`T=+1`$ versus $`T=-1`$, for the synthetic population at the shared fixed profile. Units are probability difference, not log odds or latent-score difference. Randomization identifies this contrast using conditional observed arm probabilities.
- **Truth check.** Normal symmetry gives the arm CDFs above. Subtract the control probability from the treated probability. The private implementation evaluates the CDF using erfc, checks an alternative tail expression, and verifies using independent Simpson integration of the standard normal density between the standardized control and treated means (4096 and 8192 panels). Zero and negative effects, changes in baseline-only variables, inactive-coordinate invariance, covariance identity and 32-row threshold replay are checked. Numerical error estimates are diagnostics, not uniform error bounds. The routes share the source equations and configuration; replay also shares RNG and draw order. No independent human reproduction claimed.

## Benchmark comparison

- **Output and comparator.** Return one scalar risk-difference CATE at the shared query. Proposed comparator: ridge regression of the modified outcome $2(2A_i-1)Y_i$ on all measured covariates, with training-only standardization, unpenalized intercept and five-fold cross-validation over penalties 0.01, 0.1, 1, 10 and 100 by validation squared error. Constant columns are mapped to zero; ties favor larger penalty. Randomization makes the conditional mean of the modified outcome equal to CATE even for binary Y. Clip the final prediction to the valid range [-1,1]. This is a new baseline, not a replication of the paper's rank-score comparison. All methods receive the same observed table and query, no oracle feature selection.
- **Scoring and replication.** Proposed, not run: 500 attempted independent tables per scenario at $`n=100`$, four scenarios weighted equally. Derive distinct deterministic seeds from a private master seed and scenario/replicate indices; share tables across methods. Report per-scenario and equally weighted bias and RMSE (average squared errors before square root), with finite successful estimates as denominators and failures separately counted. Report nominal 95% interval coverage and mean length among valid intervals for methods returning intervals; also report all-attempt coverage treating missing/invalid intervals as noncoverage. No retries or silent exclusions; metrics undefined if no valid estimates. The source rank-based analysis is not being reproduced.

## Materials and access

- **Public materials.** [Tian et al. (2014), JASA 109(508), 1517–1532](https://doi.org/10.1080/01621459.2014.951443); [PMC4338439 author manuscript](https://pmc.ncbi.nlm.nih.gov/articles/PMC4338439/), Section 3.2, Equation (12), referring to Section 3.1 Settings 1–4; [March 8, 2014 author PDF](https://tibshirani.su.domains/ftp/JASA.complete-new.pdf), p.24 Equation (13), pp.21–22 parameters. Link only; no paper PDF, original code or patient data redistributed. Permission and separate supplement still require confirmation.
- **Reproduction and protected materials.** Private ZIP `cate-tian-2014-binary-v1.zip` includes collection.json, card.md, config.json, schema.csv, generator.py, truth.py, verify.py, requirements.txt, check evidence and SHA-256 manifest. After reviewing local code, extract into `contributions/cate-tian-2014-binary-v1` in the student collection tool and run `python collect.py check contributions/cate-tian-2014-binary-v1 --run --n 128 --seed PRIVATE_CHECK_SEED`, substituting the seed in the private report. Python 3.10+ standard library only; actual runtime recorded in the report. All four scenarios passed. Exact query, scenario truths, seeds and generated sample evidence reserved for private review. Scientific acceptance, deduplication, omitted baseline coefficient interpretation, correlation discrepancy, separate supplement, author commit and sharing rights remain pending.
