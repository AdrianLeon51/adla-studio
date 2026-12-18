"""Shared helpers for the website renders. Run with:
    /Applications/Blender.app/Contents/MacOS/blender -b <source.blend> --python tools/render/<script>.py -- <out_dir> [scale]
Scripts never save the source .blend."""
import bpy, sys, os, math, mathutils

def args():
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = a[0] if a else "/tmp"
    scale = float(a[1]) if len(a) > 1 else 1.0
    os.makedirs(out, exist_ok=True)
    return out, scale

def setup_render(w, h, scale=1.0, samples=48):
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x = int(w * scale)
    sc.render.resolution_y = int(h * scale)
    sc.render.film_transparent = True
    sc.render.image_settings.file_format = "WEBP"
    sc.render.image_settings.color_mode = "RGBA"
    sc.render.image_settings.quality = 88
    try:
        sc.eevee.taa_render_samples = samples
    except Exception:
        pass
    # view transform: keep the flat, bright low-poly look
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    return sc

def world(color=(0.04, 0.06, 0.12), strength=0.6):
    sc = bpy.context.scene
    wd = sc.world or bpy.data.worlds.new("W")
    sc.world = wd
    wd.use_nodes = True
    bg = wd.node_tree.nodes.get("Background")
    bg.inputs[0].default_value = (*color, 1)
    bg.inputs[1].default_value = strength

def sun(rot_deg, energy, color=(1, 1, 1), name="SUN"):
    d = bpy.data.lights.new(name, "SUN"); d.energy = energy; d.color = color
    o = bpy.data.objects.new(name, d); bpy.context.scene.collection.objects.link(o)
    o.rotation_euler = [math.radians(x) for x in rot_deg]
    return o

def area(loc, target, energy, color, size, name="AREA"):
    d = bpy.data.lights.new(name, "AREA"); d.energy = energy; d.color = color; d.size = size
    o = bpy.data.objects.new(name, d); bpy.context.scene.collection.objects.link(o)
    o.location = loc
    look_at(o, target)
    return o

def look_at(obj, target):
    d = mathutils.Vector(target) - obj.location
    obj.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()

def camera(loc, target, lens=35, name="WEB_CAM"):
    d = bpy.data.cameras.new(name); d.lens = lens
    o = bpy.data.objects.new(name, d); bpy.context.scene.collection.objects.link(o)
    o.location = loc; look_at(o, target)
    bpy.context.scene.camera = o
    return o

def render(path):
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print("WROTE", path)
