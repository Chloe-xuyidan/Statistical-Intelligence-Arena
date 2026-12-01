"""Review shared source identifiers; never execute or rewrite proposal contents."""
from __future__ import annotations

import argparse
from dataclasses import dataclass
from functools import cache
import html
import json
import os
from pathlib import Path
import re
import subprocess
from urllib.error import HTTPError
from urllib.parse import quote
from urllib.request import Request, build_opener

from build_proposal_catalog import REF, plain
from dgp_sources import analyze_sources, compare_sources
from check_data_contribution import (
    FENCE, HEADING, MAX_API_BYTES, MAX_MARKDOWN_BYTES, NoRedirects, ValidationError,
    object_sha, read_git_markdown, repository_name,
)

CHECKOUT = Path(__file__).resolve().parents[2]
DIRECTORY = 'website/data-submissions/simulated-dgp/submissions'
# Keep the marker so existing bot comments are updated in place.
MARKER = '<!-- simulated-dgp-similarity-report -->'
SECTION = 'Variables and data-generating process'
MAX_DETAILS = 3
MAX_SECTION_CHARS = 12000
MAX_COMMENT_CHARS = 55000
FIELD = re.compile(r'^\s*[-*]\s+\*\*([^*]+?)\.\*\*\s*(.*)$')


@dataclass
class Proposal:
    path: str
    fields: dict
    section: str
    section_line: int
    section_closed: bool = True


def visible_lines(text):
    """Index visible text without treating fenced/math/comment headings as structure.

    Only this parsing view is filtered. The displayed section is sliced directly
    from the untouched original string, including all Markdown delimiters.
    """
    filtered = re.sub(r'<!--.*?(?:-->|\Z)',
                      lambda m: re.sub(r'[^\r\n]', ' ', m[0]), text, flags=re.S)
    visible, fence = [], ''
    for index, line in enumerate(filtered.splitlines()):
        marker = FENCE.fullmatch(line)
        if fence == '$$':
            if line.rstrip().endswith('$$'):
                fence = ''
        elif fence:
            if marker and marker[1].startswith(fence) and not marker[2].strip():
                fence = ''
        elif marker:
            fence = marker[1]
        elif re.match(r' {0,3}\$\$', line):
            if not line.strip()[2:].endswith('$$'):
                fence = '$$'
        else:
            visible.append((index, line))
    return visible, not fence


def extract(text, path):
    lines = text.splitlines(keepends=True)
    visible, closed = visible_lines(text)
    fields, references = {}, {}
    current = active = None
    start = end = None
    for index, line in visible:
        if ref := REF.fullmatch(line):
            references[plain(ref[1]).casefold()] = ref[2]
            continue
        if heading := HEADING.fullmatch(line):
            level, title = heading.groups()
            active = None
            title = re.sub(r'\s+#+$', '', title)
            if len(level) <= 2:
                if start is not None and end is None:
                    end = index
                if len(level) == 2 and title == SECTION and start is None:
                    start = index
                current, active = title if len(level) == 2 else None, None
            continue
        if field := FIELD.fullmatch(line):
            active = field[1]
            allowed = ((current == 'Study design and data source' and active == 'Motivation and references') or
                       (current == 'Materials and access' and active == 'Public materials'))
            active = active if allowed else None
            if active:
                fields.setdefault(active, []).append(field[2])
        elif active:
            fields[active].append(line)
    fields = {k: '\n'.join(v) for k, v in fields.items()}
    fields['_references'] = references
    section = ''.join(lines[start:end]) if start is not None else ''
    return Proposal(path, fields, section, start + 1 if start is not None else 1,
                    closed if end is None else True)


def safe(text):
    """Escape generated metadata only. Never pass the original DGP through this."""
    return (html.escape(text, quote=False).replace('@', '&#64;').replace('`', '&#96;')
            .replace('[', '&#91;').replace(']', '&#93;').replace('|', '&#124;'))


def section_url(proposal, repository, sha):
    return f'https://github.com/{repository}/blob/{sha}/{quote(proposal.path)}#L{proposal.section_line}'


def link(proposal, repository, sha):
    label = safe(Path(proposal.path).name)
    return f'[{label}]({section_url(proposal, repository, sha)})' if repository else label


def report(candidate, corpus, repository='', head='local', base='local', include_details=True):
    others = [p for p in corpus if p.path != candidate.path]
    matches = [(p, compare_sources(candidate, p)['identifiers']) for p in others]
    matches = [(p, identifiers) for p, identifiers in matches if identifiers]
    matches.sort(key=lambda r: (not any(k.startswith(('doi:', 'arxiv:')) for k in r[1]), r[0].path))
    out = [MARKER, '### DGP source review', '',
           f'Proposal: {link(candidate, repository, head)}',
           f'Checked PR commit: `{head}` · Compared against main: `{base}`',
           f'Compared proposals: {len(others)}', '',
           'Shared sources identify review candidates; they do not establish duplicate DGPs.', '',
           '#### 1. Proposals sharing a source', '']
    if not analyze_sources(candidate)['ids']:
        out += ['No comparable source identifier found in the proposed submission. Reviewer follow-up is needed.', '']
    elif not matches:
        out += ['No same-source candidates found in the inspected main revision.', '']
    if matches:
        out += ['| Candidate proposal | Shared source |', '| --- | --- |']
        for other, identifiers in matches:
            out.append('| ' + link(other, repository, base) + ' | ' + safe('; '.join(identifiers)) + ' |')
    out += ['', '#### 2. Candidate generation definitions', '']
    if not matches:
        out.append('No candidate generation definitions to display.')
    else:
        shown = min(MAX_DETAILS, len(matches)) if include_details else 0
        out += [f'Showing generation definitions for {shown} of {len(matches)} candidates. All candidates are linked above.', '']
        if not include_details:
            out.append('Inline definitions omitted for comment length; use the original proposal links above.')
        for other, _ in matches[:shown]:
            out += ['<details>', '<summary>' + safe(Path(other.path).name) + ' — ' + SECTION + '</summary>', '',
                    f'[View original section]({section_url(other, repository, base)})' if repository else 'View original section: ' + safe(other.path), '']
            if not other.section:
                out.append('The requested section was not found; use the original proposal link.')
            elif len(other.section) > MAX_SECTION_CHARS:
                out.append('The complete section is too long to embed; use View original section. No partial excerpt is shown.')
            elif not other.section_closed:
                out.append('The section contains an unclosed Markdown block; use View original section.')
            else:
                # Keep every character, fence, equation, table and blank line.
                out.append(other.section)
            out += ['', '</details>', '']
    return '\n'.join(out)


class RateLimitError(ValidationError):
    pass


class API:
    def __init__(self, token):
        self.token = token
        self.opener = build_opener(NoRedirects())
        self.request_count = 0
        self.rate_headers = {}

    def record_rate_headers(self, headers):
        for name in ('x-ratelimit-remaining', 'x-ratelimit-reset', 'retry-after'):
            if name in headers:
                self.rate_headers[name] = headers[name]

    def log_usage(self):
        details = ''.join(f', {name}={value}' for name, value in self.rate_headers.items())
        print(f'DGP source review made {self.request_count} GitHub API requests{details}')

    def __call__(self, path, method='GET', body=None):
        request = Request('https://api.github.com/' + path, method=method,
                          data=json.dumps(body).encode() if body is not None else None,
                          headers={'Authorization': 'Bearer ' + self.token, 'Accept': 'application/vnd.github+json',
                                   'Content-Type': 'application/json', 'User-Agent': 'DGP-similarity-review'})
        self.request_count += 1
        try:
            with self.opener.open(request, timeout=30) as response:
                self.record_rate_headers(response.headers)
                raw = response.read(MAX_API_BYTES + 1)
        except HTTPError as exc:
            with exc:
                self.record_rate_headers(exc.headers)
                if exc.code == 429 or (exc.code == 403 and (
                    exc.headers.get('x-ratelimit-remaining') == '0'
                    or 'retry-after' in exc.headers
                    or b'rate limit' in exc.read(4096).lower()
                )):
                    raise RateLimitError(f'GitHub API rate limit reached (HTTP {exc.code}).') from exc
            raise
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


def baseline(checkout):
    def git(*args):
        return subprocess.check_output(['git', *args], cwd=checkout)

    sha = object_sha(git('rev-parse', 'HEAD').decode('ascii').strip())
    proposals = []
    entries = git('ls-tree', '-l', '-z', f'{sha}:{DIRECTORY}')
    for record in entries.split(b'\0')[:-1]:
        metadata, name = record.split(b'\t', 1)
        if not name.endswith(b'.md'):
            continue
        mode, kind, blob, size = metadata.split()
        if (mode, kind) != (b'100644', b'blob'):
            raise ValidationError('The baseline proposal must be a regular Markdown file.')
        if int(size) > MAX_MARKDOWN_BYTES:
            raise ValidationError('Use a Markdown summary of at most 32 KiB.')
        path = DIRECTORY + '/' + name.decode('utf-8')
        raw = git('cat-file', 'blob', blob.decode('ascii'))
        proposals.append(extract(raw.decode('utf-8-sig'), path))
    return sha, proposals


def publish(api, repo, number, head, body):
    endpoint = f'repos/{repo}/issues/{number}/comments'
    comments = pages(api, endpoint)
    existing = next((c for c in comments if c['user']['login'] == 'github-actions[bot]' and
                     c['user']['type'] == 'Bot' and c.get('body','').startswith(MARKER)), None)
    current = api(f'repos/{repo}/pulls/{number}')
    if current['state'] != 'open' or current['head']['sha'] != head:
        raise ValidationError('PR changed or closed; refusing to publish an obsolete result.')
    if len(body) > MAX_COMMENT_CHARS:
        raise ValidationError('Candidate tables exceed the single-comment size limit; full report is in the Actions summary.')
    if existing:
        api(f'repos/{repo}/issues/comments/{existing["id"]}', 'PATCH', {'body': body})
    else:
        api(endpoint, 'POST', {'body': body})


def run_pr(api, repo, number, summary, expected_head=None, *, checkout=CHECKOUT):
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
        files = pages(api, f'repos/{repo}/pulls/{number}/files')
        if len(files) != pr['changed_files']:
            raise ValidationError('Incomplete changed-file list.')
        selected = [f for f in files if f['filename'].startswith(DIRECTORY + '/') and
                    f['filename'].endswith('.md') and f['status'] in ('added', 'modified', 'renamed')]
        base, corpus = baseline(checkout) if selected else (None, [])
        # The Markdown reader only requests immutable commits, trees and blobs.
        read_object = cache(api)
        reports, compact_reports = [], []
        for file in selected:
            raw = read_git_markdown(read_object, repo, head, file)
            candidate = extract(raw.decode('utf-8-sig'), file['filename'])
            others = [p for p in corpus if p.path not in (file['filename'], file.get('previous_filename'))]
            reports.append(report(candidate, others, repo, head, base))
            compact_reports.append(report(candidate, others, repo, head, base, include_details=False))
        body = '\n\n---\n\n'.join(reports) if reports else MARKER + '\nNo added or modified simulated DGP proposal to compare.'
        Path(summary).write_text(body, encoding='utf-8')
        comment = body if len(body) <= MAX_COMMENT_CHARS else '\n\n---\n\n'.join(compact_reports)
        publish(api, repo, number, head, comment)
    except Exception as exc:
        failure = MARKER + f'\n### DGP source review\n\nCheck failed for PR commit `{head}`. No duplicate conclusion is available. See the Actions run logs.'
        previous = Path(summary).read_text(encoding='utf-8') if Path(summary).exists() else ''
        Path(summary).write_text(previous + '\n\n' + failure, encoding='utf-8')
        if not isinstance(exc, RateLimitError):
            try:
                publish(api, repo, number, head, failure)
            except Exception:
                pass  # Preserve the original error when publishing the failure also fails.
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
        corpus = [extract(p.read_bytes().decode('utf-8-sig'), str(p.resolve())) for p in sorted(args.submissions.glob('*.md'))]
        body = report(extract(args.local_file.read_bytes().decode('utf-8-sig'), str(args.local_file.resolve())), corpus)
        if args.output:
            args.output.write_text(body, encoding='utf-8')
        else:
            print(body)
    else:
        event = json.loads(Path(os.environ['GITHUB_EVENT_PATH']).read_text())
        number = args.pr or event.get('number')
        api = API(os.environ['GH_TOKEN'])
        try:
            run_pr(api, os.environ['GITHUB_REPOSITORY'], number, os.environ['GITHUB_STEP_SUMMARY'],
                   event.get('pull_request', {}).get('head', {}).get('sha'))
        finally:
            api.log_usage()


if __name__ == '__main__':
    main()
