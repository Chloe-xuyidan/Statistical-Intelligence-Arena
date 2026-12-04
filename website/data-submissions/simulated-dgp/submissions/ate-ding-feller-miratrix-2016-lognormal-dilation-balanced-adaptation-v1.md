# Lognormal treatment-effect dilation with balanced-design adaptation

## Research question

- **Primary domain.** `ate`
- **Keywords.** Randomized experiment; Lognormal outcomes; Heterogeneous effects
- **Question and intended use.** Evaluate ATE point and interval estimators when a positive skewed baseline drives treatment-effect dilation.
- **Behavior under test.** Nonconstant effects, shared potential-outcome disturbances, and skewed outcomes under complete randomization.

## Study design and data source

Ding, Peng; Feller, Avi; Miratrix, Luke (2016), Randomization inference for treatment effect variation, Journal of the Royal Statistical Society Series B78(3):655–671, [DOI10.1111/rssb.12124](https://doi.org/10.1111/rssb.12124). Reconstruction source [arxiv1412.5000v1](https://arxiv.org/pdf/1412.5000v1), December16,2014, section6.2 PDFp12 and Table2 PDFp13. Select lognormal baseline,N100,sigma.2 from published powerstudy. The original scientific objective is heterogeneity testing; this contribution uses its explicit ATE.

**Disclosed design adaptation.** Section6.2 does not specify numerical treatedcount. This contribution chooses independent uniform50of100 complete randomization. It does not claim this was the author's allocation, nor reproduce Table2 test-rejection rates. No inference from a different balanced example or generic author-package default is made. This adaptation is part of the contribution ID.

## DAG and identification

- **DAG edges.** `A -> Y`
- **Assumptions.** Consistency,no interference,and complete randomization independent of the science table identify the superpopulation treatment1-minus0 meancontrast. The latent epsilon drives both potentials and is never exported. Treatment assignments have dependent rows; science-table draws are iid.

## Variables and data-generating process

One person perrow; only A,Y exported. No pre-treatment covariates are specified. Each seed draws100independent epsilons then oneuniformtreatedsubset; the generator seed and NumPy implementation are contribution-specific.

### Structural equations

- **Structural parents.** `A -> Y`

```math
\begin{aligned}
n&=100,\quad \sigma=0.2,\quad \epsilon_i\overset{\mathrm{iid}}\sim N(0,1),\\
Y_i(0)&=\exp(\epsilon_i),\quad \tau_i=1+\sigma Y_i(0),\quad Y_i(1)=1+(1+\sigma)Y_i(0),\\
S&\sim\operatorname{Uniform}\{s\subseteq\{1,\ldots,n\}:|s|=50\},\quad A_i=\mathbf1\{i\in S\},\\
Y_i&=A_iY_i(1)+(1-A_i)Y_i(0),\quad\theta=E\{Y(1)-Y(0)\}=1+\sigma e^{1/2}.
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
|---|---|---|
| $i,n$ | Individual and size | i1..100; published Table2 size100. |
| $\epsilon_i$ | Shared latent disturbance | Independent standard Normal; not exported. |
| $\sigma,\tau_i$ | Dilation magnitude and individual effect | sigma.2 from published Table2;effect1+.2exp(epsilon). |
| $Y_i(a),a$ | Potential response and binary arm | Same epsilon used for botharms;no additional noise. |
| $S,A_i$ | Treated subset and indicator | Uniform50of100, independent of disturbances;explicit balanced-design adaptation. |
| $Y_i,\theta$ | Observed outcome and target | Selectedpotential only;superpopulation ATE1+.2exp(.5). |

## Data-generating process and estimand

- **Estimand.** ATE, superpopulation treatment1 minus0, exactly1+.2exp(.5)=1.3297442541400257. It is independent of sample seed. The realized finite sampleATE=1+.2mean(Y0) varies; it is not equal to the reported superpopulation truth in every replicate.
- **Truth check.** Normal MGF yields E exp(epsilon)=exp(.5). Scalar independent outcome reconstruction and a million-draw MonteCarlo mean check verify the formula without invoking generator for the reference samples. The validation log reports actual results.

## Benchmark comparison

Unadjusted treated/control mean difference, pointestimate and nominal95% interval. Proposed10000independent science-table-and-assignment replicates compare bias,RMSE,coverage,meanlength and failurecount against exactPATE with sameA,Y inputs. Current artifacts contain generatorverification only; this CIbenchmark has not been run. Distinguish superpopulation inference from conditional-on-finite-table inference.

## Materials and access

Separate reviewer ZIP contains newly authored NumPy code, configuration,schema,source review and checks. Run python verify.py for local validation. SourcePDF linked,not redistributed. No paperR randomseed reproduction claimed. IndependentQA tracked separately. Protect officialevaluation seeds and private truth tables. Compared with existing40registry and completedworkspace, the shared lognormal no-covariate dilation law differs from binary or additiveGaussianRCTs,paired/block designs,Qu covariate mechanisms,Lu standardizedt residuals andKhan clipped observational law; changing sigma alone is not an additionalDGP.
