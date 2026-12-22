"""Measures joint gaps on the meshes, then breaks the engine on purpose to prove the collision test catches faults."""
src=open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'verify_collisions.py')).read()
pre,loop=src.split("for th in range(0,720,6):")
exec(pre)
# joints measured on the meshes' world matrices + cam contact on real cam vertices
wj=0;wc=0;wp=0;ws=0
import numpy as np
cv=np.array([v.co[:] for v in cam.data.vertices])
for th in range(0,720,3):
    pose(th);bpy.context.view_layer.update()
    for j in range(1,10):
        l=K.L if j==5 else K.LLJ[j]
        e_=rods[j].matrix_world@Vector((0,0,l*S)); wj=max(wj,(e_-pist[j].matrix_world.translation).length/S)
        if j!=5:
            a=rad(K.phi(j)-K.phi(5)); kp=rods[5].matrix_world@Vector((-K.RK*sin(a)*S,0,K.RK*cos(a)*S)); wj=max(wj,(kp-rods[j].matrix_world.translation).length/S)
        a=rad(K.phi(j)); pv=pist[j].matrix_world.translation; ws=max(ws,abs(pv.x*cos(a)+pv.z*sin(a))/S)
        for t in("in","ex"):
            y=(CAMY[t]-.22)*S; b=TAP[j,t].matrix_world.translation
            r=np.hypot(cv[:,0],cv[:,2]); m=(abs(cv[:,1]-y)<1e-4)&(r>6.2*S); w=np.array(cam.matrix_world)[:3,:3]
            q=cv[m]@w.T; ang=np.arctan2(q[:,2],q[:,0])-math.atan2(b.z,b.x); ang=(ang+pi)%(2*pi)-pi; k=np.argmin(abs(ang))
            wc=max(wc,abs(r[m][k]-math.hypot(b.x,b.z))/S)
            top=PUSH[j,t].matrix_world@Vector((0,0,S)); rk=ROCK[j,t].matrix_world@Vector((0,-2.3*S,-.16*S)); wp=max(wp,(top-rk).length/S)
cp=max((crank.matrix_world@Vector((0,0,K.R*S))-rods[5].matrix_world.translation).length/S for th in range(0,720,30) if not pose(th) and not bpy.context.view_layer.update())
print(f"RES joints gap {wj:.6f} in | crankpin {cp:.6f} | piston off bore axis {ws:.6f} | cam-tappet gap {wc:.4f} | pushrod-rocker {wp:.6f}")
seen=[sorted(range(1,10),key=lambda j:next((t for t in range(0,1440) if K.lifts(j,t%720)[2]==0),9e9))]
print("RES firing order",seen[0])
# positive control: push the cylinder-3 pistons sideways 0.3 in, lengthen link rod 7 by 3 in
_p=pose
def pose(th,f=None):
    _p(th); pist[3].location.x+=.03; rods[7].scale=(1,1,1.35)
hits.clear();base.clear()
for k in ft: ft[k]=None
exec(("for th in range(0,720,60):"+loop).replace("HIT","CONTROL"))
