# Houses and shops

`models/buildings.json` holds two brick shops, three graffitied shopfronts and two houses, used in the Beaches, Scarborough and Kensington
Market next to the built-in kits. Each has 700 to 3,200 triangles, one material, a colour texture (768 or 1024 px) and a glow texture at half that.

Sources (Sketchfab, CC BY 4.0; authors in `img/CREDITS.md`). Download the glTF archives and unzip each into its own folder:

| folder | Sketchfab uid | becomes |
|---|---|---|
| shopA | 3170993b67ee4e58b27d69d5877f71bd | `Bld_shopA` |
| shopB | 548d4a0e62b54efcab4483fb6d0c3611 | `Bld_shopB` |
| row | 081eccb97be8429c83b2e9fb407727e7 | `Bld_row1`, `Bld_row2`, `Bld_row3` (street fronts only) |
| brick | c9ef0a360eff405682015c8813eee41d | `Bld_brick` |
| porch | b8375c5e5e6b40639fc06492fbd95fcb | `Bld_porch` |

    blender -b -P buildings.py -- shopA.glb shopA <folder>      (once per kind: shopA shopB row1 row2 row3 brick porch)
    blender -b -P merge.py -- buildings.glb shopA.glb shopB.glb row1.glb row2.glb row3.glb brick.glb porch.glb
    gltfpack -i buildings.glb -o packed/buildings.glb -kn -km -ke -vp 14 -vn 8 -vt 12 -cc

Then inline the binary chunk as a base64 data URI to get `buildings.json`, as for the other models.

The back and the far side of each building are missing on purpose: a runner never sees them.
