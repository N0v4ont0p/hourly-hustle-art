# SURROUNDED.: painted in linear light. Fire = bundles of glowing bristles, people = distance fields repainted with bristles.
import ctypes as ct, sys, math, random, time, numpy as np, cv2
L=ct.CDLL("/home/claude/pack/libpaint.so"); F=ct.c_float; P=lambda a:a.ctypes.data_as(ct.POINTER(F)); B8=lambda a:a.ctypes.data_as(ct.POINTER(ct.c_uint8))
import os; FAMILY=os.environ.get('FAM','medium'); W,H,S={'small':(162,162,6),'medium':(342,162,6),'large':(342,358,5),'extraLarge':(342,554,4)}[FAMILY]; PW,PH=W*S,H*S
yy,xx=np.mgrid[0:PH,0:PW].astype(np.float32)/S
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def blur(a,s): b=cv2.resize(a,(PW//4,PH//4),interpolation=cv2.INTER_AREA); return cv2.resize(cv2.GaussianBlur(b,(0,0),max(s*S/4,.3)),(PW,PH),interpolation=cv2.INTER_CUBIC)
def noise(sx,sy,seed,o=3):
    r=np.random.RandomState(seed); a=np.zeros((PH,PW),np.float32); w=.5; t=0
    for _ in range(o): a+=w*cv2.resize(r.rand(max(3,int(H/sy)+3),max(3,int(W/sx)+3)).astype(np.float32),(PW,PH),interpolation=cv2.INTER_CUBIC); t+=w; w*=.5; sx/=2; sy/=2
    return a/t
#            heat  r    g    b     from soot-red to white-hot
K=np.array([[-.3,.10,.002,.002],[.05,.42,.010,.003],[.20,1.05,.055,.004],[.38,2.0,.22,.008],[.56,2.6,.62,.03],[.74,3.3,1.45,.14],[.92,3.9,2.6,.62],[1.15,4.4,3.7,1.8]],np.float32)
FIREC=np.array([1.,.17,.008],np.float32); GOLD=np.array([1.,.50,.07],np.float32)
class Art:
    def __init__(s): s.C=np.zeros((PH,PW,3),np.float32); s.A=np.zeros((PH,PW),np.float32); s.Z=np.zeros((PH,PW),np.float32); s.E=np.zeros((PH,PW,3),np.float32)
    def ribbon(s,pts,hw,nb,r,heat,cool,edge,peel,op,gain,seed):
        x=np.ascontiguousarray(np.array([p[0] for p in pts],np.float32)*S); y=np.ascontiguousarray(np.array([p[1] for p in pts],np.float32)*S); w=np.ascontiguousarray(np.array(hw,np.float32)*S)
        L.ribbon(P(s.C),P(s.A),P(s.Z),PW,PH,P(x),P(y),P(w),len(x),int(nb),F(r*S),F(heat),F(cool),F(edge),F(peel),F(op),F(gain),P(K),len(K),ct.c_uint32(seed))
    def tongue(s,x0,y0,h,w,seed,heat=1.0,gain=1.,lean=0.,wind=None,r=.30,curl=1.):
        """a lick of fire: three coats, dark red outside, orange, then a hot heart that ends early"""
        q=random.Random(seed); n=26; ph=q.uniform(0,6.28); am=q.uniform(.06,.15)*curl; am2=q.uniform(.02,.06)*curl; ln=lean+q.gauss(0,.10); k=q.uniform(3.2,5.2); hk=q.choice((-1,1))*q.uniform(0,.16)*curl
        c=lambda t,sc=1:(x0+h*(ln*t**1.3+am*t**1.2*math.sin(ph+k*t)+am2*t*math.sin(ph*2+9*t)+hk*max(0,t-.62)**2*4),y0-h*sc*t)
        prof=lambda t,p:(.70+.62*math.sin(min(1,t*2.0)*1.75))*max(0,1-t**1.35)**p*(1+.16*math.sin(ph*3+11*t)*t)
        for sc,ws,ht,co,nbk,op,p in ((1.,1.,heat-.36,.34,1.,.85,.95),(.88,.78,heat-.12,.50,1.,.88,.95),(.62,.50,heat+.10,.58,1.,.85,.85)):
            T=np.linspace(0,1,n); pts=[c(t*sc) for t in T]; hw=[w*ws*prof(t,p) for t in T]; s.ribbon(pts,hw,max(5,w*ws*2/(r*.80)*nbk),r,ht,co,.22,.32*curl,op,gain,q.randrange(1<<30))
    def plan(s,x0,x1,base,hf,wf,n,seed,jy=1.5):
        q=random.Random(seed); J=[]
        for i in range(n):
            x=x0+(x1-x0)*(i+q.random())/n; h=hf(x)*q.uniform(.5,1.2)
            if h>2: J.append((base+q.uniform(-jy,jy),x,h,wf(x)*q.uniform(.7,1.3)*(h/hf(x))**.4,q.randrange(1<<30),q.uniform(.92,1.05)))
        return sorted(J)
    def light(s,J,heat=1.,gain=1.,r=.3,curl=1.):
        for y,x,h,w,sd,k in J: s.tongue(x,y,h,w,sd,heat*k,gain,0,r=r,curl=curl)
    def fire(s,x0,x1,base,hf,wf,n,seed,heat=1.,gain=1.,r=.3,lean=lambda x:0,curl=1.,jy=1.5):
        q=random.Random(seed); J=[]
        for i in range(n): x=x0+(x1-x0)*(i+q.random())/n; J.append((hf(x)*q.uniform(.45,1.15),x))
        J.sort(key=lambda z:-z[0])
        for h,x in J:
            if h>2: s.tongue(x,base+q.uniform(-jy,jy),h,wf(x)*q.uniform(.6,1.25)*(h/hf(x))**.4,q.randrange(1<<30),heat*q.uniform(.90,1.05),gain,lean(x),r=r,curl=curl)
    def dabs(s,src,a,fx,fy,n,ln,wd,r,op,jit,seed,M=None,m=0):
        f=lambda z:np.ascontiguousarray(z,np.float32); src,a,fx,fy=f(src),f(a),f(np.broadcast_to(fx,(PH,PW))),f(np.broadcast_to(fy,(PH,PW)))
        L.dabs(P(s.C),P(s.A),P(s.Z),PW,PH,P(src),P(a),P(fx),P(fy),B8(M) if M is not None else None,m,int(n),F(ln*S),F(wd*S),F(r*S),F(op),F(jit),ct.c_uint32(seed))
    def put(s,col,a,z=None):
        n=s.A+(1-s.A)*a; s.C=((s.C*(s.A*(1-a))[...,None]+col*a[...,None])/(n+1e-6)[...,None]).astype(np.float32); s.A=n.astype(np.float32)
        if z is not None: s.Z=(s.Z*(1-a)+z*a).astype(np.float32)
# ---------- people
def cone(Q,a,b,ra,rb): a,b=np.array(a),np.array(b); d=b-a; t=np.clip(((Q[0]-a[0])*d[0]+(Q[1]-a[1])*d[1])/(d@d+1e-9),0,1); return np.hypot(Q[0]-a[0]-d[0]*t,Q[1]-a[1]-d[1]*t)-(ra+(rb-ra)*t)
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b+(a-b)*h-k*h*(1-h)
def body(x,foot,h,pose,seed,face=0.):
    r=random.Random(seed); u=(xx-x)/h; v=(foot-yy)/h; Q=(u,v); g=lambda s=.006:r.uniform(-s,s); lean=face*pose.get("lean",0); Lx=lambda px,py:(px+lean*py+g(.003),py); wd=pose.get("wide",1.)*r.uniform(.95,1.07); hd=pose.get("head",0)*face
    hc=Lx(hd,.928-pose.get("bow",0)); d=np.hypot((u-hc[0])/.78,(v-hc[1]))-.066; d=smin(d,np.hypot((u-hc[0]-face*.004)/.80,v-hc[1]+.030)-.044,.02)                     # skull and jaw
    if pose.get("hair"): d=np.minimum(d,np.hypot((u-hc[0])/.95,v-hc[1]-.012)-.070+.006*np.sin(u*190+seed))
    d=smin(d,cone(Q,Lx(hd*.6,.875),Lx(0,.83),.028,.032),.014); sh=.088*wd
    d=smin(d,cone(Q,Lx(0,.842),Lx(-sh,pose.get('sq',.798)),.022,.026),.026); d=smin(d,cone(Q,Lx(0,.842),Lx(sh,pose.get('sq',.798)),.022,.026),.026)                                                                  # the slope of the shoulders
    d=smin(d,cone(Q,Lx(0,.755),Lx(0,.60),.088*wd,.068*wd),.03); d=smin(d,cone(Q,Lx(0,.60),Lx(0,.50),.070*wd,.080*wd),.03)
    st=pose.get("step",.03)
    for s_,kn,lf in ((-1,pose.get("k1",0),pose.get("l1",0)),(1,pose.get("k2",0),pose.get("l2",0))):
        hip=Lx(s_*.040,.50); knee=(s_*(.044+st*.5)+face*kn,.275+lf*.4); ank=(s_*(.046+st)+face*kn*.1,.040+lf)
        d=smin(d,cone(Q,hip,knee,.052,.036),.018); d=smin(d,cone(Q,knee,ank,.037,.023),.012); d=smin(d,cone(Q,ank,(ank[0]+s_*.012+face*.030,.012+lf),.022,.013),.012)
    for s_,ar in ((-1,pose.get("aL",(.022,.63,.030,.475))),(1,pose.get("aR",(.022,.63,.030,.475)))):
        el=Lx(s_*(sh+ar[0]),ar[1]+g()); ha=Lx(s_*(sh+ar[2]),ar[3]+g(.01)); d=smin(d,cone(Q,Lx(s_*sh,pose.get('sq',.798)-.003),el,.034,.026),.016); d=smin(d,cone(Q,el,ha,.026,.017),.010); d=smin(d,np.hypot((u-ha[0])*1.15,(v-ha[1]+.026)*.62)-.0175,.010)
    if pose.get("coat"): d=smin(d,cone(Q,Lx(0,.58),(face*.012,.26),.074*wd,.100*wd),.03)
    if pose.get("hood"): d=smin(d,np.minimum(np.hypot((u-hc[0])/.88,v-hc[1]-.006)-.078,cone(Q,Lx(hd*.5,.875),Lx(0,.815),.052,.080)),.022)
    return (d*h).astype(np.float32),(x+hc[0]*h,foot-hc[1]*h,.066*h)
STAND=dict(bow=.012); WALK=dict(step=.020,k1=.035,k2=-.01,l1=.018,lean=.05,head=.02,bow=.015,aL=(.020,.63,.0,.485),aR=(.030,.635,.055,.50)); READY=dict(step=.055,wide=1.07,bow=.022,aL=(.042,.635,.040,.485),aR=(.042,.635,.036,.480)); COAT=dict(coat=1,hood=1,bow=.02,wide=1.03); HAIR=dict(hair=1,wide=.88,bow=.01,step=.015); RUN=dict(step=.07,k1=.08,k2=-.02,l1=.05,lean=.15,head=.03,aL=(.03,.66,-.02,.62),aR=(.055,.67,.07,.58))
def man(s,x,foot,h,pose,seed,face,rim=1.,eye=1.,rc=FIREC,dark=(.010,.0035,.005),fade=.5,r=None):
    D,hd=body(x,foot,h,pose,seed,face); a=ss(.22,-.22,D); n=noise(max(1.,h*.05),max(2.,h*.12),seed+50,3); inn=np.clip(-D,0,99); e=.16+.0052*h
    gx,gy=cv2.Sobel(D,cv2.CV_32F,1,0,ksize=3),cv2.Sobel(D,cv2.CV_32F,0,1,ksize=3); m=np.hypot(gx,gy)+1e-4; gx,gy=gx/m,gy/m; out=gx*np.sign(x-GX) if rc is FIREC else np.abs(gx)*.55; up=-gy*(1 if rc is FIREC else 2.6)    # the fire behind them bites a thin line into their outline
    full=1. if (rc is GOLD or h>100) else 0.; e*=(.62 if rc is GOLD else 1); line=np.exp(-(inn/(e*(.35+1.1*n)))**1.5)*np.maximum(ss(.30,.62,n),full*(.34 if rc is GOLD else .8))*np.clip(.50+.55*out+.25*up,0,1.2); wash=np.exp(-inn/(h*.035))*.030*np.clip(.6+.6*out,0,1)
    col=np.array(dark,np.float32)*(.6+1.1*n)[...,None]+rc*((line*2.6+wash)*rim)[...,None]; b=ss(foot-h*.16,foot,yy)*fade; col=col*(1-.5*b[...,None])+FIREC*.05*b[...,None]
    M=(D<.12).astype(np.uint8); s.put(col.astype(np.float32),a,.25); r=r or np.clip(h*.0045,.12,.42); s.dabs(col,a,-gy+gx*0,gx,h*h*W*H/(h*h)*.0+26*W*H/ max(6.,h*.5),max(1.2,h*.085)*(.6 if rc is GOLD else 1),max(.26,h*.016)*(.45 if rc is GOLD else 1),r,.62,.16,seed+9,M,1)
    s.E*=(1-a)[...,None]   # nobody's eyes shine through the person in front
    if eye:
        for q in (-1,1):
            ex,ey=hd[0]+q*hd[2]*.36+face*hd[2]*.16,hd[1]+hd[2]*.06; X,Y=xx-ex,yy-ey; c,sn=math.cos(.46*q),math.sin(.46*q); u,v=(X*c+Y*sn)/(hd[2]*.20),(-X*sn+Y*c)/(hd[2]*.070); k=np.exp(-(u*u+v*v)**1.6); s.E+=k[...,None]*np.array([5.0,1.05,.07],np.float32)*eye; s.E+=np.exp(-((X/hd[2])**2+(Y/hd[2])**2)*7)[...,None]*FIREC*.05*eye
GX=171.; HZ=106.
def finish(s,sm=None):
    """wet oil light on the thickness, then glow. Gives premultiplied, display color with cover."""
    Z=cv2.GaussianBlur(s.Z,(0,0),.9); gx,gy=cv2.Sobel(Z,cv2.CV_32F,1,0,ksize=3),cv2.Sobel(Z,cv2.CV_32F,0,1,ksize=3); l=(-gx*.55-gy*.83)*.55; lum=s.C.max(2); C=s.C*np.clip(1+l*np.interp(lum,[0,.3,3],[.9,.55,.30]).astype(np.float32),.45,1.7)[...,None]
    C+=(np.clip(l-.28,0,1)**1.6)[...,None]*np.array([.07,.022,.012],np.float32)*ss(.5,.03,lum)[...,None]
    hot=np.clip(C-.85,0,3.5)*s.A[...,None]+s.E*.9; bl=blur(hot,1.6)*.10+blur(hot,5.5)*.085+blur(hot,17)*.075; ga=1-np.exp(-bl[...,0]*1.5); A=s.A+(1-s.A)*ga; ea=1-np.exp(-s.E.max(2)*1.6); A=A+(1-A)*ea
    O=C*s.A[...,None]+bl+s.E; return O,A.astype(np.float32)
def show(O,A): return (tone(O/(A+1e-4)[...,None])*A[...,None]).astype(np.float32)   # premultiplied, as the phone shows it
tone=lambda x:np.clip(1-np.exp(-x*1.15),0,1)**(1/2.2)
