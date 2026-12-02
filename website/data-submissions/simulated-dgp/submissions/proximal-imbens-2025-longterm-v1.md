# Long-term treatment effects from observational and experimental samples

## Research question

- **Primary domain.** `proximal`
- **Keywords.** Long-term outcome; Persistent confounding; Short-term proxies; Data combination
- **Question and intended use.** Can short-term outcomes measured in two samples identify a long-term effect in the experimental population when only the observational sample provides the long-term outcome?
- **Behavior under test.** Recover the total effect through an ordered sequence of short-term outcomes while accounting for latent confounding in observational treatment assignment.

## Study design and data source

- **Motivation and references.** [Imbens et al. (2025), *Long-Term Causal Inference Under Persistent Confounding via Data Combination*](https://doi.org/10.1093/jrsssb/qkae095), Section 7.2, Table 2 and Example 2 in the [versioned manuscript](https://arxiv.org/abs/2202.07234v5). This case uses the article's baseline variance and coefficient norms, one fixed realization with baseline and latent vectors of dimension 5 and signed-power exponent 2, and holds coefficients fixed across tables. The authors’ simulation code uses baseline variance 1 and norm $`\sqrt{0.5}`$. The article’s 200-replicate study redraws coefficients and uses 2,000 people in each group.
- **Population and sampling.** Independent people in two samples. In a table of size $`n`$, the first $`\lfloor n/2\rfloor`$ rows belong to the observational sample and the remaining rows to the experiment. There is one setting, `paper_q2_p5_fixed_design`.

## DAG and identification

- **Variables and causal structure.** Each $`X,S_1,S_2,S_3`$ node groups its latent-scale value and its deterministic, invertible observed transformation. $`G`$ sets the assignment mechanism and determines availability of the long-term outcome.
- **DAG edges.** `G -> A, X -> A, X_latent -> A, X -> S1, X_latent -> S1, A -> S1, S1 -> S2, X -> S2, X_latent -> S2, A -> S2, S2 -> S3, X -> S3, X_latent -> S3, A -> S3, S3 -> Y, X -> Y, X_latent -> Y, A -> Y, G -> GY, Y -> GY`
- **Assumptions.** Treatment is randomized in the experimental sample. The samples share the baseline distribution and the short-term and long-term causal mechanisms. Consistency, no interference, support, the sequential proxy restrictions, and existence and completeness of the proxy bridge under the source identification argument are used. Earlier and later proxies can respond to treatment.

```mermaid
flowchart LR
  G["G (sample indicator)"]
  X["X (baseline vector)"]
  X_latent["X_latent (unmeasured confounder vector)"]
  A["A (binary treatment)"]
  S1["S1 (early short-term outcomes)"]
  S2["S2 (middle short-term outcome)"]
  S3["S3 (late short-term outcomes)"]
  Y["Y (long-term outcome)"]
  GY["GY (observed outcome product)"]
  G --> A
  X --> A
  X_latent --> A
  X --> S1
  X_latent --> S1
  A --> S1
  S1 --> S2
  X --> S2
  X_latent --> S2
  A --> S2
  S2 --> S3
  X --> S3
  X_latent --> S3
  A --> S3
  S3 --> Y
  X --> Y
  X_latent --> Y
  A --> Y
  G --> GY
  Y --> GY
```

## Variables and data-generating process

- **Variables and observed input.** Export one row per person with `X1` through `X5`, `S1_1` through `S1_5`, `S2`, `S3_1` through `S3_5`, `G`, `A` and `GY`. Treatment and sample membership are binary. `GY` is an observed outcome only in rows with $`G=1`$. In experimental rows it is a structural zero and is interpreted using `G`.
- **Draw order and scenarios.** Fix sample membership by row position. Draw latent-scale baseline coordinates and assign treatment using the sample-specific probability. Draw short-term outcomes in their numbered order and then the long-term outcome. Apply the signed-square transforms and outcome mask when forming the table.

### Structural equations

- **Structural parents.** `G -> A, X -> A, X_latent -> A, X -> S1, X_latent -> S1, A -> S1, S1 -> S2, X -> S2, X_latent -> S2, A -> S2, S2 -> S3, X -> S3, X_latent -> S3, A -> S3, S3 -> Y, X -> Y, X_latent -> Y, A -> Y, G -> GY, Y -> GY`

```math
\begin{aligned}
G_i&=\mathbf{1}\{i\le\lfloor n/2\rfloor\},\qquad
\widetilde X,X_L\stackrel{\mathrm{ind}}{\sim}N_5(0,0.5I_5),\\
p_1(\widetilde X,X_L)&=\{1+\exp(\kappa_X^\top\widetilde X+\kappa_L^\top X_L)\}^{-1},
\qquad A\mid G,\widetilde X,X_L\sim\mathrm{Bernoulli}\{Gp_1(\widetilde X,X_L)+(1-G)/2\},\\
\widetilde S_1&=\tau_1 A+B_1\widetilde X+C_1X_L+\epsilon_1,\\
\widetilde S_2&=0.5A+\alpha_2^\top\widetilde S_1+\beta_2^\top\widetilde X+\gamma_2^\top X_L+\epsilon_2,\\
\widetilde S_3&=\tau_3 A+\alpha_3\widetilde S_2+B_3\widetilde X+C_3X_L+\epsilon_3,\\
Y&=0.5 A+\alpha_Y^\top\widetilde S_3+\beta_Y^\top\widetilde X+\gamma_Y^\top X_L+\epsilon_Y,\\
g(v)&=\mathrm{sign}(v)\lvert v\rvert^2,\qquad
(X,S_1,S_2,S_3)=\{g(\widetilde X),g(\widetilde S_1),g(\widetilde S_2),g(\widetilde S_3)\},\\
GY&=G\cdot Y.
\end{aligned}
```

The equations use the following frozen coefficient values. Vector orientation follows the transposes in the equations.

```math
\kappa_X=\begin{pmatrix}0.10293310421191341 & 0.19469450617267828 & 0.31007286220688596 & 0.10325500045307012 & 0.30772073431561664\end{pmatrix}^\top.
```

```math
\kappa_L=\begin{pmatrix}0.09919714487276697 & 0.06453700649757634 & 0.32334920616951696 & 0.35601879340793857 & 0.06848949445952891\end{pmatrix}^\top.
```

```math
\tau_1=\begin{pmatrix}0.23049302220376702 & 0.08006294692308698 & 0.28360956134573545 & 0.29003988827486016 & 0.160951455936723\end{pmatrix}^\top.
```

```math
\tau_3=\begin{pmatrix}0.1904829053389909 & 0.16090524567946038 & 0.16783075403336312 & 0.35721025566886355 & 0.1790514896113054\end{pmatrix}^\top.
```

```math
\alpha_3=\begin{pmatrix}0.17899040120753815 & 0.2791181484697104 & 0.35143721563135416 & 0.11955616409877892 & 0.047473177328594754\end{pmatrix}^\top.
```

```math
\alpha_Y=\begin{pmatrix}0.14226292126486106 & 0.42568130713269664 & 0.047590936626025114 & 0.20959831820436828 & 0.04858326613088896\end{pmatrix}^\top.
```

```math
\beta_Y=\begin{pmatrix}0.23612518005490915 & 0.059736190680819284 & 0.3327835628764011 & 0.043373291891701624 & 0.2793749178017726\end{pmatrix}^\top.
```

```math
\gamma_Y=\begin{pmatrix}0.1827424015391337 & 0.25401964982289466 & 0.26828372184044447 & 0.18083596144526698 & 0.21771869884593953\end{pmatrix}^\top.
```

```math
B_1=\begin{pmatrix}0.2565759068242021 & 0.32165460441311067 & 0.12984896790106742 & 0.18006814123355258 & 0.3089354129553848 \\0.0659992023465683 & 0.2791981726875588 & 0.32577396970894984 & 0.3976105447498496 & 0.37468868104389813 \\0.2672029816325738 & 0.16048056602360725 & 0.34965720463434685 & 0.03838879452702383 & 0.06263978591428829 \\0.21362134940072688 & 0.12771643261969867 & 0.012954882491292397 & 0.20631719444505173 & 0.08795253164827112 \\0.2505621579844613 & 0.16285329777260893 & 0.06769472994281855 & 0.1242611562295553 & 0.05007906066353274\end{pmatrix}.
```

```math
C_1=\begin{pmatrix}0.09994601161820321 & 0.07947675129422592 & 0.04942319332061586 & 0.26341910649327194 & 0.20038335516962263 \\0.09631758132276609 & 0.24224955482993152 & 0.2829162156152717 & 0.2450184589428931 & 0.3842360257106106 \\0.294765480134071 & 0.06962529808063762 & 0.18182876584799906 & 0.2148426610635728 & 0.04421936087467044 \\0.15587130251138728 & 0.14607756698841062 & 0.13670362105561074 & 0.014309188943355738 & 0.19301870845747926 \\0.34576172006814243 & 0.39851256125540696 & 0.34024429870962375 & 0.27242284634450575 & 0.1516496416953306\end{pmatrix}.
```

```math
B_3=\begin{pmatrix}0.27125042777007435 & 0.2584249430670121 & 0.16332833425797064 & 0.12193223870264232 & 0.3643445964718717 \\0.04389055378286149 & 0.13118978649890242 & 0.09993937044891249 & 0.33148506716916726 & 0.3138050756089748 \\0.23277348268515433 & 0.3287457579985182 & 0.1918212567766318 & 0.04263676364058202 & 0.009248250051630439 \\0.32776470762497406 & 0.19445179291523854 & 0.34385576591817596 & 0.32480033314039547 & 0.1044940226701467 \\0.11350606555301286 & 0.14184680309831751 & 0.24146178819069852 & 0.1339291954241485 & 0.0881751588656805\end{pmatrix}.
```

```math
C_3=\begin{pmatrix}0.287425774757792 & 0.07907036944268181 & 0.08098320656944324 & 0.3277523642036832 & 0.26544516959188513 \\0.20540381268654415 & 0.30597004037421666 & 0.32860025584464764 & 0.1721068834078018 & 0.23877663383697462 \\0.19658361747437178 & 0.004894035058239602 & 0.35470095153691483 & 0.22877272065988746 & 0.23814916354250767 \\0.21724858820047696 & 0.33590424274381325 & 0.09758573219512541 & 0.23683424044924098 & 0.2099581165560225 \\0.19837749369397623 & 0.19306630777313835 & 0.011307164247124572 & 0.06730671047714172 & 0.14740131027256934\end{pmatrix}.
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`i,n,G`$ | Row index, total size and data source | $`i=1,\ldots,n`$ and $`n\ge 2`$. $`G=1`$ is observational and $`G=0`$ experimental. |
| $`\widetilde X,X_L,X,I_5,g(v)`$ | Raw measured and latent baseline, exported baseline, identity matrix and transform | Independent five-dimensional baselines with covariance $`0.5I_5`$. $`g(v)=\mathrm{sign}(v)\lvert v\rvert^2`$ is applied componentwise to the measured baseline and short-term outcomes. |
| $`A,a,\kappa_X,\kappa_L,p_1`$ | Assignment, intervention, loading vectors and observational propensity | $`a\in\{0,1\}`$. The fixed five-dimensional assignment vectors are shown above. The experimental probability is $`1/2`$. |
| $`\widetilde S_j,S_j,j,Y,GY`$ | Short-term values before and after transformation, stage, outcome and exported outcome product | $`j\in\{1,2,3\}`$. Stages 1 and 3 are five-dimensional and stage 2 and the outcome are scalar. The raw outcome is masked by $`G`$. |
| $`\tau_1,\tau_3,\alpha_3,\alpha_Y,\beta_Y,\gamma_Y`$ | Treatment, short-term and outcome coefficient vectors | Each vector is five-dimensional with entries given above. Treatment coefficients in the second short-term and long-term equations are each $`0.5`$. |
| $`\alpha_2,\beta_2,\gamma_2`$ | Stage 2 coefficient vectors | Each equals $`(0.5,0.5,0.5,0.5,0.5)^\top`$. |
| $`B_1,C_1,B_3,C_3`$ | Baseline coefficient matrices for stages 1 and 3 | Each is $`5\times5`$. The frozen realization draws uniform $`(0,1)`$ directions and normalizes the specified vectors and matrix columns to norm $`0.5`$ using design seed `20261023`. All coefficients are shared across individuals and replicate tables. |
| $`\epsilon_1,\epsilon_2,\epsilon_3,\epsilon_Y`$ | Outcome and short-term disturbances | Centered Gaussian with variance $`0.5`$ per coordinate. All coordinates, stages and people use independent draws, also independent of baselines and assignment randomness. |

## Data-generating process and estimand

- **Estimand.** Experimental population average treatment effect (ATE). $`E[Y(1)-Y(0)\mid G=0]`$ on the long-term outcome scale, using the frozen coefficients and total effect along all directed paths.
- **Truth check.** The treatment shift in $`\widetilde S_2`$ is $`0.5+\alpha_2^\top\tau_1`$. In $`\widetilde S_3`$ it is $`\tau_3+\alpha_3(0.5+\alpha_2^\top\tau_1)`$. Substituting into the outcome gives $`0.5+\alpha_Y^\top\{\tau_3+\alpha_3(0.5+\alpha_2^\top\tau_1)\}=0.879772370868713`$.

## Benchmark comparison

- **Output and comparator.** Return the long-term ATE and an optional interval. Compare the paper’s doubly robust estimator using minimax and parametric bridge fits. Use an observational outcome regression standardized to the measured experimental baseline as a diagnostic. Each method receives the same masked two-source table.
- **Scoring and replication.** The proposed comparison attempts 1,000 independently seeded tables per fixed scenario at each listed sample size (1,000 individuals). Use the same table for each method within a replicate. Report bias and RMSE among finite point estimates and the fraction of missing or invalid estimates over all attempts. For 95% intervals, report coverage and mean length among valid intervals along with the interval failure fraction.

## Materials and access

- **Public materials.** [Sampling and truth package](../../../../dgp-submissions/incoming/contributions_proximal.zip). [Sampler](../../../../dgp-submissions/registry/generators/proximal-imbens-2025-longterm-v1.py). Source and code retain their respective sharing terms.
- **Reproduction and protected materials.** In an isolated Python/NumPy environment, open `config.json` in `contributions_proximal/proximal-imbens-2025-longterm-v1` and pass a scenario's parameter dictionary to `generator.generate(config, n=128, seed=1729)` and `truth.truth(config)`. Check the specified columns, 128 rows, finite entries and the corresponding reference above. Keep any held-out tables and evaluation seeds in private review.
