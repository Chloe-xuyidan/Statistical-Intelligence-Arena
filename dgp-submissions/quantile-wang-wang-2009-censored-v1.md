## StatArena data contribution

**Track.** Simulated DGP

**Case file.** `quantile-wang-wang-2009-censored-v1.md`

**Summary.** A censored quantile mechanism in which the latent failure time has a linear location model and the censoring time is exponential and independent. The registered target is a latent 0.3-quantile, and the case separates censoring-aware estimators from naive fits to the observed minimum.

**Materials.** The proposal, generator, analytic truth and independent verification are released with this case file. The article is cited by DOI and is not redistributed.

## Causal design preview

### DAG

```mermaid
flowchart LR
  X1["X1 (continuous covariate)"]
  X2["X2 (binary covariate)"]
  X3["X3 (continuous covariate)"]
  T["T (latent failure time)"]
  C["C (latent censoring time)"]
  Y["Y (observed minimum)"]
  X1 --> T
  X2 --> T
  X3 --> T
  T --> Y
  C --> Y
```

### Structural equations

```math
X_1 \sim \mathrm{Uniform}(0,1), \quad X_2 \sim \mathrm{Bernoulli}(0.5), \quad X_3 \sim \mathrm{Normal}(0,1)
```

```math
T = m(X) + \sigma\,\epsilon, \qquad m(X) = 2.0 + 1.5X_1 - 0.8X_2 + 0.5X_3, \quad \epsilon \sim \mathrm{Normal}(0,1)
```

```math
C \sim \mathrm{Exponential}(\lambda), \quad C \perp (T, X), \qquad Y = \min(T, C), \qquad \Delta = \mathbf{1}\{T \le C\}
```

| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $X_1, X_2, X_3$ | Observed covariates | Uniform(0,1); Bernoulli(0.5); Normal(0,1); mutually independent. |
| $T$ | Latent failure time | $m(X) + \sigma\epsilon$; never exported. |
| $C$ | Latent censoring time | Exponential with rate $\lambda = 0.1$; independent of $T$ and $X$; never exported. |
| $Y$ | Observed response | $\min(T, C)$; exported as `Y`. |
| $\Delta$ | Censoring indicator | $\mathbf{1}\{T \le C\}$; exported as `Delta` in {0, 1}. |
| $m(X)$ | Conditional location | $2.0 + 1.5X_1 - 0.8X_2 + 0.5X_3$. |
| $\sigma$ | Disturbance scale | $1.0$; declared calibration. |
| $\lambda$ | Censoring rate | $0.1$, giving roughly 13 percent censored rows at the registered profile; declared calibration. |
| $x_0$ | Query point | $(0.5, 1, 0)$. |
| $\tau$ | Quantile level | $0.3$, below the censoring threshold that makes the target identifiable. |
| $n, i$ | Table size and row index | Public check $n = 128$; proposed benchmark $n = 500$. |
