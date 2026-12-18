"""Website character renders (transparent, daylight, tight to the posed silhouette).
  blender -b adla/tools/blender/vera_hood_work.blend --python tools/render/characters.py -- <out_dir> [scale] vera
  blender -b adla_environments/City/City.blend       --python tools/render/characters.py -- <out_dir> [scale] taro
Sources are never saved."""
import bpy, sys, os, math
from mathutils import Vector
sys.path.insert(0, os.path.dirname(__file__))
from common import *
from pose import *

out, scale = args()
who = sys.argv[-1]
sc = bpy.context.scene

def view_basis_camera(view, centre, dist=60):
    return Vector(centre) + view.T * dist

if who == "vera":
    arm = bpy.data.objects["Armature"]
    view = View(+1)                                   # Vera faces -Y, camera on the -Y side
    skip = ("fix blender", "fix_blender1_1_001")
    for o in bpy.data.objects:
        if o.name in skip: o.hide_render = True
    P = "mixamorig:"
    TURN = +15                                        # degrees toward screen-right (toward the page centre)
    # rest pose is a relaxed A-pose. Her right arm (screen left): hand resting on the chest; her left arm (screen right):
    # a small, shy wave. Hesitant but friendly, as in the scene notes.
    steps = [
        ("rot", P + "RightArm", "T", 20), ("rot", P + "RightForeArm", "R", -90), ("rot", P + "RightForeArm", "U", 45),
        ("rot", P + "LeftArm", "T", -15), ("rot", P + "LeftForeArm", "T", 125),
    ]
    mesh_names = [o.name for o in bpy.data.objects if o.type == "MESH" and not o.hide_render]
else:
    arm = bpy.data.objects["Taro_Armature"]
    view = View(-1)                                   # Taro faces +Y, camera on the +Y side
    for o in bpy.data.objects:
        if o.type in ("MESH", "ARMATURE", "FONT"): o.hide_render = True
    for n in ("Taro_Armature", "Taro_Mesh"): bpy.data.objects[n].hide_render = False
    TURN = -22                                        # toward screen-left (toward the page centre)
    # rest pose is a T-pose. His right arm (screen left, toward the page centre) waves hello; the other hangs relaxed.
    steps = [
        ("rot", "RightArm", "T", -20), ("rot", "RightForeArm", "T", -95),
        ("rot", "LeftArm", "T", -62), ("rot", "LeftForeArm", "R", -35),
        ("move", "HipsCtrl", -0.2, -0.05, 0), ("rot", "Spine", "T", -6), ("rot", "Head", "T", 8),
    ]
    mesh_names = ["Taro_Mesh"]

def shoot(steps, turn, name):
    for pb in arm.pose.bones: pb.matrix_basis = Matrix()
    arm.rotation_euler.z = BASE_Z
    bpy.context.view_layer.update()
    apply(arm, view, steps)
    arm.rotation_euler.z += math.radians(turn)
    bpy.context.view_layer.update()
    objs = [bpy.data.objects[n] for n in mesh_names]
    r0, r1, u0, u1, ctr = silhouette(objs, view)
    h = (u1 - u0) * 1.05; w = (r1 - r0) * 1.05
    cx = Vector(ctr); cx -= view.R * (ctr.dot(view.R) - (r0 + r1) / 2); cx.z = (u0 + u1) / 2
    RES_H = 1900
    setup_render(int(RES_H * w / h), RES_H, scale, samples=64)
    world((0.9, 0.95, 1.0), 1.0)
    for o in [o for o in bpy.data.objects if o.type == "LIGHT"]: bpy.data.objects.remove(o)
    key = cx + (view.R * -0.7 + view.U * 1.0 + view.T * 0.8) * 100
    fill = cx + (view.R * 0.9 + view.U * 0.4 + view.T * 0.6) * 100
    for lname, loc, e, col in (("KEY", key, 3.0, (1.0, 0.93, 0.84)), ("FILL", fill, 0.9, (0.8, 0.88, 1.0))):
        d = bpy.data.lights.new(lname, "SUN"); d.energy = e; d.color = col
        o = bpy.data.objects.new(lname, d); sc.collection.objects.link(o); o.location = loc; look_at(o, cx)
    cam = camera(cx + view.T * 80, cx, lens=50)
    cam.data.type = "ORTHO"; cam.data.ortho_scale = h
    render(os.path.join(out, name[:-5]))

from mathutils import Matrix
BASE_Z = arm.rotation_euler.z
import json
if os.environ.get("POSES"):          # iteration mode: JSON {name: [steps]} rendered one after another
    for nm, st in json.loads(os.environ["POSES"]).items():
        shoot([tuple(x) for x in st], float(os.environ.get("TURN", TURN)), f"{who}_{nm}.webp")
else:
    shoot(steps, TURN, f"{who}.webp")
