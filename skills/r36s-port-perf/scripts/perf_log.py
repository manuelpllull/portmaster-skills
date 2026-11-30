#!/usr/bin/env python3
"""Summarise or compare the ports' runtime logs ([NFSU2 ...] / [NFSMW ...] lines on stdout).

  perf_log.py summary LOG [--from-frame N]
  perf_log.py compare A.log B.log [--from-frame N]

Reads, every 120 frames:
  [PERF] frame=F game-thread CPU X ms/frame, wall W ms/frame (FPS fps), D draws/frame, G ms/frame of CPU
         inside the GL driver
  [PERF] process CPU ...; threads (ms/frame): ...; major faults M/frame, ...; RSS ..., swap S MB,
         MemAvailable A MB; textures GL T MB, ...; cpu0 MHZ MHz, TEMP C
  [WAIT] game thread: ... ; render thread: SwapWindow ..., idle ... ; process reads ... KB/frame
  [PRESENT] ... render thread waited for a free buffer ..., presenter waited for the GPU ..., blit + swap ...
and every hitch:
  [HITCH] frame=F MS ms (avg A), D draws; render: compile n/ms, link n/ms, tex upload n/ms, tex create n/ms,
          [buffers n/ms,] swap ms; game: [previous frame ms,] sync ms (n calls), machine, cs, sleep, events,
          file ms (KB)
and "[PROFILE] race detected ... sampling frames F-..." (used as the race start when --from-frame is 'race').

Reports medians and spreads, the hitch causes, memory/swap/fault pressure, and flags emulator runs
(software GPU or ~1 fps), whose timings say nothing about the R36S. Stdlib only.
"""
import argparse
import collections
import re
import statistics
import sys

TAG = r'\[NFS(?:U2|MW) (?P<tag>[A-Z]+)\]'
NUM = r'(-?\d+(?:\.\d+)?)'
R_FRAME = re.compile(TAG + r' frame=(\d+) game-thread CPU ' + NUM + r' ms/frame, wall ' + NUM + r' ms/frame \(' + NUM
                     + r' fps\), ' + NUM + r' draws/frame, ' + NUM + r' ms/frame of CPU inside the GL driver')
R_PROC = re.compile(TAG + r' process CPU ' + NUM + r' ms/frame; threads \(ms/frame\): (?P<threads>.*?); major faults '
                    + NUM + r'/frame, minor ' + NUM + r'/frame; RSS ' + NUM + r' MB \(huge pages ' + NUM + r' MB\), swap '
                    + NUM + r' MB, MemAvailable ' + NUM + r' MB; textures GL ' + NUM + r' MB.*?cpu0 ' + NUM + r' MHz, ' + NUM + r' C')
R_HITCH = re.compile(TAG + r' frame=(\d+) ' + NUM + r' ms \(avg ' + NUM + r'\), (\d+) draws; render: (?P<render>.*?); game: (?P<game>.*)$')
R_WAIT = re.compile(TAG + r' game thread: (?P<game>.*?); render thread: SwapWindow ' + NUM + r', idle ' + NUM
                    + r' ms/frame; process reads ' + NUM + r' KB/frame \(' + NUM + r' KB from storage\)')
R_PRESENT = re.compile(TAG + r' \d+ frames, ms/frame: render thread waited for a free buffer ' + NUM
                       + r', presenter waited for the GPU ' + NUM + r', blit \+ swap ' + NUM)
R_RACE = re.compile(TAG + r' race detected .*?sampling frames (\d+)-')


def parse_pairs(text):
    out = {}
    for part in text.split(','):
        part = part.strip().replace(' ms', '')
        m = re.match(r'([a-zA-Z][a-zA-Z /]*?) (?:(\d+)/)?(-?\d+(?:\.\d+)?)', part)
        if m:
            out[m.group(1).strip()] = float(m.group(3))
    return out


def parse(path, from_frame):
    d = collections.defaultdict(list)
    race = None
    with open(path, errors='replace') as f:
        lines = f.readlines()
    for line in lines:
        m = R_RACE.search(line)
        if m:
            race = int(m.group(2))
    start = race if from_frame == 'race' else int(from_frame or 0)
    if from_frame == 'race' and race is None:
        print(f'note: {path}: no "race detected" line; using every frame', file=sys.stderr)
        start = 0
    frame = 0
    for line in lines:
        m = R_FRAME.search(line)
        if m:
            frame = int(m.group(2))
            if frame >= start:
                for k, g in zip(('cpu', 'wall', 'fps', 'draws', 'driver'), m.groups()[2:]):
                    d[k].append(float(g))
            continue
        if frame < start:
            continue
        m = R_PROC.search(line)
        if m:
            g = m.groups()
            for k, v in zip(('proc_cpu', 'majflt', 'minflt', 'rss', 'huge', 'swap', 'avail', 'tex_gl', 'mhz', 'temp'),
                            (g[1], g[3], g[4], g[5], g[6], g[7], g[8], g[9], g[10], g[11])):
                d[k].append(float(v))
            d['threads'].append(m.group('threads'))
            continue
        m = R_HITCH.search(line)
        if m:
            parts = {'render ' + k: v for k, v in parse_pairs(m.group('render')).items()}
            parts.update({'game ' + k: v for k, v in parse_pairs(m.group('game')).items()})
            d['hitch'].append((int(m.group(2)), float(m.group(3)), float(m.group(4)), int(m.group(5)), parts))
            continue
        m = R_WAIT.search(line)
        if m:
            d['wait_game'].append(parse_pairs(m.group('game')))
            for k, v in zip(('swapwindow', 'render_idle', 'reads_kb', 'storage_kb'), m.groups()[2:]):
                d[k].append(float(v))
            continue
        m = R_PRESENT.search(line)
        if m:
            for k, v in zip(('slot_wait', 'gpu_wait', 'blit_swap'), m.groups()[1:]):
                d[k].append(float(v))
    d['_race'] = race
    d['_start'] = start
    return d


def q(vals, p):
    s = sorted(vals)
    return s[min(len(s) - 1, max(0, int(round(p * (len(s) - 1)))))]


def stat(vals):
    if not vals:
        return None
    return statistics.median(vals), q(vals, 0.1), q(vals, 0.9)


def fmt(t, unit=''):
    return '-' if t is None else f'{t[0]:.1f}{unit} (p10 {t[1]:.1f}, p90 {t[2]:.1f})'


def emulated(d):
    fps = stat(d['fps'])
    soft = any('software GPU' in t for t in d['threads'])
    return soft or (fps is not None and fps[0] < 5)


def biggest_cause(parts):
    if not parts:
        return '?'
    k = max(parts, key=parts.get)
    return f'{k} {parts[k]:.0f} ms'


def summary(path, d):
    n = len(d['fps'])
    print(f'## {path}\n')
    print(f'{n} PERF intervals of 120 frames from frame {d["_start"]}' + (f' (race detected at frame {d["_race"]})' if d['_race'] else '') + '.')
    if emulated(d):
        print('\n**Emulated run** (software GPU or under 5 fps): use it for correctness and draw counts only, '
              'not for timing (core/cost-model.md in the r36s-port-perf skill).')
    print('\n| metric | median (p10, p90) |\n|---|---|')
    for k, label, unit in (('fps', 'fps', ''), ('wall', 'wall ms/frame', ''), ('cpu', 'game-thread CPU ms/frame', ''),
                           ('draws', 'draws/frame', ''), ('driver', 'GL driver CPU ms/frame (presenting thread)', ''),
                           ('swapwindow', 'render thread SwapWindow ms/frame', ''), ('render_idle', 'render thread idle ms/frame', ''),
                           ('slot_wait', 'render waited for a free buffer ms/frame', ''), ('gpu_wait', 'presenter waited for GPU ms/frame', ''),
                           ('majflt', 'major faults/frame', ''), ('swap', 'swap used MB', ''), ('avail', 'MemAvailable MB', ''),
                           ('rss', 'RSS MB', ''), ('tex_gl', 'GL textures MB', ''), ('storage_kb', 'storage reads KB/frame', ''),
                           ('temp', 'cpu temperature C', ''), ('mhz', 'cpu0 MHz', '')):
        if d[k] and any(d[k]):          # all-zero: not available on this system (e.g. temperature in QEMU)
            print(f'| {label} | {fmt(stat(d[k]), unit)} |')
    if d['wait_game']:
        agg = collections.defaultdict(list)
        for w in d['wait_game']:
            for k, v in w.items():
                agg[k].append(v)
        top = sorted(((statistics.median(v), k) for k, v in agg.items()), reverse=True)[:6]
        print('\nGame-thread waits (median ms/frame): ' + ', '.join(f'{k} {v:.1f}' for v, k in top))
    h = d['hitch']
    print(f'\nHitches (frames > 50 ms and 1.6x the average): {len(h)}')
    if h:
        causes = collections.Counter(max(p, key=p.get) for *_, p in h if p)
        print('Largest component per hitch: ' + ', '.join(f'{k} x{v}' for k, v in causes.most_common(6)))
        for fr, ms, avg, dr, p in sorted(h, key=lambda x: -x[1])[:5]:
            print(f'- frame {fr}: {ms:.0f} ms (avg {avg:.0f}), {dr} draws; largest: {biggest_cause(p)}')
    warn = []
    if d['majflt'] and max(d['majflt']) > 0.05:
        warn.append(f'major faults up to {max(d["majflt"]):.2f}/frame: pages read back from storage (swap or evicted code/data); see playbooks/memory-and-swap.md in the skill')
    if d['swap'] and max(d['swap']) > 0:
        warn.append(f'swap in use up to {max(d["swap"]):.0f} MB')
    if d['temp'] and max(d['temp']) >= 80:
        warn.append(f'cpu at {max(d["temp"]):.0f} C: check for thermal throttling (cpu0 MHz) before comparing runs')
    if warn:
        print('\nWarnings:\n' + '\n'.join('- ' + w for w in warn))
    print()


def compare(pa, a, pb, b):
    print(f'## A = {pa}  vs  B = {pb}\n')
    if emulated(a) or emulated(b):
        print('**At least one run is emulated**: timing deltas are not R36S deltas.\n')
    print('| metric | A median | B median | B - A | A p10-p90 | B p10-p90 | verdict |\n|---|---:|---:|---:|---|---|---|')
    for k, label, better in (('fps', 'fps', 1), ('wall', 'wall ms/frame', -1), ('cpu', 'game-thread CPU ms/frame', -1),
                             ('draws', 'draws/frame', -1), ('driver', 'GL driver CPU ms/frame', -1), ('swapwindow', 'SwapWindow ms/frame', -1),
                             ('majflt', 'major faults/frame', -1), ('swap', 'swap MB', -1), ('rss', 'RSS MB', -1), ('temp', 'temperature C', -1)):
        sa, sb = stat(a[k]), stat(b[k])
        if not sa or not sb or not (any(a[k]) or any(b[k])):
            continue
        delta = sb[0] - sa[0]
        spread = max(sa[2] - sa[1], sb[2] - sb[1]) / 2
        if abs(delta) <= spread:
            verdict = 'within spread'
        else:
            verdict = 'better' if delta * better > 0 else 'worse'
        print(f'| {label} | {sa[0]:.2f} | {sb[0]:.2f} | {delta:+.2f} | {sa[1]:.1f}-{sa[2]:.1f} | {sb[1]:.1f}-{sb[2]:.1f} | {verdict} |')
    print(f'\nHitches: A {len(a["hitch"])}, B {len(b["hitch"])}. Intervals: A {len(a["fps"])}, B {len(b["fps"])} '
          '(fewer than ~10 per side is thin evidence; repeat runs and compare medians of runs).')


def main():
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')   # Windows consoles default to cp1252
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('mode', choices=('summary', 'compare'))
    ap.add_argument('logs', nargs='+')
    ap.add_argument('--from-frame', default='0', help="first frame to count, or 'race' (from the profiler's race detection)")
    a = ap.parse_args()
    if a.mode == 'summary':
        for p in a.logs:
            summary(p, parse(p, a.from_frame))
    else:
        if len(a.logs) != 2:
            ap.error('compare takes two logs')
        compare(a.logs[0], parse(a.logs[0], a.from_frame), a.logs[1], parse(a.logs[1], a.from_frame))


if __name__ == '__main__':
    main()
