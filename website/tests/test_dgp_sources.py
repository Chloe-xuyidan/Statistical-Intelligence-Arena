"""Source identifier matching only; titles and formulas do not select candidates."""
from pathlib import Path
import sys
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from dgp_sources import source_key, analyze_sources, compare_sources
from check_dgp_similarity import extract


class SourceTests(unittest.TestCase):
    def source(self, text, name='a.md', extra=''):
        return extract('## Study design and data source\n- **Motivation and references.** ' + text + '\n' + extra, name)

    def test_doi_arxiv_aliases_and_meaningful_url_query(self):
        self.assertEqual(source_key('https://dx.doi.org/10.1234/ABC'), source_key('https://doi.org/10.1234/abc'))
        self.assertEqual(source_key('https://arxiv.org/pdf/2401.12345v2.pdf'), source_key('https://arxiv.org/abs/2401.12345v1'))
        self.assertNotEqual(source_key('https://example.org/data?id=1'), source_key('https://example.org/data?id=2'))
        self.assertEqual(source_key('https://EXAMPLE.org/Paper?id=1#p2'), source_key('https://example.org/Paper?id=1'))

    def test_titles_and_locations_do_not_select_candidates(self):
        a = self.source('*A study of individualized treatment rules*. Example 2.')
        b = self.source('*A Study of Individualized Treatment Rules!* Example 2.', 'b.md')
        self.assertFalse(compare_sources(a, b)['candidate'])

    def test_multiple_shared_identifiers_deduplicate(self):
        a = self.source('10.1234/abc; [DOI](https://doi.org/10.1234/abc); arXiv:2401.12345v2')
        b = self.source('[DOI](https://dx.doi.org/10.1234/ABC); [PDF](https://arxiv.org/pdf/2401.12345v1.pdf)')
        self.assertEqual(compare_sources(a, b)['identifiers'], ['arxiv:2401.12345', 'doi:10.1234/abc'])

    def test_reference_style_and_public_materials_fallback(self):
        a = self.source('[Paper][p]', extra='\n[p]: https://doi.org/10.1234/abc')
        self.assertTrue(compare_sources(a, self.source('10.1234/abc'))['candidate'])
        b = extract('## Materials and access\n- **Public materials.** [DOI](https://doi.org/10.1234/abc)', 'b.md')
        self.assertTrue(compare_sources(a, b)['candidate'])

    def test_distinct_identifiers_are_not_resolved_by_title(self):
        a = self.source('*Shared long explicit paper title*. 10.1234/abc')
        b = self.source('*Shared long explicit paper title*. arXiv:2401.12345')
        self.assertFalse(compare_sources(a, b)['candidate'])

    def test_source_text_in_code_and_other_fields_is_not_a_reference(self):
        a = self.source('No reference supplied.', extra='```markdown\n- **Motivation and references.** 10.1234/abc\n```\n- **Population and sampling.** See 10.1234/abc.')
        self.assertFalse(analyze_sources(a)['ids'])

    def test_unused_reference_definition_does_not_become_a_source(self):
        a = self.source('[Paper][used]', extra='\n[used]: https://doi.org/10.1234/abc\n[unused]: https://doi.org/10.1234/def')
        self.assertEqual(analyze_sources(a)['ids'], {'doi:10.1234/abc'})
