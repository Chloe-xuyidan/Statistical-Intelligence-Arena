"""Source identity and source-independent report coverage."""
import sys
from pathlib import Path
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from dgp_sources import source_key, compare_sources
from check_dgp_similarity import extract, report, publish, MARKER


class SourceTests(unittest.TestCase):
    def source(self, text, name='a.md'):
        return extract('## Study design and data source\n- **Motivation and references.** ' + text, name)

    def test_doi_and_arxiv_aliases(self):
        self.assertEqual(source_key('https://dx.doi.org/10.1234/ABC'), source_key('https://doi.org/10.1234/abc'))
        self.assertEqual(source_key('https://arxiv.org/pdf/2401.12345v2.pdf'), source_key('https://arxiv.org/abs/2401.12345v1'))
        self.assertNotEqual(source_key('https://example.org/data?id=1'), source_key('https://example.org/data?id=2'))

    def test_titles_and_missing_positions(self):
        a = self.source('*A study of individualized treatment rules*.')
        b = self.source('*A Study of Individualized Treatment Rules!*', 'b.md')
        result = compare_sources(a, b)
        self.assertTrue(result['candidate'])
        self.assertFalse(result['locations'])
        self.assertFalse(compare_sources(self.source('[Article](https://a.org)'), self.source('[Article](https://b.org)'))['candidate'])

    def test_locations_only_used_for_shared_source(self):
        a = self.source('DOI:10.1234/abc; Example (2).')
        b = self.source('[DOI](https://doi.org/10.1234/ABC), example 2.')
        self.assertEqual(compare_sources(a, b)['locations'], ['example 2'])
        self.assertFalse(compare_sources(a, self.source('DOI:10.1234/def; Example 2.'))['locations'])

    def test_plain_arxiv_and_prose_not_location(self):
        a = self.source('arXiv:2401.12345v2. See section on estimation and scenario settings.')
        b = self.source('[Paper](https://arxiv.org/abs/2401.12345v1). See section on estimation and scenario settings.')
        result = compare_sources(a, b)
        self.assertTrue(result['candidate'])
        self.assertFalse(result['locations'])

    def test_reference_links_and_line_numbers(self):
        text = '<!--\nhidden\n-->\n## Study design and data source\n- **Motivation and references.** [Paper][p]\n\n[p]: https://doi.org/10.1234/abc'
        a = extract(text, 'a.md')
        self.assertTrue(compare_sources(a, self.source('10.1234/abc'))['candidate'])
        self.assertEqual(a.lines['Motivation and references'], 5)

    def test_all_source_candidates_listed_and_no_self(self):
        a = self.source('10.1234/abc')
        others = [self.source('10.1234/abc', f'b{i}.md') for i in range(6)]
        text = report(a, [a, *others])
        self.assertIn('Compared proposals: 6', text)
        for other in others:
            self.assertIn(other.path, text)
        self.assertIn('3 of 6', text)

    def test_source_titles_are_not_generator_proof(self):
        a = self.source('*Long explicit paper title here*')
        b = self.source('*Long explicit paper title here*', 'b.md')
        text = report(a, [b])
        self.assertIn('Citation matches do not establish identical DGPs', text)
        self.assertIn('No supported mechanism match', text)


class ReportBudgetTests(unittest.TestCase):
    def test_large_multi_proposal_comment_keeps_all_tables(self):
        calls = []
        def api(path, method='GET', body=None):
            if method != 'GET':
                calls.append(body['body'])
                return {}
            if '/comments?' in path:
                return []
            return {'state': 'open', 'head': {'sha': 'a'*40}}
        body = MARKER + '\nproposal-1 candidate-link-1\n<details>' + 'x'*56000 + '</details>\nproposal-2 candidate-link-2'
        publish(api, 'test/repo', 1, 'a'*40, body)
        self.assertIn('candidate-link-1', calls[0])
        self.assertIn('candidate-link-2', calls[0])
        self.assertNotIn('<details>', calls[0])
