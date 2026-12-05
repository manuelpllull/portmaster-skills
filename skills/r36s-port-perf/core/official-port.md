# Can this be an official PortMaster port?

Source: the PortMaster crew's content rules as collected in *Complete PortMaster Porting Reference*
(revision 2026-12-04, Part 0 and §2.6, supplied by the user at `C:\Users\Manuel\Downloads\portmaster-ai-complete-reference.md`).
Its rules are numbered below as **R1–R22**. That document is a secondary reference, not the crew's own text:
re-check it against the PortMaster Discord and AGENTS.md before a submission. Snapshot 2026-12-05.

## This never stops development

The assessment answers one question: **would PortMaster accept this port into PortMaster-New (or
multiverse) as it stands?** It does not decide whether the user may work on the port, and it is not legal advice.

- Run it **only when the user asks** whether a port can be official, or before a submission they asked for.
- A "no" never blocks other work: keep diagnosing, optimising, packaging and installing on the user's
  own devices. Don't add eligibility warnings to unrelated answers.
- Say what would have to change for a "yes", and leave the choice to the user.

## Check 0: is it PortMaster or "a portmaster"?

In R36S communities "a portmaster" means any port launched from the Ports menu. Confirm the user means
the reviewed PortMaster library. A port only for their own device needs no packaging rules, but the
content rules (A–D) still apply to anything they share.

## Checks

Answer each from evidence in the repo (build scripts, profile Stack section, package folder, git history).
Mark what you can't settle as **unknown** and say what would settle it.

### A. Where the code and data come from (R1–R16)

**The main principle: never ship the game's data, never fetch it or link to it, never break DRM.**

| Source | Rule | Verdict |
|---|---|---|
| Game data, disc images, ROMs, BIOS, console keys in the zip | R1, R4 | **Blocker** |
| Assets extracted from the game and redistributed (textures, audio, fonts) | R1 | **Blocker** |
| Open-source games, games whose owner released the source, clean-room reimplementations | R12 | Accepted |
| **Static recompilation, prebuilt**: the zip contains a native binary translated from the game (even if the recompiler is open source) | R13 | **Blocker** |
| Static recompilation, **on device**: the zip has only the translator and runs it on the player's own copy at first launch | R13 | Accepted |
| Recompile or translate **on a PC** and hand out the result, or ship a desktop tool for it | R13 | **Blocker**: PortMaster hands out no desktop apps (2026-12) |
| Decompilation, **vetted** (public for years, known authors, never taken down, team agrees) | R14 | Accepted, but goes to **multiverse**, not the main repo |
| New or unvetted decomp, or a fork of another team's decomp | R14, R15 | **Blocker** |
| Decomp or recomp of a Nintendo, Capcom, Take-Two or other actively marketed brand | R8 | Multiverse at best; ask the crew first |

Calibration from the reference: a recomp port whose zip carried a prebuilt ARM64 binary was rejected
three times over, and the fact that it extracted the player's disc on the device didn't help. Extracting
files on the device is not translating code on the device.

### B. Leaks (R15)
Anything built from leaked source or leaked builds, however small, is a **hard no**. Never build from it or
mention it. Public debug symbols from a released build are not a leak; unreleased source or prototype builds are.

### C. AI use (Discord rule 9; R15, R16)
**Using AI is not a hard no.** Discord rule 9: AI is welcome as a tool; the rule is against low effort.
- **Fine, with conditions:** AI helped write or debug the port, runtime, renderer or launcher. It is disclosed
  in the PR, and the porter can explain it, understands it and has tested it. Judge the work on quality.
- **Hard no:** AI-generated decomps (rule 9: never accepted). So are unreviewed, undisclosed AI submissions.
- **Not a decomp:** output of a deterministic recompiler or lifter, even if AI helped write that tool.
- **Unknown, ask the crew:** R15 in the reference also lists AI-generated *recomps*, and ports made by running
  someone else's decomp or recomp through an AI. A recomp whose surrounding code is mostly AI-written may or
  may not fall under that. Quote R15 and don't decide it either way.
- **Check upstream's AI policy (R16)** before building on their work.
- Help draft or polish, but don't write the user's replies to reviewers for them to paste back.

### D. Legal copies, DRM and store (R2–R7)
- **Name exactly one legitimate source** in `port.json` `inst`, the README and the testing thread
  (e.g. "Copy the files from your GOG copy to ports/x/gamedata/"). Never mention abandonware, ROM sites or
  "you can find it online" (R3, R5).
- Fill `store` (a list of `{name, gameurl, developerurl}` objects, not URL strings) while the game is sold (R5; §2.6).
- **No DRM workarounds:** no removed checks, no emulator swapped in for `steam_api`, no cracks, no-CD
  executables, or prod.keys or decryption (R4). Deleting an unused, only-`dlopen`ed `libsteam_api.so` from a
  DRM-free build is the one reference-approved case.
- **Version must be buyable (R6):** if only an old version works and the same game is still sold, it's not accepted.
- **Off-sale games (R7)** go to the main repo after the crew's waiting period. Recent delistings, decomps and
  disputed cases go to multiverse (R8).
- **Taken down before (R9):** never re-add it, renamed or not.

**A no-CD crack or any circumvention rules the port out (R4): Not eligible, a hard no.** This applies
whether the port ships it, requires the player to have it, or does the same job in its own code. Always check
this; "needs your own copy" and a hash check do not settle it. Look for:
- the executable the port pins (SHA-256, size): notes calling it unpacked, unprotected, fixed or no-CD, an
  emptied or oddly named section, or a hash that a store or patched retail install would not produce;
- code, patches or stubs that skip, fake or satisfy a disc, licence, serial, online or store check (a marker file
  the game reads to skip the check, a faked drive type or volume label, a patched-out branch, a replacement DLL);
- search the source for `disc check`, `no-cd`, `crack`, `SafeDisc`, `SecuROM`, `DRM`, `unpacked`, `GetDriveType`.

State what the code shows and what is inferred. Never say where to get such a file or how to make one.

### E. Identity of original games (R10, R11)
Mechanics and genre may match another game. Name, logo, characters, art, music, sound effects, interface
text and screen layout may not. Title, README, `port.json` and `gameinfo.xml` may mention another game only
as "Inspired by <game>".

### F. Apps and tools (R17–R22), only if the port is a utility
Tools run as root on most CFWs, so these rules are stricter:
- Write only to the port's own folder (and the paths bound with `bind_directories`/`bind_files`) (R17).
- No permanent CFW changes: no services, autostart, cron, udev, kernel modules, or replaced system files (R18).
- Runtime changes (governor, swap, compositor setting) are made at launch and undone on every exit path
  (`trap ... EXIT INT TERM HUP`) (R19). Overlays over CFW files need the crew's agreement first.
- No self-updating and no downloads of code (R20).
- Don't guess at firmware internals: use `control.txt`, `funcs.txt`, `device_info.txt` (R21).
- The README states every system path, setting or service touched, and how to undo it (R22).

### G. Packaging and testing (fixable, not eligibility)
Report these separately from A–F:
- **Testing:** the port must have run on real devices across several CFWs. Single-device testing gets it
  rejected (AGENTS.md; reference calibration). Never present it as tested on a device it hasn't run on.
- `pm_lint.py` with 0 errors; the Authorship & Testing checkbox in the PR must be true.
- **No symlinks** anywhere in the package (`find <package> -type l` empty); bundled `.so` files flattened
  to the SONAME the binary requests.
- **Screenshots** are real captures from the device or build, never generated or substituted (§2.6).
- Licences in `licenses/`; permission from the developer as an image is fine.
- Size checked against upstream's own release; files ≥ 90 MB split.
- README and testing thread match the controls in the `.ini`.

## Recomps: a prebuilt binary or a PC build is fixable

Failing R13 today is a **blocker with a fix**, never a hard no: ship the translator and everything it needs, and
produce the native code on the device from the player's own copy at first launch. Whether a given handheld can
do it is an engineering question to **measure**, not to assume either way. For an R36S (core/hardware.md:
4x Cortex-A35 in-order, ~550-650 MB usable RAM):
- **What must run on the device:** extraction, analysis, translation, then compiling and linking, all shipped in
  the port. No downloads (R20), no PC step.
- **The usual wall is the C++ compiler**, not the translation. Burnout 3 PS2 lifts to ~57 MB of C++; the NFS
  builds take ~30 minutes on a 12-core PC. On the R36S expect hours and a real out-of-memory risk (an estimate,
  not measured).
- **Cheapest test:** compile the largest generated translation unit on the device, recording time and peak
  memory; then the link step. Extrapolate before designing anything.
- **Ways to make it fit:** smaller translation units, one or two jobs at a time, lower optimisation for cold
  code, no LTO, a resumable build, or a translator that emits machine code without a C++ compiler.
- **Costs to state:** compiler size and licences in the package, SD space, first-launch time, heat and battery,
  and speed lost without PGO or LTO. A temporary swapfile is a runtime change, undone on exit.

## Red flags

| The user says or the project shows | Verdict |
|---|---|
| Decomp on GitHub, only weeks or months old | Unvetted: blocker (R14) |
| Recomp project only weeks or months old | **Caution, not a hard no.** The reference's red-flag table groups it with unvetted decomps, and cites "unvetted upstream" in one rejection, but R14's vetting terms are written for decomps. Ask the crew |
| Recomp release shipping a ready binary, or built on a PC | Fixable blocker (R13), see above |
| AI-generated decomp | Hard no |
| AI-written port code | Not a red flag by itself (C) |
| Source "found online", dev build, prototype, leaked branch | Stop, never build or mention it (R15) |
| "Abandonware" or "get the ROM/ISO from archive.org" | Blocker: not a licence (R1, R3) |
| Needs `prod.keys`, title keys, BIOS, decryption | Blocker (R4) |
| Emulator swapped in for `steam_api`, crack, no-CD exe | Hard no (R4) |
| Only an old version works, and it's still sold | Blocker (R6) |
| Original game copying another game's name, art or music | Blocker (R10, R11) |

## Verdict

| Verdict | When |
|---|---|
| **Eligible** | A-F pass; only G items remain |
| **Eligible after changes** | Every blocker has a fix: on-device translation instead of a prebuilt or PC build (R13), removing assets or downloads, multiverse for a decomp (R8, R14), the buyable version (R6). Say which change and whether it is proven to work |
| **Unknown** | The crew must decide: actively marketed brands, delisted games, a young recomp, AI-written recomp work (R7, R8, R15) |
| **Not eligible** | A hard no: leaks, an AI-generated decomp, a no-CD crack or DRM circumvention the port depends on |

Never call a fixable blocker a hard no. For each one say "as it stands" and what removes it. A circumvention in
an optional feature rules the port out as it stands; say whether removing the feature clears it.

## Platform is not a criterion

The check asks only whether the port follows the PortMaster rules and packaging. The target device or
console never changes a verdict. Judge the port against R1–R22 and the packaging items, and leave the
platform out of the reasoning.

## Output
- **Answer in chat only.** An assessment never writes a `.md` file, to this skill, the repo or anywhere else, unless the user explicitly asks for a file. Don't add worked examples of assessed ports to the skill.
- One line: the verdict, and that development and personal use carry on regardless.
- A table of A–G: finding, evidence (file or commit), rule number, verdict.
- For each blocker: the change that removes it, its rough cost, and the rule it satisfies.
- Where it would go: main repo, multiverse, or the crew decides.
- Questions for the crew, worded for the user to ask in the public Discord channels (the guidelines ask people not to DM staff).
- Record the verdict in a port profile only if the user asks.
