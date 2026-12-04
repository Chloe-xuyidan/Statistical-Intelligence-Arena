# Proximal ATE under proxy exclusion failure and shared outcome noise

## Research question

- **Primary domain.** `proximal`
- **Keywords.** Invalid proxy; Assumption violation; Shared innovation; Latent effect modification; Average treatment effect
- **Question and intended use.** How do proximal and conventional observed-data estimators behave when a candidate outcome proxy is directly affected by the treatment proxy, invalidating a proximal exclusion restriction? This contribution implements the fixed Appendix I.2 mechanism of Cui et al. (2024) as a local reproducible stress-test candidate. Its population ATE is 0.5. It is a deliberate violation case, and must be distinguished from regular identified proximal cases when evaluating methods or counting contributions.
- **Behavior under test.** The 1.5 Z term in W violates W independent of (Z,A) conditional on the hidden confounder and X. The same innovation enters W and Y, while a treatment-by-hidden-confounder interaction changes individual effects. Good nuisance-model fit or double robustness alone does not restore an invalid identifying restriction. Relative to the existing Section 5.1 P8 mechanism, this design changes the data law, active paths, observed dimension and effect contrast; it is not a different seed or nuisance-model transformation of that mechanism. Acceptance as a distinct mechanism and its role in the course quota remain scientific-review decisions.

## Study design and data source

- **Motivation and references.** [Yifan Cui, Hongming Pu, Xu Shi, Wang Miao and Eric Tchetgen Tchetgen (2024), *Semiparametric Proximal Causal Inference*](https://doi.org/10.1080/01621459.2023.2191817), *Journal of the American Statistical Association* 119(546), 1348–1359. The exact reconstruction source is [arXiv:2011.08411v4](https://arxiv.org/abs/2011.08411v4), revised 2023-02-21, Appendix I.2, PDF/printed p.54 (four model bullets and Table 6) and p.55 (Table 7). Assumptions 4–6 appear on p.8; Section 5.2, pp.22–23, specifies nuisance working-model settings, n=2000 and 500 repetitions. The inspected 64-page PDF has SHA-256 `c07f5d2b0ff2ca7c438ee4b0aa8a9031481bd0b1c2f67a574180aa5fb577a07a`. The journal publication supplies the formal citation/year; a separate typeset journal supplement has not been checked page by page.
- **Population and sampling.** Synthetic iid individuals, one binary point treatment and one continuous outcome per individual. All coefficients below are fixed from the four Appendix I.2 bullets. The implementation explicitly makes baseline innovations, the proxy innovation, the shared W/Y innovation and treatment uniform exogenous and independent. The source lists marginal normal error laws and the common epsilon_2, but does not separately spell out their full joint independence in the excerpt; that exogeneity convention is recorded as a reconstruction choice. A Gaussian common-root representation displays the source X–U correlation without changing its distribution. NumPy PCG64 seeded locally replaces any author random stream. The registered small contract run generates n=128 at seed 1729; a 100000-row, seed-812240 distribution diagnostic is also performed. Those checks do not reproduce Tables 6–7 or the paper's 500-replicate fitting experiment.

## DAG and identification

- **Variables and causal structure.** X is the measured baseline covariate, X_latent is the paper's hidden U, Z is a candidate treatment-inducing proxy and a cause of A and W, A is binary treatment, W is the deliberately invalid outcome proxy, and Y is the observed outcome. X_common is an auxiliary hidden common cause representing the joint Gaussian X–U correlation; X_shared is the hidden innovation shared exactly by W and Y. These last two nodes expose latent dependence rather than silently drawing independent errors. Neither is an additional observable. W has no arrow to Y: correlated disturbances must not be replaced by a causal W effect. All baseline variables and proxies are fixed under intervention on A.
- **DAG edges.** `X_common -> X, X_common -> X_latent, X -> Z, X_latent -> Z, X -> A, X_latent -> A, Z -> A, X -> W, X_latent -> W, Z -> W, X_shared -> W, X -> Y, X_latent -> Y, A -> Y, X_shared -> Y`
- **Assumptions.** Iid units, consistency Y=Y(A), no interference and the stated independent exogenous draws define the structural simulation. Treatment positivity holds pointwise because the expit is strictly between zero and one at finite inputs; no uniform overlap bound on unbounded Gaussian support is claimed. Conditional randomization Y(a) independent of A given (U,X) holds under the reconstructed law. **Assumption 5 is intentionally false:** Cov(W,Z given U,X)=1.5, so the usual outcome-proxy exclusion fails. The appendix heading groups this analysis under violations of Assumptions 4 and 5; however, its literal equations under the stated error convention retain Assumption 4, Y independent of Z given U,X,A, because Y has no Z term and its residual is independent of Z,A. Shared W/Y noise also gives Cov(W,Y given U,X,A,Z)=2, but that is not itself Assumption 4. Ordinary proximal identification and valid bridge-based inference cannot be asserted here. The structural truth remains known to the simulator; this is not a claim of general nonidentification under every additional parametric model.

```mermaid
flowchart LR
X_common["X_common (hidden baseline common cause)"] --> X["X (baseline covariate)"]
X_common --> X_latent["X_latent (hidden confounder)"]
X --> Z["Z (candidate treatment proxy)"]
X_latent --> Z
X --> A["A (binary treatment)"]
X_latent --> A
Z --> A
X --> W["W (invalid outcome proxy)"]
X_latent --> W
Z --> W
X_shared["X_shared (hidden shared innovation)"] --> W
X --> Y["Y (outcome)"]
X_latent --> Y
A --> Y
X_shared --> Y
```

## Variables and data-generating process

- **Variables and observed input.** All methods receive the same table, exactly `X,Z,A,W,Y`. X,Z,W,Y have real support and A is 0/1. There are three active observed inputs apart from treatment and outcome, so this is low-dimensional. Neither U/X_latent, X_common, X_shared, propensity, individual effects, potential outcomes, bridge functions nor reference values are observed columns. The 1.5 A U term creates effect heterogeneity; the expit creates nonlinear treatment assignment. There is no network, panel, missingness or interference.
- **Draw order and scenarios.** Draw the common baseline root and independent baseline innovations, form X and U, draw epsilon_1 and form Z, draw the independent treatment uniform and A, draw epsilon_2 once, then form W and Y(A) using that same epsilon_2. All draws are individual-level; there are no table-level random coefficients. Exactly one scenario, `appendix_i2_original`, is registered. Coefficients, error scales and correlation stay fixed. The source's four nuisance working-model settings are estimator settings under this one population law, not four additional DGPs. The source's Section 5.1 valid-proxy law is not silently added as another scenario or counted twice.

### Structural equations

- **Structural parents.** `X_common -> X, X_common -> X_latent, X -> Z, X_latent -> Z, X -> A, X_latent -> A, Z -> A, X -> W, X_latent -> W, Z -> W, X_shared -> W, X -> Y, X_latent -> Y, A -> Y, X_shared -> Y`

The expanded representation below is distributionally equivalent to the source bivariate-normal draw of (X,U), with correlation 0.5. Normal notation uses variance as its second argument. Before the displayed transformations, all innovations and B are mutually independent, and all subject-level draws are independent across i.

```math
\epsilon_{H,i},\epsilon_{X,i},\epsilon_{U,i},\epsilon_{1,i},\epsilon_{2,i}
\overset{ind}{\sim}N(0,1),\qquad B_i\sim\mathrm{Uniform}(0,1).
```

```math
X_{\mathrm{common},i}=\epsilon_{H,i},\qquad
X_i=\frac{X_{\mathrm{common},i}+\epsilon_{X,i}}{\sqrt2},\qquad
X_{\mathrm{latent},i}=\frac{X_{\mathrm{common},i}+\epsilon_{U,i}}{\sqrt2},
\qquad X_{\mathrm{shared},i}=\epsilon_{2,i}.
```

```math
Z_i=0.5+0.5X_i+X_{\mathrm{latent},i}+\epsilon_{1,i},\qquad
g(z,x,u)=\frac{1}{1+\exp\{-(-0.5+z+0.5x+0.3u)\}},\qquad
A_i=1\{B_i\lt g(Z_i,X_i,X_{\mathrm{latent},i})\}.
```

```math
W_i=1-X_i+0.4X_{\mathrm{latent},i}+1.5Z_i+X_{\mathrm{shared},i},\qquad
Y_i(a)=1+0.5a+2X_i+X_{\mathrm{latent},i}
       +1.5aX_{\mathrm{latent},i}+2X_{\mathrm{shared},i},\qquad
Y_i=Y_i(A_i),\quad a\in\{0,1\}.
```

```math
\mu_0(x,u,v)=1+2x+u+2v,\qquad
\mu_1(x,u,v)=1.5+2x+2.5u+2v,\qquad
Y_i(1)-Y_i(0)=0.5+1.5X_{\mathrm{latent},i}.
```

Here the conditional means are given the full baseline and shared innovation. After averaging over the independent v, the means given x,u are 1+2x+u and 1.5+2x+2.5u, respectively.

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| i,n | Individual index and observed row count | i=1,...,n iid individuals; source simulation n=2000; local contract n=128. |
| epsilon_H,epsilon_X,epsilon_U | Baseline disturbances | Independent mean-zero variance-one normals. Independent of epsilon_1,epsilon_2,B and other rows. |
| X_common | Hidden common baseline cause H | Equal to epsilon_H; schema observed=false. The 1/sqrt(2) loadings reproduce unit marginal variances and correlation 0.5 for X,U. |
| X | Observed baseline covariate | (X_common+epsilon_X)/sqrt(2); mean 0, variance 1. One covariate, not the two-covariate Section 5.1 setting. |
| X_latent,U,u | Hidden confounder/effect modifier and its argument | U=X_latent=(X_common+epsilon_U)/sqrt(2); mean 0, variance 1, covariance with X 0.5. Never returned by generate. |
| epsilon_1 | Proxy disturbance | Independent N(0,1); enters only Z directly. |
| X_shared,V,epsilon_2,v | Hidden shared innovation and its argument | V=X_shared=epsilon_2~N(0,1), independently of the other exogenous draws. The same realization enters W with coefficient 1 and both Y(a) with coefficient 2. No additional outcome noise is drawn. |
| Z,z | Candidate treatment-inducing proxy and its realization | Z=0.5+0.5X+U+epsilon_1; all three coefficients fixed from Appendix I.2. |
| B | Treatment innovation | Independent Uniform(0,1), one draw per individual. |
| g,x | Treatment probability function and covariate argument | g(z,x,u)=expit(-0.5+z+0.5x+0.3u); intercept -0.5, Z slope 1, X slope 0.5, U slope 0.3. expit(t)=1/(1+exp(-t)); x is a real X realization. |
| A,a | Treatment and intervention level | A=1{B<g(Z,X,U)}; a=0 or 1 sets only treatment in Y(a), leaving proxies and innovations unchanged. |
| W | Invalid outcome-inducing proxy | W=1-X+0.4U+1.5Z+V; intercept 1, X slope -1, U slope 0.4, Z slope 1.5. Direct Z dependence is deliberate. |
| Y,Y(a) | Observed and potential continuous outcomes | Y(a)=1+0.5a+2X+U+1.5aU+2V; fixed baseline intercept 1, A slope 0.5, X slope 2, U slope 1, A-U slope 1.5, shared-noise slope 2. Outcome observed at A. |
| mu_0,mu_1 | Full-data arm mean functions | mu_0(x,u,v)=1+2x+u+2v; mu_1(x,u,v)=1.5+2x+2.5u+2v. No unknown function is hidden behind this notation. |
| psi | Population ATE | psi=E[Y(1)-Y(0)]=E[0.5+1.5U]=0.5; contrast is on the continuous outcome scale. |

## Data-generating process and estimand

- **Estimand.** Average treatment effect (ATE). $\psi=E[Y(1)-Y(0)]$ for the Appendix I.2 superpopulation, setting A=1 versus A=0 once per individual and holding all exogenous values fixed. Marginal arm means are 1 and 1.5; the reference is **0.5**, with no Monte Carlo approximation. It is the population effect, not the noisy finite-table average of 0.5+1.5U, a proximal estimating-equation limit, or the Section 5.1 ATE=2. Ordinary proximal identification assumptions are deliberately not satisfied.
- **Truth check.** `truth.py` computes the analytic expectation. Independently, `verify.py` uses E[X given U=u]=0.5u, integrates each arm mean over U~N(0,1) with Gauss–Legendre orders 96 and 160 on [-12,12], and subtracts the integrated means. It imports neither truth.py nor generator.py for this calculation. The 160-point calculation gives approximately 0.9999999999999958 and 1.4999999999999938, ATE 0.499999999999998; the maximum arm/contrast refinement difference is about 8e-15. The omitted linear Gaussian moments are below 1e-29. Refinement is a precision diagnostic, not a uniform numerical-error theorem. Special cases set both treatment coefficients to zero, or only the marginal direct term to zero with mean-zero U, and yield zero ATE. These verification-only configurations are not additional declared contribution scenarios.

The same verifier confirms the intended nonzero restriction diagnostics: Cov(W,Z given X,U)=1.5 and Cov(W,Y given X,U,A,Z)=2. These checks pass when the documented violation is present. They do not certify valid identification.

A separate 100000-row diagnostic at seed 812240 checks actual `generate` outputs. Using the source coefficients, it eliminates the shared innovation to reconstruct U and errors privately, then tests 19 distribution moments and four treatment-score residual moments within seven estimated Monte Carlo standard errors. For example, Var(Z)=2.75, Var(W)=6.4475 and Cov(Z,W)=3.625. The source-moment maximum standardized error is about 1.887. Paired intervention contrasts average 0.4910508317 with MC SE 0.0047425939; that diagnostic fluctuation does not change the exact reference. This audit shares the generator and a coefficient-known algebraic reconstruction; it is disclosed same-contributor verification, not independent-person reproduction or a new observed-data estimator. No hidden values or supplied structural coefficients are handed to comparison methods as model inputs.

## Benchmark comparison

- **Output and comparator.** Proposed output is an ATE estimate, optional nominal 95% interval and an indication when identification cannot be supported under a method's assumptions. Compare proximal outcome regression, proximal IPW and proximal doubly robust estimators with the source-style conventional augmented IPW diagnostic baseline. All methods receive only the same X,Z,A,W,Y tables and the target definition. Fitted nuisance functions use observed training data; methods do not receive U, shared noise, exact truth or oracle nuisance values. If externally supplied proxy-validity information is allowed, give identical information to every method and score abstention separately; do not allow truth leakage disguised as metadata. The source's nuisance transformations can be prespecified as four estimator-input settings: raw W/Z; sqrt(abs(W))+3 for the outcome bridge; sqrt(abs(Z))+3 for the treatment bridge; and sqrt(abs(W))+1 plus sqrt(abs(Z))+1 for both. These are working-model perturbations, not claims that the raw models identify the causal target in this invalid-proxy law.
- **Scoring and replication.** Proposed future design: 500 attempted iid tables at n=2000, replicate r=1,...,500 assigned seed 824000+r. Reuse exactly the same table across methods and working-model settings. Keep the four settings separate; any overall summary weights them equally. Report signed bias, RMSE, estimate availability, failures, runtime, and diagnostic empirical 95% coverage/interval length against the known structural ATE. This is assessment under violated assumptions, with no nominal-coverage guarantee. Report interval coverage among valid returned intervals alongside successful-and-covering runs divided by all 500 attempts; failures and abstentions stay in their denominators and are reported separately. Do not drop failed fits or condition away extreme estimates. The baseline and estimator implementation details require a dedicated evaluation protocol; these comparisons are planned and were not run for this contribution. Current executed checks establish the DGP/truth interface, not the paper's estimator results.

## Materials and access

- **Public materials.** The journal DOI and pinned arXiv v4 above identify the source. This is an independently written lightweight implementation of attributed mathematical equations. No publisher PDF, author code, participant data, model weights or training bank is redistributed. Public access is not treated as a license to redistribute protected material. `collection.json` records source artifact hashes, the noise-independence convention, auxiliary-DAG representation and scope changes; `card.md` gives the reconstruction and verification record. AI assisted extraction, derivation, implementation and documentation. Source interpretation, rights review, distinct-family counting and scientific acceptance remain pending.
- **Reproduction and protected materials.** The sibling folder `proximal-cui-2024-proxy-exclusion-failure-v1/` and its ZIP contain the eight standard files, `checks/report.json` and `checks/sample.json`; the ZIP adds per-file hashes in `MANIFEST.json`. Python >=3.11 with `numpy==2.3.5` is declared; CPython 3.12.14 was tested. From `DGP_学生参考包`, run `python3 collect.py check ../DGP/NP8/proximal-cui-2024-proxy-exclusion-failure-v1 --run --n 128 --seed 1729`, then `python3 collect.py pack ../DGP/NP8/proximal-cui-2024-proxy-exclusion-failure-v1 --out ../DGP/NP8/proximal-cui-2024-proxy-exclusion-failure-v1.zip`, using the same interpreter as dependency installation. Recheck after source edits and use a new ZIP filename if one exists. The proposal is separate from the ZIP. The current repository Markdown precheck is also run locally; no GitHub upload, push or PR is made. These public-source reconstruction assets do not create hidden official evaluation cases. Machine PASS validates the recorded stress-test implementation and remains distinct from scientific acceptance.

