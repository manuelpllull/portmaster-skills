# Graphics translation on the Mali-G31

These ports translate a console or PC graphics API to OpenGL ES on a Mali-G31:
- the NFS ports translate D3D9 (shaders through MojoShader);
- Burnout 3 walks NV2A push buffers and translates vertex programs and register combiners into GLES 3 shaders;
- a decomp usually has its own renderer.

What the user's ports learned, and what the Mali rewards.

## Costs that dominate

| Cost | Measured | Lever |
|---|---|---|
| Driver CPU per draw call | ~22–34 µs, ~7 GL calls per draw (NFS) | fewer draws: cull, instancing, batching identical state; fewer GL calls per draw: VAOs, packed uniform uploads, state filtering |
| Redundant state calls | NFS reports "GL state calls requested vs reached the driver" | a state cache that filters equal values (`gl_state_cache.h`) |
| Texture upload and decode | Burnout: ~700 uploads per 60 race frames from cache thrash, DXT decoded per pixel. After the fix: 0–1 uploads, decode 25% → ~2% of CPU samples | a set-associative cache with a byte budget and LRU that respects bound textures; decode a whole 4×4 DXT block at once; reuse storage with `glTexSubImage2D` |
| Re-uploading unchanged geometry and uniforms | Burnout | compare bytes and reuse the GPU buffer; skip unchanged uniform blocks; 16-bit indices when ≤ 65,536 vertices |
| Readbacks and render-target aliasing | Burnout: depth-only clears created and read back colour targets | depth-only FBO for depth clears; skip alias readback when a full clear covers it |
| Swizzled or guest-format writeback | Burnout: 10.6% → 1.8% of CPU after per-axis Morton precompute | precompute per axis; never per pixel |
| Present and vsync waits | NFS: render thread waited 17–19 ms in SwapWindow | a presenter thread so CPU and GPU overlap; check vsync pacing (playbooks/vblank-pacing.md) |

## Mali and GLES facts to design around

- **No S3TC/DXT.** Decode on the CPU (worker threads), store opaque textures as RGB565, and alpha ones as RGBA8, or RGBA4444 or ETC2/EAC to save memory.
- **ES 3.x** on the Mali blob (ArkOS family): instancing, VAOs, UBOs, ETC2/EAC mandatory. Panfrost (ROCKNIX) differs: test both if the port targets both.
- **Tile-based GPU:**
  - clear or invalidate attachments at frame start;
  - `glInvalidateFramebuffer` for depth at the end;
  - avoid mid-frame FBO switches and readbacks.
- **Incomplete mip chains sample black** under mipmapped filters (NFS hit this). Complete the chain or drop the mip filter.
- **Shader compilation hitches.** Cache program binaries (NFS has a program binary cache; Burnout has shader prebuild) and log compile/link time in hitch lines.
- **Presentation bugs hide from render-target captures.** Burnout's presenter scaled NDC by 2 and showed a quarter of the image while RT captures looked fine. Probe the default framebuffer right before swap, with edge markers.

## When the GPU isn't the limit

The NFS ports ran with the GPU 30–40% busy. Then texture compression, vertex size and resolution
scaling **don't raise fps**. They only matter for memory (core/hardware.md, playbooks/memory-and-swap.md).
Say so when someone proposes them as speed work, and redirect to the limiting path (core/method.md).
