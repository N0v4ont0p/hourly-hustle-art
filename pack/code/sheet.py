import sys; sys.path.insert(0,"/home/claude/oil"); import glass; from PIL import Image
f,ids,cols=sys.argv[1],[int(v) for v in sys.argv[2].split(",")],int(sys.argv[3]); W,H=[v*3 for v in glass.SZ[f]]; g=50; rows=-(-len(ids)//cols); s=glass.wall(cols*(W+g)+g,rows*(H+g)+g,sys.argv[4] if len(sys.argv)>4 else "dark")
for q,i in enumerate(ids): glass.put(s,Image.open(f"/home/claude/pack/out/{f}-{i}.png"),f,g+q%cols*(W+g),g+q//cols*(H+g))
s=s.convert("RGB"); s.thumbnail((2100,2100),Image.LANCZOS); s.save("/tmp/s.png")
