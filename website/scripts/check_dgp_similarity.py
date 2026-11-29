"""Advisory Markdown DGP comparisons. Never execute or evaluate proposal content."""
from __future__ import annotations

import argparse
from dataclasses import dataclass
import difflib
import html
import json
import os
from pathlib import Path
import re
from urllib.parse import quote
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
    text = re.sub(r'<!--.*?(?:-->|\Z)', '', text, flags=re.S)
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
        for key in (*CORE, 'Estimand'):
            if f'**{key}.**' in line or line.strip() == '### ' + key:
                locations.setdefault(key, i)
    return Proposal(path, {k: '\n'.join(v).strip() for k, v in fields.items()},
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
        for key in fields:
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
    comparisons = [compare(candidate, p) for p in corpus if p.path != candidate.path]
    strong = [r for r in comparisons if not r['category'].startswith('Partial')]
    reference = sorted((r for r in comparisons if r not in strong and (r['formula_score'] > 0 or r['description_score'] > 0)),
                       key=lambda r: (-r['formula_score'], -r['description_score'], r['proposal'].path))[:3]
    out = [MARKER, '### DGP similarity review', '',
           f'Proposal: {link(candidate, repository, head)}',
           f'Checked PR commit: `{head}` · Compared against main: `{base}`',
           f'Compared proposals: {len(comparisons)}', '',
           'Status: ' + ('Incomplete comparison' if candidate.warnings or any(p.warnings for p in corpus) else 'Completed'),
           f'Strong rule matches: {len(strong)}. Reference candidates are ranked by formula-token overlap (mechanism-description overlap breaks ties), not duplicate probability.', '']
    if not strong:
        out.append('No strong match detected. This does not establish uniqueness.\n')
    for p in [candidate, *corpus]:
        if p.warnings:
            out.append(f'- Incomplete parsing for {safe(Path(p.path).name)}: {safe("; ".join(p.warnings))}')
    for result in strong + reference:
        other = result['proposal']
        out += ['', f'#### {link(other, repository, base)}', result['category'], '',
                'Matching core sections: ' + ', '.join(k for k in CORE if k not in result['differences']),
                'Different core sections: ' + (', '.join(result['differences']) or 'none'),
                'Estimand definition: ' + ('text matches' if normalize(candidate.fields.get('Estimand','')) == normalize(other.fields.get('Estimand','')) else 'differs; review the target separately')]
        for symbol, (new, old) in sorted(result['parameters'].items()):
            out.append(f'- Parameter {safe(symbol)}: existing `{old}` → proposed `{new}`.')
        excerpts = []
        for key in result['differences']:
            diff = difflib.unified_diff(other.fields.get(key, '').splitlines(),
                                       candidate.fields.get(key, '').splitlines(),
                                       fromfile='existing: ' + key, tofile='proposed: ' + key, lineterm='')
            excerpts.append('\n'.join(diff)[:1800])
        if excerpts:
            out += ['<details><summary>Structural definition differences (excerpt)</summary>', '',
                    '<pre>' + safe('\n\n'.join(excerpts)[:6000]) + '</pre>', '</details>']
    out += ['', 'Advisory only. Reviewers decide whether the proposal is a duplicate, a related variant, or a distinct mechanism. '
            'Only merged proposals at the stated main revision were compared. General algebraic equivalence, arbitrary variable renaming, '
            'and undeclared irrelevant covariates are not resolved by these rules.']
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
    # Keep the full report in the workflow summary; bound the PR comment.
    if len(body) > 55000:
        body = body[:50000] + '\n\nReport truncated. See the full report in the Actions run summary.'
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
        Path(summary).write_text(failure, encoding='utf-8')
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
