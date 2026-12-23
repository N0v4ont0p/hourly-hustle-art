# Hourly Hustle, 2 layers on clear glass. Behind: brushstrokes simulated bristle by bristle (brush.c). In front: the quote, pure white.
import sys, os; sys.path.insert(0,"/home/claude/oil")
from brush import *
from hustle import layout, words, FAM, Q, save, over, crop, blur, S, FONT, ImageFont
P={ # pigments along a stroke, from the wet landing to the dry end: black, blood, fire, gold, alarm, voltage
 "ember":["#0C0204","#4E0408","#C21208","#FF4A06","#FF9A12","#FFC83A"], "blood":["#140103","#5C0308","#B4060E","#F01A18","#FF5A34"], "gold":["#260302","#9C1C02","#F06A00","#FFAE00","#FFDC5C"],
 "alarm":["#160200","#8A1600","#F47400","#FFBC00","#FFE05A"], "rage":["#1C0010","#8E0424","#F0103A","#FF3A1C","#FF9A10"], "coal":["#040406","#0C0C12","#1C1C26","#3A3A4A","#8C8C9E"],
 "volt":["#02051C","#0A1C70","#0E3CF0","#1C8CFF","#8CE8FF"], "adren":["#08021E","#340A8E","#8A14E8","#F41488","#FF5A28"], "magma":["#2A0402","#A81402","#FF3C00","#FF8C00","#FFD240"], "tar":["#050305","#16060A","#3C0A10","#8A1010","#E83A10"]}
KEYS=list(P)
MIX=[("rage","coal"),("gold","tar"),("volt","ember"),("magma","coal"),("alarm","coal"),("blood","gold"),("adren","magma"),("ember","volt"),("rage","alarm"),("gold","blood"),("volt","rage"),("magma","tar")]
ACC=["#FFD23A","#FFF0C0","#FF2A10","#FFB000"]
def textbox(name,i):
    W,H,mx,my=FAM[name]; f,ln,cap=layout(Q[i],W-2*mx,H-2*my); F_=ImageFont.truetype(FONT,200); k=len(ln); ch=cap*f; free=H-2*my-k*ch; gap=min(free/(k-1),ch*.30) if k>1 else 0; y=my+(free-gap*(k-1))/2
    o=[]
    for l in ln: o.append((mx,y+ch/2,F_.getlength(l)/200*f)); y+=ch+gap
    return o,ch,gap
def spray(c,r,q,cols,n,W,H,sz,spread=.5):
    """paint thrown off at the end of a stroke, along its flight"""
    a=math.atan2(*(q[-1]-q[-8])[::-1]); e=q[-1]
    for _ in range(n):
        d=abs(r.gauss(0,1))*sz*5; th=a+r.gauss(0,spread); x,y=e[0]+math.cos(th)*d-r.random()*sz*5*math.cos(a),e[1]+math.sin(th)*d+r.gauss(0,sz*1.6); rad=sz*(.05+.36*r.random()**4)
        if 7+rad*3<x<W-7-rad*3 and 7+rad*3<y<H-7-rad*3: c.drop(x,y,rad,r.choice(cols),r.randrange(1<<30),ex=r.uniform(1.1,3.0) if rad<sz*.16 else r.uniform(.95,1.2),ang=th)
def compose(name,i,style):
    W,H,mx,my=FAM[name]; r=random.Random(7000+i*31); c=Canvas(W,H); u=min(W,H); sd=lambda:r.randrange(1<<30); g=lambda v,s=.03:v+r.uniform(-s,s); m1,m2=MIX[(i*5+i//12)%len(MIX)]; acc=r.choice(ACC); X=lambda P_:[(x*W,y*H) for x,y in P_]
    wide=W/H>1.5
    def fit(P_,w,m=6.5):
        q=spline(P_,2); lo=q.min(0)-np.array([w*.22,w*.56]); hi=q.max(0)+np.array([4,w*.56]); k=np.minimum(1,np.array([W-2*m,H-2*m])/(hi-lo)); c0=(lo+hi)/2; h2=(hi-lo)*k/2; t=np.clip(c0,[m,m]+h2,[W-m,H-m]-h2)
        return [tuple(t+(np.array(a)-c0)*k) for a in P_]
    st=lambda P_,w,*a,**k:c.stroke(fit(P_,w),w,*a,**k)
    HOT=[m1,m2] if m2 not in ("coal","tar") else [m1,m1]; mir=r.random()<.5; my_=lambda P_:[(x,1-y) for x,y in P_] if mir else P_
    if style=="X":      # struck out: 2 full-force slashes from corner to corner
        w=u*(.46 if wide else .30)
        st(X([(.10,g(.50)),(.40,g(.55)),(.92,g(.50))]),w*.55,P["coal" if m2!="coal" else "tar"],sd(),dry=.9,skip=.5)
        q2=st(X(my_([(.07,g(.90)),(.34,g(.74)),(.66,g(.30)),(.96,g(.08))])),w*.85,P[m2],sd(),acc=acc,dry=.85,skip=.35,accent=.10,marb=.46)
        q1=st(X(my_([(.07,g(.10)),(.34,g(.24)),(.66,g(.66)),(.96,g(.92))])),w,P[m1],sd(),acc=acc,dry=.75,skip=.30,accent=.14,marb=.48,drag=.7)
        spray(c,r,q1,P[m1][-3:],34,W,H,u*.065,.45); spray(c,r,q2,P[HOT[1]][-3:],24,W,H,u*.055,.45)
    elif style=="B":    # each line of the quote is hit by its own strike, rising
        L_,ch,gap=textbox(name,i); order=list(range(len(L_))); r.shuffle(order); ks=[m1,m2,HOT[1],m1,m2,HOT[1],m1,m2]
        for q in order:
            x,y,w=L_[q]; a=max(7,x-ch*.12); b=min(W-7,x+w+ch*r.uniform(.8,1.9)); t=ch*r.uniform(.05,.13)
            z=c.stroke([(a,y+t),(a*.66+b*.34,y+t*.5+r.uniform(-.05,.05)*ch),(a*.33+b*.67,y-t*.3),(b,y-t*1.2)],min(ch+gap+3.5,ch*1.45),P[ks[q%8]],sd(),acc=acc,dry=.62,c1=1.0,skip=.35,marb=.48,accent=.12); spray(c,r,z,P[ks[q%8] if ks[q%8] not in ("coal","tar") else m1][-3:],14,W,H,ch*.13,.35)
    elif style=="C":    # the hour burning down: a ring of fire, and a slash through it
        rx,ry=(W/2-u*.20,H/2-u*.19) if wide else (W/2-u*.150,H/2-u*.150); a0=math.pi*r.uniform(.70,1.0); T=math.pi*2*r.uniform(.86,.96); s_=1; se=lambda v:math.copysign(abs(v)**(.74 if wide else 1),v)
        ring=lambda k_,w,p_,**kk:c.stroke([(W/2+rx*k_*se(math.cos(a0+s_*T*k/52)),H/2+ry*k_*se(math.sin(a0+s_*T*k/52))) for k in range(53)],w,P[p_],sd(),acc=acc,**kk)
        sl=st(X([(.05,g(.80,.05)),(.40,g(.58)),(.70,g(.40)),(.96,g(.16,.05))]),u*(.34 if wide else .20),P[m2],sd(),dry=.9,skip=.4)
        z=ring(1,u*(.31 if wide else .245),m1,dry=.85,c1=.95,accent=.16,marb=.50,skip=.35,taper=[1.1,1.05,1,.95,.85]); spray(c,r,z,P[m1][-3:],30,W,H,u*.06,.7); spray(c,r,sl,P[HOT[1]][-3:],20,W,H,u*.055,.4)
    elif style=="D":    # impact: everything bursts from the point where it hits
        ex,ey=(W*r.uniform(.30,.42),H*r.uniform(.42,.60)) if wide else (W*r.uniform(.38,.50),H*r.uniform(.46,.58)); n=25; a0=r.uniform(0,6.28); ang=[a0+6.2832*(k*7%n)/n+r.uniform(-.10,.10) for k in range(n)]
        for k,a in enumerate(ang):
            dx,dy=math.cos(a),math.sin(a); lim=min((W-8-ex)/dx if dx>0 else (8-ex)/dx if dx<0 else 1e9,(H-8-ey)/dy if dy>0 else (8-ey)/dy if dy<0 else 1e9); R1=lim*r.choice((.62,.80,.96,1.0)); r0=u*.02; bend=r.uniform(-.10,.10)*R1
            pts=[(ex+dx*(r0+(R1-r0)*v)-dy*bend*v*v,ey+dy*(r0+(R1-r0)*v)+dx*bend*v*v) for v in (0,.33,.66,1)]; pts=[(min(max(x,9),W-9),min(max(y,9),H-9)) for x,y in pts]
            pg=P["coal" if k<7 else (m1,HOT[1],m1,m2)[k%4]]; z=c.stroke(pts,u*(r.uniform(.17,.26) if k<7 else r.uniform(.09,.20))*(1 if wide else .74),pg,sd(),acc=acc,dry=.95,skip=.45,accent=.14,marb=.46,lump=.5,drag=.5,taper=[.7,1.0,1.0,.75],c1=1.05)
            if k>6: spray(c,r,z,P[HOT[k%2]][-3:],8,W,H,u*.055,.35)
    elif style=="E":    # clawed: 4 parallel rips over a black smear
        st(X([(.06,g(.44)),(.40,g(.54)),(.95,g(.46))]),u*(.70 if wide else .46),P["coal"],sd(),dry=.7,skip=.4)
        n=4; sl=r.uniform(.44,.56)
        for k in range(n):
            v=(k+.62)/(n+.25); q=st(X(my_([(.05+.05*k,v-sl*.38),(.34+.03*k,v-sl*.02),(.66+.02*k,v+sl*.10),(.97,v+sl*.02)])) if wide else X(my_([(.06+.07*k,v-.26),(.30+.05*k,v-.04),(.62+.03*k,v+.06),(.96,v+.02)])),u*r.uniform(.145,.185)*(1 if wide else .72),P[(m1,HOT[1])[k%2]],sd(),acc=acc,dry=.85,skip=.38,accent=.15,marb=.48,taper=[.55,1.05,1.1,.95,.7]); spray(c,r,q,P[HOT[k%2]][-3:],14,W,H,u*.06,.3)
    else:               # F: get up. Everything surges from the bottom left and takes off
        for k,(w,p_) in enumerate(((.44,m2),(.30,HOT[1]),(.42,m1),(.17,m1))):
            o=(.10,-.10,.0,-.20)[k]; q=st(X([(.05,.93+o*.3),(.30,.86+o),(.56,.66+o),(.78,.36+o*.8),(.95,.05+max(0,o))]),u*w*(1 if wide else .66),P[p_],sd(),acc=acc,dry=.80,skip=.32,accent=.14,marb=.48,drag=.65,c1=.98); spray(c,r,q,P[HOT[k%2]][-3:],20,W,H,u*.06,.45)
    return c
def style(i): return "FXBEDC"[(i+i//6)%6]
def piece(name,i,sty=None):
    W,H,mx,my=FAM[name]; k=.62 if name=="small" else 1; o=compose(name,i,sty or style(i)).picture(); t,f=words(W,H,mx,my,Q[i]); h_,w_=t.shape; a=o[...,3]; rgb=o[...,:3]
    rgb=rgb*(1-np.clip(blur(t,8*k)*1.1,0,1)*.22)[...,None]
    sh=cv2.warpAffine(blur(a,5*k),np.float32([[1,0,2*k],[0,1,6*k]]),(w_,h_))*.32; out=over(np.dstack([np.zeros_like(rgb),sh]),np.dstack([rgb,a]))
    for sg,dy,al in ((10*k,5*k,.42),(2.8*k,2.8*k,.52)):
        s=np.clip(cv2.warpAffine(blur(t,sg),np.float32([[1,0,dy*.3],[0,1,dy]]),(w_,h_)),0,1)*al; out=over(out,np.dstack([np.zeros_like(rgb),s]))
    return crop(over(out,np.dstack([t]*4)))
if __name__=="__main__":
    out=sys.argv[1]; os.makedirs(out,exist_ok=True)
    for i in map(int,sys.argv[3].split(",")):
        for n in sys.argv[2].split(","): save(piece(n,i,sys.argv[4] if len(sys.argv)>4 else None),f"{out}/{n}-{i}.png",2/3 if n=="extraLarge" else 1,None if n=="small" else 256)
