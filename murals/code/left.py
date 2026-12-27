# One mural, painted by code, in full impressionism: a crosswalk runs from left to right over a T-shaped intersection at evening, with a
# traffic light at its end. Somebody in gray with a black pack has not reached it yet and cuts in at an angle. No houses, only light.
from mem import *
def warp(a,amp,scale,seed):
    dx,dy=(noise(scale,scale,seed,2)-.5)*2*amp*S,(noise(scale,scale,seed+1,2)-.5)*2*amp*S; return cv2.remap(np.ascontiguousarray(a,np.float32),xx*S+dx,yy*S+dy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
def bl(a,s): return cv2.GaussianBlur(np.ascontiguousarray(a,np.float32),(0,0),s*S)
def broken(src,seed,sc,amt):
    """broken color: each patch leans to another hue; shadows go violet, lights go gold"""
    n=[noise(sc,sc*.8,seed+i,2)-.5 for i in range(3)]; lum=src.mean(2); o=src*np.dstack([np.exp(amt*2.6*n[0]),np.exp(amt*2.0*n[1]),np.exp(amt*2.8*n[2])]); sh=ss(.30,.02,lum)[...,None]; return f32(o+sh*np.dstack([.020+.10*np.clip(n[0],0,1),.010+.05*np.clip(n[1],0,1),.045+.16*np.clip(n[2],0,1)])*amt*1.6)
def paint(fam=FAMILY):
    s=Art(); px,hz,f,xr=dict(medium=(168,50,280,292),small=(66,52,256,136),large=(140,124,580,280),extraLarge=(138,196,830,256))[fam]; k=f/300.; K=k**.62; cam=1.45; sx,sy=px-82*min(k,1.15)*(.52 if fam=="small" else 1),hz-9*k
    tl=.27; dx_,dz_=math.cos(tl),math.sin(tl); z0=3.75     # the crosswalk runs this way (left to right, a little away from you), z0 meters ahead
    xe=(xr-px)*(z0+4)/(f-(xr-px)*math.tan(tl)); ze=z0+xe*math.tan(tl)     # where it ends, under the traffic light
    al=ALB.copy(); al[3]=(.40,.415,.44); al[4]=(.335,.35,.375); al[5]=(.62,.61,.60); al[10]=(.30,.30,.30); al[6]=al[7]=(.0035,.0035,.0045); al[8]=(.004,.004,.005); al[2]=(.075,.040,.030); al[1]=(.42,.22,.15)
    C,M,N,Z,Sh=body(PW,PH,0,-.30,(0,cam,-4),f*S,px*S,hz*S,(-.90,.40,.42),(4.2,2.35,.95),(.30,.44,.70),(.42,.25,.14),al); g=(M==11); X,Zw=np.where(g,C[...,0],0),np.where(g,C[...,1],0); dist=np.where(g,Zw+4,1e3)
    n1,n2,n3=noise(80*k,12*k,3,3),noise(20*k,5*k,4,3),noise(26*k,18*k,6,3); ZT=7.6; ZF=13.; yb=hz+cam*f/(ZF+1.5+4); up=(yb-yy)/k; ground=ss(yb-.5*k,yb+.5*k,yy)[...,None]
    # what the eye remembers: light first
    gl=np.exp(-((xx-sx)/(54*k))**2-((yy-sy)/(36*k))**2); sc_=f/np.maximum(dist,.5)      # points per meter on the ground
    # nothing but color closes the T: cool on one side, on fire where the sun goes down
    hue=noise(34*k,22*k,90,2)[...,None]; mx=ss(.30,.70,hue); far=(np.array([.030,.120,.125],np.float32)*(1-mx)+np.array([.150,.070,.230],np.float32)*mx)*(.45+1.3*n3)[...,None]+np.array([.42,.16,.20],np.float32)*(ss(.52,.78,noise(20*k,9*k,91,2))*.55)[...,None]+np.array([.10,.17,.05],np.float32)*(ss(.55,.8,n2)*.7)[...,None]
    far=far*(1-.80*gl)[...,None]+np.array([2.6,1.02,.24],np.float32)*(gl**1.1)[...,None]+np.array([.85,.22,.24],np.float32)*(np.exp(-((xx-sx-56*k)/(46*k))**2)*.42*n1)[...,None]
    topb=(np.clip(17*k+13*k*noise(40*k,400,96,2)[0]*1.3+13*k*np.exp(-((xx[0]-sx)/(46*k))**2)-4*k,6*k,46*k)+(yb-hz)).astype(np.float32)
    # the ground, in meters: a near corner, the road ahead, and the cross street that ends it
    Zr=Zw-z0; t_=X*dx_+Zr*dz_; nn=-X*dz_+Zr*dx_; wob=.10*(n1-.5)
    near=np.minimum(Zw-1.55-.10*X,9); walk=np.where(g,near,9); side=ss(.25,-.25,walk+wob*2)     # the pavement at your feet melts into the street
    glare=np.exp(-((xx-sx)/(10*k+.30*np.maximum(yy-hz,0)))**2)
    road=np.array([.046,.046,.120],np.float32)*(.6+.9*n2)[...,None]+np.array([.13,.040,.075],np.float32)*(.7*n1)[...,None]+np.array([1.9,.76,.20],np.float32)*(glare*(.08+.7*n2**2))[...,None]
    stone=np.array([.52,.30,.235],np.float32)*(.62+.55*n2)[...,None]+np.array([.05,.05,.13],np.float32)+np.array([2.0,.95,.34],np.float32)*(glare*(.10+.55*n2**2))[...,None]
    cross=ss(ZT-.4,ZT+.5,Zw)*g; road=road*(1-.35*cross)[...,None]+np.array([.075,.10,.24],np.float32)*(cross*.55*(.5+n2))[...,None]
    curb=0*np.exp(-(walk*sc_/(1.25*k**.6))**2)*g*ss(ZF+1.2,ZF+.6,Zw); lane=0*np.exp(-((Zw-(ZT+ZF)/2)*sc_*cam/np.maximum(dist,.5)/(.62*k**.6))**2)*(np.mod(X,1.9)<1.15)*g
    pr=1.16 if fam!="small" else 1.30; st=np.mod(t_+.25,pr)/pr; bar=ss(.0,.06,st)*ss(.60,.53,st)*ss(1.50,1.32,np.abs(nn)+wob*1.6)*ss(xe/dx_+.15,xe/dx_-.15,t_)*g; bar=warp(bl(bar,.30*K),1.7*K,9*k,40)*ss(.12,.34,n2+.35*n1)
    cream=np.array([1.35,1.10,.84],np.float32)*(.62+.45*n1+.6*glare)[...,None]+np.array([.05,.07,.20],np.float32); shade=(.42+.58*Sh)[...,None]
    fl0=road*(1-side[...,None])+stone*side[...,None]; fl0=fl0*(1-.85*curb[...,None])+np.array([1.05,.74,.52],np.float32)*.85*curb[...,None]; fl0=fl0*(1-lane[...,None])+np.array([1.5,.95,.22],np.float32)*lane[...,None]; road=(fl0*(1-bar[...,None])+cream*bar[...,None])*shade; src=far*(1-ground)+road*ground
    # which way the brush goes: along the stripes, along the street, up the houses
    D_=np.maximum(dist,.5); bx,by=(-dz_/D_-X*dx_/D_**2),(-cam*dx_/D_**2)*1.; bn=np.hypot(bx,by)+1e-6; onb=np.clip(bl((np.abs(nn)<1.5)&(t_<xe/dx_)&g,.8*K),0,1)*.72
    # somebody ahead: the pack is black, the rest melts into the street and the light
    b=(M>0)&(M<11); c=np.where(b[...,None],np.nan_to_num(np.clip(C,0,3)),0); m=b.astype(np.float32); m=bl(m,1.7*K); c=bl(c,1.7*K)/(m[...,None]+1e-3); fy_=hz+cam*75*k; q=(yy-(fy_-1.72*75*k))/(1.72*75*k)     # q: 0 crown, 1 feet
    c=warp(c,3.0*K,9*k,50); m=warp(m,3.4*K,10*k,52); keep=np.interp(q,[-.05,.04,.12,.22,.48,.62,.85,1.05],[.0,.0,.0,.55,.62,.42,.20,.0]).astype(np.float32); m=ss(.18,.75,m)*keep*(.70+.5*n3); m=np.clip(m,0,1)[...,None]; src=src*(1-m)+(c*.8+bl(src,5*k)*.2)*m
    pk=bl(((M==6)|(M==7)).astype(np.float32),1.1*K); pk=ss(.30,.72,warp(pk,2.6*K,11*k,60))[...,None]; src=src*(1-pk)+np.array([.0030,.0030,.0050],np.float32)*pk
    # the patch of paint: ragged, ends in bare glass
    a=ss(180*max(1,k**.62),104*max(1,k**.62),np.abs(xx-W*.50)+84*k**.5*(n1-.5)+46*(n2-.5)) if fam!="small" else ss(88,58,np.abs(xx-81)+40*(n1-.5)+34*(n2-.5)); topl=np.interp(xx[0]*S,np.arange(PW),cv2.GaussianBlur(topb[None],(0,0),.5*k*S)[0])[None]; top=yb-topl-14*k*(n3-.5); a=a*ss(top-6*k,top+6*k,yy); a=np.clip(np.maximum(a,m[...,0]*1.1*ss(-.03,.05,q)),0,1); a=np.maximum(a,pk[...,0]); hd=np.exp(-((xx-px)/(9*max(k,1)**.95*min(K,1)))**2-((q-(.045 if k<1.5 else .075))/(.075 if k<1.5 else .100))**2)*ss(-.055,-.01,q); a=f32(a)
    G=ground[...,0]; vert=np.clip(bl(np.maximum(m[...,0],pk[...,0]),2.2*K)*2.6,0,1); ang=(noise(17*k,13*k,70,2)-.5)*2.4; fx=np.where(G>.5,1.*(1-onb)+onb*bx/bn,np.cos(.9+ang)); fy=np.where(G>.5,.06*ang*(1-onb)+onb*by/bn,np.sin(-.9-ang)); hx=np.exp(-(np.hypot(xx-sx,yy-sy)/(34*k))**2); fx=fx*(1-hx)+hx; fy=fy*(1-hx)+.12*ang*hx; fx,fy=f32(fx*(1-vert)+vert*(.30*ang)),f32(fy*(1-vert)+vert*1.)
    s.put(broken(bl(src,1.2*K),80,14*k,.5),a*.80,.3); u=W*H/55000
    for i,(l,w,r,op,j,cv,amt) in enumerate(((17,3.3,.33,.80,.16,1.4,.60),(12,2.3,.28,.86,.19,1.6,.85),(8.5,1.55,.23,.88,.21,1.1,.95),(6,1.0,.19,.86,.22,.34,.95))):
        l,w,r=l*K,w*K,r*K**.7; s.dabs(broken(src,90+10*i,(16-2.4*i)*k,amt*(.62 if fam=="small" else .8)),a,fx,fy,W*H/(l*w*2)*cv,l,w,r,op,j,21+i)
    # the stripes once more, in a few thick, single touches of cream
    de=f32(np.clip(bar*G*1.1,0,1)*a); s.dabs(broken(src*1.05,130,8*k,.55),de,fx,fy,W*H/(7*K*1.25*K*2)*1.15,7*K,1.25*K,.22*K**.7,.80,.16,29)
    # the traffic light at the end of the crosswalk
    pm=f/(ze+4.1); lx=px+(xe+.42)*pm; gy=hz+cam*pm; pm*=.86; bb=hz-.52*pm; bh,bw=1.02*pm,.215*pm; bt_=bb-bh; wx=xx+2.6*K*(noise(6*k,7*k,171,2)-.5); wy=yy+2.4*K*(noise(7*k,6*k,172,2)-.5); e_=.7*K
    pole=ss(.048*pm+e_,.048*pm-e_,np.abs(wx-lx))*ss(bb-1,bb,wy)*ss(gy+.6,gy-.6,wy); box=ss(e_,-e_,np.maximum(np.abs(wx-lx)-bw,np.abs(wy-(bt_+bb)/2)-bh/2)); foot=ss(e_,-e_,np.maximum(np.abs(wx-lx)-.10*pm,np.abs(wy-gy+.05*pm)-.06*pm))
    tm=f32(np.maximum(np.maximum(pole,box),foot)); rim=ss(bw*.45,bw*1.0,wx-lx)*box+ss(0,.05*pm,wx-lx)*pole; tc=np.array([.0050,.0060,.0100],np.float32)*(.6+1.4*n3)[...,None]+np.array([.85,.40,.12],np.float32)*(rim*.42*(.4+n2))[...,None]
    s.E*=(1-tm)[...,None]; s.put(f32(tc),tm*.95,.35); s.dabs(f32(tc),tm,f32(.05*ang),1.,W*H/(6*K*.9*K*2)*2.6,7*K,1.2*K,.20*K**.7,.78,.25,173)
    for z_,cc_,on in ((.19,(.42,.018,.012),0),(.50,(.42,.17,.012),0),(.81,(.10,1.9,.85),1)):
        cy_=bt_+bh*z_; rr=np.hypot(wx-lx,wy-cy_); rl=bw*.66; al_=f32(ss(rl+e_,rl-e_,rr)); lc=np.array(cc_,np.float32)*(1.+.5*ss(rl,0,rr))[...,None]; s.put(f32(lc),al_,.4); s.dabs(f32(lc),al_,1.,.1,W*H/(4*K*.7*K*2)*1.6,3*K,.6*K,.15*K**.7,.7,.12,174)
        if on: s.E+=(np.exp(-(rr/(rl*.82))**4))[...,None]*np.array([.55,2.3,1.25],np.float32)+(np.exp(-(rr/(rl*3.6))**2)*.20)[...,None]*np.array([.10,1.1,.62],np.float32)
    # the gray jumpsuit: top and pants, in broad loose strokes along the arms and the legs; the edges stay open
    B0=((M==3)|(M==4)).astype(np.float32); FT=((M==5)|(M==10)).astype(np.float32); wb=1.0*K; amp=2.0*K
    gm=ss(.34,.66,warp(bl(B0,.75*K),amp,8*k,150)+.30*(noise(6*k,8*k,152,2)-.5)); cc=np.where((B0>0)[...,None],np.nan_to_num(np.clip(C,0,4)),0); cc=bl(cc,wb)/(bl(B0,wb)[...,None]+1e-3); L_=cc.mean(2); L_=np.clip((L_/(np.median(L_[B0>0])+1e-6)),.25,4)
    B1=B0; tone_=np.array([.150,.160,.180],np.float32)*(L_**1.25)[...,None]; warm=ss(1.35,2.6,L_)[...,None]; gc=tone_*(1-warm)+np.array([1.15,.80,.50],np.float32)*warm*.95; gc=gc*(.80+.42*noise(5*k,9*k,154,2))[...,None]+np.array([.012,.014,.030],np.float32)*ss(.8,.4,L_)[...,None]
    leg=ss(.50,.56,q); gc=gc*(1-.16*leg)[...,None]; fade=ss(1.03,.90,q+.05*(n3-.5)); gm=f32(gm*fade)
    nx=bl(N[...,0]*B0,1.2*K); fl_=f32(-bl(N[...,1]*B0,1.6*K)*.5+.12*ang); 
    lab=np.where(M==3,1,np.where(M==4,2,0)).astype(np.float32); sp=1-.75*np.exp(-((bl((X*0+1)*0+np.where(B0>0,0,1),.45*K))/.42)**-2.) if False else 1
    s.put(f32(gc),f32(bl(gm,.6*K)*.88),.3)
    for l,w,r_,op,cv,j,sd in ((9,1.95,.25,.78,2.4,.13,161),(6.5,1.25,.20,.80,.9,.17,162)): s.dabs(broken(gc*np.array([.97,.96,1.06],np.float32),180+sd,8*k,.26),gm,fl_,1.,W*H/(l*w*2*K*K)*cv,l*K,w*K,r_*K**.7,op,j,sd)
    ft=f32(ss(.40,.75,bl(FT,.6*K))*.30*ss(.88,.93,q)); s.dabs(np.broadcast_to(np.array([.62,.55,.50],np.float32),(PH,PW,3)),ft,1.,.1,W*H/(8*K*K)*1.6,4*K,.8*K,.16*K**.7,.6,.15,166)
    # the fold between top and pants, and between the legs
    bt=f32(np.exp(-((q-.505)/.012)**2)*gm*.20); s.dabs(np.broadcast_to(np.array([.045,.048,.060],np.float32),(PH,PW,3)),bt,1.,.05,W*H/(6*K*K)*1.4,5*K,.5*K,.14*K**.7,.5,.15,167)
    # the head: no more than a few plain dabs of dusk
    ha=f32(ss(.34,.68,hd+.30*(n3-.5))); hc=np.array([.055,.034,.070],np.float32)*(.5+1.2*n3)[...,None]+np.array([.55,.24,.10],np.float32)*(ss(px-1*k,px+9*k,xx)*.55)[...,None]
    s.put(f32(hc),f32(bl(ha,1.0*K)*.62)); s.dabs(broken(hc,140,7*k,.7),ha,f32(.16*ang),1.,W*H/(6*K*1.7*K*2)*3.2,6*K,1.7*K,.25*K**.7,.78,.18,33)
    # the pack once more, in a few thick black strokes with a cold edge; then the sun
    P1=(pk[...,0]>.42).astype(np.uint8); pc=np.array([.0022,.0022,.0036],np.float32)*(.6+1.6*n3)[...,None]+np.array([.040,.055,.085],np.float32)*(ss(.60,.82,noise(5*k,9*k,77,2))*.40)[...,None]+np.array([.9,.38,.09],np.float32)*(ss(px+7*k,px+13*k,xx)*ss(.45,.8,noise(4*k,8*k,78,2))*.35)[...,None]
    pb=f32(ss(.10,.62,pk[...,0])); s.put(np.broadcast_to(np.array([.0016,.0016,.0024],np.float32),(PH,PW,3)),pb*.93,.3)
    s.dabs(f32(pc),pb,f32(.22*ang),1.,W*H/(7*K*1.3*K*2)*4.5,7*K,1.3*K,.24*K**.7,.80,.20,31)
    R=np.hypot(xx-sx,(yy-sy)*1.12); sc=f32(np.array([4.6,2.7,.80],np.float32)*(.9+.3*n2)[...,None]); s.dabs(sc,f32(ss(9.5*k,5*k,R+5*k*(n3-.5))),1.,f32(.25*ang),260,6.5*k,1.1*k,.24*K,.80,.10,41); s.E+=(np.exp(-(R/(17*k))**2)*.34)[...,None]*np.array([1.7,.66,.16],np.float32)
    s.E+=(np.exp(-(R/((7.5 if fam=="small" else 6.8)*k**.9))**4)*(1-np.clip(bl(np.maximum(gm,pb),.5*K),0,1)))[...,None]*np.array([2.3,1.75,.85],np.float32)
    return s
if __name__=="__main__": t=time.time(); save(paint(),0); print(FAMILY,round(time.time()-t))
