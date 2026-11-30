# Port profiles

A profile holds what's specific to one port:
- its stack and toolchain;
- where its time goes, with unit costs;
- key functions and addresses;
- its switches and logs;
- what's done, open and dropped;
- where its backlog lives.

The core and the playbooks stay generic. **Read the profile of the port you're in before anything else,
then read the port's own backlog**: profiles are snapshots, and the backlog is current.

## Which port am I in?

| Port | Repo (user's machine) | Recognise it by | Profile |
|---|---|---|---|
| NFS Underground 2 (pcrecomp, PC exe) | `E:\projects\nfsu2-recompiled-r36s` | `config/exe_variants.txt` mentions `SPEED2.EXE`; `NFSU2_*` toggles; `docs/R36S_OPTIMISATION_BACKLOG.md` | [nfsu2.md](nfsu2.md) + [nfs-pcrecomp-runtime.md](nfs-pcrecomp-runtime.md) |
| NFS Most Wanted (pcrecomp, PC exe + d3dx9_26) | `E:\projects\nfsmwpc-recompiled-r36s` | `NFSMW_*` toggles; `scripts/match_funcs.py`; `docs/R36S_OPTIMISATION_BACKLOG.md` | [nfsmw.md](nfsmw.md) + [nfs-pcrecomp-runtime.md](nfs-pcrecomp-runtime.md) |
| Burnout 3: Takedown, "Takedawn" (xboxrecomp, Xbox XBE) | `E:\projects\takedawn-r36s` | `regen.sh`, `ports/r36s/OPTIMIZATIONS.md`, `RECOMP_*` switches, NV2A GLES backend | [burnout3-takedawn.md](burnout3-takedawn.md) |
| Burnout 3: Takedown, PS2 (ps2-port-engine static recomp) | `E:\projects\burnout3-r36s` | `engine/` submodule (ps2-port-engine), `games/burnout3/port/r36s/`, `PS2HOST_*` switches | [burnout3-ps2.md](burnout3-ps2.md) |
| Anything else | — | — | create one from [_template.md](_template.md) (workflows/onboard-port.md) |

## Related non-R36S source of lessons

`E:\projects\pessoal-nfsu2-psp-beta`: the native NFSU2 PSP port (engine-owning). Its lessons are in `psp/`.
