# Nonparallel paired randomized experiment with transformed covariates

## Research question

- **Primary domain.** `ate`
- **Keywords.** Effect heterogeneity; dependence; nonlinearity.
- **Question and intended use.** Estimate population ATE with known pair randomization despite nonlinear observed covariates. Compare procedures which respect paired allocation and distinguish population from realised sample effects.

## Study design and data source

Colin B. Fogarty (2018), Regression-assisted inference for the average treatment effect in paired experiments, Biometrika105(4):994–1000. https://doi.org/10.1093/biomet/asy034 . Source version https://arxiv.org/pdf/1612.05179 v4,23Nov2017, section6.1 PDFp6, Appendix E.2 p14 and E.3 pp15–16. E.3 supplies original R code and E.2 population-target simulation. Independent pairs contain two correlated members; source n counts pairs. Our n counts individual rows, hence n50 and n2000 reproduce25 and1000 pairs of E.2.

## DAG and identification

- **DAG edges.** `W -> X, W -> Y, A -> Y`

Assignment is independent of W and disturbances at the pair level, with exactly one treated member per pair. Consistency, no interference and randomized treatment identification apply. Marginal treatment probability is one half for each member. Individual assignments within each pair are dependent; pair-aware analysis is required. Noninvertibility of the transformed covariates does not obstruct randomization identification.

## Variables and data-generating process

For each independent pair draw first member W, independent Gaussian increment, and independent unit disturbances. Form second member W and observed transforms; independently allocate one treatment within each pair. Expose pair_id,A,Y,X1–X4 only; no latent W, noise, potential outcomes or truth in estimator input.

### Structural equations

- **Structural parents.** `W -> X, W -> Y, A -> Y`

```math
\begin{aligned}
W_{i1},V_i&\overset{\mathrm{ind}}{\sim}\mathcal N_4(0,I_4),\quad W_{i2}=W_{i1}+0.5V_i,\\
\epsilon_{ij}&\overset{\mathrm{iid}}{\sim}\mathcal N(0,1),\quad B_i\overset{\mathrm{iid}}{\sim}\operatorname{Bernoulli}(0.5),\\
A_{i1}&=B_i,\quad A_{i2}=1-B_i,\\
Y_{ij}(1)&=27.4W_{ij1}+13.7W_{ij2}+13.7W_{ij3}+13.7W_{ij4}+\epsilon_{ij},\\
Y_{ij}(0)&=13.7W_{ij1}+13.7W_{ij2}+3W_{ij3}+27.4W_{ij4}+\epsilon_{ij},\\
X_{ij1}&=\exp(W_{ij1}/2),\quad X_{ij2}=10+W_{ij2}/\{1+\exp(W_{ij1})\},\\
X_{ij3}&=(W_{ij1}W_{ij3}/25+0.6)^3,\quad X_{ij4}=(W_{ij2}+W_{ij4}+20)^2,\\
Y_{ij}&=A_{ij}Y_{ij}(1)+(1-A_{ij})Y_{ij}(0).
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| i,j | Pair and member | i=1,...,n/2; j=1,2; independent pairs |
| W,V,I4 | Internal Gaussian coordinates, increment and identity | Four coordinates; W first member and V independent with covarianceI4; second member adds0.5V |
| epsilon | Unit disturbance | Independent standard normal, independent of W,V,B; same noise in both arms per unit |
| B,A | Pair coin and treatment | Independent fair pair coins; exactly one treated member |
| Y(1),Y(0),Y | Arm responses and observed outcome | Complete arm linear forms above; all coefficients fixed by source |
| X | Observed nonlinear covariates | Four exact transforms above, coefficients2,10,25,0.6,20 fixed by source |
| n,pair_id | Individual row count and pair label | Positive even n; pair_id links two members |

## Data-generating process and estimand

- **Estimand.** ATE. Population E[Y(1)-Y(0)], treatment1 minus0, averaging a fresh population of independent pairs as in Appendix E.2. Both member distributions have mean zero, so the mean contrast13.7W1+10.7W3−13.7W4 is0.
- **Truth check.** truth.py encodes the analytic population value. Independent reviewer code independent_verify.py reconstructs source equations without importing truth.py and integrates Gaussian first moments. Realised finite-sample ATE generally differs from0 and must not be used interchangeably.

## Benchmark comparison

Compare the paired treated-minus-control mean with pair-aware regression adjustment using the same observed columns and datasets. Report bias and RMSE; for intervals use nominal95%, coverage and average length, counting all attempted runs and failures. Population regeneration must remain distinct from repeated randomization conditional on one realised sample. No full CI experiment or coverage claim is supplied here.

## Materials and access

New implementation uses Python and NumPy. Run python verify.py and python independent_verify.py from the mechanism directory. generate(config,n,seed) accepts config={"scenario":"nonparallel"}; fixed seed reproduces draws. Source PDF and R code are linked, not redistributed. Local and independent checks passed; human maintainer acceptance and official format precheck remain pending. Implementation RNG differs from R while preserving the published joint distribution. No private data used.
