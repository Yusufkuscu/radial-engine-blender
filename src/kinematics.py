"""P&W R-1340 Wasp slider-crank + articulated rod kinematics. Inches, degrees.
phi = position angle measured in the direction of crank rotation from cylinder 1."""
import math
from math import sin,cos,radians as rad,degrees as deg,sqrt,atan2
BORE=5.75; STROKE=5.75; CR=6.0; N=9; MASTER=5      # documented
R=STROKE/2
L=12.0          # ESTIMATE master rod length (L/r 4.17)
RK=2.90         # ESTIMATE knuckle pin circle radius
LLJ={j:L-RK for j in range(1,10)}  # refined below: every piston reaches the master TDC height
IO,IC,EO,EC=20,60,70,25   # ESTIMATE typical timing: BTC, ABC, BBC, ATC
LIFT=0.62       # ESTIMATE
def phi(j): return 40.0*(j-1)
def fire(j): return (400*(j-1))%720     # crank angle of firing TDC
def state(th):
    C=(R*cos(rad(th)),R*sin(rad(th)))
    def slide(P,l,j):
        a=rad(phi(j)); u=(cos(a),sin(a)); v=(-sin(a),cos(a))
        q=P[0]*v[0]+P[1]*v[1]
        return P[0]*u[0]+P[1]*u[1]+sqrt(l*l-q*q)
    d={};K={}
    d[MASTER]=slide(C,L,MASTER); a=rad(phi(MASTER))
    psi=atan2(d[MASTER]*sin(a)-C[1],d[MASTER]*cos(a)-C[0])
    for j in range(1,10):
        if j==MASTER: K[j]=C;continue
        b=psi+rad(phi(j)-phi(MASTER))
        K[j]=(C[0]+RK*cos(b),C[1]+RK*sin(b)); d[j]=slide(K[j],LLJ[j],j)
    return C,psi,K,d
def bump(x,a,b):
    if not a<x<b: return 0.
    return sin(math.pi*(x-a)/(b-a))**2
def lifts(j,th):
    p=(th-fire(j))%720       # 0=firing TDC,180 BDC,360 overlap TDC,540 BDC
    ex=bump(p,180-EO,360+EC); i=bump(p,360-IO,540+IC)
    return LIFT*i,LIFT*ex,p
for _ in range(3):
    top={j:max(state(t/4)[3][j] for t in range(1440)) for j in range(1,10)}
    for j in LLJ:
        if j!=MASTER: LLJ[j]+=L+R-top[j]
if __name__=="__main__":
    print("link rods",{j:round(v,3) for j,v in LLJ.items() if j!=MASTER})
    print("displacement",round(N*math.pi/4*BORE**2*STROKE,1),"in3 (documented 1343.8)")
    print("firing order",sorted(range(1,10),key=fire),[fire(j) for j in sorted(range(1,10),key=fire)])
    c0=STROKE/(CR-1)
    base=L+R
    for j in range(1,10):
        s=[(state(t/10)[3][j],t/10) for t in range(3600)]
        mx,tm=max(s); mn,_=min(s)
        off=(tm-phi(j)+180)%360-180
        print(f"cyl {j}{'M' if j==MASTER else ' '} stroke {mx-mn:.3f} TDC offset {off:+.1f} deg  CR {(mx-mn+c0+base-mx)/(c0+base-mx):.2f}")
    # closure: every rod keeps its length
    err=0
    for t in range(0,720):
        C,psi,K,d=state(t)
        for j in range(1,10):
            a=rad(phi(j));P=(d[j]*cos(a),d[j]*sin(a))
            err=max(err,abs(math.dist(P,K[j])-(L if j==MASTER else LLJ[j])))
    print("max rod length error",err)
    # rod vs barrel mouth (h=8.5, bore radius) and neighbour pistons (skirt pin-1.5, r 2.83)
    H=8.5; m=9;pm=9;vg=9
    for t in range(0,720):
        C,psi,K,d=state(t)
        cor={}
        for j in range(1,10):
            a=rad(phi(j));v=(-sin(a),cos(a));u=(cos(a),sin(a))
            kh=K[j][0]*u[0]+K[j][1]*u[1];kv=K[j][0]*v[0]+K[j][1]*v[1]
            x=kv*(d[j]-H)/(d[j]-kh)
            m=min(m,BORE/2-abs(x)-0.55)
            cor[j]=d[j]-1.2
            i,e,p=lifts(j,t)
            crown=d[j]+1.9
            # valve lowest edge: centre 1.50 off axis, on dome; edge radius 1.3 tilt 27
            for l in (i,e):
                edge=15.36+(3.31-l)*cos(rad(27))-1.3*sin(rad(27))
                vg=min(vg,edge-crown)
        for j in range(1,10):
            k=j%9+1; h=min(cor[j],cor[k])
            # corner distance to the bisector plane of the pair
            g=lambda h:h*sin(rad(20))-2.83*cos(rad(20))
            pm=min(pm,g(cor[j])+g(cor[k]))
    print("min rod/barrel gap %.2f  piston/piston gap %.2f  valve/flat crown gap %.2f in"%(m,pm,vg))
    # cam check: lobe law reproduces lifts at every tappet
    e=0
    for t in range(720):
        for j in range(1,10):
            al=phi(j)+t/8
            e=max(e,abs(lifts(1,(8*al)%720)[0]-lifts(j,t)[0]))
    print("cam ring 4 lobes, -1/8 speed: max mismatch",e)
