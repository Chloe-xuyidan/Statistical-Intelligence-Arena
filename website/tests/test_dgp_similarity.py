"""Rule comparisons and comment lifecycle; all GitHub operations are mocked."""
import base64
from contextlib import redirect_stdout
from email.message import Message
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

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

    def test_pr_reads_local_baseline_and_reuses_head_objects(self):
        matching = proposal().replace(
            '- **Population and sampling.** Independent units.',
            '- **Motivation and references.** [Paper](https://doi.org/10.1000/example)',
        )
        repo = 'example/repo'
        root = f'repos/{repo}'
        head, blob = 'a'*40, 'b'*40
        tree_shas = [str(i)*40 for i in range(1, 6)]
        files = [
            {'filename': f'{similarity.DIRECTORY}/{name}', 'sha': blob, 'status': 'added'}
            for name in ('first.md', 'second.md')
        ]
        pr = {'state': 'open', 'base': {'ref': 'main'}, 'head': {'sha': head}}
        endpoints = {
            f'{root}/pulls/1': pr,
            f'{root}/pulls/1/files?per_page=100&page=1': files,
            f'{root}/git/commits/{head}': {'tree': {'sha': tree_shas[0]}},
            f'{root}/git/blobs/{blob}': {
                'sha': blob, 'encoding': 'base64',
                'content': base64.b64encode(matching.encode()).decode(),
            },
            f'{root}/git/trees/{tree_shas[-1]}': {
                'tree': [{'path': Path(f['filename']).name, 'type': 'blob', 'mode': '100644',
                          'sha': blob, 'size': len(matching.encode())} for f in files],
            },
            f'{root}/issues/1/comments?per_page=100&page=1': [],
            f'{root}/issues/1/comments': {},
        }
        for part, tree, child in zip(similarity.DIRECTORY.split('/'), tree_shas, tree_shas[1:]):
            endpoints[f'{root}/git/trees/{tree}'] = {
                'tree': [{'path': part, 'type': 'tree', 'mode': '040000', 'sha': child}],
            }
        calls = []
        def api(path, method='GET', body=None):
            calls.append((path, method, body))
            return endpoints[path]

        with tempfile.TemporaryDirectory() as tmp:
            checkout = Path(tmp)
            def git(*args):
                return subprocess.check_output(['git', *args], cwd=checkout, stderr=subprocess.PIPE)

            git('init', '--quiet')
            submissions = checkout / similarity.DIRECTORY
            submissions.mkdir(parents=True)
            baseline_file = submissions / 'same-source.md'
            baseline_file.write_bytes(matching.replace('\n', '\r\n').encode())
            for i in range(160):
                (submissions / f'other-{i}.md').write_text(proposal(), encoding='utf-8')
            git('-c', 'core.autocrlf=false', 'add', '.')
            git('-c', 'user.name=DGP test', '-c', 'user.email=dgp@example.org',
                '-c', 'commit.gpgsign=false', 'commit', '--quiet', '-m', 'Baseline')
            base = git('rev-parse', 'HEAD').decode().strip()
            baseline_file.write_text('# Uncommitted edit', encoding='utf-8')
            (submissions / 'untracked.md').write_text(matching, encoding='utf-8')
            summary = checkout / 'summary'

            for count in (1, 2):
                with self.subTest(proposals_in_pr=count):
                    calls.clear()
                    pr['changed_files'] = count
                    endpoints[f'{root}/pulls/1/files?per_page=100&page=1'] = files[:count]
                    similarity.run_pr(api, repo, 1, summary, head, checkout=checkout)
                    # Two PR reads, one changed-files page, seven Git objects,
                    # one comment page and one write, independent of the 161 baseline files.
                    self.assertEqual(len(calls), 12)
                    self.assertEqual([item[0] for item in calls].count(f'{root}/pulls/1'), 2)
                    self.assertEqual(calls[-1][:2], (f'{root}/issues/1/comments', 'POST'))
                    body = calls[-1][2]['body']
                    self.assertIn(f'/blob/{base}/{similarity.DIRECTORY}/same-source.md', body)
                    self.assertIn('161', body)
                    self.assertIn('process\r\n', body)
                    self.assertNotIn('untracked.md', body)

    def test_rate_limited_run_stops_without_attempting_to_publish(self):
        pr = {'state': 'open', 'base': {'ref': 'main'}, 'head': {'sha': 'a'*40}, 'changed_files': 1}
        for code, headers, message in (
            (403, {'X-RateLimit-Remaining': '0', 'X-RateLimit-Reset': '1890000000'}, 'API rate limit exceeded'),
            (403, {'Retry-After': '60'}, 'Secondary limit'),
            (403, {}, 'You have exceeded a secondary rate limit.'),
            (429, {}, 'Too many requests'),
        ):
            with self.subTest(code=code, headers=headers, message=message):
                error_headers = Message()
                for key, value in headers.items():
                    error_headers[key] = value
                pr_response = io.BytesIO(json.dumps(pr).encode())
                pr_response.headers = Message()
                error = HTTPError('https://api.github.com/', code, message, error_headers,
                                  io.BytesIO(json.dumps({'message': message}).encode()))
                api = similarity.API('test-token')
                with tempfile.TemporaryDirectory() as tmp, patch.object(
                    api.opener, 'open', side_effect=[pr_response, error],
                ) as send:
                    summary = Path(tmp) / 'summary'
                    with self.assertRaisesRegex(ValidationError, 'rate limit'):
                        similarity.run_pr(api, 'example/repo', 1, summary, 'a'*40)
                    self.assertEqual(send.call_count, 2)
                    self.assertIn('Check failed', summary.read_text())
                    output = io.StringIO()
                    with redirect_stdout(output):
                        api.log_usage()
                    self.assertIn('2 GitHub API requests', output.getvalue())
                    for key, value in headers.items():
                        self.assertIn(f'{key.lower()}={value}', output.getvalue())

    def test_pr_flow_uses_immutable_blobs_and_reports_errors(self):
        head, base = 'a'*40, 'b'*40
        filename = similarity.DIRECTORY + '/new.md'
        pr = {'state':'open', 'base':{'ref':'main'}, 'head':{'sha':head}, 'changed_files':1}
        def api(path, *args):
            if path.endswith('/pulls/1'):
                return pr
            if '/files?' in path:
                return [{'filename':filename,'sha':'c'*40,'status':'added'}]
            raise AssertionError(path)
        with tempfile.TemporaryDirectory() as tmp, patch.object(similarity, 'baseline', return_value=(base, [])) as baseline, \
                patch.object(similarity, 'read_git_markdown', return_value=proposal().encode()) as read, \
                patch.object(similarity, 'publish') as publish:
            summary = Path(tmp) / 'summary'
            similarity.run_pr(api,'example/repo',1,summary,head)
            baseline.assert_called_with(similarity.CHECKOUT)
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
            if '/files?' in path:
                return [{'filename':filename,'sha':'c'*40,'status':'added'}]
            raise AssertionError(path)
        def render(candidate, corpus, repository, head, base, include_details=True):
            return similarity.MARKER + '\nall-candidate-links\n' + ('<details>' + 'x'*56000 + '</details>' if include_details else 'Original links above')
        with tempfile.TemporaryDirectory() as tmp, patch.object(similarity, 'baseline', return_value=(base, [])), \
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
