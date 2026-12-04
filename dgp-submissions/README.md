# Contribute data to StatArena

Choose the guide that fits your contribution. Each guide includes a template, a filled example and instructions for submitting a pull request.

| Contribution | What to submit |
|---|---|
| [Simulated DGP](docs/SIMULATED_DGP.md) | A data-generating process with a scientific motivation, a defined estimand, a verifiable reference value and enough detail to reproduce the simulation. |
| [Real dataset](docs/REAL_DATA_PROBLEM.md) | A real dataset, its origin and contents, research value, and proposed sharing arrangement. Contributions may include the contributor’s own data. |

## Submit a proposal

Choose one track, add one completed Markdown proposal on a new branch, and [open a pull request](https://github.com/Statsinference/Statistical-Intelligence-Arena/compare) to `main` in the StatArena repository. The track guides include the template, a filled example and the corresponding submission path.

For simulations, use the [Simulated DGP PR template](https://github.com/Statsinference/Statistical-Intelligence-Arena/blob/main/.github/PULL_REQUEST_TEMPLATE/simulated-dgp.md) to show the generating equations and any included DAG in the PR description. A DAG is optional supporting information for nonparametric regression, quantile inference, semi-supervised inference and missing data; see the [domain guidance](../website/data-submissions/simulated-dgp/README.md#dag-requirements-by-domain). Automated format checks allow an omitted DAG for every domain.
For real datasets, use the [Real-data PR template](https://github.com/Statsinference/Statistical-Intelligence-Arena/blob/main/.github/PULL_REQUEST_TEMPLATE/real-data.md), which summarizes the data and sharing arrangement.

Use the track template to describe your contribution. If a simulation is intended for official evaluation or the data have restricted access, arrange private review of the full materials with a maintainer. The worked examples illustrate the submission format.
