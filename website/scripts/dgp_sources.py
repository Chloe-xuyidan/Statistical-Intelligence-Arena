"""Offline source identity clues; citation identity is not generator identity."""
import re
from urllib.parse import unquote, urlsplit, urlunsplit
from build_proposal_catalog import source_links


def source_key(url):
    p = urlsplit(url)
    host = (p.hostname or '').lower()
    path = unquote(p.path)
    if host in ('doi.org', 'dx.doi.org'):
        return 'doi:' + path.lstrip('/').casefold().rstrip('.,;')
    if host in ('arxiv.org', 'www.arxiv.org', 'export.arxiv.org'):
        m = re.fullmatch(r'/(?:abs|pdf)/(.+?)(?:\.pdf)?/?', path)
        if m:
            return 'arxiv:' + re.sub(r'v\d+$', '', m[1]).casefold()
    # Only cosmetic URL normalization; preserve meaningful query and path case.
    return 'url:' + urlunsplit((p.scheme.lower(), p.netloc.lower(), p.path, p.query, ''))


def analyze_sources(proposal):
    raw = proposal.fields.get('Motivation and references', '')
    refs = proposal.fields.get('_references', {})
    links = source_links(raw, refs)
    if not links:
        links = [(label, url) for label, url in source_links(proposal.fields.get('Public materials', ''), refs)
                 if (urlsplit(url).hostname or '').lower() in ('doi.org', 'dx.doi.org', 'arxiv.org', 'pmc.ncbi.nlm.nih.gov')]
    ids = {source_key(url) for _, url in links}
    ids.update('arxiv:' + re.sub(r'v\d+$', '', value).casefold() for value in re.findall(r'\barxiv\s*:\s*(\d{4}\.\d{4,5}(?:v\d+)?|[a-z-]+(?:\.[A-Z]{2})?/\d{7}(?:v\d+)?)\b', raw, re.I))
    return dict(ids=ids)


def compare_sources(a, b):
    identifiers = sorted(analyze_sources(a)['ids'] & analyze_sources(b)['ids'])
    return dict(identifiers=identifiers, candidate=bool(identifiers))
