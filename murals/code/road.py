# One mural, painted by code, in full impressionism: a cloudy afternoon at a T-shaped intersection. A crosswalk cuts across at an angle, from
# the near left to the far right, with a horizontal traffic light at its end. There is road on both sides of it: we stand in the stem of the T. Somebody in gray with a black pack has not reached it yet.
from mem import *
def warp(a,amp,scale,seed):
    dx,dy=(noise(scale,scale,seed,2)-.5)*2*amp*S,(noise(scale,scale,seed+1,2)-.5)*2*amp*S; return cv2.remap(np.ascontiguousarray(a,np.float32),xx*S+dx,yy*S+dy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
def bl(a,s): return cv2.GaussianBlur(np.ascontiguousarray(a,np.float32),(0,0),s*S)
def broken(src,seed,sc,amt):
    """broken color: each patch leans to another hue; shadows go violet, lights go gold"""
    n=[noise(sc,sc*.8,seed+i,2)-.5 for i in range(3)]; lum=src.mean(2); o=src*np.dstack([np.exp(amt*2.6*n[0]),np.exp(amt*2.0*n[1]),np.exp(amt*2.8*n[2])]); sh=ss(.30,.02,lum)[...,None]; return f32(o+sh*np.dstack([.020+.10*np.clip(n[0],0,1),.010+.05*np.clip(n[1],0,1),.045+.16*np.clip(n[2],0,1)])*amt*1.6)
def paint(fam=FAMILY):
    s=Art(); px,hz,f,xr=dict(medium=(172,37,274,288),small=(68,43,248,142),large=(140,92,560,298),extraLarge=(134,146,800,292))[fam]; k=f/300.; K=k**.62; cam=1.70; sx,sy=px-70*min(k,1.15)*(.55 if fam=="small" else 1),hz-26*k
    tl=.84; dx_,dz_=math.cos(tl),math.sin(tl); z0=3.65     # the crosswalk runs this way (left to right, a little away from you), z0 meters ahead
    xe=(xr-px)*(z0+4)/(f-(xr-px)*math.tan(tl)); ze=z0+xe*math.tan(tl)     # where it ends, under the traffic light
    al=ALB.copy(); al[3]=(.40,.415,.44); al[4]=(.335,.35,.375); al[5]=(.62,.61,.60); al[10]=(.30,.30,.30); al[6]=al[7]=(.0035,.0035,.0045); al[8]=(.004,.004,.005); al[2]=(.075,.040,.030); al[1]=(.42,.22,.15)
    C,M,N,Z,Sh=body(PW,PH,0,-.30,(0,cam,-4),f*S,px*S,hz*S,(-.55,.80,.10),(1.25,1.22,1.12),(.62,.70,.84),(.24,.24,.25),al); g=(M==11); X,Zw=np.where(g,C[...,0],0),np.where(g,C[...,1],0); dist=np.where(g,Zw+4,1e3)
    n1,n2,n3=noise(80*k,12*k,3,3),noise(20*k,5*k,4,3),noise(26*k,18*k,6,3); ZT=ze+.15; ZF=ZT+2.6; yb=hz+cam*f/(ZF+1.5+4); up=(yb-yy)/k; ground=ss(yb-.5*k,yb+.5*k,yy)[...,None]
    # what the eye remembers: light first
    gl=np.exp(-((xx-sx)/(54*k))**2-((yy-sy)/(36*k))**2); sc_=f/np.maximum(dist,.5)      # points per meter on the ground
    # nothing but color closes the T: a low haze of greens and blues, and over it the clouds, pearl on top and lilac below
    hue=noise(34*k,18*k,90,2)[...,None]; mx=ss(.30,.70,hue); lowc=(np.array([.150,.270,.190],np.float32)*(1-mx)+np.array([.185,.270,.330],np.float32)*mx)*(.62+.80*n3)[...,None]+np.array([.16,.20,.06],np.float32)*(ss(.52,.8,n2)*.6)[...,None]
    cl=noise(62*k,24*k,92,4); cl2=noise(24*k,12*k,93,3); puff=ss(.36,.66,cl+.35*(cl2-.5)); cloud=np.array([.200,.225,.300],np.float32)*(1-puff[...,None])+np.array([.80,.82,.85],np.float32)*puff[...,None]; cloud=cloud*(.80+.40*n3)[...,None]+np.array([.42,.36,.22],np.float32)*(gl*puff*.8)[...,None]+np.array([.05,.035,.075],np.float32)*(ss(.55,.8,noise(18*k,8*k,94,2)))[...,None]
    lh=(11+8*noise(38*k,400,95,2))*k+(yb-hz)*.55; lo_=ss(lh+4*k,lh-4*k,(yb-yy)+7*k*(n3-.5))[...,None]; far=cloud*(1-lo_)+lowc*lo_
    topb=np.full(PW,yb,np.float32)
    # the ground, in meters: a near corner, the road ahead, and the cross street that ends it
    Zr=Zw-z0; t_=X*dx_+Zr*dz_; nn=-X*dz_+Zr*dx_; wob=.10*(n1-.5)
    # road everywhere, left and right of the crosswalk; only the corners of the T and its far edge are pavement, and they melt into it
    XR,ZR={"medium":(1.95,2.5),"small":(1.02,2.0),"large":(.98,1.9),"extraLarge":(.74,1.5)}[fam]; wv=(noise(30*k,16*k,98,2)-.5)
    rc_=np.minimum(X-XR,ZR-Zw); rc_=np.where((X>XR-1)&(Zw<ZR+1),-np.hypot(np.maximum(XR+.9-X,0),np.maximum(Zw-ZR+.9,0))+.9,rc_); lcn=np.minimum(-X-XR*.55,-(nn+1.75)); farp=Zw-ZT
    pav=np.maximum(np.maximum(rc_,lcn),farp*.6); side=ss(-.16,.22,pav+wv*.8)*g
    glare=.16*ss(.45,.75,n1)
    h1,h2,h3=[noise(30*k,9*k,300+v,3) for v in range(3)]     # the road is made of colors: slate, blue, lilac, a little sea green, wet light
    road=np.array([.082,.112,.185],np.float32)*(.60+.75*n2)[...,None]+np.array([.020,.075,.190],np.float32)*(ss(.48,.72,h1)*.9)[...,None]+np.array([.150,.085,.190],np.float32)*(ss(.50,.74,h2)*.8)[...,None]+np.array([.030,.135,.120],np.float32)*(ss(.54,.76,h3)*.8)[...,None]+np.array([.62,.68,.76],np.float32)*(ss(.60,.80,n1)*(.10+.5*n2**2))[...,None]
    dash=np.exp(-((Zw-(ZR+ZT)/2)/.17)**2)*(np.mod(X+.35,2.5)<1.15)*(np.abs(nn)>1.9)*g; road=road*(1-dash[...,None])+np.array([.95,.78,.36],np.float32)*dash[...,None]
    stone=np.array([.74,.53,.36],np.float32)*(.60+.60*n2)[...,None]+np.array([.045,.055,.110],np.float32)+np.array([.7,.7,.66],np.float32)*(glare*(.2+.8*n2**2))[...,None]
    curb=0*xx; lane=0*xx
    pr=1.16 if fam!="small" else 1.30; st=np.mod(t_+.25,pr)/pr; bar=ss(.0,.06,st)*ss(.60,.53,st)*ss(1.38,1.22,np.abs(nn)+wob*1.4)*ss(xe/dx_+.15,xe/dx_-.15,t_)*g; bar=warp(bl(bar,.30*K),1.7*K,9*k,40)*ss(.12,.34,n2+.35*n1)
    cream=np.array([1.30,1.27,1.17],np.float32)*(.66+.42*n1)[...,None]+np.array([.05,.07,.20],np.float32); shade=(.42+.58*Sh)[...,None]
    fl0=road*(1-side[...,None])+stone*side[...,None]; fl0=fl0*(1-.85*curb[...,None])+np.array([1.05,.74,.52],np.float32)*.85*curb[...,None]; fl0=fl0*(1-lane[...,None])+np.array([1.5,.95,.22],np.float32)*lane[...,None]; road=(fl0*(1-bar[...,None])+cream*bar[...,None])*shade; src=far*(1-ground)+road*ground
    # which way the brush goes: along the stripes, along the street, up the houses
    D_=np.maximum(dist,.5); bx,by=(-dz_/D_-X*dx_/D_**2),(-cam*dx_/D_**2)*1.; bn=np.hypot(bx,by)+1e-6; onb=np.clip(bl((np.abs(nn)<1.5)&(t_<xe/dx_)&g,.8*K),0,1)*.72
    # somebody ahead: the pack is black, the rest melts into the street and the light
    b=(M>0)&(M<11); c=np.where(b[...,None],np.nan_to_num(np.clip(C,0,3)),0); m=b.astype(np.float32); m=bl(m,1.7*K); c=bl(c,1.7*K)/(m[...,None]+1e-3); fy_=hz+cam*75*k; q=(yy-(fy_-1.72*75*k))/(1.72*75*k)     # q: 0 crown, 1 feet
    c=warp(c,3.0*K,9*k,50); m=warp(m,3.4*K,10*k,52); keep=np.interp(q,[-.05,.04,.12,.22,.48,.62,.85,1.05],[.0,.0,.0,.55,.62,.42,.20,.0]).astype(np.float32); m=ss(.18,.75,m)*keep*(.70+.5*n3); m=np.clip(m,0,1)[...,None]; src=src*(1-m)+(c*.8+bl(src,5*k)*.2)*m
    pk=bl(((M==6)|(M==7)).astype(np.float32),1.1*K); pk=ss(.30,.72,warp(pk,2.6*K,11*k,60))[...,None]; src=src*(1-pk)+np.array([.0030,.0030,.0050],np.float32)*pk
    # the patch of paint: ragged, ends in bare glass
    a=ss(180*max(1,k**.62),104*max(1,k**.62),np.abs(xx-W*.50)+84*k**.5*(n1-.5)+46*(n2-.5)) if fam!="small" else ss(88,58,np.abs(xx-81)+40*(n1-.5)+34*(n2-.5)); hole=noise(58*k,30*k,97,3); hi=ss(4*k,hz*.75,yy); a=a*np.where(yy>hz-6*k,1,ss(.44,.58,hole+.36*hi+.18*puff-.10)); a=a*ss(3,13*min(k,1.6),yy+10*(n3-.5)); a=np.clip(np.maximum(a,m[...,0]*1.1*ss(-.03,.05,q)),0,1); a=np.maximum(a,pk[...,0]); hd=np.exp(-((xx-px)/(9*max(k,1)**.95*min(K,1)))**2-((q-(.045 if k<1.5 else .075))/(.075 if k<1.5 else .100))**2)*ss(-.055,-.01,q); a=f32(a)
    G=ground[...,0]; vert=np.clip(bl(np.maximum(m[...,0],pk[...,0]),2.2*K)*2.6,0,1); ang=(noise(17*k,13*k,70,2)-.5)*2.4; ca=.75*np.sin(xx/(21*k)+5*cl)*.9+.5*ang; vx_,vy_=px-xx+1e-3,hz-yy-6*k; vn=np.hypot(vx_,vy_); vs=np.sign(vx_); stem=ss(ZR+.5,ZR-1.3,Zw)*G*(1-side)*(1-onb)*.62*ss(4*k,30*k,np.abs(xx-px)); ux,uy=(1-stem)+stem*np.abs(vx_)/vn,.10*ang+stem*vy_/vn*np.where(vx_==0,1,vs)*1.; fx=np.where(G>.5,ux*(1-onb)+onb*bx/bn,np.cos(ca)*(1-lo_[...,0])+lo_[...,0]*np.cos(.9+ang)); fy=np.where(G>.5,uy*(1-onb)+onb*by/bn,np.sin(ca)*(1-lo_[...,0])-lo_[...,0]*np.sin(.9+ang)); hx=0*xx; fx=fx*(1-hx)+hx; fy=fy*(1-hx)+.12*ang*hx; fx,fy=f32(fx*(1-vert)+vert*(.30*ang)),f32(fy*(1-vert)+vert*1.)
    s.put(broken(bl(src,1.2*K),80,14*k,.5),a*.80,.3); u=W*H/55000
    for i,(l,w,r,op,j,cv,amt) in enumerate(((20,4.2,.36,.80,.15,1.4,.50),(15,3.1,.31,.87,.19,1.6,.72),(10.5,2.1,.26,.90,.22,1.0,.85),(7,1.3,.21,.88,.22,.24,.85))):
        l,w,r=l*K,w*K,r*K**.7; am=amt*(.55 if fam=="small" else .68); wk=((1-G)*(1-.45*lo_[...,0]))[...,None]; s.dabs(broken(src,90+10*i,(16-2.4*i)*k,am)*(1-wk)+broken(src,90+10*i,(16-2.4*i)*k,am*.34)*wk,a,fx,fy,W*H/(l*w*2)*cv,l,w,r,op,j,21+i)
    # the stripes once more, in a few thick, single touches of cream
    de=f32(np.clip((bar+dash*.9)*G*1.1,0,1)*a); s.dabs(broken(src*1.05,130,8*k,.55),de,fx,fy,W*H/(8.5*K*1.7*K*2)*1.05,8.5*K,1.7*K,.25*K**.7,.80,.16,29)
    # the traffic light at the end of the crosswalk: it lies on its side, on an arm that reaches back over the street
    pm=f/(ze+4.1); lx=px+(xe+.30)*pm; gy=hz+cam*pm; pm*={"small":1.22,"medium":1.55,"large":.98,"extraLarge":.80}[fam]; bw,bh=.68*pm,.235*pm; bx_=lx-.16*pm-bw; by_=hz-{"small":.72,"medium":.62,"large":.80,"extraLarge":.80}[fam]*pm; wx=xx+2.0*K*(noise(6*k,7*k,171,2)-.5); wy=yy+2.0*K*(noise(7*k,6*k,172,2)-.5); e_=.6*K
    pole=ss(.052*pm+e_,.052*pm-e_,np.abs(wx-lx))*ss(by_-bh*1.25,by_-bh*1.05,wy)*ss(gy+.6,gy-.6,wy); arm=ss(.036*pm+e_,.036*pm-e_,np.abs(wy-by_))*ss(bx_-1,bx_,wx)*ss(lx+1,lx,wx); box=ss(e_,-e_,np.maximum(np.abs(wx-bx_)-bw,np.abs(wy-by_)-bh)); foot=ss(e_,-e_,np.maximum(np.abs(wx-lx)-.10*pm,np.abs(wy-gy+.05*pm)-.06*pm))
    tm=f32(np.maximum(np.maximum(np.maximum(pole,box),foot),arm)); rim=ss(-bh*.55,-bh*1.0,wy-by_)*box; tc=np.array([.0075,.0095,.0150],np.float32)*(.6+1.4*n3)[...,None]+np.array([.30,.34,.42],np.float32)*(rim*.38*(.4+n2))[...,None]
    s.put(f32(tc),tm*.95,.35)
    for m__,ax,ay in ((f32(np.maximum(box,arm)),1.,.06),(f32(np.maximum(pole,foot)*(1-box)),.05,1.)): s.dabs(f32(tc),m__,ax,ay,W*H/(7*K*1.2*K*2)*2.6,7*K,1.2*K,.20*K**.7,.78,.25,173)
    for z_,cc_,on in ((-.62,(.50,.022,.014),0),(0.,(.50,.21,.014),0),(.62,(.10,1.9,.85),1)):
        cx_=bx_+bw*z_; rr=np.hypot(wx-cx_,wy-by_); rl=bh*.72; al_=f32(ss(rl+e_,rl-e_,rr)); lc=np.array(cc_,np.float32)*(1.+.5*ss(rl,0,rr))[...,None]; s.put(f32(lc),al_,.4); s.dabs(f32(lc),al_,1.,.1,W*H/(4*K*.7*K*2)*1.6,3*K,.6*K,.15*K**.7,.7,.12,174)
        if on: s.E+=(np.exp(-(rr/(rl*.80))**4))[...,None]*np.array([.45,2.0,1.10],np.float32)+(np.exp(-(rr/(rl*2.8))**2)*.10)[...,None]*np.array([.10,1.1,.62],np.float32)
    # the gray jumpsuit: top and pants, in broad loose strokes along the arms and the legs; the edges stay open
    B0=((M==3)|(M==4)).astype(np.float32); FT=((M==5)|(M==10)).astype(np.float32); wb=1.0*K; amp=2.0*K
    gm=ss(.34,.66,warp(bl(B0,.75*K),amp,8*k,150)+.30*(noise(6*k,8*k,152,2)-.5)); cc=np.where((B0>0)[...,None],np.nan_to_num(np.clip(C,0,4)),0); cc=bl(cc,wb)/(bl(B0,wb)[...,None]+1e-3); L_=cc.mean(2); L_=np.clip((L_/(np.median(L_[B0>0])+1e-6)),.25,4)
    B1=B0; tone_=np.array([.150,.160,.180],np.float32)*(L_**1.25)[...,None]; warm=ss(1.25,2.2,L_)[...,None]; gc=tone_*(1-warm)+np.array([.62,.66,.74],np.float32)*warm; gc=gc*(.80+.42*noise(5*k,9*k,154,2))[...,None]+np.array([.012,.014,.030],np.float32)*ss(.8,.4,L_)[...,None]
    leg=ss(.50,.56,q); gc=gc*(1-.16*leg)[...,None]; fade=ss(1.03,.90,q+.05*(n3-.5)); gm=f32(gm*fade)
    nx=bl(N[...,0]*B0,1.2*K); fl_=f32(-bl(N[...,1]*B0,1.6*K)*.5+.12*ang); 
    lab=np.where(M==3,1,np.where(M==4,2,0)).astype(np.float32); sp=1-.75*np.exp(-((bl((X*0+1)*0+np.where(B0>0,0,1),.45*K))/.42)**-2.) if False else 1
    s.put(f32(gc),f32(bl(gm,.6*K)*.88),.3)
    for l,w,r_,op,cv,j,sd in ((9,1.95,.25,.78,2.4,.13,161),(6.5,1.25,.20,.80,.9,.17,162)): s.dabs(broken(gc*np.array([.97,.96,1.06],np.float32),180+sd,8*k,.26),gm,fl_,1.,W*H/(l*w*2*K*K)*cv,l*K,w*K,r_*K**.7,op,j,sd)
    ft=f32(ss(.40,.75,bl(FT,.6*K))*0*ss(.88,.93,q)); s.dabs(np.broadcast_to(np.array([.62,.55,.50],np.float32),(PH,PW,3)),ft,1.,.1,W*H/(8*K*K)*1.6,4*K,.8*K,.16*K**.7,.6,.15,166)
    # the fold between top and pants, and between the legs
    bt=f32(np.exp(-((q-.505)/.012)**2)*gm*.20); s.dabs(np.broadcast_to(np.array([.045,.048,.060],np.float32),(PH,PW,3)),bt,1.,.05,W*H/(6*K*K)*1.4,5*K,.5*K,.14*K**.7,.5,.15,167)
    # the head: no more than a few plain dabs of dusk
    ha=f32(ss(.28,.60,hd+.30*(n3-.5))); hc=np.array([.030,.021,.036],np.float32)*(.5+1.2*n3)[...,None]+np.array([.16,.15,.20],np.float32)*(ss(.5,.8,n2)*.5)[...,None]
    s.put(f32(hc),f32(bl(ha,.8*K)*.80)); s.dabs(broken(hc,140,7*k,.7),ha,f32(.16*ang),1.,W*H/(6*K*1.7*K*2)*3.2,6*K,1.7*K,.25*K**.7,.78,.18,33)
    # the pack once more, in a few thick black strokes with a cold edge; then the sun
    P1=(pk[...,0]>.42).astype(np.uint8); pc=np.array([.0022,.0022,.0036],np.float32)*(.6+1.6*n3)[...,None]+np.array([.040,.055,.085],np.float32)*(ss(.60,.82,noise(5*k,9*k,77,2))*.40)[...,None]+np.array([.10,.12,.17],np.float32)*(ss(px+7*k,px+13*k,xx)*ss(.45,.8,noise(4*k,8*k,78,2))*.35)[...,None]
    pb=f32(ss(.10,.62,pk[...,0])); s.put(np.broadcast_to(np.array([.0016,.0016,.0024],np.float32),(PH,PW,3)),pb*.93,.3)
    s.dabs(f32(pc),pb,f32(.22*ang),1.,W*H/(7*K*1.3*K*2)*4.5,7*K,1.3*K,.24*K**.7,.80,.20,31)
    return s
if __name__=="__main__": t=time.time(); save(paint(),0); print(FAMILY,round(time.time()-t))
