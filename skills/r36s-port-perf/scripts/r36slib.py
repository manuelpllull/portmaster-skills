"""Shared readers for the r36s-port-perf scripts: ELF symbols, /proc maps, profiler samples.

Stdlib only, Python 3.8+. Imported by hot_layout.py and profile_report.py from the same folder.
"""
import bisect
import collections
import os
import struct
import sys


class Symbols:
    """FUNC symbols (with a size) of a 64-bit little-endian ELF: the unstripped build or its .debug file."""

    def __init__(self, path):
        with open(path, 'rb') as f:
            d = f.read()
        if d[:4] != b'\x7fELF' or d[4] != 2 or d[5] != 1:
            sys.exit(f'{path}: not a 64-bit little-endian ELF')
        self.path = path
        self.e_type = struct.unpack_from('<H', d, 16)[0]      # 2 EXEC (the ports: -fno-pie), 3 DYN (PIE)
        shoff = struct.unpack_from('<Q', d, 0x28)[0]
        shentsize, shnum, shstrndx = struct.unpack_from('<HHH', d, 0x3A)
        secs = [struct.unpack_from('<IIQQQQIIQQ', d, shoff + i * shentsize) for i in range(shnum)]
        names_off = secs[shstrndx][4]

        def sname(s):
            o = names_off + s[0]
            return d[o:d.index(b'\0', o)].decode('ascii', 'replace')

        by_name = {sname(s): s for s in secs}
        tab = by_name.get('.symtab') or by_name.get('.dynsym')
        if tab is None:
            sys.exit(f'{path}: no symbol table (use the unstripped binary or its .debug file)')
        text = by_name.get('.text')
        self.text_size = text[5] if text else 0
        strtab = secs[tab[6]]
        syms, self.markers = [], {}
        for i in range(tab[5] // 24):
            st_name, st_info, _, _, st_value, st_size = struct.unpack_from('<IBBHQQ', d, tab[4] + i * 24)
            o = strtab[4] + st_name
            name = d[o:d.index(b'\0', o)].decode('ascii', 'replace')
            if name.startswith('__nfs_hot_'):
                self.markers[name] = st_value
            if (st_info & 0xF) == 2 and st_size and st_value:
                syms.append((st_value, st_size, name))
        syms.sort()
        self.syms = syms
        self.starts = [s[0] for s in syms]

    def find(self, addr):
        """Index of the function containing addr, or -1."""
        i = bisect.bisect_right(self.starts, addr) - 1
        if i >= 0 and addr < self.syms[i][0] + self.syms[i][1]:
            return i
        return -1

    def name(self, i):
        return self.syms[i][2]

    def hot_block(self):
        lo, hi = self.markers.get('__nfs_hot_start'), self.markers.get('__nfs_hot_end')
        return (lo, hi) if lo is not None and hi is not None and hi > lo else None


class Maps:
    """A copy of /proc/self/maps (prof_maps.txt): which library or mapping an address belongs to."""

    def __init__(self, path):
        self.rows = []
        if not path:
            return
        with open(path) as f:
            for line in f:
                p = line.split()
                if len(p) < 5:
                    continue
                lo, hi = (int(x, 16) for x in p[0].split('-'))
                self.rows.append((lo, hi, int(p[2], 16), p[5] if len(p) > 5 else '[anon]'))
        self.rows.sort()
        self.starts = [r[0] for r in self.rows]

    def owner(self, addr):
        if not self.rows:
            return None
        i = bisect.bisect_right(self.starts, addr) - 1
        if i >= 0 and addr < self.rows[i][1]:
            return self.rows[i]
        return None

    def base_of(self, binary):
        """Load base of a PIE binary: lowest (start - offset) of the mappings named like it."""
        stem = os.path.basename(binary)
        if stem.endswith('.debug'):
            stem = stem[:-6]
        best = None
        for lo, _, off, path in self.rows:
            if os.path.basename(path) == stem or os.path.basename(path).startswith(stem.split('.')[0]):
                best = lo - off if best is None else min(best, lo - off)
        return best


def load_base(syms, maps, base_arg):
    if syms.e_type != 3:
        return 0
    if base_arg is not None:
        return base_arg
    b = maps.base_of(syms.path) if maps and maps.rows else None
    if b is None:
        sys.exit('PIE binary: pass --maps prof_maps.txt or --base')
    return b


def read_samples(path, tid_sel='top'):
    """prof_samples.txt lines '<pc hex> <tid>'. tid_sel: 'top' (most sampled), 'all' or a number.
    Returns (pcs, Counter of tids, chosen tid or None)."""
    rows = []
    with open(path) as f:
        for line in f:
            p = line.split()
            if not p:
                continue
            try:
                rows.append((int(p[0], 16), int(p[1]) if len(p) > 1 else 0))
            except ValueError:
                continue
    if not rows:
        sys.exit(f'{path}: no samples')
    tids = collections.Counter(t for _, t in rows)
    chosen = None if tid_sel == 'all' else (tids.most_common(1)[0][0] if tid_sel == 'top' else int(tid_sel))
    return [pc for pc, t in rows if chosen is None or t == chosen], tids, chosen


def read_stacks(path):
    """prof_wall.txt: one wall-clock sample per line, hex return addresses innermost first (0 = none)."""
    out = []
    with open(path) as f:
        for line in f:
            frames = [int(x, 16) for x in line.split() if x not in ('0',)]
            if frames:
                out.append(frames)
    if not out:
        sys.exit(f'{path}: no stacks')
    return out


def label(addr, syms, base, maps):
    """Function name for an address of the binary, else '[library]' from the maps, else '[unknown]'."""
    i = syms.find(addr - base)
    if i >= 0:
        return syms.name(i)
    m = maps.owner(addr) if maps else None
    if m:
        return '[' + os.path.basename(m[3]) + ']'
    return '[unknown]'
