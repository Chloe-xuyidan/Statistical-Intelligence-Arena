"""Offline source identity clues; citation identity is not generator identity."""
import re
import unicodedata
from urllib.parse import unquote, urlsplit, urlunsplit
from build_proposal_catalog import source_links, plain


def title_key(text):
    return ' '.join(re.findall(r'\w+', unicodedata.normalize('NFKC', plain(text)).casefold()))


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
    titles = set()
    # Treat long explicit link labels and single italic bibliographic phrases as
    # title clues, not as verified publication metadata.
    candidates = [label for label, _ in links] + re.findall(r'(?<!\*)\*([^*\n]+)\*(?!\*)', raw)
    for title in candidates:
        key = title_key(title)
        if len(key.split()) >= 4 and not re.search(r'https?\b|available|click|access|download|full text', key):
            titles.add(key)
    locations = set()
    for kind, number in re.findall(r'\b(example|setting|scenario|section|appendix|equation|eq\.?|figure|table)\b\s*\(?([A-Za-z]?\d+(?:\.\d+)*|(?-i:[A-Z]))\b\)?', raw, re.I):
        kind = 'equation' if kind.lower().startswith('eq') else kind.lower()
        locations.add(kind + ' ' + number.lower())
    versions = sorted(set(re.findall(r'\b\d{4}\.\d{4,5}(v\d+)\b', raw)))
    ids = {source_key(url) for _, url in links}
    ids.update('arxiv:' + re.sub(r'v\d+$', '', value).casefold() for value in re.findall(r'\barxiv\s*:\s*(\d{4}\.\d{4,5}(?:v\d+)?|[a-z-]+(?:\.[A-Z]{2})?/\d{7}(?:v\d+)?)\b', raw, re.I))
    return dict(ids=ids, titles=titles, locations=locations,
                versions=versions, raw=raw)


def compare_sources(a, b):
    a, b = analyze_sources(a), analyze_sources(b)
    identifiers = sorted(a['ids'] & b['ids'])
    titles = sorted(a['titles'] & b['titles'])
    same = bool(identifiers or titles)
    locations = sorted(a['locations'] & b['locations']) if same else []
    # Locations are citation-level clues; multiple references are not silently
    # paired to one location. The original text is always displayed for review.
    return dict(identifiers=identifiers, titles=titles, locations=locations,
                location_status=('Shared location labels; verify source association' if locations else
                                 'Location labels differ' if same and a['locations'] and b['locations'] else
                                 'Unknown / not applicable'),
                versions=(a['versions'], b['versions']), candidate=same,
                warnings=[] if a['ids'] or a['titles'] else ['No recognized source identifier or explicit title.'])
