"""Advisory Markdown DGP comparisons. Never execute or evaluate proposal content."""
from __future__ import annotations

import argparse
from dataclasses import dataclass
import html
import json
import os
from pathlib import Path
import re
from urllib.parse import quote
from build_proposal_catalog import REF, plain
from dgp_sources import compare_sources
from dgp_mechanisms import analyze, compare_mechanisms
from urllib.request import Request, build_opener

from check_data_contribution import (
    HEADING, MAX_API_BYTES, MAX_MARKDOWN_BYTES, NoRedirects, ValidationError,
    markdown_items, object_sha, read_git_markdown, repository_name,
)

DIRECTORY = 'website/data-submissions/simulated-dgp/submissions'
MARKER = '<!-- simulated-dgp-similarity-report -->'
CORE = ('Population and sampling', 'Variables and observed input', 'Draw order and scenarios',
        'Variables and causal structure', 'Assumptions', 'Structural equations')
FIELD = re.compile(r'^\s*-\s+\*\*([^*]+?)\.\*\*\s*(.*)$')
TOKEN = re.compile(r'\\[A-Za-z]+|[A-Za-z]+|\d+(?:\.\d+)?|[^\s]')
NUMBER = r'[+-]?\d+(?:\.\d+)?'


def normalize(text):
    text = re.sub(r'\\(?:begin|end)\{(?:aligned|align\*?|equation\*?)\}', '', text)
    text = re.sub(r'\\(?:left|right)\b|\\[,;! ]', '', text)
    text = text.replace(r'\dfrac', r'\frac').replace(r'\tfrac', r'\frac')
    text = re.sub(r'([_^])\{([A-Za-z0-9])\}', r'\1\2', text)
    return ' '.join(TOKEN.findall(text.replace('&', '').replace('\\\\', ' ')))


@dataclass
class Proposal:
    path: str
    fields: dict
    equations: str
    lines: dict
    warnings: list

    @property
    def core(self):
        return tuple(normalize(self.fields.get(key, '')) for key in CORE)


def extract(text, path):
    original_lines = text.splitlines()
    text = re.sub(r'<!--.*?(?:-->|\Z)', lambda m: '\n' * m[0].count('\n'), text, flags=re.S)
    fields, locations, equations, warnings = {}, {}, [], []
    active = None
    structural = False
    try:
        for kind, value in markdown_items(text.splitlines()):
            if kind == 'text' and (heading := HEADING.fullmatch(value)):
                level, title = heading.groups()
                if len(level) <= 3:
                    structural = title == 'Structural equations'
                    active = 'Structural equations' if structural else None
                continue
            if kind == 'text' and not structural and (field := FIELD.match(value)):
                active = field[1]
                if active in fields:
                    warnings.append('Repeated field: ' + active)
                fields.setdefault(active, [])
                fields[active].append(field[2])
            elif active and kind in ('text', 'math'):
                fields.setdefault(active, []).append(value)
            if structural and kind == 'math':
                equations.append(value)
    except ValidationError as error:
        warnings.append(str(error))
    for key in CORE:
        if not fields.get(key):
            warnings.append('Missing comparison content: ' + key)
    if not equations:
        warnings.append('No supported display-math block in Structural equations.')
    for i, line in enumerate(text.splitlines(), 1):
        for key in (*CORE, 'Estimand', 'Motivation and references', 'Question and intended use', 'Behavior under test'):
            if f'**{key}.**' in line or line.strip() == '### ' + key:
                locations.setdefault(key, i)
    fields = {k: '\n'.join(v).strip() for k, v in fields.items()}
    fields['_references'] = {plain(m[1]).casefold(): m[2] for line in original_lines if (m := REF.match(line))}
    return Proposal(path, fields,
                    '\n'.join(equations), locations, warnings)


def family_view(proposal):
    """Only mask explicitly declared simple sample-size/seed or positive scale assignments.

    This is deliberately a small recognizer, not a general LaTeX algebra parser.
    Unsupported inline coefficients and irrelevant-dimension claims remain literal.
    """
    fields = dict(proposal.fields)
    changes = {}
    table = proposal.fields.get('Structural equations', '')
    for row in table.splitlines():
        cells = row.strip().strip('|').split('|') if row.lstrip().startswith('|') else []
        if len(cells) != 3:
            continue
        symbol, role, setting = (c.strip().strip('$').strip() for c in cells)
        if not re.fullmatch(r'[A-Za-z][A-Za-z0-9_]*', symbol):
            continue
        assignment = re.fullmatch(re.escape(symbol) + r'\s*=\s*(' + NUMBER + r')', setting)
        if not assignment:
            continue
        value = assignment[1]
        sampling = role.lower() in ('sample size', 'random seed', 'seed')
        scale = role.lower() in ('effect scale', 'effect strength', 'effect amplitude')
        if not sampling and not scale:
            continue
        if scale:
            # Zero/sign changes and structural uses need human assessment.
            if float(value) <= 0 or re.search(r'\^\{?' + re.escape(symbol) + r'\b|\\(?:cases|mathbf|mathbb)', proposal.equations):
                continue
            uses = re.findall(r'(?<![A-Za-z])' + re.escape(symbol) + r'(?![A-Za-z0-9_])([^\n]{0,8})', proposal.equations)
            if not uses or any(not re.match(r'\s*(?:=|\\[,; ]|\*|[A-Za-z(])', tail) for tail in uses):
                continue
        pattern = re.compile(r'(?<![A-Za-z0-9_])' + re.escape(symbol) + r'\s*=\s*' + re.escape(value) + r'(?![\d.])')
        for key in fields.keys() & set(CORE):
            fields[key] = pattern.sub(symbol + '=PARAMETER', fields[key])
        changes[symbol] = value
    return tuple(normalize(fields.get(k, '')) for k in CORE), changes


def shingles(text):
    tokens = normalize(text).split()
    return set(zip(tokens, tokens[1:], tokens[2:]))


def overlap(a, b):
    return len(a & b) / len(a | b) if a | b else 0.0


def compare(a, b):
    complete = not a.warnings and not b.warnings
    av, ap = family_view(a)
    bv, bp = family_view(b)
    differences = [k for k, x, y in zip(CORE, a.core, b.core) if x != y]
    if complete and a.core == b.core:
        category = 'Suspected duplicate: core definition text matches'
    elif complete and av == bv and ap.keys() == bp.keys() and ap != bp:
        category = 'Possible variant of the same mechanism family'
    else:
        category = 'Partial similarity / reference candidate — manual comparison needed'
    return dict(proposal=b, category=category, differences=differences,
                parameters={k: (ap[k], bp[k]) for k in ap.keys() & bp.keys() if ap[k] != bp[k]},
                formula_score=overlap(shingles(a.equations), shingles(b.equations)),
                description_score=overlap(shingles(a.fields.get('Behavior under test', '').lower()),
                                          shingles(b.fields.get('Behavior under test', '').lower())))


def safe(text):
    return html.escape(text, quote=False).replace('@', '&#64;').replace('`', '&#96;').replace('[', '&#91;').replace(']', '&#93;')


def link(proposal, repository, sha, key='Structural equations'):
    label = safe(Path(proposal.path).name)
    if not repository:
        return label
    return f'[{label}](https://github.com/{repository}/blob/{sha}/{quote(proposal.path)}#L{proposal.lines.get(key, 1)})'


def report(candidate, corpus, repository='', head='local', base='local'):
    comparisons = []
    candidate_mechanism = analyze(candidate)
    for other in corpus:
        if other.path == candidate.path:
            continue
        result = compare(candidate, other)
        result['source'] = compare_sources(candidate, other)
        result['mechanism'] = compare_mechanisms(candidate_mechanism, analyze(other))
        comparisons.append(result)
    matches = [r for r in comparisons if r['source']['candidate'] or r['mechanism']['candidate']
               or not r['category'].startswith('Partial')]
    matches.sort(key=lambda r: (-bool(r['mechanism']['candidate']), -bool(r['source']['locations']),
                               -bool(r['source']['candidate']), r['proposal'].path))
    out = [MARKER, '### DGP similarity review', '',
           f'Proposal: {link(candidate, repository, head)}',
           f'Checked PR commit: `{head}` · Compared against main: `{base}`',
           f'Compared proposals: {len(comparisons)}', '',
           f'Candidates requiring review: **{len(matches)}**. All candidate links are listed below.', '',
           'Four layers: source identifiers; explicit title clues; source-location clues; source-independent mechanisms.',
           'Advisory only. Citation matches do not establish identical DGPs; unknown conditions are not matches.', '']
    if not matches:
        out += ['No match detected within the stated corpus and supported rules. This does not establish uniqueness.', '']
    if not any(not r['category'].startswith('Partial') for r in matches):
        out += ['No strong match detected. Partial evidence and parsing coverage still require review.', '']
    out += ['| Existing proposal | Source evidence | Location evidence | Mechanism evidence |',
            '| --- | --- | --- | --- |']
    for r in matches:
        source, mechanism = r['source'], r['mechanism']
        evidence = source['identifiers'] + ['Title clue: ' + x for x in source['titles']]
        me = mechanism['evidence'] or ([r['category']] if not r['category'].startswith('Partial') else ['No supported mechanism match'])
        out.append('| ' + ' | '.join([link(r['proposal'], repository, base),
                   safe('; '.join(evidence) or 'No source match detected').replace('|', '&#124;'),
                   safe(source['location_status'] + (': ' + ', '.join(source['locations']) if source['locations'] else '')),
                   safe('; '.join(me)).replace('|', '&#124;')]) + ' |')
    # Whole excerpts only; never cut a formula/table in the middle.
    detail_budget = 35000
    for r in matches[:3]:
        other, mechanism = r['proposal'], r['mechanism']
        out += ['', '<details><summary>Evidence: ' + safe(Path(other.path).name) + '</summary>', '',
                r['category'], '', '**Component comparison**', '',
                '| Component | Result | Evidence / limitation |', '| --- | --- | --- |']
        for component in mechanism['components']:
            out.append('| ' + ' | '.join(safe(str(component[k])).replace('|', '&#124;') for k in ('name','status','detail')) + ' |')
        out += ['', 'Source versions (proposed / existing): ' + safe(str(r['source']['versions'])), '',
                '**Original proposal excerpts — Structural definition differences and context**', '']
        for key in ('Motivation and references', 'Structural equations', 'Population and sampling',
                    'Variables and causal structure', 'Assumptions', 'Draw order and scenarios',
                    'Question and intended use', 'Behavior under test', 'Estimand'):
            pair = []
            for p, sha, label in ((candidate, head, 'Proposed'), (other, base, 'Existing')):
                raw = p.fields.get(key, '')
                pair += [f'{label} — {safe(key)}: {link(p, repository, sha, key)}',
                         '<pre>' + safe(raw or 'Not specified') + '</pre>']
            excerpt = '\n\n'.join(pair)
            if len(excerpt) <= detail_budget:
                out += [excerpt]
                detail_budget -= len(excerpt)
            else:
                out += [f'{safe(key)}: complete excerpt omitted for comment length; use the proposal links above.']
        out += ['</details>']
    if len(matches) > 3:
        out += ['', f'Detailed excerpts shown for 3 of {len(matches)} candidates. Every remaining candidate is linked in the table.']
    out += ['', '**Coverage and limitations**', '']
    warnings = list(candidate.warnings) + compare_sources(candidate, candidate)['warnings']
    warnings += candidate_mechanism['warnings']
    def coverage(label, items):
        # Diagnostics summarize parser coverage; original equations are preserved
        # as whole excerpts above and in immutable proposal links.
        items = list(dict.fromkeys(items))
        if items:
            kinds = sorted(set(item.split(':', 1)[0] for item in items))
            out.append('- ' + label + f': {len(items)} coverage notice(s): ' + safe('; '.join(kinds)))
    coverage('Proposed', warnings)
    for r in comparisons:
        coverage(link(r['proposal'], repository, base), r['proposal'].warnings + r['mechanism']['warnings'])
    out += ['', 'Only merged proposals at the stated main revision were compared. No domain/source filter is used for mechanism comparisons. '
            'Unknown or unsupported expressions are not evidence of uniqueness. General algebraic equivalence and arbitrary variable renaming are not resolved. '
            'Reviewers decide whether candidates are duplicates, family variants or distinct mechanisms.']
    return '\n'.join(out)


class API:
    def __init__(self, token):
        self.token = token
        self.opener = build_opener(NoRedirects())

    def __call__(self, path, method='GET', body=None):
        request = Request('https://api.github.com/' + path, method=method,
                          data=json.dumps(body).encode() if body is not None else None,
                          headers={'Authorization': 'Bearer ' + self.token, 'Accept': 'application/vnd.github+json',
                                   'Content-Type': 'application/json', 'User-Agent': 'DGP-similarity-review'})
        with self.opener.open(request, timeout=30) as response:
            raw = response.read(MAX_API_BYTES + 1)
        if len(raw) > MAX_API_BYTES:
            raise ValidationError('GitHub response exceeded the inspection limit.')
        return json.loads(raw)


def pages(api, path):
    result = []
    for page in range(1, 101):
        batch = api(f'{path}{"&" if "?" in path else "?"}per_page=100&page={page}')
        result.extend(batch)
        if len(batch) < 100:
            return result
    raise ValidationError('Could not inspect the complete paginated result.')


def baseline(api, repo, sha):
    tree = api(f'repos/{repo}/git/commits/{sha}')['tree']['sha']
    for part in DIRECTORY.split('/'):
        data = api(f'repos/{repo}/git/trees/{object_sha(tree)}')
        if data.get('truncated'):
            raise ValidationError('Incomplete baseline tree.')
        entry = next(e for e in data['tree'] if e['path'] == part)
        if entry['mode'] != '040000':
            raise ValidationError('Expected a baseline directory.')
        tree = entry['sha']
    data = api(f'repos/{repo}/git/trees/{object_sha(tree)}')
    if data.get('truncated'):
        raise ValidationError('Incomplete proposal list.')
    proposals = []
    for entry in data['tree']:
        if entry['path'].endswith('.md'):
            file = dict(filename=DIRECTORY + '/' + entry['path'], sha=entry['sha'])
            raw = read_git_markdown(api, repo, sha, file)
            proposals.append(extract(raw.decode('utf-8-sig'), file['filename']))
    return proposals


def publish(api, repo, number, head, body):
    endpoint = f'repos/{repo}/issues/{number}/comments'
    comments = pages(api, endpoint)
    existing = next((c for c in comments if c['user']['login'] == 'github-actions[bot]' and
                     c['user']['type'] == 'Bot' and c.get('body','').startswith(MARKER)), None)
    current = api(f'repos/{repo}/pulls/{number}')
    if current['state'] != 'open' or current['head']['sha'] != head:
        raise ValidationError('PR changed or closed; refusing to publish an obsolete result.')
    # Preserve every proposal's candidate table. Remove only whole detail blocks.
    if len(body) > 55000:
        body = re.sub(r'<details>.*?</details>', '', body, flags=re.S)
        body += '\n\nDetailed excerpts omitted for comment length. See the complete report in the Actions run summary.'
    if len(body) > 55000:
        raise ValidationError('Candidate tables exceed the single-comment size limit; full report is in the Actions summary.')
    if existing:
        api(f'repos/{repo}/issues/comments/{existing["id"]}', 'PATCH', {'body': body})
    else:
        api(endpoint, 'POST', {'body': body})


def run_pr(api, repo, number, summary, expected_head=None):
    repo = repository_name(repo)
    if type(number) is not int or number <= 0:
        raise ValidationError('Expected a positive PR number.')
    pr = api(f'repos/{repo}/pulls/{number}')
    if pr['base']['ref'] != 'main' or pr['state'] != 'open':
        raise ValidationError('Expected an open PR targeting main.')
    head = object_sha(pr['head']['sha'])
    if expected_head and head != expected_head:
        raise ValidationError('A newer PR revision superseded this event.')
    try:
        base = object_sha(api(f'repos/{repo}/commits/main')['sha'])
        files = pages(api, f'repos/{repo}/pulls/{number}/files')
        if len(files) != pr['changed_files']:
            raise ValidationError('Incomplete changed-file list.')
        selected = [f for f in files if f['filename'].startswith(DIRECTORY + '/') and
                    f['filename'].endswith('.md') and f['status'] in ('added', 'modified', 'renamed')]
        corpus = baseline(api, repo, base) if selected else []
        reports = []
        for file in selected:
            candidate = extract(read_git_markdown(api, repo, head, file).decode('utf-8-sig'), file['filename'])
            others = [p for p in corpus if p.path not in (file['filename'], file.get('previous_filename'))]
            reports.append(report(candidate, others, repo, head, base))
        body = '\n\n---\n\n'.join(reports) if reports else MARKER + '\nNo added or modified simulated DGP proposal to compare.'
        Path(summary).write_text(body, encoding='utf-8')
        publish(api, repo, number, head, body)
    except Exception:
        failure = MARKER + f'\n### DGP similarity review\n\nCheck failed for PR commit `{head}`. No duplicate conclusion is available. See the Actions run logs.'
        previous = Path(summary).read_text(encoding='utf-8') if Path(summary).exists() else ''
        Path(summary).write_text(previous + '\n\n' + failure, encoding='utf-8')
        try:
            publish(api, repo, number, head, failure)
        except Exception:
            pass  # Original failure still makes the job fail; never report success.
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--local-file', type=Path)
    parser.add_argument('--submissions', type=Path, default=Path(DIRECTORY))
    parser.add_argument('--output', type=Path)
    parser.add_argument('--pr', type=int)
    args = parser.parse_args()
    if args.local_file:
        if not args.submissions.is_dir():
            parser.error('--submissions must be an existing proposal directory')
        corpus = [extract(p.read_text(encoding='utf-8-sig'), str(p.resolve())) for p in sorted(args.submissions.glob('*.md'))]
        body = report(extract(args.local_file.read_text(encoding='utf-8-sig'), str(args.local_file.resolve())), corpus)
        if args.output:
            args.output.write_text(body, encoding='utf-8')
        else:
            print(body)
    else:
        event = json.loads(Path(os.environ['GITHUB_EVENT_PATH']).read_text())
        number = args.pr or event.get('number')
        run_pr(API(os.environ['GH_TOKEN']), os.environ['GITHUB_REPOSITORY'], number,
               os.environ['GITHUB_STEP_SUMMARY'], event.get('pull_request', {}).get('head', {}).get('sha'))


if __name__ == '__main__':
    main()
