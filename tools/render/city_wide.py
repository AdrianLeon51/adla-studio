"""Wide daylight shot of the whole City for the 'world' section.
blender -b City.blend --python tools/render/city_wide.py -- <out_dir> [scale]"""
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from common import *
out, scale = args()
for c in bpy.data.collections:
    if c.name.startswith(("REF_", "PALETTE", "Kit", "Cameras", "Balcony")):
        for o in c.all_objects: o.hide_render = True
setup_render(2600, 1100, scale, samples=48)
sc = bpy.context.scene; sc.render.film_transparent = False
# one flat sky colour (Ice #D4E3F0), no gradient
def lin(h):
    h = h.lstrip("#"); c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return (*[((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c], 1)
wd = bpy.data.worlds.new("Sky"); sc.world = wd; wd.use_nodes = True
bg = wd.node_tree.nodes["Background"]; bg.inputs[0].default_value = lin("#D4E3F0"); bg.inputs[1].default_value = 1.0
sc.view_settings.view_transform = "Standard"
sun((55, 0, 25), 2.4, (1.0, 0.93, 0.82), "KEY")
sun((72, 0, 200), 0.7, (0.8, 0.88, 1.0), "FILL")
camera((-20, -45, 70), (0, 150, 22), lens=26)
render(os.path.join(out, "city-wide.webp"))
