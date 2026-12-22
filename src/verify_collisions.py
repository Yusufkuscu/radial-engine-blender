"""Mesh-level BVH collision test over two crank turns (120 poses). Prints a HIT line per colliding pair."""
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))  # also works with: blender -b -P
from engine import *
from mathutils.bvhtree import BVHTree
from itertools import combinations
sc.view_layers[0].update()
base={}
def tree(o):
    if o.name not in base:
        me=o.data; me.calc_loop_triangles(); base[o.name]=([v.co.copy() for v in me.vertices],[tuple(t.vertices) for t in me.loop_triangles])
    v,t=base[o.name]; M=o.matrix_world
    return BVHTree.FromPolygons([M@c for c in v],t)
fixed=[o for o in cyl]+[case]
grp={}
for j in range(1,10):
    grp[f"piston{j}"]=pist[j];grp[f"rod{j}"]=rods[j]
    for t in("in","ex"): grp[f"valve_{t}{j}"]=VAL[j,t];grp[f"push_{t}{j}"]=PUSH[j,t];grp[f"tap_{t}{j}"]=TAP[j,t];grp[f"rock_{t}{j}"]=ROCK[j,t]
grp["crank"]=crank;grp["cam"]=cam
ft={o.name:None for o in fixed}
import collections
hits=collections.defaultdict(list)
def skip(a,b):
    s={a,b}
    if a.startswith("rod") and b.startswith("rod"): return "rod5" in s          # pinned to the master flange
    if "crank" in s and "rod5" in s: return True                                 # crankpin bearing
    if a[:3]!=b[:3] and a[-1]==b[-1]:
        k={a.split("_")[0].rstrip("0123456789"),b.split("_")[0].rstrip("0123456789")}
        if k in({"push","tap"},{"push","rock"},{"rock","valve"},{"piston","rod"}): return a.split("_")[-1][:2]==b.split("_")[-1][:2] or "piston" in k
    if "cam" in s and any(x.startswith("tap") for x in s): return True
    return False
for th in range(0,720,6):
    pose(th); bpy.context.view_layer.update()
    T={n:tree(o) for n,o in grp.items()}
    if ft[fixed[0].name] is None:
        for o in fixed: ft[o.name]=tree(o)
    bb={}
    for a,b in combinations(T,2):
        if skip(a,b): continue
        if (grp[a].matrix_world.translation-grp[b].matrix_world.translation).length>2.2 and "cam" not in(a,b) and "crank" not in (a,b): continue
        if T[a].overlap(T[b]): hits[a.rstrip('0123456789')+" x "+b.rstrip('0123456789')].append((th,a,b))
    for a in T:
        for n in ft:
            if a.startswith(("valve","rock")) and n.startswith("head"): continue
            if T[a].overlap(ft[n]): hits[a.rstrip('0123456789')+" x "+n.rstrip('0123456789 ')].append((th,a,n))
for k,v in sorted(hits.items(),key=lambda x:-len(x[1])): print("HIT",k,len(v),v[:2])
print("COLLISION TEST DONE, classes:",len(hits))
