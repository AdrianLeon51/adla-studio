"""Wide dusk shot of the whole City for the 'world' section.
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
# dusk sky: navy zenith -> plum -> warm horizon
wd = bpy.data.worlds.new("Dusk"); sc.world = wd; wd.use_nodes = True
nt = wd.node_tree; nt.nodes.clear()
tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ")
mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs[1].default_value = -0.05; mr.inputs[2].default_value = 0.6; mr.clamp = True
ramp = nt.nodes.new("ShaderNodeValToRGB"); bg = nt.nodes.new("ShaderNodeBackground"); ow = nt.nodes.new("ShaderNodeOutputWorld")
def lin(h):
    h = h.lstrip("#"); c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return (*[((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c], 1)
els = ramp.color_ramp.elements; els[0].position = 0; els[0].color = lin("#ffb56a"); els[1].position = 1; els[1].color = lin("#0b1228")
e = els.new(0.3); e.color = lin("#7b4fa3"); e = els.new(0.62); e.color = lin("#1c2a58")
bg.inputs[1].default_value = 1.0
nt.links.new(tc.outputs["Generated"], sep.inputs[0])   # in a world shader this is the view direction
nt.links.new(sep.outputs["Z"], mr.inputs[0]); nt.links.new(mr.outputs[0], ramp.inputs[0])
nt.links.new(ramp.outputs[0], bg.inputs[0]); nt.links.new(bg.outputs[0], ow.inputs[0])
sun((62, 0, 25), 3.0, (1.0, 0.78, 0.6), "KEY")
sun((75, 0, 200), 0.8, (0.5, 0.6, 1.0), "FILL")
camera((-20, -45, 70), (0, 150, 22), lens=26)
render(os.path.join(out, "city-wide.webp"))
