"""Floating island cut from the City: renders assets/art/island.png (transparent).
blender -b City.blend --python tools/render/island.py -- <out_dir> [scale]"""
import bpy, bmesh, math, random, os, sys
from mathutils import Vector
sys.path.insert(0, os.path.dirname(__file__))
from common import *

out, scale = args()
random.seed(7)
C = Vector((0, 92, 0))      # island centre in city coordinates
R = 92.0                   # island radius
def hexlin(h):
    h = h.lstrip("#"); c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)

def rim(theta):  # irregular outline shared by the cutter and the rock
    return R * (1 + 0.045 * math.sin(3 * theta + 1.0) + 0.03 * math.sin(5 * theta + 2.2))

SKIP = ("REF_", "PALETTE", "Kit", "Cameras", "Balcony")
sc = bpy.context.scene
for c in bpy.data.collections:
    if c.name.startswith(SKIP):
        for o in c.all_objects: o.hide_render = True; o.hide_viewport = True

# --- cutter prism
N = 16
bm = bmesh.new()
top, bot = [], []
for k in range(N):
    t = 2 * math.pi * k / N
    r = rim(t) * 0.995
    top.append(bm.verts.new((C.x + r * math.cos(t), C.y + r * math.sin(t), 160)))
    bot.append(bm.verts.new((C.x + r * math.cos(t), C.y + r * math.sin(t), -30)))
bm.faces.new(top[::-1]); bm.faces.new(bot)
for k in range(N):
    bm.faces.new((bot[k], bot[(k + 1) % N], top[(k + 1) % N], top[k]))
cm = bpy.data.meshes.new("cutter"); bm.to_mesh(cm); bm.free()
cutter = bpy.data.objects.new("cutter", cm); sc.collection.objects.link(cutter); cutter.hide_render = True

def inside(p, pad=0.0):
    d = p - C; d.z = 0
    return d.length <= rim(math.atan2(d.y, d.x)) * (1 + pad)

kept = cut = hidden = 0
for o in list(bpy.data.objects):
    if o.type != "MESH" or o.hide_render or o in (cutter,): continue
    ws = [o.matrix_world @ Vector(v) for v in o.bound_box]
    mn = Vector((min(w.x for w in ws), min(w.y for w in ws), min(w.z for w in ws)))
    mx = Vector((max(w.x for w in ws), max(w.y for w in ws), max(w.z for w in ws)))
    ctr = (mn + mx) / 2; ext = max(mx.x - mn.x, mx.y - mn.y)
    # fully outside -> hide
    if not any(inside(Vector((x, y, 0))) for x in (mn.x, ctr.x, mx.x) for y in (mn.y, ctr.y, mx.y)) and \
       (ctr - C).length > R + ext:
        o.hide_render = True; hidden += 1; continue
    if ext > 25:   # long objects (ground, streets, water, rails) get trimmed by the cutter
        m = o.modifiers.new("island_cut", "BOOLEAN"); m.operation = "INTERSECT"; m.object = cutter; m.solver = "EXACT"
        cut += 1
    elif not inside(ctr, 0.04):
        o.hide_render = True; hidden += 1
    else:
        kept += 1
print("kept", kept, "cut", cut, "hidden", hidden)

# --- rock underside
bm = bmesh.new()
bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z > 0.02], context="VERTS")
for v in bm.verts:
    th = math.atan2(v.co.y, v.co.x); rr = math.hypot(v.co.x, v.co.y)
    depth = max(0.0, -v.co.z)                      # 0 at rim .. 1 at bottom
    rad = rim(th) * 1.02
    jit = 1 + random.uniform(-0.07, 0.07) * (0.3 + depth)
    v.co.x = C.x + v.co.x * rad * jit * (1 - 0.18 * depth)
    v.co.y = C.y + v.co.y * rad * jit * (1 - 0.18 * depth)
    v.co.z = -(depth ** 0.9) * R * 0.95 * (1 + 0.6 * max(0.0, 1 - rr) ** 1.5) * (1 + random.uniform(-0.05, 0.05)) - 1.0 + 0.0
for f in bm.faces: f.smooth = False
rm = bpy.data.meshes.new("rock"); bm.to_mesh(rm); bm.free()
rock = bpy.data.objects.new("rock", rm); sc.collection.objects.link(rock)

def solid(name, hexcol, rough=0.95):
    m = bpy.data.materials.new(name); m.use_nodes = True
    n = m.node_tree.nodes["Principled BSDF"]
    n.inputs["Base Color"].default_value = (*hexlin(hexcol), 1); n.inputs["Roughness"].default_value = rough
    return m
mat = solid("rock_mat", "#7F9AB6")      # one solid color: the facets' lighting gives the variation
rm.materials.append(mat)

# a few floating fragments under the island
fmat = solid("frag_mat", "#7F9AB6")
frags = []
for i, (fx, fy, fz, fs) in enumerate([(-85, 70, -120, 10), (70, 130, -140, 8), (30, 20, -175, 12), (95, 50, -100, 5), (-45, 160, -165, 7)]):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0)
    for v in bm.verts: v.co *= random.uniform(0.75, 1.15)
    for f in bm.faces: f.smooth = False
    fm = bpy.data.meshes.new(f"frag{i}"); bm.to_mesh(fm); bm.free(); fm.materials.append(fmat)
    fo = bpy.data.objects.new(f"frag{i}", fm); sc.collection.objects.link(fo)
    fo.location = (fx, fy, fz); fo.scale = (fs, fs, fs * 1.3); frags.append(fo)

# glowing crystals hanging from the tip
cm_ = bpy.data.materials.new("crystal"); cm_.use_nodes = True
b = cm_.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (0.1, 0.8, 0.9, 1)
b.inputs["Emission Color"].default_value = (0.25, 0.95, 1.0, 1); b.inputs["Emission Strength"].default_value = 6.0
for i, (cx_, cy_, cz_, cs) in enumerate([(4, 96, -150, 9), (-14, 88, -140, 6), (16, 84, -135, 5), (-4, 80, -165, 4)]):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=5, radius1=1.0, radius2=0.0, depth=3.2)
    for f in bm.faces: f.smooth = False
    km = bpy.data.meshes.new(f"cr{i}"); bm.to_mesh(km); bm.free(); km.materials.append(cm_)
    ko = bpy.data.objects.new(f"cr{i}", km); sc.collection.objects.link(ko)
    ko.location = (cx_, cy_, cz_); ko.scale = (cs, cs, cs); ko.rotation_euler = (math.pi + random.uniform(-.25, .25), random.uniform(-.25, .25), random.uniform(0, 3))

# --- look
setup_render(2400, 2000, scale)
world((0.9, 0.95, 1.0), 0.95)                 # bright daylight ambient for a white page
sun((50, 0, -35), 2.6, (1.0, 0.93, 0.82), "KEY")
sun((65, 0, 145), 0.8, (0.8, 0.88, 1.0), "FILL")
camera((125, -150, 140), (0, 92, -68), lens=36)
for f in frags: f.hide_render = True
render(os.path.join(out, "island.webp"))
# second pass: only the floating fragments, same camera, so the page can parallax them separately
visible = [o for o in bpy.data.objects if o.type == "MESH" and not o.hide_render]
for o in visible: o.hide_render = True
for f in frags: f.hide_render = False
render(os.path.join(out, "frags.webp"))
