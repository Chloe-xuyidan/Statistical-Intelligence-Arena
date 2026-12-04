# Geodesic DiD for Bivariate Gaussian-Mixture Distribution Outcomes

## Research question

- **Primary domain.** `did`

This proposal contributes the multivariate probability-distribution design from Zhou, Kurisu, Otsu, and Müller (2026), “Geodesic Difference-in-Differences.” It asks whether methods can recover a causal change in a distribution-valued outcome when the scientific target is a path in Fisher–Rao geometry rather than a scalar mean difference.

The mechanism tests treatment-induced change in the mixture weights of a bivariate Gaussian mixture. It also tests whether methods preserve the two-period panel structure and the distinction between independent individuals and the many within-person draws used to represent each distribution. This is the multivariate Gaussian-mixture mechanism in Section 5.3; it is distinct from the paper's univariate Wasserstein and network simulations.

## Study design and data source

The source is Yidong Zhou, Daisuke Kurisu, Taisuke Otsu, and Hans-Georg Müller (2026), “Geodesic Difference-in-Differences,” *Biometrika*, DOI [10.1093/biomet/asag054](https://doi.org/10.1093/biomet/asag054), arXiv [2501.17436v2](https://arxiv.org/abs/2501.17436v2). The mechanism and its parameters appear in Section 5.3, PDF page 21. The source sample-size grid, number of Monte Carlo repetitions, and geodesic estimation-error definition appear in Section 5.1, PDF pages 18–19. The public replication code is [`simulations/mvmea.R`](https://github.com/yidongzhou/geodesic-did/blob/6c7237af41226a2d68071c1f54d6e65339297fcb/simulations/mvmea.R) at pinned commit `6c7237af41226a2d68071c1f54d6e65339297fcb`; the estimator implementation is [`R/gdd.R`](https://github.com/yidongzhou/geodesic-did/blob/6c7237af41226a2d68071c1f54d6e65339297fcb/R/gdd.R).

The sampling unit is an individual observed in both periods. Treatment is assigned once, with probability 0.25. One shared latent location is drawn for each person. At each period, the distribution-valued outcome is represented by 500 independent bivariate draws from a person-period Gaussian mixture. The original paper studies `n = 50, 200, 1000` individuals and 500 Monte Carlo replicates. The individual row in the contribution package contains treatment and 2,000 scalar draw coordinates: two dimensions × 500 draws × two periods. It does not treat those draw coordinates as independent DiD units.

The proposal reproduces the source mixture law, within-distribution sample size, grid, and target geometry. It independently implements the random-number stream in NumPy. The local package represents nested arrays as wide numeric rows for the collection interface. Its scalar truth uses deterministic integration over the latent location instead of the author code's 1,000-draw Monte Carlo reference calculation. No article PDF, author code, generated bank, or source data are included.

## DAG and identification

- **DAG edges.** `D -> Z, T -> Z, T -> X, XI -> X, Z -> X`

For each person, treatment group `D` and latent location `xi` are independent. Time and the treatment-by-time term determine the mixture-component probability and component mean shift. The shared `xi` affects both periods; period-specific mixture indicators and Gaussian errors generate the observed draws.

```mermaid
flowchart LR
    D["D (treatment group)"] --> Z["Z (mixture component indicator)"]
    T["T (period index)"] --> Z
    T --> X["X (observed bivariate draw)"]
    XI["XI (shared latent location)"] --> X
    Z --> X
```

The graph uses the aliases `D=D_i`, `T=t`, `XI=xi_i`, `Z=Z_itk(D_i)` and `X=X_itk`. Its period-specific X nodes represent the repeated draws for both periods, sharing the same XI. The deterministic probability pi and component locations are substituted in the displayed laws. Independent Gaussian innovations are kept in those laws and omitted from the graph.

The treatment assignment is randomized in this simulation and independent of `xi`. Consistency maps the observed period-1 mixture to the assigned treatment group. No anticipation holds because treatment does not enter the period-0 law. There is no interference, and individuals are iid. Within a person, period-0 and period-1 outcomes share `xi`, so they are dependent as a panel; conditional on `(xi,D)`, the component indicators and Gaussian errors are independent across draws and periods.

In the Fisher–Rao space, the period-0 mixture law does not depend on treatment group, so `nu_10 = nu_00`. Therefore the control-group geodesic change, transported from `nu_00` to `nu_10`, ends at `nu_01`. This is the source's geodesic parallel-trends identification condition for this design. The treatment effect appears at period 1 through the change from mixture weight 0.5 to 0.7.

## Variables and data-generating process

### Structural equations

- **Structural parents.** `D -> Z, T -> Z, T -> X, XI -> X, Z -> X`

Let `D_i` denote treatment group, `t` period, and `k = 1,...,500` an observation drawn within the person's distribution-valued outcome. Draw independently across individuals:

```math
D_i\sim\mathrm{Bernoulli}(0.25),\qquad \xi_i\sim N_2(0,I_2),\qquad D_i\perp\xi_i.
```

Set `alpha2 = 1`, `beta = 0.2`, `Sigma = 0.5 I_2`, and `1_2 = (1,1)^T`. For the potential distribution under treatment level `d`:

```math
\pi_{dt}=0.5+\beta d t,\qquad
Z_{itk}(d)\mid d,t\sim\mathrm{Bernoulli}(\pi_{dt}),\qquad
\varepsilon_{itk}\sim N_2(0,\Sigma),
```

```math
X_{itk}(d)=\xi_i+(2Z_{itk}(d)-1)\alpha_2t\mathbf 1_2+\varepsilon_{itk},
\qquad X_{itk}=X_{itk}(D_i).
```

Conditional on `(xi_i,D_i)`, the 500 component indicators and errors are independent across draws and periods. The method receives `D_i` and the period-specific bivariate samples. It does not receive the latent location, component indicators, Gaussian errors, unassigned potential samples, density truth, or the GATT.

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| `i,n` | Individual index and independent table size | i=1,...,n; source sizes n=50,200,1000; local check n=128. |
| `t,T,d` | Period, its graph alias and potential treatment | t=0 pre or 1 post; graph T denotes t; d in {0,1} is a fixed potential-treatment level. |
| `k,N` | Within-distribution draw index and draw count | k=1,...,N; N=500 independent bivariate draws per person and period. |
| `D_i,D` | Randomized treatment group and graph/output ID | Bernoulli(0.25), independent of xi_i; fixed across periods; observed as column D. |
| `xi_i,XI` | Shared latent bivariate location and graph alias | N_2(0,I_2), one draw per individual, retained across periods; not exported. |
| `N_2,I_2,1_2` | Bivariate normal notation, identity and direction vector | N_2 has a two-dimensional mean and covariance; I_2 is the 2-by-2 identity; 1_2=(1,1)^T. |
| `alpha2,beta,Sigma` | Fixed source parameters | alpha2=1, beta=0.2 and Sigma=0.5*I_2. These do not vary across subjects or tables. |
| `pi_dt` | Mixture probability | pi_dt=0.5+0.2*d*t; equals 0.5 pre-treatment or under d=0, and 0.7 for d=1 at t=1. |
| `Z_itk(d),Z` | Component indicator and graph alias | Bernoulli(pi_dt), independently drawn across k,t given xi_i,D_i. Z in the graph denotes the realized indicator Z_itk(D_i); not exported. |
| `varepsilon_itk` | Independent Gaussian innovation | N_2(0,0.5*I_2), independent of treatment, xi_i and the component randomizations and across k,t and individuals. |
| `X_itk(d),X_itk,X` | Potential and observed bivariate draws | X_itk(d)=xi_i+(2*Z_itk(d)-1)*t*1_2+varepsilon_itk; observe X_itk=X_itk(D_i), represented by graph X. |
| `Y_it(d),Y_it` | Distribution-valued potential and observed outcomes | Given xi_i, Y_it(d) is the mixture pi_dt*N_2(xi_i+t*1_2,0.5*I_2)+(1-pi_dt)*N_2(xi_i-t*1_2,0.5*I_2). Y_it=Y_it(D_i); its 500 draws represent the distribution. |
| `y0_x1_k,y0_x2_k,y1_x1_k,y1_x2_k` | Observed wide-table coordinates | Two coordinates per draw and period; k is zero-padded from 000 to 499 in column names. Together with D, there are 2001 scalar columns. |
| `nu_dt,E_oplus` | Population Fisher–Rao mean and intrinsic expectation | nu_dt=E_oplus[Y_it given D_i=d], the intrinsic Frechet minimizer of expected squared Fisher–Rao distance. |
| `Gamma,nu_11_prime` | Geodesic transport and counterfactual reference | nu_11_prime=Gamma_(nu_00,nu_01)(nu_10); because nu_10=nu_00, the counterfactual endpoint is nu_01. |
| `gamma,tau` | Geodesic and full GATT | tau=gamma_(nu_11_prime,nu_11), the geodesic connecting the counterfactual and treated post means. |
| `L,d_FR,j` | Scalar path length, metric and density-grid index | L=acos(sum_j sqrt(nu_01,j*nu_11,j)); j=1,...,100 on a 10-by-10 grid over [-4,4]^2; grid densities are normalized to sum to one. |
| `f_xi,m` | Conditional grid density and candidate square-root mean | f_xi is the normalized mixture density at location xi; m lies on the positive unit sphere. Minimize E[acos(inner(sqrt(f_xi),m))^2]. |
| `seed` | Local random stream | Supplied to NumPy PCG64 for each table; local smoke seed 1729. |

The author implementation constructs kernel density estimates for each individual's period-specific outcome on a 10-by-10 grid spanning `[-4,4]` in both coordinates. The package provides the raw within-distribution draws so a reviewer can apply that preprocessing. Its truth calculation evaluates the known mixture density on the same grid, normalizes grid values to sum to one, and solves the intrinsic Fisher–Rao Fréchet-mean objective in the square-root representation. The objective is `min_m E[acos(<sqrt(f_xi),m>)^2]` on the positive unit sphere. Karcher log-exp updates solve the stationarity equation to residual at most `5e-13`; normalizing the ordinary mean of square roots is only an initializer, not a substitute for the intrinsic mean.

## Data-generating process and estimand

The full causal estimand is the source's geodesic ATT:

```math
\nu_{dt}=E_{\oplus}\{Y_{it}\mid D_i=d\},\qquad
\nu'_{11}=\Gamma_{\nu_{00},\nu_{01}}(\nu_{10}),\qquad
\tau=\gamma_{\nu'_{11},\nu_{11}}.
```

The collection hook accepts one scalar value. It records the length of this GATT, in Fisher–Rao radians. As `nu_10 = nu_00`, its reference point is `nu_11' = nu_01`, and on normalized grid density vectors `f` and `g` the registered scalar is

```math
L=d_{FR}(\nu_{01},\nu_{11})=
\arccos\left(\sum_{j=1}^{100}\sqrt{\nu_{01,j}\nu_{11,j}}\right).
```

The 128-by-128 Gauss–Hermite estimate is `0.15464524388427414` radians. Comparing quadrature orders 96 and 128 gives the recorded numerical error diagnostic; the independent verification uses 192-by-192 Gauss–Legendre quadrature over `[-8,8]^2`. The independent verifier uses a distinct fixed-point intrinsic-mean solver and directly compares its GL result with the actual GH truth, in addition to checking GL refinement. The method-comparison proposal should retain the source's full geodesic target and `d_G` score when a method returns a path, in addition to scalar path-length bias and RMSE.

## Benchmark comparison

Use the same generated individual panels for every method. A method receives the treatment indicator and the two sets of 500 bivariate draws; density estimation and Fisher–Rao preprocessing are applied consistently. Compare the geodesic DiD estimator with any stated baseline for distribution-valued outcomes. For methods that return full GATT paths, report the source's geodesic error `d_G` at the counterfactual treated post-period reference. Also report bias and RMSE for the scalar GATT length, and report interval coverage and length only for methods that provide intervals.

The source grid is `n = 50, 200, 1000`, with 500 attempted replicates per size and 500 within-distribution draws. Replicate seeds should be deterministically assigned and the same replicate tables shared across methods. Report failed fits, missing estimates, and numerical preprocessing failures by method and sample size; do not silently exclude them. The contribution's 128-row CPU check is an interface and truth smoke check. No 500-replicate estimator benchmark is claimed as completed.

## Materials and access

The source paper is available through its [Biometrika DOI](https://doi.org/10.1093/biomet/asag054) and [arXiv v2](https://arxiv.org/abs/2501.17436v2). The public author repository and relevant simulation file are linked at the pinned commit above. The local contribution package contains the independent generator, truth calculation, verification, source equations, and CPU check evidence. Reproduce that check from the student-package root with:

```bash
python3 collect.py check ../DGP/D4/did-zhou-2026-geodesic-mv-mixture-v1 --run --n 128 --seed 1729
```

The paper and author implementation are not bundled. The implementation is independently written; only the published equations, parameter values, grid, and scientific target are reproduced. This proposal and package are candidates for maintainer review. The local machine check does not certify the scientific assumptions, the numerical truth, or acceptance into the benchmark.
