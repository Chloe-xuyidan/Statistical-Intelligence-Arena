# Proximal value inference in a discrete contextual bandit with an informative behavior recommendation

## Research question

- **Primary domain.** `proximal`
- **Keywords.** Discrete proxies; Unmeasured confounding; Contextual bandit; Super-policy value; Sign-changing treatment effect
- **Question and intended use.** How accurately can proximal methods estimate the population-optimal one-step super-policy value when the behavior agent's original action recommendation contains latent information? This contribution reconstructs the discrete-feature mechanism of Wang, Shi and Qi (2026), Section 6.1. It is a locally runnable candidate for scientific review and subsequent value-inference evaluation. Three epsilon settings belong to one mechanism family.
- **Behavior under test.** Treatment effects change sign with the hidden binary state, even though the population ATE is zero. Weak binary proxies support proximal identification. As the recommendation becomes more informative about the hidden state, an optimal rule using that recommendation can improve on a rule restricted to baseline state and proxy Z. The additional state X is irrelevant here and is preserved as in the source. The policy uses X,Z,A; W is available for estimating a bridge but is not a decision feature.

## Study design and data source

- **Motivation and references.** [Wang, Jiayi; Shi, Chengchun; Qi, Zhengling (2026), Blessing from Human-AI Interaction: Super Policy Learning in Confounded Environments](https://doi.org/10.1080/01621459.2025.2574706), *Journal of the American Statistical Association* 121(554), 1384–1397. The [LSE accepted manuscript](https://researchonline.lse.ac.uk/id/eprint/130007/1/SuperRL.pdf), Section 6.1 and Table 2, specifies the discrete design at PDF pp.27–28 (printed pp.26–27); Section 3.1 and Algorithm 1 supply the identification and super-policy class. This accepted version is not claimed to be the final journal typeset file. Its SHA-256 is `3257dbcb72ba246c459a5db17460d20b06d91fae5391085198b4f2b5ccfc1aa5`. [Journal supplemental materials v2](https://doi.org/10.6084/m9.figshare.30530754.v2) provide `code.zip` and `JASA-supp.pdf`; the generator is `code/data_generate.py:prox_data_tabular`, lines 16–46, and the driver is `single_stage_tabular_run.py`. Supplement S10/Table S2, PDF p.56, adds n=10000. Preserve the original binary law, epsilon grid and proxy strengths. Rename source S/R to X/Y. Interpret the manuscript's ambiguous N(0,0.5) via the explicit author-code standard deviation 0.5. Use a new local PCG64 seed stream and derive exact population target values rather than reproduce fitted-policy regret. The code archive SHA-256 is `5b5d36540310d97958e65ab2e54bcdb8ed64c2a02aeb663a770917a4d6cf9cb7`; file-level fingerprints and differences are in card.md.
- **Population and sampling.** One iid subject per row, one decision and one continuous reward. The source main simulation uses n=5000 and 50 replicate datasets; the supplement uses n=10000. The local collection check uses n=128, seed 1729, and all three original epsilon scenarios; a separate local source-size schema/replay check uses n=5000. No 50-replicate learning or CI benchmark is claimed as completed. The proposed comparison uses 50 attempted independent tables at each n in {5000,10000} and each scenario, with seed 2026120300+1000*k+r, where k=0,1,2 indexes epsilon=0.5,0.7,0.9 and r=1,...,50. A scenario's n=5000 and n=10000 tables may reuse the seed to pair sizes; no cross-size independence is assumed. Different replicate seeds give separate tables, and every method receives the same table within each run. Coefficients are fixed per scenario; there are no shared random cluster effects.

## DAG and identification

- **Variables and causal structure.** X is the observed binary state (paper S); X_latent is the hidden binary confounder (paper U). A is the behavior action, Z is the action-inducing proxy, W is the reward-inducing proxy, and Y is the continuous reward (paper R). The diagram and matching parent declarations describe epsilon=0.7 or 0.9: X_latent causes A,Z,W,Y, and A causes Y. At epsilon=0.5, p_A is constant and X_latent -> A vanishes; the displayed union graph is a nonminimal supergraph for that unconfounded scenario, whose minimal graph omits this edge. X is isolated and irrelevant. In deployment A is first recommended by the same behavior agent; a rule then executes B=d(X,Z,A). B is not a generated column. Intervening on the reward's executed action must not overwrite the A supplied to d. Disturbances are independent as specified below and are omitted from the substantive graph.
- **DAG edges.** `X_latent -> A, X_latent -> Z, X_latent -> W, X_latent -> Y, A -> Y`
- **Assumptions.** Subjects are independent; consistency Y=Y(A), no interference, and latent exchangeability Y(b) independent of A given X,X_latent hold under the stated draws. Proxy exclusions are Y independent of Z given X,X_latent,A and W independent of (Z,A) given X,X_latent. Both proxies are relevant (0.4 differs from 0.6). The binary conditional matrices have full rank, and all observed bridge matrices are invertible in the registered scenarios. The bridge q below exists. Treatment positivity holds because epsilon is strictly between zero and one; the endpoints are not included. The same unmodified recommendation process must be available before the final action at deployment. The policy class excludes W and all latent or oracle inputs. The two X-only arm means tie; action 0 breaks ties. Gaussian noise is unbounded, so bounded-reward regret theorems are not automatically asserted for this noise law.

```mermaid
flowchart LR
X["X (observed irrelevant state)"]
X_latent["X_latent (unobserved confounder)"] --> A["A (behavior action and recommendation)"]
X_latent --> Z["Z (action-inducing proxy)"]
X_latent --> W["W (reward-inducing proxy)"]
X_latent --> Y["Y (continuous reward)"]
A --> Y
```

## Variables and data-generating process

- **Variables and observed input.** The common observed numeric table has exactly X,A,Z,W,Y. X,A,Z,W are 0/1; Y is real-valued with unbounded support. The hidden state is recorded as unobserved in schema.csv and is never returned by generate. No reference value, individual treatment effect, bridge, propensity, intervention output or latent state is a method input column. Non-action/non-reward input dimension is 3 (X,Z,W), with 2 informative proxy inputs. The decision class has 3 inputs (X,Z,A), of which Z,A are informative. X is an irrelevant coordinate, not high-dimensional confounding.
- **Draw order and scenarios.** Draw X_latent, then A, then independent X, then W and Z, then the independent reward disturbance. Each is a subject-level draw. A,W,Z use mutually independent uniforms conditional on X_latent. The local generator uses NumPy Generator(PCG64(seed)) and returns numeric lists; it preserves the source law, not its scipy/RandomState bit stream. Three named scenarios epsilon-0p5, epsilon-0p7 and epsilon-0p9 vary only epsilon. Proxy probabilities and reward noise remain fixed. Source scale lambda=1; lambda=0 and zero noise are verification-only special cases, not added scenarios or families.

### Structural equations

- **Structural parents.** `X_latent -> A, X_latent -> Z, X_latent -> W, X_latent -> Y, A -> Y`

All disturbances are independent across subjects. For each subject i, latent and observed baseline draws are independent:

```math
X_{\mathrm{latent},i}\sim\mathrm{Bernoulli}(1/2),\qquad
X_i\sim\mathrm{Bernoulli}(1/2),\qquad
X_i\perp X_{\mathrm{latent},i}.
```

```math
\epsilon_{A,i},\epsilon_{W,i},\epsilon_{Z,i}\overset{ind}{\sim}\mathrm{Uniform}(0,1),\qquad
p_A(u)=\varepsilon(1-u)+(1-\varepsilon)u,\qquad p_P(u)=0.4+0.2u,
```

```math
A_i=\mathbb{1}\{\epsilon_{A,i}<p_A(X_{\mathrm{latent},i})\},\qquad
W_i=\mathbb{1}\{\epsilon_{W,i}<p_P(X_{\mathrm{latent},i})\},\qquad
Z_i=\mathbb{1}\{\epsilon_{Z,i}<p_P(X_{\mathrm{latent},i})\}.
```

```math
\epsilon_{Y,i}\sim N(0,0.5^2),\qquad
Y_i=\lambda(X_{\mathrm{latent},i}-1/2)(A_i-1/2)+\epsilon_{Y,i},\qquad
\lambda=1,\quad\varepsilon\in\{0.5,0.7,0.9\}.
```

The reward disturbance is independent of X,X_latent and the three uniforms. The fixed-action counterfactuals, explicit conditional arm means and bridge are

```math
Y_i(b)=\lambda(X_{\mathrm{latent},i}-1/2)(b-1/2)+\epsilon_{Y,i},\quad b\in\{0,1\},
\qquad \mu_0(u)=\lambda(1/4-u/2),\quad \mu_1(u)=\lambda(u/2-1/4),
\qquad E[Y(0)\mid X]=E[Y(1)\mid X]=0,
\qquad q(w,b,x)=5\lambda(w-1/2)(b-1/2).
```

Define Bernoulli masses and the posterior used to characterize, but not supply, the oracle decision rule:

```math
f_A(a\mid u)=p_A(u)^a\{1-p_A(u)\}^{1-a},\qquad
f_Z(z\mid u)=p_P(u)^z\{1-p_P(u)\}^{1-z},\qquad
m_u(z,a)=\tfrac12 f_A(a\mid u)f_Z(z\mid u),\qquad
r(z,a)=\frac{m_1(z,a)}{m_0(z,a)+m_1(z,a)}.
```

```math
E[Y(b)\mid X=x,Z=z,A=a]=\lambda\{r(z,a)-1/2\}(b-1/2),\qquad
B_i=d^*(X_i,Z_i,A_i),\quad d^*(x,z,a)=\mathbb{1}\{r(z,a)>1/2\},
\qquad V_{\mathrm{sup}}^*=\frac{\lambda}{4}\sum_{z=0}^1\sum_{a=0}^1|m_1(z,a)-m_0(z,a)|
=\frac{\lambda}{4}\max\{|1-2\varepsilon|,0.2\}.
```

For the positive source lambda, ties choose 0. The rule is B=Z at epsilon=0.5, and B=1-A at epsilon=0.7 or 0.9. The conditional means, posterior and q are analytical descriptions, not additional generated columns. The oracle policy B equation describes evaluation after the factual observed-data draw; it does not introduce a new parent into the factual Y equation or overwrite A.

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| i,n | Subject index and table size | i=1,...,n iid rows; source sizes n=5000,10000; collection smoke size 128. |
| X_latent,u | Hidden state and its possible value | Independent Bernoulli(1/2); paper U; never an observed column. |
| X,x | Available state and its possible value | Bernoulli(1/2), independent of the rest; paper S; irrelevant in this specific design. |
| A,a | Factual action and later recommendation | Binary draw using p_A; a in r is the recommendation cell, retained during policy execution. |
| W,Z,w,z | Reward and action proxies and their values | Binary independent draws conditional on X_latent; both use p_P(0)=0.4,p_P(1)=0.6. |
| epsilon_A,epsilon_W,epsilon_Z | Draw disturbances | Independent Uniform(0,1), independent of baseline variables and reward noise; subject-level. |
| epsilon_Y | Reward disturbance | Independent Gaussian, mean 0 and SD 0.5 (variance 0.25), chosen from the explicit author-code scale argument. |
| varepsilon | Behavior information parameter | Fixed per table at 0.5,0.7,0.9 from source Table 2; not the reward disturbance. |
| lambda | Reward scale | Fixed 1 in every declared scenario; zero is a verification-only null. |
| p_A,p_P | Conditional Bernoulli probabilities | p_A(u)=varepsilon(1-u)+(1-varepsilon)u; p_P(u)=0.4+0.2u. |
| Y,Y(b),b | Factual reward, fixed-action potential reward and intervention | Y=Y(A); b=0 or 1 replaces only the executed action in the reward equation. Units are reward. |
| mu_0,mu_1 | Latent conditional arm means | Explicit expressions above; their X-only marginal means are both zero. |
| q | Reward bridge | 5 lambda (w-1/2)(b-1/2), independent of x; estimated from data by comparators, not provided as an oracle input. |
| f_A,f_Z,m_u,r | Mass functions, joint latent-cell mass and posterior | Fully specified above; m_u is P(X_latent=u,Z=z,A=a), marginalizing irrelevant X and W. |
| d*,B | Optimal super-policy and executed action | Class is maps from (X,Z,A) to binary actions, excluding W; ties go to 0; B is evaluation-only. |
| V_sup* | Primary scalar target | Maximum population expected reward in that policy class; full definition below. |

## Data-generating process and estimand

- **Estimand.** Optimal super-policy value. Define V_sup*=max over d:{0,1}^3 to {0,1} of E[Y(d(X,Z,A))], where the expectation is over the original subject population, proxy draws, behavior recommendation and independent reward noise. The horizon is one decision; larger mean reward is better. The policy receives the original A before executing its own B; replacing that input with a predicted A changes the target. W supports proximal estimation but is excluded from this policy class. Deterministic rules suffice since value is linear in action probabilities. This is not an ATE: E[Y(1)-Y(0)]=0 while conditional effects are -1/2 and +1/2.
- **Truth check.** The symmetric binary proxy Z has accuracy 0.6; a relabeled A has accuracy max(varepsilon,1-varepsilon). With equal latent prior and independent signals given the state, the stronger signal resolves disagreements. Bayes accuracy is max(0.6,varepsilon,1-varepsilon). Reward is +1/4 for matching the latent state and -1/4 otherwise, proving the closed form in the equations. Values are 0.05,0.10,0.20 at epsilon=0.5,0.7,0.9. XZ-only optimum is 0.05; X-only optimum is 0; behavior value is (1-2epsilon)/4; full-information optimum is 0.25. The corresponding full-information regrets of the optimal super-policy are 0.20,0.15,0.05. These are derived population values, not published finite-sample Table 2 regrets. truth.py uses the closed form with an 8-ulp arithmetic diagnostic (~1.78e-15), tolerance 1e-12. verify.py independently enumerates all 32 latent states and 256 policies using rational arithmetic and solves observed 2-by-2 bridge equations. It verifies exact bridge residuals and policy-cell scores, reverses the recommendation signal, checks zero treatment-path and no-confounding special cases, audits 200000 generator draws and separately evaluates 100000 scalar draws with a different RNG. Monte Carlo diagnostic uncertainty is recorded separately and does not determine truth precision.

## Benchmark comparison

- **Output and comparator.** Primary inference output is a scalar estimate of V_sup* and optionally a nominal 95% interval. An observable-data baseline estimates the tabular q by solving E[q(W,b,X)|Z,X,A=b]=E[Y|Z,X,A=b], projects q onto each (X,Z,A) cell, maximizes over b and averages the maximum projection over the observed feature distribution. Other value estimators must target the same population optimum using exactly the same five observed columns. W may enter estimation but not the target decision rule. Restricted X-only and XZ-only policy optima are separate decision-class comparisons, not estimators of the same scalar target; report their own policy values/regret separately. Empty cells, singular bridge matrices or numerical failures are recorded, not silently repaired with oracle information. Ridge or other regularization, if used, must be declared as a distinct comparator. The authors' evaluation helper predicts A from (S,Z) before evaluating the policy; this package instead retains the original A, matching the paper's policy definition. No numerical reproduction of that helper or Table 2 is claimed.
- **Scoring and replication.** The proposed, unexecuted benchmark uses 50 attempted replicates per n and epsilon with the seed schedule above and common replicate tables across methods. For V_sup* report bias, RMSE and runtime by scenario/size, plus failure rate. If intervals are returned, report 95% empirical coverage and mean interval length; count missing/failed intervals as noncoverage out of all 50 attempted runs, and show successful-run length with its denominator. Point bias/RMSE are conditional on finite successful outputs and must be accompanied by the success count and failure rate. Aggregate scenarios with equal 1/3 weight within each n; retain scenario-level values and never hide failed runs. For policy learning report value of each learned rule and regret relative to the optimal rule in the declared class, optionally also full-information regret relative to 0.25. Keep these references distinct. If a fitted policy value is estimated, state its training/evaluation split and do not substitute it for V_sup*. No coverage or learned-policy ranking is reported as observed in this collection contribution.

## Materials and access

- **Public materials.** The journal DOI, LSE accepted manuscript and [Figshare version 2](https://doi.org/10.6084/m9.figshare.30530754.v2) are the cited sources. The LSE cover and Figshare metadata declare CC BY 4.0. Source archive/file hashes, the noise convention, author-order differences and evaluation-helper discrepancy are documented in card.md. Local code is an independent implementation of the attributed law; author archives, papers and real data are not bundled. Local implementation/documentation are offered under CC BY 4.0 with attribution and adaptation notice in card.md. AI assisted extraction, derivation, coding and verification; no named scientific reviewer or independent human replication is claimed.
- **Reproduction and protected materials.** The accompanying local folder and ZIP are named proximal-wang-2026-discrete-contextual-bandit-v1. They contain collection.json, card.md, config.json, schema.csv, generator.py, truth.py, verify.py, requirements.txt, checks/report.json and checks/sample.json; the ZIP additionally contains the generated MANIFEST.json. All three exact settings and truth computations are available in this local review package. No hidden evaluation assets or trained checkpoints are claimed. From the student package root, install the contribution requirements, then run `python3 collect.py check ../DGP/NP2/proximal-wang-2026-discrete-contextual-bandit-v1 --run --n 128 --seed 1729`; all scenarios are checked. Repack only after a fresh passing check using a new output name. The proposal follows the seven required template sections and matching DAG/parent declarations. Local proposal checks are recorded in the accompanying checks; no GitHub upload, pull request or external submission is performed. Scientific acceptance and duplicate-family approval remain with the project reviewers.
