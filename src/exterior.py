"""Everything that closes the engine: front cylinder halves, nose case, propeller, blower, plugs."""
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))  # also works with: blender -b -P
from engine import *
import random
FRONT={}   # cylinder -> parts that close the section
NOSE=[];PROP=[];REAR=[]
ENAMEL=mat("grey enamel",(.20,.22,.24),.0,.32); BLK=mat("propeller black",(.012,.012,.013),0,.45); PROPM=mat("propeller aluminium",(.72,.73,.75),1,.22); CER=mat("ceramic",(.75,.72,.65),0,.25); LEAD=mat("ignition braid",(.45,.43,.40),1,.45); BLUED=mat("exhaust stack",(.22,.17,.15),1,.4)
def curve(n,pts,r,m):
    cu=bpy.data.curves.new(n,"CURVE");cu.dimensions="3D";cu.bevel_depth=r*S;cu.bevel_resolution=5;cu.resolution_u=10;cu.use_fill_caps=True
    sp=cu.splines.new("BEZIER");sp.bezier_points.add(len(pts)-1)
    for p,q in zip(sp.bezier_points,pts): p.co=Vector(q)*S;p.handle_left_type=p.handle_right_type="AUTO"
    cu.materials.append(m);o=bpy.data.objects.new(n,cu);sc.collection.objects.link(o);return o
def bolts(bm,n,rad_,y0,y1,r=.17,off=0,mi=0):
    for i in range(n):
        a=2*pi*i/n+off; lathe(bm,solid(r,y0,y1,.03),axis='y',c=(rad_*sin(a),0,rad_*cos(a)),seg=6,mi=mi)
for j in range(1,10):
    L_=[]
    bm=bmesh.new();lathe(bm,barrel,180,360,48);L_.append(obj(f"barrel front {j}",bm,[DARK]))
    bm=bmesh.new();lathe(bm,head,180,360,48)
    for s in(-1,1): rbox(bm,s,True)
    # rocker cover bolts
    for s in(-1,1):
        d=Vector((s*sin(rad(TILT)),cos(rad(TILT))));nn=Vector((d.y,-d.x));q=Vector((0,SPH))
        for rr in(5.62,9.08):
            for hh in(-.62,.62):
                p=q+d*rr+nn*hh;lathe(bm,solid(.13,-5.62,-5.3,.03),axis='y',c=(p.x,0,p.y),seg=6,mi=1)
    L_.append(obj(f"head front {j}",bm,[ALU,STEEL]))
    # flange studs
    bm=bmesh.new()
    for i in range(8):
        a=rad(180+22.5*(i+.5)); lathe(bm,solid(.15,10.45,10.85,.03),c=(3.35*cos(a),3.35*sin(a),0),seg=6)
    L_.append(obj(f"studs {j}",bm,[STEEL]))
    # front spark plug + lead
    bm=bmesh.new();lathe(bm,solid(.42,0,.5,.05),seg=6,mi=0);lathe(bm,solid(.3,.5,1.0),seg=24,mi=1);lathe(bm,solid(.36,1.0,1.7),seg=24,mi=2)
    pl=obj(f"spark plug {j}",bm,[STEEL,CER,BRASS]); pl["loc"]=(0,-3.55,18.35);pl["tilt"]=1.15;L_.append(pl)
    L_.append(curve(f"lead {j}",[(0,-5.05,19.05),(0,-6.2,18.6),(.0,-6.6,15.5),(0,-5.9,11.5),(0,-4.6,9.0)],.13,LEAD))
    # pushrod covers
    for t,s in(("in",1),("ex",-1)):
        a=rad(DEL); q=Vector((0,SPH));d=Vector((s*sin(rad(TILT)),cos(rad(TILT))));e_=q+d*5.6
        b_=(s*7.75*sin(a),CAMY[t],7.75*cos(a)); en=(e_.x,-4.65,e_.y)
        v=Vector(en)-Vector(b_)
        bm=bmesh.new();lathe(bm,tube(.27,.36,0,v.length),seg=24);lathe(bm,tube(.28,.5,0,.55),seg=24);lathe(bm,tube(.28,.48,v.length-.7,v.length-.2),seg=24)
        o=obj(f"pushrod cover {t} {j}",bm,[STEEL]);o["loc"]=b_;o["dir"]=tuple(v);L_.append(o)
    R0=Matrix.Rotation(-rad(K.phi(j)),4,'Y')
    for o in L_:
        M=R0
        if "loc" in o:
            M=R0@Matrix.Translation(Vector(o["loc"])*S)
            M=M@(Vector(o["dir"]).to_track_quat('Z','Y').to_matrix().to_4x4() if "dir" in o else Matrix.Rotation(o["tilt"],4,'X'))
        o.matrix_world=M
    FRONT[j]=L_
    # rear: intake pipe, exhaust stack, rear plug (always present)
    a=curve(f"intake pipe {j}",[(2.0,6.3,8.2),(3.1,6.6,11),(3.6,6.0,15),(3.3,4.2,18.2),(2.9,2.9,18.9)],.72,ALU)
    b=curve(f"exhaust stack {j}",[(-2.7,2.7,18.9),(-3.3,4.2,19.0),(-3.7,6.0,18.4),(-3.8,7.6,17.2)],.80,BLUED)
    for o in(a,b): o.matrix_world=R0
    cyl.append(b); REAR.append(a)
# closed front of the main case, nose dome, propeller shaft hub
bm=bmesh.new()
for j in range(9):
    c=270 if False else 90+40*j+20
    lathe(bm,tube(9.75,10.15,-3.3,0),c-2.6,c+2.6,4,axis='y')
lathe(bm,[(9.75,-3.2),(10.15,-3.2),(10.15,-3.6),(7.6,-3.9),(7.6,-3.5)],axis='y',seg=144)
dm=[(7.75,-3.6),(8.6,-3.75),(8.6,-4.0),(7.75,-4.1),(7.7,-5.3)]+[(2.3+5.4*cos(rad(a)),-5.3-4.2*sin(rad(a))) for a in range(8,86,6)]+[(2.3,-9.5),(2.3,-10.1),(1.6,-10.1),(1.6,-9.2)]
dm+=[(2.0+5.2*cos(rad(a)),-5.2-3.9*sin(rad(a))) for a in range(80,-1,-8)]+[(7.3,-3.6)]
lathe(bm,dm,axis='y',seg=144,mi=1)
bolts(bm,27,8.25,-4.2,-3.95,mi=2); bolts(bm,8,1.98,-10.3,-10.05,.12,mi=2)
for j in range(9):   # ribs on the nose
    a=rad(40*j+20)
    pts=[(2.6+5.2*cos(rad(q)),-5.3-4.25*sin(rad(q))) for q in range(0,81,8)]
    for (r0,y0),(r1,y1) in zip(pts,pts[1:]):
        vs=[]
        for r_,y_,k in((r0,y0,0),(r1,y1,0),(r1,y1,1),(r0,y0,1)):
            for w in(-.1,.1):
                rr=r_+(.12 if k else -.3); vs.append(bm.verts.new(((rr*sin(a)+w*cos(a))*S,(y_-(.10 if k else -.1))*S,(rr*cos(a)-w*sin(a))*S)))
        for f in((0,2,4,6),(1,3,5,7),(6,4,5,7),(0,6,7,1),(2,4,5,3)): bm.faces.new([vs[i] for i in f]).material_index=1
NOSE.append(obj("nose case",bm,[CASE,ENAMEL,STEEL]))
bm=bmesh.new();lathe(bm,[(8.75+.28*cos(rad(a)),-4.6+.28*sin(rad(a))) for a in range(0,360,30)],axis='y',seg=144);NOSE.append(obj("ignition ring",bm,[LEAD]))
# propeller, two blades, 9 ft diameter
bm=bmesh.new()
lathe(bm,[(1.16,-11.0),(2.5,-11.0),(2.6,-11.1),(2.6,-13.9),(2.5,-14.0),(1.16,-14.0)],axis='y',seg=64,mi=0);lathe(bm,solid(1.5,-15.1,-13.9,.12),axis='y',seg=8,mi=2);bolts(bm,8,2.1,-14.2,-13.95,.16,mi=2)
for sgn in(1,-1):
    lathe(bm,tube(.0001,1.75,1.6,6.6) if False else [(.0001,1.6),(1.75,1.6),(1.85,1.7),(1.85,4.2),(1.7,4.3),(1.7,5.6),(1.95,5.7),(1.95,6.2),(1.6,6.3),(.0001,6.3)],seg=48,c=(0,-12.5,0),mi=0) if sgn==1 else None
def blade(sgn):
    bm=bmesh.new();secs=[];n=24
    for i in range(33):
        u=i/32; z=5.5+u*48.5
        ch=1.5+ (4.3*min(1,(u/.38))**1.3 if u<.38 else 4.3*(1-((u-.38)/.62)**2*.42)); 
        if u>.93: ch*=max(.12,math.sqrt(max(0,1-((u-.93)/.07)**2)))
        th_=1.5*(1-u)**3+.32*(1-u)+.10; tw=rad(62-46*u**.62); sec=[]
        for k in range(n):
            q=2*pi*k/n; x=ch*cos(q); y=th_*sin(q)*(1 if sin(q)<0 else .55+.45*(1-min(1,u*4)))
            sec.append(bm.verts.new(((x*cos(tw)-y*sin(tw))*sgn*S,(-12.5+(x*sin(tw)+y*cos(tw)))*S,z*sgn*S)))
        secs.append(sec)
    for A,B in zip(secs,secs[1:]):
        for k in range(n):
            f=bm.faces.new([A[k],A[(k+1)%n],B[(k+1)%n],B[k]])
    bm.faces.new(secs[0]);bm.faces.new(secs[-1])
    return obj(f"blade {sgn}",bm,[PROPM])
hub=obj("propeller hub",bm,[STEEL,PROPM,DARK])
bm=bmesh.new();lathe(bm,[(.0001,1.6),(1.75,1.6),(1.85,1.7),(1.85,4.2),(1.7,4.3),(1.7,5.6),(1.95,5.7),(1.95,6.2),(1.6,6.3),(.0001,6.3)],seg=48,c=(0,-12.5,0));bmesh.ops.rotate(bm,verts=bm.verts,cent=(0,0,0),matrix=Matrix.Rotation(pi,3,'Y'));hub2=obj("propeller hub 2",bm,[STEEL])
PROP+=[hub,hub2,blade(1),blade(-1)]
# blower and accessory case
bm=bmesh.new()
lathe(bm,[(.0001,4.4),(9.6,4.4),(9.6,4.8),(9.0,4.9),(9.0,7.4),(8.6,7.8),(6.2,8.6),(6.0,9.0),(6.0,12.5),(5.7,12.9),(.0001,12.9)],axis='y',seg=144,mi=0);bolts(bm,27,9.3,4.75,5.05,mi=1)
for x,z,r_,l_ in((-3,2.6,1.5,17),(3,2.6,1.5,17),(0,-2.6,1.7,16.5),(0,3.9,.9,15)): lathe(bm,solid(r_,12.7,l_,.15),axis='y',c=(x,0,z),mi=2)
REAR.append(obj("blower and accessory case",bm,[ENAMEL,STEEL,DARK]))
# finer look: rounded edge highlights and surface variation
for m in bpy.data.materials:
    if m.name in("combustion","port"): continue
    nt_=m.node_tree;b_=nt_.nodes.get("Principled BSDF")
    if not b_: continue
    bv=nt_.nodes.new("ShaderNodeBevel");bv.samples=2;bv.inputs[0].default_value=.0045
    l=b_.inputs["Normal"].links
    if l: nt_.links.new(bv.outputs[0],l[0].from_node.inputs["Normal"])
    else: nt_.links.new(bv.outputs[0],b_.inputs["Normal"])
    t=nt_.nodes.new("ShaderNodeTexNoise");t.inputs["Scale"].default_value=9;t.inputs["Detail"].default_value=6;o_=nt_.nodes.new("ShaderNodeTexCoord");nt_.links.new(o_.outputs["Object"],t.inputs["Vector"])
    mr=nt_.nodes.new("ShaderNodeMapRange");ro=b_.inputs["Roughness"].default_value;mr.inputs["To Min"].default_value=ro*(.95 if 'propeller' in m.name else .8);mr.inputs["To Max"].default_value=ro*(1.08 if 'propeller' in m.name else 1.25);nt_.links.new(t.outputs[0],mr.inputs[0]);nt_.links.new(mr.outputs[0],b_.inputs["Roughness"])
