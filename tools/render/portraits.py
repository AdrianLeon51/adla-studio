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
world((0.9, 0.95, 1.0), 1.1)                                   # bright daylight ambient
sun((58, 0, 35), 3.2, (1.0, 0.93, 0.84), "KEY")
sun((70, 0, -150), 0.9, (0.8, 0.88, 1.0), "FILL")
cam = camera((2.97, 10.09, 31.0), tgt, lens=62)                 # slight three-quarter
render(os.path.join(out, "taro.webp"))
