# Continuous-outcome Universal DiD under odds-ratio equi-confounding

## Research question

- **Primary domain.** `did`

Can a DiD method recover the post-period average treatment effect on the treated when the generalized odds-ratio association between treatment and the untreated potential outcome is stable across periods, even though ordinary parallel trends fails? This mechanism isolates a distributional confounding condition that is distinct from additive parallel trends. It follows the continuous-outcome simulation in Park and Tchetgen Tchetgen, with one transparent coefficient correction needed to reconcile the article's printed equations with its stated OREC/PT properties.

## Study design and data source

The source is Park and Tchetgen Tchetgen, “A Nonparametric Framework for Universal Difference-in-Differences,” JRSS-B (accepted/in press for this contribution), arXiv version 6 dated 28 March 2026. The design has independent individuals, two repeated measurements per individual, two pre-treatment covariates, a binary treatment group, and continuous outcomes. The source's simulation uses sample sizes 500, 1,000, 2,000, and 4,000 and 1,000 Monte Carlo replications per size. A local replication should create one wide row per individual, so n counts individuals and each row contains both Y0 and Y1.

The source equations, authors' claimed properties, and a direct Gaussian calculation do not agree. In Supplement A.13.1 the pre- and post-period group-shift coefficients are both printed as 0.01, while the outcome variances are 4 and 1. Those values imply unequal OREC slopes and equal untreated mean trends. To construct the behavior described by the paper and selected for D1, this proposal uses 0.04 for the pre-period group-shift coefficient, giving 0.04/4 = 0.01/1. This is an explicitly marked mathematical reconstruction, not a correction confirmed by the authors.

## DAG and identification

The source does not provide a structural equation for a latent confounder. It defines the outcome distributions conditional on the observed treatment indicator and covariates; this encodes treatment-outcome association for the untreated potential outcomes. The graph records that observed-variable dependency factorization: X1 and X2 predict treatment and both outcomes, and the conditional outcome distributions differ by treatment group. In particular, `A -> Y0` is a selection association, not a causal effect of treatment on a prior outcome. The post-period law combines selection association with a conditional treatment mean contrast of 0.5. No unreported latent-variable equation is added, and no latent variable or counterfactual outcome is supplied to methods.

- **DAG edges.** `X1 -> A, X2 -> A, X1 -> Y0, X2 -> Y0, A -> Y0, X1 -> Y1, X2 -> Y1, A -> Y1`

```mermaid
flowchart LR
    X1["X1 (baseline covariate)"] --> A["A (treatment group)"]
    X2["X2 (baseline covariate)"] --> A
    X1 --> Y0["Y0 (pre-period outcome)"]
    X2 --> Y0
    A --> Y0
    X1 --> Y1["Y1 (post-period outcome)"]
    X2 --> Y1
    A --> Y1
```

The identifying condition to test is odds-ratio equi-confounding. Let C=5+2X1+2X2 and use yR=0. The adapted Gaussian model has log generalized odds ratios 0.01*C*y in both periods. Ordinary conditional parallel trends fails: the untreated trend for controls is 0.5, while the treated group's untreated trend is 0.5-0.03*C. Because assignment probability increases with X1+X2 and E[C|A=1] is positive, the marginal untreated trend gap is nonzero as well. Other assumptions are consistency, no anticipation, no interference, and positivity for finite X.

## Variables and data-generating process

- **Variables and observed input.** Each row is one independent individual with observed columns `X1,X2,A,Y0,Y1`. Covariates and outcomes are real valued, and A is binary. Potential outcomes, error draws and reference values remain internal.
- **Draw order and scenarios.** Draw X1,X2, then treatment conditional on X, then separate Gaussian innovations for the pre-period outcome and the two post-period potential outcomes. The single registered scenario retains the adapted pre-period group coefficient 0.04. The local generator uses the supplied seed and NumPy PCG64.

### Structural equations

- **Structural parents.** `X1 -> A, X2 -> A, X1 -> Y0, X2 -> Y0, A -> Y0, X1 -> Y1, X2 -> Y1, A -> Y1`

The arrows describe the observed-variable dependence factorization explained above. For independent subjects i=1,...,n, write the complete sampling law as

```math
X_{i1},X_{i2}\overset{\mathrm{ind}}{\sim}N(0,1),\qquad
X_i=(X_{i1},X_{i2}).
```

```math
S_i=X_{i1}+X_{i2},\qquad C_i=5+2X_{i1}+2X_{i2},\qquad
\mathrm{expit}(v)=\frac{1}{1+\exp(-v)}.
```

```math
A_i\mid X_i\sim\mathrm{Bernoulli}\{\mathrm{expit}(0.1S_i)\}.
```

```math
\epsilon_{i0},\epsilon_{i10},\epsilon_{i11}
\overset{\mathrm{ind}}{\sim}N(0,1).
```

```math
Y_{i0}(0)=3+0.04C_iA_i+0.1S_i+2\epsilon_{i0},\qquad
Y_{i0}(1)=Y_{i0}(0).
```

```math
Y_{i1}(a)=3.5+0.5a+0.01C_iA_i+0.1S_i+\epsilon_{i1a},
\qquad a\in\{0,1\}.
```

```math
Y_{i0}=Y_{i0}(0),\qquad
Y_{i1}=A_iY_{i1}(1)+(1-A_i)Y_{i1}(0).
```

The treatment draw uses an independent randomization disturbance. All displayed Gaussian innovations are independent of X and that disturbance, and are independent across subjects. Independent errors for the potential outcomes complete a joint law that the paper does not specify. The table's pre-period group coefficient is the stated adaptation; the source prints 0.01. This representation preserves the existing generator, including distinct post-period errors under a=0 and a=1.

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| `i,n,a` | Subject index, sample size and potential treatment | i=1,...,n independent rows; a in {0,1}; source sample sizes 500,1000,2000,4000. |
| `X1,X2,X_i` | Baseline covariates and covariate vector | X1 and X2 are independent standard normals; X_i=(X_i1,X_i2). Graph IDs and output names omit subject subscripts. |
| `S_i,C_i` | Deterministic covariate summaries | S_i=X_i1+X_i2 and C_i=5+2X_i1+2X_i2; these are substituted functions, not additional graph nodes or output columns. |
| `expit,v` | Logistic inverse link and its real argument | expit(v)=1/(1+exp(-v)); treatment probability expit(0.1*S_i), with intercept 0 and slope 0.1. |
| `A_i` | Observed treatment group | Bernoulli conditional on X_i; one treatment-group indicator per individual. |
| `epsilon_i0,epsilon_i10,epsilon_i11,epsilon_i1a` | Outcome disturbances | Independent standard normals; epsilon_i1a selects epsilon_i10 or epsilon_i11 for a=0 or 1. Pre-period multiplier 2 gives variance 4; each post-period variance is 1. |
| `Y_i0(a),Y_i1(a)` | Potential outcomes | Pre mean 3+0.04*C_i*A_i+0.1*S_i with no anticipation; post mean 3.5+0.5*a+0.01*C_i*A_i+0.1*S_i. The internal post potentials use separate innovations. |
| `Y0,Y1` | Observed outcomes | Y0=Y_i0(0); Y1=A_i*Y_i1(1)+(1-A_i)*Y_i1(0), exported once per subject. |
| `ATT` | Primary target | E[Y_i1(1)-Y_i1(0) given A_i=1]=0.5 in outcome units; a conditional mean contrast rather than a constant individual contrast under independent potential errors. |
| `seed` | Local random-stream identifier | Supplied to NumPy PCG64; same seed, configuration, sample size and environment reproduce the local table. |

## Data-generating process and estimand

The estimand is $\mathrm{ATT}=E[Y_1(1)-Y_1(0)\mid A=1]$. The post-period conditional mean contrast is 0.5 for every individual and covariate value, so truth is exactly 0.5. Under a shared-variance normal law, the log generalized odds-ratio slope equals the treated-control mean shift divided by the variance. The adapted coefficients yield (0.04/4)*C=0.01*C pre-treatment and (0.01/1)*C=0.01*C post-treatment. By contrast, untreated conditional mean changes differ by -0.03*C between treatment groups, violating parallel trends.

The change from the source's printed 0.01 to 0.04 pre-period coefficient is recorded in the metadata, code comments, and mechanism card. Independent cross-period Gaussian errors are another explicit completion. Both choices need scientific review because the paper does not confirm either detail.

## Benchmark comparison

Use the same generated table for all methods within a replicate, with 1,000 replications at each source sample size (500, 1,000, 2,000, and 4,000). Compare the Universal DiD estimator under OREC, the standard DiD estimator under ordinary parallel trends, and an oracle Universal DiD estimator using true nuisance functions as a diagnostic benchmark. Follow the paper's three repeated cross-fitting splits and median adjustment if reproducing its estimator settings. Report bias, RMSE, empirical standard deviation, mean estimated standard error, 95% interval coverage and length, runtime, and failure rate. Count failed fits and non-finite estimates as failures; report them rather than silently removing them. These are proposed benchmark runs; this local DGP package does not run estimators or the 1,000-replicate study.

## Materials and access

The article is available at [arXiv:2212.13641v6](https://arxiv.org/abs/2212.13641v6). The local contribution directory contains the independent NumPy generator, exact truth function, analytic verification, metadata, scenario configuration, and schema. The ZIP contains the same source plus the fresh smoke-check record and hash manifest. The article PDF is not redistributed. The adaptation and arXiv sharing terms should be reviewed before public reuse.
