# Three-arm randomized access and the double-complier effect bound

## Research question

- **Primary domain.** `iv`
- **Keywords.** Three-arm randomized trial; Principal stratification; Partial identification.
- **Question and intended use.** How small can the treatment-A benefit be among participants who would accept either active treatment? This is a candidate for evaluation.
- **Behavior under test.** A three-arm IV design reveals two marginal compliance probabilities while leaving their overlap uncertain. Recovering the lower endpoint requires accounting for this overlap.

## Study design and data source

- **Motivation and references.** Jing Cheng and Dylan S. Small (2006). Bounds on Causal Effects in Three-Arm Trials With Non-Compliance. Journal of the Royal Statistical Society, Series B, 68(5), 815–836. [Journal record](https://doi.org/10.1111/j.1467-9868.2006.00568.x) · [Author PDF, Tables 2 and 4](https://faculty.wharton.upenn.edu/wp-content/uploads/2012/04/Bounds.pdf#page=16). Sections 2–3 give assumptions 1–4 and the sharp-bound model. Section 6 gives the hypothetical study, Table 2 right column and Table 4 assumptions 1–4 column, first row. The source provides the hypothetical observable margins and a 1,200-person example. The allocation probabilities, the specific latent completion, scoring one endpoint and the replication plan are project choices.
- **Population and sampling.** Independently sample synthetic people. Each receives one offer and contributes one row. Use 1,200 rows per benchmark table. The latent stratum frequencies below are one compatible construction of the Table 2 margins.

## DAG and identification

- **Variables and causal structure.** Z is the randomized offer, C is the unobserved joint compliance type, A is actual treatment and Y indicates success. Compliance affects baseline success and uptake. Assignment influences outcomes through actual treatment.
- **DAG edges.** `Z -> A, C -> A, C -> Y, A -> Y`
- **Assumptions.** Consistency and no interference (SUTVA). Independent randomized assignment with all three arms available. Exclusion: assignment can affect success only through treatment received. One-sided, arm-specific access: controls receive neither active treatment; the active arms cannot obtain each other's treatment. Allow all four compliance types; positive probability of the double-complier stratum. The stronger restriction that B-compliers must also comply with A is excluded from the identifying model. The identifying model holds the observable margins fixed and permits all compatible latent completions. Details supplied for generating one completion are outside the estimator's identifying assumptions.

## Variables and data-generating process

- **Variables and observed input.** Each method sees Z, A, Y. The two treatment variables use 0, 1 and 2 for control, active A and active B. Latent C indexes the four possible receipt patterns under offers 1 and 2. No baseline covariates are needed.
- **Draw order and scenarios.** For each individual draw independent roots C and Z, determine A, then generate Y. In the single scenario, Table 2 gives uptake in the active arms of 0.95 and 0.80, and success probabilities among recipients of 0.95 and 0.70 and among nonrecipients of 0.20 and 0.25. The control arm receives no active treatment and has success probability 0.45.

### Structural equations

- **Structural parents.** `Z -> A, C -> A, C -> Y, A -> Y`

```math
Z_i\sim\mathrm{Categorical}(p_0,p_1,p_2),\quad C_i\sim\mathrm{Categorical}(w_N,w_A,w_B,w_{AB}),\quad Z_i\perp C_i .
```

```math
A_i(0)=0,\quad A_i(1)=C_{Ai},\quad A_i(2)=2C_{Bi},\quad A_i=A_i(Z_i).
```

```math
q_0(C_i)=(r_N,r_A,r_B,r_{AB})_{C_i},\quad q_1(C_i)=0.95,\quad q_2(C_i)=0.70.
```

```math
\epsilon_i\sim\mathrm{Uniform}(0,1),\qquad Y_i(a)=\mathbf{1}\{q_a(C_i) > \epsilon_i\},\qquad Y_i=Y_i(A_i).
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $i$ | Trial participant | Independent draws across individuals. |
| $Z_i$ | Randomized offer | 0 control, 1 treatment A, 2 treatment B; positive allocation weights $p_0,p_1,p_2$ summing to one. Table 2 omits the allocations; the chosen weights are provided for private review. |
| $C_i=(C_{Ai},C_{Bi})$ | Unobserved receipt indicators if offered A or B | Pairs (0,0), (1,0), (0,1), (1,1) in that order. The four positive stratum masses $w_N,w_A,w_B,w_{AB}$ sum to one and reproduce the source uptake rates. Their exact compatible values are supplied privately. |
| $A_i(z),A_i$ | Potential uptake at offer $z$, actual uptake | Integer treatment code using the same labels as assignment. |
| $q_a(C_i)$ | Success risk under actual treatment $a$ | Control risks $r_N,r_A,r_B,r_{AB}$ in [0,1] reproduce the reported success probabilities for untreated participants in all three arms. Their exact values complete the hypothetical law and are supplied privately. Each active treatment uses its reported recipient success risk across strata as an adaptation. |
| $\epsilon_i$ | Individual outcome disturbance | Uniform on (0,1), independent of assignment and compliance, shared across counterfactuals in this completion. |
| $Y_i(a),Y_i$ | Potential and observed success | Set $Y_i(a)=1$ exactly when the treatment- and stratum-specific risk $q_a(C_i)$ exceeds the shared uniform draw $\epsilon_i$. Otherwise set $Y_i(a)=0$. Use realized treatment $A_i$ for the observed outcome. |

## Data-generating process and estimand

- **Estimand.** Sharp lower bound on the double-complier causal risk difference. $\inf_{P^{\ast}}E_{P^{\ast}}[Y(1)-Y(0)\mid A(1)=1,A(2)=2]$, over all full-data laws compatible with assumptions 1–4 and the observed conditional probabilities. The unit is a difference in success probabilities for A versus control. The stratum remains latent even when an individual is seen receiving one active treatment.
- **Truth check.** Construct a linear-fractional optimization over the four compliance strata and eight possible triples of potential outcomes. Match the ten observable conditional cells and apply the Charnes–Cooper transformation. Independently profile the control success attributable to participants who refuse both active arms over the feasible overlap in compliance, and exhibit a feasible law attaining the lower endpoint. Table 4 gives a two-decimal cross-check.

## Benchmark comparison

- **Output and comparator.** Return a scalar lower endpoint. Use the sample cell frequencies in the source bounds or constrained linear program as a comparator. All estimators use the same three columns and the same partial-identification assumptions.
- **Scoring and replication.** Propose 1,000 independent tables at n=1,200. Compute bias, MAE and RMSE on finite outputs, and report attempted tables, valid estimates and the failure rate across all attempts. Log an empty arm, infeasibility, numerical solver failure and unreturned output separately. No silent projection of incompatible sample margins.

## Materials and access

- **Public materials.** The journal record and author manuscript cited above document the hypothetical data. The public description paraphrases the source; reuse of the authors’ material is subject to its terms.
- **Reproduction and protected materials.** The reviewer package holds independently written code, exact verification and configuration. Run `python collect.py check contributions/iv-cheng-small-2006-three-arm-bound-v1 --run --n 128` with the student toolkit and installed NumPy and SciPy. Send the executable package and evaluation seeds through the private review route.
