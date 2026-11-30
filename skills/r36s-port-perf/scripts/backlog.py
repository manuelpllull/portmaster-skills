#!/usr/bin/env python3
"""The optimisation backlog of one or both ports, as data: what is open, what is done, what was dropped.

  backlog.py PORT_DIR [PORT_DIR...] [--open] [--section REGEX] [--json]

Reads PORT_DIR/docs/R36S_OPTIMISATION_BACKLOG.md and prints every markdown table with the heading it sits
under. --open keeps the tables under headings that name open work ("Remaining", "Open", "leads");
--section keeps those whose heading matches REGEX. Use it at the start of a triage, so the next step is
chosen from the port's own list (and its approval flags, marked with a warning sign in the notes).
Stdlib only.
"""
import argparse
import json
import os
import re
import sys

OPEN = re.compile(r'remaining|open|lead|todo|next', re.I)


def tables(path):
    heading, out, cur = '(top)', [], None
    with open(path, encoding='utf-8', errors='replace') as f:
        for line in f:
            s = line.rstrip('\n')
            m = re.match(r'(#{1,6})\s+(.*)', s)
            if m:
                heading, cur = m.group(2).strip(), None
                continue
            if s.lstrip().startswith('|'):
                cells = [c.strip() for c in s.strip().strip('|').split('|')]
                if all(re.fullmatch(r':?-{2,}:?', c) for c in cells if c):
                    continue
                if cur is None:
                    cur = {'heading': heading, 'columns': cells, 'rows': []}
                    out.append(cur)
                else:
                    cur['rows'].append(dict(zip(cur['columns'], cells)))
            else:
                cur = None
    return out


def main():
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')   # Windows consoles default to cp1252
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('ports', nargs='+')
    ap.add_argument('--open', action='store_true')
    ap.add_argument('--section')
    ap.add_argument('--json', action='store_true')
    a = ap.parse_args()
    result = {}
    for port in a.ports:
        path = os.path.join(port, 'docs', 'R36S_OPTIMISATION_BACKLOG.md')
        if not os.path.exists(path):
            print(f'{path}: not found', file=sys.stderr)
            continue
        ts = tables(path)
        if a.open:
            ts = [t for t in ts if OPEN.search(t['heading'])]
        if a.section:
            ts = [t for t in ts if re.search(a.section, t['heading'], re.I)]
        result[os.path.basename(os.path.normpath(port))] = {'file': path, 'modified': os.path.getmtime(path), 'tables': ts}
    if a.json:
        json.dump(result, sys.stdout, indent=1)
        return
    for port, r in result.items():
        print(f'# {port}  ({r["file"]})')
        for t in r['tables']:
            print(f'\n## {t["heading"]}  [{len(t["rows"])} rows]')
            for row in t['rows']:
                flag = ' [needs approval]' if any('⚠' in v or 'approval' in v.lower() for v in row.values()) else ''
                print('- ' + ' | '.join(f'{k}: {v}' for k, v in row.items() if v and len(v) < 160) + flag)
        print()


if __name__ == '__main__':
    main()
