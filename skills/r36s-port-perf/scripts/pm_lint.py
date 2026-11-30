#!/usr/bin/env python3
"""Check a port against PortMaster's packaging rules before installing or submitting it.

  pm_lint.py PORT_FOLDER [--json]

PORT_FOLDER is the submission layout (PortMaster-New ports/<portdir>/): port.json, README.md, screenshot,
gameinfo.xml, "Port Name.sh" and the inner <portdir>/ directory. A release zip made by pm_package.py
can be checked too (it is extracted to a temporary folder first).

ERRORS mirror what PortMaster's CI (tools/build_release.py --do-check) rejects, plus rules from its
AGENTS.md that CI does not automate: name_cleaner, required files, inner directory, port.json name,
genres, files >= 90 MB without .part chunks, CRLF in .sh/.gptk, licenses in subfolders, bundled system
libraries, screenshot size, gameinfo.xml path.
WARNINGS are review risks: launcher structure (control.txt, get_controls, $GPTOKEYB, pm_finish), raw
sudo, trap/pkill, system tweaks (governors, swap, drop_caches, THP, sysctl), hard-coded /roms, verbose
launchers, port.json fields that usually need filling.
Exit status: 2 errors, 1 warnings only, 0 clean. Stdlib only. Name uniqueness against other ports is
not checked here (run build_release.py --do-check in a PortMaster-New checkout).
"""
import argparse
import json
import os
import re
import struct
import sys
import tempfile
import xml.etree.ElementTree as ET
import zipfile

GENRES = {'action', 'adventure', 'arcade', 'casino/card', 'fps', 'platformer', 'puzzle', 'racing', 'rhythm',
          'rpg', 'simulation', 'sports', 'strategy', 'visual novel', 'other'}
ATTR_KEYS = {'title', 'desc', 'desc_md', 'inst', 'inst_md', 'genres', 'porter', 'image', 'rtr', 'exp', 'runtime',
             'min_glibc', 'reqs', 'arch'}
ARCHES = {'aarch64', 'armhf', 'x86_64', 'x86'}
LARGEST = 90 * 1024 * 1024
FORBIDDEN_LIBS = re.compile(r'^(libSDL2[-.]|libc\.so|libstdc\+\+\.so|libpthread\.so|librt\.so|libGL\.so|libGLX|'
                            r'libEGL\.so|libGLESv[12]|libgbm\.so|libdrm\.so|libmali|libvulkan\.so|libm\.so|libdl\.so)')
TWEAKS = [(r'scaling_governor|devfreq/.*/governor', 'changes CPU/GPU governors'),
          (r'\bswapon\b|\bmkswap\b', 'creates or enables swap'),
          (r'drop_caches', 'drops the page cache'),
          (r'transparent_hugepage', 'changes transparent huge pages'),
          (r'\bsysctl\b|/proc/sys/', 'changes kernel settings')]


def name_cleaner(text):
    temp = re.sub(r'[^a-zA-Z0-9 _\-\.]+', '', text.strip().lower())
    return re.sub(r'[ \.]+', '.', temp)


def image_size(path):
    with open(path, 'rb') as f:
        head = f.read(32)
        if head[:8] == b'\x89PNG\r\n\x1a\n':
            return struct.unpack('>II', head[16:24])
        if head[:2] != b'\xff\xd8':
            return None
        f.seek(2)
        while True:
            b = f.read(1)
            while b and b != b'\xff':
                b = f.read(1)
            while b == b'\xff':
                b = f.read(1)
            if not b:
                return None
            marker = b[0]
            if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7:
                continue
            seg = f.read(2)
            if len(seg) < 2:
                return None
            length = struct.unpack('>H', seg)[0]
            if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                h, w = struct.unpack('>xHH', f.read(5))
                return w, h
            f.seek(length - 2, 1)


def lint(root):
    errors, warnings = [], []
    E, W = errors.append, warnings.append
    portdir = os.path.basename(os.path.normpath(root))
    if name_cleaner(portdir) != portdir:
        E(f'port directory "{portdir}" is not clean: PortMaster expects "{name_cleaner(portdir)}"')
    if not re.match(r'^[a-z0-9]', portdir):
        E('port directory must start with a lowercase letter or a digit')
    entries = [e for e in os.listdir(root) if e not in ('.git', '.DS_Store', '.gitignore') and not e.startswith('._')]
    scripts = [e for e in entries if e.endswith('.sh') and os.path.isfile(os.path.join(root, e))]
    dirs = [e for e in entries if os.path.isdir(os.path.join(root, e))]
    lower = {e.lower(): e for e in entries}
    for req, label in (('port.json', 'port.json'), ('readme.md', 'README.md'), ('gameinfo.xml', 'gameinfo.xml')):
        if req not in lower:
            E(f'missing {label}')
    shots = [e for e in entries if re.fullmatch(r'screenshot\.(png|jpg)', e, re.I)]
    if not shots:
        E('missing screenshot.png|jpg')
    if len(scripts) != 1:
        E(f'expected exactly one launcher .sh at the top level, found {scripts or "none"}')
    if portdir not in dirs:
        E(f'no inner port directory named "{portdir}" (it must match the outer folder)')
    for d in dirs:
        if d != portdir:
            E(f'unexpected directory "{d}" at the top level')
    for e in entries:
        if e not in scripts and e not in dirs and e.lower() not in ('port.json', 'readme.md', 'gameinfo.xml') and \
                not re.fullmatch(r'(screenshot|cover(\.[\w-]+)?)\.(png|jpg)', e, re.I):
            W(f'unknown top-level file "{e}" (CI warns)')
    script = scripts[0] if len(scripts) == 1 else None

    # port.json
    pj = None
    if 'port.json' in lower:
        try:
            with open(os.path.join(root, lower['port.json']), encoding='utf-8') as f:
                pj = json.load(f)
        except Exception as ex:
            E(f'port.json does not parse: {ex}')
    if isinstance(pj, dict):
        if pj.get('name') != portdir + '.zip':
            E(f'port.json name is {pj.get("name")!r}; it must be "{portdir}.zip"')
        items = pj.get('items') or []
        norm = [str(i).rstrip('/') for i in items]
        if script and script not in norm:
            E(f'port.json items does not list the launcher "{script}"')
        if portdir not in norm:
            E(f'port.json items does not list "{portdir}/"')
        for i in items + (pj.get('items_opt') or []):
            if str(i).startswith(('/', '../')) or '/../' in str(i) or not str(i):
                E(f'port.json items has a bad entry {i!r}')
        attr = pj.get('attr') or {}
        extra = set(attr) - ATTR_KEYS
        if extra:
            W(f'port.json attr keys PortMaster drops: {sorted(extra)}')
        extra_root = set(pj) - {'version', 'name', 'items', 'items_opt', 'attr'}
        if extra_root:
            W(f'port.json root keys PortMaster drops: {sorted(extra_root)}')
        for g in attr.get('genres') or []:
            if str(g).casefold() not in GENRES:
                E(f'genre {g!r} is not one of {sorted(GENRES)}')
        if not attr.get('genres'):
            W('no genres')
        if not attr.get('porter'):
            W('attr.porter is empty: credit the porter(s)')
        for k in ('title', 'desc', 'inst'):
            if not attr.get(k):
                W(f'attr.{k} is empty')
        if attr.get('rtr', False) is not False and (attr.get('inst') or '').strip().lower() not in ('', 'ready to run.'):
            W('rtr is true but inst asks the player to do something: commercial ports need rtr false')
        rt = attr.get('runtime')
        if rt not in (None, [], '', 'blank') and not isinstance(rt, (list, str)):
            E('attr.runtime must be a list of runtime keys (or empty)')
        if not rt and not attr.get('arch'):
            E('attr.arch is empty and no runtime is set')
        for a in attr.get('arch') or []:
            if a not in ARCHES:
                W(f'unusual arch {a!r} (expected one of {sorted(ARCHES)})')

    # gameinfo.xml
    if 'gameinfo.xml' in lower:
        try:
            tree = ET.parse(os.path.join(root, lower['gameinfo.xml']))
            game = tree.getroot().find('game')
            if game is None:
                E('gameinfo.xml has no <game>')
            else:
                path = (game.findtext('path') or '').strip()
                if script and path != './' + script:
                    E(f'gameinfo.xml <path> is {path!r}; it must be "./{script}"')
                for k in ('name', 'desc'):
                    if not (game.findtext(k) or '').strip():
                        W(f'gameinfo.xml <{k}> is empty')
                img = (game.findtext('image') or '').strip()
                if img and not os.path.exists(os.path.join(root, img.lstrip('./'))) and \
                        not os.path.exists(os.path.join(root, os.path.basename(img))):
                    W(f'gameinfo.xml <image> {img!r} is not in the port folder (the release build adds it inside the port directory)')
        except ET.ParseError as ex:
            E(f'gameinfo.xml does not parse: {ex}')

    for s in shots:
        size = image_size(os.path.join(root, s))
        if size != (640, 480):
            E(f'{s} is {size[0]}x{size[1] if size else "?"} ; it must be 640x480' if size else f'{s}: cannot read its size')

    # README
    if 'readme.md' in lower:
        with open(os.path.join(root, lower['readme.md']), encoding='utf-8', errors='replace') as f:
            rd = f.read()
        if not re.search(r'thank', rd, re.I):
            W('README.md does not thank the developer/creator (required by the packaging page)')
        if '## Controls' not in rd:
            W('README.md has no "## Controls" section')

    # files: sizes, line endings, licenses, bundled libs
    inner = os.path.join(root, portdir)
    parts = set()
    for dp, dn, fn in os.walk(root):
        dn[:] = [d for d in dn if d != '.git']
        for f in fn:
            p = os.path.join(dp, f)
            rel = os.path.relpath(p, root).replace(os.sep, '/')
            if f == '.gitkeep':
                E(f'{rel}: no .gitkeep files')
            m = re.match(r'(.+)\.part\.\d{3}$', f)
            if m:
                parts.add(os.path.join(dp, m.group(1)))
            elif os.path.getsize(p) >= LARGEST:
                E(f'{rel} is {os.path.getsize(p) / 2**20:.0f} MB: files of 90 MB or more must be split with tools/build_data.py')
            if f.endswith(('.sh', '.gptk', '.txt', '.cfg')):
                with open(p, 'rb') as fh:
                    data = fh.read(1 << 20)
                if b'\r\n' in data and f.endswith(('.sh', '.gptk')):
                    E(f'{rel}: CRLF line endings (black screen and no log on the device)')
            if FORBIDDEN_LIBS.match(f) and '/libs' in '/' + rel:
                E(f'{rel}: never bundle SDL2, libc/libstdc++, GL/EGL/GLES, drm/gbm or GPU drivers')
    lic = os.path.join(inner, 'licenses')
    if os.path.isdir(inner):
        if not os.path.isdir(lic):
            E(f'missing {portdir}/licenses/ (one LICENSE.<component>.txt per bundled component)')
        else:
            for e in os.listdir(lic):
                if os.path.isdir(os.path.join(lic, e)):
                    E(f'{portdir}/licenses/{e}: licenses must be flat, no subfolders')
                elif not re.fullmatch(r'LICENSE\.[\w.+-]+\.txt', e):
                    W(f'{portdir}/licenses/{e}: expected LICENSE.<component>.txt')
        if os.path.isdir(os.path.join(inner, 'libs')):
            W(f'{portdir}/libs/: PortMaster expects libs.${{DEVICE_ARCH}} (e.g. libs.aarch64)')
        if os.path.isdir(os.path.join(inner, portdir)):
            E(f'nested duplicate folder {portdir}/{portdir}/')

    # launcher
    if script:
        with open(os.path.join(root, script), encoding='utf-8', errors='replace') as f:
            sh = f.read()
        code = [l for l in sh.splitlines() if l.strip() and not l.strip().startswith('#')]
        for pat, msg in ((r'control\.txt', 'does not source $controlfolder/control.txt'),
                         (r'\bget_controls\b', 'does not call get_controls'),
                         (r'\$GPTOKEYB|\$\{GPTOKEYB\}', 'does not start $GPTOKEYB (the exit hotkey / kill switch)'),
                         (r'\bpm_finish\b', 'does not end with pm_finish'),
                         (r'log\.txt', 'does not log to $GAMEDIR/log.txt'),
                         (r'\$directory', 'does not build GAMEDIR from $directory')):
            if not re.search(pat, sh):
                W(f'{script} {msg}')
        if re.search(r'^\s*(?!#).*(?<![\w$])sudo\b', sh, re.M):
            W(f'{script} uses sudo: use $ESUDO')
        if re.search(r'^\s*trap\b', sh, re.M):
            W(f'{script} uses trap: pm_finish and EmulationStation handle cleanup')
        if re.search(r'pkill|killall', sh):
            W(f'{script} kills processes itself: let pm_finish do it')
        if re.search(r'export\s+DEVICE_ARCH=', sh):
            W(f'{script} exports DEVICE_ARCH: control.txt sets it')
        if re.search(r'(?<![\w$/])/roms/', '\n'.join(l for l in code if 'controlfolder=' not in l)):
            W(f'{script} hard-codes /roms: use $directory (scripts must be CFW-agnostic)')
        for pat, msg in TWEAKS:
            if re.search(pat, sh):
                W(f'{script} {msg}: not part of PortMaster templates; expect review questions, keep it opt-in')
        if len(code) > 80:
            W(f'{script} has {len(code)} code lines: comparable native ports are ~30-50; verbose launchers are the top rejection reason')
    return errors, warnings


def main():
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('port')
    ap.add_argument('--json', action='store_true')
    a = ap.parse_args()
    root = a.port
    tmp = None
    if root.endswith('.zip'):
        tmp = tempfile.TemporaryDirectory()
        with zipfile.ZipFile(root) as z:
            z.extractall(tmp.name)
        stem = os.path.basename(root)[:-4]
        root = os.path.join(tmp.name, '_port', stem)
        os.makedirs(root)
        for e in os.listdir(tmp.name):
            if e != '_port':
                os.replace(os.path.join(tmp.name, e), os.path.join(root, e))
        inner = os.path.join(root, stem)
        for meta in ('port.json', 'gameinfo.xml', 'screenshot.png', 'screenshot.jpg', 'cover.png', 'cover.jpg', 'README.md', stem + '.md'):
            src = os.path.join(inner, meta)
            if os.path.exists(src):
                os.replace(src, os.path.join(root, 'README.md' if meta == stem + '.md' else meta))
    if not os.path.isdir(root):
        sys.exit(f'{root}: not a folder')
    errors, warnings = lint(root)
    if a.json:
        json.dump({'errors': errors, 'warnings': warnings}, sys.stdout, indent=1)
    else:
        for e in errors:
            print('ERROR  ', e)
        for w in warnings:
            print('warning', w)
        print(f'{a.port}: {len(errors)} errors, {len(warnings)} warnings')
    sys.exit(2 if errors else 1 if warnings else 0)


if __name__ == '__main__':
    main()
