# SURROUNDED., seen through your own eyes: they stand over you, they lean in, their hands are almost on you.
from mural import *; import mural
from one import word, picture
G=171.; GW=0.; GF=0.; ARM=4.2   # the gap: nobody covers it completely
def shape(s,D,rad,seed,rim=1.,dark=(.0011,.0008,.0016),lx=0.,gold=0.,under=.007,wd=1.6,ln=7.,r=.26,flow=None,mask=1.):
    """paint one dark body with volume: its edges turn to the light of the fire behind it. rad = how round it is (pt)."""
    a=ss(.20,-.20,D); inn=np.clip(-D,0,99); Ds=cv2.GaussianBlur(D,(0,0),2.2); gx,gy=cv2.Sobel(Ds,cv2.CV_32F,1,0,ksize=3),cv2.Sobel(Ds,cv2.CV_32F,0,1,ksize=3); m=np.hypot(gx,gy)+1e-4; gx,gy=gx/m,gy/m
    t=np.clip(1-inn/rad,0,1); nx,ny,nz=gx*t,gy*t,np.sqrt(np.clip(1-t*t,0,1)); n=noise(max(1.4,rad*.7),max(2.4,rad*1.1),seed+5,3); w=ss(.24,.66,n)
    side=np.clip(.45+.55*nx*np.sign(lx) if lx else .75+.25*np.abs(nx),0,1.2)
    edge=np.exp(-(inn/(.34+.030*rad))**1.3)*(.10+1.15*w)*side*np.clip(1.-.45*ny,0,1.4)*mask       # the hard line of fire
    wrap=t**3.2*mask*(.25+.75*w)*side*np.clip(.9-.5*ny,0,1.3)*.055                                   # and how it creeps round the form
    low=np.clip(ny*.8+nz*.18,0,1)*under*(.5+n)                                                  # embers from below
    c=np.array(dark,np.float32)*(.5+1.2*n)[...,None]+FIREC*((edge*2.5+wrap)*rim+low)[...,None]+np.array([.5,.10,0],np.float32)*(edge*rim*.7)[...,None]
    if gold: q=np.exp(-((xx-G)/30)**2)*np.clip(.15-nx*np.sign(xx-G),0,1); c=c+GOLD*((edge*3.4+wrap*2.2)*q*gold)[...,None]
    s.E*=(1-a)[...,None]; s.put(c.astype(np.float32),a.astype(np.float32),.25); M=(D<.10).astype(np.uint8); area=float(M.mean()); fx,fy=(-gy,gx) if flow is None else flow
    s.dabs(c,a,fx,fy,W*H*max(area,.002)/(ln*wd)*9/max(area,.002),ln,wd,r,.55,.17,seed+9,M,1)
def rot(x,y,a): X,Y=xx-x,yy-y; c,q=math.cos(a),math.sin(a); return X*c+Y*q,-X*q+Y*c
def smoke(s,D,R,seed,amt=1.):
    """black smoke that streams off a shadow: the body, dragged upwards and torn"""
    k=S; a=cv2.resize(ss(.4,-.4,D),(PW//k,PH//k),interpolation=cv2.INTER_AREA); hh,ww=a.shape; out=np.zeros_like(a); yy_,xx_=np.mgrid[0:hh,0:ww].astype(np.float32); f1=cv2.resize(noise(R*.55,R*1.3,seed+21,3),(ww,hh),interpolation=cv2.INTER_AREA); f2=cv2.resize(noise(R*.9,R*1.2,seed+22,2),(ww,hh),interpolation=cv2.INTER_AREA)-.5
    for j in range(1,int(R*1.25)): t=j/(R*1.25); out=np.maximum(out,cv2.remap(a,xx_+f2*R*1.5*t,yy_+j,cv2.INTER_LINEAR)*(1-t)**.8)
    out=out*ss(.34,.62,f1+.34*out-.10); al=np.clip(cv2.resize(cv2.GaussianBlur(out,(0,0),.9),(PW,PH),interpolation=cv2.INTER_CUBIC),0,1).astype(np.float32)*.92*amt; al=al*ss(2,24,yy+20*(noise(7,30,seed+62,2)-.5))
    if GW: al=al*ss(GW*.6,GW*1.7,np.abs(xx-G))
    al=al.astype(np.float32)
    col=np.broadcast_to(np.array([.0022,.0010,.0016],np.float32),(PH,PW,3)); fx=cv2.resize(f2,(PW,PH),interpolation=cv2.INTER_CUBIC)*1.3; s.E*=(1-al)[...,None]; s.put(col,(al*.30).astype(np.float32)); s.dabs(col,al,fx,-1.,3000,max(9,R*1.05),max(.5,R*.045),.18,.50,.3,seed+23)
def giant(s,x,y,R,tilt,seed,kind="",rim=1.,eye=1.,lx=0,gold=0.,turn=0.,squint=1.,sm=1.):
    """a shadow, hunched forward: the head hangs low between the shoulders. All of them are alike, none has a face."""
    r=random.Random(seed); u,v=rot(x,y,tilt); u,v=u/R,v/R; Q=(u,v); X,Y=(xx-x)/R,(yy-y)/R; P2=(X,Y); nx=math.sin(-tilt)*.5; e=.05*(noise(R*.5,R*.7,seed+7,3)-.5)
    d=smin(cone(P2,(nx,.25),(-1.30,.98),.42,.50),cone(P2,(nx,.25),(1.30,.98),.42,.50),.5); d=smin(d,cone(P2,(-1.55,1.25),(-2.02-(ARM-4.2)*.05,ARM),.56,.42),.30); d=smin(d,cone(P2,(1.55,1.25),(2.02+(ARM-4.2)*.05,ARM),.56,.42),.30); d=smin(d,cone(P2,(0,1.5),(0,9),1.62,1.25),.4)+e
    if GW: d=np.maximum(d,(GW*.80+2.2*(noise(5,16,seed+61,2)-.5)+.02*np.clip(yy-GF,-60,0)*0-np.abs(xx-G))/R)
    h=np.hypot(u/.60,(v+.20)/.80)*.70-.70; h=smin(h,cone(Q,(turn*.08,.18),(turn*.13,.52),.50,.31),.22)+e*.8
    if sm: smoke(s,(np.minimum(d,h)*R).astype(np.float32),R,seed,min(1,sm))
    ch=ss(.42,-.25,v)
    shape(s,(d*R).astype(np.float32),R*.62,seed,rim*.8,lx=lx,gold=gold,wd=max(.7,R*.075),ln=max(3,R*.42),r=np.clip(R*.011,.13,.30))
    shape(s,(h*R).astype(np.float32),R*.42,seed+1,rim,lx=lx,gold=gold,mask=ch,under=.004,wd=max(.6,R*.06),ln=max(2.5,R*.34),r=np.clip(R*.010,.12,.28))
    for q in (-1,1):   # only the eyes burn
        X,Y=u-q*.245-turn*.12,v-.02; c,z=math.cos(.44*q),-math.sin(.44*q); a,b=X*c+Y*z,-X*z+Y*c; b=b+.55*a*a/.15*.3; sl=np.exp(-((a/.150)**2+(b/(.046*squint))**2)**1.7)*eye; co=np.exp(-((a/.085)**2+(b/.024)**2)**1.2)*eye
        s.E+=sl[...,None]*np.array([4.6,.50,.012],np.float32)+co[...,None]*np.array([1.8,2.6,.60],np.float32)+(np.exp(-(X*X+Y*Y)/.020)*.075*eye)[...,None]*FIREC
def hand(s,wx,wy,ang,L_,side,seed,spread=1.,claw=1.,rim=1.,lx=0,gold=0.,arm=None):
    """an open hand that grabs. (wx,wy) wrist, ang direction (rad, 0 = right, y down), L_ length of the hand, side = where the thumb is"""
    r=random.Random(seed); f=lambda a,l,p:(p[0]+math.cos(a)*l*L_,p[1]+math.sin(a)*l*L_); Q=(xx,yy); w=(wx,wy); nr=ang+math.pi/2*side
    ab_=ang+math.pi if arm is None else arm; fd=ss(1.55*L_,.55*L_,(xx-wx)*math.cos(ab_)+(yy-wy)*math.sin(ab_)); kw=dict(rim=rim,lx=lx,gold=gold,mask=fd,under=.012,wd=L_*.022,ln=L_*.13,r=.20); lay=[]
    ab=ang+math.pi if arm is None else arm; pc=f(ang,.24,w); D=cone(Q,(w[0]+math.cos(ab)*L_*2.6,w[1]+math.sin(ab)*L_*2.6),w,L_*.20,L_*.125)
    K=[f(nr,o,f(ang,l,w)) for o,l in ((.165,.43),(.060,.475),(-.050,.455),(-.150,.40))]
    D=smin(D,cone(Q,f(ang,.10,w),pc,L_*.135,L_*.175),L_*.06)
    for k in K: D=smin(D,cone(Q,f(ang,.16,w),k,L_*.10,L_*.066),L_*.05)
    th=f(nr,.13,f(ang,.10,w)); D=smin(D,cone(Q,f(ang,.06,w),th,L_*.10,L_*.09),L_*.06)
    F_=[]
    for i,(k,ln,ra) in enumerate(zip(K,(.45,.51,.47,.37),(.060,.063,.060,.052))):
        a=ang+side*(.30-.21*i)*spread+r.uniform(-.06,.06); bend=claw*(-.20-.09*i+r.uniform(-.08,.08))*side*(1 if i>1 else .75); p=k; d=None
        for j,(q,t0,t1) in enumerate(((.46,1.,.92),(.31,.95,.80),(.27,.82,.34))): e=f(a,ln*q,p); c=cone(Q,p,e,L_*ra*t0,L_*ra*t1); d=c if d is None else smin(d,c,L_*.018); d=smin(d,np.hypot(xx-e[0],yy-e[1])-L_*ra*(1.02 if j<2 else .2)*t1,L_*.012) if j<2 else d; p=e; a+=bend*(1.2 if j==0 else 1.5)
        F_.append(d)
    a=ang+side*.95*spread; p=th; d=None
    for j,(q,t0,t1) in enumerate(((.22,1.2,.95),(.24,1.,.40))): e=f(a,q,p); c=cone(Q,p,e,L_*.070*t0,L_*.070*t1); d=c if d is None else smin(d,c,L_*.02); p=e; a-=side*.42*claw
    shape(s,smin(D,d,L_*.05).astype(np.float32),L_*.12,seed,**kw)
    for i in (3,2,0,1): shape(s,F_[i].astype(np.float32),L_*.062,seed+i+1,**kw)
def scene():
    s=Art(); q=random.Random(4); dx=np.abs(xx-G); M0=None
    # smoke that glows from below, low in the picture only; above their heads the glass stays clear
    sm=np.clip(noise(60,26,3,3),0,1); a=ss(34,92,yy)*(.55+.45*sm)*.95; hot=ss(40,110,yy); col=(np.array([.02,.004,.004],np.float32)*(1+sm)[...,None]+FIREC*(.16*hot*(sm**1.5))[...,None]).astype(np.float32); s.put(col,a.astype(np.float32),.1); fl=noise(60,40,9,2)-.5; s.dabs(col,a.astype(np.float32),1.,fl*2.,2600,22,2.6,.36,.25,.25,12)
    gl=np.exp(-(dx/8.4)**2)*np.exp(-(np.maximum(0,46-yy)/17)**1.6)*ss(108,96,yy); col=GOLD*(.4+4.6*gl**1.1)[...,None]; col[...,1]+=1.2*gl**3; col[...,2]+=.7*gl**4; s.put(col.astype(np.float32),np.clip(gl*1.2,0,.97).astype(np.float32),.1); s.dabs(col,np.clip(gl*1.25,0,1).astype(np.float32),(xx-G)*.004,-1.,7000,12,.45,.20,.55,.2,13)
    hw=lambda x:(48+14*min(1,abs(x-G)/171))*ss(24,42,abs(x-G))
    s.light(s.plan(-8,350,104,lambda x:1.05*hw(x)+.1,lambda x:8.5,46,21),.78,.75,.36); s.light(s.plan(-8,350,104,lambda x:.8*hw(x)+.1,lambda x:6.5,56,22),.95,.85,.32)
    # the ones behind the ones in front
    for k,(x,y,R) in enumerate(((10,24,7),(72,27,7.4),(88,40,6),(136,50,5.6),(150,57,4.4),(192,57,4.4),(206,49,5.8),(254,39,6.2),(270,25,7.6),(333,23,7),(60,36,5.5),(284,37,5.5))): giant(s,x,y,R,q.uniform(-.12,.12),200+k,rim=.8,eye=.8,lx=1 if x>G else -1,gold=.6,sm=.5)
    dk=ss(98,108,yy)*np.exp(-(dx/40)**4); s.C=s.C*(1-.9*dk)[...,None]+(GOLD*.10*np.exp(-(dx/7)**2)[...,None]+.002)*(.9*dk)[...,None]; s.C=s.C.astype(np.float32)
    fam=dict(eye=0,dark=(.03,.006,.001),fade=0,rc=GOLD,rim=.7); man(s,G-3.8,97,21,STAND,301,0,**fam); man(s,G+1.8,97.4,19,HAIR,302,0,**fam); man(s,G+6.2,97.8,12.5,STAND,303,0,**fam)
    s.light(s.plan(-8,350,114,lambda x:.72*hw(x)*ss(26,42,abs(x-G))+.1,lambda x:6,44,24),1.02,.95,.32)
    giant(s,91,25,12,.10,11,lx=-1); giant(s,272,27,13,-.04,12,lx=1); giant(s,138,50,11,.06,13,lx=-1,gold=1.); giant(s,203,42,9.5,-.06,14,lx=1,gold=1.)
    giant(s,118,43,18,.10,21,rim=1.05,lx=-1,gold=1.1,turn=.5); giant(s,238,49,23,-.19,22,rim=1.05,lx=1,gold=1.1,turn=-.5)
    giant(s,43,47,37,.24,31,rim=1.2,lx=-1,turn=.7,sm=1.4); giant(s,308,38,28,-.17,32,rim=1.2,lx=1,turn=-.7,sm=1.4)
    np.savez("/tmp/two_a.npz",C=s.C,A=s.A,Z=s.Z,E=s.E); return s
def hands(s):
    q=random.Random(6)
    hand(s,34,112,-.30,70,-1,41,1.05,1.,1.2,lx=0,arm=2.70); hand(s,318,101,math.pi+.22,58,1,42,1.05,1.,1.2,arm=.45)
    hand(s,127,101,-.52,38,-1,43,1.0,1.0,1.1,gold=1.2,arm=2.35); hand(s,213,95,math.pi+.28,36,1,44,.9,1.1,1.1,gold=1.2,arm=.80)
    hand(s,-4,166,-1.05,56,1,45,1.1,1.,1.2); hand(s,347,165,math.pi+1.05,56,-1,46,1.1,1.,1.2)
    s.light(s.plan(-8,350,H+5,lambda x:20+14*min(1,abs(x-G)/171),lambda x:5.5,40,52),1.0,.95,.34)
    for _ in range(150):
        px=q.uniform(4,340); py=q.uniform(2,150); rad=.12+.32*q.random()**4; l=q.uniform(1,5); an=q.gauss(-1.57,.6); x0,x1,y0,y1=[int(v) for v in ((px-9)*S,(px+9)*S,(py-9)*S,(py+9)*S)]; x0,y0=max(0,x0),max(0,y0)
        if any(abs(px-a)<r and abs(py-b)<r for a,b,r in ((43,47,33),(308,38,25),(118,43,16),(238,49,20),(91,25,11),(272,27,12),(203,42,9),(138,50,10))): continue
        X,Y=xx[y0:y1,x0:x1]-px,yy[y0:y1,x0:x1]-py; t=X*math.cos(an)+Y*math.sin(an); p=-X*math.sin(an)+Y*math.cos(an); s.E[y0:y1,x0:x1]+=(np.exp(-(p/rad)**2-(t/(rad*l))**2)*q.uniform(.5,1.2))[...,None]*np.array([4.4,1.2,.12],np.float32)
    return s
def final(O,A,txt,x0,x1,base):
    fd=ss(1.6,7.,xx+3.2*(noise(9,5,71,2)-.5)); fd=fd*ss(1.5,8.,yy+2.*(noise(12,5,72,2)-.5)); O=O*fd[...,None]; A=A*fd; p=show(O,A); t=word(txt,x0,x1,base); sh=np.clip(blur(t,1.1)*.55+blur(np.roll(t,int(1.2*S),0),3.2)*.75,0,.88); p=p*(1-sh)[...,None]; a=A*(1-sh)+sh; p=p*(1-t)[...,None]+t[...,None]; return np.dstack([p,a*(1-t)+t])
if __name__=="__main__":
    from PIL import Image; sys.path.insert(0,"/home/claude/oil"); import glass; t=time.time()
    if "hands" in sys.argv: z=np.load("/tmp/two_a.npz"); s=Art(); s.C,s.A,s.Z,s.E=[z[k].copy() for k in "CAZE"]
    else: s=scene()
    O,A=finish(hands(s)); print(time.time()-t); im=Image.fromarray(picture(final(O,A,"SURROUNDED.",32,310,154))); im.save("/tmp/medium2.png")
    n=Image.fromarray(picture(np.dstack([show(O,A),A]))); w,h=1026,486; g=Image.new("RGBA",(w+120,2*h+180))
    for k,(kind,i) in enumerate((("light",im),("dark",n if "plain" in sys.argv else im))): g.paste(glass.wall(w+120,h+90,kind),(0,k*(h+90))); glass.put(g,i,"medium",60,k*(h+90)+45)
    g.convert("RGB").save("/tmp/s.png")
