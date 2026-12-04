# Zhao and Ding (2024): reciprocal-uniform finite-population ATE

## Research question

- **Primary domain.** ate
- **Keywords.** Finite population; Missing covariates; Latent classes; Complete randomization
- **Question and intended use.** Can an ATE estimator retain the full-population target under covariate missingness related to latent severity and potential outcomes? Candidate for evaluation; scientific review pending.
- **Behavior under test.** Complete-case selection changes subgroup effects; treatment randomization still identifies the finite-population ATE. Do not leak hidden covariates or discard incomplete rows.

## Study design and data source

- **Motivation and references.** [Zhao,A. and Ding,P.(2024). To Adjust or not to Adjust? Estimating the Average Treatment Effect in Randomized Experiments with Missing Covariates. JASA119(545),450–460. DOI10.1080/01621459.2022.2123814](https://doi.org/10.1080/01621459.2022.2123814). Actual reading: User-provided VOR PDF12pages with publisher cover, journal450–460; official supplement uasa_a_2123814_sm0917.pdf printed S-pages. Source PDFs retained outside contribution ZIP.. Supplement§S1.3,PDFp5 / printedS5, unnumbered reciprocal-uniform generation/centering paragraph; inherited latent-class and missingness laws from§S1.1 PDFp2 / printedS2. Main article§5.1 PDFp10 / journal458 directs simulations to supplement;§2 finite-population ATE/framework.
- **Population and sampling.** One row per fixed finite-population individual. Source N300 for§S1.1 and N300/500 for§S1.3,20%treated. Proposed evaluation uses N300; fixed fixture is regenerated identically for each allocation seed. No raw patient data.
- **Adaptations.** Keep a fixed finite population within each n/config, separately center both arm vectors, and vary only the allocation seed. Population seed491771 is a collector fixture, not the unrecovered author population. The source gives Gaussian marginal arm errors and marginal missingness coordinates; explicitly use independent arm errors and conditionally independent missingness draws given the latent class. This completion is declared, not claimed as recovered original code. Use zero placeholders with explicit missingness indicators; M=1 means missing. First covariate is always observed; no latent class or unavailable covariate is exposed. Source N=300,500 retains treatment counts0.2N. At smoke n128 use round(0.2n)=26 treated units; this interface-size adaptation is explicit. No iid Bernoulli treatment is substituted.

## DAG and identification

- **Variables and causal structure.** Latent severity L, complete baseline X and missingness M precede randomized A. Latent full arm responses R are centered to Y(a) across all N units. Observed Xobs uses zero placeholders. Outcome Y always observed. DAG shows grouped population vectors; centering is deterministic within-vector across-person dependence.
- **DAG edges.** `L -> X, L -> M, L -> Y, X -> Y, M -> Y, A -> Y, X -> Xobs, M -> Xobs`
- **Assumptions.** Consistency and no interference; Uniform complete randomization of a fixed treatment count independent of all population attributes; Missingness is pretreatment and fixed under both interventions; Positive probabilities for both treatments for every population unit; Inference targets the entire finite population, not complete cases.

```mermaid
flowchart LR
  L["L (latent severity)"] --> X["X (complete baseline, partly hidden)"]
  L --> M["M (missingness indicators)"]
  L --> Y["Y (centered outcome)"]
  X --> Y
  M --> Y
  A["A (complete randomization)"] --> Y
  X --> Xobs["Xobs (observed filled baseline)"]
  M --> Xobs
```

## Variables and data-generating process

- **Variables and observed input.** Only zero-filled X1–X10,missingness M2–M10,binary A and observed Y. M1 is identically0 and omitted; X1 always observed. Latent L,full unavailable X,unassigned arm outcomes and population center constants stay internal. M=1 denotes unavailable X,zero is only a placeholder.
- **Observed table schema.** The exact exported columns are `X1`, `X2`, `X3`, `X4`, `X5`, `X6`, `X7`, `X8`, `X9`, `X10` (covariate; float; no finite schema bounds); `M2`, `M3`, `M4`, `M5`, `M6`, `M7`, `M8`, `M9`, `M10` (missingness_indicator; binary; schema bounds [0, 1]); `A` (treatment; binary; schema bounds [0, 1]); `Y` (outcome; float; no finite schema bounds). Bounds here are validation limits; endpoint and atom conventions follow the sampling equations. All methods receive this same observed table; no additional latent or oracle columns are provided. The graph node X is the complete baseline; Xobs denotes its masked vector, exported under column names X1–X10, together with the listed M columns.
- **Draw order and scenarios.** Use a fixed local population RNG to draw L,complete X,M and the full two-arm responses; center each arm over the entire N rows; independently uniformly permute a fixed vector of treatment labels,then select the observed outcome and mask unavailable X. Gaussian and reciprocal-uniform laws are distinct families; N/seed/missingness-rate variants are not counted. Missingness coordinates are conditionally independent in this explicitly completed implementation.

### Structural equations

- **Structural parents.** `L -> X, L -> M, L -> Y, X -> Y, M -> Y, A -> Y, X -> Xobs, M -> Xobs`

```math
L_i\overset{\mathrm{iid}}\sim\mathrm{Bernoulli}(0.2),\quad M_{i1}=0,\quad M_{ij}\mid L_i\overset{\mathrm{ind}}\sim\mathrm{Bernoulli}\{0.5L_i+0.05(1-L_i)\},\quad j=2,\ldots,10.
```

```math
X_{ij}\mid L_i\overset{\mathrm{ind}}\sim\mathrm{Uniform}(0.3L_i,0.3L_i+0.7),\quad\lambda_i(a)=L_i+\gamma_{a\mid L_i}\sum_jX_{ij}+\sum_jM_{ij},\quad R_i(a)=10/\lambda_i(a),\quad(\gamma_{1\mid1},\gamma_{0\mid1})=(1,0.6),\quad(\gamma_{1\mid0},\gamma_{0\mid0})=(0.5,0.3).
```

```math
Y_i(a)=R_i(a)-\frac1N\sum_{k=1}^{N}R_k(a),\quad a\in\{0,1\},\quad A\sim\mathrm{Uniform}\{z\in\{0,1\}^N:\sum_i z_i=\mathrm{round}(0.2N)\}.
```

```math
Y_i=A_iY_i(1)+(1-A_i)Y_i(0),\quad X^{obs}_{ij}=(1-M_{ij})X_{ij}.
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`i,k,N,j`$ | Population and coordinate indices | i,k=1,...,N; j=1,...,10; source N=300 or 500. |
| $`L_i`$ | Latent severity class | Independent Bernoulli(0.2) before finite-population centering. |
| $`X_{ij},M_{ij}`$ | Complete baseline and missingness | Conditional source law above; M1=0; Mj=1 means missing. |
| $`A_i,Y_i(a),Y_i`$ | Complete allocation vector, potential and observed response | Fixed-count complete randomization; separately centered arm vectors; only selected Y observed. |
| $`X^{obs}_{ij}`$ | Masked baseline | Zero placeholder when Mij=1; X1 and M2–M10 always available. |
| $`\theta_N`$ | Finite-population ATE | Mean of Y(1)-Y(0), exactly zero by separate arm centering. |
| $`\gamma_{a\mid L},\lambda_i(a),R_i(a)`$ | Reciprocal arm ingredients | Four numeric gamma values shown above; positive denominator; R=10/lambda. |
| $`a,z,\mathrm{round}`$ | Arm, candidate allocation vector and fixed-count rule | a is0/1; z is a length-N binary vector; round(0.2*N) is its nearest-integer treatment count. |


Initial population individuals are independent before centering, conditional coordinates independent given L. Latent L~Bernoulli.2; M1=0; Mj|L~Bernoulli(.5L+.05(1-L)) forj2,...,10. Missingness-generation uniforms and response noises are independent given L,X. Allocation independent of population. Centering and without-replacement treatment cause dependence across rows; it is not an iid observed table.

## Data-generating process and estimand

- **Estimand.** ATE in the fixed finite population. $`\theta_N=N^{-1}\sum_i\{Y_i(1)-Y_i(0)\}=0`$ because the source centers both complete arm vectors separately. Treatment1 versus0; not a redraw-each-row superpopulation target.
- **Truth check.** Finite-population arm centering gives exactlyzero; verify independently reconstructs the selected-arm law at source N and checks an exact balanced cyclic-assignment expectation identity, not just the truth constant. Checks fixed population across allocation seeds,fixed treatment count,observed-only zero fill,independent selected-arm reconstruction and the exact cyclic randomization expectation. Reconstruction shares the collector RNG algorithm/seed; no original author fixture is claimed.

## Benchmark comparison

- **Output and comparator.** Return finite-population ATE. Proposed comparators: unadjusted difference in randomized arm means,and fully interacted OLS using centered zero-filled X and all M indicators with robust standard errors. All methods use the same observed rows,including incomplete cases; no latent-class oracle or unavailable X.
- **Scoring and replication.** Proposed only, not executed: 500 attempted tables per declared scenario at the source reference sample size stated above. Reuse the same table and query across methods. Report scenario-specific bias, RMSE, success denominator and failure rate; do not silently retry or discard failures. For valid 95% intervals report coverage and mean length with denominator; additionally report all-attempt coverage counting missing/invalid intervals as noncoverage. Equal scenario weights; aggregate squared errors before taking square root. A scalar query does not establish simultaneous coverage.

- **Check and proposed replicate seeds.** The completed interface check uses n=128 and generator seed1729 for every declared scenario. For the proposed 500-replicate comparison only, replicate r=1,...,500 uses generator seed1729+r-1 within each scenario; generate once and reuse the identical table across methods. Any stochastic estimator uses a separately recorded method seed. These future comparison runs have not been performed. The finite population keeps its separate fixture seed491771 fixed; the replicate seed changes only allocation, not the population.

## Materials and access

- **Public materials.** [Zhao,A. and Ding,P.(2024). To Adjust or not to Adjust? Estimating the Average Treatment Effect in Randomized Experiments with Missing Covariates. JASA119(545),450–460. DOI10.1080/01621459.2022.2123814](https://doi.org/10.1080/01621459.2022.2123814). Actual reading: User-provided VOR PDF12pages with publisher cover, journal450–460; official supplement uasa_a_2123814_sm0917.pdf printed S-pages. Source PDFs retained outside contribution ZIP.. Supplement§S1.3,PDFp5 / printedS5, unnumbered reciprocal-uniform generation/centering paragraph; inherited latent-class and missingness laws from§S1.1 PDFp2 / printedS2. Main article§5.1 PDFp10 / journal458 directs simulations to supplement;§2 finite-population ATE/framework. Equations and source constants are public source settings. Paper PDFs and any raw source data stay outside the review ZIP. Independently written Python implementation; source-code evidence and its precise version are recorded in source_record.json. Read the supplied official main article and supplement in full; neither supplies a simulation-code URL. Checked the publisher supplementary endpoint and associated Figshare record 21082244 (access returned 403), Anqi Zhao’s Duke-linked homepage/research page, Peng Ding’s official publication list, and title/DOI searches for GitHub. The coauthor publication entry links the paper, two slide decks and a video, with no code link. No verifiable original simulation ZIP or GitHub repository was located in these checked resources as of 2026-12-02; this does not establish that no code exists. The local implementation follows the supplement and explicitly records its completions.
- **Reproduction and protected materials.** Private review ZIP `ate-zhao-ding-2024-reciprocal-uniform-v1-r2.zip` contains the complete generator, exact config/query, truth, independent verification and checks with a SHA-256 manifest. From the supplied student tool root, run `python collect.py check /absolute/path/to/extracted/ate-zhao-ding-2024-reciprocal-uniform-v1 --run --n 128 --seed 1729`, then pack after reviewing the report. requirements.txt records runtime dependencies. Local checks establish finite schema/replay/numerical checks only; scientific acceptance and maintainer deduplication remain pending. Proposed benchmark fitting, interval coverage experiments and independent-person reproduction have not been run.
