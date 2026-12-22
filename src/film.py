"""Shot timing, camera, explode / close animation and lighting for the 21 s film (504 frames, 24 fps)."""
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))  # also works with: blender -b -P
from exterior import *
FPS=24;N_=504   # 21 s
ease=lambda x:(lambda x:x*x*x*(x*(6*x-15)+10))(max(0,min(1,x)))
A,B,C,D=1,85,205,361
def speed(f):
    if f<B: return 3.5
    if f<C: return 5
    if f<D: return 2.5
    return 2.5+21.5*ease((f-(D+55))/60)
TH=[0,20.0]
for f in range(1,N_+2): TH.append(TH[-1]+speed(f))
def explode(f): return ease((f-(C+6))/50)*(1-ease((f-(C+100))/50)) if C<=f<D else 0
ORDER=[1,3,5,7,9,2,4,6,8]
def close_(f,k): return ease((f-(D+3+3*k))/36)
FO=[o for j in FRONT for o in FRONT[j]]
def setall(f,key=True):
    pose(TH[f],f if key else None); e=explode(f)
    def d(o,v):
        o.delta_location=v
        if key:o.keyframe_insert("delta_location",frame=f)
    for j in range(1,10):
        r=pol(K.phi(j),7.5*e)
        for o in [x for x in cyl if x.name.endswith(f" {j}")]+[VAL[j,t] for t in("in","ex")]+[SPR[j,t] for t in("in","ex")]+[ROCK[j,t] for t in("in","ex")]+[FL[j]]: d(o,r)
        for t in("in","ex"):
            for o in(PUSH[j,t],TAP[j,t]): d(o,(0,-1.25*e,0))
    d(cam,(0,-1.25*e,0)); d(case,(0,1.3*e,0))
    for o in REAR: d(o,(0,2.7*e,0))
    vis=f>=D
    for k,j in enumerate(ORDER):
        c=close_(f,k)
        for o in FRONT[j]: d(o,(0,-20*(1-c),0)); o.hide_render=o.hide_viewport=not vis; key and o.keyframe_insert("hide_render",frame=f)
    c=close_(f,5)
    for o in NOSE: d(o,(0,-21*(1-c),0)); o.hide_render=not vis; key and o.keyframe_insert("hide_render",frame=f)
    c=close_(f,9)
    for o in PROP:
        d(o,(0,-24*(1-c),0)); o.rotation_euler=(0,-rad(TH[f]),0); o.hide_render=not vis
        if key:o.keyframe_insert("hide_render",frame=f);o.keyframe_insert("rotation_euler",frame=f)
    # camera
    if f<B: u=(f-A)/(B-A); camera(-30+16*u,10-3*u,6.0+.8*u,(-.12,-.1,.02)); cd.lens=62; foc=6.0+.8*u-.15
    elif f<C: u=(f-B)/(C-B); camera(-28+40*ease(u),7+3*sin(pi*u),18.6-.8*u,(0,0,0)); cd.lens=70; foc=17.8
    elif f<D: u=(f-C)/(D-C); camera(-38-20*sin(pi*u),12+5*sin(pi*u),18.4+5.6*e,(0,.45*e,0)); cd.lens=70; foc=18.2+5.6*e
    else: u=(f-D)/(N_-D); camera(-38+20*ease(u),12-17*ease(u),18.4-1.6*u,(0,-.25*u,0)); cd.lens=70; foc=17.6-1.6*u
    cd.dof.focus_distance=foc
    if key:
        for p in("location","rotation_euler"): co.keyframe_insert(p,frame=f)
        cd.keyframe_insert("lens",frame=f);cd.dof.keyframe_insert("focus_distance",frame=f)
area("front soft",(-2.5,-10,3),(5,5),330,(1,.97,.93)); area("hub kick",(2.5,-6,-2.5),(1.6,1.6),90,(1,.9,.8)); area("back strip",(-3,7,5),(6,1.2),420,(.7,.82,1))
for n_,p_ in(("key",360),("rimL",560),("rimR",560)): bpy.data.lights[n_].energy=p_
bg=w_.node_tree.nodes["Background"];bg.inputs[0].default_value=(.0045,.0055,.008,1)
# fire: hot core, orange edge, turbulence
tx=nt.nodes.new("ShaderNodeTexNoise");tx.inputs["Scale"].default_value=11;tx.inputs["Detail"].default_value=5
rp=nt.nodes.new("ShaderNodeValToRGB");rp.color_ramp.elements[0].position=.35;rp.color_ramp.elements[0].color=(1,.07,.004,1);rp.color_ramp.elements[1].position=.68;rp.color_ramp.elements[1].color=(1,.42,.07,1)
tc=nt.nodes.new("ShaderNodeTexCoord");nt.links.new(tc.outputs["Object"],tx.inputs["Vector"]);nt.links.new(tx.outputs[0],rp.inputs[0]);nt.links.new(rp.outputs[0],e.inputs[0]) if False else None
em=[n for n in nt.nodes if n.type=="EMISSION"][0];nt.links.new(rp.outputs[0],em.inputs[0]);mu.inputs[1].default_value=3.2
cd.dof.use_dof=True;cd.dof.aperture_fstop=.55
sc.render.resolution_x=1920;sc.render.resolution_y=1080;sc.render.fps=FPS;sc.frame_start=1;sc.frame_end=N_
sc.cycles.samples=96;sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.02;sc.cycles.max_bounces=6;sc.cycles.sample_clamp_indirect=4
sc.render.use_motion_blur=True;sc.render.motion_blur_shutter=.5

# matte propeller: polished blades clip to white in the key light
_p=bpy.data.materials["propeller aluminium"];_b=_p.node_tree.nodes["Principled BSDF"]
_b.inputs["Base Color"].default_value=(.045,.048,.052,1);_b.inputs["Metallic"].default_value=0
for _l in list(_b.inputs["Roughness"].links): _p.node_tree.links.remove(_l)
_b.inputs["Roughness"].default_value=.45
sc.cycles.samples=48
