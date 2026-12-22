"""Bakes the whole film into one self-contained .blend: blend/wasp_film.blend"""
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))  # also works with: blender -b -P
from film import *
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","blend");os.makedirs(OUT,exist_ok=True)
for f in range(0,N_+2): setall(f)
for o in bpy.data.objects: o.hide_viewport=False
CUTS=(B,C)   # first frame of each hard camera cut
def curves(a):
    for l in a.layers:
        for s_ in l.strips:
            for cb in s_.channelbags: yield from cb.fcurves
cam_actions={a.name for a in (co.animation_data and co.animation_data.action,cd.animation_data and cd.animation_data.action) if a}
for a in bpy.data.actions:
    for fc in curves(a):
        kp=fc.keyframe_points
        if a.name in cam_actions:
            # new angle starts half a frame early, so motion blur never mixes two shots
            for c in CUTS: kp.insert(c-.5,fc.evaluate(c),options={"FAST"})
            fc.update()
        v=[0 if "hide" in fc.data_path or (a.name in cam_actions and round(k.co[0],2)+1 in CUTS) else 1 for k in kp]
        kp.foreach_set("interpolation",v);fc.update()
sc.render.filepath="//../output/frames/f_";sc.render.image_settings.file_format="PNG";sc.render.use_overwrite=False
sc.cycles.device="GPU";sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(os.path.join(OUT,"wasp_film.blend")),compress=True)
print("SAVED",os.path.abspath(os.path.join(OUT,"wasp_film.blend")))
