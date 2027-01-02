# The furniture of Casa Loma

`props.py` builds ten props into one file: `Armour`, `Chandelier`, `Hay`, `Chair`, `Clock`, `Barrel`, `Trunk`, `Pot`, `Painting` and `Bust`. The rooms, the gate and the castle beside the road are code: see `CASTLE` and `casaLoma` in `index.html`.

    # src/: armour/m.glb, chandelier/m.glb and hay/m.glb from the Sketchfab pages in img/CREDITS.md (CC BY 4.0), and the Poly Haven models, each in a folder of its own name, as glTF with 1k pictures
    pip install bpy                         # or: blender -b -P props.py -- src castle.glb
    python3 props.py src castle.glb
    gltfpack -i castle.glb -o p/castle.glb -kn -km -ke -vp 14 -vn 8 -vt 12 -cc   # the folder p must exist
    python3 ../rocketbox/glb2json.py ../../models p/castle.glb

- Each prop is in metres, centred, standing on the floor. `WANT` sets its size, triangles and picture size: every picture costs a phone graphics memory, and `casa-phone` holds the budget.
- The horse names over the real stalls are left out: we have no source for them.
- Halls are stretched, and the alley and tunnel widened, to fit three lanes and a camera 4.5 m up. Anything hanging over a lane must be at 6 m or higher.
