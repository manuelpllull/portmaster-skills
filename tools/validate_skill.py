#!/usr/bin/env python3
"""Structural checks for the r36s-port-perf skill. Run before installing or committing:

    python tools/validate_skill.py [skills/r36s-port-perf]

Checks:
- SKILL.md frontmatter: name (lowercase, hyphens, matches the folder), description (1-1024 characters),
  only portable keys (name, description, license, compatibility, metadata, allowed-tools); body < 500 lines;
- every file path the skill mentions (core/, ports/, playbooks/, psp/, templates/, workflows/, scripts/
  prefixes, and markdown links) exists;
- every playbook has the standard sections; every port profile names its snapshot date;
- scripts compile (Python) or parse (sh -n, when sh is available); every script has --help text;
- eval cases have prompt.md with a settings block, case.yaml with schema_version, name and
  expected_outcome, and at least one grader with the standard header.
Exit status 1 on any error.
"""
import os
import py_compile
import re
import shutil
import subprocess
import sys

PLAYBOOK_SECTIONS = ['## Status', '## Goal', '## Evidence', '## Preconditions', '## Steps', '## Toggle and logs',
                     '## Acceptance', '## Risks and rollback', '## Record']
PORTABLE_KEYS = {'name', 'description', 'license', 'compatibility', 'metadata', 'allowed-tools'}
PREFIXES = ('core', 'ports', 'playbooks', 'psp', 'templates', 'workflows', 'scripts')
# Paths that live in the user's port repositories, not in the skill (the port profiles cite them).
EXTERNAL_PREFIXES = ('ports/r36s/',)
EXTERNAL_FILES = {'scripts/match_funcs.py', 'scripts/map_consts.py', 'scripts/guest_key.py'}
errors, warnings = [], []


def err(msg):
    errors.append(msg)


def read(p):
    with open(p, encoding='utf-8') as f:
        return f.read()


def check_frontmatter(root):
    s = read(os.path.join(root, 'SKILL.md'))
    m = re.match(r'---\n(.*?)\n---\n', s, re.S)
    if not m:
        return err('SKILL.md: no YAML frontmatter')
    keys = {}
    for line in m.group(1).splitlines():
        if re.match(r'^[A-Za-z-]+:', line):
            k, v = line.split(':', 1)
            keys[k.strip()] = v.strip()
    extra = set(keys) - PORTABLE_KEYS
    if extra:
        err(f'SKILL.md: non-portable frontmatter keys {sorted(extra)}')
    name = keys.get('name', '')
    if not re.fullmatch(r'[a-z0-9]+(-[a-z0-9]+)*', name) or len(name) > 64:
        err(f'SKILL.md: bad name {name!r}')
    if name != os.path.basename(os.path.normpath(root)):
        err(f'SKILL.md: name {name!r} differs from folder {os.path.basename(root)!r}')
    d = keys.get('description', '')
    if not 1 <= len(d) <= 1024:
        err(f'SKILL.md: description is {len(d)} characters (1-1024)')
    body = s[m.end():]
    if body.count('\n') >= 500:
        err(f'SKILL.md: body has {body.count(chr(10))} lines (keep under 500)')
    return s


def check_control_chars(root):
    bad = re.compile('[\x00-\x08\x0b\x0c\x0e-\x1f]')
    for dirpath, _, files in os.walk(root):
        for fn in files:
            if fn.endswith(('.md', '.py', '.sh', '.yaml', '.json', '.xml', '.txt')):
                p = os.path.join(dirpath, fn)
                with open(p, 'rb') as f:
                    data = f.read()
                if bad.search(data.decode('utf-8', 'replace')):
                    err(f'{os.path.relpath(p, root)}: control character (a mangled escape such as \\b?)')
                if fn.endswith(('.sh', '.gptk')) and b'\r\n' in data:
                    err(f'{os.path.relpath(p, root)}: CRLF line endings')


def check_paths(root):
    for dirpath, _, files in os.walk(root):
        if os.sep + 'evals' in dirpath or dirpath.endswith('evals'):
            continue
        for fn in files:
            if not fn.endswith('.md'):
                continue
            p = os.path.join(dirpath, fn)
            s = read(p)
            rel = os.path.relpath(p, root)
            for m in re.finditer(r'(?<![\w/.-])((?:%s)/[\w./-]*[\w-]\.(?:md|py|sh))' % '|'.join(PREFIXES), s):
                if m.group(1).startswith(EXTERNAL_PREFIXES) or m.group(1) in EXTERNAL_FILES:
                    continue
                if not os.path.exists(os.path.join(root, m.group(1))):
                    err(f'{rel}: mentions missing {m.group(1)}')
            for m in re.finditer(r'\]\(([^)#:\s]+\.(?:md|py|sh))(?:#[^)]*)?\)', s):
                target = m.group(1)
                if not (os.path.exists(os.path.join(dirpath, target)) or os.path.exists(os.path.join(root, target))):
                    err(f'{rel}: link to missing {target}')


def check_playbooks(root):
    d = os.path.join(root, 'playbooks')
    for fn in sorted(os.listdir(d)):
        if fn.endswith('.md') and fn != 'README.md':
            s = read(os.path.join(d, fn))
            missing = [h for h in PLAYBOOK_SECTIONS if not re.search('^' + re.escape(h) + r'\s*$', s, re.M)]
            if missing:
                err(f'playbooks/{fn}: missing sections {missing}')
            if fn not in read(os.path.join(d, 'README.md')):
                err(f'playbooks/{fn}: not listed in playbooks/README.md')


def check_ports(root):
    d = os.path.join(root, 'ports')
    index = read(os.path.join(d, 'README.md'))
    for fn in sorted(os.listdir(d)):
        if fn.endswith('.md') and fn not in ('README.md', '_template.md'):
            s = read(os.path.join(d, fn))
            if not re.search(r'Snapshot \d{4}-\d{2}-\d{2}', s):
                warnings.append(f'ports/{fn}: no "Snapshot YYYY-MM-DD" line')
            if fn not in index:
                err(f'ports/{fn}: not listed in ports/README.md')


def check_scripts(root):
    d = os.path.join(root, 'scripts')
    sh = shutil.which('sh')
    for fn in sorted(os.listdir(d)):
        p = os.path.join(d, fn)
        if fn.endswith('.py'):
            try:
                py_compile.compile(p, doraise=True, cfile=os.devnull if os.name != 'nt' else None)
            except py_compile.PyCompileError as e:
                err(f'scripts/{fn}: {e.msg}')
                continue
            if fn != 'r36slib.py':
                r = subprocess.run([sys.executable, p, '--help'], capture_output=True, text=True)
                if r.returncode != 0 or 'usage' not in r.stdout.lower():
                    err(f'scripts/{fn}: --help failed')
        elif fn.endswith('.sh') and sh:
            r = subprocess.run([sh, '-n', p], capture_output=True, text=True)
            if r.returncode != 0:
                err(f'scripts/{fn}: sh -n: {r.stderr.strip()}')
    pyc = os.path.join(d, '__pycache__')
    if os.path.isdir(pyc):
        shutil.rmtree(pyc, ignore_errors=True)


def check_evals(root):
    d = os.path.join(root, 'evals')
    if not os.path.isdir(d):
        return warnings.append('no evals/ folder')
    for case in sorted(os.listdir(d)):
        c = os.path.join(d, case)
        if not os.path.isdir(c) or case in ('results',):
            continue
        pm, cy, gd = (os.path.join(c, x) for x in ('prompt.md', 'case.yaml', 'graders'))
        if not os.path.exists(pm) or not read(pm).startswith('---\n'):
            err(f'evals/{case}: prompt.md missing or without a settings block')
        if not os.path.exists(cy):
            err(f'evals/{case}: case.yaml missing')
        else:
            y = read(cy)
            for k in ('schema_version: "1.1"', f'name: {case}', 'expected_outcome:'):
                if k not in y:
                    err(f'evals/{case}: case.yaml lacks {k!r}')
        gs = [g for g in os.listdir(gd)] if os.path.isdir(gd) else []
        if not gs:
            err(f'evals/{case}: no graders')
        for g in gs:
            if not read(os.path.join(gd, g)).startswith('---\ntype: '):
                err(f'evals/{case}/graders/{g}: missing grader header')


def main():
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    here = os.path.dirname(os.path.abspath(__file__))
    root = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, '..', 'skills', 'r36s-port-perf'))
    check_frontmatter(root)
    check_control_chars(root)
    check_paths(root)
    check_playbooks(root)
    check_ports(root)
    check_scripts(root)
    check_evals(root)
    for w in warnings:
        print('warning:', w)
    for e in errors:
        print('ERROR:', e)
    n = sum(len(fs) for _, _, fs in os.walk(root))
    print(f'{root}: {n} files, {len(errors)} errors, {len(warnings)} warnings')
    sys.exit(1 if errors else 0)


if __name__ == '__main__':
    main()
