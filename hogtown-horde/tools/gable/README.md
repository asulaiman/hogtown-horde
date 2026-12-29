# Bay-and-gable house

An original model, made for this game: one half of a semi-detached pair, 2,306 triangles, four paint schemes.

    blender -b -P gable.py -- out
    gltfpack -i out/gable.glb -o packed/gable.glb -kn -km -ke -vp 14 -vn 8 -vt 12 -cc

Inline the binary chunk as a base64 data URI to get `models/gable.json`, and copy `out/gable-*.jpg` to `img/`.
