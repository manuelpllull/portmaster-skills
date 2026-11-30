# PSP-only workarounds: don't bring these to the R36S

Each one solved a limit of the PSP's GE or Media Engine that the Mali-G31 and the Linux userland don't have.
Some are the opposite of what the R36S wants. Say so explicitly if someone proposes one.

| PSP choice | Why it existed on the PSP | On the R36S |
|---|---|---|
| **Triangle strips everywhere** (`tools/tristrip.py`) | The GE has **no vertex cache**: ~220 ns per indexed vertex vs ~50 ns per strip vertex | The Mali has a post-transform cache. Use indexed lists in vertex-cache order. The game's own meshes are already indexed |
| **Face culling off** | Strips joined without winding parity fixes | Culling on, consistent winding |
| **4 m ground tessellation near the camera** (`convert_world.py`, `reach_levels`) | The GE **drops triangles that cross the near plane** (no clipping) | The Mali clips properly: tessellation only adds triangles |
| **CLUT8 (palette) textures** | Small and native to the GE | No palette textures. ETC2/EAC (mandatory in ES 3.x) or RGB565/RGBA4444 |
| **Decal batches with depth bias** | The **16-bit depth buffer** couldn't separate coplanar layers | 24-bit depth. A small `glPolygonOffset` is enough |
| **Sky drawn first** | Cheap on the GE | On a tiler, draw the sky after opaque geometry at the far plane with the depth test on |
| **MJPEG movies** at 15 fps, 480×272 | H.264 froze the PSP-3000's Media Engine | The game decodes its own VP6 (MW: `vp6_dec.c`). 640×480 4:3 movies fit the panel 1:1 |
| **MP3 music at 44.1 kHz** for the Media Engine | Off-CPU decode; 32 kHz failed | The game's audio path is its own. Match the output rate to avoid resampling in a native mixer (U2 #12) |
| **Pre-decoded PCM SFX, gapless-loop encoding** | No CPU for ADPCM decode in play | Only if a native mixer is built |
| 128 KB block limit for streamed tiles | The PSP-1000 heap fragments | No such limit at 1 GB. Keep blocks aligned for read efficiency |
