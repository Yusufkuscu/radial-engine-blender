"""Synthesises an engine track whose thumps land on the real firing moments. Writes output/engine.wav"""
import os,numpy as np,wave
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","output");os.makedirs(OUT,exist_ok=True)
SR=48000;F=24;N=504;B,C,D=85,205,361
ez=lambda x:(lambda x:x**3*(x*(6*x-15)+10))(min(1,max(0,x)))
sp=lambda f:3.5 if f<B else 5 if f<C else 2.5 if f<D else 2.5+21.5*ez((f-(D+55))/60)
TH=[0,20.];[TH.append(TH[-1]+sp(f)) for f in range(1,N+2)]
fr=np.arange(1,N+2);th=np.array(TH[1:N+2]);T=N/F;n=int(T*SR);t=np.arange(n)/SR
tt=np.interp(np.arange(np.ceil(th[0]/80)*80,th[-1],80),th,(fr-1)/F)       # firing TDC every 80 deg
rng=np.random.default_rng(3);out=np.zeros((n+SR,2))
def add(sig,at,g,pan=0):
    i=int(at*SR);
    if i>=n:return
    out[i:i+len(sig),0]+=sig*g*(1-pan*.4);out[i:i+len(sig),1]+=sig*g*(1+pan*.4)
order=[1,3,5,7,9,2,4,6,8];k0=int(np.ceil(th[0]/80))
x=np.arange(int(.6*SR))/SR
for k,a in enumerate(tt):
    j=order[(k0+k)%9];rate=np.interp(a*F+1,fr,[sp(f) for f in fr]);dec=9+rate*.9
    p=np.sin(2*np.pi*(48+j*.9)*x+3.2*(1-np.exp(-x*38)))*np.exp(-x*dec)
    nz=rng.standard_normal(len(x));nz=np.convolve(nz,np.ones(28)/28,'same')*np.exp(-x*(26+rate))
    add(np.tanh(1.8*(p+1.1*nz)),a,.42,-np.sin(np.radians(40*(j-1))))
    for q in(.33,.62):   # valve seating ticks
        dt=80*q/(rate*F);c=np.sin(2*np.pi*(2100+170*j)*x[:2400])*np.exp(-x[:2400]*190);add(c,a+dt,.035 if rate<8 else .02)
lvl=np.interp(t*F+1,fr,[(sp(f)-2.5)/21.5 if f>D else 0 for f in fr])
w=np.convolve(rng.standard_normal(n),np.ones(90)/90,'same');out[:n]+=(w*lvl*1.1*(1+.5*np.sin(2*np.pi*np.cumsum(np.interp(t*F+1,fr,[sp(f)*F/180 for f in fr]))/SR)))[:,None]
o=out[:n]
for d,g in((.031,.22),(.047,.16),(.083,.10)):
    s=int(d*SR);y=np.zeros_like(o);y[s:]=o[:-s,::-1];o=o+g*y
o*=np.minimum(1,np.minimum(t/.05,(T-t)/.7))[:,None];o=np.tanh(o*1.2);o*=.89/abs(o).max()
w_=wave.open(os.path.join(OUT,"engine.wav"),"wb");w_.setnchannels(2);w_.setsampwidth(2);w_.setframerate(SR);w_.writeframes((o*32767).astype('<i2').tobytes());w_.close();print(len(tt),"firings",T)
