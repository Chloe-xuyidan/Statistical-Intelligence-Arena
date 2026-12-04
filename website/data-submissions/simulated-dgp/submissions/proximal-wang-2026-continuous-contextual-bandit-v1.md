# Continuous contextual bandits with Gaussian proxies and informative action recommendations

## Research question

- **Primary domain.** `proximal`
- **Keywords.** Contextual bandits; Gaussian proxies; Unmeasured confounding; Super-policy value; Sign-dependent treatment assignment
- **Question and intended use.** How accurately can an observed-data procedure infer the population-optimal value of a single-stage policy that uses the observed state, an action proxy and the behavior agent's recommendation? This contribution reconstructs the continuous-state contextual bandit in Wang, Shi and Qi, Section 6.1. It provides one mechanism family with three recommendation-strength scenarios, for scientific review and subsequent proximal policy evaluation. The scalar target is the optimal super-policy value, not the ATE, the value of one fitted policy, or a claim to have reproduced the paper's learning results.
- **Behavior under test.** The behavior action is associated with the sign of a latent Gaussian state. Proxies supply additional information for causal identification, and the recommendation itself can improve a decision over rules restricted to state and proxy. The reward contrast changes sign with the latent state even though its population ATE is zero. The three epsilon settings change the information carried by the recommendation while retaining the same reward and proxy laws. They are scenarios of one mechanism, rather than three independently counted DGPs.

## Study design and data source

- **Motivation and references.** [Wang, Jiayi; Shi, Chengchun; Qi, Zhengling (2026), *Blessing from Human-AI Interaction: Super Policy Learning in Confounded Environments*](https://doi.org/10.1080/01621459.2025.2574706), *Journal of the American Statistical Association* 121(554), 1384–1397. The [LSE accepted manuscript](https://researchonline.lse.ac.uk/id/eprint/130007/1/SuperRL.pdf), Section 6.1, printed pp.27–28 (PDF pp.28–29 including the cover), specifies the continuous-state law and Table 3. The [journal supplement](https://ndownloader.figshare.com/files/59291100), Section S10/Table S3 (PDF p.56), extends its sample size to 2000. The [versioned journal materials](https://doi.org/10.6084/m9.figshare.30530754.v2) supply [code.zip, file 59291103](https://ndownloader.figshare.com/files/59291103): `code/data_generate.py`, lines 159–188, class `prox_data_simple3`, and `code/single_stage_continuous_run.py`. The code archive SHA-256 is `5b5d36540310d97958e65ab2e54bcdb8ed64c2a02aeb663a770917a4d6cf9cb7`; the generator source SHA-256 is `a01f0daac596352d7cecab6838626d6874bb32bef3db10c864b5c11b9c6a60b7`. These identify the exact reference inspected on 2026-12-03. The accepted manuscript has author order Wang, Qi, Shi; this citation uses the journal page's order. No page-by-page comparison against the journal typeset file is claimed.
- **Population and sampling.** One iid subject with one decision per row; reward is continuous and larger is preferable. The source Table 3 uses n=1000 and 50 simulated datasets; Supplement Table S3 uses n=2000. The source code evaluates learned policies using a noise-free 50000-subject Monte Carlo set. This contribution preserves the structural law and the three epsilon values, with reward noise standard deviation 0.5 following `norm.rvs(scale=0.5)`. The manuscript's shorthand N(0,0.5) alone does not resolve a variance/standard-deviation convention. Paper S is renamed X and R is renamed Y, as in the author code. Local PCG64 seed replay replaces the author's SciPy RandomState substreams; it is not bitwise author-stream reproduction. The analytic population target and its precision audit are derived here. No strategy training or 50-replicate comparison is executed. Local contract checks use n=128, seed 1729; independent distribution diagnostics use n=200000, seed 731091, in each scenario.

## DAG and identification

- **Variables and causal structure.** X is the observed baseline state (paper S), X_latent is the unobserved state U, A is the naturally taken action in historical data, Z is the action proxy, W is the reward proxy, and Y is observed reward. At deployment, the behavior agent supplies A as a recommendation before the final intervention; the final action d can differ from that recommendation. X,Z,A are the admissible decision inputs. W is available for estimating the bridge, not for selecting the policy. In this particular DGP neither proxy has a treatment parent. The proxy and baseline state remain unchanged under the final reward intervention.
- **DAG edges.** `X -> W, X -> Z, X_latent -> A, X_latent -> W, X_latent -> Z, X_latent -> Y, A -> Y`
- **Assumptions.** Iid subjects, no interference, consistency, independent innovations and latent exchangeability Y(d) independent of A given X,X_latent. Proxy exclusions are Y independent of Z given X,X_latent,A, and W independent of (Z,A) given X,X_latent. Treatment positivity holds because each registered epsilon is strictly between zero and one; its minimum conditional probability is at least 0.1. The explicit square-integrable bridge below establishes bridge existence for this law. Consistent general nonparametric recovery also invokes the source Section 3.1 completeness and regularity conditions, which finite moment checks do not prove. A remains available as a natural recommendation before the final intervention; replacing its distribution would define another target. Gaussian rewards are unbounded, so no bounded-reward finite-sample regret theorem is asserted here. At epsilon=0.5 the X_latent-to-A arrow is inactive; the displayed graph is the union over all scenarios.

```mermaid
flowchart LR
X["X (observed baseline state)"] --> W["W (reward proxy)"]
X --> Z["Z (action proxy)"]
X_latent["X_latent (unobserved state)"] --> A["A (behavior action)"]
X_latent --> W
X_latent --> Z
X_latent --> Y["Y (reward)"]
A --> Y
```

## Variables and data-generating process

- **Variables and observed input.** Each method receives the same numeric table with exactly five columns: `X,A,Z,W,Y`. A is binary 0/1; the others have real support. X_latent is called U only inside the private simulator and is `observed=false` in schema.csv. Propensities, bridge values, individual treatment effects, final oracle actions, potential rewards and reference values are not table columns. There are three non-action, non-outcome observed inputs X,Z,W; the baseline state alone is one-dimensional. All three inputs play a role in adjustment or identification. There is no irrelevant padding or high-dimensional claim.
- **Draw order and scenarios.** Draw the latent normal, action uniform and A, then the independent observed normal X, then independent proxy noises and W,Z, then the independent reward noise and Y. Drawing X after A is a sampling factorization, not an A-to-X causal edge. All random draws are subject-level and independent across rows. The three registered scenarios are `original_epsilon_05`, `original_epsilon_07` (default), and `original_epsilon_09`; every other coefficient remains fixed. The configuration key `epsilon` is denoted eta below to distinguish it from disturbances. `reward_noise_sd` is fixed at 0.5. Each table uses a local `Generator(PCG64(seed))` and no global RNG state.

### Structural equations

- **Structural parents.** `X -> W, X -> Z, X_latent -> A, X_latent -> W, X_latent -> Z, X_latent -> Y, A -> Y`

All listed random variables and innovations are mutually independent before deterministic transformations, and independent across subjects. The following Normal notation uses variance as its second argument.

```math
X_i,X_{\mathrm{latent},i}\overset{ind}{\sim}N(0,1),\qquad
B_i\sim\mathrm{Uniform}(0,1),\qquad
\epsilon_{Wi},\epsilon_{Zi}\overset{ind}{\sim}N(0,1),\qquad
\epsilon_{Yi}\sim N(0,0.5^2).
```

```math
p_\eta(u)=\begin{cases}\eta,&u>0,\\1-\eta,&u\le0,\end{cases}\qquad
A_i=1\{B_i<p_\eta(X_{\mathrm{latent},i})\},\qquad
\eta\in\{0.5,0.7,0.9\}.
```

```math
W_i=X_i+3X_{\mathrm{latent},i}+\epsilon_{Wi},\qquad
Z_i=3X_i+X_{\mathrm{latent},i}+\epsilon_{Zi},\qquad
Y_i=X_{\mathrm{latent},i}(A_i-0.5)+\epsilon_{Yi}.
```

```math
Y_i(d)=X_{\mathrm{latent},i}(d-0.5)+\epsilon_{Yi},\qquad d\in\{0,1\},\qquad
\mu_0(x,u)=-u/2,\qquad\mu_1(x,u)=u/2,\qquad
h(w,d,x)=(d-0.5)(w-x)/3.
```

The population policy score and decision below define the target, not additional observed columns. Write phi and Phi for the standard normal density and CDF, and erf for the error function.

```math
v=z-3x,\qquad \rho=2\eta-1,\qquad\rho_a=(2a-1)\rho,\qquad
H(v)=\frac{e^{-v^2/4}}{\sqrt\pi}+\frac v2\mathrm{erf}(v/2),\qquad
m_a(v)=\frac{v/2+\rho_aH(v)}{1+\rho_a\mathrm{erf}(v/2)},\qquad
d^*_{\eta}(x,z,a)=1\{m_a(z-3x)\ge0\}.
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| i,n | Subject index and table size | i=1,...,n iid subjects; source n=1000 or 2000; local contract check n=128. No time or cluster index. |
| X,X_latent,u | Observed and hidden states, and latent argument | Independent mean-zero variance-one normals; X is paper S, X_latent is paper/code U; only X is returned. u denotes a real hidden-state value. |
| B | Action randomization innovation | Independent Uniform(0,1) for each subject. |
| eta,epsilon,p_eta | Scenario strength, config name and propensity | Config `epsilon` is eta=0.5,0.7,0.9, fixed per scenario; p_eta(u)=eta for u>0 and 1-eta otherwise. |
| A,a | Behavior action/recommendation and its realization | A=1{B<p_eta(X_latent)}; a in {0,1} is a realized recommendation, not a replacement final action. |
| epsilon_W,epsilon_Z,epsilon_Y | Independent disturbances | Proxy variances 1; reward SD=0.5, variance 0.25. Independent of each other, X_latent,X,B and across subjects. No shared proxy error. |
| W,Z | Reward and action proxies | W=X+3X_latent+epsilon_W; Z=3X+X_latent+epsilon_Z; neither has an A term. All coefficients are fixed from the source code. |
| Y,Y(d),d | Observed/potential rewards and implemented action | Y=X_latent(A-0.5)+epsilon_Y; Y(d)=X_latent(d-0.5)+epsilon_Y; d in {0,1}. |
| x,z,w | Arguments of observed variables | Real-valued realizations of X,Z,W, respectively. |
| mu_0,mu_1 | Latent-conditional arm means | mu_0(x,u)=-u/2 and mu_1(x,u)=u/2; marginal means given X are both zero. |
| h | Outcome/Q bridge | h(w,d,x)=(d-0.5)(w-x)/3; E[h(W,d,X) given X,X_latent,A]=X_latent(d-0.5). |
| v | Residual action proxy | v=z-3x; random V=Z-3X is Normal(0,2). |
| rho,rho_a | Signed strength and recommendation weight | rho=2eta-1; rho_a=(2a-1)rho. No new randomly drawn parameter. |
| H,m_a | Posterior absolute mean and posterior mean | H(v)=E[abs(X_latent) given V=v]; m_a(v)=E[X_latent given V=v,A=a]; explicit functions are displayed above. |
| d_eta*,V* | Population optimal super-policy and value | d_eta* chooses 1 iff m_A(Z-3X)>=0; V*=E[Y(d_eta*(X,Z,A))]. Policy input excludes W and X_latent. |
| phi,Phi,erf | Standard functions | phi(t)=exp(-t squared/2)/sqrt(2pi); Phi(t)=[1+erf(t/sqrt(2))]/2. |
| t,b_0,b_1 | Population thresholds used below | t>=0 solves t/2=rho H(t), with t=0 when eta=0.5; b_0=t,b_1=-t in the registered grid. Choose d=1 iff v>=b_A. |

## Data-generating process and estimand

- **Estimand.** Optimal super-policy value. $V^*(\eta)=\sup_{d:\mathbb R^2\times\{0,1\}\to\{0,1\}}E[Y\{d(X,Z,A)\}]=\tfrac12E[|m_A(Z-3X)|]$, on the reward scale for the iid source population and one decision. Preserve the joint natural distribution of X,X_latent,Z,W and recommendation A, and replace only the action entering the reward by the selected d. This is the unrestricted measurable (X,Z,A)-policy optimum corresponding to the source super-policy class. The implemented bridge/linear-projection learner can have approximation and sampling regret relative to this target. In the observed-data representation, $V(d)=E[h\{W,d(X,Z,A),X\}]$. The ATE is E[X_latent]=0 and is not the registered target. A fitted-rule value is a different target that would require an independent evaluation sample.
- **Truth check.** Given V=v, X_latent is Normal(v/2,1/2). Reweight this posterior by the sign-dependent recommendation probability to obtain m_a. For rho>=0 in the registered grid, the unique nonnegative threshold t satisfies t/2=rho H(t). Direct Gaussian integration gives

```math
V^*(\eta)=\frac{e^{-t^2/4}}{2\sqrt\pi}\{1-\rho\mathrm{erf}(t/2)\}
+\frac{\rho}{\sqrt{2\pi}}\mathrm{erf}(t/\sqrt2).
```

The population values are **0.28209479177387814**, **0.29685052863260797**, and **0.3474470680509586** for eta=0.5,0.7,0.9 respectively. The associated t values are 0, 0.476759508631153 and 1.21847525061215. The epsilon=0.7 value is the manifest reference. `truth.py` solves the monotone threshold by bisection and records a root-width/floating-point precision diagnostic, with tolerance 1e-10. `verify.py` independently integrates u phi(u) phi(v-u) P(A=1 given u) over two half-domains to find the recommendation-specific threshold and then integrates u times [Phi(u-b_A)-0.5]. It uses Gauss–Legendre orders 96 and 160 on u in [-12,12]. The omitted value is bounded by phi(12), about 2.15e-32; refinement measures quadrature error separately. The independent values differ from the closed form by less than 3e-15 in the local checks. Neither precision diagnostic is presented as a general theorem about numerical error.

An analytic special case gives V*(0.5)=1/(2sqrt(pi)), equal to the optimal X,Z-only value. The optimal X-only value is zero, behavior value is (2eta-1)/sqrt(2pi), and the unobservable U-based oracle value is 1/sqrt(2pi). The oracle is used only to check population ordering, never as a competing observed-data estimator. Independent-label symmetry eta versus 1-eta is also checked. The deterministic integral does not use the generator or truth formula. A separate 200000-subject Monte Carlo audit checks generator moments, treatment probabilities, intervention value, bridge policy value and conditional bridge residual moments. It uses empirical standard errors and a fixed seven-standard-error diagnostic threshold. This MC audit shares the generator, a disclosed dependence. Source Table 3 reports regret of estimated policies; the exact population values above are new derivations for the same DGP, not numbers quoted from that table.

## Benchmark comparison

- **Output and comparator.** A proposed optimal-value task asks for an estimate of V* and, if supported, a 95% confidence interval. Compare a proximal outcome-bridge procedure with the same bridge family but alternative projection models, such as the source Section 4.1 RKHS bridge plus linear projection and a flexible projection. Include an observed-state/propensity-based policy learner that ignores latent confounding as a diagnostic comparator. Every method receives only X,A,Z,W,Y and the same definition of the admissible policy class. Estimated bridges, propensities and policies must be fitted from observed training folds; do not give methods the closed-form policy, U, oracle h or a scenario-specific reference value. For optimal-value inference, use prespecified cross-fitting and account for policy optimization; a CI for a learned rule cannot be scored as a CI for V*. These procedures and interval calibrations remain planned; none was fitted for this contribution.
- **Scoring and replication.** Proposed plan: 50 attempted datasets for each eta at n=1000 and n=2000, matching the source replication count and sample sizes. Within each of six cells, replicate r=1,...,50 uses seed 903000+r, with the same table reused across methods; pairing across cells uses the same seed and preserves the declared marginal laws. Report value-estimation bias/RMSE, valid-estimate fraction, failures, runtime and, for methods that return valid intervals for V*, 95% coverage and interval length. Show cells separately; any pooled score weights all six cells equally. Keep every attempted replicate in the failure-rate denominator and report coverage among valid intervals alongside success-and-coverage over all attempts. An optional learning output is evaluated as the value of the fitted rule on a separate 50000-subject test set with seed 1903000+r, using the latent noise-free reward only in the private evaluator; it is not substituted for V*. Report V*-V(fitted rule) as super-policy regret and, separately, 1/sqrt(2pi)-V(fitted rule) as latent-oracle regret to avoid conflating the two references. This proposal supplies the DGP and truth checks, not completed learning, interval or coverage results.

## Materials and access

- **Public materials.** The DOI, accepted manuscript, supplement and Figshare v2 code links above identify the sources. Figshare v2 metadata and the LSE accepted manuscript specify [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); source attribution is retained. The contribution is an original lightweight implementation of the mathematical law, without redistributing the article PDF, author training library, pseudo-data, or its dependency code. `collection.json/source_artifacts` records the exact source file hashes and version; `card.md` documents noise convention, RNG changes, scalar-target derivation, scope and AI assistance.
- **Reproduction and protected materials.** The sibling folder `proximal-wang-2026-continuous-contextual-bandit-v1/` and corresponding ZIP contain collection.json, card.md, config.json, schema.csv, generator.py, truth.py, verify.py, requirements.txt and local checks. Python >=3.11 is required with `numpy==2.3.5`; CPython 3.12.14 was tested. From `DGP_学生参考包`, run `python3 collect.py check ../DGP/NP3/proximal-wang-2026-continuous-contextual-bandit-v1 --run --n 128 --seed 1729`, then `python3 collect.py pack ../DGP/NP3/proximal-wang-2026-continuous-contextual-bandit-v1 --out ../DGP/NP3/proximal-wang-2026-continuous-contextual-bandit-v1.zip`. Use the same qualified Python interpreter for installation and execution, and a new output filename if a ZIP already exists. All three declared scenarios are checked. Source changes invalidate the check inventory and require rechecking before repacking. The ZIP includes checks and per-file SHA-256 hashes in MANIFEST.json; this proposal is outside it. These local review materials include exact public settings and seeds; no hidden official evaluation assets are created. AI assisted source extraction, derivation, implementation and documentation. Scientific acceptance and another person's independent reproduction remain pending. All deliverables are local, with no GitHub push or PR.
