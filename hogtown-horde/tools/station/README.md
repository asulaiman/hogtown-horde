# What stands in the way inside Union Station

`camp.py` builds six props into one file: `CampA` and `CampB` (someone sitting with their belongings), `Sleeper` (an occupied sleeping bag), `CartLoad` (a loaded shopping cart), `Cases` (suitcases) and `Mop` (bucket and mop, put beside a wet-floor sign).

    # src/: cart, bagA, bagB, caseA, caseB as .glb from the Sketchfab pages in img/CREDITS.md (free account, CC BY 4.0)
    # riders/: cyclist_courier.glb and cyclist_commuter.glb from tools/cyclist
    blender -b -P camp.py -- src riders camp.glb
    gltfpack -i camp.glb -o station.glb -kn -km -ke -vp 14 -vn 8 -vt 12 -cc   # gltfpack 0.21 (npm)
    python3 ../rocketbox/glb2json.py ../../models station.glb

- Every prop is centred in its lane, on the ground, facing the runner. Bigger props need a matching `hw` and `len` in `belongings()` or `low()` in `index.html`.
- **People are not targets.** The game lets the runner go round them, never over, never shoots them, gives no close-call points and always leaves another lane open. The `union-obstacles` eval checks this. Keep it that way.
- Fetched and shown only once the player goes into the station.
