# preview on a Clear Home Screen: a wallpaper, the glass pane, the picture (inset 4 pt)
import sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
SZ={"small":(162,162),"medium":(342,162),"large":(342,358),"extraLarge":(342,554)}
def wall(w,h,kind):
    y,x=np.mgrid[0:h,0:w].astype(np.float32); u,v=x/1100,y/1100
    a=.5+.5*np.sin(u*2.2+v*1.6); b=.5+.5*np.sin(u*1.1-v*2.7+1.3)
    c1,c2,c3=((np.array([120,190,235]),np.array([245,200,170]),np.array([90,150,120])) if kind=="light" else (np.array([20,30,60]),np.array([70,40,90]),np.array([10,60,80])))
    return Image.fromarray(np.clip(c1*(1-a[...,None])*1+c2*a[...,None]*(1-b[...,None])+c3*a[...,None]*b[...,None],0,255).astype(np.uint8)).convert("RGBA")
def put(s,im,n,x,y,I=4):
    W,H=[v*3 for v in SZ[n]]; box=s.crop((x,y,x+W,y+H)).filter(ImageFilter.GaussianBlur(18)); box=Image.blend(box,Image.new("RGBA",box.size,(255,255,255,255)),.14)
    m=Image.new("L",(W,H),0); ImageDraw.Draw(m).rounded_rectangle((0,0,W-1,H-1),72,fill=255)
    im=im.convert("RGBA").resize((W-6*I,H-6*I),Image.LANCZOS); box.alpha_composite(im,(3*I,3*I)); ImageDraw.Draw(box).rounded_rectangle((1,1,W-2,H-2),72,outline=(255,255,255,110),width=2); s.paste(box,(x,y),m)
if __name__=="__main__":
    d,n,ids,out,kind=sys.argv[1:6]; ids=ids.split(","); W,H=[v*3 for v in SZ[n]]; cols=int(sys.argv[6]) if len(sys.argv)>6 else 3; rows=-(-len(ids)//cols); g=60
    s=wall(cols*(W+g)+g,rows*(H+g)+g,kind)
    for q,i in enumerate(ids): put(s,Image.open(f"{d}/{n}-{i}.png"),n,g+q%cols*(W+g),g+q//cols*(H+g))
    s=s.convert("RGB"); s.thumbnail((2000,2000),Image.LANCZOS); s.save(out)
