from mural import *; import mural
def surrounded(fast=False):
    s=Art(); q=random.Random(4); sd=lambda x:min(1,abs(x-GX)/171)
    fc=lambda x:1 if x<GX else -1; PS=(STAND,READY,COAT,WALK,HAIR,READY,WALK)
    M0=(yy<HZ+2).astype(np.uint8)
    # smoke: dark and thin, dragged by the brush, only where the letters stand
    sm=noise(80,26,3,3); a=(ss(.30,.75,sm)*.38+.16)*ss(6,60,yy)+ss(56,98,yy)*.35; col=np.array([.018,.005,.006],np.float32)*(1+3.5*ss(46,104,yy)*(.4+sm))[...,None]; fl=noise(60,40,9,2)-.5
    s.dabs(col,np.clip(a,0,.85).astype(np.float32),1.,fl*2.2-.1,2600,26,3.2,.42,.20,.25,12,M0,1)
    # the way out: gold light, laid on with long upright strokes
    dx=np.abs(xx-GX); gl=np.exp(-(dx/(8.5+.06*np.clip(HZ-yy,0,60)))**2)*np.exp(-(np.maximum(0,HZ-16-yy)/19)**1.5); col=GOLD*(.35+3.6*gl**1.1)[...,None]; col[...,1]+=.9*gl**3; col[...,2]+=.5*gl**4
    s.put(col.astype(np.float32),(np.clip(gl*1.2,0,.96)*(yy<HZ+2)).astype(np.float32),.1); s.dabs(col,np.clip(gl*1.25,0,1).astype(np.float32),(xx-GX)*.006,-1.,9000,13,.5,.22,.55,.22,13,M0,1)
    # the wall of fire, with people standing inside it
    hw=lambda x:(17+48*sd(x)**.8)*ss(7,30,abs(x-GX))
    s.light(s.plan(-8,350,HZ+3,lambda x:1.22*hw(x)+.1,lambda x:8.5,60,21),.80,.8,.36)
    s.light(s.plan(-8,350,HZ+3,lambda x:1.0*hw(x)+.1,lambda x:7,70,22),.98,.95,.32)
    for k in range(17):
        x=8+k*20.4+q.uniform(-4,4)
        if abs(x-GX)>24: man(s,x,HZ+1.5,q.uniform(24,28),PS[(k*3+2)%7],k+80,fc(x),.55,.55)
    s.light(s.plan(-8,350,HZ+4,lambda x:.60*hw(x)+.1,lambda x:5,100,23),1.10,1.,.27)
    # what burns nearer: planned first, because it lights the ground
    cu=lambda J,z:[(y+q.uniform(-.8,.8)*k_,x+q.uniform(-.55,.55)*max(w,3.5)*1.9,h*q.uniform(.45,1.1),max(1.3,min(w*.60,h*.15)),z+n_*7+k_*977,k) for n_,(y,x,h,w,_,k) in enumerate(J) for k_ in range(4) if h>9]; mid=cu(s.plan(-6,348,HZ+15,lambda x:36*ss(.20,.60,sd(x))+.1,lambda x:5.2,40,41,8),5); low=cu(s.plan(-6,348,H-16,lambda x:46*ss(.42,.9,sd(x))+.1,lambda x:7.5,24,43,8),6); nr=s.plan(-8,350,H+5,lambda x:84*ss(.60,1.,sd(x))+.1,lambda x:9.5,30,51)
    pool=np.zeros((PH,PW),np.float32); qx,qy=xx[::4,::4],yy[::4,::4]; pl=np.zeros_like(qx)
    for y,x,h,w,_,_ in mid+low+nr: pl+=.45*np.exp(-((qx-x)/(5+h*.42))**2-((qy-y-1.5)/(1.5+h*.13))**2)*min(1,h/22)
    pool=cv2.resize(pl,(PW,PH),interpolation=cv2.INTER_CUBIC)
    gd=ss(HZ-.4,HZ+.9,yy).astype(np.float32); pz=np.clip((yy-HZ)/(H-HZ),.01,1); d=1/(pz+.10); wx=(xx-GX)*d*.45+400; wy=d*26; rs=np.random.RandomState(5); tex=np.tile(rs.rand(512,512).astype(np.float32),(3,3))
    def tx(k,z): t=cv2.remap(cv2.GaussianBlur(tex,(0,0),z)[512:1024,512:1024],np.mod(wx*k,511).astype(np.float32),np.mod(wy*k,511).astype(np.float32),cv2.INTER_LINEAR); return (t-t.mean())/t.std()
    e,e2=tx(1.1,1.6),tx(2.7,1.1); hz=np.exp(-pz*8)*ss(10,40,dx); lit=np.clip(.03+.55*hz+.62*np.minimum(pool,1.7),0,2); crack=np.exp(-(np.abs(e+.35*e2)/.12)**1.3)*ss(.1,1.5,e2*.7+dx/70)
    path=np.exp(-(dx/(3.2+17*pz))**2)*(.30+.95*np.exp(-pz*3.2)); g=np.array([.0075,.003,.004],np.float32)*(1+.5*e2)[...,None]+FIREC*(lit*np.clip(.42+.55*e+.25*e2,.03,3)*.62)[...,None]+(crack*(.30+lit)*1.25)[...,None]*np.array([1.7,.22,.01],np.float32)+(path*np.clip(.50+.60*e+.4*e2,.02,3))[...,None]*np.array([1.5,.50,.03],np.float32)
    g=np.maximum(g,0).astype(np.float32); s.put(g,gd,.2); fx=(xx*0+1).astype(np.float32); fy=.10*(xx-GX)/171*np.sign(1.)+.06*np.sin(xx*.21+yy*.4)
    for lo,hi,n,ln,wd,r in ((HZ,HZ+9,15000,2.6,.20,.10),(HZ+7,HZ+27,16000,5,.40,.15),(HZ+22,H+1,11000,9,.75,.22)): s.dabs(g,gd*ss(lo-1,lo+2,yy)*ss(hi+1,hi-3,yy),fx,fy,n,ln,wd,r,.75,.28,int(31+lo),(yy>HZ+.4).astype(np.uint8),1)
    fam=dict(eye=0,dark=(.055,.012,.003),fade=0,rc=GOLD,rim=.9); man(s,GX-4.4,HZ+2.4,15.5,STAND,301,0,**fam); man(s,GX+1.3,HZ+2.6,14.2,HAIR,302,0,**fam); man(s,GX+5.8,HZ+2.9,9.8,STAND,303,0,**fam)   # your family
    # the ring of hunters, far to near. Nobody has a face.
    for k,(x,h) in enumerate(((20,33),(40,30),(57,34),(74,31),(90,33),(107,30),(124,31),(140,28),(202,28),(218,31),(235,30),(252,34),(268,31),(286,33),(303,30),(322,33))): man(s,x+q.uniform(-3,3),HZ+4.5+q.uniform(-.5,3),h,PS[(k*3+1)%7],k+1,fc(x),1.,.8)
    N=[(y,'f',(y,x,h,w,z,k)) for y,x,h,w,z,k in mid+low]+[(ft,'m',(x,ft,h,ps,z)) for x,ft,h,ps,z in ((50,131,57,COAT,30),(82,124,44,WALK,34),(110,128,47,READY,31),(233,127,46,WALK,32),(259,125,45,COAT,35),(291,132,57,READY,33))]
    for y,t,v in sorted(N,key=lambda z:z[0]):
        if t=='f': s.light([v],1.02,1.,.29 if y<H-24 else .34)
        else: man(s,v[0],v[1],v[2],v[3],v[4],fc(v[0]),1.15,1.)
    # you: gold on your outline, no burning eyes
    sh=np.exp(-((xx-GX)/(3.4+.5*np.clip(yy-154,0,20)))**4)*ss(154.5,157,yy); s.C*=(1-.93*sh)[...,None].astype(np.float32); man(s,GX,157,45,dict(step=.030,wide=1.02,aL=(.028,.635,.034,.485),aR=(.028,.635,.034,.485)),77,0,1.5,0,rc=GOLD,dark=(.004,.002,.003),fade=0)
    s.light(nr,1.0,1.,.42)
    for x,ft,h,ps,z in ((15,216,150,dict(bow=.045,wide=1.30,sq=.812,aL=(.03,.63,.04,.47),aR=(.034,.63,.045,.47),hood=1),60),(334,214,149,dict(bow=.045,wide=1.30,sq=.812,aL=(.04,.63,.05,.47),aR=(.03,.63,.04,.47),hood=1),61)): man(s,x,ft,h,ps,z,fc(x),1.35,.95)
    s.light(s.plan(-8,350,H+7,lambda x:40*ss(.52,1.,sd(x))+.1,lambda x:7,34,52),1.06,1.,.38)
    for _ in range(210):   # sparks
        px=GX+q.choice((-1,1))*(16+158*q.random()**.75); py=q.uniform(3,145); rad=.13+.36*q.random()**4; l=q.uniform(1,5); an=q.gauss(-1.57,.5); 
        if abs(px-GX)>132 and py>66: continue
        x0,x1,y0,y1=[int(v) for v in ((px-9)*S,(px+9)*S,(py-9)*S,(py+9)*S)]; x0,y0=max(0,x0),max(0,y0)
        X,Y=xx[y0:y1,x0:x1]-px,yy[y0:y1,x0:x1]-py; t=X*math.cos(an)+Y*math.sin(an); p=-X*math.sin(an)+Y*math.cos(an); s.E[y0:y1,x0:x1]+=(np.exp(-(p/rad)**2-(t/(rad*l))**2)*q.uniform(.5,1.2))[...,None]*np.array([4.4,1.2,.12],np.float32)
    return s
def word(txt,x0,x1,base):
    """the letters: a layer of its own, clean and pure white, with a soft shadow under it"""
    from PIL import Image,ImageDraw,ImageFont
    q=2; f=1000; ft=ImageFont.truetype("/home/claude/fonts/anton-latin-400-normal.ttf",f); b=ft.getbbox(txt); f=f*(x1-x0)*S*q/(b[2]-b[0]); ft=ImageFont.truetype("/home/claude/fonts/anton-latin-400-normal.ttf",int(f)); b=ft.getbbox(txt)
    im=Image.new("L",(PW*q,PH*q),0); ImageDraw.Draw(im).text((x0*S*q-b[0],base*S*q-b[3]),txt,font=ft,fill=255); print("cap height",(b[3]-b[1])/S/q,"pt"); return cv2.resize(np.array(im),(PW,PH),interpolation=cv2.INTER_AREA).astype(np.float32)/255
def final(O,A,txt,x0=22,x1=320,base=69):
    fd=ss(1.6,9.,xx+3.2*(noise(9,5,71,2)-.5)); O=O*fd[...,None]; A=A*fd; p=show(O,A); t=word(txt,x0,x1,base); sh=np.clip(blur(t,1.1)*.55+blur(np.roll(t,int(1.2*S),0),3.2)*.75,0,.88); p=p*(1-sh)[...,None]; a=A*(1-sh)+sh
    p=p*(1-t)[...,None]+t[...,None]; a=a*(1-t)+t; return np.dstack([p,a])
def picture(R):   # the widget's picture sits 2 pt inside: 1014 x 474 at 3 px per pt
    k=cv2.resize(R[2*S:-2*S,2*S:-2*S],(1014,474),interpolation=cv2.INTER_AREA); a=np.clip(k[...,3:],0,1); c=np.where(a>1e-3,k[...,:3]/np.maximum(a,1e-3),0); return (np.clip(np.dstack([c,a]),0,1)*255+.5).astype(np.uint8)
if __name__=="__main__":
    from PIL import Image; sys.path.insert(0,"/home/claude/oil"); import glass
    if "text" not in sys.argv: O,A=finish(surrounded()); np.savez("/tmp/one.npz",O=O,A=A)
    z=np.load("/tmp/one.npz"); im=Image.fromarray(picture(final(z["O"],z["A"],"SURROUNDED."))); im.save("/tmp/medium.png")
    w,h=1026,486; s=Image.new("RGBA",(w+120,2*h+180))
    for k,kind in enumerate(("light","dark")): s.paste(glass.wall(w+120,h+90,kind),(0,k*(h+90))); glass.put(s,im,"medium",60,k*(h+90)+45)
    s.convert("RGB").save("/tmp/s.png")
    a=np.array(s.convert("RGB")); u=lambda x,y:cv2.resize(a[y:y+300,x:x+360],(1080,900),interpolation=cv2.INTER_LANCZOS4); cv2.imwrite("/tmp/z.png",np.hstack([u(60,825),u(400,850),u(730,825)])[...,::-1])
