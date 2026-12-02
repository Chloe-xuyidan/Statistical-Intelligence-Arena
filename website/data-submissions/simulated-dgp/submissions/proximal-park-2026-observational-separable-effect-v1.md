# A conditional separable effect when an event truncates the outcome

## Research question

- **Primary domain.** `proximal`
- **Keywords.** Truncation by death; Conditional separable effect; Survivor population; Proximal inference
- **Question and intended use.** Among individuals who would survive with the event component fixed at 0, how does switching the outcome component from 0 to 1 change the mean outcome? This is a candidate for benchmark evaluation.
- **Behavior under test.** Assess recovery of the effect in a common counterfactual survivor population. A crude comparison among observed survivors can mix the outcome-component effect with differences in who survives.

## Study design and data source

- **Motivation and references.** Use the observational simulation from Section 6 and Supplement A.9.1 of Park et al. The generator follows the authors’ probability cap of 0.99 and their zero placeholder for undefined outcomes. NumPy supplies independent random draws from the specified data law. See [Park et al. (2026), *JRSS Series B*](https://doi.org/10.1093/jrsssb/qkag051), the [open manuscript](https://arxiv.org/abs/2402.11020) and the [authors’ observational simulation, lines 59–124](https://github.com/qkrcks0218/PCSE/blob/35760c4b441a5fe8881b9fc5683e7fc52d6695f9/Section6_Simulation/1.Est_PMMR_Obs.R#L59-L124).
- **Population and sampling.** Draw independent individuals at sample sizes of 500 and 2,000, with 500 independent replicates at each size.

## DAG and identification

- **Variables and causal structure.** X0 and X1 denote the five observed baseline and five post-treatment covariates. X_latent is an unobserved confounder. A is binary treatment, Z and W are continuous treatment and outcome proxies, and D indicates the truncating event. Y is a continuous outcome among survivors.
- **DAG edges.** `X0 -> A, X_latent -> A, X0 -> Z, X_latent -> Z, A -> Z, X0 -> W, X_latent -> W, X0 -> X1, X_latent -> X1, A -> X1, X0 -> D, X1 -> D, X_latent -> D, A -> D, A -> Y, X0 -> Y, W -> Y, X1 -> Y, X_latent -> Y, D -> Y`
- **Assumptions.** Assume consistency under the observed joint treatment (A, A), positivity and no interference. Proximal identification also requires the latent sequential conditions, proxy restrictions, bridge existence and completeness from the source model. The survival cap limits the use of analytic bridges derived for uncapped probabilities in the tails. The edge D → Y represents whether Y is defined and how the data file encodes it.

## Variables and data-generating process

- **Variables and observed input.** One row per individual. The estimator receives `Y`, `A`, `D`, `W`, `Z`, `X0_1`, `X0_2`, `X0_3`, `X0_4`, `X0_5`, `X1_1`, `X1_2`, `X1_3`, `X1_4`, `X1_5`. A and D are binary. The hidden X_latent, covariates, proxies and survivor outcome take real values. When D is 1, the recorded zero in Y marks an undefined outcome. Continuous measurements use simulation units.
- **Draw order and scenarios.** Within each individual, draw the roots, treatment, proxies and post-treatment covariates, in that order. Draw the event and evaluate the outcome for survivors. In the observed regime both treatment components equal A. Use independent random draws for the Gaussian errors and Bernoulli assignments. Use 500 independent replicates at each of `n` = 500 and 2,000. Keep the generating law fixed across replicates.

### Structural equations

- **Structural parents.** `X0 -> A, X_latent -> A, X0 -> Z, X_latent -> Z, A -> Z, X0 -> W, X_latent -> W, X0 -> X1, X_latent -> X1, A -> X1, X0 -> D, X1 -> D, X_latent -> D, A -> D, A -> Y, X0 -> Y, W -> Y, X1 -> Y, X_latent -> Y, D -> Y`

```math
X_{0j}\sim N(0,1)
```

```math
X_{\mathrm{latent}}\sim N(0,1)
```

```math
\epsilon_Z,\epsilon_W,\epsilon_{1j},\epsilon_Y\overset{\mathrm{iid}}{\sim} N(0,1)
```

```math
S_0=\sum_{j=1}^5X_{0j}
```

```math
A\mid S_0,X_{\mathrm{latent}}\sim\mathrm{Bernoulli}(s(.02S_0+.1X_{\mathrm{latent}}))
```

```math
Z=-.5A+.1S_0-1.5X_{\mathrm{latent}}+\epsilon_Z
```

```math
W=.1S_0+2X_{\mathrm{latent}}+\epsilon_W
```

```math
X_{1j}(a_D)=.015(2a_D-1)+.02X_{0j}+.05X_{\mathrm{latent}}+\epsilon_{1j}
```

```math
S_1(a_D)=\sum_{j=1}^5 X_{1j}(a_D)
```

```math
\ell_0=-.5+.01S_0+.02S_1(0)+.025X_{\mathrm{latent}}
```

```math
\ell_1=-.5+.01S_0-.02S_1(1)-.125X_{\mathrm{latent}}
```

```math
D(a_D)\sim\mathrm{Bernoulli}(1-\min\{.99,\exp(\ell_{a_D})\})
```

```math
Y(a_Y,a_D)\mid D(a_D)=0=2+2a_Y+.1W+.05S_0+.02S_1(a_D)+1.5X_{\mathrm{latent}}+\epsilon_Y
```

```math
Y=\begin{cases}Y(A,A)&D(A)=0\\0&D(A)=1\end{cases}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`X_{0j}`$ | Independent baseline covariate | $`X_{0j}\sim N(0,1)`$. |
| $`X_{\mathrm{latent}}`$ | Independent latent confounder | $`X_{\mathrm{latent}}\sim N(0,1)`$. |
| $`\epsilon_Z,\epsilon_W,\epsilon_{1j},\epsilon_Y`$ | Independent Gaussian innovations | $`\epsilon_Z,\epsilon_W,\epsilon_{1j},\epsilon_Y\overset{\mathrm{iid}}{\sim} N(0,1)`$. Each component has the stated variance and is independent of the other exogenous draws. |
| $`S_0`$ | Baseline sum | $`S_0=\sum_{j=1}^5X_{0j}`$. |
| $`A\mid S_0,X_{\mathrm{latent}}`$ | Binary treatment | $`A\mid S_0,X_{\mathrm{latent}}\sim\mathrm{Bernoulli}(s(.02S_0+.1X_{\mathrm{latent}}))`$. |
| $`Z`$ | Treatment proxy | $`Z=-.5A+.1S_0-1.5X_{\mathrm{latent}}+\epsilon_Z`$. |
| $`W`$ | Outcome proxy | $`W=.1S_0+2X_{\mathrm{latent}}+\epsilon_W`$. |
| $`X_{1j}(a_D)`$ | Post-treatment covariate | $`X_{1j}(a_D)=.015(2a_D-1)+.02X_{0j}+.05X_{\mathrm{latent}}+\epsilon_{1j}`$. |
| $`S_1(a_D)`$ | Post-treatment sum | $`S_1(a_D)=\sum_{j=1}^5 X_{1j}(a_D)`$. |
| $`\ell_0`$ | Untreated log-survival predictor | $`\ell_0=-.5+.01S_0+.02S_1(0)+.025X_{\mathrm{latent}}`$. |
| $`\ell_1`$ | Treated log-survival predictor | $`\ell_1=-.5+.01S_0-.02S_1(1)-.125X_{\mathrm{latent}}`$. |
| $`D(a_D)`$ | Binary truncating event given its parents | $`D(a_D)\sim\mathrm{Bernoulli}(1-\min\{.99,\exp(\ell_{a_D})\})`$. |
| $`Y(a_Y,a_D)\mid D(a_D)=0`$ | Outcome for survivors | $`Y(a_Y,a_D)\mid D(a_D)=0=2+2a_Y+.1W+.05S_0+.02S_1(a_D)+1.5X_{\mathrm{latent}}+\epsilon_Y`$. |
| $`Y`$ | Exported outcome | $`Y=\begin{cases}Y(A,A)&D(A)=0\\0&D(A)=1\end{cases}`$. The zero for a truncated outcome is a storage placeholder. |
| $`a_Y,a_D,j`$ | Components and coordinate | Binary outcome and event components. Observed treatment sets both to A. The covariate index runs from 1 to 5. |
| $`s(t)`$ | Inverse logit | $`s(t)=(1+\exp(-t))^{-1}`$. Real argument $`t`$. |
| $`n`$ | Scenario size | 500 independent replicates at each of `n` = 500 and 2,000. Count individuals per table. |
| Fixed parameters | Calibration | Park et al., Section 6 observational simulation, including the survival cap. All scenarios use the displayed parameters. |

## Data-generating process and estimand

- **Estimand.** Conditional separable effect (CSE). $`\mathbb{E}[Y(1,0)-Y(0,0)\mid D(0)=0]`$ is the mean post-event-assessment outcome difference among individuals who would survive under event component 0. The first argument sets the outcome component and the second sets the event component.
- **Truth check.** Hold the event component at 0 and subtract the two conditional outcome means at the same covariate state. Independently integrate each outcome mean using the capped survival probability and normalize by the marginal probability of survival. For a simulation check, evaluate both outcomes in the same selected set of survivors using independent mean-zero outcome disturbances.

## Benchmark comparison

- **Output and comparator.** Evaluate the paper’s PMMR estimator and the crude difference in observed survivor means between treatment groups against the same conditional separable effect. The crude contrast compares groups selected by survival under their observed treatments. Each method receives the same observed inputs and returns one scalar point estimate per replicate, optionally with lower and upper endpoints of a 95% confidence interval.
- **Scoring and replication.** Use 500 independent replicates at each of `n` = 500 and 2,000. Compute bias and root mean squared error against the intervention reference across finite point estimates separately at each size, weighting the two size-specific scores equally in the summary. Count errors, missing estimates and nonfinite estimates as failures out of all attempted replicates. For methods reporting intervals, report coverage and mean length among valid intervals and count missing, nonfinite or reversed intervals separately.

## Materials and access

- **Public materials.** [Park et al. (2026), *JRSS Series B*](https://doi.org/10.1093/jrsssb/qkag051), the [open manuscript](https://arxiv.org/abs/2402.11020) and the [authors’ observational simulation, lines 59–124](https://github.com/qkrcks0218/PCSE/blob/35760c4b441a5fe8881b9fc5683e7fc52d6695f9/Section6_Simulation/1.Est_PMMR_Obs.R#L59-L124). Publications and linked code retain their respective sharing terms.
- **Reproduction and protected materials.** In the private review package, open `contributions/proximal-park-2026-observational-separable-effect-v1/`, install the dependencies with `python -m pip install -r requirements.txt`, then run `python verify.py`. It regenerates the 128-row verification table, checks its columns, finiteness and seed reproducibility, and compares simulated interventions with the analytic reference. Keep the full generator, configurations, evaluation seeds, held-out tables and reference results in private review.
