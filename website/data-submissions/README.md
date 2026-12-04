# Contribute data to StatArena

Propose one simulated design or one real dataset per pull request. Use the appropriate track guide to describe the contribution.

| Track | What to propose | Start here |
| --- | --- | --- |
| Simulated DGP | A data-generating process with a statistical target and a reproducible reference value | [Guide](simulated-dgp/README.md) · [Template](simulated-dgp/TEMPLATE.md) · [JASA example](simulated-dgp/EXAMPLE.md) · [PR template](../../.github/PULL_REQUEST_TEMPLATE/simulated-dgp.md) |
| Real dataset | A dataset with a description of its origin, contents, research value and sharing arrangement | [Guide](real-data/README.md) · [Template](real-data/TEMPLATE.md) · [PBC example](real-data/EXAMPLE.md) |

## Open a pull request

1. Create a branch from `main` in your fork of the [StatArena repository](https://github.com/Statsinference/Statistical-Intelligence-Arena). If you have write access, you can create the branch in StatArena directly.
2. Copy the template for your track into its `submissions/` directory under `website/data-submissions/`. Create that directory if it is empty. Choose a lowercase, hyphenated filename such as `job-training-earnings.md`. Keep the template headings and replace the prompts with your case.
3. Commit the single case file. [Open a pull request](https://github.com/Statsinference/Statistical-Intelligence-Arena/compare) with `main` as the base and your branch as the compare branch. Use the [Simulated DGP PR template](../../.github/PULL_REQUEST_TEMPLATE/simulated-dgp.md) for an equation preview and any included DAG ([domain guidance](simulated-dgp/README.md#dag-requirements-by-domain)), or the [Real-data PR template](../../.github/PULL_REQUEST_TEMPLATE/real-data.md) to describe the dataset and its sharing arrangement.
4. Check the **Website data contribution precheck** result and address any requested revisions in the same PR. A maintainer will assign a reviewer.

## Materials and access

For real datasets, the PR describes the data and how they can be shared: open download, access by application, direct contribution, or access in a provider-managed environment. Contributors may provide their own data and collection notes. Arrange delivery of non-public materials with the maintainers.

For simulations, arrange review of protected evaluation generators, exact parameters, seeds and case-specific truths through the agreed channel.

## Review

The automated check verifies the submission path, one-file scope and required sections. For simulations, a reviewer examines the design, reference values and reproducibility. For real datasets, a reviewer considers the research value, collection description, contents and sharing arrangement before a maintainer decides whether to merge. A merged proposal records the contribution for the community. Evaluation inclusion is a separate curator decision. [Reviewer checklist](REVIEWING.md)
