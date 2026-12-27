# One mural, painted by code: an impression of a crosswalk at evening. Somebody is ahead, no more than a few strokes round a black pack.
from mem import *
def warp(a,amp,scale,seed):
    dx,dy=(noise(scale,scale,seed,2)-.5)*2*amp*S,(noise(scale,scale,seed+1,2)-.5)*2*amp*S; return cv2.remap(np.ascontiguousarray(a,np.float32),xx*S+dx,yy*S+dy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
def bl(a,s): return cv2.GaussianBlur(np.ascontiguousarray(a,np.float32),(0,0),s*S)
def broken(src,seed,sc,amt):
    """broken color: each patch leans to another hue; shadows go violet, lights go gold"""
    n=[noise(sc,sc*.8,seed+i,2)-.5 for i in range(3)]; lum=src.mean(2); o=src*np.dstack([np.exp(amt*2.6*n[0]),np.exp(amt*2.0*n[1]),np.exp(amt*2.8*n[2])]); sh=ss(.30,.02,lum)[...,None]; return f32(o+sh*np.dstack([.020+.10*np.clip(n[0],0,1),.010+.05*np.clip(n[1],0,1),.045+.16*np.clip(n[2],0,1)])*amt*1.6)
def paint(fam=FAMILY):
    s=Art(); px,hz,f=dict(medium=(188,66,300),small=(80,69,318),large=(178,146,660),extraLarge=(172,212,1000))[fam]; k=f/300.; K=k**.62; cam=1.06; sx,sy=px+76*min(k,1.35)*(.66 if fam=="small" else 1),hz-15*k
    al=ALB.copy(); al[3]=(.40,.415,.44); al[4]=(.335,.35,.375); al[5]=(.62,.61,.60); al[10]=(.30,.30,.30); al[6]=al[7]=(.0035,.0035,.0045); al[8]=(.004,.004,.005); al[2]=(.075,.040,.030); al[1]=(.42,.22,.15)
    C,M,N,Z,Sh=body(PW,PH,0,.10,(0,cam,-4),f*S,px*S,hz*S,(.92,.40,.40),(4.2,2.35,.95),(.30,.44,.70),(.42,.25,.14),al); g=(M==11); X,Zw=np.where(g,C[...,0],0),np.where(g,C[...,1],0); dist=np.where(g,Zw+4,1e3)
    n1,n2,n3=noise(80*k,12*k,3,3),noise(20*k,5*k,4,3),noise(26*k,18*k,6,3); up=(hz-yy)/k; ground=ss(hz-1.5*k,hz+1.5*k,yy)[...,None]
    # what the eye remembers: light first
    gl=np.exp(-((xx-sx)/(58*k))**2-((yy-sy)/(40*k))**2); far=np.array([.030,.110,.085],np.float32)*(.5+1.4*n3)[...,None]+np.array([.10,.045,.17],np.float32)*(1.2*ss(.45,.75,n2))[...,None]+np.array([2.6,1.05,.22],np.float32)*(gl**1.15)[...,None]+np.array([.9,.20,.22],np.float32)*(np.exp(-((xx-sx+44*k)/(60*k))**2)*.35*n1)[...,None]
    glare=np.exp(-((xx-sx)/(12*k+.34*np.maximum(yy-hz,0)))**2); road=np.array([.050,.052,.125],np.float32)*(.6+1.0*n2)[...,None]+np.array([.20,.060,.090],np.float32)*(.8*n1)[...,None]+np.array([2.3,.92,.22],np.float32)*(glare*(.10+.9*n2**2))[...,None]
    pr=1.42 if fam=="small" else 1.12; st=np.mod(Zw+.62,pr)/pr; bar=ss(.02,.06,st)*ss(.56,.50,st)*ss(-2.7,-2.2,X)*ss(2.9,2.4,X)*g*ss(13,8,dist); bar=warp(bl(bar,.35*k**.5),2.4*K,15*k,40)*ss(.16,.36,n2+.35*n1); cream=np.array([1.25,1.0,.74],np.float32)*(.55+.55*n1+1.0*glare)[...,None]+np.array([.05,.07,.20],np.float32)
    road=road*(1-bar[...,None])+cream*bar[...,None]; src=far*(1-ground)+road*ground
    # somebody ahead: the pack is black, the rest melts into the street and the light
    b=(M>0)&(M<11); c=np.where(b[...,None],np.nan_to_num(np.clip(C,0,3)),0); m=b.astype(np.float32); m=bl(m,1.7*K); c=bl(c,1.7*K)/(m[...,None]+1e-3); fy_=hz+cam*75*k; q=(yy-(fy_-1.72*75*k))/(1.72*75*k)     # q: 0 crown, 1 feet
    c=warp(c,3.0*K,9*k,50); m=warp(m,3.4*K,10*k,52); keep=np.interp(q,[-.05,.04,.12,.22,.48,.62,.85,1.05],[.0,.0,.0,.55,.62,.42,.20,.0]).astype(np.float32); m=ss(.18,.75,m)*keep*(.70+.5*n3); m=np.clip(m,0,1)[...,None]; src=src*(1-m)+(c*.8+bl(src,5*k)*.2)*m
    pk=bl(((M==6)|(M==7)).astype(np.float32),1.1*K); pk=ss(.30,.72,warp(pk,2.6*K,11*k,60))[...,None]; src=src*(1-pk)+np.array([.0030,.0030,.0050],np.float32)*pk
    # the patch of paint: ragged, ends in bare glass
    a=ss(166*max(1,k**.62),92*max(1,k**.62),np.abs(xx-W*.51)+84*k**.5*(n1-.5)+46*(n2-.5)) if fam!="small" else ss(84,50,np.abs(xx-81)+40*(n1-.5)+34*(n2-.5)); top=hz-(26+16*np.exp(-((xx-sx)/(50*k))**2)+26*(n3-.5)+18*(noise(30*k,300,8,2)-.5))*k; a=a*ss(top-7*k,top+7*k,yy); a=np.clip(np.maximum(a,m[...,0]*1.1*ss(-.03,.05,q)),0,1); a=np.maximum(a,pk[...,0]); hd=np.exp(-((xx-px)/(9*max(k,1)**.95*min(K,1)))**2-((q-(.045 if k<1.5 else .075))/(.075 if k<1.5 else .100))**2)*ss(-.055,-.01,q); a=f32(a)
    G=ground[...,0]; vert=np.clip(np.clip(bl(np.maximum(m[...,0],pk[...,0]),2.2*K)*2.6,0,1)*ss(hz-34*k,hz-22*k,yy)+np.exp(-((xx-px)/(26*K))**4)*ss(hz-24*k,hz-34*k,yy),0,1); ang=(noise(17*k,13*k,70,2)-.5)*2.4; fx=np.where(G>.5,1.,np.cos(.9+ang)); fy=np.where(G>.5,.10*ang,np.sin(-.9-ang)); hx=np.exp(-(np.hypot(xx-sx,yy-sy)/(34*k))**2); fx=fx*(1-hx)+hx; fy=fy*(1-hx)+.12*ang*hx; fx,fy=f32(fx*(1-vert)+vert*(.30*ang)),f32(fy*(1-vert)+vert*1.)
    s.put(broken(bl(src,1.2*K),80,14*k,.5),a*.80,.3); u=W*H/55000
    for i,(l,w,r,op,j,cv,amt) in enumerate(((19,3.6,.34,.80,.14,1.5,.55),(14,2.6,.30,.84,.17,1.6,.72),(10,1.8,.25,.86,.18,1.0,.80),(6.5,1.1,.20,.84,.20,.26,.85))):
        l,w,r=l*K,w*K,r*K**.7; s.dabs(broken(src,90+10*i,(16-2.4*i)*k,amt*(.62 if fam=="small" else .8)),a,fx,fy,W*H/(l*w*2)*cv,l,w,r,op,j,21+i)
    # the gray jumpsuit: top and pants, in broad loose strokes along the arms and the legs; the edges stay open
    B0=((M==3)|(M==4)).astype(np.float32); FT=((M==5)|(M==10)).astype(np.float32); wb=1.0*K; amp=1.25*K
    gm=ss(.34,.66,warp(bl(B0,.75*K),amp,8*k,150)+.16*(noise(6*k,8*k,152,2)-.5)); cc=np.where((B0>0)[...,None],np.nan_to_num(np.clip(C,0,4)),0); cc=bl(cc,wb)/(bl(B0,wb)[...,None]+1e-3); L_=cc.mean(2); L_=np.clip((L_/(np.median(L_[B0>0])+1e-6)),.25,4)
    tone_=np.array([.150,.160,.180],np.float32)*(L_**1.25)[...,None]; warm=ss(1.35,2.6,L_)[...,None]; gc=tone_*(1-warm)+np.array([1.15,.80,.50],np.float32)*warm*.95; gc=gc*(.80+.42*noise(5*k,9*k,154,2))[...,None]+np.array([.012,.014,.030],np.float32)*ss(.8,.4,L_)[...,None]
    leg=ss(.50,.56,q); gc=gc*(1-.16*leg)[...,None]; fade=ss(1.03,.95,q); gm=f32(gm*fade)
    nx=bl(N[...,0]*B0,1.2*K); fl_=f32(-bl(N[...,1]*B0,1.6*K)*.5+.12*ang); 
    lab=np.where(M==3,1,np.where(M==4,2,0)).astype(np.float32); sp=1-.75*np.exp(-((bl((X*0+1)*0+np.where(B0>0,0,1),.45*K))/.42)**-2.) if False else 1
    s.put(f32(gc),f32(bl(gm,.35*K)*.93),.3)
    for l,w,r_,op,cv,j,sd in ((8,1.35,.21,.70,2.6,.10,161),(5,.80,.16,.66,1.6,.12,162)): s.dabs(f32(gc),gm,fl_,1.,W*H/(l*w*2*K*K)*cv,l*K,w*K,r_*K**.7,op,j,sd)
    ft=f32(ss(.40,.75,bl(FT,.6*K))*.8*ss(.88,.93,q)); s.dabs(np.broadcast_to(np.array([.62,.55,.50],np.float32),(PH,PW,3)),ft,1.,.1,W*H/(8*K*K)*1.6,4*K,.8*K,.16*K**.7,.6,.15,166)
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
