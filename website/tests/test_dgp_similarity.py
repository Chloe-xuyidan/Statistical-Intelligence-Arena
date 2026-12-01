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

    def test_long_multi_proposal_report_keeps_all_candidate_links(self):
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
        def render(candidate, corpus, repository, head, base, include_details=True):
            return similarity.MARKER + '\nall-candidate-links\n' + ('<details>' + 'x'*56000 + '</details>' if include_details else 'Original links above')
        with tempfile.TemporaryDirectory() as tmp, patch.object(similarity, 'baseline', return_value=[]), \
                patch.object(similarity, 'read_git_markdown', return_value=proposal().encode()), \
                patch.object(similarity, 'report', side_effect=render), patch.object(similarity, 'publish') as publish:
            summary = Path(tmp) / 'summary'
            similarity.run_pr(api, 'example/repo', 1, summary, head)
            self.assertIn('all-candidate-links', publish.call_args.args[-1])
            self.assertNotIn('<details>', publish.call_args.args[-1])
            self.assertIn('<details>', summary.read_text())

    def test_candidate_tables_above_comment_limit_fail_without_truncating(self):
        api, calls = self.fake()
        with self.assertRaises(ValidationError):
            similarity.publish(api, 'example/repo', 1, 'a'*40, similarity.MARKER + 'x'*56000)
        self.assertFalse(any(method != 'GET' for _, method, _ in calls))


if __name__ == '__main__':
    unittest.main()
