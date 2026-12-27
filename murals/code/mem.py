# Two memories, painted: someone walking ahead of you over a crosswalk, and someone in a gray jumpsuit. No words, no faces.
import sys, os; sys.path.insert(0,"/home/claude/pack"); sys.path.insert(0,"/home/claude/memory")
from mural import *; import mural
from look3d import body, ALB
from PIL import Image
f32=lambda a:np.ascontiguousarray(a,np.float32)
def paint_body(s,C,M,N,seed,k=1.):
    """the figure: solid underpaint, then broad strokes that follow the form, then fine ones"""
    lab=np.where(M<11,M,0).astype(np.uint8); a=cv2.GaussianBlur((lab>0).astype(np.float32),(0,0),.8); C=np.where((lab>0)[...,None],C,0); C=np.nan_to_num(np.clip(C,0,6)).astype(np.float32)
    grow=cv2.dilate(C,np.ones((5,5))); s.put(np.where((lab>0)[...,None],C,grow),a.astype(np.float32),.3)
    nx,ny=cv2.GaussianBlur(N[...,0],(0,0),5*k**.5),cv2.GaussianBlur(N[...,1]*.45,(0,0),5*k**.5); m=np.hypot(nx,ny)+1e-3; w=np.clip(m*1.6,0,.85); fx,fy=f32((-ny/m)*w*np.sign(nx+1e-6)+.10*(1-w)),f32((np.abs(nx)/m)*w+1.*(1-w)); fl=np.sign(fy+1e-3); fx,fy=f32(fx*fl),f32(fy*fl)
    n=lambda v:int(v*max(.003,float((M_==1).mean()))*W*H/55000*10)
    for m_,(l1,w1,r1,l2,w2,r2,j) in {1:(3,.45,.14,1.6,.22,.09,.07),2:(7,.50,.13,6,.16,.075,.22),3:(5,.60,.16,2.2,.18,.09,.055),4:(8,.70,.18,4.5,.24,.10,.075),5:(3,.5,.14,2,.2,.09,.08),6:(6,.7,.17,3.4,.26,.11,.06),7:(5,.6,.16,3,.24,.10,.06),8:(3,.3,.10,2,.18,.08,.10),9:(4,.35,.12,2.5,.2,.09,.10),10:(3,.25,.10,2,.18,.08,.06)}.items():
        M_=(lab==m_).astype(np.uint8)
        if M_.sum()<30: continue
        al=f32(M_); s.dabs(C,al,fx,fy,W*H*2.2/(l1*w1)/k**2,l1*k,w1*k,r1*k**.6,.34 if m_ in (3,4,6,7,8) else .6,j,seed+m_,M_,1); s.dabs(C,al,fx,fy,W*H*2.4/(l2*w2)/k**2,l2*k,w2*k,r2*k**.6,.36 if m_ in (3,4,6,7,8) else .56,j*.8,seed+20+m_,M_,1)
        if m_==2:   # loose strands soften the edge of the hair
            ha=cv2.GaussianBlur(al,(0,0),1.6*k**.5*2)*(1-al)*1.3; hc=cv2.dilate(C*al[...,None],np.ones((13,13))); s.dabs(hc*.8,f32(ha),f32(fx+.5*(noise(7*k,7*k,seed+3,2)-.5)),fy,900*(W*H/55000)/k,5*k,.10*k,.07*k**.6,.5,.3,seed+60)
def blob(x,y,rx,ry): return np.exp(-((xx-x)/rx)**2-((yy-y)/ry)**2)
def crosswalk(fam=FAMILY):
    s=Art(); px,hz,f,cam=dict(medium=(192,70,304,1.06),small=(88,74,322,1.06),large=(186,150,690,1.06),extraLarge=(180,215,1060,1.06))[fam]; k=f/326.; sunx,suny=px+74*min(k,1.45)*(.62 if fam=="small" else 1),hz-13*k
    al=ALB.copy(); al[10]=(.42,.40,.38); SUN=(4.2,2.35,.95); SKY=(.30,.44,.70); C,M,N,Z,Sh=body(PW,PH,0,.10,(0,cam,-4),f*S,px*S,hz*S,(.92,.40,.40),SUN,SKY,(.42,.25,.14),al)
    g=(M==11); X,Zw=np.where(g,C[...,0],0),np.where(g,C[...,1],0); dist=np.where(g,Zw+4,1e3)
    n1,n2,n3=noise(70*k,9*k,3,3),noise(16*k,3*k,4,3),noise(120*k,60*k,5,2)
    # a loose patch of paint on glass: the street runs out into bare strokes at the sides
    ed=ss(158*max(1,k**.6),88*max(1,k**.6),np.abs(xx-px*.55-W*.225)+70*(n1-.5)+34*(n2-.5)) if fam!="small" else ss(92,58,np.abs(xx-80)+40*(n1-.5)); gd=ss(hz-.2,hz+1.5,yy)
    warm=blob(sunx,hz+4*k,26*k,95*k)*gd; glare=np.exp(-((xx-sunx)/(9*k+.30*np.maximum(yy-hz,0)))**2)*gd
    lit=Sh*(.55+.45*n2)
    asp=np.array([.040,.046,.078],np.float32)*(.7+.7*n2)[...,None]+np.array([.16,.075,.045],np.float32)*(lit*(.35+.4*warm))[...,None]+np.array([1.5,.72,.24],np.float32)*(glare*Sh*(.12+.5*n2**2))[...,None]
    st=((np.mod(Zw+.62,1.02)/1.02)); wob=.05*(n1-.5); str_=ss(.02,.05,st+wob)*ss(.54,.51,st+wob)*ss(-2.55,-2.40,X+.3*(n2-.5))*ss(2.75,2.60,X+.3*(n2-.5))*g*ss(15,10,dist); wear=ss(.30,.46,n2+.25*n1)
    cream=np.array([.95,.80,.62],np.float32)*(.16+.92*lit)[...,None]*(1+.7*warm+.9*glare)[...,None]+np.array([.075,.105,.19],np.float32)*(1.15-.6*Sh)[...,None]
    ag=(gd*ed*(.80+.15*n1)).astype(np.float32); M1=g.astype(np.uint8); s.put(asp.astype(np.float32),ag*.86); s.dabs(asp,ag,1.,.02,5200*k**-1.2*W*H/55000,15*k,1.1*k,.24*k**.5,.62,.20,11,M1,1); s.dabs(asp,ag,1.,.03,7000*k**-1.2*W*H/55000,7*k,.5*k,.16*k**.5,.5,.26,12,M1,1)
    M2=((str_>.4)&g).astype(np.uint8); as_=(np.clip(str_,0,1)*(.45+.55*wear)*ss(-.02,.45,ed)).astype(np.float32); s.put(cream.astype(np.float32),as_*.85); s.dabs(cream,as_,1.,.015,14000*k**-1.2*W*H/55000,11*k,.55*k,.17*k**.5,.62,.10,13,M2,1)
    # the far side: trees, houses in the haze, the low sun; above it, bare glass
    B=lambda y0,h:ss(y0-h,y0,yy)*ss(hz+2*k,hz-.5,yy)
    up=(hz-yy)/k; t1=noise(26*k,16*k,21,3); t2=noise(9*k,7*k,22,3); prof=20+20*noise(46*k,200,23,2)+ (8*np.cos((xx-px)/(60*k))); tree=ss(-3,5,prof-up+26*(t2-.5))*ss(-1,1.5,up)*ss(150,100,np.abs(xx-px+38*k)/k+26*(t1-.5))
    tc=np.array([.018,.075,.048],np.float32)*(.5+1.6*t2)[...,None]+np.array([1.15,.52,.08],np.float32)*(ss(.42,.80,t2)*(.10+1.3*np.exp(-((xx-sunx)/(62*k))**2)))[...,None]+np.array([.03,.05,.055],np.float32)*ss(0,30,up)[...,None]*.5
    s.put(tc.astype(np.float32),cv2.GaussianBlur((tree*ss(.32,.55,t1+.35*tree)*.92).astype(np.float32),(0,0),2)); s.dabs(tc,tree.astype(np.float32)*.9,.5,-1.,12000*k**-1.2*W*H/55000,4.6*k,.85*k,.20*k**.5,.66,.26,14); s.dabs(tc*1.25,tree.astype(np.float32)*.8,1.,-.5,8000*k**-1.2*W*H/55000,2.4*k,.45*k,.15*k**.5,.55,.35,15)
    gl=blob(sunx,suny,34*k,26*k); gc=np.array([2.2,.95,.26],np.float32)*(gl*.9)[...,None]+np.array([.6,.16,.12],np.float32)*.5; ga=(np.clip(gl*1.05,0,1)*ss(hz+1.5*k,hz-1,yy)*(.65+.35*t1)).astype(np.float32); R=np.hypot(xx-sunx,yy-suny)+1e-3; s.dabs(gc,ga*.85,1.,.10*np.sin(xx/(9*k)),5200*k**-1.2*W*H/55000,10*k,.8*k,.20*k**.5,.42,.16,16)
    cr=np.array([.22,.15,.13],np.float32)+np.array([1.6,.75,.25],np.float32)*np.exp(-((xx-sunx)/(60*k))**2)[...,None]*.6; s.dabs(cr,(ss(1.6,.4,np.abs(yy-hz-.4*k)/k)*ed*.9).astype(np.float32),1.,0.,3000*W*H/55000/k,16*k,.35*k,.15*k**.5,.6,.2,17)
    s.E+=(np.exp(-(R/(6.4*k))**6)*ss(hz+.5,hz-1,yy))[...,None]*np.array([4.4,2.5,.80],np.float32)+(np.exp(-(R/(17*k))**2)*.35)[...,None]*np.array([1.6,.62,.16],np.float32)
    # the walk light across the street
    if fam!="small":
        lx,ly=px-88*min(k,1.35),hz-29*k; q=ss(.75,.45,np.abs(xx-lx)/k)*ss(ly-1,ly,yy)*ss(hz+.5,hz-.5,yy); s.put(np.broadcast_to(np.array([.012,.013,.02],np.float32),(PH,PW,3)),q.astype(np.float32)); q=ss(3.0,2.6,np.maximum(np.abs(xx-lx)/k*1.0,np.abs(yy-ly)/k*.62)); s.put(np.broadcast_to(np.array([.010,.011,.016],np.float32),(PH,PW,3)),q.astype(np.float32)); s.E+=(np.exp(-(np.hypot(xx-lx,yy-ly-1.7*k)/(1.55*k))**4)*1.)[...,None]*np.array([.35,2.6,1.5],np.float32)+(np.exp(-(np.hypot(xx-lx,yy-ly-1.7*k)/(7*k))**2)*.12)[...,None]*np.array([.1,1.,.6],np.float32)
    # the shadow comes towards you, the person walks ahead
    b=(M>0)&(M<11); s.E*=(1-cv2.GaussianBlur(b.astype(np.float32),(0,0),1.))[...,None]; paint_body(s,C,M,N,100,k)
    q=random.Random(5)
    for _ in range(60):
        dx_=sunx+q.gauss(0,60*k)
        if abs(dx_-px)>34*k: dust(s,q,dx_,suny+q.gauss(4*k,26*k),k)
    return s
def dust(s,q,px,py,k,col=(2.6,1.35,.38)):
    r=(.16+.42*q.random()**3)*k**.5; x0,x1,y0,y1=max(0,int((px-3*k)*S)),int((px+3*k)*S),max(0,int((py-3*k)*S)),int((py+3*k)*S)
    if x1>x0 and y1>y0 and x0<PW and y0<PH: s.E[y0:y1,x0:x1]+=(np.exp(-(((xx[y0:y1,x0:x1]-px)**2+(yy[y0:y1,x0:x1]-py)**2)/r**2)**1.2)*q.uniform(.2,.8))[...,None]*np.array(col,np.float32)
def jumpsuit(fam=FAMILY):
    s=Art(); px,hz,f,cam=dict(medium=(150,88,354,1.16),small=(80,86,336,1.16),large=(166,180,720,1.10),extraLarge=(168,262,1010,1.02))[fam]; k=f/354.
    al=ALB.copy(); al[3]=(.205,.235,.280); al[9]=(.205,.235,.280); al[8]=(.085,.098,.125); al[5]=(.10,.09,.09); SUN=(4.4,2.3,.95); C,M,N,Z,Sh=body(PW,PH,1,-.42,(0,cam,-3),f*S,px*S,hz*S,(.92,.42,.34),SUN,(.36,.47,.66),(.22,.17,.17),al)
    # behind: evening light in a few long, loose strokes that end in bare glass
    q=random.Random(9); sx,sy=px+92*min(k,1.25)*(.6 if fam=="small" else 1),hz-34*k; n1=noise(90*k,12*k,3,3); n2=noise(40*k,5*k,4,3); n3=noise(60*k,40*k,5,2)
    v=(yy-(hz-60*k))/(150*k); pal=np.array([[.10,.09,.30],[.42,.14,.34],[1.25,.36,.24],[1.9,.80,.22],[.62,.22,.22],[.09,.075,.17],[.035,.040,.085]],np.float32); vv=np.clip((v+.22*(n1-.5)+.06*(n2-.5))*6,0,5.999); i=vv.astype(int); t=(vv-i)[...,None]; col=pal[i]*(1-t)+pal[np.minimum(i+1,6)]*t; R=np.hypot((xx-sx),(yy-sy)*1.25); col=col*(.72+.6*n2)[...,None]*(1+1.1*np.exp(-(R/(62*k))**2))[...,None]
    hwid=(150 if fam!="small" else 88)*max(1,k**.35); a=ss(hwid,hwid*.52,np.abs(xx-px-10*k)+80*k**.5*(n1-.5)+30*(n2-.5))*ss(6*k**.5,30*k,yy+26*k*(n1-.5))*(.55+.45*ss(.3,.55,n2)); a=np.clip(a,0,1).astype(np.float32)
    s.put(col.astype(np.float32),a*.45); s.dabs(col,a,1.,.10*np.sin(xx/(40*k))-.05,2600*k**-1.2*W*H/55000,34*k,2.0*k,.26*k**.5,.55,.18,11); s.dabs(col*1.08,a,1.,.10*np.sin(xx/(40*k))-.05,4200*k**-1.2*W*H/55000,17*k,.8*k,.18*k**.5,.50,.22,12)
    R=np.hypot(xx-sx,yy-sy); s.E+=(np.exp(-(R/(7.4*k))**6))[...,None]*np.array([4.4,2.2,.62],np.float32)+(np.exp(-(R/(24*k))**2)*.38)[...,None]*np.array([1.6,.58,.18],np.float32)
    b=(M>0)&(M<11); s.E*=(1-cv2.GaussianBlur(b.astype(np.float32),(0,0),1.))[...,None]; paint_body(s,C,M,N,200,k)
    for _ in range(70):
        dx_=sx+q.gauss(-10*k,70*k)
        if abs(dx_-px)>42*k: dust(s,q,dx_,sy+q.gauss(16*k,34*k),k)
    return s
OUT={"small":(474,474),"medium":(1014,474),"large":(1014,1062),"extraLarge":(676,1100)}
def save(s,n):
    O,A=finish(s); p=show(O,A); fd=ss(1.6,6.,xx+3*(noise(9,5,71,2)-.5))*ss(1.5,6.,yy+2.*(noise(12,5,72,2)-.5)); R=np.dstack([p*fd[...,None],A*fd]).astype(np.float32); k=cv2.resize(R[2*S:-2*S,2*S:-2*S],OUT[FAMILY],interpolation=cv2.INTER_AREA); al=np.clip(k[...,3:],0,1); c=np.where(al>1e-3,k[...,:3]/np.maximum(al,1e-3),0)
    os.makedirs("out",exist_ok=True); Image.fromarray((np.clip(np.dstack([c,al]),0,1)*255+.5).astype(np.uint8)).save(f"out/{FAMILY}-{n}.png")
if __name__=="__main__":
    for n in map(int,sys.argv[1].split(",")): t=time.time(); save((crosswalk,jumpsuit)[n](),n); print(FAMILY,n,round(time.time()-t),flush=True)
