# PSP: offline baking, storage I/O, textures

## Offline baking

| Lesson | Numbers | Source | Verdict |
|---|---|---|---|
| A per-batch bounds table in the file instead of scanning vertices at load | **5.1 s of 11.2 s** loader CPU in 5 min; near cells ~36 → ~1 µs/KB; frames on time 97.5% → 99.2% | `tools/n2cy_bounds.py` | **T as a principle.** Example in the recomps: `world_cull.c` derives each solid's bounding sphere from its CPU vertex copy on first use (cached per solid). Fine if the cache holds; a candidate to precompute if the profile shows it |
| No geometry cutting at load | −4–14 points of on-time frames | `tools/convert_shell.py` | T principle; S |
| World baked into 64 m cells with 3 independent blobs (near, far, collision), batched by texture | | `tools/convert_city.py` | S: the basis of a native world renderer |
| Quantized vertices: 12 B (s16 position with per-batch origin and scale, u16 UV with offset and scale, 565 prelit colour) | | `convert_city.py` header | S |
| Overdraw and z-fight clean-up: drop stacked floor copies, decal batches with depth bias, back-face-cull covered single-sided sheets | | `drop_stacked_copies`, `mark_overlays`, `mark_sheets` | S |
| Adaptive tessellation where the camera can't come near | | `reach_levels` | N (only needed for the GE's missing clipping) |

## Storage I/O

| Lesson | Numbers | Source | Verdict |
|---|---|---|---|
| Card latency dominates | **~3.5 ms per read command, whatever the size** (4 KB anywhere) | `tools/n2cy_texorder.py` | **T**: SD swap page-ins and the game's streaming reads pay it |
| Store data in order of first use; join neighbouring reads | 2,150 textures of ~3 KB per race; 13.7 reads per part before | `n2cy_texorder.py` | S |
| Morton-ordered tiles, 2 KB aligned; 512 KB reads; small files in one pack (`pack.n2pk`) | FAT folders keep deleted entries: every open walks past them | `convert_shell.py`, `tools/ms_package.py` | S; T for read-ahead size |
| Patches, not copies (barrier collision as an overlay on the world's) | 171 MB → 31 MB | `tools/n2cy_patch.py` | S |
| An I/O latency histogram in-game (`io_lat`: 0.25–256 ms buckets by size class) and a card benchmark at boot | | EBOOT strings | **T**: add one to the Win32 file shim before tuning I/O |

## Textures

| Lesson | Numbers | Source | Verdict |
|---|---|---|---|
| Size caps at 480×272 | City 64 px (road paint 512), cars and traffic 128, car far-LOD lamps 64, shells 32, sky and vinyls 256 | `to_clut8(...)` calls in `tools/` | **T for memory only.** At 640×480, dropping the top mip of world textures ≥ 256 px saves ~75% of their memory with little visible loss |
| Mipmaps that keep alpha-test coverage | Without mips, far walls missed the GE's 8 KB texture cache at ~4× per pixel. A 2×2 block passes if ≥ 2 texels pass `alpha > 96`; colour averaged over the passing texels; foliage keeps its density | `tools/convert_mips.py` | S; T if the GLES layer ever builds mips for alpha-tested textures |
| CLUT8 textures | | | N: no palette textures on Mali (ETC2/EAC instead) |
| Traffic paint variants as texture swaps on one mesh | | `tools/convert_traffic.py` | E |
