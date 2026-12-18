"""Pose helpers. Rotations are given in *view space* so no bone axes need to be known:
   'R' = screen right, 'U' = up, 'T' = toward the viewer. Positive angle = counter-clockwise looking down that axis
   (so +T on an arm that hangs down swings it toward screen-right, i.e. raises the character's left arm)."""
import bpy, math
from mathutils import Matrix, Vector

class View:
    def __init__(self, facing):            # facing: +1 camera on the -Y side (looks +Y), -1 camera on the +Y side
        self.R = Vector((facing, 0, 0))
        self.U = Vector((0, 0, 1))
        self.T = Vector((0, -facing, 0))
    def axis(self, name): return {"R": self.R, "U": self.U, "T": self.T}[name]

def rot(arm, view, bone, axis, deg):
    pb = arm.pose.bones[bone]
    ax = (arm.matrix_world.inverted().to_3x3() @ view.axis(axis)).normalized()
    head = pb.matrix.translation.copy()
    pb.matrix = Matrix.Translation(head) @ Matrix.Rotation(math.radians(deg), 4, ax) @ Matrix.Translation(-head) @ pb.matrix
    bpy.context.view_layer.update()

def move(arm, view, bone, r=0.0, u=0.0, t=0.0):
    """Translate a bone in view space (distance in armature units)."""
    pb = arm.pose.bones[bone]
    d = view.R * r + view.U * u + view.T * t
    d = arm.matrix_world.inverted().to_3x3() @ d
    m = pb.matrix.copy(); m.translation += d
    pb.matrix = m
    bpy.context.view_layer.update()

def apply(arm, view, steps):
    """steps: list of ('rot', bone, axis, deg) or ('move', bone, r, u, t)"""
    for s in steps:
        if s[0] == "rot": rot(arm, view, s[1], s[2], s[3])
        else: move(arm, view, s[1], *s[2:])

def silhouette(objs, view):
    """Bounds of evaluated meshes in view space: (rmin, rmax, umin, umax, centre world point)"""
    dg = bpy.context.evaluated_depsgraph_get()
    rs, us, ws = [], [], []
    for o in objs:
        e = o.evaluated_get(dg); me = e.to_mesh()
        for v in me.vertices:
            w = e.matrix_world @ v.co
            rs.append(w.dot(view.R)); us.append(w.dot(view.U)); ws.append(w)
        e.to_mesh_clear()
    return min(rs), max(rs), min(us), max(us), sum(ws, Vector()) / len(ws)
