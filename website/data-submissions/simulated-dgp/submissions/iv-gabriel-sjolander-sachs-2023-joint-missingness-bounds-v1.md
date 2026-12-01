# A sharp lower bound for the treatment risk difference under joint nonresponse

## Research question

- **Primary domain.** iv
- **Keywords.** Partial identification, randomized encouragement, noncompliance, joint missingness.
- **Question and intended use.** What is the smallest population risk difference compatible with an imperfect randomized trial when receipt and outcome are both missing for some participants? This design supplies one scalar endpoint for benchmark evaluation.
- **Behavior under test.** People can receive a different treatment from the one assigned. Response depends on what they received, their outcome, their compliance type and their assignment. An estimator needs to retain the randomized-arm denominators when constructing probabilities from the incomplete trial.

## Study design and data source

- **Motivation and references.** Gabriel, Sjölander and Sachs, *Nonparametric Bounds for Causal Effects in Imperfect Randomized Experiments*, JASA 118(541), 684–692 (2023, online 2021). Figure 2(d) and Result 3, equation (4), specify the bound. Section 4, equation (10), gives the generating family. The text immediately before Table 1 supplies rounded fixed coefficients and type probabilities, and the table includes treatment odds ratio 1/2. We select this figure and grid value and fix assignment probability at 1/2 inside the published range. These choices define one reconstruction from the printed parameters. [Journal DOI](https://doi.org/10.1080/01621459.2021.1950734) · [Published paper](https://www.tandfonline.com/doi/pdf/10.1080/01621459.2021.1950734) · [Preprint](https://arxiv.org/abs/2010.05220)
- **Population and sampling.** A row is an independent, randomized trial participant. Assignment, type and regression coefficients define a fixed population for repeated draws. Each new table draws new participants with one local random stream. The proposed sample sizes 200 and 2,000 match the two sizes used for Table 1. The source also draws parameters across simulation configurations. This benchmark holds the selected coefficients fixed. The source reports 25% missingness in the Table 1 experiment. At the declared settings, the reconstructed law gives approximately 35.25% missingness.

## DAG and identification

- **Variables and causal structure.** Random assignment $Z$ influences receipt $A$; the latent compliance type $U$ affects receipt, outcome $Y$ and response $O$. Assignment has an additional direct effect on response, and received treatment and outcome both affect response. The diagram represents Figure 2(d). Two deterministic release nodes show which values an estimator sees.
- **DAG edges.** `U -> A, Z -> A, U -> Y, A -> Y, U -> O, Y -> O, A -> O, Z -> O, A -> Aobs, O -> Aobs, Y -> Yobs, O -> Yobs`
- **Assumptions.** Randomization makes $Z$ independent of the joint vector of potential responses, and both arms have positive probability. Consistency and no interference connect responses to observed values. The full-data outcome depends on assignment solely through actual receipt. Defiers are allowed. The identifying model permits arbitrary associations of response types, arbitrary nonresponse in either arm and either sign for an individual's treatment effect. The generator's logistic specification creates the observed distribution. Only the nonparametric IV restrictions enter the bound.

## Variables and data-generating process

- **Variables and observed input.** The estimator receives `Z, O, A_obs, Y_obs`, all binary. When `O=0` decode both measurements as missing. When `O=1`, an encoded zero is a genuine observed zero. Every randomized person remains in the table. Columns `Z` and `A_obs` correspond to the paper's assignment $R$ and observed version of received treatment $X$. Compliance type and both complete measurements for nonrespondents remain latent.
- **Draw order and scenarios.** Draw assignment and compliance type independently for each participant. Read off the treatment for that assignment and type. Draw outcome given receipt and type, draw response given outcome, receipt, type and assignment, then mask both treatment and outcome. All parameters below are shared across individuals and replicates in the one scenario.

### Structural equations

- **Structural parents.** `U -> A, Z -> A, U -> Y, A -> Y, U -> O, Y -> O, A -> O, Z -> O, A -> Aobs, O -> Aobs, Y -> Yobs, O -> Yobs`

```math
\begin{aligned}
Z&\sim\operatorname{Bernoulli}(1/2),\qquad U\sim\operatorname{Categorical}(0.1,0.3,0.5,0.1),\qquad Z\perp U,\\
A&=a_U(Z),\qquad (a_1(z),a_2(z),a_3(z),a_4(z))=(0,1,z,1-z),\\
g(t)&=(1+\exp(-t))^{-1},\quad b=(-0.66,2.30,-0.15,-1.19),\quad c=(-0.17,0.01,-0.45,0.25),\\
Y\mid A,U&\sim\operatorname{Bernoulli}\{g(-0.1+b_U-\log(2)A)\},\\
O\mid Z,U,A,Y&\sim\operatorname{Bernoulli}\{g(1.5+c_U-1.56Y+1.10A-0.98Z)\},\\
A_{\mathrm{obs}}&=OA,\qquad Y_{\mathrm{obs}}=OY.
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $Z,z$ | Randomized assignment and arm index | Binary. `Z` is always observed. Each person independently receives assignment one with probability 1/2. |
| $U$ | Latent compliance type | Categorical in order never-taker, always-taker, complier, defier with probabilities 0.1, 0.3, 0.5, 0.1. Independent of assignment. |
| $a_u(z), A$ | Type-specific treatment and full treatment received | Four deterministic rules give 0, 1, assignment, or its complement. Each rule returns a binary value. |
| $g(t)$ | Inverse logit and its real argument | $g(t)=1/(1+\exp(-t))$. Outcome and response use separate independent Bernoulli draws conditional on their respective parents. |
| $b,b_U,Y$ | Type-specific outcome coefficients and full binary outcome | Index the four-vector by compliance type. The intercept is −0.1 and the effect of treatment is −log(2) on the log-odds scale. |
| $c,c_U,O$ | Type-specific response coefficients and joint observation flag | The type coefficient enters the response logit with intercept 1.5 and additive outcome, receipt and assignment coefficients −1.56, 1.10 and −0.98. `O` is always observed. |
| $A_{\mathrm{obs}},Y_{\mathrm{obs}}$ | Released binary measurements | Numeric columns `A_obs`, `Y_obs`. `O=1` reveals both full values; `O=0` masks both as zero. |

## Data-generating process and estimand

- **Estimand.** Sharp lower ATE bound. For the full trial population and single binary endpoint, $L(P)=\inf_{Q\in\mathcal M:\, Q_{\mathrm{obs}}=P}\{E_Q[Y(1)]-E_Q[Y(0)]\}$, where $P$ is the observed distribution, $Y(a)$ is the outcome under treatment $a$, and $\mathcal M$ is the unrestricted binary randomized IV model in Figure 2(d). The unit is an absolute difference in event probabilities. The lower endpoint is point identified as a functional of the observed law. The underlying ATE generally ranges over an interval.
- **Truth check.** Sum over compliance types to obtain each joint probability $P(A=x,Y=y,O=1\mid Z=z)$, using all randomized people in the arm as the denominator. Take the maximum of the eight affine expressions in Result 3, equation (4). Independently minimize the risk difference over probability masses on 64 possible binary response types $(A(0),A(1),Y(0),Y(1),O_0,O_1)$, matching the eight observed cells and unit total mass. $O_z$ denotes natural response under assignment $z$. Direct assignment effects on response make every pair $(O_0,O_1)$ available, so each feasible mixture is attainable. A feasible optimum certifies sharpness.

## Benchmark comparison

- **Output and comparator.** Each method returns one estimate of the sharp lower endpoint on the risk-difference scale. A plug-in baseline counts the four responder cells within each assignment arm, divides by the number assigned to that arm and evaluates equation (4). All methods receive the same four columns, and none receives latent values, type probabilities or population cell frequencies. The LP on population probabilities serves as an independent reference check.
- **Scoring and replication.** Proposed evaluation uses 1,000 paired tables per size (200 and 2,000 participants). Use a distinct preassigned seed for each size and replicate. Report signed error and RMSE per size on finite estimates, and list attempted, valid and failed replicates alongside the metrics. An empty arm or missing estimate counts as a failure. The aggregate gives each sample size half the weight. These are proposed comparisons.

## Materials and access

- **Public materials.** The [journal paper](https://doi.org/10.1080/01621459.2021.1950734) and the [authors' preprint](https://arxiv.org/abs/2010.05220) document the design, identifying assumptions, bounds and simulation laws. The journal labels the paper CC BY 4.0. This proposal describes an original implementation of its equations.
- **Reproduction and protected materials.** Load `figure2d_fixed` from the separate review ZIP, then call `generate(config, n, seed)`, `truth(config)` and `verify(config)` using the smoke-run settings supplied to reviewers. The implementation, exact population cells, independent LP diagnostics and test seeds accompany that ZIP. Evaluation tables and official seeds are for maintainers to choose.
