# Qin and Zhang 2008 linear DiD mechanism with empirical-likelihood balance

## Research question

- **Primary domain.** `did`

Can a DiD estimator use covariate information observed on the full sample to improve estimation of the average treatment effect on the treated when treatment selection depends on baseline outcomes and covariates? This proposal uses the linear simulation mechanism in Qin and Zhang (2008), Section 4, and focuses on the behavior of empirical-likelihood balance constraints under increasingly strong selection.

## Study design and data source

The source is Jing Qin and Biao Zhang, “Empirical-likelihood-based difference-in-differences estimators,” *Journal of the Royal Statistical Society: Series B*, 70(2), 329–349 (2008), [DOI: 10.1111/j.1467-9868.2007.00638.x](https://doi.org/10.1111/j.1467-9868.2007.00638.x). The relevant equations are in Section 2, equations (2.1)–(2.3), Section 3, assumption (3.1), and Section 4, model 1 and its Tables 1–2 footnotes.

Each iid individual has baseline covariates `X=(Y_pre,X_tilde)`, treatment status `D`, and two repeated outcomes `Y_pre,Y_post`. The source settings are `X_tilde~N(0,1)`, `Y_pre|X_tilde=x~N(1+0.6x,1)`, and `logit P(D=1|X)=1+beta1*Y_pre+beta2*X_tilde`. Use slope pairs `(0.1,0.1)`, `(0.2,0.2)`, and `(0.5,0.5)` to represent weak, moderate, and stronger selection. The source reports `n=500` and `n=1000`, 1,000 simulation replicates, and 200 bootstrap replicates for its variance study.

This contribution selects Section 4's linear model 1. The paper's quadratic outcome model 2 has distinct outcome-generation functions and is intentionally excluded from this mechanism. Both printed variances use the same `y0^2*sigma^2`, without arm subscripts. The paper does not give the numeric sigma in that description or its table footnotes; this contribution registers sigma=1 and retains sigma1=sigma0=1 as equal interface aliases.

### 原文笔误与本项目确认方式

本项目已确认采用变化量口径，保留现有生成器：`Z1=Y1(1)-Y_pre`、`Z0=Y0(1)-Y_pre`，以及 `Y_post=Y_pre+D*Z1+(1-D)*Z0`。第 4 节 model 1 两条正态回归左侧印为 `Y1|X,D=1`、`Y0|X,D=1`；本项目按全文定义将此处 Y1/Y0 判读为 Z1/Z0 的符号笔误，不将这两条均值再次解释为已经包含基线的后期结局。

确认依据为正文内部的一致性核对：①第 2 节（期刊第 331 页，PDF 第 3 页）明确给出 Z1、Z0 和观测变化 Z=Y1-Y0；②第 3.1 节（期刊第 333 页，PDF 第 5 页）明确将 `mu1(x)` 定义为 `E[Z1|D=1,X=x]`，而第 3 节以 Z1/Z0 构造经验似然；③假设 (3.1) 明确 `Z0|X,D=0` 与 `Z0|X,D=1` 同分布，从而把第 4 节的未处理变化律用于两组；④第 4 节（期刊第 342 页，PDF 第 14 页）继续使用 mu1(x)、mu0(x)，故将其均值用于变化量，并以 `mu1-mu0=2` 与表 1–2 的 ATT=2 作代数一致性核查。ATT=2 只作辅助核查，单凭该数值不能区分结局与变化量的解释。该确认记录是本项目根据正文定义作出的校正，不冒称作者已回复确认或期刊已发布正式勘误。

原文第 4 节两条方差实际都印为同一个 `y0^2*sigma^2`，没有 sigma1/sigma0 下标；此前本地文档的分组下标转录已更正。原文该段和表注未给 sigma 的数值，本项目固定公共尺度 `sigma=1`；代码中的 `sigma1=sigma0=1` 是这个公共尺度的两个接口别名，不是从论文取得的两个不同参数。此项为明确登记的实现约定。

## DAG and identification

- **DAG edges.** `X -> Y0, X -> D, Y0 -> D, X -> Z0, Y0 -> Z0, X -> Z1, Y0 -> Z1, D -> Y, Z0 -> Y, Z1 -> Y, Y0 -> Y`

`X_tilde` affects the baseline outcome, treatment, and both potential changes. `Y_pre` also affects treatment and both change means. `D` selects which post-period outcome is observed. `Z0` and `Z1` are latent potential changes, while the methods receive only `X_tilde,Y_pre,D,Y_post`.

```mermaid
flowchart LR
    X["X (baseline covariate X_tilde)"] --> Y0["Y0 (pre-treatment outcome Y_pre)"]
    X --> D["D (treatment group)"]
    Y0 --> D
    X --> Z0["Z0 (untreated potential change)"]
    Y0 --> Z0
    X --> Z1["Z1 (treated potential change)"]
    Y0 --> Z1
    D --> Y["Y (post-period outcome Y_post)"]
    Z0 --> Y
    Z1 --> Y
    Y0 --> Y
```

The short graph IDs X, Y0 and Y denote the columns X_tilde, Y_pre and Y_post, respectively. The statistical covariate vector X_i=(Y_i,pre,X_tilde_i) in the equations combines the first two baseline quantities; graph X denotes only its X_tilde coordinate. Z0 and Z1 denote potential changes, not independent noise draws.

The target is identified under consistency, no anticipation, no interference, and conditional parallel trends. We use the paper's stronger assumption that the untreated temporal change `Z0` is conditionally independent of treatment given `X`; thus its conditional law is the same for treated and control individuals. The score is strictly between zero and one for finite covariates. Since the Gaussian covariates have unbounded support, uniform overlap bounded away from zero and one is not satisfied over the entire support; this remains a documented limitation of the printed design.

## Variables and data-generating process

### Structural equations

- **Structural parents.** `X -> Y0, X -> D, Y0 -> D, X -> Z0, Y0 -> Z0, X -> Z1, Y0 -> Z1, D -> Y, Z0 -> Y, Z1 -> Y, Y0 -> Y`

Let `expit(u)=1/(1+exp(-u))`. For individual `i`, draw

```math
\widetilde X_i\sim N(0,1),\qquad Y_{i,pre}\mid\widetilde X_i=x\sim N(1+0.6x,1),
```

```math
D_i\mid X_i=x\sim\mathrm{Bernoulli}\{\mathrm{expit}(1+\beta_1Y_{i,pre}+\beta_2\widetilde X_i)\}.
```

For `x=(y0,xtilde)`, the linear model 1 potential changes are

```math
Z_{1i}=Y_{i1}(1)-Y_{i,pre}\mid X_i=x,D_i=1
\sim N(2+3y_0+2\widetilde x,\ y_0^2\sigma_1^2),
```

```math
Z_{0i}=Y_{i0}(1)-Y_{i,pre}\mid X_i=x
\sim N(3y_0+2\widetilde x,\ y_0^2\sigma_0^2),
```

with the common sigma=1 represented by interface aliases `sigma1=sigma0=1`. `Z0` has the same conditional law in both treatment groups. The realized change and post outcome are

```math
Z_{i,obs}=D_iZ_{1i}+(1-D_i)Z_{0i},\qquad
Y_{i,post}=Y_{i,pre}+Z_{i,obs}.
```

The conditional normal sampling laws specify the independent baseline and realized-change innovations. The generator draws only the change observed under D, with SD abs(Y_pre)*sigma_D; it does not impose or export a coupling of the two unobserved potential changes.

The observed schema consists of `X_tilde`, `Y_pre`, `D`, and `Y_post`, one row per person. The auxiliary functions are `a(x)=b(x)=(y0,xtilde)`. The three scenarios vary the selection slopes only; they do not create three separate mechanisms.

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| `i,n` | Individual index and sample size | i=1,...,n independent individuals; source sizes 500,1000; local smoke size 128. |
| `X_tilde,X` | Baseline covariate and graph alias | X_tilde is N(0,1); graph X denotes that scalar column. |
| `Y_pre,Y0` | Pretreatment outcome and graph alias | Given X_tilde=x, Y_pre is N(1+0.6*x,1); graph Y0 denotes this observed baseline outcome. |
| `X_i,x,y0,xtilde` | Statistical covariate vector and realizations | X_i=(Y_i,pre,X_tilde_i); x=(y0,xtilde). In the potential-change equations y_0 is the baseline realization and x-tilde is the scalar covariate realization. |
| `expit,u` | Logistic inverse link and real argument | expit(u)=1/(1+exp(-u)); treatment probability expit(1+beta1*Y_pre+beta2*X_tilde). |
| `D` | Treatment group | Binary Bernoulli draw after the baseline variables; not exported as a propensity or oracle value. |
| `beta0,beta1,beta2` | Fixed treatment logit coefficients | beta0=1; the three slope-pair scenarios are (0.1,0.1), (0.2,0.2), (0.5,0.5). |
| `Z1,Z0,Y_i1(1),Y_i0(1)` | Potential temporal changes and source potential-outcome notation | Z1=Y_i1(1)-Y_pre has conditional mean 2+3*y0+2*xtilde among treated; Z0=Y_i0(1)-Y_pre has mean 3*y0+2*xtilde in both groups. Their variances are y0^2*sigma1^2 and y0^2*sigma0^2. The source-notation correction is recorded above. |
| `sigma,sigma1,sigma0` | Common scale and interface aliases | The registered local convention fixes sigma=1 and sigma1=sigma0=1. The source prints a common scale without supplying its numeric value. Conditional SDs are abs(y0)*sigma, not y0^2*sigma. |
| `Z_obs,Y_post,Y` | Observed temporal change, post outcome and graph alias | Z_obs=D*Z1+(1-D)*Z0; Y_post=Y_pre+Z_obs. Graph Y denotes Y_post. Only the realized arm's change is drawn by the implementation. |
| `mu1(x),mu0(x)` | Conditional change means | mu1(x)=2+3*y0+2*xtilde and mu0(x)=3*y0+2*xtilde; their difference is 2 at every x. |
| `a(x),b(x)` | Auxiliary covariate balance functions | Both equal (y0,xtilde); these are functions of the observed baseline vector, not treatment levels. |
| `Delta` | Primary ATT | E[Z1-Z0 given D=1]=2 outcome units in each propensity scenario. |
| `seed` | Local random stream | Supplied to NumPy PCG64; local smoke seed 1729. Baseline normals, treatment randomization and the realized-change normal innovation are independent before the specified dependencies are applied. |

## Data-generating process and estimand

The estimand is the treated-population ATT,

```math
\Delta=E\{Y_1(1)-Y_0(1)\mid D=1\}=E(Z_1-Z_0\mid D=1).
```

Because `mu1(x)-mu0(x)=2` for every covariate value, the exact target is `Delta=2` outcome units in every propensity scenario. The implementation computes this value analytically and checks it through an independent quadrature of the treated covariate distribution.

## Benchmark comparison

Compare the empirical-likelihood DiD estimator with the source's linear auxiliary constraints against Abadie's weighting estimator on the same panels. Use the source's `n=500,1000`, 1,000 attempted replicates per scenario, and 200 bootstrap replicates for variance estimates. Report bias, sample variance, RMSE, interval coverage and interval length at the 95% level, plus fit failures. Keep failed fits in the attempted-replicate denominator and report successful-fit counts. No estimator comparison, bootstrap, or coverage experiment has been run as part of this local DGP package; these are proposed evaluation settings.

## Materials and access

The DOI above links to the published source. The source PDF is available locally to the contributor at `paper/jrsssb_70_2_329.pdf`; it is not copied into the contribution ZIP. The local contribution provides the equations, finite numeric schema, seeded generator, exact target calculation, verification hook, and NumPy requirement. The source Y/Z printing error has been resolved for this project by checking Sections 2 and 3 against Section 4, as documented above. The paper prints one common sigma; this contribution records sigma=1, represented by equal sigma1/sigma0 aliases. These are project reconstruction decisions, not a claim of an author-issued erratum.
