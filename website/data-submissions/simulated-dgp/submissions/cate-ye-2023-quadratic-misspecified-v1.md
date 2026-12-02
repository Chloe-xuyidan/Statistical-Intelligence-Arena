# Ye-Shao-Yi-Zhao (2023) setting 2: quadratic-in-U effect with a misspecified working model

## Research question

- **Primary domain.** `cate`
- **Keywords.** Fixed-query effect; Treatment heterogeneity; Simulation
- **Question and intended use.** Recover the scalar conditional treatment effect specified below. This migrates legacy `cate-ye-2023-quadratic-misspecified-v1` as an evaluation candidate, without claiming scientific acceptance.
- **Behavior under test.** Conditional average treatment effect at the declared query points for the arm-2 versus arm-1 contrast; affine in U and W with a small negative quadratic term in U, so the surface is curved but close to linear over the bulk of the covariate law.

## Study design and data source

- **Motivation and references.** Ye, T., Shao, J., Yi, Y. and Zhao, Q. (2023). Toward better practice of covariate adjustment in analyzing randomized clinical trials. Journal of the American Statistical Association 118(544), 2370-2382. DOI: 10.1080/01621459.2022.2049278. [Source](https://arxiv.org/abs/2009.11828). Legacy source locator: Section 4.1 'Simulation results', equation (21) on PDF p.24 ('$`Y(2)=-1.3+Y(1)-0.5(U-\mu_U)-0.01(U^2-\mu_{U2})+0.3(W-\mu_W)`$'), with the sentence 'a quadratic term $`U^2-\mu_{U2}`$ appears in the data generating process (21) but is not adjusted by ANCOVA or ANHECOVA' on the same page. arXiv:2009.11828v2 (13 Jul 2021), 62-page author manuscript.
- **Population and sampling.** Independent individuals under the specified covariate law; dimension 2. A proposed evaluation uses $`n=1000`$; $`n=128`$ is the reproducibility check size. Neither is a newly completed estimator experiment.

**Legacy adaptations (retained).**

- Three arms reduced to two: only the arm-2 versus arm-1 contrast is kept, so the registered target is the binary-treatment CATE of that contrast. The surface is exactly the increment in equation (21).
- Y(1) in the source is the observed placebo-arm response of 481 real patients and is not distributed with the paper; this package replaces it with independent $`N(0,1)`$ noise, which changes the original response law and sets the paper's $`\beta_1=-0.240`$ to 0. Declared deviation.
- (U,W) are drawn as independent standard normals, with the paper's centring constants set to $`\mu_U=\mu_W=0`$ and $`\mu_{U2}=E[U^2]=1`$.
- The source runs simple randomisation, stratified permuted blocks and Pocock-Simon minimisation with allocation 1:1:1 or 1:2:2 over three arms; this package uses simple randomisation with two arms at 1:1, so $`e=0.5`$.
- The source draws a random sample of $`n=200`$ or 400 from the 481 subjects; no resampling of real subjects occurs here.

## DAG and identification

- **Variables and causal structure.** X is the full observed baseline vector, A binary treatment and Y observed outcome. Independent disturbances appear in equations only. Indexed covariate notation in extraction metadata does not designate hidden confounders. For the diagram $`X=(X_1,X_2)=(U,W)`$; equations retain U,W to match the original exported columns. Both are observed, independent standard normal covariates. The legacy arm labels 1 and 2 correspond to $`A=0`$ and $`A=1`$ respectively. Noise is independent $`N(0,1)`$; $`\mu_U=\mu_W=0`$ and $`\mu_{U2}=1`$.
- **DAG edges.** `X -> Y, A -> Y`
- **Assumptions.** Consistency, no interference, independent sampling, conditional exchangeability given the full X, and positive probability of both arms on the covariate support. Continuous response functions define the conditional version at the fixed query.

```mermaid
flowchart LR
  X["X (observed covariates)"]
  A["A (treatment)"]
  Y["Y (outcome)"]
  X --> Y
  A --> Y
```

## Variables and data-generating process

- **Variables and observed input.** One row per individual; columns U, W, A, Y. Only observed columns and the query are supplied to estimators; no oracle effects or nuisance values.
- **Draw order and scenarios.** Draw independent covariates per unit, then independent assignment uniforms to generate A conditional on X, then independent Gaussian errors. Retain scenario `original` with `{"tau_scale": 1.0, "noise_scale": 1.0}`. Parameters are fixed across units and datasets, not randomly redrawn.

### Structural equations

- **Structural parents.** `X -> Y, A -> Y`

```math
\begin{aligned}
X_{ij}&\overset{\mathrm{iid}}{\sim}N(0,1),\quad i=1,\ldots,n,\quad j=1,\ldots,2,\\
e(x)&=1/2,\quad A_i\mid X_i\sim\mathrm{Bernoulli}(e(X_i)),\\
b(x)&=0,\quad\tau(x)=-1.3-0.5x_1-0.01(x_1^2-1)+0.3x_2,\\
\epsilon_i&\overset{\mathrm{iid}}{\sim}N(0,1),\quad\epsilon_i\perp(X_i,A_i),\\
\mu_0(x)&=0,\\
\mu_1(x)&=0+-1.3-0.5x_1-0.01(x_1^2-1)+0.3x_2,\\
Y_i&=b(X_i)+A_i\tau(X_i)+\epsilon_i.\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $i,j,n$ | Individual, coordinate, sample size | i=1,...,n; j=1,...,2; $`n=128`$ check, $`n=1000`$ proposed evaluation. |
| $X_i,x$ | Observed covariate vector and its argument | 2 independent coordinates with the law above; Xj maps to column Xj. |
| $A_i,Y_i$ | Treatment and observed response | Binary assignment and real outcome, generated in the order above. |
| $e,b,\tau$ | Propensity, control mean, conditional effect | Fully expanded equations above; all coefficients fixed, no random coefficients. |
| $\epsilon_i$ | Independent outcome disturbance | Unit Gaussian variance; independent across units, covariates and assignment. |
| $\mu_0,\mu_1$ | Conditional arm means | Expanded above; their difference is the CATE. |
| `tau_scale`, `noise_scale` | Legacy effect and noise scales | Both fixed at 1 in original; already substituted in all equations. |
| $x_\star$ | Primary fixed query | `{"U": 0.5, "W": 0.5}` inherited from truth.py/config.json. |

Here $X_1=U$ and $X_2=W$ are notation aliases for the original exported columns. The equations use binary intervention labels: source arm 1 corresponds to $`A=0`$ and source arm 2 to $`A=1`$. Centering constants in the original formula are $\mu_U=\mu_W=0$, $\mu_{U^2}=1$, and the linear design uses $\zeta=1$.

## Data-generating process and estimand

- **Estimand.** CATE: $\tau(x_\star)=E[Y(1)-Y(0)\mid X=x_\star]$ on the additive scale, where potential outcomes here use binary A labels. In the Ye source notation this is arm 2 minus arm 1.
- **Truth check.** Evaluate the declared effect function at the fixed primary query. Legacy reported value: -1.3925. This is an analytic reference, not an estimate from a generated sample. The ZIP truth.py supplies the exact primary query; secondary queries are diagnostics, not separate contributions. These are legacy documented settings, not protected future evaluation truths.

## Benchmark comparison

- **Output and comparator.** Proposed, not executed: scalar fixed-query CATE from a flexible T-learner versus an R-learner with identical observed inputs and query.
- **Scoring and replication.** Proposed 1000 independent datasets of $`n=1000`$, paired across methods, with bias and RMSE on finite estimates and their denominator. Count errors/missing/nonfinite estimates as failures out of all attempts. For nominal 95% intervals report coverage, mean length and valid-interval count, separately reporting invalid/missing intervals. Report Monte Carlo uncertainty for coverage; no performance results are claimed.

## Materials and access

- **Public materials.** [Legacy draft](../../../../dgp-submissions/registry/drafts/cate-ye-2023-quadratic-misspecified-v1.md), [raw record](../../../../dgp-submissions/registry/drafts/cate-ye-2023-quadratic-misspecified-v1.json), [generator](../../../../dgp-submissions/registry/generators/cate-ye-2023-quadratic-misspecified-v1.py), [archive](../../../../dgp-submissions/incoming/cate-ye-2023-quadratic-misspecified-v1.zip). Existing attribution and access terms remain; migration grants no additional third-party redistribution rights.
- **Reproduction and protected materials.** In an isolated credential-free environment with Python and NumPy, inspect `generator.py`, truth.py and config.json in the archive. Select config.json scenario `original`, pass its parameter mapping to `generator.generate(config,n=128,seed=1729)` and `truth.truth(config)`; check observed column lengths, finite values, binary A and the analytic primary effect. Record Python/NumPy versions. A credential-free temporary-directory interface check with $`n=128`$ and seed=1729 passed during migration (column lengths, finite values, binary A and truth call). Benchmark fitting is not performed. Future held-out seeds and scoring truths require separate private review.
