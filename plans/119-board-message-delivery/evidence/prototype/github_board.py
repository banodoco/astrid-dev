"""Read and route the GitHub comments shared by the board delivery adapters."""

from __future__ import annotations

import json
import re
import subprocess
from dataclasses import dataclass


@dataclass(frozen=True)
class Comment:
    id: int
    url: str
    author: str
    body: str
    sender: str | None
    recipient: str | None
    kind: str | None

    @classmethod
    def from_github(cls, data):
        body = data.get('body') or ''
        headers = {}
        for line in body.splitlines()[:12]:
            match = re.match(r'^(from|to|type):[ \t]*(\S+)', line)
            if match:
                headers.setdefault(match[1], match[2])
        return cls(data['id'], data.get('html_url', ''), (data.get('user') or {}).get('login', ''),
                   body, headers.get('from'), headers.get('to'), headers.get('type'))

    def addressed_to(self, recipient):
        return self.recipient in (recipient, 'all')

    @property
    def needs_action(self):
        return (self.kind or '').upper() not in ('STATUS', 'ACK')


def valid_board(repo, issue):
    return bool(re.fullmatch(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+', repo)) and issue > 0


def fetch(repo, issue, transport='gh'):
    endpoint = f'repos/{repo}/issues/{issue}/comments?per_page=100'
    if transport == 'gh':
        pages = json.loads(output(['gh', 'api', '--paginate', '--slurp', endpoint]))
    else:
        pages = proxy_pages(endpoint)
    return sorted((Comment.from_github(item) for page in pages for item in page), key=lambda c: c.id)


def output(command):
    return subprocess.run(command, capture_output=True, text=True, check=True).stdout


def proxy_pages(endpoint):
    page_number = 1
    while True:
        page = json.loads(output(['curl', '-fsS', '-m', '30', '-H', 'Accept: application/vnd.github+json',
                                  f'https://api.github.com/{endpoint}&page={page_number}']))
        yield page
        if len(page) < 100:
            return
        page_number += 1


def read_for_host(comments, mode, after=0, recipient=None, wake=False):
    """Keep the board-read.sh response format used by the Claude Cloud hosts."""
    if mode == 'last-from':
        return str(max((c.id for c in comments if c.sender == recipient), default=0))
    addressed = [c for c in comments if c.id > after and c.addressed_to(recipient)]
    if not addressed or (wake and not any(c.needs_action for c in addressed)):
        return ''
    lines = [f'--- comment {c.id} {c.url}\n{c.body}' for c in addressed]
    lines.append(f'CURSOR {addressed[-1].id}')
    return '\n'.join(lines)
