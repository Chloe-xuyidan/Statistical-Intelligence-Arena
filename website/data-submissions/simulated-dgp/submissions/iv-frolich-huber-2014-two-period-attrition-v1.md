# Two-period IV with absorbing attrition and latent compliance-dependent response

## Research question

- **Primary domain.** iv
- **Keywords.** Instrumental variables; absorbing attrition; conditional latent ignorability; repeated outcomes.
- **Question and intended use.** Can an IV estimator recover the effect of a one-time treatment on the second follow-up among all people whose treatment responds to encouragement? This public literature design is proposed for evaluation.
- **Behavior under test.** People who would comply have different chances of follow-up. Attrition removes measurements that carry part of the total treatment effect. A complete-case analysis changes the comparison population.

## Study design and data source

- **Motivation and references.** Markus Frölich and Martin Huber (2014), JASA 109(508), 1697–1711. Section 3 (pp. 1702–1704) and the first homogeneous-effect panel of Table 1 specify the model, parameters and truth. Section 2 defines observation and identification. The journal equations and the corresponding IZA version agree for this selected setting. Sources are the [journal article](https://doi.org/10.1080/01621459.2014.896804), [university archive record](https://folia.unifr.ch/unifr/documents/307666), and [IZA DP 7972](https://docs.iza.org/dp7972.pdf).
- **Population and sampling.** Each row follows one independent individual from baseline through two response attempts. Treatment is received once at baseline. The paper uses 5,000 people per replicate and 1,000 replicates. This implementation accepts any positive sample size, assigns a local random stream to each table and supplies one scenario. The zero-plus-indicator representation and common-factor parameterization are implementation choices.

## DAG and identification

- **Variables and causal structure.** Baseline $X_0$ affects encouragement, treatment, outcomes and response. The shared unobserved factor $H$ induces association between treatment selection and both outcomes. $C$ denotes the latent complier class. Intermediate $X_1$ carries part of the effect of $A$ to $Y_2$ and affects second follow-up. Response gates only the observable versions of the full measurements.
- **DAG edges.** `H -> U0, H -> Y1, H -> Y2, U0 -> A, U0 -> C, X0 -> Z, X0 -> A, X0 -> C, Z -> A, X0 -> Y1, A -> Y1, Y1 -> X1, X0 -> R1, A -> R1, C -> R1, X0 -> Y2, X1 -> Y2, A -> Y2, R1 -> R2, X0 -> R2, X1 -> R2, A -> R2, C -> R2, R1 -> Y1obs, Y1 -> Y1obs, R1 -> X1obs, X1 -> X1obs, R2 -> Y2obs, Y2 -> Y2obs`
- **Assumptions.** Use consistency, no interference, conditional instrument exchangeability given $X_0$, monotone receipt and positive instrument and complier probabilities. Theorem 1 conditions response on latent compliance type, assignment, baseline and relevant observed past, including $X_1$ for the second response. Normal threshold shocks give positive response probabilities at finite histories in the risk set. At fixed treatment, encouragement has no direct effect on full outcomes or response in this scenario, including histories for always- and never-takers. The positive complier term makes simple response ignorability given measured variables alone inappropriate.

## Variables and data-generating process

- **Variables and observed input.** Each method gets `X0, Z, A, R1, Y1_obs, X1_obs, R2, Y2_obs`. Decode `Y1_obs` and `X1_obs` as missing when `R1=0`, and `Y2_obs` as missing when `R2=0`. The flags distinguish missing values from genuine zeros, including when a first-period respondent drops out at the second follow-up. Latent types, shocks and full-data outcomes of nonrespondents stay private.
- **Draw order and scenarios.** Draw baseline, the common factor and independent shocks at the individual level. Generate encouragement, receipt and the complier class, then the first outcome and covariate, first response, second outcome, second response and released measurements. Every generated table samples new people using a single PCG64 stream.

### Structural equations

- **Structural parents.** `H -> U0, H -> Y1, H -> Y2, U0 -> A, U0 -> C, X0 -> Z, X0 -> A, X0 -> C, Z -> A, X0 -> Y1, A -> Y1, Y1 -> X1, X0 -> R1, A -> R1, C -> R1, X0 -> Y2, X1 -> Y2, A -> Y2, R1 -> R2, X0 -> R2, X1 -> R2, A -> R2, C -> R2, R1 -> Y1obs, Y1 -> Y1obs, R1 -> X1obs, X1 -> X1obs, R2 -> Y2obs, Y2 -> Y2obs`

```math
\begin{aligned}
X_0&\sim\operatorname{Uniform}(0,1),\qquad
H,\epsilon_0,\epsilon_1,\epsilon_2,\epsilon_Z,\epsilon_X,\epsilon_{R1},\epsilon_{R2}
\overset{\mathrm{iid}}{\sim}N(0,1),\\
U_0&=(H+\epsilon_0)/\sqrt{2},\\
Z&=\mathbf 1\{0.25X_0+\epsilon_Z>0\},\\
A&=\mathbf 1\{0.68Z-0.25X_0+U_0>0.5\},\\
C&=\mathbf 1\{-0.18<U_0-0.25X_0\le 0.5\}.
\end{aligned}
```

```math
\begin{aligned}
Y_1&=0.5X_0+0.5A+(H+\epsilon_1)/\sqrt{2},\\
X_1&=0.5Y_1+0.5\epsilon_X,\\
R_1&=\mathbf 1\{0.25X_0+0.25A+0.5C+\epsilon_{R1}>0\},\\
Y_2&=0.5X_0+X_1+A+(H+\epsilon_2)/\sqrt{2},\\
R_2&=R_1\mathbf 1\{0.25X_0+0.25X_1+0.25A+0.5C+\epsilon_{R2}>0\}.
\end{aligned}
```

```math
Y_{1,\mathrm{obs}}=R_1Y_1,\qquad
X_{1,\mathrm{obs}}=R_1X_1,\qquad
Y_{2,\mathrm{obs}}=R_2Y_2 .
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $X_0$ | Baseline covariate | Continuous, uniformly distributed on the unit interval and independent of all Gaussian draws. Column `X0`. |
| $H,\epsilon_0,\epsilon_1,\epsilon_2$ | Shared latent factor and person-specific shocks | Four independent standard normals per person. Combining each shock with the common factor and dividing by $\sqrt{2}$ produces the source's three marginal standard normals with pairwise correlation 0.5. |
| $U_0$ | Latent treatment-selection variable | First of the three correlated normals. The other two feed the two outcome equations. |
| $\epsilon_Z,\epsilon_X,\epsilon_{R1},\epsilon_{R2}$ | Instrument, intermediate covariate and response shocks | Four further mutually independent standard normals per person, independent of the common factor and the preceding shocks. |
| $\mathbf 1$, $Z$, $A$ | Indicator, binary encouragement, binary treatment received | Indicator equals one when its inequality holds. The instrument index is $0.25X_0+\epsilon_Z$ and the treatment index is $0.68Z-0.25X_0+U_0$, with thresholds 0 and 0.5. Columns `Z` and `A`; $A$ is the paper's $D$. |
| $C$ | Latent complier indicator | It equals one when the threshold treatment switches from 0 to 1 under encouragement. Its interval endpoints are $0.5-0.68=-0.18$ and $0.5$. |
| $Y_1,X_1$ | First outcome and subsequent covariate | Continuous full-data quantities. Treatment changes $Y_1$ by 0.5; $X_1$ weights $Y_1$ and its own shock by 0.5 each. |
| $Y_2$ | Second-period full-data outcome | Continuous outcome with baseline slope 0.5 and unit slopes on $X_1$ and treatment. |
| $R_1,R_2$ | First and second response | Both binary flags are always available. The second requires first-period response. Both indexes include effects 0.25 of baseline and treatment and 0.5 of compliance, with an additional 0.25 coefficient on $X_1$ at time 2. Columns `R1`, `R2`. |
| $Y_{1,\mathrm{obs}},X_{1,\mathrm{obs}},Y_{2,\mathrm{obs}}$ | Numeric measurements and their observation rule | Columns `Y1_obs`, `X1_obs`, `Y2_obs`. A zero flag masks the corresponding value; a stored zero with flag one is an observed zero. |
| $\alpha,\beta,\gamma,\delta,\kappa$ | Published Table 1 parameters | Respectively 0.68 (first stage), 0 (direct instrument effect on response), 0.5 (complier effect on response), 0 (current-outcome effect on response), 0 (treatment heterogeneity). The equations above substitute these values. |

## Data-generating process and estimand

- **Estimand.** CACE. $E[Y_2(1)-Y_2(0)\mid A(1)>A(0)]$, the period-two total effect in continuous outcome units among all baseline compliers. Intervene on actual treatment and propagate the first outcome and covariate along their natural paths.
- **Truth check.** At fixed latent draws, sum the direct effect on the second outcome and the product of the coefficients along the path through the first outcome and the intermediate covariate. This holds for every complier, including those lost to follow-up. The private verification contrasts two interventions at common draws, then separately reconstructs the observable law with a Cholesky draw for the three correlated shocks.

## Benchmark comparison

- **Output and comparator.** Compare scalar CACE estimates from the paper's conditional-latent-ignorability estimator (Theorem 1, equation 2) and any candidate method on the same masked tables. A second descriptive comparator is baseline-adjusted complete-case IV. It ignores selection, so its bias is part of the comparison.
- **Scoring and replication.** Proposed benchmark: 1,000 independent shared tables of 5,000 individuals, with a distinct preassigned seed per attempted replicate. Report mean error and RMSE on finite estimates, alongside attempted, valid and failed counts per method. For methods supplying 95% intervals, report coverage and mean width among valid intervals, interval failures, and coverage counting failures as misses. Report the single scenario with unit weight. The implementation supplies a generator and oracle; benchmark comparisons remain proposed.

## Materials and access

- **Public materials.** The [journal article](https://doi.org/10.1080/01621459.2014.896804), [university archive record](https://folia.unifr.ch/unifr/documents/307666), and [IZA DP 7972](https://docs.iza.org/dp7972.pdf) document the design. This independent implementation uses the mathematical specification. Source articles and third-party code are available under their respective terms through those links.
- **Reproduction and protected materials.** In the separate contribution ZIP, load `table1_homogeneous` from `config.json`; use the smoke-run sample size and seed recorded in the ZIP with `generate(config, n, seed)`, then run `truth(config)` and `verify(config)`. The full generator, inputs, verification diagnostics and manifest accompany the private reviewer package. Official evaluation seeds and tables are for maintainers to choose.
