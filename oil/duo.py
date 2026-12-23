# Hourly Hustle, 2 layers: a real-looking master oil painting behind (full bleed), pure white Anton in front.
import sys, os; sys.path.insert(0,"/home/claude/oil")
from hustle import *          # Canvas-free helpers: layout, words, FAM, Q, save, blur, over, pm, S
IN=2
SET=["wave","lava1","vortex1","sea1","storm1","bloom1","ember1","clash1","wave1","vortex2","lava2","sea2","storm2","bloom2","clash2","ember2","wave2","vortex3","sea3","lava3","storm3","bloom3","ember3","clash3","wave3"]
def load(n): return cv2.cvtColor(cv2.imread(f"raw/{n}.png",cv2.IMREAD_COLOR),cv2.COLOR_BGR2RGB)
def art(im,W,H):
    h,w=im.shape[:2]; r=W/H; cw,ch=(w,w/r) if w/h<=r else (h*r,h)
    # of all the crops, the one with the most color and light, but calm at the left where the lines begin
    sm=im.astype(np.float32)/255; lum=sm.mean(2); sat=sm.max(2)-sm.min(2); best=None
    for q in np.linspace(0,1,9):
        x,y=int((w-cw)*q),int((h-ch)*q); c=lum[y:y+int(ch),x:x+int(cw)]; s=sat[y:y+int(ch),x:x+int(cw)]; k=int(c.shape[1]*.45)
        v=s.mean()+.5*c[:,k:].std()-.9*max(0,c[:,:k].mean()-.20)-.6*max(0,.13-c.mean())
        if best is None or v>best[0]: best=(v,x,y)
    _,x,y=best; o=cv2.resize(im[y:y+int(ch),x:x+int(cw)],(round(W*S),round(H*S)),interpolation=cv2.INTER_CUBIC if cw<W*S else cv2.INTER_AREA).astype(np.float32)/255
    o=np.clip(o+.45*(o-cv2.GaussianBlur(o,(0,0),1.2)),0,1); g=o.mean(2,keepdims=True)
    return np.clip(g+(o-g)*1.10,0,1)**.94
def piece(im,name,i):
    W,H,mx,my=FAM[name]; k=.62 if name=="small" else 1; rgb=art(im,W,H); a=np.ones(rgb.shape[:2],np.float32); t,f=words(W,H,mx,my,Q[i]); w_,h_=a.shape[1],a.shape[0]
    lum=cv2.GaussianBlur(rgb.mean(2),(0,0),8*k); near=np.clip(blur(t,15*k)*1.2,0,1)
    rgb=rgb*(1-near*np.clip(.10+1.15*np.clip(lum-.20,0,1),0,.62))[...,None]        # it sinks back only where words stand on light paint
    out=pm(rgb,a)
    for sg,dy,al in ((14*k,8*k,.62),(3.2*k,3.2*k,.60)):
        s=np.clip(cv2.warpAffine(blur(t,sg),np.float32([[1,0,dy*.3],[0,1,dy]]),(w_,h_)),0,1)*al*a; out=over(out,np.dstack([np.zeros_like(rgb),s]))
    out=over(out,np.dstack([t]*4)); return crop(out)
def source(i):
    im=load(SET[i%25]); return im if i<25 else im[::-1]
if __name__=="__main__":
    out=sys.argv[1]; fams=sys.argv[2].split(","); ids=[int(v) for v in sys.argv[3].split(",")] if len(sys.argv)>3 else range(50); os.makedirs(out,exist_ok=True)
    for i in ids:
        if not os.path.exists(f"raw/{SET[i%25]}.png"): print("missing",SET[i%25]); continue
        im=source(i)
        for n in fams: save(piece(im,n,i),f"{out}/{n}-{i}.png",2/3 if n=="extraLarge" else 1,None if n=="small" else 256)
