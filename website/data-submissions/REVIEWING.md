# Review a StatArena data contribution

## Assign and review

1. A maintainer checks the PR scope and the **Website data contribution precheck** result, then requests a GitHub review from someone familiar with the domain and design. Add a reproducibility reviewer when the design or access procedure warrants it.
2. The reviewer checks the items below and uses **Request changes** for actionable revisions or **Approve** when satisfied. Ask the author to revise the same PR.
3. A maintainer checks sharing permissions before merging. The merged proposal records the contribution in the repository. Track inclusion and leaderboard release require a separate evaluation decision.

## Scientific and reproducibility checklist

- **Domain (simulated DGP).** Check the primary domain against the main task and identification design. Resolve missing, unfamiliar or conflicting declarations with the author in PR comments and ask them to update the same proposal. The format check does not validate domain metadata.
- **Metadata (simulated DGP).** Check that source links identify the cited materials, any supplied keywords describe the mechanism, and the estimand name agrees with its full definition. Help clarify formula-first targets without treating the name as a new format gate.
- **Target (simulated DGP or legacy research case).** Is the population or design, estimand, comparison and output clear?
- **Evidence.** Does the source documentation or contributor’s collection description support the stated setting? For a proposed analysis, do its variables, timing and design support the intended use?
- **DAG and equations.** A DAG is optional supporting information for `nonparametric_regression`, `quantile`, `semi_supervised` and `missing_data`; do not require a graph for these domains. Causal-domain submissions should provide a DAG for scientific review. Automated checks permit an omitted DAG and edge lists for every domain, including an unspecified domain. When a graph is supplied, check its stated meaning, directed edges, shared latent parents and scenario-specific changes, and verify consistency with the case's edge lists. For every simulation, verify that the PR preview contains the complete generating equations from the case file and that the proposal explains dependencies, sampling or observation mechanisms and inference assumptions.
- **Simulation.** Are all variables defined, and do the structural equations specify every draw, transformation and dependency? Can the reviewer generate at least one table from a known configuration and check the estimand and reference value? Is each empirical calibration or design choice documented?
- **Equation table.** Check that the table covers each referenced variable, index, function and parameter. Verify that nuisance functions and arm means have explicit formulas with shareable coefficients substituted. Check fixed settings or scenario grids and their provenance. Identify the published settings and the settings used in the run. For random parameters, verify the distributions, hyperparameter values, support or truncation, draw level, sharing and dependencies. Review protected run settings through the agreed channel.
- **Real data.** Is the dataset useful for future research? Are its origin, collection process, contents and main fields clearly described? Check the five-row preview against the described version when available, including any selected columns or masking. Review the proposed sharing arrangement and materials, whether the data are public, available by application or contributed directly. Coordinate non-public review with the contributor. Dataset entries do not require a fixed research question, domain label, causal diagram or reference effect.
- **Benchmark (when proposed).** Is the proposed comparison feasible with the documented input and output? Does the proposed metric match what repeated simulated draws or a real study can establish?
- **Sharing.** Are the public summary and links authorized for release? Keep protected materials in the agreed private review channel. For simulations, check exact evaluation seeds, parameter files and case-specific truths there.

Treat the automated check as structural feedback. Scientific accuracy, access terms and confidentiality require human verification. Review contributed code in an isolated environment without credentials or protected evaluation files.

For an existing PR whose Case file retains source notation, list its one-to-one symbol substitutions under `## DGP preview` (or the legacy `## Causal design preview`) before its subsections. For example, write `**Case file notation.**` followed by one inline code span containing `U -> X, U_i -> X_i, u -> x`. List each changed equation token, including its index when the token has one. When including a DAG, omit a legacy noise node only when it is an independent source with one child, and explain this in the preview.

[Submission guide](README.md)

## Refresh the simulated DGP proposal lists

The [Simulated DGP proposal catalog workflow](../../.github/workflows/simulated-dgp-catalog.yml) regenerates `simulated-dgp/by-domain/` when proposals or catalog inputs change on `main`. It can also be run manually on `main` from the Actions tab.

After tests pass, the bot commits changes only under `simulated-dgp/by-domain/` to the dedicated `submissions/simulated-dgp-catalog` branch, then creates or updates one catalog PR targeting `main`. A reviewer checks and approves the PR, then a maintainer with merge permission merges it manually once all required reviews and checks are satisfied. The bot does not approve its own PR or bypass branch rules. New changes may dismiss previous approvals under the repository rules.

If the lists already match `main`, no commit is created and any outstanding catalog PR is closed as obsolete. If the review branch already contains the generated result, it is reused without another commit. Missing metadata stays visible in the generated lists and workflow summary. Changes confined to the generated directory do not trigger another catalog run. Correct metadata in the source proposals or generator, and reserve the bot branch for generated updates.

Before enabling this workflow, allow GitHub Actions to create pull requests under **Settings → Actions → General → Workflow permissions** (the setting is named **Allow GitHub Actions to create and approve pull requests**). Organization policy must also permit these settings. The job requests `contents: write` and `pull-requests: write` using the repository's `GITHUB_TOKEN`; no personal token or branch-rule exemption is needed for this PR flow. These settings must be configured separately from the workflow file.

The workflow does not push directly to `main` or force-push the review branch. If `main` or the review branch changes during preparation, or GitHub rejects a push or PR creation, the run fails. Check the error and rerun on the latest `main`. The workflow summary links to the catalog PR for review and manual merging. If GitHub displays an **Approve workflows to run** prompt on the bot-created PR, a maintainer must approve those runs separately from the PR review, and any required checks must finish before merging.

## Review DGP similarity reports

The **Simulated DGP similarity review** workflow compares added or modified simulated-DGP proposals with the proposals in a snapshot of `main`. It updates one marked `github-actions[bot]` comment on the PR. This is independent of the existing format precheck. A normal completed run does not mean a proposal is scientifically unique.

Only shared **source identifiers** select candidates: normalized DOI, arXiv identity (ignoring version suffixes), or source URL. Identifiers are extracted from Motivation and references; recognized scholarly links in Public materials are used when that field has no links. Source URLs preserve meaningful paths and queries. Different identifiers are not resolved to the same publication through an external service. Shared titles, source locations and similar formulas do not select candidates. There is no parameter substitution, mathematical equivalence check, or LLM processing.

The comment has two parts:

1. **Proposals sharing a source:** every matched proposal and its shared identifiers. A shared source is a review clue, not a duplicate-DGP verdict. Missing source identifiers and no matching candidates are reported separately.
2. **Candidate generation definitions:** at most three candidates, each in a collapsed block containing its original **Variables and data-generating process** section, including Structural equations, mathematical delimiters, parameter tables and child headings. DOI/arXiv matches are listed before URL-only matches; ties use the proposal path. This is display order, not a similarity ranking.

The section is sliced from the original Markdown, from its level-two heading to the next level-one/two heading outside fenced code, math blocks and comments. Its text is not reconstructed, summarized or HTML-escaped, so GitHub can render the original `$...$`, `$$...$$` and math fences inside the collapsed block. Each block links to the original section at the inspected commit. Missing sections or unclosed Markdown blocks use the original link instead of an altered excerpt. A section above 12,000 characters is linked in full rather than truncated. All candidate links remain in the first part even when only three definitions are displayed.

The bot maintains one marked comment. When a multi-proposal report exceeds the 55,000-character comment budget, it publishes all candidate tables with original links and omits the complete definition blocks; the regular report remains in the Actions summary. If the tables themselves exceed the budget, publication fails explicitly. No equation or parameter table is cut midway. There is no separate Coverage and limitations section. Missing metadata does not reject a PR; execution and API failures fail the workflow and record a failure in the Actions summary once the PR revision is known. The bot also attempts to publish a failure notice when the API is available.

Each comment identifies the inspected PR commit and `main` commit and links to the compared definitions. Updating an existing proposal excludes its own baseline version (and its old path for a rename). Other unmerged PRs are not compared. If new proposals reach `main` after a report, run **Simulated DGP similarity review → Run workflow** on `main` with the open PR number to refresh it. Reviewers still approve and maintainers still merge manually; similarity findings do not automatically reject, approve or merge a PR.

The workflow runs trusted comparison code from `main` and reads the committed baseline proposals from that same local checkout. It reads submitted Markdown from immutable GitHub objects, reusing those API responses within the run. A new run cancels an older run for the same PR. The run log reports the number of API requests and any available rate limit headers. If GitHub rate limits a request, the check stops without trying to post a failure comment.

The workflow requests only `contents: read` and `pull-requests: write`. The latter permission is needed to maintain the comment. Organization policy must permit it. Deploy the workflow and script to `main` before expecting checks to run on incoming PRs.

For a local preview, run:

```bash
python3 website/scripts/check_dgp_similarity.py \
  --local-file website/data-submissions/simulated-dgp/submissions/your-design.md \
  --output /tmp/dgp-similarity-report.md
```

This local command writes only the requested report and makes no GitHub API calls.
