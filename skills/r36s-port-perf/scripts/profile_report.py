#!/usr/bin/env python3
"""Readable tables from an R36S device profile (NFSU2_PROFILE / NFSMW_PROFILE output).

  profile_report.py self   BINARY prof_samples.txt [--maps prof_maps.txt] [--tid top|all|N] [--top 40]
      CPU-time self profile: share of samples per function of the binary, and per library outside
      it ([libmali...so] = Mali driver, [libc.so.6], ...). Per-thread totals first.

  profile_report.py wall   BINARY prof_wall.txt [--maps prof_maps.txt] [--top 40] [--focus FUNC]
      Wall-clock inclusive profile of the game thread (waits included): share of samples whose stack
      contains each function (counted once per sample). --focus FUNC: the same, restricted to the
      samples under FUNC, with its direct callees' inclusive shares (where FUNC's time goes).

  profile_report.py diff   BINARY A_samples.txt B_samples.txt [--maps ...] [--tid ...] [--top 30]
      Self-profile shares of run A vs run B (same binary build, or symbol names that still match).

BINARY is the unstripped aarch64 build or its .debug file (the ports' -fno-pie builds need no maps for
their own code; pass --maps to name library samples). Markdown output, stdlib only, runs on the PC.
"""
import argparse
import collections
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r36slib as nfslib  # noqa: E402


def pct(n, d):
    return 100.0 * n / d if d else 0.0


def self_counts(syms, maps, base, pcs):
    c = collections.Counter()
    for pc in pcs:
        c[nfslib.label(pc, syms, base, maps)] += 1
    return c


def cmd_self(a, syms, maps, base):
    pcs, tids, chosen = nfslib.read_samples(a.samples, a.tid)
    total = sum(tids.values())
    print(f'## Self profile: {os.path.basename(a.samples)}\n')
    print(f'{total} samples, {len(tids)} threads. Shown: '
          f'{"all threads" if chosen is None else f"thread {chosen} ({pct(tids[chosen], total):.1f}% of samples)"}.\n')
    print('| thread | samples | share |\n|---|---:|---:|')
    for t, n in tids.most_common(8):
        print(f'| {t} | {n} | {pct(n, total):.1f}% |')
    c = self_counts(syms, maps, base, pcs)
    n = len(pcs)
    lib = sum(v for k, v in c.items() if k.startswith('['))
    print(f'\nInside the binary: {pct(n - lib, n):.1f}%; libraries and unknown: {pct(lib, n):.1f}%.\n')
    print('| # | share | samples | function |\n|---:|---:|---:|---|')
    for k, (name, v) in enumerate(c.most_common(a.top), 1):
        print(f'| {k} | {pct(v, n):.2f}% | {v} | `{name}` |')
    own = [v for k, v in c.items() if not k.startswith('[')]
    flat = max(own) if own else 0
    print(f'\nHottest function of the binary {pct(flat, n):.1f}%: '
          + ('a flat profile: gains come from many functions (layout, PGO, removing whole call paths), '
             'not from one rewrite.' if pct(flat, n) < 5 else 'a concentrated profile: a native rewrite of the top entries can pay off.'))


def cmd_wall(a, syms, maps, base):
    stacks = nfslib.read_stacks(a.samples)
    named = [[nfslib.label(x, syms, base, maps) for x in s] for s in stacks]
    if a.focus:
        named = [s[:s.index(a.focus)] + [a.focus] for s in named if a.focus in s]
        if not named:
            sys.exit(f'{a.focus} is in no stack')
    total = len(stacks)
    n = len(named)
    inc = collections.Counter()
    for s in named:
        for f in set(s):
            inc[f] += 1
    head = f'under `{a.focus}`' if a.focus else 'of the game thread'
    print(f'## Wall-clock inclusive profile {head}\n')
    print(f'{n} of {total} samples ({pct(n, total):.1f}% of wall time).\n')
    if a.focus:
        callees = collections.Counter()
        for s in named:
            i = len(s) - 1          # focus is last after the cut; its direct callee is the frame before it
            callees[s[i - 1] if i >= 1 else '(self)'] += 1
        print(f'Direct callees of `{a.focus}` (share of its time):\n')
        print('| share | callee |\n|---:|---|')
        for f, v in callees.most_common(a.top):
            print(f'| {pct(v, n):.1f}% | `{f}` |')
        print()
    print('| # | inclusive (of shown) | of all wall | function |\n|---:|---:|---:|---|')
    for k, (f, v) in enumerate(inc.most_common(a.top), 1):
        print(f'| {k} | {pct(v, n):.1f}% | {pct(v, total):.1f}% | `{f}` |')


def cmd_diff(a, syms, maps, base):
    pa, _, _ = nfslib.read_samples(a.samples, a.tid)
    pb, _, _ = nfslib.read_samples(a.other, a.tid)
    ca, cb = self_counts(syms, maps, base, pa), self_counts(syms, maps, base, pb)
    na, nb = len(pa), len(pb)
    keys = set(ca) | set(cb)
    rows = sorted(keys, key=lambda k: -abs(pct(cb[k], nb) - pct(ca[k], na)))
    print(f'## Self-profile shares, A = {os.path.basename(a.samples)} ({na}) vs B = {os.path.basename(a.other)} ({nb})\n')
    print('Shares are of each run\'s own samples: a function can shrink in share because others grew. '
          'Compare absolute ms with perf_log.py.\n')
    print('| function | A | B | B - A |\n|---|---:|---:|---:|')
    for k in rows[:a.top]:
        print(f'| `{k}` | {pct(ca[k], na):.2f}% | {pct(cb[k], nb):.2f}% | {pct(cb[k], nb) - pct(ca[k], na):+.2f} |')


def main():
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')   # Windows consoles default to cp1252
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('mode', choices=('self', 'wall', 'diff'))
    ap.add_argument('binary')
    ap.add_argument('samples')
    ap.add_argument('other', nargs='?', help='diff: the second prof_samples.txt')
    ap.add_argument('--maps')
    ap.add_argument('--base', type=lambda s: int(s, 0))
    ap.add_argument('--tid', default='top')
    ap.add_argument('--top', type=int, default=40)
    ap.add_argument('--focus')
    a = ap.parse_args()
    if a.mode == 'diff' and not a.other:
        ap.error('diff needs two sample files')
    syms = nfslib.Symbols(a.binary)
    maps = nfslib.Maps(a.maps)
    base = nfslib.load_base(syms, maps, a.base)
    {'self': cmd_self, 'wall': cmd_wall, 'diff': cmd_diff}[a.mode](a, syms, maps, base)


if __name__ == '__main__':
    main()
