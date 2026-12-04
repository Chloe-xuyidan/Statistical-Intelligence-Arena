# Sequential proximal policy values with action-dependent state transitions

## Research question

- **Primary domain.** `proximal`
- **Keywords.** Sequential decisions; hidden confounding; proxy measurements; nonlinear rewards; action-dependent transitions; fixed-policy value.
- **Question and intended use.** Can an observed-data method recover the cumulative reward advantage of reversing rather than following a confounded behavior recommendation, when each executed action changes later states? This is a local reproducible evaluation candidate based on Wang, Shi and Qi's sequential mechanism. The registered target is a fixed-policy value contrast, not a learned policy's regret or optimal value.
- **Behavior under test.** Separate information in a behavior recommendation from a causal benefit of following it. Compare full sequential proxy adjustment with common observational adjustment. T=2,10,20 tests accumulation of transition effects within one mechanism; two reward-noise versions test numerical fidelity. Higher horizons do not create new mechanism counts.

## Study design and data source

- **Motivation and references.** [Wang, Shi, Qi (2026), JASA121(554),1384-1397](https://doi.org/10.1080/01621459.2025.2574706), Section6.2, supplies the sequential study and expit reward. The [LSE accepted manuscript](https://researchonline.lse.ac.uk/id/eprint/130007/1/SuperRL.pdf), PDF29-30, and [JASA supplement/code, Figshare v2](https://doi.org/10.6084/m9.figshare.30530754.v2), S11.1-S11.4 (PDF61-62), cover short and long horizons. The explicitly inherited state/proxy recipe is in [Miao, Qi, Zhang (2022), NeurIPS35](https://papers.nips.cc/paper/2022/hash/03dfa2a7755635f756b160e9f4c6b789-Abstract-Conference.html), supplement F.1 printed40-41. All coefficients below are fixed source settings; no empirical calibration or real individual records are required.
- **Population and sampling.** n independent episodes from a synthetic Markov population. Each row is one full episode, not a time observation. Paper study sizes are n2000 (and n1000 in S11.4). The local collection check generates n128 for each of six scenarios, using seed1729; its same-seed and next-seed replays are validation draws, not benchmark replications. A full performance campaign is proposed below and has not been run.
- **Reconstruction choices.** Use standard-normal initial coordinates: F.1's statement about uniform sampling on all R^2 is resolved by its Gym Box footnote and bundled normal sampler. Keep paper reward noise +/-0.1 as the default and code noise +/-0.05 as a separately named variant. Replace entropy reseeding with local PCG64; use float64 and exactly T stages. Rename S/O to X and R to Y. Source action sign +/-1 maps to binary A. The fixed-policy contrast and wide masked interface are declared local adaptations; source_relation is adapted_from_source.

## DAG and identification

- **Variables and causal structure.** At a generic stage, X is the two-coordinate observed state, U the hidden state, A the binary behavior recommendation, D the executed binary action, W the reward proxy, Z the action proxy, Y the reward and Xnext the next observed state. In factual data D=A; under reversal D=1-A. D is derived in policy evaluation and is not an extra exported label. The diagram is a two-time template repeated until T. Exogenous disturbances are specified only in equations. The observed generator uses a latent-first causal factorization equivalent to the source's behavior-first conditional Gaussian law.
- **DAG edges.** `X -> U, X -> A, U -> A, X -> W, U -> W, X -> Z, U -> Z, A -> Z, A -> D, U -> Y, D -> Y, X -> Xnext, U -> Xnext, D -> Xnext`

```mermaid
flowchart TD
  X["X (observed state)"] --> U["U (hidden state)"]
  X --> A["A (behavior recommendation)"]
  U --> A
  X --> W["W (reward proxy)"]
  U --> W
  X --> Z["Z (action proxy)"]
  U --> Z
  A --> Z
  A --> D["D (executed action)"]
  U --> Y["Y (reward)"]
  D --> Y
  X --> Xnext["Xnext (next observed state)"]
  U --> Xnext
  D --> Xnext
```

- **Assumptions.** Independent episodes, consistency and no interference; fresh noise and a new U given X each stage; executed actions are unconfounded conditional on X,U. The original recommendation mechanism is available under both evaluated regimes. Gaussian conditioning verifies W independent of A,Z given X,U and Z independent of current reward/next-state innovations given X,U,A. Propensity is strictly positive for finite states, with no uniform overlap bound. Proximal identification additionally requires suitable sequential Q bridges, completeness, and the regularity/range conditions in Section3.2 and S11-S12. Exclusion algebra, nonzero Gaussian proxy dependence and simulator truth do not alone prove all these conditions for nonlinear cumulative rewards. Exact bridge solvability and scientific acceptance remain review items. No false claim of an independently proved optimal-policy or nonparametric-identification theorem is made.

## Variables and data-generating process

- **Variables and observed input.** The table has 141 numeric columns: horizon and, for t=1,...,20, active_t,X1_t,X2_t,Z_t,W_t,A_t,Y_t. n is the number of independent rows/episodes. For t>T, active_t=0 and all measurement/action/reward cells are structural zero padding; consumers must ignore them. Active rows have real-valued X,Z,W, binary A and Y in [-a,1+a]. No U, mixture labels, true propensities, individual causal effects, intervention outcomes or truths are given to methods. Masks and horizon are structural. No time rows are treated as independent observations. Prospective policies at t can use only their declared observed information available by t, never future columns.
- **Covariate dimensions.** After mandatory masking, the active original covariates (X1_t,X2_t,Z_t,W_t) have dimension 4T=8,40,80 for T=2,10,20. collection.json's scalar dimension=8 and effective_dimension=8 describe default_scenario=paper_t2; its scenario_properties supplies the corresponding counts for every scenario. effective_dimension counts active original columns entering the mechanism or proxy measurements, not independent sufficient directions. The transport schema's 80 reserved covariate slots include 72,40,0 padding slots, respectively; padding, masks, actions and rewards are excluded. Both X coordinates enter h, but their difference is ancillary for the target and relevant proxy laws. The reduced (h_t,Z_t,W_t) representation has 3T scalar coordinates (6,30,60), stated separately without a claim of minimal intrinsic dimension.
- **Draw order and scenarios.** Initial X, private U-mixture draw, recommendation A, proxies W,Z, executed D, reward Y and next X. Fresh independent draws are taken for each stage and episode. `paper_t2`, `paper_t10`, `paper_t20` use a=.1; `code_noise_t2`, `code_noise_t10`, `code_noise_t20` use a=.05. Everything else is fixed. Same-horizon variants have identical mean targets because the additive reward noise is centered and does not drive transitions. Every method receives the same replicate tables; no per-method generation.

### Structural equations

- **Structural parents.** `X -> U, X -> A, U -> A, X -> W, U -> W, X -> Z, U -> Z, A -> Z, A -> D, U -> Y, D -> Y, X -> Xnext, U -> Xnext, D -> Xnext`

For i=1,...,n, t=1,...,T and independently across episodes, initialize and draw the private state:

```math
\begin{aligned}
X_{i1}&\sim\mathcal N_2(0,I_2), & h_{it}&=(X_{it,1}+X_{it,2})/2,\\
\epsilon_{K,it}&\sim\mathrm{Uniform}\{-1,+1\}, &
\epsilon_{U,it}&\sim\mathcal N(0,1),\\
U_{it}&=h_{it}-\epsilon_{K,it}/2+\epsilon_{U,it}.
\end{aligned}
```

Generate the behavior recommendation, then conditionally independent proxy measurements:

```math
\begin{aligned}
g(u,h) &= \mathrm{expit}\bigl(-(u-h)\bigr), \\
\epsilon_{A,it} &\sim \mathrm{Uniform}(0,1), \\
A_{it} &= \mathbf{1}\bigl\{\epsilon_{A,it}\lt g(U_{it},h_{it})\bigr\},
\qquad B_{it}=2A_{it}-1, \\
\epsilon_{W,it},\epsilon_{Z,it} &\overset{\mathrm{ind}}{\sim} \mathcal{N}(0,1), \\
W_{it} &= (h_{it}+U_{it})/2+\sqrt{3/4}\epsilon_{W,it}, \\
Z_{it} &= (h_{it}+U_{it})/2+3B_{it}/4+\sqrt{3/4}\epsilon_{Z,it}.
\end{aligned}
```

Execute the chosen regime, draw its reward and propagate its own state:

```math
\begin{aligned}
D_{it}^{\mathrm{follow}} &= A_{it},
\qquad D_{it}^{\mathrm{reverse}}=1-A_{it}, \\
C_{it} &= 2D_{it}-1, \\
\epsilon_{Y,it} &\sim \mathrm{Uniform}[-a,a], \\
\mu_0(u) &= \mathrm{expit}(-u/2),
\qquad \mu_1(u)=\mathrm{expit}(u/2), \\
Y_{it} &= \mu_{D_{it}}(U_{it})+\epsilon_{Y,it}, \\
       &= \mathrm{expit}\bigl(U_{it}(D_{it}-1/2)\bigr)+\epsilon_{Y,it}, \\
\epsilon_{X,i,t+1} &\sim \mathcal{N}_2(0,I_2), \\
X_{i,t+1} &= X_{it}+C_{it}U_{it}\mathbf{1}_2+\epsilon_{X,i,t+1},
\qquad t\lt T.
\end{aligned}
```

All named disturbances are independent of each other, earlier stages and other episodes. U depends on the current X; it is not independent across times marginally. The mixture label is only a sampling disturbance, not the behavior action. As an independent statistical check, the above implies:

```math
\begin{aligned}
B_t\mid X_t&\sim\mathrm{Uniform}\{-1,+1\},\\
(Z_t,W_t,U_t)^\top\mid X_t,B_t=b
&\sim\mathcal N_3\left(
 \begin{bmatrix}h_t+b/2\\h_t-b/4\\h_t-b/2\end{bmatrix},
 \begin{bmatrix}1&1/4&1/2\\1/4&1&1/2\\1/2&1/2&1\end{bmatrix}\right).
\end{aligned}
```

This last display is the source's statistical factorization, not an alternative causal parent graph. The actual interventional law always generates U before receiving A, then changes only D and its downstream quantities.

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| i,n | Episode index and sample size | iid rows; local check n128; proposed evaluation n1000,2000. |
| t,T | Stage and horizon | T in {2,10,20}; one mechanism; t<=T only. |
| X,Xnext | Observed state vectors | Columns X1_t,X2_t; X_1~N_2(0,I2); next state has shared action-dependent drift. |
| h | Mean state coordinate | (X1+X2)/2; a deterministic abbreviation, not an extra column. |
| U | Hidden current confounder/state | .5N(h-.5,1)+.5N(h+.5,1); never returned. |
| epsilon_K | Mixture label disturbance | Equal probabilities -1,+1; not A or B. |
| epsilon_U | Latent Gaussian disturbance | N(0,1), fresh each stage. |
| g | Latent recommendation propensity | expit(-(u-h)); original t0=0,tu=1,ts=(-.5,-.5). |
| epsilon_A | Assignment disturbance | Uniform(0,1), fresh and independent. |
| A,B | Behavior recommendation | A binary observed, signed B=2A-1; marginal P(B=1 given X)=.5. |
| W | Reward proxy | (h+U)/2+sqrt(.75)*epsilon_W; no conditional B term. |
| Z | Action proxy | (h+U)/2+.75B+sqrt(.75)*epsilon_Z. |
| epsilon_W,epsilon_Z | Proxy disturbances | Independent N(0,1); source covariance recovered by marginalizing U. |
| D,C | Executed action and sign | D=A or 1-A; C=2D-1. Factual D=A, not separately output. |
| Y,mu_0,mu_1 | Reward and conditional arm means | Y_t observed; mu_0=expit(-u/2),mu_1=expit(u/2). |
| expit | Reward and propensity link | expit(x)=1/(1+exp(-x)); bounded reward mean, no state truncation. |
| a,epsilon_Y | Reward-noise width and disturbance | a=.1 paper or .05 code; independent centered Uniform[-a,a]. |
| I2,one_2,epsilon_X | Transition covariance, drift vector and disturbance | Identity2, (1,1), and N_2(0,I2). |
| Sigma | Covariance of (Z,W,U) conditional on X,B | Fixed [[1,.25,.5],[.25,1,.5],[.5,.5,1]], positive definite. |
| horizon,active_t | Structural table fields | horizon=T; active_t=1 if t<=T, otherwise0. Inactive measurement cells are zero padding only. |
| c | Regime multiplier | +1 follow,-1 reverse; C=cB. |
| V,Delta | Value functional and contrast | Defined below; unscaled cumulative mean reward, discount1. |
| Quadrature settings | Local numerical truth recipe | Legendre256/384 on [-40,40], check512; no random truth draws. |
| MC settings | Independent audit | 131072 paired episodes, seed726031, PCG64DXSM; not reported as a full benchmark. |

## Data-generating process and estimand

- **Estimand.** Cumulative policy value contrast (Delta_T). Define V_c(T)=E^c[sum from t=1 to T of Y_t] for follow c=+1 and reverse c=-1, with Delta_T=V_reverse(T)-V_follow(T). Under each regime the recommendation is newly drawn at that regime's current state, D is set by its rule, and its own future states are propagated. Expectation is over the synthetic population, hidden states, recommendation and all disturbances. Units are cumulative reward per episode. Neither regime is claimed optimal; this is not the article's learned regret, not a one-step ATE and not an observational difference of rewards by A.
- **Truth check.** Write h_t=(X1_t+X2_t)/2. For source B=b conditional law U=h-b/2+E, E~N(0,1), the target transition is h_next=(1+cb)h-c/2+cbE+xi with xi~N(0,.5). Thus h_1~N(0,.5). At each step half the probability resets to N(-c/2,1.5); each Gaussian component (p,m,v) contributes the other half p/2 to N(2m-c/2,4v+1.5). This exactly propagates a finite Gaussian mixture. Conditional reward logit is N(cb*m/2-c/4,(v+1)/4). Integrate its expit, average over b and sum t.
- **Numerical precision.** For G normal, E expit(G)=integral expit'(x)P(G>=x)dx. Gauss-Legendre256/384 on [-40,40] avoids loss of resolution for the very wide Gaussian components at T20. Per-expectation tail mass is below 2exp(-40). estimated_error adds twice the policy-value refinement difference, an explicit tail allowance and rounding allowance. It is a refinement diagnostic, not a certified total error bound. The registered tolerance is1e-8; all current estimated errors are below2e-11. A third order512 is checked separately.
- **Independent route.** A B-first conditional-Gaussian Monte Carlo simulation, using no generator simulation code or mixture recursion, propagates each regime separately for131072 paired episodes and reports mean, MCSE and disagreement. Additive noise is integrated out. A6-MCSE+1e-4 audit threshold is recorded independently of the deterministic truth precision. Reflection gives V_follow+V_reverse=T; reward-slope-zero must give T/2 and zero contrast. Generator/source moments and observed transition/reward checks supply further evidence. Refinement checks share a derivation; this is disclosed and not called independent human reproduction.

| Scenario | T | Noise halfwidth a | V_follow | V_reverse | Delta_T |
| --- | --- | --- | --- | --- | --- |
| paper_t2 | 2 | 0.1 | 0.890608036788 | 1.109391963212 | 0.218783926423 |
| code_noise_t2 | 2 | 0.05 | 0.890608036788 | 1.109391963212 | 0.218783926423 |
| paper_t10 | 10 | 0.1 | 4.548346895036 | 5.451653104964 | 0.903306209928 |
| code_noise_t10 | 10 | 0.05 | 4.548346895036 | 5.451653104964 | 0.903306209928 |
| paper_t20 | 20 | 0.1 | 9.128768439937 | 10.871231560064 | 1.742463120127 |
| code_noise_t20 | 20 | 0.05 | 9.128768439937 | 10.871231560064 | 1.742463120127 |

## Benchmark comparison

- **Output and comparator.** Each method returns one Delta_T estimate and, if supported, a95% interval. A proposed proximal method uses sequential Q-bridge evaluation to estimate both fixed-regime values. Compare with a sequential observed-state regression/g-computation baseline that ignores hidden U while using the same observed table. A behavior-only factual mean estimates V_follow as a useful component check, but by itself is not a valid comparator estimate of Delta_T. A latent simulation oracle is used only to score, never as a method input. Policy optimization is a separate extension; a common policy using X,Z and a super-policy additionally using A are not relabeled as the fixed policies defined here.
- **Scoring and replication.** Proposed campaign:1000 attempted iid replicate tables per scenario at n1000 and2000. Assign stable scenario indices s=0,...,5 in the order paper_t2,code_noise_t2,paper_t10,code_noise_t10,paper_t20,code_noise_t20, sample-size index j=0 for n1000 and j=1 for n2000, and replicate k=0,...,999. Derive the integer generator seed with int(numpy.random.SeedSequence([500000,s,j,k]).generate_state(1,dtype=numpy.uint64)[0]). This gives separately derived streams for each scenario/sample-size/replicate cell; every method receives the same generated table within that cell. The generator does not add a scenario key internally, so callers must use this seed derivation for the main campaign. A separate, explicitly paired noise-width sensitivity analysis may use the shared seed int(numpy.random.SeedSequence([600000,h,j,k]).generate_state(1,dtype=numpy.uint64)[0]), with h=0,1,2 for T=2,10,20 and the same h,j,k for the paper/code-noise pair. Its nonreward columns then match by design; those paired tables are not called independent or pooled with the main campaign. Report bias, RMSE, median absolute error and runtime; for intervals report nominal95% coverage and mean length. Publish per-scenario metrics first; any overall metric weights the six scenario cells equally. Log every attempted run. Failed/nonfinite/missing estimates have separate rates; conditional point metrics name their successful denominators. Failed/missing intervals count as noncoverage in attempted-run coverage; report conditional coverage too. Do not silently drop hard long-horizon runs. These1000-replicate experiments, CI results and PFN training have not been executed for this collection task. The local n128 collection checks continue to use seed1729 in every scenario for reproducibility; they are not claimed independent cross-scenario benchmark replicates.

## Materials and access

- **Public materials.** Source links above; JASA Figshare v2 metadata and LSE accepted manuscript specify CC BY4.0. Generator, scalar truth, verify, source ledger and scenario configuration are independently written with attribution. No source PDFs, author archive, private personal records or model weights are bundled. PROVENANCE.md pins the inspected source bytes and records all recipe ambiguities. No permission to relicense third-party assets is inferred.
- **Reproduction and protected materials.** Local contribution folder `proximal-wang-2026-sequential-super-policy-v1/` contains the eight required files, PROVENANCE.md and actual checks. The sibling ZIP contains those files, checks and a per-file SHA256 MANIFEST.json. From the student-package root run `python3 collect.py check ../DGP/NP4/proximal-wang-2026-sequential-super-policy-v1 --run --n 128 --seed 1729`, then pack to the sibling ZIP with a fresh output filename. The current check covers all six scenarios; check and pack need the same Python with NumPy. All settings are shareable teaching settings; this local artifact has not been designated as a hidden official test asset. No remote PR or upload was requested or performed. Scientific acceptance remains pending, particularly review of the target adaptation and exact sequential bridge conditions.
