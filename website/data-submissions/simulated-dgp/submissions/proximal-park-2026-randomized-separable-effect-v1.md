# Randomized proximal conditional separable effects with hidden event-outcome confounding

## Research question

- **Primary domain.** proximal
- **Keywords.** Randomized treatment; Conditional separable effects; Post-treatment event; Proxy variables; Hidden confounding; Treatment-variable interactions
- **Question and intended use.** Estimate the conditional separable effect (CSE) of an outcome-directed treatment component while fixing an event-directed component at zero, among individuals event-free under that component. This is a candidate mechanism for evaluation of proximal inference after randomized treatment. Randomization removes treatment confounding but leaves hidden confounding between the post-treatment event and the outcome.
- **Behavior under test.** Recover a population CSE of 2 using observable proxies rather than the hidden common cause. Merely comparing treated and untreated survivors conditions on different event processes and does not target this CSE. Unlike the previously collected observational Park mechanism, treatment here is independent Bernoulli(0.5), `Z` is not treatment-dependent, and `Z` enters the event law directly.

## Study design and data source

- **Motivation and references.** Chan Park, Mats J. Stensrud and Eric J. Tchetgen Tchetgen, [*Proximal causal inference for conditional separable effects*](https://doi.org/10.1093/jrsssb/qkag051), JRSS-B 88(4), 1385-1406 (2026). The reconstruction uses Section 6 and Supplement A.7/A.9.1 of [arXiv:2402.11020v6](https://arxiv.org/abs/2402.11020v6), printed pages 19-20, 42-45 and 49-50, respectively. The public parameter and experimental scripts are pinned below. All coefficients come from the experimental setting; no empirical SWOG records are used.
- **Source and code reconciliation.** The contribution uses $X_1(0)$ in $D(0)$ as specified by A.9.1; the pinned R script instead uses `X1A1` in `PrD1A0`. This paper-aligned correction is explicit. It retains the R script's cap of 0.99 on event-free probability because the uncapped displayed exponential can exceed 1 on Gaussian support. Consequently this is an `adapted_from_source` reconstruction, not a claim to execute the R script literally. NumPy random streams and raw-scale column names are also local implementation choices. The exact bridge expressions derived for the uncapped exponential law are not asserted to remain exact for the capped law.
- **Population and sampling.** Simulated iid individuals with five baseline covariates, two scalar proxies and one hidden scalar common cause. There is one post-treatment covariate stage ($T=1$) and a terminal event $D_2$, stored as `D`. The source sample sizes are $N\in\{500,1000,1500,2000\}$ with 1000 attempted replicates per size. One generator call returns one table with the requested `n` and `seed`; no clustering or interference is introduced.

## DAG and identification

- **Variables and causal structure.** `X_latent` is the hidden $U$; `X0` and `X1` are five-dimensional vectors. `Z` is a proxy allowed to affect `D`; `W` is an outcome proxy. `A` has no incoming baseline or latent arrows because it is randomized. `Y_star` is the internal response, and `Y` its event-masked observation. The factual graph below collapses $A_Y=A_D=A$; interventions on $a_Y,a_D$ are defined in the equations. `D -> Y` is a storage/availability arrow, not a numerical causal effect of assigning an outcome to deceased individuals.
- **DAG edges.** `X_latent -> Z, X_latent -> W, X_latent -> X1, X_latent -> D, X_latent -> Y_star, X0 -> Z, X0 -> W, X0 -> X1, X0 -> D, X0 -> Y_star, A -> X1, A -> D, A -> Y_star, Z -> D, W -> Y_star, X1 -> D, X1 -> Y_star, D -> Y, Y_star -> Y`
- **Assumptions.** Consistency and separable treatment components; known randomization (A2-prime); event-free positivity; $A_Y$-partial isolation; latent dismissible conditions; and the experimental proxy, completeness and bridge-existence assumptions of Supplement A.7/Theorem A.3. Experimental identification permits `Z -> D` and uses bridges $\xi_1,p_1$ solving (S.26)-(S.27), with $p_0=1/\Pr(A=0)=2$. The generator encodes the probability law and CSE but does not prove bridge existence for the capped law. Scientific review must assess that adaptation. Uniform boundedness of Gaussian variables is not claimed.

```mermaid
flowchart LR
    X_latent["X_latent (hidden common cause)"]
    X0["X0 (baseline covariates)"]
    Z["Z (event proxy)"]
    W["W (outcome proxy)"]
    A["A (randomized treatment)"]
    X1["X1 (post-treatment covariates)"]
    D["D (terminal event)"]
    Y_star["Y_star (internal outcome response)"]
    Y["Y (event-masked observation)"]
    X_latent --> Z
    X_latent --> W
    X_latent --> X1
    X_latent --> D
    X_latent --> Y_star
    X0 --> Z
    X0 --> W
    X0 --> X1
    X0 --> D
    X0 --> Y_star
    A --> X1
    A --> D
    A --> Y_star
    Z --> D
    W --> Y_star
    X1 --> D
    X1 --> Y_star
    D --> Y
    Y_star --> Y
```

## Variables and data-generating process

- **Variables and observed input.** Each row contains `X0_1`-`X0_5`, `Z`, `W`, `A`, `D`, `X1_1`-`X1_5`, `Y`: 15 finite numeric columns. `A,D` are binary; the rest are continuous, except the sentinel point mass in `Y`. Methods must exclude `D=1` outcome entries from outcome fits and handle them as unavailable. Hidden $U$, both counterfactual covariate vectors, potential events/outcomes, event probabilities, bridge functions and truth are not observable inputs. Every comparator receives the same raw-scale table and known randomization probability 0.5.
- **Draw order and scenarios.** Use one local `Generator(PCG64(seed))` per table: draw $U,X_0,Z,W$, both $X_1(a_D)$ vectors, both $D(a_D)$ indicators, randomized $A$, then the selected factual outcome disturbance. Select $X_1(A),D(A)$ and mask the outcome. Potential-arm covariate draws have independent innovations. The only registered scenario is `experimental_u1_arm_matched`, with all coefficients fixed below and $U\sim N(0,1)$. Changing a seed or sample size does not create a new family. Outcomes are returned on the source's raw `DataOriginal` scale before estimator-specific standardization and sample reordering.

### Structural equations

- **Structural parents.** `X_latent -> Z, X_latent -> W, X_latent -> X1, X_latent -> D, X_latent -> Y_star, X0 -> Z, X0 -> W, X0 -> X1, X0 -> D, X0 -> Y_star, A -> X1, A -> D, A -> Y_star, Z -> D, W -> Y_star, X1 -> D, X1 -> Y_star, D -> Y, Y_star -> Y`

```math
\begin{aligned}
U_i=X_{\mathrm{latent},i},\quad &(U_i,X_{0i1},\ldots,X_{0i5})\sim\mathcal N_6(0,I_6),\\
Z_i&=0.1\sum_{j=1}^5X_{0ij}-1.5U_i+\epsilon_{Z,i},\\
W_i&=0.1\sum_{j=1}^5X_{0ij}+2U_i+\epsilon_{W,i},\\
X_{1ij}(a_D)&=0.015(2a_D-1)+0.02X_{0ij}+0.05U_i+\epsilon_{X1,ij}(a_D),\\
\eta_i(0)&=-0.5+0.075Z_i+0.01\sum_{j=1}^5X_{0ij}+0.02\sum_{j=1}^5X_{1ij}(0)+0.1U_i,\\
\eta_i(1)&=-0.5-0.15Z_i+0.01\sum_{j=1}^5X_{0ij}-0.02\sum_{j=1}^5X_{1ij}(1)-0.2U_i,\\
s_i(a_D)&=\min\{0.99,\exp(\eta_i(a_D))\},\\
D_i(a_D)&=\mathbf 1\{\epsilon_{D,i}(a_D)<1-s_i(a_D)\},\\
A_i&=\mathbf 1\{\epsilon_{A,i}<0.5\},\qquad A_{Y,i}=A_{D,i}=A_i,\\
\mu_0(x_0,x_1,w,u)&=2+0.05\sum_{j=1}^5x_{0j}+0.02\sum_{j=1}^5x_{1j}+0.1w+1.5u,\\
\mu_1(x_0,x_1,w,u)&=4+0.05\sum_{j=1}^5x_{0j}+0.02\sum_{j=1}^5x_{1j}+0.1w+1.5u,\\
Y_i^*(a_Y,a_D)&=\mu_{a_Y}\{X_{0i},X_{1i}(a_D),W_i,U_i\}+\epsilon_{Y,i}(a_Y,a_D),\\
X_{1i}&=X_{1i}(A_i),\qquad D_i=D_i(A_i),\qquad
Y_i=(1-D_i)Y_i^*(A_i,A_i).
\end{aligned}
```

All Gaussian disturbances in these equations are independent standard normals. Each $\epsilon_{D,i}(a_D)$ and $\epsilon_{A,i}$ is independent Uniform$(0,1)$; all primitive draws are independent across individuals, Gaussian coordinates and potential treatment arms. The generator directly calls a Bernoulli sampler, which implements the same law as the uniform-threshold equations. Only the selected factual outcome error is sampled: independent errors across counterfactual outcome arms describe one compatible coupling, not a claimed individual constant treatment effect. $Y_i^*$ has outcome meaning only when $D_i(a_D)=0$; the product defines finite storage elsewhere.

The mechanism is labelled `interactions=true`. With observed $X_1=X_1(A)$, the arm-specific event predictors can equivalently be written as

```math
\eta_i(A_i)=-0.5+0.01\sum_{j=1}^5X_{0ij}+0.02\sum_{j=1}^5X_{1ij}+0.075Z_i+0.1U_i
+A_i\left(-0.04\sum_{j=1}^5X_{1ij}-0.225Z_i-0.3U_i\right).
```

Thus the event predictor contains $A_i\sum_jX_{1ij}$, $A_iZ_i$ and $A_iU_i$ interactions. The U interaction is internal and does not expose U to methods. These products are implied by the source's treatment-specific coefficients; they introduce no new scenario or change to the generator. Within fixed treatment arms the predictor remains additive, and there are no added covariate-covariate products.


| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $i,j,n,T$ | Individual, coordinate, table size, follow-up stage | $i=1,\ldots,n$; $j=1,\ldots,5$; $T=1$; one row per iid individual. Source sizes are 500, 1000, 1500, 2000; local collection size is 128. |
| $U_i=X_{\mathrm{latent},i}$ | Hidden common cause | Standard normal, independent of the five baseline coordinates. Internal only. |
| $X_{0ij}$, graph node `X0` | Baseline covariates | Five independent standard normals, columns `X0_1` through `X0_5`. Vector nodes expand coordinatewise. |
| $Z_i$ | Event proxy | Mean $0.1\sum X_0-1.5U$, variance 1. It is baseline and may cause the event; no treatment term occurs. Column `Z`. |
| $W_i$ | Outcome proxy | Mean $0.1\sum X_0+2U$, variance 1. Column `W`. |
| $a_D,a_Y$ | Fixed intervention indices | Each is 0 or 1. The observed two-arm trial has $A_Y=A_D=A$; the estimand fixes $a_D=0$ and contrasts $a_Y=1$ versus 0. |
| $A_i$ | Randomized treatment | Bernoulli$(0.5)$ independent of all baseline and potential variables. Column `A`; known randomization probability is 0.5. |
| $X_{1ij}(a_D)$, graph node `X1` | Potential post-treatment covariate | Intercept $-0.015$ at 0 and $0.015$ at 1, slopes 0.02 on $X_{0ij}$ and 0.05 on $U_i$, variance 1. Only $X_1(A)$ is output as `X1_1` through `X1_5`. |
| $\eta_i(0),\eta_i(1)$ | Event-free log predictors before capping | Complete formulas above. Intercepts $-0.5$; baseline slope 0.01; $X_1$ slopes $0.02,-0.02$; $Z$ slopes $0.075,-0.15$; $U$ slopes $0.1,-0.2$ in arm order 0,1. |
| $s_i(a_D)$, cap 0.99 | Event-free probability | $\min\{0.99,e^{\eta_i(a_D)}\}$; fixed cap from author code. Implemented as $\exp\{\min(\eta_i,\log 0.99)\}$ for numerical stability. |
| $D_i(a_D)$, $D_i$ | Terminal event at time 2 | Bernoulli$(1-s_i(a_D))$; observed $D=D(A)$, column `D`. $D=0$ means outcome available. |
| $\mu_0,\mu_1;x_0,x_1,w,u$ | Explicit outcome arm means and arguments | Complete formulas above, common slopes $(0.05,0.02,0.1,1.5)$ and intercepts 2,4. The arguments are realizations of $(X_0,X_1,W,U)$. |
| $Y_i^*$, graph node `Y_star` | Internal outcome response | $\mu_{a_Y}+\epsilon_Y$, variance 1 on the event-free set. Never exported as a complete outcome column. |
| $Y_i$ | Stored observation | $(1-D_i)Y_i^*(A_i,A_i)$, column `Y`. Its value 0 when $D=1$ is an unavailable-outcome sentinel; methods must mask it using `D`. The graph arrow `D -> Y` describes this storage rule. |
| $\epsilon_Z,\epsilon_W,\epsilon_{X1},\epsilon_Y$ | Gaussian innovations | Each Normal$(0,1)$; independent across rows, components and potential-arm labels. Fixed variances, not randomly sampled hyperparameters. |
| $\epsilon_D,\epsilon_A$ | Bernoulli innovations | Each Uniform$(0,1)$; independent of Gaussian draws and one another. |
| All numeric coefficients | Fixed source settings | Supplement A.9.1; author `0.DGP.R` experimental branch. The 0.99 cap is a code setting; the $X_1(0)$ index in $D(0)$ follows the paper. No parameter draws across tables. |


## Data-generating process and estimand

- **Estimand.** CSE. $\tau=\psi(1)-\psi(0)$, where $\psi(a_Y)=E[Y^*(a_Y,0)\mid D(0)=0]$. The contrast is on the raw continuous outcome scale in the iid simulation population, at terminal time 2 after one covariate stage. Both means use the same event-free population since the event mechanism does not involve $a_Y$. The common non-intercept outcome terms cancel in conditional expectation, giving $\tau=4-2=2$. This result is unchanged by the documented survival cap and arm-index correction.
- **Truth check.** `truth.py` returns the analytic value 2 and numerical approximation error 0. Independently, `verify.py` computes $\psi(a_Y)=E[\mu_{a_Y}\,s(0)]/E[s(0)]$ by reducing the joint Gaussian event predictor and shared outcome mean to one standard-normal integration variable. Composite Simpson integration on $[-10,10]$ with 4096/8192 intervals gives approximately $\psi(0)=1.99311830148$, $\psi(1)=3.99311830148$ and their difference $2.000000000000001$. The maximum arm-mean resolution change is $2.4\times10^{-14}$ in the executed check; this is a numerical diagnostic, not a uniform error theorem. It also checks a zero-$A_Y$-effect special case, a separate rowwise reconstruction of all observed columns, the direct `Z -> D` path, randomization diagnostics, probability extremes and observation masking. No bridge or estimator is fitted by these checks.

## Benchmark comparison

- **Output and comparator.** Proposed evaluation compares the paper's experimental proximal CSE estimator using PMMR nuisance fitting (A.7) with its no-unmeasured-confounding CSE comparator (A.8), which treats `Z,W` as measured confounders. Each returns a point estimate and, when supported, a 95% interval. Both use identical observable tables and the same randomization probability; neither receives $U$ or oracle functions. This package contains the mechanism and its checks; it does not implement or execute these estimator comparisons.
- **Scoring and replication.** The proposed grid follows 1000 attempted replicates at each source size 500,1000,1500,2000. Use seed $r$ for replicate $r=1,\ldots,1000$ at each size, shared across methods; cross-size pairing is allowed, but scores are reported separately by size. Report bias, RMSE, empirical standard error, 95% coverage and interval length. Keep failed/absent estimates in the attempted count, publish each method's failure rate and successful-run denominator, and count missing/invalid intervals as noncoverage for unconditional attempted-replicate coverage; give conditional successful-interval coverage separately. There is one scenario, so no scenario weighting. These are proposed rules; the source's 1000-replicate study, bootstrap and coverage calculations have not been rerun. Actual local validation is an all-scenario `n=128, seed=1729` collection check plus the bounded checks embedded in `verify.py`.

## Materials and access

- **Public materials.** The article and versioned preprint above, [author parameter file](https://github.com/qkrcks0218/PCSE/blob/35760c4b441a5fe8881b9fc5683e7fc52d6695f9/Section6_Simulation/0.DGP.R) and [experimental replication script](https://github.com/qkrcks0218/PCSE/blob/35760c4b441a5fe8881b9fc5683e7fc52d6695f9/Section6_Simulation/1.Est_PMMR_Exp.R), both at commit `35760c4b441a5fe8881b9fc5683e7fc52d6695f9`. The local source PDF SHA-256 is `f0b21328c38a59a75d290b91a621bf8d11e92e5444f5c72d5371602983cf2613`. The independently authored Python files transcribe the probability law and do not redistribute the article, R code or SWOG data. A redistribution license for the author's code was not established; availability of a link is not a permission grant.
- **Reproduction and protected materials.** Use Python 3.11+ with `pip install -r requirements.txt` in the contribution directory (validated with Python 3.12.14/NumPy 2.3.5). From the project root containing `DGP/` and `DGP_学生参考包/`, run:

  ```bash
  python3 DGP_学生参考包/collect.py check DGP/NP6/proximal-park-2026-randomized-separable-effect-v1 --run --n 128 --seed 1729
  ```

  `proximal-park-2026-randomized-separable-effect-v1.zip` contains the full generator, fixed configuration, schema, scalar truth, verification code, mechanism card, check report/sample and per-file SHA-256 manifest. The proposal is a separate Markdown file beside the ZIP. These are local deliverables for maintainer review; no PR, upload or external submission is performed. Source interpretation, the capped-law bridge conditions, independent reproduction and independent mechanism counting against observational P9 remain pending scientific review.
