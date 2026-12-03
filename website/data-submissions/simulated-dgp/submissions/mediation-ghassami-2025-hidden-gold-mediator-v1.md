# Natural indirect effect through a latent mediator measured by proxies

## Research question

- **Primary domain.** `mediation`
- **Keywords.** Hidden mediator; Proxy variables; Scalar Gaussian system
- **Question and intended use.** Candidate for evaluation. Recover the joint indirect effect through a latent mediator and its observed proxy descendant.
- **Behavior under test.** This design tests mediation estimation from measured proxies even though the underlying mediator remains hidden and a direct path exists.

## Study design and data source

- **Motivation and references.** Ghassami, A., Yang, A., Shpitser, I. and Tchetgen Tchetgen, E. J. (2025). Causal inference with hidden mediators. Biometrika 112(1), asae037. [Publisher](https://doi.org/10.1093/biomet/asae037) and [version or supplement](https://github.com/syanga/hidmed/blob/c80bbbed2ef7f89691e699112efc64771144b650/hidmed/linear_dgp.py). Source simulation Section 6, scalar model (a), and author's class LinearHidMedDGP, constructor and sample_dataset, pinned commit c80bbbed2ef7f89691e699112efc64771144b650. Select one explicit fixed coefficient vector in the ranges used by the author's scalar generator, rather than claiming to reproduce its coefficient draw. Preserve the model's structural exclusions and variances. Reconstruct the sampler independently. Report the joint natural indirect contrast through the latent mediator and its W descendant, derived from the structural equations. The shared-source front-door and generalized cases use models (b) and (c). This case uses model (a), with a direct treatment path and no latent treatment–outcome confounder.
- **Population and sampling.** Independent synthetic individuals. Proposed sample size is 4000, the smallest source simulation size.

## DAG and identification

- **Variables and causal structure.** X affects treatment, M, W, Z and Y. A affects M, Z and Y. M affects W, Z and Y. W also affects Y.
- **DAG edges.** `X -> A, X -> M, X -> W, X -> Z, X -> Y, A -> M, A -> Z, M -> W, M -> Z, M -> Y, W -> Y, A -> Y`
- **Assumptions.** Given X, treatment and mediator innovations are independent of the downstream innovations. Identification with a hidden mediator uses the proxy exclusion and bridge completeness assumptions in the cited paper. Consistency, independent subjects and pointwise treatment positivity. Proxy Z has no direct effect on Y.

## Variables and data-generating process

- **Variables and observed input.** One row supplies continuous X, binary A, continuous W and Z and continuous Y. The mediator M is internal.
- **Draw order and scenarios.** Draw baseline states, then treatment, latent mediator, proxy W and independent proxy Z given their parents, then outcome. Use one fixed scenario.

### Structural equations

- **Structural parents.** `X -> A, X -> M, X -> W, X -> Z, X -> Y, A -> M, A -> Z, M -> W, M -> Z, M -> Y, W -> Y, A -> Y`

```math
\begin{aligned}
X &\sim \mathcal N(0,1),\quad \epsilon_M,\epsilon_W,\epsilon_Z,\epsilon_Y\sim_{\mathrm{ind}}\mathcal N(0,0.5),\\
A\mid X &\sim \mathrm{Bernoulli}\{g(a_X X)\},\\
M &=m_X X+m_A A+\epsilon_M,\\
W &=w_M M+w_X X+\epsilon_W,\\
Z &=z_M M+z_X X+z_A A+\epsilon_Z,\\
Y &=y_X X+y_A A+y_M M+y_W W+\epsilon_Y.
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $X,A,M,W,Z,Y$ | Baseline, treatment, hidden mediator, proxies and outcome | X is standard normal. A is binary. Remaining variables are continuous, with M hidden. |
| $\epsilon_M,\epsilon_W,\epsilon_Z,\epsilon_Y$ | Independent errors | Zero-mean normals of variance 0.5, mutually independent and independent of baseline and treatment innovations. |
| $g(t),t$ | Logistic transform and real argument | $g(t)=1/(1+\exp(-t))$. All coefficients are fixed. |
| $a,m,w$ | Fixed arm, mediator and proxy | With $a\in\{0,1\}$, mediator arm means are $m_X X$ and $m_X X+m_A$. At fixed $m,w$, outcome arm means are $y_X X+y_Mm+y_Ww$ and $y_X X+y_A+y_Mm+y_Ww$. |
| $a_X,m_X,m_A,w_M,w_X,z_M,z_X,z_A,y_X,y_A,y_M,y_W$ | Fixed treatment, mediator, proxy and outcome coefficients | One scalar coefficient vector is fixed in the reviewer configuration with the source model (a) exclusions. |

## Data-generating process and estimand

- **Estimand.** NIE. $\tau=E[Y(1,M(1))-Y(1,M(0))]$ on the outcome-mean scale, propagating each mediator intervention downstream to W. Natural treatment at both observed arms also changes a direct A-to-Y path, which this contrast keeps fixed.
- **Truth check.** The mean shifts in M and W are $m_A$ and $w_Mm_A$. The outcome contrast is $m_A(y_M+y_Ww_M)$. Cross-check by evaluating paired nested outcome means with common residuals.

## Benchmark comparison

- **Output and comparator.** Return the joint indirect effect estimate and optional interval. Compare with treating W as an observed mediator in a product-of-slopes regression. Include a proxy bridge estimator for the declared hidden structure when available.
- **Scoring and replication.** Attempt 250 shared independent tables per scenario. The reviewer records one independent seed per scenario and replicate and shares the same observed table across methods. Score bias and RMSE among finite estimates and give the failure count out of all attempts. For nominal 95% intervals, report coverage with its valid-interval denominator, average length and valid interval rate. Report metrics by scenario. This comparison is proposed.

## Materials and access

- **Public materials.** [Publisher](https://doi.org/10.1093/biomet/asae037) and [version or supplement](https://github.com/syanga/hidmed/blob/c80bbbed2ef7f89691e699112efc64771144b650/hidmed/linear_dgp.py). Use the publisher's sharing terms.
- **Reproduction and protected materials.** The reviewer ZIP contains code, schema, settings, oracle and check records. Use the student collection tool: `python collect.py check <case-directory> --run --n 128 --seed <audit-seed>`. The private report records the smoke-test seed and the numerical reference. Keep official evaluation seeds and tables in the private review channel.
