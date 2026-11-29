"""Rule comparisons and comment lifecycle; all GitHub operations are mocked."""
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import check_dgp_similarity as similarity
from check_data_contribution import ValidationError


def proposal(c='1', n='100', power='2', extra=''):
    return r'''# A trial
## Study design and data source
- **Population and sampling.** Independent units.
## DAG and identification
- **Variables and causal structure.** X baseline, A treatment, Y outcome.
- **Assumptions.** Randomization.
## Variables and data-generating process
- **Variables and observed input.** X, A, Y.
- **Draw order and scenarios.** X then A then Y.
### Structural equations
- **Structural parents.** `X -> Y, A -> Y`
```math
X \sim N(0,1), A \sim Bernoulli(0.5), Y = A c X^POWER + epsilon
```
| Symbol | Meaning | Definition or setting |
| --- | --- | --- |
| $c$ | Effect scale | $c=COEF$ |
| $n$ | Sample size | $n=SIZE$ |
## Data-generating process and estimand
- **Estimand.** CATE.
'''.replace('COEF', c).replace('SIZE', n).replace('POWER', power) + extra


class RuleTests(unittest.TestCase):
    def read(self, text, name='candidate.md'):
        return similarity.extract(text, name)

    def test_copy_and_formatting_match(self):
        a = self.read(proposal())
        b = self.read(proposal().replace('X^2', r'X^{2}').replace('# A trial', '# Another title'), 'other.md')
        self.assertFalse(a.warnings)
        self.assertTrue(similarity.compare(a, b)['category'].startswith('Suspected duplicate'))

    def test_scale_and_sample_size_are_variants(self):
        a, b = self.read(proposal()), self.read(proposal(c='2', n='500'))
        result = similarity.compare(a, b)
        self.assertTrue(result['category'].startswith('Possible variant'), result)
        self.assertEqual(result['parameters']['c'], ('1', '2'))

    def test_exponents_zero_and_distribution_changes_not_variants(self):
        for other in (proposal(power='3'), proposal(c='0'), proposal().replace('N(0,1)', 'Uniform(0,1)'),
                      proposal().replace('Bernoulli(0.5)', 'Bernoulli(expit(X))')):
            with self.subTest(other=other):
                self.assertTrue(similarity.compare(self.read(proposal()), self.read(other))['category'].startswith('Partial'))

    def test_unsupported_coefficients_are_not_masked(self):
        a = proposal().replace('A c X', 'A 2 X')
        b = a.replace('A 2 X', 'A 3 X')
        self.assertTrue(similarity.compare(self.read(a), self.read(b))['category'].startswith('Partial'))

    def test_scale_in_exponent_is_not_a_parameter_only_variant(self):
        a = proposal().replace('X^2', 'X^c')
        b = a.replace('c=1', 'c=2')
        self.assertTrue(similarity.compare(self.read(a), self.read(b))['category'].startswith('Partial'))

    def test_missing_sections_and_unclosed_math_report_incomplete(self):
        for text in ('# Incomplete\n```math\nx=1', proposal().replace('- **Assumptions.** Randomization.', '')):
            a = self.read(text)
            self.assertTrue(a.warnings)
            self.assertTrue(similarity.compare(a, a)['category'].startswith('Partial'))

    def test_templates_and_sources_do_not_control_match(self):
        text = proposal(extra='\n## Materials and access\nDifferent paper and benchmark boilerplate.')
        self.assertTrue(similarity.compare(self.read(proposal()), self.read(text))['category'].startswith('Suspected'))

    def test_report_excludes_self_and_labels_reference_candidates(self):
        a = self.read(proposal())
        b = self.read(proposal(power='3'), 'other.md')
        report = similarity.report(a, [a, b])
        self.assertIn('Compared proposals: 1', report)
        self.assertIn('No strong match detected', report)
        self.assertIn('manual comparison needed', report)
        self.assertIn('Structural definition differences', report)

    def test_markup_is_escaped_and_code_not_executed(self):
        text = proposal(extra='\n```python\nraise RuntimeError("do not execute")\n```')
        self.assertFalse(self.read(text).warnings)
        self.assertNotIn('<script>', similarity.safe('<script>@all`'))
        self.assertNotIn('@all', similarity.safe('<script>@all`'))

    def test_real_corpus_parses_and_related_examples_are_not_identical(self):
        root = Path(__file__).resolve().parents[1] / 'data-submissions/simulated-dgp/submissions'
        records = [similarity.extract(p.read_text(), str(p)) for p in root.glob('*.md')]
        self.assertGreater(len(records), 1)
        for record in records:
            self.assertFalse(record.warnings, (record.path, record.warnings))
        a = next(p for p in records if p.path.endswith('cate-qian-murphy-2011-linear-effect-v1.md'))
        b = next(p for p in records if p.path.endswith('cate-wang-fu-zeng-2018-linear-efficacy-v1.md'))
        self.assertTrue(similarity.compare(a, b)['category'].startswith('Partial'))


class CommentTests(unittest.TestCase):
    def fake(self, comments=(), head='a'*40, fail_write=False):
        calls = []
        def api(path, method='GET', body=None):
            calls.append((path, method, body))
            if method != 'GET':
                if fail_write:
                    raise OSError('permission denied')
                return {}
            if '/comments?' in path:
                return list(comments)
            return {'state': 'open', 'head': {'sha': head}}
        return api, calls

    def test_create_then_update_only_own_marked_comment(self):
        api, calls = self.fake()
        similarity.publish(api, 'example/repo', 1, 'a'*40, similarity.MARKER + '\nReport')
        self.assertEqual(calls[-1][1], 'POST')
        comments = [{'id': 3, 'user': {'login': 'contributor', 'type': 'User'}, 'body': similarity.MARKER},
                    {'id': 4, 'user': {'login': 'github-actions[bot]', 'type': 'Bot'}, 'body': similarity.MARKER}]
        api, calls = self.fake(comments)
        similarity.publish(api, 'example/repo', 1, 'a'*40, 'Updated')
        self.assertEqual(calls[-1][:2], ('repos/example/repo/issues/comments/4', 'PATCH'))

    def test_obsolete_result_and_denied_write_fail(self):
        api, calls = self.fake(head='b'*40)
        with self.assertRaises(ValidationError):
            similarity.publish(api, 'example/repo', 1, 'a'*40, 'obsolete')
        self.assertFalse(any(method != 'GET' for _, method, _ in calls))
        api, _ = self.fake(fail_write=True)
        with self.assertRaises(OSError):
            similarity.publish(api, 'example/repo', 1, 'a'*40, 'report')

    def test_pr_flow_uses_immutable_blobs_and_reports_errors(self):
        head, base = 'a'*40, 'b'*40
        filename = similarity.DIRECTORY + '/new.md'
        pr = {'state':'open', 'base':{'ref':'main'}, 'head':{'sha':head}, 'changed_files':1}
        def api(path, *args):
            if path.endswith('/pulls/1'):
                return pr
            if path.endswith('/commits/main'):
                return {'sha':base}
            if '/files?' in path:
                return [{'filename':filename,'sha':'c'*40,'status':'added'}]
            raise AssertionError(path)
        with tempfile.TemporaryDirectory() as tmp, patch.object(similarity, 'baseline', return_value=[]) as baseline, \
                patch.object(similarity, 'read_git_markdown', return_value=proposal().encode()) as read, \
                patch.object(similarity, 'publish') as publish:
            summary = Path(tmp) / 'summary'
            similarity.run_pr(api,'example/repo',1,summary,head)
            baseline.assert_called_with(api,'example/repo',base)
            self.assertEqual(read.call_args.args[2], head)
            self.assertIn(head, summary.read_text())
            read.side_effect = OSError('read failed')
            with self.assertRaises(OSError):
                similarity.run_pr(api,'example/repo',1,summary,head)
            self.assertIn('Check failed', publish.call_args.args[-1])


if __name__ == '__main__':
    unittest.main()
