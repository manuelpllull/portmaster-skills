# PSP: visibility, culling and distance tiers

## Section PVS (verdict E)

- **Where it lives:** `L4RA.BUN` chunk `0x80034150`. Read by `tools/convert_pvs.py`, `tools/n2world.py` `drivable_sections`.
  - `0x34151`: the LOD offset (20: section n + 20 holds n's terrain, roads and big shells), then a list of sections.
  - `0x34152`: drivable-section boundary polygons.
  - `0x34153`: per drivable section, up to 72 visible sections (EA's offline "Seeulator").
  - `0x34155`: loading sections.
- Horizon sections 2600–2699 are visible from everywhere.
- **What the PSP does:**
  - draws the camera zone's list;
  - streams the car's current and next zone's lists;
  - maps sections onto 64 m cells, with a reach of 600 m.
- **Recomps:** the PC engine already does this in its lifted walk (U2 `sub_005D6700`/`sub_005D62C0`; MW `0x00729640`).

## Preculler rows (verdict E, plus a ceiling)

- **Where it lives:** `0x34106`. One bit per 32 m camera cell on a 32×32 grid repeating every 1024 m (`GrandSceneryCullInfo::DoCulling`). See `convert_city.py` `precull_batches`.
- **Measured** on routes 4101, 4104 and the Outer Ring, as a share of the triangles within 180 m:

  | Granularity | Hidden |
  |---|---|
  | per instance | ~17% |
  | per model | 13% |
  | 8 groups per cell | 9% |
  | 4 groups per cell | 6% |
  | whole cell | 2–3% |

- Splitting batches per model gave **+54% batches and no faster frames**. The PSP keeps ≤ 8 groups per cell, with ANDed rows.
- **Recomps:** this is the visibility-bit early exit in U2's `sub_005D62C0`.
- **The lesson that does transfer:** finer culling at the same distance finds little, and costs draw calls. MW agrees: culling under 3 px removed 2 of ~354 boxes.

## Distance tiers

| Tier | PSP | Source | Verdict |
|---|---|---|---|
| Near | detailed world up to **180 m**; building detail 70/90/110/130 m (an option, adapted at runtime) | `convert_shell.py` doc, EBOOT option strings | T: choose the recomps' cut distance in this range |
| Shell | 180 m → **~650 m**: only the original's **LOD sections (n + 20)** | `tools/convert_shell.py` | T/S |
| Landmarks | small building LODs, streamed apart, own memory cap | `tools/convert_landmarks.py` | S |
| Vista | `PAN_` instances 1.5–3 km out: after the sky, far projection, unlit, alpha-tested, **gated by the PVS** | `tools/convert_vista.py` | E/S |
| Car LOD | body level by size on screen (`CarRenderInfo::Render`); sidecar far levels | `convert_car.py` `save_lods` | E |

### Shell construction (the part to reuse)

- **Tiles:** 256 m (4×4 city cells), on the city's lattice.
- **Content:** each LOD-section instance's `_1B_` model (else `_1A_`), cut to the tile, and **simplified by vertex clustering**:
  - vertices of a batch in the same grid cell merge (mean position, UV and colour);
  - triangles left with two corners in one cell are dropped;
  - walls use a **12 m** grid, up-facing triangles (73% of them: ground, roofs) a **32 m** grid.
- **Measured** on the 4101 sprint area:
  - drawn whole and unsimplified, the shells cost 28–44 k triangles per frame for a few thousand pixels;
  - **294,708 → 93,848** triangles at a 10 m grid, **→ 30,896** at 12/32 m, for about the same pixels.
- **Textures:** ≤ 32 texels per side.
- **File layout:**
  - tile blocks in Morton order, 2 KB aligned (one read per tile);
  - a tile larger than 128 KB is split, because the PSP-1000 heap finds 128 KB contiguous blocks hard.
- **All offline.** Cutting at load cost 4–14 points of on-time frames.
- **Vista overdraw:** ungated, the panoramas painted 1.2 screens per frame, mostly under the city.
