# Dukes Setting 1: Nonlinear Confounding and Homogeneous Treatment Effect

## Research question

- **Primary domain.** cate
- **Keywords.** Confounding; Homogeneous treatment effect; Nonlinear propensity; Nonadditive baseline; Bounded overlap
- **Question and intended use.** Can an estimator recover a constant conditional treatment effect despite nonlinear treatment selection and a nonlinear outcome baseline? Candidate for evaluation.
- **Behavior under test.** Adjust for confounding without inventing effect modification; distinguish prognostic variation from causal effect variation.

## Study design and data source

- **Motivation and references.** [Dukes, Stensrud, Brioschi and Hudson (2026), Nonparametric Tests of Treatment Effect Homogeneity for Policy-Makers](https://doi.org/10.1080/01621459.2026.2670746), JASA; [arXiv:2410.00985v4 (4 April 2026)](https://arxiv.org/pdf/2410.00985v4), Section 6.1, pp.21–23, Setting 1; Section 2.1, p.5. Preserve the three-covariate mechanism, not Appendix C.2's five-dimensional setting. Adapt the original heterogeneity-testing study to a fixed full-profile CATE; its X3-only CATE is identical in this setting. Author code commit and separate publisher supplement are missing. Related homogeneous-effect designs require mechanism-level deduplication.
- **Population and sampling.** Independent synthetic individuals, one row per person, no interference; all four source sample sizes 250, 500, 1000 and 2000. The original 1000 replicates and 0.05-level tests are not run here.

## DAG and identification

- **Variables and causal structure.** X1 and X2 are observed confounders; X3 is prognostic only. A is binary treatment and Y continuous outcome. All scenarios share this DAG; disturbances are in equations.
- **DAG edges.** `X1 -> A, X2 -> A, X1 -> Y, X2 -> Y, X3 -> Y, A -> Y`
- **Assumptions.** Consistency, conditional exchangeability given X, positivity (propensity between L(-3/8) and L(3/8)), independent units and no interference.

## Variables and data-generating process

- **Variables and observed input.** X1, X2, X3 in [-1,1], A in 0 or 1, Y real-valued in simulated outcome units. One row per individual, five observed columns plus a separately supplied query. No oracle, latent noise, or effect labels in the table.
- **Draw order and scenarios.** Draw independent X coordinates, compute propensity, draw A, compute baseline and constant effect, draw independent normal noise, compute Y. The four scenarios use nominal sample sizes of 250, 500, 1,000 and 2,000. They share the same three-covariate law, constant treatment effect of 3/4, outcome noise standard deviation of 3 and fixed query. The 128-row smoke check is a software check.

### Structural equations

- **Structural parents.** `X1 -> A, X2 -> A, X1 -> Y, X2 -> Y, X3 -> Y, A -> Y`

$$
X_{ij}\sim U(-1,1),\quad i=1,\ldots,n,\quad j=1,2,3.
$$

$$
L(t)=1/(1+\exp(-t)).
$$

$$
e(x)=L(x_1/8+\sin(\pi x_2)/4).
$$

$$
A_i\mid X_i\sim B(1,e(X_i)).
$$

$$
h(x)=x_1+L((x_2+x_3)/2).
$$

$$
\gamma(x_3)=3/4.
$$

$$
\epsilon_{Y,i}\sim N(0,9).
$$

$$
Y_i=h(X_i)+A_i\gamma(X_{i3})+\epsilon_{Y,i}.
$$

$$
\mu_0(x)=x_1+L((x_2+x_3)/2).
$$

$$
\mu_1(x)=x_1+L((x_2+x_3)/2)+3/4.
$$

Coordinates are independent within and across rows. Draw treatment conditionally on X using an independent uniform innovation; outcome noise is independent of X and A. Shared noise for potential outcomes is an implementation choice. No clipping or additional effect modifiers. Exact query and seeds are private.

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $i$, $j$ | Individual and coordinate indices | $i=1,\ldots,n$; $j=1,2,3$. |
| $n$, $p$ | Sample size and dimension | Source $`n=250`$, 500, 1000, 2000; $`p=3`$; all four sample sizes implemented. |
| $X_i$, $X_{ij}$ | Baseline vector and component | Three independent U(-1,1) draws; columns X1, X2, X3. |
| $x$, $x_j$, $t$ | Covariate profile, coordinate and scalar function argument | Profile in the three-dimensional cube [-1,1]; t is a real number. |
| $U$, $B$, $N$ | Distributions | Uniform (lower, upper), binomial (trials, probability), normal (mean, variance). |
| $L(t)$ | Logistic link | $1/(1+\exp(-t))$. |
| $\pi$ | Circle constant | Mathematical constant in the sine function. |
| $e(x)$ | Propensity | $1/(1+\exp(-(x_1/8+\sin(\pi x_2)/4)))$; source coefficients 1/8 and 1/4. |
| $A_i$, $a$ | Treatment and intervention | Observed A; levels 0 and 1; conditional B(1,e(X)). |
| $h(x)$ | Baseline response | $x_1+1/(1+\exp(-(x_2+x_3)/2))$; source coefficient 1/2. |
| $\gamma(x_3)$ | Effect function | Source Setting 1 constant 3/4, no effect modification. |
| $\epsilon_{Y,i}$ | Outcome innovation | Independent $`N(0,9)`$, standard deviation 3, variance 9; unobserved. |
| $Y_i$ | Continuous outcome | $x_1+L((x_2+x_3)/2)+3A_i/4+\epsilon_{Y,i}$ evaluated at the unit's X; observed Y. |
| $\mu_0(x)$ | Control arm mean | $x_1+1/(1+\exp(-(x_2+x_3)/2))$. |
| $\mu_1(x)$ | Treated arm mean | $x_1+1/(1+\exp(-(x_2+x_3)/2))+3/4$. |
| $Y(a)$ | Potential outcome | $h(X)+a\gamma(X_3)+\epsilon_Y$ under intervention $`A=a`$. |
| $x^*$ | Fixed query profile | Exact coordinates private; in the three-dimensional support. |
| $E$, $\tau(x)$ | Expectation and conditional effect | Synthetic population expectation; $\tau(x)=\mu_1(x)-\mu_0(x)$. |

Total dimension 3, active dimension 3, confounding dimension 2, CATE dimension 0. Not high-dimensional. The sine and logistic links are nonlinear; the baseline logistic of the sum of X2 and X3 is nonadditive (functional interaction), but no treatment-covariate interaction or effect modification exists. Interaction tag convention is pending review.

## Data-generating process and estimand

- **Estimand.** CATE (conditional average treatment effect), $`\tau(x^*)=E[Y(1)-Y(0)\mid X=x^*]`$, treated minus control in outcome units at a fixed profile in the synthetic population, with no time index. Identified by the conditional arm mean contrast under the stated assumptions.
- **Truth check.** Subtract the two arm means; the shared baseline and zero-mean noise cancel. Exact rational arithmetic gives the constant source effect. Independently evaluate both arm means in Decimal at several profiles, check a zero-path diagnostic and propensity symmetry/bounds, and replay 32 rows with an equivalent hyperbolic tangent link. Replay shares RNG and draw order, and all routes share scientific equations/configuration. Exact query, computed truth records and seeds are private; the source effect coefficient itself is public.

## Benchmark comparison

- **Output and comparator.** Scalar CATE at a common query. Proposed baseline: separate ordinary least squares regressions by treatment arm on intercept and all three covariates, predict at query and subtract control from treated. This is a working-model comparator, not the source's homogeneity tests. Same observed table and query for all methods; no oracle inputs.
- **Scoring and replication.** Plan 1000 attempted independent replicates per sample-size scenario (source replication count), equal scenario weights; distinct private seeds and common tables across methods. Report bias and RMSE among finite estimates and failure rates with denominators. For interval methods, nominal 95% coverage and mean length among valid intervals, plus all-attempt coverage counting invalid/missing intervals as noncoverage. Singular fits or nonfinite outputs count as failures; no silent exclusions or retries. No benchmark runs performed.

## Materials and access

- **Public materials.** [Dukes, Stensrud, Brioschi and Hudson (2026), Nonparametric Tests of Treatment Effect Homogeneity for Policy-Makers](https://doi.org/10.1080/01621459.2026.2670746), JASA; [arXiv:2410.00985v4 (4 April 2026)](https://arxiv.org/pdf/2410.00985v4), Section 6.1, pp.21–23, Setting 1; Section 2.1, p.5. Cite and link only; no source PDF or author code redistributed. Sharing terms pending maintainer review.
- **Reproduction and protected materials.** Private archive `cate-dukes-2026-s1-v1.zip` contains eight core files, exact configuration/query, generator, truth, verification, check evidence and SHA-256 manifest. Run `python collect.py check contributions/cate-dukes-2026-s1-v1 --run --n 128 --seed <private-check-seed>` in the supplied student toolkit with the private seed. Author code commit and publisher supplement remain missing; scientific review, family deduplication and sharing permission pending. No large evaluation tables or benchmark seed schedule generated.
