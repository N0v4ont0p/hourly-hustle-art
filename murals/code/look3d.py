import ctypes as ct,numpy as np,cv2,time,sys
L=ct.CDLL("/home/claude/memory/libbody.so"); F=ct.c_float; P=lambda a:a.ctypes.data_as(ct.POINTER(F))
def body(w,h,sc,yaw,cam,f,cx,cy,sun,sc_,sky,bo,alb):
    C=np.zeros((h,w,3),np.float32);M=np.zeros((h,w),np.uint8);N=np.zeros((h,w,2),np.float32);Z=np.zeros((h,w),np.float32);S=np.ones((h,w),np.float32); g=lambda v:np.ascontiguousarray(v,np.float32); a=[g(v) for v in (sun,sc_,sky,bo,alb)]
    L.render(w,h,sc,F(yaw),F(cam[0]),F(cam[1]),F(cam[2]),F(f),F(cx),F(cy),*[P(v) for v in a],P(C),M.ctypes.data_as(ct.POINTER(ct.c_uint8)),P(N),P(Z),P(S)); return C,M,N,Z,S
ALB=np.array([[0,0,0],[.62,.36,.24],[.055,.030,.020],[.80,.72,.58],[.055,.105,.23],[.72,.70,.66],[.030,.085,.125],[.040,.110,.155],[.05,.035,.03],[.2,.2,.2],[.85,.82,.76],[0,0,0]],np.float32)
if __name__=="__main__":
    R=[]
    for sc,yaw,al in ((0,.10,ALB),(1,-.45,None)):
        if al is None: al=ALB.copy(); al[3]=(.30,.31,.33); al[9]=(.22,.23,.25)
        t=time.time(); C,M,N,Z,S=body(700,900,sc,yaw,(0,1.1,-4),1750,350,560,(.85,.55,.45),(3.4,2.1,1.0),(.34,.46,.66),(.40,.26,.15),al); print(time.time()-t)
        b=(M>0)&(M<11); im=np.where(b[...,None],np.clip(1-np.exp(-C*1.15),0,1)**(1/2.2),.55); R.append(im)
    cv2.imwrite("/tmp/b.png",(np.hstack(R)[...,::-1]*255).astype(np.uint8))
