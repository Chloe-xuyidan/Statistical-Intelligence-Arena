# Observed Gaussian confounders and linear heterogeneous arm means

## Research question

- **Primary domain.** `ate`
- **Keywords.** Effect heterogeneity; observational confounding.
Recover population ATE1 with fully observed Gaussian confounders.

## Study design and data source

Huang and Chan (2017), Joint sufficient dimension reduction and estimation of conditional and average treatment effects, Biometrika104(3):583–596. https://doi.org/10.1093/biomet/asx028 . Actual supplement asx028_supp.pdf, section3.1 p4, average-effect section3.4 p6, retrieved from https://www.ebi.ac.uk/europepmc/webservices/rest/PMC5793490/supplementaryFiles . Source supplemental version retained locally; no PDF redistributed. Setting1 differs from registered transformed Setting2. Independent individuals; source n100/200, selected n200. Seeds are local implementation choices.

## DAG and identification

- **DAG edges.** `X -> A, X -> Y, A -> Y`

Observed X suffices for treatment assignment; independent primitive innovations ensure exchangeability. Consistency, no interference and pointwise positivity hold. Gaussian logits do not have a uniform positivity bound.

## Variables and data-generating process

Draw all ten baseline coordinates, treatment, independent two-arm disturbances, and select observed response. Only X1–X10,A,Y are learner inputs; potential outcomes, oracle propensity and truth excluded. Rows and innovations independent.

### Structural equations

- **Structural parents.** `X -> A, X -> Y, A -> Y`

```math
\begin{aligned}
X_{ij}&\overset{\mathrm{iid}}\sim N(0,1),\quad j=1,\ldots,10,\\
A_i\mid X_i&\sim\mathrm{Bernoulli}\{\mathrm{expit}(X_{i1}+X_{i2})\},\\
\epsilon_{i0},\epsilon_{i1}&\overset{\mathrm{ind}}\sim N(0,0.1),\\
Y_i(0)&=X_{i1}-X_{i2}+\epsilon_{i0},\\
Y_i(1)&=1+2X_{i1}-X_{i2}+\epsilon_{i1},\\
Y_i&=A_iY_i(1)+(1-A_i)Y_i(0).
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
|---|---|---|
| i,j | Individual and covariate indices | Independent rows i=1,...,n; j=1,...,10; selected source n=200 (also source n=100). |
| X | Observed baseline vector | Ten independent standard normals per row. |
| expit(u) | Inverse logit | 1/(1+exp(-u)); fixed slopes1,1 and intercept0. |
| A | Treatment | Binary draw given X with stated probability; independent assignment innovations. |
| epsilon0,epsilon1 | Arm disturbances | Independent across arms and individuals and independent of baseline and assignment innovations; variance0.1, SD sqrt(0.1). |
| Y(0),Y(1),Y | Control, treated, observed response | Arm coefficients and intercepts fixed as equations; only observed Y is exported. |

## Data-generating process and estimand

- **Estimand.** ATE. Population treatment1-minus0 mean difference E[Y(1)-Y(0)]=E[1+X1]=1, not a realized sample contrast.
- **Truth check.** Analytic zero Gaussian first moments; independent scalar equation replay and separate population-versus-sample check in independent_verify.py with saved stdout.

## Benchmark comparison

Compare regression adjustment and unadjusted mean differences using identical observed inputs and replicate tables. Proposed outputs point estimate and95% interval; report bias, RMSE, coverage, length and all failed attempted runs with denominators. No complete benchmark run claimed; do not aggregate varying populations as fixed-population coverage.

## Materials and access

Newly authored NumPy implementation, config, schema, source locator and independent verification supplied to maintainers. Reproduce small check with python verify.py. No source PDF or restricted material bundled. Public-source redistribution rights are not presumed. Development seeds only, no official evaluation seeds.
