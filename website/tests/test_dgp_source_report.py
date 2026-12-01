"""Source-only reporting with verbatim Markdown and bounded candidate previews."""
from pathlib import Path
import sys
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from check_dgp_similarity import extract, report

SECTION = r'''## Variables and data-generating process

- **Variables and observed input.** $X$, $A$ and $Y$. Keep `X_1` and <sup>2</sup>.
- **Draw order and scenarios.** X, A, then Y.

### Structural equations

```math
\begin{aligned}
X &\sim N(0,1),\\
Y &= 2AX + \epsilon,\quad X<1.
\end{aligned}
```

| Symbol | Meaning | Setting |
| --- | --- | --- |
| $c$ | Scale | $c=2$ |

'''


def proposal(source='10.1234/abc', name='new.md', section=SECTION):
    return extract('# Trial\n\n## Study design and data source\n\n- **Motivation and references.** ' + source + '\n\n' + section + '## Data-generating process and estimand\n\n- **Estimand.** ATE.\n', name)


class ReportTests(unittest.TestCase):
    def test_exact_section_preserved_in_collapsed_markdown(self):
        a, b = proposal(), proposal(name='existing.md')
        self.assertEqual(b.section, SECTION)
        text = report(a, [b], 'example/repo', 'a'*40, 'b'*40)
        self.assertIn('<summary>existing.md', text)
        self.assertIn('</summary>\n\n', text)
        self.assertIn(SECTION, text)
        self.assertNotIn('<pre>', text)
        self.assertNotIn('Coverage and limitations', text)
        self.assertNotIn('Component comparison', text)
        self.assertIn('/blob/' + 'b'*40 + '/existing.md#L7', text)

    def test_formula_copy_without_shared_source_not_selected(self):
        a = proposal('10.1234/abc')
        b = proposal('10.1234/def', 'other.md')
        text = report(a, [b])
        self.assertIn('No same-source candidates found', text)
        self.assertNotIn('<details>', text)

    def test_same_source_different_formula_selected(self):
        a = proposal()
        b = proposal(name='other.md', section=SECTION.replace('2AX', '3AX^2'))
        text = report(a, [b])
        self.assertIn(b.section, text)
        self.assertIn('doi:10.1234/abc', text)

    def test_all_candidates_listed_but_only_three_sections_by_source_then_path(self):
        a = proposal('10.1234/abc; arXiv:2401.12345; https://example.org/source')
        candidates = [proposal('https://example.org/source', 'a-url.md'),
                      proposal('arXiv:2401.12345v2', 'c-arxiv.md'),
                      proposal('10.1234/abc', 'b-doi.md'),
                      proposal('10.1234/abc', 'd-doi.md'),
                      proposal('https://example.org/source', 'z-url.md')]
        text = report(a, [a, *reversed(candidates)])
        self.assertIn('Compared proposals: 5', text)
        self.assertEqual(text.count('<details>'), 3)
        for p in candidates:
            self.assertIn(p.path, text)
        self.assertLess(text.index('<summary>b-doi.md'), text.index('<summary>c-arxiv.md'))
        self.assertLess(text.index('<summary>c-arxiv.md'), text.index('<summary>d-doi.md'))
        self.assertNotIn('<summary>a-url.md', text)
        self.assertIn('3 of 5 candidates', text)

    def test_oversize_section_is_omitted_as_a_whole_with_link(self):
        a = proposal()
        b = proposal(name='large.md', section=SECTION + 'full-section-sentinel' + 'x'*60000 + '\n\n')
        text = report(a, [b], 'example/repo', 'a'*40, 'b'*40)
        self.assertNotIn('full-section-sentinel', text)
        self.assertIn('View original section', text)
        self.assertIn('too long', text)

    def test_missing_source_differs_from_no_candidates(self):
        missing = report(proposal('No source.'), [proposal(name='other.md')])
        self.assertIn('No comparable source identifier', missing)
        self.assertNotIn('No same-source candidates found', missing)
        present = report(proposal(), [proposal('10.1234/def', 'other.md')])
        self.assertIn('No same-source candidates found', present)

    def test_missing_section_keeps_candidate_link(self):
        text = report(proposal(), [proposal(name='missing.md', section='')])
        self.assertIn('missing.md', text)
        self.assertIn('section was not found', text)

    def test_fenced_and_dollar_math_heading_characters_do_not_end_section(self):
        section = ('## Variables and data-generating process\n\n````markdown\n## fake\n```\n````\n'
                   '\n$$\n## not a heading\nX=1\n$$\n\n### Structural equations\n\nY=1\n\n')
        self.assertEqual(proposal(section=section).section, section)

    def test_section_line_endings_and_comments_are_preserved(self):
        section = SECTION.replace('### Structural', '<!-- comment\n## hidden\n-->\n### Structural').replace('\n','\r\n')
        self.assertEqual(proposal(section=section).section, section)

    def test_real_qian_section_is_not_reconstructed(self):
        root = Path(__file__).resolve().parents[1] / 'data-submissions/simulated-dgp/submissions'
        path = root / 'cate-qian-murphy-2011-null-effect-v1.md'
        raw = path.read_bytes().decode('utf-8-sig')
        start = raw.index('## Variables and data-generating process')
        end = raw.index('## Data-generating process and estimand', start)
        existing = extract(raw, str(path))
        self.assertEqual(existing.section, raw[start:end])
        text = report(proposal('10.1214/10-AOS864'), [existing])
        self.assertIn(raw[start:end], text)

    def test_code_is_data_and_no_execution_occurs(self):
        section = SECTION + '```python\nraise RuntimeError("do not run")\n```\n'
        self.assertIn(section, report(proposal(), [proposal(name='other.md', section=section)]))
