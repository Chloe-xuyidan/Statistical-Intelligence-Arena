# Separable indirect effect through a discrete-time competing event

## Research question

- **Primary domain.** `mediation`
- **Keywords.** Separable effects; Competing risk; Randomized trial
- **Question and intended use.** Candidate for evaluation. Estimate the indirect change in outcome cumulative incidence mediated by the competing-event treatment component.
- **Behavior under test.** Checks whether an estimator separates cause-specific treatment components when observed treatment ties both components together.

## Study design and data source

- **Motivation and references.** Stensrud, M. J., Young, J. G., Didelez, V., Robins, J. M. and Hernán, M. A. (2022). Separable effects for causal inference in the presence of competing events. Journal of the American Statistical Association 117(537), 175–183. [Publisher](https://doi.org/10.1080/01621459.2020.1765783) and [version or supplement](https://arxiv.org/html/1901.09472#A6.SS1). Author manuscript Appendix F.1–F.2, equations (30)–(31) and Table 4, scenario 1. The journal version was published in 2022. Use Table 4 scenario 1 slope coefficients and fix both unlisted intercepts in the reviewer configuration. Record one row per subject using the first event time and type rather than person-period rows. Event-free subjects are administratively censored at 100. Fix the indirect-effect contrast at period 100.
- **Population and sampling.** Independent randomized participants. Proposed tables contain 400 subjects and are observed through period 100.

## DAG and identification

- **Variables and causal structure.** Observed A sets both components. Competing and outcome hazards depend on A_D and A_Y respectively and on X1. State S records prior event status; D is drawn before Y in a period. The state machine is unrolled over time. X2 is drawn conditional on X1.
- **DAG edges.** `X1 -> X2, A -> A_Y, A -> A_D, X1 -> D, X1 -> Y, A_Y -> Y, A_D -> D, S -> D, S -> Y, D -> Y, S -> SN, D -> SN, Y -> SN, SN -> H, H -> T, H -> J`
- **Assumptions.** Randomized treatment, consistency and independent subjects. The event-specific hazards satisfy the dismissible component conditions: the competing event hazard depends on the D component, and the outcome hazard conditional on remaining event-free at its draw depends on the Y component. Both assigned arms have positive probability and follow-up is administrative.

## Variables and data-generating process

- **Variables and observed input.** One row per participant, with binary X1, X2 and A, integer time T, and event code J. Codes are 0 for administrative censoring, 1 for the event of interest and 2 for the competing event.
- **Draw order and scenarios.** Draw baseline and treatment, set the state to event-free and iterate 100 periods, drawing the competing event before the outcome in each period from the displayed probabilities. Return first-event time and type.

### Structural equations

- **Structural parents.** `X1 -> X2, A -> A_Y, A -> A_D, X1 -> D, X1 -> Y, A_Y -> Y, A_D -> D, S -> D, S -> Y, D -> Y, S -> SN, D -> SN, Y -> SN, SN -> H, H -> T, H -> J`

```math
\begin{aligned}
X1 &\sim \mathrm{Bernoulli}(0.25),\quad X2\mid X1\sim\mathrm{Bernoulli}(0.8-0.6X1),\\
A &\sim \mathrm{Bernoulli}(0.5),\quad A_Y=A_D=A,\quad S_0=0,\\
p_D(a_D,x) &=0.03g(\omega_0-2a_D+5x), \qquad
p_Y(a_Y,x)=0.01g(\xi_0+10a_Y+5x),\\
D_t\mid S_{t-1},A_D,X1 &\sim\mathrm{Bernoulli}\{\mathbf{1}(S_{t-1}=0)p_D(A_D,X1)\},\\
Y_t\mid S_{t-1},D_t,A_Y,X1 &\sim\mathrm{Bernoulli}\{\mathbf{1}(S_{t-1}=0)(1-D_t)p_Y(A_Y,X1)\},\\
S_t&= S_{t-1}+2D_t+Y_t,\quad t=1,\ldots,100,\\
H &=(S_1,\ldots,S_{100}),\quad T=\min\big(\{t:H_t>0\}\cup\{100\}\big),\quad J=H_T.
\end{aligned}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $A,A_D,A_Y,a_D,a_Y$ | Observed treatment and two components | Observed A is randomized and sets both components. Lowercase values label hypothetical component assignments. |
| $X1,X2,x$ | Observed baseline variables | Binary. x is the possible X1 value used in both hazards. X2 is auxiliary. |
| $g(u),u$ | Logistic transform and argument | $g(u)=1/(1+\exp(-u))$. |
| $p_D,p_Y$ | Period hazards | At $a_D=0,1$, the competing hazards are $0.03g(\omega_0+5x)$ and $0.03g(\omega_0-2+5x)$. At $a_Y=0,1$, the outcome hazards are $0.01g(\xi_0+5x)$ and $0.01g(\xi_0+10+5x)$. Both intercepts are fixed privately. |
| $D_t,Y_t,S_t,t$ | Period increments, absorbing state and index | States 0, 1 and 2 correspond to event-free, outcome and competing event. Node SN denotes the next-period state. Draws use independent Bernoulli innovation uniforms. |
| $H,H_t,T,J$ | State history and recorded endpoint | T is the first period with an event, or 100. J is the resulting state at T. |

## Data-generating process and estimand

- **Estimand.** SIE. $\Pr(S_{100}^{A_Y=1,A_D=1}=1)-\Pr(S_{100}^{A_Y=1,A_D=0}=1)$. State 1 denotes cumulative occurrence of the event of interest by period 100. Hold the outcome component at 1 and change only the competing-event component.
- **Truth check.** For each X1 stratum and component pair, sum the marginal probability of failing from the event of interest in each period. Separately compute the closed geometric sum for the same cause-specific transition law and compare the intervention contrast.

## Benchmark comparison

- **Output and comparator.** Return a risk difference and optional interval. Compare with a stratified cumulative-incidence g-formula combining the estimated two hazards from their respective randomized arms.
- **Scoring and replication.** Attempt 250 shared independent tables per scenario. The reviewer records one independent seed per scenario and replicate and shares the same observed table across methods. Score bias and RMSE among finite estimates and give the failure count out of all attempts. For nominal 95% intervals, report coverage with its valid-interval denominator, average length and valid interval rate. Report metrics by scenario. This comparison is proposed.

## Materials and access

- **Public materials.** [Publisher](https://doi.org/10.1080/01621459.2020.1765783) and [version or supplement](https://arxiv.org/html/1901.09472#A6.SS1). Use the publisher's sharing terms.
- **Reproduction and protected materials.** The reviewer ZIP contains code, schema, settings, oracle and check records. Use the student collection tool: `python collect.py check <case-directory> --run --n 128 --seed <audit-seed>`. The private report records the smoke-test seed and the numerical reference. Keep official evaluation seeds and tables in the private review channel.
