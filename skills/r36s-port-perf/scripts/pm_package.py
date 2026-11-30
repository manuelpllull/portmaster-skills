#!/usr/bin/env python3
"""Build a PortMaster release zip from a port folder, and install it on an R36S (or similar).

  pm_package.py zip PORT_FOLDER [--out DIR]
      PORT_FOLDER is the submission layout (see pm_lint.py). Writes DIR/<portdir>.zip the way PortMaster's
      release build lays it out: "Port Name.sh" at the root, and <portdir>/ holding the port files plus
      port.json, gameinfo.xml, screenshot, cover and README (as <portdir>.md). Files split into
      <name>.part.NNN chunks (tools/build_data.py) are joined back. Run pm_lint.py first.

  pm_package.py install ZIP --to ROOT   [--mode autoinstall|manual] [--cfw arkos|darkos|amberelec|rocknix|knulli|muos]
  pm_package.py install ZIP --ssh USER@HOST [--mode ...] [--cfw ...] [--remote-root PATH] [--dry-run]
      --to ROOT: the mounted SD card's ROMs partition (EASYROMS on ArkOS/dArkOS, e.g. F:\\), or any folder
      that maps to /roms. --ssh: copies over scp using the user's own SSH setup (keys/agent); no password is
      handled here.
      autoinstall (default): the zip goes, unextracted, into ports/autoinstall/; PortMaster installs it the
      next time it is opened. manual: the zip is extracted into ports/ (use when the device has no
      PortMaster yet). Game data is never touched: the player copies it into ports/<portdir>/gamedata/.
      Nothing on the device is deleted; files of the port are overwritten.

Stdlib only (scp/ssh must be on PATH for --ssh).
"""
import argparse
import os
import re
import shlex
import shutil
import subprocess
import sys
import zipfile

REMOTE_PORTS = {'arkos': '/roms/ports', 'darkos': '/roms/ports', 'amberelec': '/roms/ports', 'rocknix': '/roms/ports',
                'knulli': '/userdata/roms/ports', 'muos': '/mnt/mmc/ports'}
LOCAL_PORTS = {'arkos': 'ports', 'darkos': 'ports', 'amberelec': 'ports', 'rocknix': 'ports', 'knulli': 'ports',
               'muos': 'ports'}
META = re.compile(r'^(port\.json|gameinfo\.xml|readme\.md|(screenshot|cover(\.[\w-]+)?)\.(png|jpg))$', re.I)


def build_zip(folder, outdir):
    folder = os.path.normpath(folder)
    portdir = os.path.basename(folder)
    inner = os.path.join(folder, portdir)
    if not os.path.isdir(inner):
        sys.exit(f'{folder}: no inner "{portdir}/" directory (submission layout expected)')
    scripts = [e for e in os.listdir(folder) if e.endswith('.sh')]
    if len(scripts) != 1:
        sys.exit(f'{folder}: expected one launcher .sh, found {scripts}')
    os.makedirs(outdir, exist_ok=True)
    out = os.path.join(outdir, portdir + '.zip')

    def add(z, src, arc, mode):
        zi = zipfile.ZipInfo.from_file(src, arc)
        zi.external_attr = (mode & 0xFFFF) << 16
        zi.compress_type = zipfile.ZIP_DEFLATED
        with open(src, 'rb') as f, z.open(zi, 'w', force_zip64=True) as w:
            shutil.copyfileobj(f, w, 1 << 20)

    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED, allowZip64=True) as z:
        add(z, os.path.join(folder, scripts[0]), scripts[0], 0o100755)
        chunks = {}
        for dp, dn, fn in os.walk(inner):
            dn[:] = [d for d in dn if d != '.git']
            for f in sorted(fn):
                if f in ('.gitignore', '.DS_Store', '.gitkeep') or f.startswith('._'):
                    continue
                src = os.path.join(dp, f)
                rel = os.path.relpath(src, folder).replace(os.sep, '/')
                m = re.match(r'(.+)\.part\.(\d{3})$', f)
                if m:
                    chunks.setdefault(os.path.join(dp, m.group(1)), []).append(src)
                    continue
                exe = f.endswith(('.sh', '.aarch64', '.armhf', '.x86_64')) or os.access(src, os.X_OK) and '.' not in f
                add(z, src, rel, 0o100755 if exe else 0o100644)
        for base, parts in chunks.items():
            rel = os.path.relpath(base, folder).replace(os.sep, '/')
            zi = zipfile.ZipInfo(rel)
            zi.external_attr = 0o100755 << 16 if rel.endswith(('.aarch64', '.armhf', '.x86_64')) else 0o100644 << 16
            zi.compress_type = zipfile.ZIP_DEFLATED
            with z.open(zi, 'w', force_zip64=True) as w:
                for p in sorted(parts):
                    with open(p, 'rb') as f:
                        shutil.copyfileobj(f, w, 1 << 20)
        for e in os.listdir(folder):
            if META.match(e):
                arc = f'{portdir}/{portdir}.md' if e.lower() == 'readme.md' else f'{portdir}/{e}'
                add(z, os.path.join(folder, e), arc, 0o100644)
    print(f'wrote {out} ({os.path.getsize(out) / 2**20:.1f} MB)')
    return out


def install(a):
    if not zipfile.is_zipfile(a.zip):
        sys.exit(f'{a.zip}: not a zip')
    name = os.path.basename(a.zip)
    with zipfile.ZipFile(a.zip) as z:
        top = sorted({n.split('/')[0] for n in z.namelist()})
    print(f'{name}: top-level entries {top}')
    if a.to:
        ports = os.path.join(a.to, LOCAL_PORTS[a.cfw])
        if not os.path.isdir(a.to):
            sys.exit(f'{a.to}: not found (is the SD card mounted?)')
        if a.mode == 'autoinstall':
            dest = os.path.join(ports, 'autoinstall')
            os.makedirs(dest, exist_ok=True)
            shutil.copy2(a.zip, os.path.join(dest, name))
            print(f'copied to {dest}; open PortMaster on the device to install it')
        else:
            os.makedirs(ports, exist_ok=True)
            with zipfile.ZipFile(a.zip) as z:
                z.extractall(ports)
            print(f'extracted into {ports}; restart EmulationStation (or the device) to see it under Ports')
        print('flush and eject the card safely before removing it')
        return
    root = a.remote_root or REMOTE_PORTS[a.cfw]
    if a.mode == 'autoinstall':
        cmds = [['ssh', a.ssh, f'mkdir -p {shlex.quote(root + "/autoinstall")}'],
                ['scp', a.zip, f'{a.ssh}:{root}/autoinstall/{name}']]
        after = 'open PortMaster on the device to install it'
    else:
        tmp = f'/tmp/{name}'
        cmds = [['scp', a.zip, f'{a.ssh}:{tmp}'],
                ['ssh', a.ssh, f'cd {shlex.quote(root)} && unzip -o {shlex.quote(tmp)} && rm -f {shlex.quote(tmp)} && sync']]
        after = 'restart EmulationStation to see it under Ports'
    for c in cmds:
        print('$ ' + ' '.join(shlex.quote(x) for x in c))
        if not a.dry_run:
            r = subprocess.run(c)
            if r.returncode:
                sys.exit(f'failed: {c[0]} exited {r.returncode}')
    print(after)


def main():
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    z = sub.add_parser('zip')
    z.add_argument('folder')
    z.add_argument('--out', default='.')
    i = sub.add_parser('install')
    i.add_argument('zip')
    g = i.add_mutually_exclusive_group(required=True)
    g.add_argument('--to')
    g.add_argument('--ssh')
    i.add_argument('--mode', choices=('autoinstall', 'manual'), default='autoinstall')
    i.add_argument('--cfw', choices=sorted(REMOTE_PORTS), default='arkos')
    i.add_argument('--remote-root')
    i.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()
    if a.cmd == 'zip':
        build_zip(a.folder, a.out)
    else:
        install(a)


if __name__ == '__main__':
    main()
