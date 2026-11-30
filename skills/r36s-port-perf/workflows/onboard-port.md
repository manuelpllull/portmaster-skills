# Onboard a new port (no profile yet)

**Use when:** the repo isn't in ports/README.md: a new recompilation, decompilation or source port for the
R36S (or a similar RK3326 / Cortex-A35 / Mali-G31 handheld).

## Steps
1. **Identify the stack:**
   - port type (engine-preserving or engine-owning, psp/index.md);
   - recompiler or decomp toolchain and revision;
   - graphics path (source API → GLES or Vulkan);
   - audio path;
   - build and packaging;
   - what the launcher changes on the system.
   - Read the README, the build scripts, the launcher and any optimisation notes.
2. **Find its measurement tools:**
   - periodic logs and their formats;
   - profilers and their output;
   - frametime captures;
   - differential and regression tests.
   - If there's no device profiler, the first recommendation is to add one: sampled pc per thread plus wall-clock stacks, as the NFS ports do (ports/nfs-pcrecomp-runtime.md, "Logs and profilers").
3. **Find its current state:** the latest device numbers, what's done, open and dropped, and the user's constraints.
4. **Copy ports/_template.md** to `ports/<name>.md` and fill it in.
   - Add the port to ports/README.md (how to recognise it) and add its column to playbooks/README.md.
   - Mark unknowns as unknown. Don't fill them with guesses.
5. **Map the playbooks:** which apply, given the port type and the limiting path.
6. **Tell the user** the skill's source folder changed and the installer needs re-running.

## Output
The new profile, plus a first triage (workflows/triage.md) if the user wants next steps.
