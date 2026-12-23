import ctypes as ct, numpy as np, cv2, math, random, os
D=os.path.dirname(os.path.abspath(__file__)); L=ct.CDLL(D+"/libbrush.so"); PF=ct.POINTER(ct.c_float); F=ct.c_float
class Cv(ct.Structure): _fields_=[("W",ct.c_int),("H",ct.c_int),("C",PF),("A",PF),("Z",PF),("G",PF)]
N_=["len","wid","dry","thick","pitch","load","c0","c1","c2","marb","accent","drag","skip","lump","wave","film"]
class Pr(ct.Structure): _fields_=[(n,F) for n in N_]
fa=lambda a:np.ascontiguousarray(a,np.float32); p=lambda a:a.ctypes.data_as(PF)
SS=6                                   # px per pt while painting; the picture has 3
def hx(h): h=h.lstrip("#"); return [(int(h[i:i+2],16)/255)**2.2 for i in (0,2,4)]     # linear light
def spline(P,step):
    P=[np.array(q,float) for q in P]
    if len(P)==2: P=[P[0],P[0]*2/3+P[1]/3,P[0]/3+P[1]*2/3,P[1]]
    P=[2*P[0]-P[1]]+P+[2*P[-1]-P[-2]]; o=[]
    for i in range(1,len(P)-2):
        a,b,c,d=P[i-1:i+3]; n=max(2,int(np.linalg.norm(c-b)/step)); t=np.linspace(0,1,n,endpoint=False)[:,None]
        o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.concatenate(o+[P[-2][None]])
class Canvas:
    def __init__(s,W,H):
        s.w,s.h=W,H; s.W,s.H=round(W*SS),round(H*SS); s.C=np.zeros((s.H,s.W,3),np.float32); s.A=np.zeros((s.H,s.W),np.float32); s.Z=s.A.copy(); s.G=s.A.copy()
        s.cv=Cv(s.W,s.H,p(s.C),p(s.A),p(s.Z),p(s.G))
    def stroke(s,pts,width,pig,seed,acc="#FFD36A",taper=None,**k):
        q=spline(pts,.55)*SS; d=np.hypot(*np.diff(q,axis=0).T); S=fa(np.r_[0,np.cumsum(d)]); n=len(S); ln=float(S[-1]); w=width*SS/2
        Q=np.interp(S/ln,np.linspace(0,1,len(taper)),taper) if taper else np.ones(n)
        v=dict(dry=.5,thick=1,pitch=max(.62*SS,w/50),load=1,c0=.0,c1=.9,c2=.12,marb=.42,accent=0,drag=.55,skip=.25,lump=1,wave=1,film=.6); v.update(k); v.update(len=ln,wid=w)
        x,y=fa(q[:,0]),fa(q[:,1]); g=fa(np.array([hx(c) for c in pig]).ravel()); ac=fa(hx(acc)); Q=fa(Q)
        L.stroke(ct.byref(s.cv),p(x),p(y),p(S),p(Q),n,p(g),len(pig),p(ac),ct.byref(Pr(**v)),ct.c_uint32(seed&0xffffffff)); return q/SS
    def drop(s,x,y,r,col,seed,ex=1.3,ang=0,h=.62):
        c=fa(hx(col) if isinstance(col,str) else col); L.drop(ct.byref(s.cv),F(x*SS),F(y*SS),F(r*SS),F(ex),F(ang),p(c),F(h),ct.c_uint32(seed&0xffffffff))
    def light(s,relief=1.22,wet=1.0):
        """Wet oil under a large softbox at the top left and a cool window at the right: relief, cast shadow, crisp gloss."""
        Z=cv2.GaussianBlur(s.Z,(0,0),1.15)*relief; gx=cv2.Scharr(Z,cv2.CV_32F,1,0)/32; gy=cv2.Scharr(Z,cv2.CV_32F,0,1)/32
        nz=1/np.sqrt(gx*gx+gy*gy+1); nx,ny=-gx*nz,-gy*nz
        l=np.array([-.50,-.62,.60]); l/=np.linalg.norm(l); sh=np.empty_like(Z); L.shadow(p(fa(Z)),s.W,s.H,F(l[0]),F(l[1]),F(l[2]),F(26*SS/3),p(sh)); sh=cv2.GaussianBlur(sh,(0,0),1.1)
        ao=np.ones_like(Z)
        for sg,k in ((2.2,.30),(7,.20),(20,.12)): ao*=np.clip(1+(Z-cv2.GaussianBlur(Z,(0,0),sg))*k/(sg*.42),.40,1.12)
        dif=np.clip(nx*l[0]+ny*l[1]+nz*l[2],0,1)/l[2]; key=np.minimum(dif,1.75)*(.20+.80*sh)
        c=np.clip(s.C,0,1); deep=np.clip(1.10-ao,0,.6)[...,None]; c=c**(1+.55*deep)            # light bounces inside a groove: deeper color
        E=(.27*ao**1.3+.80*key)[...,None]; rgb=c*E*1.02
        rx,ry,rz=2*nz*nx,2*nz*ny,2*nz*nz-1
        def box(b,sg,pw):   # reflection of a soft rectangular light
            b=np.array(b,float); b/=np.linalg.norm(b); d=np.clip(1-(rx*b[0]+ry*b[1]+rz*b[2]),0,2); return np.exp(-(d/sg)**pw)
        fr=.045+.955*(1-np.clip(nz,0,1))**5; gl=s.G*wet
        sp=(.80*box((-.50,-.70,.50),.055,2.0)*(.25+.75*sh)+.30*box((.80,.05,.55),.035,1.8))*gl*(1+3*fr)
        flat=0; sp=sp*np.clip(ao,.5,1)
        tint=.72+.28*c/np.maximum(c.max(2,keepdims=True),.05); rgb=rgb+sp[...,None]*tint*np.array([1,.99,.96],np.float32)
        rgb=1-np.exp(-rgb*1.42); rgb=np.clip(rgb/ (1-math.exp(-1.42)),0,1)**(1/2.2)
        return np.dstack([rgb*s.A[...,None],s.A]).astype(np.float32)
    def picture(s,**k): o=s.light(**k); return cv2.resize(o,(s.W//2,s.H//2),interpolation=cv2.INTER_AREA)
