# A Toronto bay-and-gable house, modelled and painted from scratch for Hogtown Horde.
#   blender -b -P gable.py -- out_folder [red buff blue plum]
# Writes gable.glb (one half of a semi-detached pair, origin on the ground at the middle of the front of its bay window) with the glow map,
# and gable-<name>.jpg, one colour map per paint scheme on the same UVs. Front is Blender -X, the bay is on -Y, the door on +Y (the party wall is at -Y).
# Bake all four in one run, so they are sure to share one texture layout.
import bpy, sys, os, math, random
import bmesh
from mathutils import Vector as V
OUT, *WANT = sys.argv[sys.argv.index('--') + 1:]; WANT = WANT or ['red', 'buff', 'blue', 'plum']; random.seed(4)
os.makedirs(OUT, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
W, F, D, H = 5.7, 0.95, 9.5, 6.9            # width, main wall behind the bay front, depth, eaves
MATS = ['brick', 'trim', 'stone', 'wood', 'slate', 'shingle', 'door', 'lit', 'dark', 'black']; M = {n: i for i, n in enumerate(MATS)}
bm = bmesh.new(); uv = bm.loops.layers.uv.new('src')
def face(pts, mat, uvs=None):
    pts = [V(p) for p in pts]; f = bm.faces.new([bm.verts.new(p) for p in pts]); f.material_index = M[mat]; f.normal_update(); n = f.normal
    t = V((-n.y, n.x, 0)); t = t.normalized() if t.length > 0.01 else V((0, 1, 0)); b = n.cross(t)
    for i, l in enumerate(f.loops): l[uv].uv = uvs[i] if uvs else (l.vert.co.dot(t), l.vert.co.z if abs(n.z) < 0.05 else l.vert.co.dot(b))
    return f
class Fr:                                   # a wall's own axes: u along it, z up, n out of it
    def __init__(s, a, b): s.a = V((a[0], a[1], 0)); d = V((b[0], b[1], 0)) - s.a; s.w = d.length; s.u = d / s.w; s.n = V((s.u.y, -s.u.x, 0))
    def p(s, u, z, n=0): q = s.a + s.u * u + s.n * n; return (q.x, q.y, z)
def rect(fr, u0, u1, z0, z1, n, mat, uvs=None): face([fr.p(u0, z0, n), fr.p(u1, z0, n), fr.p(u1, z1, n), fr.p(u0, z1, n)], mat, uvs)
def box(fr, u0, u1, z0, z1, n0, n1, mat, under=True):
    p = fr.p; rect(fr, u0, u1, z0, z1, n1, mat)
    face([p(u0, z0, n0), p(u0, z0, n1), p(u0, z1, n1), p(u0, z1, n0)], mat); face([p(u1, z0, n1), p(u1, z0, n0), p(u1, z1, n0), p(u1, z1, n1)], mat)
    face([p(u0, z1, n1), p(u1, z1, n1), p(u1, z1, n0), p(u0, z1, n0)], mat)
    if under: face([p(u0, z0, n0), p(u1, z0, n0), p(u1, z0, n1), p(u0, z0, n1)], mat)
def wall(fr, z0, z1, holes, mat='brick', deep=0.13):        # holes are really cut, with the reveals
    us = sorted({0, fr.w, *[h[0] for h in holes], *[h[1] for h in holes]}); zs = sorted({z0, z1, *[h[2] for h in holes], *[h[3] for h in holes]})
    for a, b in zip(us, us[1:]):
        for c, d in zip(zs, zs[1:]):
            if not any(h[0] - 1e-6 <= a and b <= h[1] + 1e-6 and h[2] - 1e-6 <= c and d <= h[3] + 1e-6 for h in holes): rect(fr, a, b, c, d, 0, mat)
    for a, b, c, d in holes:
        p = fr.p
        face([p(a, c, 0), p(a, c, -deep), p(a, d, -deep), p(a, d, 0)], mat); face([p(b, c, -deep), p(b, c, 0), p(b, d, 0), p(b, d, -deep)], mat); face([p(a, d, 0), p(a, d, -deep), p(b, d, -deep), p(b, d, 0)], mat)
def arch(fr, a, b, z, rise, thick, n, mat='trim', seg=6):   # a segmental arch of raised brick over an opening
    c = (a + b) / 2; hw = (b - a) / 2; r = (hw * hw + rise * rise) / (2 * rise); th = math.asin(hw / r); zc = z + rise - r
    pt = lambda k, q: (c + math.sin(-th + 2 * th * k / seg) * q, zc + math.cos(-th + 2 * th * k / seg) * q)
    for k in range(seg):
        i0, i1, o0, o1 = pt(k, r), pt(k + 1, r), pt(k, r + thick), pt(k + 1, r + thick)
        face([fr.p(*i0, n), fr.p(*i1, n), fr.p(*o1, n), fr.p(*o0, n)], mat); face([fr.p(*o0, n), fr.p(*o1, n), fr.p(*o1, 0), fr.p(*o0, 0)], mat); face([fr.p(*i1, n), fr.p(*i0, n), fr.p(*i0, 0), fr.p(*i1, 0)], mat)
    face([fr.p(a, z, 0.012), fr.p(b, z, 0.012)] + [fr.p(*pt(seg - k, r), 0.012) for k in range(seg + 1)], 'wood')     # painted panel filling the curve
def window(fr, a, b, c, d, lit, bars=1, sash=True, sill=True, head=0.13):
    dp = -0.1; g = 'lit' if lit else 'dark'; t = 0.06; e = 0.05
    rect(fr, a, b, c, d, dp, g, [(0, 0), (1, 0), (1, 1), (0, 1)])
    for q in ((a, a + t, c, d), (b - t, b, c, d), (a + t, b - t, c, c + t), (a + t, b - t, d - t, d)): box(fr, *q, dp, dp + e, 'wood')
    if sash: box(fr, a + t, b - t, (c + d) / 2 - 0.025, (c + d) / 2 + 0.03, dp, dp + e, 'wood')
    for k in range(1, bars): u = a + (b - a) * k / bars; box(fr, u - 0.018, u + 0.018, c + t, d - t, dp, dp + 0.03, 'wood')
    if sill: box(fr, a - 0.09, b + 0.09, c - 0.12, c, -0.05, 0.1, 'stone')
    if head: arch(fr, a - 0.02, b + 0.02, d, head, 0.19, 0.035)
Y0, Y1 = -W / 2, W / 2; BC = -0.78; BW, BF = 1.62, 0.92       # bay: centre, half width at the wall, half width at the front
ring = [(F, BC + BW), (0, BC + BF), (0, BC - BF), (F, BC - BW)]
bay = [Fr(ring[i], ring[i + 1]) for i in range(3)]             # right cheek, front, left cheek
front = Fr((F, Y1), (F, Y0)); near = Fr((F, Y0), (D, Y0)); far = Fr((D, Y1), (F, Y1))
f1, f2 = (1.25, 3.15), (4.45, 6.15)                            # window heights by floor
lits = iter([1, 1, 0, 0, 1, 0, 1, 0])
for i, fr in enumerate(bay):
    m = fr.w / 2; hw = 0.62 if i == 1 else 0.33
    wall(fr, 0.55, H, [(m - hw, m + hw, *f) for f in (f1, f2)])
    for f in (f1, f2): window(fr, m - hw, m + hw, *f, next(lits) if i != 2 else i == 2 and f is f1, bars=2 if i == 1 else 1)
    box(fr, -0.03, fr.w + 0.03, 0, 0.55, 0, 0.07, 'stone', False)
    for z, h, n in ((0.86, 0.1, 0.03), (3.62, 0.1, 0.03), (3.95, 0.1, 0.03), (6.52, 0.12, 0.05), (6.66, 0.24, 0.1)): box(fr, -0.02, fr.w + 0.02, z, z + h, 0, n, 'trim' if z < 6.6 else 'wood')
    for k in range(int(fr.w / 0.3)): u = fr.w * (k + 0.5) / int(fr.w / 0.3); rect(fr, u - 0.07, u + 0.07, 3.74, 3.93, 0.015, 'trim')      # a course of raised diamonds between the floors
    for z in [0.99 + 0.36 * k for k in range(16)]:            # quoins down the corners of the bay
        if 3.5 < z < 4.0: continue
        for a, b in ((0, 0.13), (fr.w - 0.13, fr.w)): rect(fr, a, b, z, z + 0.18, 0.012, 'trim')
# door wall
ux = lambda y: Y1 - y                                          # front wall runs from +Y to -Y
d0, d1 = 0.42, 1.5; wall(front, 0.45, H, [(d0, d1, 0.5, 3.15), (d0 + 0.08, d1 - 0.08, 4.45, 6.1)], deep=0.3)
window(front, d0 + 0.08, d1 - 0.08, 4.45, 6.1, 1, bars=1)
rect(front, d0, d1, 0.5, 2.62, -0.28, 'door'); rect(front, d0 + 0.05, d1 - 0.05, 2.7, 3.1, -0.27, 'lit', [(0.35, 0.4), (0.65, 0.4), (0.65, 0.7), (0.35, 0.7)]); box(front, d0, d1, 2.6, 2.7, -0.28, -0.2, 'wood'); arch(front, d0 - 0.02, d1 + 0.02, 3.15, 0.2, 0.22, 0.04)
for a, b in ((d0, d0 + 0.09), (d1 - 0.09, d1)): box(front, a, b, 0.5, 3.15, -0.28, -0.2, 'wood')
for a, b, c, d in ((0.17, 0.47, 0.65, 1.35), (0.61, 0.91, 0.65, 1.35)): box(front, d0 + a, d0 + b, c, d, -0.28, -0.25, 'door')
for a in (0.17, 0.61): rect(front, d0 + a, d0 + a + 0.3, 1.5, 2.45, -0.262, 'lit', [(0.35, 0.3), (0.65, 0.3), (0.65, 0.8), (0.35, 0.8)])
box(front, d1 - 0.2, d1 - 0.15, 1.38, 1.46, -0.28, -0.2, 'black')
box(front, 0, ux(BC + BW), 0, 0.45, 0, 0.06, 'stone', False)
for z in [0.72 + 0.36 * k for k in range(17)]: rect(front, 0, 0.26 if int(z / 0.36) % 2 else 0.16, z, z + 0.18, 0.014, 'trim')
box(front, 0, ux(BC + BW), 3.84, 3.96, 0, 0.03, 'trim')
strip = Fr((F, BC - BW), (F, Y0)); wall(strip, 0, H, []); box(strip, 0, strip.w, 0, 0.55, 0, 0.06, 'stone', False)
# eaves on the door side: fascia, soffit, brackets
box(front, -0.12, ux(BC + BW) + 0.1, 6.62, 6.92, 0, 0.34, 'wood'); box(front, -0.12, ux(BC + BW) + 0.1, 6.92, 7.0, 0, 0.44, 'black')
for k in range(5): u = 0.08 + k * 0.45; box(front, u, u + 0.1, 6.36, 6.62, 0, 0.24, 'wood')
# porch: steps, deck, two turned posts, a little hipped roof with a fretwork valance
box(front, 0.12, 1.86, 0, 0.42, 0, 0.98, 'stone', False)
for k in range(2): box(front, 0.3, 1.6, 0, 0.28 - k * 0.14, 0.98, 1.2 + k * 0.22, 'stone', False)
def post(u, n, z0, z1, r, mat='wood', seg=6):
    prof = [(0, 1.6), (0.1, 1.6), (0.12, 0.8), (0.3, 1.25), (0.5, 0.95), (0.85, 0.8), (0.87, 1.5), (0.92, 1.0), (1, 1.6)]; c = V(front.p(u, 0, n))
    P = [[(c.x + math.cos(6.2832 * i / seg) * r * q, c.y + math.sin(6.2832 * i / seg) * r * q, z0 + (z1 - z0) * h) for i in range(seg)] for h, q in prof]
    for a, b in zip(P, P[1:]):
        for i in range(seg): j = (i + 1) % seg; face([a[i], a[j], b[j], b[i]], mat)
for u in (0.2, 1.76): post(u, 0.88, 0.42, 2.95, 0.065)
box(front, 0.08, 1.88, 2.95, 3.12, 0, 0.98, 'wood')
p = front.p; a, b, c, d = p(0.0, 3.12, 1.08), p(1.96, 3.12, 1.08), p(1.7, 3.62, 0.02), p(0.26, 3.62, 0.02)
face([a, b, c, d], 'slate'); face([p(0, 3.12, 0), a, d], 'slate'); face([b, p(1.96, 3.12, 0), c], 'slate'); face([p(0, 3.12, 0), p(1.96, 3.12, 0), b, a], 'wood')
for k in range(9): u = 0.32 + k * 0.17; box(front, u - 0.02, u + 0.02, 2.72, 2.95, 0.86, 0.9, 'wood')
box(front, 0.26, 1.7, 2.68, 2.73, 0.85, 0.91, 'wood')
for s in (0.2,):                                               # handrail on the outer side
    for z in (0.62, 1.25): face([p(s - .02, z, 0.05), p(s - .02, z, 0.88), p(s - .02, z + 0.06, 0.88), p(s - .02, z + 0.06, 0.05)], 'wood')
    for k in range(6): n = 0.12 + k * 0.13; face([p(s - .02, 0.66, n), p(s - .02, 0.66, n + .04), p(s - .02, 1.26, n + .04), p(s - .02, 1.26, n)], 'wood')
# side walls and the main roof, its ridge along the street
RX, RZ = 5.2, 10.3; ez = H + 0.05
for fr, y in ((near, Y0), (far, Y1)):
    wall(fr, 0, H, []); q = [(F, y, H), (D, y, H), (RX, y, RZ - 0.12)]; face(q if fr is near else q[::-1], 'brick')
o = 0.16; ys = (Y1 + o, Y0 - o); xe = F - 0.44; k = (RZ - ez) / (RX - F)
face([(xe, ys[0], ez - 0.0), (xe, ys[1], ez), (RX, ys[1], RZ), (RX, ys[0], RZ)], 'slate'); face([(RX, ys[0], RZ), (RX, ys[1], RZ), (D + 0.2, ys[1], ez), (D + 0.2, ys[0], ez)], 'slate')
for y, s in ((ys[0], 1), (ys[1], -1)):                         # verge boards
    for x0, z0, x1, z1 in ((xe, ez, RX, RZ), (RX, RZ, D + 0.2, ez)):
        q = [(x0, y, z0 - 0.22), (x1, y, z1 - 0.22), (x1, y, z1), (x0, y, z0)]; face(q if s < 0 else q[::-1], 'wood')
        q = [(x0, y, z0 - 0.2), (x1, y, z1 - 0.2), (x1, y - s * o, z1 - 0.2), (x0, y - s * o, z0 - 0.2)]; face(q if (V(q[1]) - V(q[0])).cross(V(q[2]) - V(q[0])).z < 0 else q[::-1], 'wood')     # soffit
# the front gable over the bay
gw, gx, gz = 2.02, -0.32, 10.6; gy = BC; base = 6.86; sl = (gz - base) / gw
wallg = Fr((0.02, gy + gw), (0.02, gy - gw)); cx = gw
face([wallg.p(0.12, base), wallg.p(2 * gw - 0.12, base), wallg.p(cx, gz - 0.12 * sl)], 'shingle')
face([(gx, gy + gw, base - 0.02), (gx, gy - gw, base - 0.02), (F, gy - gw, base - 0.02), (F, gy + gw, base - 0.02)][::-1], 'wood')
for s in (1, -1):
    e = gy + s * (gw + 0.16); zb = gz - sl * (gw + 0.16); back = lambda z: F + (z - ez) / k + 0.1
    q = [(gx, e, zb), (gx, gy, gz), (back(gz) if gz < RZ else RX, gy, gz), (max(F, back(zb)), e, zb)]; face(q[::-1] if s > 0 else q, 'slate')
    q = [(gx, e, zb - 0.12), (gx, gy, gz - 0.12), (0.02, gy, gz - 0.12), (0.02, e, zb - 0.12)]; face(q if s > 0 else q[::-1], 'wood')
    L = math.hypot(gw + 0.16, gz - zb); ty, tz = (gy - e) / L, (gz - zb) / L; ny, nz = (-tz, ty) if s < 0 else (tz, -ty); ny, nz = (-ny, -nz) if nz > 0 else (ny, nz)
    at = lambda t, d, x=gx - 0.03: (x, e + ty * t + ny * d, zb + tz * t + nz * d)                                      # t up the slope, d down from the roof
    def fr2(q, m='wood'): f = [V(x) for x in q]; face(q if (f[1] - f[0]).cross(f[2] - f[0]).x < 0 else q[::-1], m)
    fr2([at(0, -0.05), at(L, -0.05), at(L, 0.2), at(0, 0.2)])                                                            # bargeboard
    q = [at(0, -0.05), at(L, -0.05), at(L, -0.05, 0.05), at(0, -0.05, 0.05)]; face(q if (V(q[1]) - V(q[0])).cross(V(q[2]) - V(q[0])).z > 0 else q[::-1], 'black')
    n = 11
    for j in range(n):                                                                                                    # scalloped drops along its lower edge
        c = 0.25 + (L - 0.75) * (j + 0.5) / n; r = (L - 0.75) / n * 0.44
        fr2([at(c - r, 0.2)] + [at(c - r * math.cos(math.pi * m / 5), 0.2 + r * 1.25 * math.sin(math.pi * m / 5)) for m in range(1, 5)] + [at(c + r, 0.2)])
g = Fr((gx - 0.03, gy + gw), (gx - 0.03, gy - gw))
box(g, cx - 0.72, cx + 0.72, 9.02, 9.13, -0.05, 0.03, 'wood'); box(g, cx - 0.05, cx + 0.05, 8.72, gz + 0.4, -0.07, 0.05, 'wood')            # collar tie, king post and finial
for s in (-1, 1): 
    for j in (1, 2, 3): u = cx + s * j * 0.17; box(g, u - 0.02, u + 0.02, 9.13, 9.13 + 0.62 - j * 0.16, -0.03, 0.0, 'wood')
atticf = Fr((-0.1, gy + gw), (-0.1, gy - gw)); window(atticf, cx - 0.36, cx + 0.36, 7.25, 8.4, 1, bars=1, head=0.2)
# chimney, downpipe, small front bed with a low wall
ch = Fr((4.4, Y1 - 0.12), (4.4, Y1 - 0.85)); side = Fr((5.2, Y1 - 0.12), (4.4, Y1 - 0.12)); s2 = Fr((4.4, Y1 - 0.85), (5.2, Y1 - 0.85))
for fr in (ch, side, s2):
    wall(fr, 9.2, 11.7, []); 
    for z, n in ((11.0, 0.04), (11.45, 0.07), (11.6, 0.1)): box(fr, -n, fr.w + n, z, z + 0.1, 0, n, 'trim')
face([(4.35, Y1 - 0.07, 11.7), (4.35, Y1 - 0.9, 11.7), (5.25, Y1 - 0.9, 11.7), (5.25, Y1 - 0.07, 11.7)], 'black')
box(front, 0.03, 0.1, 0.3, 6.6, 0.02, 0.1, 'black', False)
face([(-0.02, Y1, 0.06), (-0.02, Y0, 0.06), (F, Y0, 0.06), (F, Y1, 0.06)], 'stone')
me = bpy.data.meshes.new('Bld_gable'); bm.normal_update(); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); ob = bpy.data.objects.new('Bld_gable', me); sc.collection.objects.link(ob)
bpy.context.view_layer.objects.active = ob; ob.select_set(True); print('TRIS', len(me.polygons), 'y', Y0, Y1)
# unwrap: the front gets more of the texture than the roof and the plain side walls
u2 = me.uv_layers.new(name='UVMap'); me.uv_layers.active = u2; u2.active_render = True
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=0.0005); bpy.ops.uv.smart_project(angle_limit=math.radians(40), island_margin=0.0); bpy.ops.object.mode_set(mode='OBJECT')
import numpy as np
eb = bmesh.new(); eb.from_mesh(me); L2 = eb.loops.layers.uv['UVMap']; seen = set()
for f in eb.faces:
    if f in seen: continue
    st, isl = [f], []; seen.add(f)
    while st:
        q = st.pop(); isl.append(q)
        for l in q.loops:
            r = l.link_loop_radial_next
            if r is not l and r.face not in seen and (r.link_loop_next[L2].uv - l[L2].uv).length < 1e-5 and (r[L2].uv - l.link_loop_next[L2].uv).length < 1e-5: seen.add(r.face); st.append(r.face)
    A = sum(q.calc_area() for q in isl); m = isl[0].material_index; s = 0.42 if (A > 8 and (m == M['slate'] or isl[0].normal.x > -0.3)) else 0.3 if isl[0].normal.x > 0.7 else 1.0
    for q in isl:
        for l in q.loops: l[L2].uv *= s
eb.to_mesh(me); eb.free()
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(margin=0.0025); bpy.ops.object.mode_set(mode='OBJECT')
# paint: every material is plain light of its own colour x contact shading, so the game's own lights do the rest
lin = lambda h: tuple(((c / 255) / 12.92 if c / 255 <= 0.04045 else ((c / 255 + 0.055) / 1.055) ** 2.4) for c in ((h >> 16) & 255, (h >> 8) & 255, h & 255)) + (1,)
SCHEME = {  # brick a, brick b, mortar, raised brick, woodwork, door, shingles, slates
    'red':  (0x8a4030, 0x6e3226, 0x8c7c6c, 0xc2a673, 0xd2ccba, 0x24483c, 0x9a5a40, 0x3c4048),
    'buff': (0xb89c6c, 0x9c8258, 0x988c78, 0x8a4232, 0x4a2e26, 0x6a1f1c, 0x7a5a44, 0x46423e),
    'blue': (0x4a6a80, 0x426074, 0x3c5666, 0xc8c2b0, 0xdad6c8, 0xb08a2c, 0x7c98a4, 0x34383e),
    'plum': (0x7a4656, 0x6c3c4c, 0x5e3644, 0xc4b48e, 0x2c4a4c, 0x3a7470, 0x5a7a74, 0x3a363c)}
def material(name, S, glow):
    m = bpy.data.materials.new('b_' + name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, L = nt.nodes.new, nt.links.new
    out = N('ShaderNodeOutputMaterial'); em = N('ShaderNodeEmission'); L(em.outputs[0], out.inputs[0]); u = N('ShaderNodeUVMap'); u.uv_map = 'src'
    def mix(mode, f, a, b):
        x = N('ShaderNodeMixRGB'); x.blend_type = mode
        for i, v in enumerate((f, a, b)):
            if hasattr(v, 'links'): L(v, x.inputs[i])
            else: x.inputs[i].default_value = v
        return x.outputs[0]
    def noise(scale, lo, hi, stretch=1):
        g = N('ShaderNodeNewGeometry'); mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale, scale, scale * stretch); L(g.outputs['Position'], mp.inputs[0]); n = N('ShaderNodeTexNoise'); n.inputs['Detail'].default_value = 5; n.inputs['Scale'].default_value = 1; L(mp.outputs[0], n.inputs['Vector'])
        r = N('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = 0.35; r.color_ramp.elements[1].position = 0.65; r.color_ramp.elements[0].color = (lo,) * 3 + (1,); r.color_ramp.elements[1].color = (hi,) * 3 + (1,); L(n.outputs[0], r.inputs[0]); return r.outputs[0]
    def bricks(a, b, mo, w, h, mort, offs=0.5):
        t = N('ShaderNodeTexBrick'); L(u.outputs[0], t.inputs['Vector']); t.offset = offs
        for k, v in (('Color1', a), ('Color2', b), ('Mortar', mo), ('Scale', 1.0), ('Mortar Size', mort), ('Brick Width', w), ('Row Height', h), ('Bias', 0.0), ('Mortar Smooth', 0.3)): t.inputs[k].default_value = v
        return t.outputs['Color']
    a, b, mo, tr, wd, dr, sh, sl = (lin(x) for x in S); st = 1.0
    if name in ('lit', 'dark'):
        s = N('ShaderNodeSeparateXYZ'); L(u.outputs[0], s.inputs[0]); r = N('ShaderNodeValToRGB'); el = r.color_ramp; el.interpolation = 'EASE'
        c = (0.05, 0.016, 0.005) if name == 'lit' else (0.0, 0.0, 0.0)
        cur = (0.62, 0.27, 0.09, 1) if name == 'lit' else (0.055, 0.062, 0.07, 1); mid = (1.0, 0.55, 0.2, 1) if name == 'lit' else (0.012, 0.018, 0.026, 1)
        el.elements[0].position = 0.0; el.elements[0].color = cur; el.elements[1].position = 1.0; el.elements[1].color = cur
        for p_, c_ in ((0.2, cur), (0.25, mid), (0.75, mid), (0.8, cur)): e_ = el.elements.new(p_); e_.color = c_
        L(s.outputs[0], r.inputs[0]); r2 = N('ShaderNodeValToRGB'); r2.color_ramp.elements[0].color = (0.45, 0.42, 0.4, 1) if name == 'lit' else (0.5, 0.5, 0.5, 1); r2.color_ramp.elements[1].color = (1, 1, 1, 1) if name == 'lit' else (2.4, 2.6, 2.8, 1); L(s.outputs[1], r2.inputs[0])
        L(mix('MULTIPLY', 1, r.outputs[0], r2.outputs[0]), em.inputs[0]); em.inputs[1].default_value = (0.8 if name == 'lit' else 0.0) if glow else (0.34 if name == 'lit' else 1.0); return m
    if name == 'brick': col = mix('MULTIPLY', 1, bricks(a, b, mo, 0.24, 0.085, 0.012), noise(1.3, 0.72, 1.12))
    elif name == 'trim': col = mix('MULTIPLY', 1, bricks(tr, tuple(x * 0.86 for x in tr[:3]) + (1,), mo if S[0] in (0x8a4030, 0xb89c6c) else tuple(x * 0.6 for x in tr[:3]) + (1,), 0.24, 0.085, 0.01), noise(2, 0.8, 1.08))
    elif name == 'slate': col = mix('MULTIPLY', 1, bricks(sl, tuple(x * 0.62 for x in sl[:3]) + (1,), tuple(x * 0.25 for x in sl[:3]) + (1,), 0.3, 0.2, 0.014), noise(0.9, 0.75, 1.2))
    elif name == 'shingle': col = mix('MULTIPLY', 1, bricks(sh, tuple(x * 0.75 for x in sh[:3]) + (1,), tuple(x * 0.3 for x in sh[:3]) + (1,), 0.16, 0.15, 0.014), noise(2, 0.85, 1.1))
    elif name == 'stone': col = mix('MULTIPLY', 1, bricks(lin(0x7c786e), lin(0x6a665e), lin(0x4a4742), 0.6, 0.26, 0.014), noise(3, 0.75, 1.1))
    elif name == 'wood': col = mix('MULTIPLY', 1, wd, noise(5, 0.86, 1.04))
    elif name == 'door': col = mix('MULTIPLY', 1, dr, noise(5, 0.9, 1.05))
    else: col = lin(0x23252a)
    col = mix('MULTIPLY', 1, col, noise(3.2, 0.8, 1.05, 0.12))                           # rain streaks
    g = N('ShaderNodeNewGeometry'); s = N('ShaderNodeSeparateXYZ'); L(g.outputs['Position'], s.inputs[0]); r = N('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = (0.55, 0.53, 0.5, 1); r.color_ramp.elements[1].color = (1, 1, 1, 1); r.color_ramp.elements[1].position = 0.9; L(s.outputs[2], r.inputs[0]); col = mix('MULTIPLY', 1, col, r.outputs[0])   # splash-back near the ground
    ao = N('ShaderNodeAmbientOcclusion'); ao.samples = 12; ao.inputs['Distance'].default_value = 0.9; r = N('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = (0.2, 0.19, 0.2, 1); r.color_ramp.elements[0].position = 0.15; r.color_ramp.elements[1].position = 0.85; L(ao.outputs['AO'], r.inputs[0]); col = mix('MULTIPLY', 1, col, r.outputs[0])
    L(col, em.inputs[0]); em.inputs[1].default_value = 0.22 if glow else 1.0; return m
sc.render.engine = 'CYCLES'; sc.cycles.samples = 6; sc.cycles.use_denoising = False; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 82; sc.view_settings.view_transform = 'Standard'
def bake(name, scheme, px, glow):
    me.materials.clear(); im = bpy.data.images.new(name, px, px)
    for n in MATS: m = material(n, SCHEME[scheme], glow); t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = im; m.node_tree.nodes.active = t; me.materials.append(m)
    for p_, i in zip(me.polygons, idx): p_.material_index = i
    bpy.ops.object.bake(type='EMIT', margin=5); return im
idx = [p_.material_index for p_ in me.polygons]
for w in WANT: im = bake('gable-' + w, w, 1024, False); im.save_render(os.path.join(OUT, f'gable-{w}.jpg'), scene=sc); print('SAVED', w)
if 'red' in WANT:
    glow = bake('gable-glow', 'red', 512, True); glow.pack(); me.uv_layers.remove(me.uv_layers['src']); me.materials.clear()
    nm = bpy.data.materials.new('Bld_gable'); nm.use_nodes = True; nt = nm.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = 0.85; b.inputs['Metallic'].default_value = 0
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = glow; nt.links.new(t.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1; me.materials.append(nm)
    for p_ in me.polygons: p_.material_index = 0; p_.use_smooth = False
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'gable.glb'), export_format='GLB', export_image_format='JPEG', export_image_quality=82, export_animations=False, use_selection=True)
