# Eight scenes for one day. Each: the word, the gap (your way out), who stands where, and whose hands reach for you.
import mural, two
from two import *
from PIL import Image, ImageDraw, ImageFont
FT="/home/claude/fonts/anton-latin-400-normal.ttf"
# drawn for medium (342 x 162); the other sizes are worked out from it
kx,kr,ky={"small":(.47,.60,1.22),"medium":(1.,1.,1.),"large":(1.,1.62,2.45),"extraLarge":(1.,1.95,3.9)}[FAMILY]
CX=W/2.
# giants (x,y,R,tilt,turn) back to front; hands (x,y,angle,length,thumb,arm)
P=math.pi
SC=[
 dict(w="HUNTED.",gap=(171,11.5),fam=1.0,run=0,
  g=[(20,30,8,.05,0),(52,38,7,0,0),(78,30,9,.05,.2),(104,45,7,0,0),(128,50,6,0,0),(146,56,5,0,0),(196,56,5,0,0),(212,48,6.5,0,0),(238,40,8,-.05,0),(268,31,9,-.05,-.2),(296,39,7,0,0),(324,28,8.5,-.05,0),(98,58,11,.08,.3),(243,57,12,-.08,-.3),(38,56,17,.12,.5),(303,54,18,-.12,-.5)],
  h=[(-6,150,-.75,46,-1,2.4),(348,146,P+.80,46,1,.7)]),
 dict(w="THEY SEE YOU.",gap=(252,8.5),fam=.92,run=0,
  g=[(10,24,8,0,0),(150,28,8,0,.2),(176,38,8,0,.2),(200,46,6.5,0,.2),(222,52,5.5,0,0),(280,50,6,0,0),(300,38,8,0,-.2),(330,28,10,-.05,-.2),(202,64,11,.06,.4),(156,52,17,.10,.5),(308,56,18,-.14,-.5),(72,62,50,.12,.45)],
  h=[(150,120,-.35,44,-1,2.6),(340,118,P+.45,44,1,.6)]),
 dict(w="THEY'RE GAINING.",gap=(300,8.),fam=.9,run=1,
  g=[(262,52,6,.1,.3),(244,44,7,.12,.3),(222,36,8,.14,.3),(196,27,9,.14,.3),(330,44,8,-.1,-.2),(232,62,11,.22,.6),(168,30,12,.18,.4),(196,56,17,.25,.6),(130,44,24,.28,.6),(52,54,38,.30,.6)],
  h=[(178,122,-.30,42,-1,2.75),(112,126,-.42,54,-1,2.6),(24,128,-.50,62,-1,2.5),(214,106,-.18,32,-1,2.8)]),
 dict(w="CLOSER.",gap=(70,7.5),fam=.88,run=0,
  g=[(14,32,10,.1,.2),(40,48,7,.05,.2),(104,46,7.5,-.05,-.2),(128,32,11,-.05,-.2),(326,26,12,-.1,-.2),(300,34,10,0,0),(18,66,16,.16,.5),(132,60,17,-.14,-.5),(222,58,56,-.13,-.40)],
  h=[(118,122,P+.55,46,1,.5),(12,122,-.55,42,-1,2.4),(330,132,P+.50,62,1,.55)]),
 dict(w="SURROUNDED.",gap=(171,8.4),fam=1.,run=0,
  g=[(10,24,7,0,0),(72,27,7.4,.05,0),(88,40,6,0,0),(150,57,4.4,0,0),(192,57,4.4,0,0),(206,49,5.8,0,0),(254,39,6.2,0,0),(333,23,7,0,0),(91,25,12,.10,0),(272,27,13,-.04,0),(138,50,11,.06,0),(203,42,9.5,-.06,0),(118,43,18,.10,.5),(238,49,23,-.19,-.5),(43,47,37,.24,.7),(308,38,28,-.17,-.7)],
  h=[(34,112,-.30,70,-1,2.70),(318,101,P+.22,58,1,.45),(127,101,-.52,38,-1,2.35),(213,95,P+.28,36,1,.80),(-4,166,-1.05,56,1,2.1),(347,165,P+1.05,56,-1,1.0)]),
 dict(w="DON'T STOP.",gap=(171,10.),fam=.72,run=2,
  g=[(16,26,10,.1,.2),(60,24,12,.1,.2),(284,25,12,-.1,-.2),(328,27,10,-.1,-.2),(134,46,10,.12,.4),(209,46,10,-.12,-.4),(103,40,20,.20,.6),(242,38,21,-.20,-.6),(36,44,34,.28,.7),(309,46,35,-.28,-.7)],
  h=[(20,124,-.20,64,-1,2.75),(324,126,P+.22,64,1,.40),(112,84,.02,36,-1,2.95),(230,82,P-.02,36,1,.2),(96,122,-.45,42,-1,2.4),(250,122,P+.45,42,1,.75)]),
 dict(w="RUN.",gap=(286,10.),fam=.8,run=1,
  g=[(330,34,11,-.12,-.3),(252,50,8,.1,.3),(230,40,9,.12,.3),(204,28,11,.14,.3),(160,24,12,.12,.3),(224,62,15,.24,.6),(172,44,22,.26,.6),(116,36,27,.28,.6),(38,50,42,.30,.6)],
  h=[(208,112,-.32,48,-1,2.7),(140,112,-.40,60,-1,2.6),(60,116,-.55,64,-1,2.4),(236,140,-.62,44,-1,2.4),(350,140,P+.85,44,1,.7)]),
 dict(w="GET OUT.",gap=(171,6.6),fam=.72,run=0,
  g=[(12,22,9,0,0),(332,22,9,0,0),(118,24,11,.05,.2),(226,24,11,-.05,-.2),(148,44,9,.05,.3),(194,44,9,-.05,-.3),(84,54,49,.20,.62),(260,52,51,-.20,-.62)],
  h=[(104,116,-.30,52,-1,2.5),(240,112,P+.28,52,1,.65),(122,78,.10,36,-1,2.75),(221,76,P-.08,36,1,.40),(0,160,-.95,58,1,2.1),(342,158,P+.95,58,-1,1.0),(66,132,-.75,46,-1,2.2),(276,132,P+.75,46,1,.95)]),
]
def layout(txt):
    """one size of letters, as large as the room allows, on 1 or 2 lines"""
    f0=1000; ft=ImageFont.truetype(FT,f0); cap=-(ft.getbbox("H",anchor="ls")[1]); wd=lambda t:(lambda b:b[2]-b[0])(ft.getbbox(t,anchor="ls")); mw=W-({"small":22}.get(FAMILY,40)); mh={"small":58,"medium":50,"large":112,"extraLarge":150}[FAMILY]; best=None
    ws=txt.split(" "); opts=[[txt]]+[[" ".join(ws[:i])," ".join(ws[i:])] for i in range(1,len(ws))]
    if FAMILY=="medium": opts=opts[:1]
    for L_ in opts:
        k=min(mw/max(wd(t) for t in L_), mh/((len(L_)*1.16-.16)*cap)); c=k*cap
        if best is None or c>best[0]*1.02: best=(c,k,L_)
    c,k,L_=best
    if txt=="RUN." and FAMILY=="medium": k*=1.26; c*=1.26
    base=H-{"small":12,"medium":8.5,"large":18,"extraLarge":24}[FAMILY]; return L_,k*f0,c,base,base-c*(len(L_)*1.16-.16)
def letters(L_,size,c,base,al):
    q=2; im=Image.new("L",(PW*q,PH*q),0); d=ImageDraw.Draw(im); ft=ImageFont.truetype(FT,size*S*q)
    for i,t in enumerate(L_):
        b=ft.getbbox(t,anchor="ls"); x={"c":(PW*q-(b[2]+b[0]))/2,"l":20*min(1,W/200)*S*q-b[0]}[al]; d.text((x,(base-c*1.16*(len(L_)-1-i))*S*q),t,font=ft,fill=255,anchor="ls")
    return cv2.resize(np.array(im),(PW,PH),interpolation=cv2.INTER_AREA).astype(np.float32)/255
def build(n):
    c=SC[n]; L_,size,cap,base,TT=layout(c["w"]); X=lambda x:CX+(x-171)*kx; G=X(c["gap"][0]); two.G=mural.GX=G; gw=c["gap"][1]*min(1.,kr)*{"large":1.9,"extraLarge":2.3}.get(FAMILY,1.); two.ARM=9. if ky>2 else 4.2; two.GW=gw; hk=TT/({"small":120.,"medium":102.,"large":250.,"extraLarge":400.}[FAMILY]); YH=lambda y:y*ky*hk; YL=lambda y:TT-(102-y)*kr if y<130 else H+(y-162)*kr
    s=Art(); q=random.Random(4+n); dx=np.abs(xx-G); f=97; FY=YL(f); top=max(8.,YH(46)-30*kr*.6)
    sm=np.clip(noise(60,26,3+n,3),0,1); a=ss(FY-62*kr,FY-4,yy)*(.55+.45*sm)*.95; hot=ss(FY-55*kr,FY+13,yy); col=(np.array([.02,.004,.004],np.float32)*(1+sm)[...,None]+FIREC*(.16*hot*ss(FY+26,FY+2,yy)*(sm**1.5))[...,None]).astype(np.float32); s.put(col,a.astype(np.float32),.1); fl=noise(60,40,9,2)-.5; s.dabs(col,a.astype(np.float32),1.,fl*2.,2600*W*H/55000,22,2.6,.36,.25,.25,12)
    gt=FY-51*kr*{"small":1.75,"large":1.75,"extraLarge":2.5}.get(FAMILY,1); gl=np.exp(-(dx/gw)**2)*np.exp(-(np.maximum(0,gt-yy)/(17*kr))**1.6)*ss(FY+11,FY-1,yy); col=GOLD*(.4+4.6*gl**1.1)[...,None]; col[...,1]+=1.2*gl**3; col[...,2]+=.7*gl**4; s.put(col.astype(np.float32),np.clip(gl*1.2,0,.97).astype(np.float32),.1); s.dabs(col,np.clip(gl*1.25,0,1).astype(np.float32),(xx-G)*.004,-1.,7000*W*H/55000,12*kr**.5,.45,.20,.55,.2,13)
    hw=lambda x:(48+14*min(1,abs(x-G)/171))*kr*ss(max(24*min(1,kr),gw*2.8*(kr>1)),max(42*min(1,kr),gw*4.6*(kr>1)),abs(x-G)); nf=lambda k:max(12,int(k*W/342))
    s.light(s.plan(-8,W+8,FY+7,lambda x:1.05*hw(x)+.1,lambda x:8.5*kr**.6,nf(46),21+n),.78,.75,.36); s.light(s.plan(-8,W+8,FY+7,lambda x:.8*hw(x)+.1,lambda x:6.5*kr**.6,nf(56),32+n),.95,.85,.32)
    B=[g for g in c["g"] if g[2]<=9.6]; Fr=[g for g in c["g"] if g[2]>9.6]; ex=[]
    if ky>2:   # the tall sizes have room for more of them behind
        for k in range(9 if FAMILY=="large" else 16):
            x=q.uniform(4,338)
            if abs(x-c["gap"][0])>24: B.append((x,q.uniform(8,24),q.uniform(5,8.5),q.uniform(-.1,.1),0))
        B.sort(key=lambda g:g[1])
    faces=[]
    def put(k,g,sm_,rim,eye): x,y,R=X(g[0]),YH(g[1]),g[2]*kr; faces.append((x,y,R)); giant(s,x,y,R,g[3],100*n+k*7+11,rim=rim,eye=eye,lx=1 if x>G else -1,gold=max(0,1.1-abs(x-G)/(90*min(1,kr))) if abs(x-G)<90 else 0,turn=g[4],sm=sm_)
    for k,g in enumerate(B): put(k,g,.5,.8,.8)
    dk=ss(FY+1,FY+11,yy)*np.exp(-(dx/40)**4); s.C=(s.C*(1-.9*dk)[...,None]+(GOLD*.10*np.exp(-(dx/7)**2)[...,None]+.002)*(.9*dk)[...,None]).astype(np.float32); s.A=np.maximum(s.A,.9*dk).astype(np.float32)
    s.light(s.plan(-8,W+8,FY+17,lambda x:.72*hw(x)*ss(max(26*min(1,kr),gw*2.8*(kr>1)),max(42*min(1,kr),gw*4.6*(kr>1)),abs(x-G))+.1,lambda x:6*kr**.6,nf(44),24+n),1.02,.95,.32)
    for k,g in enumerate(Fr): put(k+40,g,1.4 if g[2]>27 else 1.,1.+.2*(g[2]>27),1.)
    # your family and their light stay in sight, whoever pushes in
    gm=ss(gw*1.02,gw*.72,dx+1.4*(noise(4,14,91+n,2)-.5)); s.put(col.astype(np.float32),(np.clip(gl*1.3,0,.97)*gm).astype(np.float32),.1); s.dabs(col,(np.clip(gl*1.3,0,1)*gm).astype(np.float32),(xx-G)*.002,-1.,5000*W*H/55000,10*kr**.5,.35,.18,.55,.2,14)
    dk=ss(FY+1,FY+9,yy)*ss(gw*1.5,gw*.9,dx); s.C=(s.C*(1-.92*dk)[...,None]+(GOLD*.22*np.exp(-(dx/(gw*.6))**2)[...,None]*np.exp(-np.maximum(yy-FY,0)/(22*kr))[...,None]+.0015)*(.92*dk)[...,None]).astype(np.float32); s.A=np.maximum(s.A,.92*dk).astype(np.float32)
    fam=dict(eye=0,dark=(.03,.006,.001),fade=0,rc=GOLD,rim=.7); z=min(c["fam"]*kr*.98,gw/6.9)*(1.12 if FAMILY=="small" else 1.); 
    if c["run"]!=2 or 1: man(s,G-3.8*z,FY,21*z,STAND,301,0,**fam); man(s,G+1.8*z,FY+.4,19*z,HAIR,302,0,**fam); man(s,G+6.2*z,FY+.8,12.5*z,STAND,303,0,**fam)
    for k,(x,y,an,l,sd,ar) in enumerate(c["h"]): hx=x+(np.sign(x-c["gap"][0])*(kr-1)*30 if kr>1 and abs(x-c["gap"][0])<95 else 0); hand(s,X(hx),YL(y),an,l*kr,sd,400+10*k+n,1.05,1.,1.15,gold=1.2 if abs(X(x)-G)<60*kx else 0.,arm=ar)
    s.light(s.plan(-8,W+8,H+5,lambda x:(20+14*min(1,abs(x-G)/171))*(1 if H<200 else 1.35),lambda x:5.5,nf(40),52+n),1.0,.95,.34)
    for _ in range(int(150*W*H/55000)):
        px=q.uniform(4,W-2); py=q.uniform(2,H-12); rad=.12+.32*q.random()**4; l=q.uniform(1,5); an=q.gauss(-1.57,.6); x0,x1,y0,y1=[int(v) for v in ((px-9)*S,(px+9)*S,(py-9)*S,(py+9)*S)]; x0,y0=max(0,x0),max(0,y0)
        if any(abs(px-u)<R*.85 and abs(py-v)<R for u,v,R in faces): continue
        XX,Y=xx[y0:y1,x0:x1]-px,yy[y0:y1,x0:x1]-py; t=XX*math.cos(an)+Y*math.sin(an); p=-XX*math.sin(an)+Y*math.cos(an); s.E[y0:y1,x0:x1]+=(np.exp(-(p/rad)**2-(t/(rad*l))**2)*q.uniform(.5,1.2))[...,None]*np.array([4.4,1.2,.12],np.float32)
    O,A=finish(s); fd=ss(1.6,7.,xx+3.2*(noise(9,5,71,2)-.5))*ss(1.5,8.,yy+2.*(noise(12,5,72,2)-.5)); O=O*fd[...,None]; A=A*fd; p=show(O,A); t=letters(L_,size,cap,base,"c")
    sh=np.clip(blur(t,1.1)*.55+blur(np.roll(t,int(1.2*S),0),3.2)*.75,0,.88); p=p*(1-sh)[...,None]; a=A*(1-sh)+sh; p=p*(1-t)[...,None]+t[...,None]; R=np.dstack([p,a*(1-t)+t]).astype(np.float32)
    out={"small":(474,474),"medium":(1014,474),"large":(1014,1062),"extraLarge":(676,1100)}[FAMILY]; k=cv2.resize(R[2*S:-2*S,2*S:-2*S],out,interpolation=cv2.INTER_AREA); al=np.clip(k[...,3:],0,1); cc=np.where(al>1e-3,k[...,:3]/np.maximum(al,1e-3),0)
    os.makedirs("/home/claude/pack/out",exist_ok=True); Image.fromarray((np.clip(np.dstack([cc,al]),0,1)*255+.5).astype(np.uint8)).save(f"/home/claude/pack/out/{FAMILY}-{n}.png"); print(FAMILY,n,c["w"],L_,"cap",round(cap,1),flush=True)
if __name__=="__main__":
    for n in (map(int,sys.argv[1].split(","))): build(n)
