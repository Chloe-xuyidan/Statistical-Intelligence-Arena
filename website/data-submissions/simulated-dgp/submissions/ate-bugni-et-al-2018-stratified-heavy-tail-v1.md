# Four-stratum randomization with heavy-tailed heteroskedastic responses

## Research question

- **Primary domain.** `ate`
- **Keywords.** Stratified randomization; Heavy tails; Heteroskedasticity
- **Question and intended use.** How well do population-effect estimators and intervals accommodate block randomization with heavy-tailed and covariate-dependent outcome noise? This is a candidate for evaluation.
- **Behavior under test.** Treatment counts are fixed within four baseline strata. The conditional variance changes with the square of the covariate scale, and Student disturbances provide a heavy-tailed test case.

## Study design and data source

- **Motivation and references.** Bugni, F. A., Canay, I. A., and Shaikh, A. M. (2018). Inference Under Covariate-Adaptive Randomization. Journal of the American Statistical Association, 113(524), 1784–1796. DOI 10.1080/01621459.2017.1375934. The published simulation is in §5, Eq. (45), Model 3, and Table 1 on pp. 1791–1792. The block allocation is Example 3.4, Eq. (8), p. 1787. Use the source Table 1 alternative and stratified block randomization. Draw the two arm disturbances independently of each other and of the baseline to make the joint law explicit. [Inference Under Covariate-Adaptive Randomization](https://doi.org/10.1080/01621459.2017.1375934) · [Simulation equations](https://home.uchicago.edu/amshaikh/webfiles/covariateadaptive.pdf#page=9)
- **Population and sampling.** Each table has independently sampled individuals with a single uniform baseline. The randomized treatment indicators within a stratum share a fixed count. The source simulation uses 200 rows.

## DAG and identification

- **Variables and causal structure.** X determines stratum membership and the dependence structure of the joint assignment A. It also determines the outcome's baseline and noise scale. The observed outcome is selected by A.
- **DAG edges.** `X -> A, X -> Y, A -> Y`
- **Assumptions.** Conditional on the stratum counts the treated subset within each stratum follows the stated uniform design and is independent of the potential outcomes. Within a non-singleton stratum both treatments have support. A singleton is assigned to control under the source floor rule. Assume consistency and no interference.

```mermaid
flowchart LR
  X["X (baseline stratifying covariate)"]
  A["A (stratified assignment)"]
  Y["Y (continuous outcome)"]
  X --> A
  X --> Y
  A --> Y
```

## Variables and data-generating process

- **Variables and observed input.** One person per row, with `X1` on the interval from −2 to 2, binary treatment and real `Y`. The four strata are reconstructible from X1. The treatment drawn as $A$ is exported as the column `T`.
- **Draw order and scenarios.** Draw the baseline and both arm disturbances. Classify units by the source cutpoints and choose a uniform treated subset independently in each stratum. Repeat the whole procedure for new tables. Each call generates one table from a local seeded random-number stream. The review run uses 200 rows.

### Structural equations

- **Structural parents.** `X -> A, X -> Y, A -> Y`

```math
\begin{aligned}
X_i&\overset{\mathrm{iid}}{\sim}\mathrm{Uniform}(-2,2),\qquad{}
\epsilon_{ai}\overset{\mathrm{ind}}{\sim} t_3/3,\quad{} a=0,1,\\
m(x)&=\begin{cases}2x^2&-1\le x\le 1,\\2(2-x^2)&\text{otherwise},\end{cases}\\
Y_i(0)&=m(X_i)+X_i^2\epsilon_{0i},\qquad{}
Y_i(1)=0.5+m(X_i)+X_i^2\epsilon_{1i},\\
I_s&=\{i:X_i\in B_s\},\qquad{} n_s=\#I_s,\qquad{} k_s=\lfloor n_s/2\rfloor,\\
S_s&\sim\mathrm{Uniform}\bigl(\{u\subseteq I_s:\#u=k_s\}\bigr),\\
A_i&=\mathbf{1}\{i\in\bigcup_{s=1}^4 S_s\},\qquad{} Y_i=Y_i(A_i).
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $i,a,n$ | Individual, arm and total table size | Use $`n=200`$ in the source case. Arms are control 0 and treatment 1. |
| $X_i,x,B_s,s$ | Stratifying covariate, realized value, interval and index | Uniform on $[-2,2]$, exported as X1. $B_s$ are the four unit-width intervals from −2 to 2, closed on the left and open on the right except for the final right endpoint. |
| $m(x)$ | Common centered baseline | $2x^2$ inside $[-1,1]$ and $2(2-x^2)$ outside it. |
| $\epsilon_{ai},t_3$ | Independent arm disturbances and distribution | Student $t$ with three degrees of freedom, divided by 3. Independent of $X_i$. |
| $I_s,n_s,k_s,u,S_s$ | Stratum members, counts, possible and drawn treated subsets | $I_s$ contains the rows in $B_s$. Independently draw $k_s=\lfloor n_s/2\rfloor$ treated units per stratum. |
| $A_i,Y_i(a),Y_i$ | Observed treatment, arm-specific real responses and observed response | The control mean is $m(X_i)$ and the treatment mean is $m(X_i)+0.5$. Arm scales are $X_i^2$ for the standardized disturbances. Export only T and the assigned outcome Y. |

## Data-generating process and estimand

- **Estimand.** Population average treatment effect (PATE), $E[Y_i(1)-Y_i(0)]$ under the source uniform law and Table 1 alternative.
- **Truth check.** The common baseline integrates to zero using the three polynomial pieces. Both Student disturbances have mean zero. Their mean contributions and the shared baseline cancel in the treatment contrast. The verifier checks those integrals and independently replays the block assignment and observed outcomes.

## Benchmark comparison

- **Output and comparator.** Each method returns an estimate and nominal 95% interval using the stated observed columns. Use a population-weighted combination of within-stratum differences with stratum-aware inference as the baseline. Count inability to calculate an arm mean in an empty arm-stratum as a failure for methods that require all such means.
- **Scoring and replication.** For the proposed evaluation, attempt 1,000 independently seeded replicate tables of the selected scenario, using common tables for every method. Score signed bias and RMSE against the declared target. For nominal 95% intervals, also report empirical coverage and mean length among valid runs. Report failed, nonfinite or invalid runs over all attempts separately, with the reasons for exclusions. Keep evaluation assignments and the scoring truth separate from estimator inputs.

## Materials and access

- **Public materials.** The source and its supplement are linked under Study design and data source. Their stated sharing terms apply. The implementation was written separately with AI assistance.
- **Reproduction and protected materials.** The matching review package `ate-bugni-et-al-2018-stratified-heavy-tail-v1.zip` contains the full generator, configuration, schema, reference calculation, verification code and execution evidence. From the supplied student reference package, a reviewer can run `python collect.py check <extracted-case> --run --n 200` using the private check's seed and the dependencies in `requirements.txt`. The public coefficients below are source settings. Any protected evaluation fixtures, release seeds, calibration overrides and result tables belong in private review.
