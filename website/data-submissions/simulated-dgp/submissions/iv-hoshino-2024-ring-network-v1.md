# Direct encouragement effects in a fixed ring network with noncompliance and interference

## Research question

- **Primary domain.** `iv`
- **Keywords.** Network interference; Noncompliance; Randomized encouragement; Fixed finite population
- **Question and intended use.** Estimate an unconditional direct-IV ratio on a fixed 500-node ring. This migrates the archived network design, preserving both interference mechanisms and both neighborhood widths.
- **Behavior under test.** Recover a compliance-weighted direct effect without assuming independent nodes or no interference. This is a network-aware evaluation candidate whose table interface and target still require maintainer evaluation approval.

## Study design and data source

- **Motivation and references.** Hoshino and Yanagi (2024), [Causal Inference with Noncompliance and Unknown Interference](https://arxiv.org/pdf/2108.07455v5), JASA 119(548), 2869–2880, DOI 10.1080/01621459.2023.2284413. The archived source locator is arXiv v5, Appendix G.1, PDF pages 73–75 (supplement S37–S39): DGP1/DGP2, coefficient distributions, N=500 and L=2/3. Source-audit statements are inherited archive evidence, not a new claim to reproduce published experiments.
- **Source versus adaptation.** Preserve the two source mechanisms and four scenarios; freeze new coefficient draws using Python seeds 314159 (DGP1) and 271828 (DGP2) because author vectors are unavailable. The target deliberately averages other encouragements unconditionally, unlike the paper's selected exposure-conditioned targets. One row is an entire network, an explicit interface adaptation. These changes are not additional mechanism families.
- **Population and sampling.** The finite population is one fixed ring of $`N=500`$ nodes. Each row is a new independent encouragement experiment on that same network and coefficient realization. $`n=128`$ means 128 full-network experiments, not 128 nodes; within-row outcomes are dependent. Replicate evaluation tables repeat this experiment design, conditional on the frozen network.

## DAG and identification

- **Variables and causal structure.** Z_i is binary encouragement, A_i is treatment (source D_i), and Y_i is outcome. Coefficients are fixed node attributes, not new row-level random variables. The diagram shows the union of paths between an arbitrary node i and one neighbor j; expand it for every ordered adjacent pair. DGP1 includes cross-node Z_j -> A_i but no A_j -> Y_i; DGP2 includes A_j -> Y_i but no cross-node encouragement-to-treatment edge.
- **DAG edges.** `Z_i -> A_i, Z_j -> A_j, Z_j -> A_i, Z_i -> A_j, A_i -> Y_i, A_j -> Y_j, A_j -> Y_i, A_i -> Y_j`
- **Assumptions.** Independent Bernoulli encouragement assignments across nodes, a fixed known network and nonzero average first stage. Own encouragement weakly increases own treatment. Interference is explicitly retained. In DGP1 own outcome depends only on own treatment; in DGP2 a node's encouragement changes only its own treatment, so its neighbors' treatment contributions to its own outcome are unchanged when its encouragement is toggled. These restrictions identify the specified direct ratio; they do not identify every spillover or justify a no-interference LATE.

```mermaid
flowchart LR
  Z_i["Z_i (node i encouragement)"] --> A_i["A_i (node i treatment)"]
  Z_j["Z_j (neighbor encouragement)"] --> A_j["A_j (neighbor treatment)"]
  Z_j --> A_i
  Z_i --> A_j
  A_i --> Y_i["Y_i (node i outcome)"]
  A_j --> Y_j["Y_j (neighbor outcome)"]
  A_j --> Y_i
  A_i --> Y_j
```

## Variables and data-generating process

- **Variables and observed input.** One row contains Z0,...,Z499,D0,...,D499,Y0,...,Y499 (1500 columns; the generator may interleave them). Source D maps to A. Supply N, L and the modulo-ring adjacency to every estimator as design information. Coefficient vectors, counterfactual outcomes and compliance weights are not estimator features.
- **Draw order and scenarios.** Draw node coefficients once, as specified below, then hold them fixed for all rows/tables. For each row independently sample all 500 Z values, compute all treatments simultaneously from Z, then outcomes. Within each DGP, L=2 and L=3 share the identical coefficient vectors. The two DGPs use different frozen vectors; the complete numbers are preserved in the linked JSON parameter objects.

### Structural equations

- **Structural parents.** `Z_i -> A_i, Z_j -> A_j, Z_j -> A_i, Z_i -> A_j, A_i -> Y_i, A_j -> Y_j, A_j -> Y_i, A_i -> Y_j`

```math
N=500,\qquad \mathcal N_i=\{i-L,\ldots,i-1,i+1,\ldots,i+L\}\pmod{500},\quad L\in\{2,3\},\quad Z_i\overset{\rm iid}{\sim}\mathrm{Bernoulli}(0.4).
```

#### Scenario DGP1: encouragement interference in treatment

```math
\begin{aligned}
&\beta_{0i}\sim N(1,1),\quad\beta_{1i}\sim U(1,2),\quad\gamma_{0i}\sim N(-1.5,1),\quad\\
&A_i=1\{\gamma_{0i}+Z_i+\sum_{j\in\mathcal N_i}Z_j\geq0\},\quad\\
&Y_i=\beta_{0i}+\beta_{1i}A_i.
\end{aligned}
```

#### Scenario DGP2: treatment interference in outcome

```math
\begin{aligned}
&\beta_{0i}\sim N(1,1),\quad\beta_{1i}\sim U(1,2),\quad\beta_{2i}\sim N(1,1),\quad\gamma_{0i}\sim N(-1,1),\quad\\
&A_i=1\{\gamma_{0i}+Z_i\geq0\},\quad\\
&Y_i=\beta_{0i}+\beta_{1i}A_i+\beta_{2i}\sum_{j\in\mathcal N_i}A_j.
\end{aligned}
```

All coefficient draws are independent across nodes and coefficient types before freezing, with no truncation; the second Normal argument is variance. They are independent of every encouragement experiment. There is no additional row-level outcome disturbance.

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $`r,n,i,j,N`$ | Experiment and node indices | $`r=1,\ldots,n`$ independent full-network rows; $`i,j=0,\ldots,499`$; $`N=500`$. |
| $`L,\mathcal N_i`$ | Neighborhood half-width and set | $`L\in\{2,3\}`$, modulo ring as above; 2L neighbors. |
| $`Z_i,A_i,Y_i`$ | Encouragement, treatment and outcome | Binary Z/A, real Y; source D_i maps to A_i. |
| $`\gamma_{0i},\beta_{0i},\beta_{1i},\beta_{2i}`$ | Fixed node coefficients | Source distributions above; full frozen values in the linked JSON parameter objects, shared across both L values within each DGP; beta2 is unused in DGP1. |
| $`w_i,K,p_k`$ | Own-compliance weight, neighbor count and its mass | DGP1: $`K\sim\mathrm{Binomial}(2L,0.4),\ p_k=\binom{2L}{k}(0.4)^k(0.6)^{2L-k},\ w_i=\sum_{k=0}^{2L} p_k\,\mathbf{1}\{\gamma_{0i}+k\lt0\le\gamma_{0i}+k+1\}`$. DGP2: $`w_i=\mathbf{1}\{\gamma_{0i}\lt0\le\gamma_{0i}+1\}`$. |
| $`Y_i(z,Z_{-i}),A_i(z,Z_{-i}),\theta`$ | Encouragement interventions and ratio | Toggle only node i encouragement to z, hold other assignments fixed, average over independent $`\mathrm{Bernoulli}(0.4)`$ $`Z_{-i}`$. Formula below. |

Increasing L from 2 to 3 adds two neighbors per node. In DGP1 this changes the first-stage exposure to neighbors’ encouragements. In DGP2 it changes the outcome’s exposure to neighbors’ treatments, while the direct ratio is shared by both L values.

| Legacy scenario | DGP | L | Reference direct ratio |
| --- | --- | --- | --- |
| `DGP1_L2_new_draw` | 1 | 2 | 1.5004749754609084 |
| `DGP1_L3_new_draw` | 1 | 3 | 1.4982310561355603 |
| `DGP2_L2_new_draw` | 2 | 2 | 1.52768116166732 |
| `DGP2_L3_new_draw` | 2 | 3 | 1.52768116166732 |

## Data-generating process and estimand

- **Estimand.** Unconditional local average direct effect (direct-IV ratio):

```math
\theta=\frac{\sum_{i=0}^{499}E_{Z_{-i}}[Y_i(1,Z_{-i})-Y_i(0,Z_{-i})]}{\sum_{i=0}^{499}E_{Z_{-i}}[A_i(1,Z_{-i})-A_i(0,Z_{-i})]}=\frac{\sum_i\beta_{1i}w_i}{\sum_iw_i}.
```

The ratio concerns changes in each toggled node's own outcome, not the sum of all outcomes affected by that node. It is conditional on the frozen finite population and averages other assignments under the specified design.

- **Truth check.** DGP1 uses the finite binomial sum for w_i; DGP2 uses the fixed own-complier indicator. Enumerating the $`2^{2L}`$ neighbor encouragement patterns independently verifies DGP1. Under DGP2, neighboring treatment contributions to Y_i cancel under the own-Z_i toggle. The denominator must remain nonzero. $`L\in\{2,3\}`$ share the DGP2 truth because the own-compliance set is unchanged. No Monte Carlo approximation is needed for these reference values.

## Benchmark comparison

- **Output and comparator.** A network-aware Horvitz–Thompson ratio estimates the numerator and denominator using known assignment probability .4, averaging own-node encouragement contrasts across full experiments. Compare it with a node-iid 2SLS analysis as an explicitly incorrect variance/dependence comparator. Every method receives the same full-network rows and adjacency. Return the scalar direct ratio and optionally a 95% interval. No coefficient or compliance-weight oracle is supplied.
- **Scoring and replication.** Proposed, unexecuted plan: 1000 independently seeded tables per scenario, each containing n=128 independent full-network experiments. Keep the frozen coefficients fixed. Report bias, RMSE, valid-estimate denominator, failures and optional 95% coverage/length, separately per scenario; any overall summary weights the four scenarios equally. Missing/nonfinite estimates and zero estimated denominators count as failures among all attempts. Compute uncertainty using independent experiment rows or design-based network methods, never an assumption that all 500n node records are iid. Scientific approval of this interface/target precedes leaderboard inclusion.

## Materials and access

- **Public materials.**
- [Legacy scientific record `iv-hoshino-2024-ring-network-v1`](../../../../dgp-submissions/registry/drafts/iv-hoshino-2024-ring-network-v1.json); [preserved generator](../../../../dgp-submissions/registry/generators/iv-hoshino-2024-ring-network-v1.py). The archive path is recorded under `provenance.submission_file` and `implementation.source_archive`.

The old files, archives and entry points remain unchanged. These are existing disclosed simulation settings, not held-out test secrets. This migration links source publications and independently implemented archived code without redistributing article PDFs or author programs. Copyright remains with the original holders; repository inclusion does not grant additional permissions. Maintainers still review sharing and scientific acceptance before release.

- **Reproduction and protected materials.** In a credential-free working directory, extract the record's generator.py, truth.py and config.json from the linked archive. For each named scenario select `params=config["scenarios"][scenario]`, call `generate(config=params,n=128,seed=1729)` and `truth(config=params)`. Use Python with the archive's declared dependencies (NumPy for the PCG64 implementation). Record archive hashes and dependency versions; never pass the entire config to a single-scenario hook. Future held-out seeds/tables remain in a separate private review channel. The present check is generation and truth reproduction, not estimator performance or coverage.

### Exact frozen parameter material

The complete numerical vectors are incorporated by reference to the existing repository JSON records below. They are disclosed run settings, not protected or missing parameters. Reuse the exact numbers without redrawing from a seed; the source distributions above explain their provenance. This avoids duplicating large vectors in the summary.

| Record | SHA-256 of JSON | Exact location |
| --- | --- | --- |
| [iv-hoshino-2024-ring-network-v1](../../../../dgp-submissions/registry/drafts/iv-hoshino-2024-ring-network-v1.json) | `60d1a6038fb8b6ba1b02d2b79a22f13ee80069ccda8dd88e94a3cd9ee49fd994` | `scenarios[*].parameters`; select by `scenarios[*].id` in the mapping table |

From the repository root, extract every numeric setting deterministically:

```python
import json
from pathlib import Path
records = ['iv-hoshino-2024-ring-network-v1']
for record in records:
    data = json.loads(Path("dgp-submissions/registry/drafts", record + ".json").read_text())
    for scenario in data["scenarios"]:
        print(scenario["id"], scenario["parameters"])
```

`beta0`, `beta1`, `beta2` and `gamma0` each contain 500 coefficients ordered by node $`i=0,\ldots,499`$. DGP1 beta2 is stored but unused. Select model=1/2 and $`L\in\{2,3\}`$; both L choices reuse the corresponding vectors.


**Migration reproduction check (2026-12-01).** All 4 archived scenario entries mapped to this proposal were rerun at n=128, seeds 1729 and 1730, using reviewed generator/truth code in separate temporary directories with a cleared environment and no credentials. Checks passed for observed-only schema, finite values, row counts, same-seed reproduction, different-seed change, unchanged configurations and agreement with the archived target values. Python 3.12.5, NumPy 2.5.5 and SciPy 1.18.1 were available; exact runtime versions and file hashes are retained in the migration evidence. No archived verify.py, author estimator or coverage experiment was executed. These checks are not independent-person scientific acceptance.
