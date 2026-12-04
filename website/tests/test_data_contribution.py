import base64
import re
import sys
import unittest
from pathlib import Path


SITE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SITE / "scripts"))
from check_data_contribution import (  # noqa: E402
    ValidationError,
    check_changes,
    check_pull_request,
    parse_preview_dag,
    read_git_markdown,
    required_sections,
    validate_markdown,
)


SIMULATED = "simulated-dgp"
REAL = "real-data"
BASE_REPO = "Statsinference/statsinference.github.io"
RESEARCH_REPO = "Statsinference/Statistical-Intelligence-Arena"
PATH = f"data-submissions/{SIMULATED}/submissions/teaching-case.md"
EDGES = "X -> M, M -> Y, X -> Y"
EQUATION_PROSE = "M = X + E_M and Y = M + X + E_Y."
EQUATIONS = ("M = X + E_M", "Y = M + X + E_Y")
MERMAID = '\n'.join((
    'flowchart LR',
    '  X["X (covariate)"] --> M["M (mediator)"]',
    '  M --> Y["Y (outcome)"]',
    '  X --> Y',
))
BLOCK_DAG = '''block-beta
  columns 3
  space X("X (covariate)") space
  space:3
  A("A (treatment)") space Y("Y (outcome)")
  X --> Y
  A --> Y'''
LEGACY_EDGES = "U -> Y, A -> Y, E -> Y"
NOTATION = "U -> X, E -> epsilon, U_i -> X_i, E_i -> epsilon_i, u -> x"
LEGACY_EQUATIONS = (
    r"U_i \sim \mathrm{Uniform}(0,1), \qquad A_i \sim \mathrm{Bernoulli}(1/2), "
    r"\qquad E_i \sim \mathcal{N}(0,\sigma^2).",
    r"\mu_1(u) = d + \beta u + g(u).",
    r"Y_i = (1-A_i)\mu_0(U_i) + A_i\mu_1(U_i) + E_i.",
)
NORMALIZED_EQUATIONS = (
    r"X_i \sim \mathrm{Uniform}(0,1), \qquad A_i \sim \mathrm{Bernoulli}(1/2), "
    r"\qquad \epsilon_i \sim \mathcal{N}(0,\sigma^2).",
    r"\mu_1(x) = d + \beta x + g(x).",
    r"Y_i = (1-A_i)\mu_0(X_i) + A_i\mu_1(X_i) + \epsilon_i.",
)


def proposal(track=SIMULATED, dag_edges=EDGES, structural_parents=EDGES):
    body = ["# A single benchmark case"]
    for heading in required_sections(track):
        section = f"## {heading}\nA short explanation with [a source](https://example.com)."
        if track == SIMULATED and heading == "DAG and identification":
            section += f"\n\n- **DAG edges.** `{dag_edges}`"
        if track == SIMULATED and heading == "Variables and data-generating process":
            section += (
                f"\n\n### Structural equations\n\n{EQUATION_PROSE}"
                f"\n\n- **Structural parents.** `{structural_parents}`"
            )
        body.append(section)
    return "\n\n".join(body).encode()


def math_blocks(equations, opening="$$", closing="$$"):
    return "\n\n".join(f"{opening}\n{equation}\n{closing}" for equation in equations)


def simulated_case_with_math(equations=EQUATIONS, edges=EDGES):
    return proposal(dag_edges=edges, structural_parents=edges).replace(
        EQUATION_PROSE.encode(), math_blocks(equations).encode(),
    )


def causal_preview(dag=MERMAID, equations=None, notation=None):
    if equations is None:
        equations = math_blocks(EQUATIONS)
    notation_line = f"**Case file notation.** `{notation}`\n\n" if notation else ""
    return (
        "## Causal design preview\n\n"
        f"{notation_line}"
        f"### DAG\n\n```mermaid\n{dag}\n```\n\n"
        f"### Structural equations\n\n{equations}\n"
    )


def graphless_case(domain=None, *, keep_dag_section=False):
    raw = simulated_case_with_math()
    for field in ("DAG edges", "Structural parents"):
        raw = raw.replace(f"- **{field}.** `{EDGES}`".encode(), b"")
    if not keep_dag_section:
        start = raw.index(b"## DAG and identification")
        end = raw.index(b"## Variables and data-generating process")
        raw = raw[:start] + raw[end:]
    if domain is not None:
        raw = raw.replace(b"## Research question\n",
                          f"## Research question\n- **Primary domain.** {domain}\n".encode())
    return raw


def equation_preview(equations=EQUATIONS):
    return "## Causal design preview\n\n### Structural equations\n\n" + math_blocks(equations)


class MetadataCompatibilityTests(unittest.TestCase):
    def test_domain_and_keywords_do_not_add_format_requirements(self):
        for metadata in (
            "",
            "- **Primary domain.** `cate`\n- **Keywords.** Nonlinearity; Effect heterogeneity\n",
            "- **Primary domain.** NRI\n- **Keywords.**\n",
            "- **Primary domain.**\n- **Keywords.**\n",
            "- **Primary domain.** A new research area\n",
        ):
            with self.subTest(metadata=metadata):
                body = proposal().replace(b"## Research question\n", ("## Research question\n" + metadata).encode())
                validate_markdown(body, SIMULATED)
                self.assertTrue(check_changes([{"filename": PATH, "status": "added"}], lambda _: body))

    def test_metadata_preserves_existing_placeholder_and_dag_checks(self):
        metadata = b"- **Primary domain.** cate\n- **Keywords.** Nonlinearity\n"
        for body in (proposal(structural_parents="none"),
                     proposal().replace(b"A single benchmark case", b"[TODO: title]")):
            with self.assertRaises(ValidationError):
                validate_markdown(body.replace(b"## Research question\n", b"## Research question\n" + metadata), SIMULATED)
        with self.assertRaises(ValidationError):
            validate_markdown(proposal().replace(b"## Research question\n",
                              b"## Research question\n- **Primary domain.** [TODO: domain]\n"), SIMULATED)


class OptionalDAGTests(unittest.TestCase):
    def test_noncausal_and_unspecified_domains_allow_omitted_dag(self):
        domains = (
            "nonparametric_regression", "quantile", "semi_supervised", "missing_data",
            None, "", "A new research area", "NRI", "`quantile`",
        )
        for domain in domains:
            with self.subTest(domain=domain):
                raw = graphless_case(domain)
                validate_markdown(raw, SIMULATED)
                validate_markdown(raw, SIMULATED, pr_body=equation_preview())

    def test_causal_domains_require_dag_section_and_edges(self):
        for domain in ("ate", "cate", "mediation", "iv", "proximal", "did", "synthetic_control", "`ATE`"):
            with self.subTest(domain=domain):
                with self.assertRaisesRegex(ValidationError, "DAG and identification"):
                    validate_markdown(graphless_case(domain), SIMULATED)
                raw = graphless_case(domain, keep_dag_section=True)
                with self.assertRaisesRegex(ValidationError, "DAG edges"):
                    validate_markdown(raw, SIMULATED)
                start = raw.index(b"## DAG and identification")
                end = raw.index(b"## Variables and data-generating process")
                with self.assertRaisesRegex(ValidationError, "Fill.*DAG and identification"):
                    validate_markdown(raw[:start] + b"## DAG and identification\n\n" + raw[end:], SIMULATED)

    def test_causal_domains_require_matching_mermaid_in_preview(self):
        for domain in ("ate", "cate", "mediation", "iv", "proximal", "did", "synthetic_control"):
            raw = simulated_case_with_math().replace(
                b"## Research question\n", f"## Research question\n- **Primary domain.** `{domain}`\n".encode(),
            )
            with self.subTest(domain=domain):
                validate_markdown(raw, SIMULATED)
                validate_markdown(raw, SIMULATED, pr_body=causal_preview())
                for preview in (
                    equation_preview(),
                    causal_preview().replace(f"```mermaid\n{MERMAID}\n```", "No diagram supplied."),
                    causal_preview().replace(f"```mermaid\n{MERMAID}\n```", f"<!-- {MERMAID} -->"),
                    causal_preview().replace("X --> Y", "Y --> X"),
                ):
                    with self.subTest(preview=preview), self.assertRaisesRegex(ValidationError, "DAG"):
                        validate_markdown(raw, SIMULATED, pr_body=preview)

    def test_domain_is_read_only_from_visible_research_question_metadata(self):
        field = "- **Primary domain.** cate"
        raw = graphless_case()
        for inserted in (f"<!-- {field} -->", f"```markdown\n{field}\n```", f"$$\n{field}\n$$"):
            with self.subTest(inserted=inserted):
                body = raw.replace(b"## Research question\n", f"## Research question\n{inserted}\n".encode())
                validate_markdown(body, SIMULATED, pr_body=equation_preview())
        validate_markdown(raw + f"\n{field}\n".encode(), SIMULATED, pr_body=equation_preview())

    def test_dag_section_can_be_populated_or_empty_without_a_graph(self):
        raw = graphless_case(keep_dag_section=True)
        start = raw.index(b"## DAG and identification")
        end = raw.index(b"## Variables and data-generating process")
        empty = raw[:start] + b"## DAG and identification\n\n" + raw[end:]
        for draft in (raw, empty):
            with self.subTest(draft=draft):
                validate_markdown(draft, SIMULATED, pr_body=equation_preview())

    def test_preview_can_omit_the_dag_heading_or_contain_an_omission_note(self):
        for preview in (
            equation_preview(),
            equation_preview().replace("### Structural equations", "### DAG\nNo diagram supplied.\n\n### Structural equations"),
        ):
            with self.subTest(preview=preview):
                validate_markdown(graphless_case(), SIMULATED, pr_body=preview)

    def test_edge_lists_do_not_require_a_preview_diagram(self):
        validate_markdown(simulated_case_with_math(), SIMULATED, pr_body=equation_preview())

    def test_omitting_dag_does_not_relax_equations_or_other_sections(self):
        raw = graphless_case()
        for equations in ((), EQUATIONS[:1], (EQUATIONS[0], "Y = M + 2 X + E_Y")):
            with self.subTest(equations=equations), self.assertRaisesRegex(ValidationError, "Structural equations"):
                validate_markdown(raw, SIMULATED, pr_body=equation_preview(equations))
        for draft in (
            raw.replace(b"### Structural equations", b"### Other equations"),
            raw.replace(math_blocks(EQUATIONS).encode(), b""),
            raw.replace(b"## Materials and access\nA short explanation with [a source](https://example.com).",
                        b"## Materials and access\n"),
        ):
            with self.subTest(draft=draft), self.assertRaises(ValidationError):
                validate_markdown(draft, SIMULATED)

    def test_supplied_preview_dag_still_requires_matching_edge_lists(self):
        with self.assertRaisesRegex(ValidationError, "declare both"):
            validate_markdown(graphless_case(), SIMULATED, pr_body=causal_preview())
        raw = simulated_case_with_math().replace(b"## Research question\n",
                                                b"## Research question\n- **Primary domain.** missing_data\n")
        with self.assertRaisesRegex(ValidationError, "DAG must match"):
            validate_markdown(raw, SIMULATED, pr_body=causal_preview(MERMAID.replace("X --> Y", "Y --> X")))

    def test_duplicate_dag_sections_and_previews_are_rejected(self):
        raw = graphless_case(keep_dag_section=True)
        with self.assertRaisesRegex(ValidationError, "headings once"):
            validate_markdown(raw + b"\n\n## DAG and identification\n", SIMULATED)
        with self.assertRaisesRegex(ValidationError, "Include one Causal design preview"):
            validate_markdown(graphless_case(), SIMULATED, pr_body=equation_preview() + "\n\n" + equation_preview())

    def test_equation_only_preview_supports_explicit_notation(self):
        raw = graphless_case().replace(math_blocks(EQUATIONS).encode(), math_blocks(LEGACY_EQUATIONS).encode())
        preview = equation_preview(NORMALIZED_EQUATIONS).replace(
            "### Structural equations",
            "**Case file notation.** `U_i -> X_i, E_i -> epsilon_i, u -> x`\n\n### Structural equations",
        )
        validate_markdown(raw, SIMULATED, pr_body=preview)


class MarkdownTests(unittest.TestCase):
    def test_both_tracks_and_dag_fence(self):
        for track in (SIMULATED, REAL):
            validate_markdown(proposal(track), track)
        valid = proposal().replace(
            b"## DAG and identification\nA short explanation with [a source](https://example.com).",
            b"## DAG and identification\n```mermaid\nflowchart LR\n  X --> Y\n```",
        )
        validate_markdown(valid, SIMULATED)

    def test_published_examples_and_unfilled_templates(self):
        for track in (SIMULATED, REAL):
            directory = SITE / "data-submissions" / track
            validate_markdown((directory / "EXAMPLE.md").read_bytes(), track)
            with self.assertRaises(ValidationError):
                validate_markdown((directory / "TEMPLATE.md").read_bytes(), track)

    def test_track_guides_contain_the_canonical_copyable_template(self):
        for track in (SIMULATED,):
            with self.subTest(track=track):
                directory = SITE / "data-submissions" / track
                guide = (directory / "README.md").read_text(encoding="utf-8")
                template = (directory / "TEMPLATE.md").read_text(encoding="utf-8")
                self.assertEqual(guide.count("```markdown\n"), 1)
                _, _, fence_and_rest = guide.partition("```markdown\n")
                embedded, close, _ = fence_and_rest.partition("\n```\n")
                self.assertTrue(close, "The template code fence must close")
                self.assertEqual(embedded + "\n", template)
                self.assertEqual(
                    tuple(line.removeprefix("## ") for line in embedded.splitlines()
                          if line.startswith("## ")),
                    required_sections(track),
                )

    def test_real_dataset_guide_links_to_canonical_template(self):
        guide = (SITE / "data-submissions/real-data/README.md").read_text()
        self.assertIn("(TEMPLATE.md)", guide)

    def test_legacy_real_cases_remain_valid(self):
        raw = "# Legacy case\n" + "".join(
            "\n## " + heading + "\nDocumented case details.\n"
            for heading in required_sections(REAL, legacy=True))
        validate_markdown(raw.encode(), REAL)
        with self.assertRaises(ValidationError):
            validate_markdown(raw.replace("## Materials and access", "## Missing section").encode(), REAL)

    def test_real_dataset_preview_and_schema_validation(self):
        raw = proposal(REAL)
        preview = b"\n### Data preview (first five rows)\n| x |\n| --- |\n| 1 |\n| 2 |\n| 3 |\n| 4 |\n| 5 |\n"
        validate_markdown(raw + preview, REAL)
        # A heading inside a code example must not select the legacy schema.
        validate_markdown(raw + b"\n```markdown\n## Research question\n```\n", REAL)
        for altered in (
            raw.replace(b"## Data contents", b"## Missing section"),
            raw + b"\n## Dataset overview\nRepeated section.\n",
            raw.replace(b"## Origin and collection", b"## Data contents", 1),
        ):
            with self.assertRaises(ValidationError):
                validate_markdown(altered, REAL)

    def test_empty_placeholder_wrong_track_and_duplicate_heading(self):
        unfinished = proposal().replace(b"A short explanation", b"[TODO: add this]")
        empty = proposal().replace(b"A short explanation with [a source](https://example.com).", b"<!-- blank -->")
        repeated = proposal() + b"\n\n## Research question\nAnother question."
        for raw in (unfinished, empty, repeated, proposal(REAL), b"not markdown", b"\xff"):
            with self.subTest(raw=raw[:90]), self.assertRaises(ValidationError):
                validate_markdown(raw, SIMULATED)

    def test_no_hidden_or_fenced_required_section(self):
        for opening, closing in ((b"<!-- ", b" -->"), (b"```text\n", b"\n```")):
            hidden = proposal().replace(
                b"## Materials and access\nA short explanation with [a source](https://example.com).",
                opening + b"## Materials and access\ncontent" + closing,
            )
            with self.subTest(opening=opening), self.assertRaises(ValidationError):
                validate_markdown(hidden, SIMULATED)

    def test_simulated_proposal_requires_variables_and_data_generating_process(self):
        heading = b"## Variables and data-generating process"
        raw = proposal()
        start = raw.index(heading)
        end = raw.index(b"## Data-generating process and estimand", start)
        with self.assertRaisesRegex(ValidationError, heading.decode().removeprefix("## ")):
            validate_markdown(raw[:start] + raw[end:], SIMULATED)

    def test_matching_edges_accept_reordering_and_empty_graph(self):
        validate_markdown(proposal(structural_parents="X->Y, X -> M, M   -> Y"), SIMULATED)
        validate_markdown(proposal(dag_edges="none", structural_parents="none"), SIMULATED)

    def test_matching_edges_accept_a_union_of_distinct_scenario_dags(self):
        edges = "long_variable_name -> Y, Y -> long_variable_name"
        validate_markdown(proposal(dag_edges=edges, structural_parents=edges), SIMULATED)

    def test_mismatched_edges_identify_the_missing_arrows(self):
        raw = proposal(structural_parents="Y -> X, X -> M, M -> Y")
        message = r"Missing from Structural parents: `X -> Y`.*Missing from DAG edges: `Y -> X`"
        with self.assertRaisesRegex(ValidationError, message):
            validate_markdown(raw, SIMULATED)

    def test_malformed_edges_are_rejected(self):
        for edges, message in (
            ("long variable name -> Y", "node IDs"),
            ("X <- Y", "Invalid arrow"),
            ("X -> X", "self-arrow"),
            ("X -> Y, X->Y", "repeats"),
        ):
            with self.subTest(edges=edges), self.assertRaisesRegex(ValidationError, message):
                validate_markdown(proposal(dag_edges=edges, structural_parents=edges), SIMULATED)

    def test_structural_equations_require_visible_heading_and_body(self):
        heading = b"### Structural equations"
        body = b"M = X + E_M and Y = M + X + E_Y."
        raw = proposal()
        for draft, message in (
            (raw.replace(heading, b"<!-- " + heading + b" -->"), r"Add a `### Structural equations`"),
            (raw.replace(heading, b"```md\n" + heading + b"\n```"), r"Add a `### Structural equations`"),
            (raw.replace(body, b"<!-- " + body + b" -->"), "Fill the Structural equations"),
        ):
            with self.subTest(message=message), self.assertRaisesRegex(ValidationError, message):
                validate_markdown(draft, SIMULATED)

    def test_github_math_fence_supplies_structural_equation_content(self):
        raw = proposal().replace(
            b"M = X + E_M and Y = M + X + E_Y.",
            b"```math\nM = X + E_M\nY = M + X + E_Y\n```",
        )
        validate_markdown(raw, SIMULATED)

    def test_edge_fields_must_be_visible_and_in_their_sections(self):
        raw = proposal()
        for field in ("DAG edges", "Structural parents"):
            bullet = f"- **{field}.** `{EDGES}`".encode()
            moved = raw.replace(bullet, b"") + b"\n\n" + bullet
            for draft in (moved, raw.replace(bullet, b"<!-- " + bullet + b" -->"),
                          raw.replace(bullet, b"```md\n" + bullet + b"\n```")):
                with self.subTest(field=field), self.assertRaisesRegex(ValidationError, f"Add .*{field}"):
                    validate_markdown(draft, SIMULATED)


class PreviewTests(unittest.TestCase):
    def test_preview_accepts_matching_diagram_and_equations(self):
        spaced = ("M =  X + E_M", "Y = M +\n    X + E_Y")
        for equations in (math_blocks(EQUATIONS), math_blocks(spaced, "```math", "```")):
            with self.subTest(equations=equations):
                validate_markdown(simulated_case_with_math(), SIMULATED, pr_body=causal_preview(equations=equations))

    def test_preview_rejects_wrong_arrow_direction(self):
        wrong_dag = MERMAID.replace("X --> Y", "Y --> X")
        with self.assertRaisesRegex(ValidationError, r"DAG"):
            validate_markdown(simulated_case_with_math(), SIMULATED, pr_body=causal_preview(dag=wrong_dag))

    def test_preview_rejects_mismatched_incomplete_reordered_or_plain_equations(self):
        for equations in (
            math_blocks((EQUATIONS[0], "Y = M + 2 X + E_Y")),
            math_blocks(EQUATIONS[:1]),
            math_blocks(reversed(EQUATIONS)),
            "\n\n".join(EQUATIONS),
        ):
            with self.subTest(equations=equations), self.assertRaisesRegex(ValidationError, r"Structural equations"):
                validate_markdown(simulated_case_with_math(), SIMULATED, pr_body=causal_preview(equations=equations))

    def test_preview_rejects_simulated_case_without_display_math(self):
        with self.assertRaisesRegex(ValidationError, r"Structural equations"):
            validate_markdown(proposal(), SIMULATED, pr_body=causal_preview())

    def test_preview_rejects_missing_or_hidden_section(self):
        preview = causal_preview()
        hidden = causal_preview(dag="flowchart LR\nX")
        for body in ("", "## Summary\nA new causal design.", f"<!--\n{hidden}-->", f"~~~~markdown\n{preview}~~~~"):
            with self.subTest(body=body), self.assertRaisesRegex(ValidationError, r"Causal design preview"):
                validate_markdown(simulated_case_with_math(), SIMULATED, pr_body=body)

    def test_preview_allows_omitted_or_hidden_diagram_but_rejects_invalid_mermaid(self):
        preview = causal_preview()
        diagram = f"```mermaid\n{MERMAID}\n```"
        for replacement in (
            "",
            "<!--\n```mermaid\nflowchart LR\nX\n```\n-->",
            diagram.replace("```mermaid", "```text"),
        ):
            with self.subTest(diagram=replacement):
                validate_markdown(simulated_case_with_math(), SIMULATED, pr_body=preview.replace(diagram, replacement))
        with self.assertRaisesRegex(ValidationError, "DAG"):
            validate_markdown(simulated_case_with_math(), SIMULATED,
                              pr_body=preview.replace("flowchart LR", "sequenceDiagram"))

    def test_preview_rejects_hidden_equations(self):
        equations = math_blocks(EQUATIONS)
        with self.assertRaisesRegex(ValidationError, r"Structural equations"):
            validate_markdown(
                simulated_case_with_math(), SIMULATED, pr_body=causal_preview(equations=f"<!--\n{equations}\n-->")
            )

    def test_real_data_case_does_not_require_a_preview(self):
        validate_markdown(proposal(REAL), REAL, pr_body="## Summary\nA new real-data problem.")


class PreviewNotationTests(unittest.TestCase):
    def setUp(self):
        self.legacy_case = simulated_case_with_math(LEGACY_EQUATIONS, LEGACY_EDGES)

    def test_positioned_diagram_and_explicit_notation_match_the_legacy_case(self):
        validate_markdown(self.legacy_case, SIMULATED)
        self.assertEqual(parse_preview_dag(BLOCK_DAG), {("X", "Y"), ("A", "Y")})
        preview = causal_preview(BLOCK_DAG, math_blocks(NORMALIZED_EQUATIONS), NOTATION)
        validate_markdown(self.legacy_case, SIMULATED, pr_body=preview)

    def test_shared_raw_notation_remains_the_default_with_no_aliases(self):
        case = simulated_case_with_math(NORMALIZED_EQUATIONS, "X -> Y, A -> Y")
        preview = causal_preview(BLOCK_DAG, math_blocks(NORMALIZED_EQUATIONS))
        validate_markdown(case, SIMULATED, pr_body=preview)
        with self.assertRaisesRegex(ValidationError, r"DAG"):
            validate_markdown(self.legacy_case, SIMULATED, pr_body=preview)

    def test_notation_does_not_authorize_new_edges_or_changed_coefficients(self):
        new_edge = BLOCK_DAG + "\n  X --> A"
        changed_coefficient = (
            NORMALIZED_EQUATIONS[0], r"\mu_1(x) = d + 2\beta x + g(x).", NORMALIZED_EQUATIONS[2],
        )
        for dag, equations, error in (
            (new_edge, NORMALIZED_EQUATIONS, r"DAG"),
            (BLOCK_DAG, changed_coefficient, r"Structural equations"),
        ):
            with self.subTest(error=error), self.assertRaisesRegex(ValidationError, error):
                preview = causal_preview(dag, math_blocks(equations), NOTATION)
                validate_markdown(self.legacy_case, SIMULATED, pr_body=preview)

    def test_notation_requires_one_to_one_aliases(self):
        for extra_alias in ("A -> X", "U -> Z"):
            with self.subTest(alias=extra_alias), self.assertRaisesRegex(ValidationError, r"(?i)notation|alias"):
                preview = causal_preview(BLOCK_DAG, math_blocks(NORMALIZED_EQUATIONS), f"{NOTATION}, {extra_alias}")
                validate_markdown(self.legacy_case, SIMULATED, pr_body=preview)

    def test_notation_preserves_sources_other_than_single_target_root_disturbances(self):
        preview = causal_preview(BLOCK_DAG, math_blocks(NORMALIZED_EQUATIONS), NOTATION)
        for added_edge in ("A -> E", "E -> A"):
            with self.subTest(edge=added_edge), self.assertRaisesRegex(ValidationError, r"(?i)DAG|disturbance|noise"):
                legacy_case = simulated_case_with_math(LEGACY_EQUATIONS, f"{LEGACY_EDGES}, {added_edge}")
                validate_markdown(legacy_case, SIMULATED, pr_body=preview)

    def test_positioned_diagram_rejects_malformed_grid_and_undeclared_nodes(self):
        for diagram in (
            BLOCK_DAG.replace("  columns 3\n", ""),
            BLOCK_DAG.replace("  columns 3", "  columns 2"),
            BLOCK_DAG.replace("  columns 3", "  columns three"),
            BLOCK_DAG.replace("  space:3", "  no such grid item"),
            BLOCK_DAG.replace("  X --> Y", "  Z --> Y"),
        ):
            with self.subTest(diagram=diagram), self.assertRaises(ValidationError):
                parse_preview_dag(diagram)

    def test_preview_diagram_rejects_disturbance_symbols_and_noise_labels(self):
        for diagram in (
            MERMAID + '\n  epsilon["epsilon (variable)"]',
            MERMAID + '\n  epsilon_Y["epsilon_Y (variable)"]',
            MERMAID + '\n  E["E (noise)"]',
            BLOCK_DAG.replace('X("X (covariate)")', 'X("X (noise)")'),
        ):
            with self.subTest(diagram=diagram), self.assertRaises(ValidationError):
                parse_preview_dag(diagram)


class PaperDAGStyleTests(unittest.TestCase):
    @staticmethod
    def published_graph(path):
        return re.search(r"```mermaid\n(.*?)\n```", path.read_text(), re.S)[1]

    def setUp(self):
        self.example = self.published_graph(SITE / "data-submissions/simulated-dgp/EXAMPLE.md")
        self.template = self.published_graph(SITE.parent / ".github/PULL_REQUEST_TEMPLATE/simulated-dgp.md")

    def test_published_diagrams_preserve_their_causal_edges(self):
        self.assertEqual(parse_preview_dag(self.example), {("A", "M"), ("M", "Y"), ("A", "Y")})
        self.assertEqual(parse_preview_dag(self.template), {("X", "A"), ("X", "Y"), ("A", "Y")})

    def test_styled_causal_preview_still_requires_matching_edges(self):
        case = simulated_case_with_math(edges="X -> A, X -> Y, A -> Y").replace(
            b"## Research question\n", b"## Research question\n- **Primary domain.** ate\n")
        validate_markdown(case, SIMULATED, pr_body=causal_preview(self.template))
        for graph in (self.template.replace("  X --> A\n", ""), self.template + "\n  A --> X"):
            with self.subTest(graph=graph), self.assertRaisesRegex(ValidationError, "DAG must match"):
                validate_markdown(case, SIMULATED, pr_body=causal_preview(graph))

    def test_short_circular_labels_work_in_grids_and_flowcharts(self):
        header = self.template.split("block-beta", 1)[0]
        style = self.template.split("  classDef", 1)[1]
        for direction in ("LR", "RL", "TB", "BT", "TD"):
            graph = header + f'flowchart {direction}\nX_1(("X_1")) --> A((A))\nA --> Y(("Y"))\nclassDef' + style
            with self.subTest(direction=direction):
                self.assertEqual(parse_preview_dag(graph), {("X_1", "A"), ("A", "Y")})
        self.assertEqual(parse_preview_dag(self.template.replace('X(("X"))', 'X((X))')),
                         parse_preview_dag(self.template))

    def test_circle_labels_do_not_rename_or_hide_variables(self):
        for graph in (
            self.template.replace('X(("X"))', 'X(("Z"))'),
            self.template.replace('X(("X"))', 'X(("X (noise)"))'),
            self.template.replace('X(("X"))', 'epsilon(("epsilon"))'),
            'flowchart LR\nX(("Z")) --> Y(("Y"))',
        ):
            with self.subTest(graph=graph), self.assertRaises(ValidationError):
                parse_preview_dag(graph)

    def test_theme_and_style_values_do_not_gate_the_preview(self):
        variants = (
            self.template.replace("theme: base", "theme: forest"),
            self.template.replace("'#ffffff'", "'#FFFFFF'"),
            self.template.replace("'#000000'", "'navy'"),
            self.template.replace("'24px'", "'36px'"),
            self.template.replace("'Times New Roman, Times, serif'", "'Arial, sans-serif'"),
            self.template.replace('curve: linear', 'curve: basis'),
            self.template.replace('padding: 16', 'padding: 120'),
            self.template.replace('stroke-width:2px', 'stroke-width:2.0px'),
            self.template.replace('fill: none !important;', 'fill:none !important;'),
            self.template.replace('scale(0.8)', 'scale(0.7)'),
            self.template + '\nstyle X fill:lightblue,stroke:navy,stroke-width:3px',
            self.template + '\nclassDef latent fill:white,stroke:black\nclass X latent',
            self.template + '\nlinkStyle default stroke:navy,stroke-width:2px',
            'block-beta' + self.template.split('block-beta', 1)[1].split('  classDef')[0],
        )
        case = simulated_case_with_math(edges="X -> A, X -> Y, A -> Y")
        for graph in variants:
            with self.subTest(graph=graph):
                validate_markdown(case, SIMULATED, pr_body=causal_preview(graph))

    def test_equivalent_spacing_comments_and_semicolons_are_accepted(self):
        variants = (
            '\n'.join('  ' + line if line.startswith('  ') else line for line in self.template.splitlines()),
            self.template.replace('theme: base', 'theme: base # theme choice'),
            self.template.replace('  X --> A', '  X --> A;'),
            self.template.replace(' --> ', '-->'),
            self.template.replace('block-beta', '%% diagram\nblock-beta'),
            self.template.replace('  X --> A', '  X --> A %% treatment assignment'),
            self.template.replace('X(("X"))', 'X(( X ))'),
            self.template.replace('X(("X"))', 'X(("X")):::latent') + '\nclassDef latent fill:white',
            self.template.replace('block-beta', 'block-beta;'),
        )
        for graph in variants:
            with self.subTest(graph=graph):
                self.assertEqual(parse_preview_dag(graph), {("X", "A"), ("X", "Y"), ("A", "Y")})
        graph = '%%{init: {"theme": "neutral"}}%%\nflowchart LR; X(("X")) --> A((A)); A --> Y((Y)); X --> Y;'
        self.assertEqual(parse_preview_dag(graph), {("X", "A"), ("A", "Y"), ("X", "Y")})

    def test_styles_do_not_bypass_edge_comparison(self):
        case = simulated_case_with_math(edges="X -> A, X -> Y, A -> Y")
        for graph in (
            self.template + '\nstyle X fill:red; Y --> X',
            self.template + '\nclassDef highlight fill:red; A --> X',
            self.template.replace('  X --> A', '  style X fill:red'),
        ):
            with self.subTest(graph=graph), self.assertRaisesRegex(ValidationError, "DAG must match"):
                validate_markdown(case, SIMULATED, pr_body=causal_preview(graph))

    def test_unsupported_graph_syntax_and_incomplete_grid_still_fail(self):
        for graph in (
            self.template.replace('\n---\nblock-beta', '\nblock-beta'),
            self.template.replace('  space:5', '  space:4'),
            self.template.replace('  space:5', '  space:6'),
            self.template.replace('  X --> A', '  Q --> A'),
            self.template + '\nA --> X --> Y',
            self.template + '\nX -.-> Y',
        ):
            with self.subTest(graph=graph), self.assertRaises(ValidationError):
                parse_preview_dag(graph)


class PRPathTests(unittest.TestCase):
    def test_unrelated_pr_can_update_docs_and_website(self):
        guides = ("README.md", "TEMPLATE.md", "EXAMPLE.md")
        paths = [
            "index.html",
            ".github/workflows/data-contributions.yml",
            *(f"data-submissions/{SIMULATED}/{guide}" for guide in guides),
        ]
        changes = [{"filename": path, "status": "added"} for path in paths]
        self.assertFalse(check_changes(changes, lambda _: self.fail("Read unrelated file")))

    def test_single_proposal_can_be_added_or_updated(self):
        for status in ("added", "modified"):
            self.assertTrue(check_changes([{"filename": PATH, "status": status}], lambda _: proposal()))

    def test_simulated_proposal_beside_guides_requires_submissions_folder(self):
        path = "data-submissions/simulated-dgp/cate-rolling-yang-2014-gaussian-bump-v1.md"
        with self.assertRaisesRegex(ValidationError, "Use data-submissions/<track>/submissions/"):
            check_changes([{"filename": path, "status": "added"}], lambda _: self.fail("Read misplaced file"))

    def test_research_repo_proposal_requires_website_prefix(self):
        change = [{"filename": PATH, "status": "added"}]
        self.assertFalse(
            check_changes(change, lambda _: self.fail("Read outside website/"), path_prefix="website/")
        )

    def test_research_repo_rejects_misplaced_proposal_and_mixed_changes(self):
        proposal_file = {"filename": "website/" + PATH, "status": "added"}
        misplaced = {
            "filename": "website/data-submissions/simulated-dgp/cate-rolling-yang-2014-gaussian-bump-v1.md",
            "status": "added",
        }
        unrelated = {"filename": "README.md", "status": "modified"}
        for files, message in (
            ([misplaced], "Use website/data-submissions/<track>/submissions/"),
            ([proposal_file, unrelated], "exactly one proposal Markdown file"),
        ):
            with self.subTest(files=files), self.assertRaisesRegex(ValidationError, message):
                check_changes(files, lambda _: self.fail("Read disallowed file"), path_prefix="website/")

    def test_reject_mixed_prs_bad_paths_deletions_and_renames(self):
        candidates = [
            [{"filename": PATH, "status": "added"}, {"filename": "scripts/other.py", "status": "modified"}],
            [{"filename": PATH, "status": "removed"}],
            [{"filename": "example.md", "previous_filename": PATH, "status": "renamed"}],
            [{"filename": PATH.replace("teaching-case", "nested/teaching-case"), "status": "added"}],
            [{"filename": PATH.replace("teaching-case", "../teaching-case"), "status": "added"}],
            [{"filename": PATH.replace("simulated-dgp", "another-track"), "status": "added"}],
            [{"filename": PATH.replace(".md", ".zip"), "status": "added"}],
            [{"filename": PATH.upper(), "status": "added"}],
        ]
        for changes in candidates:
            with self.subTest(changes=changes), self.assertRaises(ValidationError):
                check_changes(changes, lambda _: self.fail("Read disallowed file"))


class GitHubAdapterTests(unittest.TestCase):
    def setUp(self):
        self.set_case(BASE_REPO, PATH)

    def set_case(self, repository, path, raw=None):
        if raw is None:
            raw = proposal()
        self.event = {
            "repository": {"full_name": repository}, "number": 10,
            "pull_request": {"head": {"sha": "a" * 40, "repo": {"full_name": "contributor/fork"}}},
        }
        self.head = "a" * 40
        self.blob = "e" * 40
        self.filename = {"filename": path, "status": "added", "sha": self.blob}
        self.endpoints = {
            f"repos/{repository}/pulls/10": {
                "head": {"sha": self.head}, "changed_files": 1,
            },
            f"repos/{repository}/pulls/10/files?per_page=100&page=1": [self.filename],
            f"repos/{repository}/git/commits/{self.head}": {"tree": {"sha": "0" * 40}},
            f"repos/{repository}/git/blobs/{self.blob}": {
                "sha": self.blob, "encoding": "base64", "content": base64.b64encode(raw).decode(),
            },
        }
        parts = path.split("/")
        for index, name in enumerate(parts):
            file = index == len(parts) - 1
            suffix = str(index) * 40
            self.endpoints[f"repos/{repository}/git/trees/{suffix}"] = {"tree": [{
                "path": name, "type": "blob" if file else "tree", "mode": "100644" if file else "040000",
                "sha": self.blob if file else str(index + 1) * 40, "size": len(raw),
            }]}

    def test_fork_proposal_from_immutable_git_blob(self):
        self.assertTrue(check_pull_request(self.event, self.endpoints.__getitem__))

    def test_research_repo_proposal_from_immutable_git_blob(self):
        self.set_case(RESEARCH_REPO, "website/" + PATH)
        self.assertTrue(check_pull_request(self.event, self.endpoints.__getitem__, path_prefix="website/"))

    def test_simulated_preview_uses_current_pr_body_instead_of_the_event_snapshot(self):
        self.set_case(RESEARCH_REPO, "website/" + PATH, simulated_case_with_math())
        self.event["action"] = "edited"
        live_pr = self.endpoints[f"repos/{RESEARCH_REPO}/pulls/10"]
        self.event["pull_request"]["body"] = "Older body with no preview."
        live_pr["body"] = causal_preview()
        self.assertTrue(check_pull_request(
            self.event, self.endpoints.__getitem__, path_prefix="website/", require_preview=True,
        ))

        self.event["pull_request"]["body"] = causal_preview()
        live_pr.pop("body")
        with self.assertRaisesRegex(ValidationError, r"Causal design preview"):
            check_pull_request(self.event, self.endpoints.__getitem__, path_prefix="website/", require_preview=True)

    def test_real_data_pr_passes_without_preview_when_preview_enforcement_is_enabled(self):
        path = "website/" + PATH.replace(SIMULATED, REAL)
        self.set_case(RESEARCH_REPO, path, proposal(REAL))
        self.assertTrue(check_pull_request(
            self.event, self.endpoints.__getitem__, path_prefix="website/", require_preview=True,
        ))

    def test_pr_precheck_accepts_no_dag_without_domain_and_still_checks_equations(self):
        self.set_case(RESEARCH_REPO, "website/" + PATH, graphless_case())
        live_pr = self.endpoints[f"repos/{RESEARCH_REPO}/pulls/10"]
        live_pr["body"] = equation_preview()
        self.assertTrue(check_pull_request(
            self.event, self.endpoints.__getitem__, path_prefix="website/", require_preview=True,
        ))
        live_pr["body"] = equation_preview(EQUATIONS[:1])
        with self.assertRaisesRegex(ValidationError, "Structural equations"):
            check_pull_request(self.event, self.endpoints.__getitem__, path_prefix="website/", require_preview=True)

    def test_pr_precheck_requires_dag_for_declared_causal_domain(self):
        raw = simulated_case_with_math().replace(
            b"## Research question\n", b"## Research question\n- **Primary domain.** `cate`\n",
        )
        self.set_case(RESEARCH_REPO, "website/" + PATH, raw)
        live_pr = self.endpoints[f"repos/{RESEARCH_REPO}/pulls/10"]
        live_pr["body"] = equation_preview()
        with self.assertRaisesRegex(ValidationError, "DAG"):
            check_pull_request(self.event, self.endpoints.__getitem__, path_prefix="website/", require_preview=True)
        live_pr["body"] = causal_preview()
        self.assertTrue(check_pull_request(
            self.event, self.endpoints.__getitem__, path_prefix="website/", require_preview=True,
        ))

    def test_reject_symlink_or_mismatching_blob_without_reading_payload(self):
        leaf = self.endpoints[f"repos/{BASE_REPO}/git/trees/{'3' * 40}"]["tree"][0]
        for patch in ({"mode": "120000"}, {"sha": "c" * 40}):
            with self.subTest(patch=patch):
                previous = leaf.copy()
                leaf.update(patch)
                with self.assertRaises(ValidationError):
                    read_git_markdown(self.endpoints.__getitem__, BASE_REPO, self.head, self.filename)
                leaf.update(previous)

    def test_reject_incomplete_and_superseded_pr_listing(self):
        endpoint = self.endpoints[f"repos/{BASE_REPO}/pulls/10"]
        for mutation in ({"changed_files": 2}, {"changed_files": 3001}, {"head": {"sha": "0" * 40}}):
            with self.subTest(mutation=mutation):
                previous = endpoint.copy()
                endpoint.update(mutation)
                with self.assertRaises(ValidationError):
                    check_pull_request(self.event, self.endpoints.__getitem__)
                endpoint.update(previous)


if __name__ == "__main__":
    unittest.main()
