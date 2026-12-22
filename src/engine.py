"""Core engine geometry, materials and the pose(theta) function. Units: inches * 0.1.
One crank angle drives every moving part."""
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))  # also works with: blender -b -P
import bpy,bmesh,math,sys,os
from math import sin,cos,pi,radians as rad
from mathutils import Vector,Matrix
from mathutils.geometry import tessellate_polygon
import kinematics as K
S=0.1
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
# ---------- materials
def mat(n,col,metal=1,rough=.35,bump=0,emit=None):
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; b=nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value=(*col,1); b.inputs["Metallic"].default_value=metal; b.inputs["Roughness"].default_value=rough
    if bump:
        t=nt.nodes.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value=60
        o=nt.nodes.new("ShaderNodeTexCoord"); nt.links.new(o.outputs["Object"],t.inputs["Vector"])
        u=nt.nodes.new("ShaderNodeBump"); u.inputs["Strength"].default_value=bump; u.inputs["Distance"].default_value=.01
        nt.links.new(t.outputs[0],u.inputs["Height"]); nt.links.new(u.outputs[0],b.inputs["Normal"])
    return m
ALU=mat("cast aluminium",(.62,.63,.65),1,.42,.25); STEEL=mat("steel",(.50,.51,.53),1,.24); DARK=mat("dark steel",(.10,.105,.115),1,.38)
RED=mat("section paint",(.42,.012,.008),0,.42); BRASS=mat("bronze",(.72,.42,.14),1,.25); GOLD=mat("master rod",(.80,.50,.18),1,.28)
PIST=mat("piston alloy",(.80,.80,.82),1,.28); CASE=mat("crankcase",(.16,.17,.19),1,.5,.3); HOT=mat("exhaust valve",(.38,.20,.12),1,.35); PORT=mat("port",(.012,.012,.014),0,.8)
FIRE=bpy.data.materials.new("combustion"); FIRE.use_nodes=True; nt=FIRE.node_tree; nt.nodes.clear()
o=nt.nodes.new("ShaderNodeOutputMaterial"); e=nt.nodes.new("ShaderNodeEmission"); oi=nt.nodes.new("ShaderNodeObjectInfo"); tr=nt.nodes.new("ShaderNodeBsdfTransparent"); mx=nt.nodes.new("ShaderNodeMixShader"); mu=nt.nodes.new("ShaderNodeMath"); mu.operation='MULTIPLY'; mu.inputs[1].default_value=9
e.inputs[0].default_value=(1,.30,.05,1); sep=nt.nodes.new("ShaderNodeSeparateColor")
nt.links.new(oi.outputs["Color"],sep.inputs[0]); nt.links.new(sep.outputs[0],mu.inputs[0]); nt.links.new(mu.outputs[0],e.inputs[1])
nt.links.new(sep.outputs[0],mx.inputs[0]); nt.links.new(tr.outputs[0],mx.inputs[1]); nt.links.new(e.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],o.inputs[0])
# ---------- geometry (local frame: z radial, x tangential, y axial; front = -y)
def obj(n,bm,mats,smooth=True):
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    me=bpy.data.meshes.new(n); bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(m)
    if smooth:
        me.shade_smooth() if hasattr(me,"shade_smooth") else None
        me.set_sharp_from_angle(angle=rad(32))
    ob=bpy.data.objects.new(n,me); sc.collection.objects.link(ob); return ob
def lathe(bm,prof,a0=0,a1=360,seg=48,axis='z',c=(0,0,0),mi=0,capmi=0):
    """revolve closed (r,h) polygon around axis"""
    full=abs(a1-a0)>=360; n=seg if full else seg+1; rings=[]
    for i in range(n):
        a=rad(a0+(a1-a0)*i/seg); ring=[]
        for r,h in prof:
            p=(r*cos(a),r*sin(a),h) if axis=='z' else (r*cos(a),h,r*sin(a))
            ring.append(bm.verts.new(((p[0]+c[0])*S,(p[1]+c[1])*S,(p[2]+c[2])*S)))
        rings.append(ring)
    m=len(prof)
    for i in range(seg):
        A=rings[i];B=rings[(i+1)%n]
        for k in range(m):
            q=[A[k],A[(k+1)%m],B[(k+1)%m],B[k]]
            f=bm.faces.new(q); f.material_index=mi
    if not full:
        tri=tessellate_polygon([[Vector((r,h,0)) for r,h in prof]])
        for ring in (rings[0],rings[-1]):
            for t in tri:
                f=bm.faces.new([ring[x] for x in t]); f.material_index=capmi
def solid(r,h0,h1,ch=.05): return [(0.0001,h0),(r-ch,h0),(r,h0+ch),(r,h1-ch),(r-ch,h1),(0.0001,h1)]
def tube(r0,r1,h0,h1,ch=.04): return [(r0,h0),(r1-ch,h0),(r1,h0+ch),(r1,h1-ch),(r1-ch,h1),(r0,h1)]
def ycyl(bm,x,z,r,y0,y1,mi=0,r0=None,seg=32):
    lathe(bm,tube(r0,r,y0,y1) if r0 else solid(r,y0,y1),axis='y',c=(x,0,z),mi=mi,seg=seg)
def prism(bm,pts,y0,y1,mi=0):
    a=[bm.verts.new((x*S,y0*S,z*S)) for x,z in pts]; b=[bm.verts.new((x*S,y1*S,z*S)) for x,z in pts]; n=len(pts)
    for i in range(n): bm.faces.new([a[i],a[(i+1)%n],b[(i+1)%n],b[i]]).material_index=mi
    for t in tessellate_polygon([[Vector((x,z,0)) for x,z in pts]]):
        bm.faces.new([a[i] for i in t]).material_index=mi; bm.faces.new([b[i] for i in t]).material_index=mi
def place(ob,p): # phi -> rotation about Y: z -> (-sin,0,cos)
    ob.rotation_euler=(0,-rad(p),0)
def pol(p,r): return Vector((-r*sin(rad(p))*S,0,r*cos(rad(p))*S))
# cylinder barrel + head, rear half kept, cut face painted
SPH=15.36;SR=3.31;TILT=27   # ESTIMATE combustion dome and valve angle
barrel=[(2.875,8.5),(3.06,8.5),(3.06,10.15),(3.62,10.15),(3.62,10.5),(3.08,10.5)]
h=11.0
while h<16.1: barrel+=[(3.08,h),(3.75,h+.03),(3.75,h+.10),(3.08,h+.13)]; h+=.36
barrel+=[(3.08,16.4),(2.875,16.4)]
dome=[(SR*sin(rad(a)),SPH+SR*cos(rad(a))) for a in range(0,61,5)]  # inner, axis->edge
dome=[(max(r,.0001),z) for r,z in dome]
head=dome+[(2.875,16.4),(3.45,16.4),(3.45,16.65)]
h=16.7
while h<19.6:
    ro=4.1 if h<18.4 else 4.1-(h-18.4)*.8
    head+=[(3.45,h),(ro,h+.03),(ro,h+.11),(3.45,h+.14)]; h+=.34
head+=[(3.3,19.9),(2.2,20.35),(.0001,20.45)]
def rrect(r0,r1,hw,rad_,ins=0,n=6):
    """rounded rectangle in valve frame: (tangential, along)"""
    r0+=ins;r1-=ins;hw-=ins;q=max(rad_-ins,.05);P=[]
    for cx,cz,a0 in((hw-q,r1-q,0),(-hw+q,r1-q,90),(-hw+q,r0+q,180),(hw-q,r0+q,270)):
        for i in range(n+1): a=rad(a0+90*i/n);P.append((cx+q*cos(a),cz+q*sin(a)))
    return P
def loft(bm,s,loops,mi,cap=None):
    d=Vector((s*sin(rad(TILT)),cos(rad(TILT))));nn=Vector((d.y,-d.x));q=Vector((0,SPH));R_=[]
    for P,y,m in loops:
        R_.append(([bm.verts.new(((q+d*z+nn*x).x*S,y*S,(q+d*z+nn*x).y*S)) for x,z in P],m))
    for (A,_),(B,m) in zip(R_,R_[1:]):
        for i in range(len(A)): bm.faces.new([A[i],A[(i+1)%len(A)],B[(i+1)%len(A)],B[i]]).material_index=m
    if cap is not None: bm.faces.new(R_[-1][0]).material_index=cap
def rbox(bm,s,front=False):
    o=lambda i=0:rrect(5.35,9.35,1.36,.7,i)
    if front:
        loft(bm,s,[(o(),0,0),(o(),-4.9,0),(o(-.14),-4.9,0),(o(-.14),-5.15,0),(o(-.02),-5.2,0),(o(.12),-5.5,0),(o(.35),-5.72,0),(o(.62),-5.80,0)],0,0)
    else:
        loft(bm,s,[(o(.24),1.3,0),(o(.24),0,0),(o(),0,1),(o(),1.4,0),(o(.12),1.65,0),(o(.35),1.75,0)],0,0)
        loft(bm,s,[(o(.23),1.25,0),(o(.3),1.3,0)],0,0)
cyl=[]
for j in range(1,10):
    bm=bmesh.new(); lathe(bm,barrel,0,180,48,mi=0,capmi=1); a=obj(f"barrel {j}",bm,[DARK,RED])
    bm=bmesh.new(); lathe(bm,head,0,180,48,mi=0,capmi=1)
    for s in (-1,1): # ports drawn in the cut plane, seat -> outside
        pts=[];ce=[(1.50,18.31),(1.95,19.05),(2.7,19.25),(3.4,18.85),(3.75,18.6)];w=[.95,.8,.62,.55,.5]
        up=[];dn=[]
        for i,(x,z) in enumerate(ce):
            x0,z0=ce[max(i-1,0)];x1,z1=ce[min(i+1,4)];t=Vector((x1-x0,z1-z0)).normalized();nx=Vector((-t.y,t.x))
            up.append((x+nx.x*w[i],z+nx.y*w[i]));dn.append((x-nx.x*w[i],z-nx.y*w[i]))
        prism(bm,[(s*x,z) for x,z in up+dn[::-1]],-.012,.02,2)
        # guide + rocker box
        d=Vector((s*sin(rad(TILT)),cos(rad(TILT))));nn=Vector((d.y,-d.x));q=Vector((0,SPH))
        def bx(r0,r1,hw,y0,y1,m):
            prism(bm,[tuple(q+d*r0+nn*hw),tuple(q+d*r1+nn*hw),tuple(q+d*r1-nn*hw),tuple(q+d*r0-nn*hw)],y0,y1,m)
        bx(4.75,5.55,.34,-.05,.3,3)
        rbox(bm,s)
    b=obj(f"head {j}",bm,[ALU,RED,PORT,BRASS])
    for o_ in (a,b): place(o_,K.phi(j)); cyl.append(o_)
# crankcase: rear half ring segments + rear plate
bm=bmesh.new()
for j in range(9):
    c=90+40*j+20
    lathe(bm,tube(9.75,10.15,0,3.3),c-2.6,c+2.6,4,axis='y',mi=0,capmi=0)
lathe(bm,tube(9.75,10.15,3.15,4.3),axis='y',seg=144)
lathe(bm,tube(2.0,9.8,4.0,4.35),axis='y',seg=96)
lathe(bm,tube(1.7,2.6,2.9,4.4),axis='y',mi=2)
for j in range(9):
    a=rad(40*j+20); u=Vector((cos(a),sin(a)));v=Vector((-sin(a),cos(a)))
    prism(bm,[tuple(u*2.6+v*.12),tuple(u*9.8+v*.12),tuple(u*9.8-v*.12),tuple(u*2.6-v*.12)],3.3,4.05)
case=obj("crankcase rear half",bm,[CASE,RED,BRASS])
# crank: +z = crankpin
bm=bmesh.new()
ycyl(bm,0,0,1.65,1.75,6,0); ycyl(bm,0,0,1.45,-9.6,-1.7,0); ycyl(bm,0,0,1.15,-14.2,-9.5,0); ycyl(bm,0,K.R,1.28,-1.8,1.85,0)
ycyl(bm,0,K.R,.6,-1.95,-1.78,1)
def web(y0,y1,w):
    pts=[(w*cos(a),K.R+w*sin(a)) for a in [pi*i/16 for i in range(17)]]+[(1.75*cos(a),1.75*sin(a)) for a in [pi+pi*i/16 for i in range(17)]]
    prism(bm,pts,y0,y1,0)
web(1.15,1.75,1.55); web(-1.75,-1.15,1.55)
cw=[(6.9*cos(a),6.9*sin(a)) for a in [rad(208+124*i/24) for i in range(25)]]+[(1.9,-.6),(-1.9,-.6)]
prism(bm,cw,1.2,2.7,0)
crank=obj("crankshaft",bm,[STEEL,DARK])
# rods
def shank(bm,z0,z1,w0,w1,mi=0,t=.38):
    f=.17
    prism(bm,[(-w0+f,z0),(w0-f,z0),(w1-f,z1),(-w1+f,z1)],-.12,.12,mi)
    for s in (-1,1): prism(bm,[(s*w0,z0),(s*(w0-f),z0),(s*(w1-f),z1),(s*w1,z1)],-t,t,mi)
rods={}
for j in range(1,10):
    bm=bmesh.new()
    if j==K.MASTER:
        for y0,y1 in((-.92,-.55),(.55,.92)): ycyl(bm,0,0,3.42,y0,y1,0,1.45,96)
        ycyl(bm,0,0,1.95,-.6,.6,0,1.45,64); ycyl(bm,0,0,1.46,-1.0,1.0,1,1.29,64)
        # link pins sit on the 2.90 circle, master shank occupies the ninth place
        for k in range(1,10):
            if k==j: continue
            a=rad(K.phi(k)-K.phi(j)); ycyl(bm,-K.RK*sin(a),K.RK*cos(a),.36,-1.0,1.0,2)
            ycyl(bm,-K.RK*sin(a),K.RK*cos(a),.15,-1.03,-.98,3)
        shank(bm,1.8,K.L-.55,.85,.62,0,.5); ycyl(bm,0,K.L,.82,-.55,.55,0,.56); ycyl(bm,0,K.L,.57,-.57,.57,1,.47)
        rods[j]=obj("MASTER ROD (cyl 5)",bm,[GOLD,BRASS,STEEL,DARK])
    else:
        l=K.LLJ[j]; ycyl(bm,0,0,.58,-.5,.5,0,.42); ycyl(bm,0,0,.43,-.51,.51,1,.365)
        shank(bm,.45,l-.6,.46,.46); ycyl(bm,0,l,.76,-.5,.5,0,.54); ycyl(bm,0,l,.55,-.52,.52,1,.47)
        rods[j]=obj(f"link rod {j}",bm,[STEEL,BRASS])
# pistons (rear half) + pins
pp=[(.0001,1.45),(2.1,1.45),(2.45,1.2),(2.5,.2),(2.55,-1.2),(2.83,-1.2)]
for g in (.25,.62,.92,1.22,1.52): pp+=[(2.83,g),(2.70,g),(2.70,g+.12),(2.83,g+.12)]
pp+=[(2.83,1.86),(2.79,1.9),(.0001,1.9)]
pist={};pins={}
for j in range(1,10):
    bm=bmesh.new(); lathe(bm,pp,0,180,48,mi=0,capmi=1); lathe(bm,tube(.5,.95,.6,2.4),axis='y',mi=0)
    pist[j]=obj(f"piston {j}",bm,[PIST,PIST])
    bm=bmesh.new(); ycyl(bm,0,0,.46,-.62,2.45,0,.24); pins[j]=obj(f"piston pin {j}",bm,[STEEL])
# valves, springs, rockers, pushrods, tappets
VAL={};ROCK={};PUSH={};TAP={};SPR={}
CAMR=6.35;DEL=8.0   # ESTIMATE cam ring base radius and tappet offset
for j in range(1,10):
    for t,s in(("in",1),("ex",-1)):
        bm=bmesh.new(); lathe(bm,[(.0001,0),(1.22,0),(1.3,.08),(1.3,.14),(.55,.42),(.2,.85),(.19,5.35),(.0001,5.35)],seg=40,mi=0)
        lathe(bm,tube(.19,.72,5.02,5.16),mi=1); VAL[j,t]=obj(f"valve {t} {j}",bm,[STEEL if t=="in" else HOT,DARK])
        cu=bpy.data.curves.new("spring","CURVE"); cu.dimensions="3D"; cu.bevel_depth=.062*S; sp=cu.splines.new("POLY"); n=97; sp.points.add(n-1)
        for i in range(n): a=2*pi*6*i/(n-1); sp.points[i].co=(.52*cos(a)*S,.52*sin(a)*S,i/(n-1)*S,1)
        cu.materials.append(STEEL); SPR[j,t]=bpy.data.objects.new(f"spring {t} {j}",cu); sc.collection.objects.link(SPR[j,t])
        bm=bmesh.new(); prism(bm,[(-.28,-.16),(.28,-.16),(.28,.2),(-.28,.2)],-2.4,2.4,0); lathe(bm,solid(.3,-.42,.42),axis='z',c=(0,0,0)); ROCK[j,t]=obj(f"rocker {t} {j}",bm,[STEEL])
        bm=bmesh.new(); lathe(bm,solid(.13,0,1.0,.0),seg=16); PUSH[j,t]=obj(f"pushrod {t} {j}",bm,[STEEL])
        bm=bmesh.new(); lathe(bm,solid(.3,0,1.5),seg=24); lathe(bm,tube(.31,.45,.55,1.35),seg=24,mi=1); TAP[j,t]=obj(f"tappet {t} {j}",bm,[STEEL,BRASS])
# cam ring: two 4-lobe tracks, base radius CAMR
bm=bmesh.new()
CAMY={"in":-4.35,"ex":-5.0}
for t,s in(("in",1),("ex",-1)):
    n=720;ang=[360*i/n for i in range(n)]; y0=CAMY[t]-.22;y1=CAMY[t]+.22
    out=[]
    for a in ang:
        l=K.lifts(1,(8*(a-(-s)*DEL))%720)[0 if t=="in" else 1]; out.append(CAMR+l)
    V=[]
    for a,r in zip(ang,out):
        c_,s_=cos(rad(a)),sin(rad(a))
        V.append([bm.verts.new((-q*s_*S,y*S,q*c_*S)) for q,y in((5.75,y0),(r,y0),(r,y1),(5.75,y1))])
    for i in range(n):
        A,B=V[i],V[(i+1)%n]
        for k in range(4): bm.faces.new([A[k],A[(k+1)%4],B[(k+1)%4],B[k]]).material_index=0
cam=obj("cam ring 4+4 lobes",bm,[BRASS])
# combustion light
FL={}
for j in range(1,10):
    bm=bmesh.new(); pr=[(.0001,0),(2.75,0),(2.80,.12)]+[(SR*sin(rad(a))*.97,1.78-1.67+SR*cos(rad(a))*.99-(SR-1.67)) for a in range(55,-1,-5)]
    pr[-1]=(.0001,pr[-1][1]); lathe(bm,pr,0,180,32); FL[j]=obj(f"combustion {j}",bm,[FIRE])
# ---------- animation
LAST={}
def pose(th,f=None):
    C,psi,KN,d=K.state(th); ins=[]
    def put(o,loc,rot,sc_=None):
        from mathutils import Euler
        rot=Euler(rot)
        if o.name in LAST: 
            pr=LAST[o.name]
            if abs(rot[0])<1e-9 and abs(rot[2])<1e-9: rot=Euler((0,rot[1]+2*pi*round((pr[1]-rot[1])/(2*pi)),0))
            else: rot.make_compatible(pr)
        LAST[o.name]=rot.copy(); o.location=loc;o.rotation_euler=rot
        if f is not None:
            o.keyframe_insert("location",frame=f);o.keyframe_insert("rotation_euler",frame=f)
        if sc_:
            o.scale=sc_
            if f is not None:o.keyframe_insert("scale",frame=f)
    w=lambda P,y=0:Vector((-P[1]*S,y*S,P[0]*S))
    put(crank,(0,0,0),(0,-rad(th),0)); put(cam,(0,0,0),(0,rad(th/8),0))
    for j in range(1,10):
        a=rad(K.phi(j)); P=(d[j]*cos(a),d[j]*sin(a)); k=KN[j]
        put(rods[j],w(k),(0,-math.atan2(P[1]-k[1],P[0]-k[0]),0))
        put(pist[j],w(P),(0,-a,0)); put(pins[j],w(P),(0,-a,0))
        li,le,p=K.lifts(j,th)
        for t,s,l in(("in",1,li),("ex",-1,le)):
            # local +x is tangential: phi decreasing side
            R0=Matrix.Rotation(-a,4,'Y'); T=Matrix.Rotation(s*rad(TILT),4,'Y'); q=R0@Vector((0,0,SPH*S)); D=(R0@T).to_3x3()
            e=(R0@T).to_euler(); u=D@Vector((0,0,1))
            put(VAL[j,t],q+u*(2.90-l)*S,e)
            put(SPR[j,t],q+u*5.6*S,e,(1,1,2.32-l))
            tip=2.90+5.35+.2; arm=2.35; ra=math.asin(l/2/arm)
            Rm=R0@T@Matrix.Rotation(ra,4,'X')      # valve end (+y) drops, pushrod end (-y) rises
            piv=q+u*(tip-l/2+l/2)*S+Vector((0,-arm*S,0))
            Rm=R0@T@Matrix.Rotation(-math.asin(l/arm),4,'X'); put(ROCK[j,t],piv,Rm.to_euler())
            end=piv+(Rm.to_3x3()@Vector((0,-2.3,-.16)))*S
            ta=K.phi(j)-s*DEL; y=CAMY[t]*S; b=pol(ta,CAMR+l); b.y=y
            put(TAP[j,t],b,(0,-rad(ta),0)); b2=pol(ta,CAMR+l+1.45); b2.y=y
            v=end-b2; put(PUSH[j,t],b2,v.to_track_quat('Z','Y').to_euler(),(1,1,v.length/S))
        g=0 if p>150 else max(0,1-p/110)**1.6
        if p>712: g=(p-712)/8
        fl=FL[j]; zz=(d[j]+1.93); room=(SPH+SR-.02)-zz
        put(fl,pol(K.phi(j),zz),(0,-a,0),(1,1,room/1.78)); fl.color=(g,g,g,1); fl.hide_render=g<.01
        if f is not None: fl.keyframe_insert("color",frame=f);fl.keyframe_insert("hide_render",frame=f)
# ---------- look
def area(n,loc,size,pw,col,tgt=(0,0,0)):
    l=bpy.data.lights.new(n,"AREA");l.energy=pw;l.size=size[0];l.shape="RECTANGLE";l.size_y=size[1];l.color=col
    o=bpy.data.objects.new(n,l);sc.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler();return o
area("key",(-4.5,-6,5),(3,3),520,(1,.95,.88)); area("fill",(5.5,-6,-1),(2,6),190,(.75,.86,1)); area("rimL",(-6,2.5,1),(1,7),420,(.55,.75,1)); area("rimR",(6,2.5,2),(1,7),420,(1,.72,.45)); area("top",(0,-2,7),(6,1.5),260,(1,1,1))
w_=bpy.data.worlds.new("w");sc.world=w_;w_.use_nodes=True;w_.node_tree.nodes["Background"].inputs[0].default_value=(.010,.012,.016,1)
cd=bpy.data.cameras.new("cam");cd.lens=70;co=bpy.data.objects.new("camera",cd);sc.collection.objects.link(co);sc.camera=co
def camera(az,el,dist,tgt=(0,0,0)):
    t=Vector(tgt);co.location=t+Vector((dist*sin(rad(az))*cos(rad(el)),-dist*cos(rad(az))*cos(rad(el)),dist*sin(rad(el))));co.rotation_euler=(t-co.location).to_track_quat('-Z','Y').to_euler()
sc.render.engine="CYCLES";sc.cycles.samples=24;sc.cycles.use_denoising=True;sc.cycles.max_bounces=5;sc.cycles.device="CPU";sc.render.use_persistent_data=True
sc.render.resolution_x=540;sc.render.resolution_y=960;sc.view_settings.view_transform="AgX";sc.view_settings.look="AgX - Medium High Contrast"
