"""Taro portrait for the website (transparent). Vera uses a real game frame (see README).
blender -b City.blend --python tools/render/portraits.py -- <out_dir> [scale]"""
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from common import *
out, scale = args()
for o in bpy.data.objects:
    if o.type in ("MESH", "ARMATURE", "FONT"): o.hide_render = True
for n in ("Taro_Armature", "Taro_Mesh"): bpy.data.objects[n].hide_render = False
tgt = (1.5, 6.8, 30.85)
setup_render(1200, 1500, scale, samples=64)
world((0.12, 0.16, 0.34), 2.2)
sun((58, 0, 35), 6.5, (1.0, 0.88, 0.76), "KEY")
area((-3.5, 2.5, 32.5), tgt, 600, (0.3, 0.9, 1.0), 4, "RIM")          # cyan rim from behind
cam = camera((2.97, 10.09, 31.0), tgt, lens=62)                 # slight three-quarter
render(os.path.join(out, "taro.webp"))
