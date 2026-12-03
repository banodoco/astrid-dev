#!/usr/bin/env python3
"""Compare retained Vitest JSON assertions by relative file, fullName and status."""
import collections
import json
import sys
from pathlib import Path


def records(path):
    report = json.loads(Path(path).read_text())
    rows = collections.Counter()
    for result in report['testResults']:
        name = result['name'].split('/astrid-app/astrid-app/', 1)[-1]
        for assertion in result['assertionResults']:
            rows[(name, assertion['fullName'], assertion['status'])] += 1
    return rows


a, b = map(records, sys.argv[1:3])
for label, rows in [('reference', a), ('cut', b)]:
    identities = collections.Counter()
    for (file, name, _), n in rows.items():
        identities[(file, name)] += n
    print(f'{label}: {sum(rows.values())} assertion records; {len(identities)} unique file/name identities; {sum(n - 1 for n in identities.values() if n > 1)} duplicate occurrences')
for label, rows in [('reference-only', a - b), ('cut-only', b - a)]:
    print(f'{label}: {sum(rows.values())}')
    for row, n in sorted(rows.items()):
        print(n, *row, sep='\t')
