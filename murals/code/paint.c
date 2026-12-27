// Bristle painter in linear light. C: rgb emission or color, A: cover, Z: thickness of the paint.
#include <math.h>
#include <stdint.h>
#include <stdlib.h>
static inline uint32_t rn(uint32_t*s){uint32_t x=*s;x^=x<<13;x^=x>>17;x^=x<<5;return *s=x;}
static inline float U(uint32_t*s){return (rn(s)>>8)*(1.f/16777216.f);}
static inline float G(uint32_t*s){return (U(s)+U(s)+U(s)+U(s)-2.f)*1.73f;}
static inline float cl(float x,float a,float b){return x<a?a:x>b?b:x;}
static inline float sm(float a,float b,float x){x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);}
static inline void splat(float*C,float*A,float*Z,const uint8_t*M,int m,int w,int h,float x,float y,float r,const float*c,float a,float z){
  int x0=(int)floorf(x-r-1),x1=(int)ceilf(x+r+1),y0=(int)floorf(y-r-1),y1=(int)ceilf(y+r+1); if(x1<0||y1<0||x0>=w||y0>=h)return; if(x0<0)x0=0;if(y0<0)y0=0;if(x1>=w)x1=w-1;if(y1>=h)y1=h-1;
  for(int j=y0;j<=y1;j++)for(int i=x0;i<=x1;i++){float dx=i-x,dy=j-y,d=sqrtf(dx*dx+dy*dy),k=cl(r+.5f-d,0,1);if(k<=0)continue;size_t o=(size_t)j*w+i;if(M&&M[o]!=m)continue;k*=a;float*q=C+o*3;
    float na=A[o]+(1-A[o])*k; for(int e=0;e<3;e++)q[e]=(q[e]*A[o]*(1-k)+c[e]*k)/(na+1e-6f); A[o]=na; float dome=1-d*d/((r+.5f)*(r+.5f)); Z[o]+=(z*(.35f+.65f*dome)-Z[o])*k*.6f;}
}
static void lut(const float*K,int n,float T,float g,float*c){int i=0;while(i<n-2&&T>K[(i+1)*4])i++;float t=cl((T-K[i*4])/(K[(i+1)*4]-K[i*4]),0,1);for(int e=0;e<3;e++)c[e]=g*(K[i*4+1+e]*(1-t)+K[(i+1)*4+1+e]*t);}
// one tongue of fire: nb bristles which share a spine and peel off towards the tip
void ribbon(float*C,float*A,float*Z,int w,int h,const float*px,const float*py,const float*hw,int n,int nb,float r,float heat,float cool,float edge,float peel,float op,float gain,const float*K,int nk,uint32_t seed){
  uint32_t s=seed*2654435761u+77; for(int i=0;i<9;i++)rn(&s);
  int*ord=malloc(nb*sizeof(int)); for(int i=0;i<nb;i++)ord[i]=i; for(int i=nb-1;i>0;i--){int j=rn(&s)%(i+1),t=ord[i];ord[i]=ord[j];ord[j]=t;}
  for(int q=0;q<nb;q++){ float u=((ord[q]+.5f)/nb)*2-1+G(&s)*.03f, au=fabsf(u); float te=cl(1.02f-.42f*powf(au,1.6f)-.30f*U(&s)*U(&s)*1.6f,.12f,1), ts=.05f*U(&s), hb=G(&s)*.075f, p1=U(&s)*6.28f,p2=U(&s)*6.28f, f1=5+7*U(&s), wv=G(&s)*.10f, pl=peel*G(&s), rb=r*(.65f+.7f*U(&s)), zz=.5f+.5f*U(&s);
    float x=0,y=0,lx=1e9,ly=0,acc=0; float len=0; for(int i=1;i<n;i++)len+=hypotf(px[i]-px[i-1],py[i]-py[i-1]); int st=(int)(len/(rb*.24f))+4;
    for(int k=0;k<=st;k++){ float t=(float)k/st; if(t<ts||t>te)continue; float f=t*(n-1); int i=(int)f; if(i>n-2)i=n-2; f-=i; float dx=px[i+1]-px[i],dy=py[i+1]-py[i],m=hypotf(dx,dy)+1e-6f;
      float W=hw[i]*(1-f)+hw[i+1]*f, v=(t-ts)/(te-ts); float o=u*W+(wv*sinf(f1*t+p1)*W)+ pl*v*v*W*2.2f + sinf(9*t+p2)*W*.05f; x=px[i]+dx*f-dy/m*o; y=py[i]+dy*f+dx/m*o;
      float T=heat-cool*powf(t,1.15f)-edge*u*u*(.4f+.6f*t)+hb+.045f*sinf(13*t+p2)-.22f*v*v*v; float c[3]; lut(K,nk,T,gain,c); float fa=sm(-.02f,.20f,v)*(1-sm(.62f,1.f,v)*.75f); splat(C,A,Z,0,0,w,h,x,y,rb*(1-.72f*v*v)+.12f,c,op*fa*.36f,zz); }
  } free(ord);
}
// repaint a picture with dabs that follow a direction; a dab stays in the region (label) where it starts
void dabs(float*C,float*A,float*Z,int w,int h,const float*src,const float*sa,const float*fx,const float*fy,const uint8_t*M,int m,int nd,float len,float wid,float r,float op,float jit,uint32_t seed){
  uint32_t s=seed*2654435761u+13; for(int i=0;i<9;i++)rn(&s);
  for(int d=0;d<nd;d++){ float x=U(&s)*w,y=U(&s)*h; int i=(int)x,j=(int)y; size_t o=(size_t)j*w+i; if(M&&M[o]!=m)continue; if(U(&s)>sa[o]*1.6f||sa[o]<.03f)continue; float dl=1+G(&s)*jit; float L=len*(.6f+.8f*U(&s)),Wd=wid*(.6f+.8f*U(&s)); int nb=(int)(Wd*2/(r*1.25f))+1; float aa=op*cl(sa[o]*1.3f,0,1);
    for(int b=0;b<nb;b++){ float u=nb>1?((b+.5f)/nb*2-1):0; float cx=x,cy=y; float vx=fx[o],vy=fy[o],q=hypotf(vx,vy)+1e-6f; cx+=-vy/q*u*Wd;cy+=vx/q*u*Wd; int I=(int)cl(cx,0,w-1),J=(int)cl(cy,0,h-1); size_t O=(size_t)J*w+I; float bl=dl*(1+G(&s)*jit*1.1f); if(bl<.15f)bl=.15f; float c[3]; for(int e=0;e<3;e++)c[e]=(src[o*3+e]*.45f+src[O*3+e]*.55f)*bl; float rb=r*(.6f+.8f*U(&s)),z=.35f+.65f*U(&s); float bL=L*(.75f+.25f*U(&s))*(1-.3f*u*u); int st=(int)(bL/(rb*.6f))+2;
      cx-=vx/q*bL*.5f;cy-=vy/q*bL*.5f; for(int k=0;k<=st;k++){ float v=(float)k/st; I=(int)cx;J=(int)cy; if(I<0||J<0||I>=w||J>=h){vx=fx[o];vy=fy[o];}else{O=(size_t)J*w+I;vx=vx*.8f+fx[O]*.2f;vy=vy*.8f+fy[O]*.2f;} q=hypotf(vx,vy)+1e-6f; cx+=vx/q*bL/st;cy+=vy/q*bL/st; float fa=sm(0,.1f,v)*(1-sm(.55f,1,v)); splat(C,A,Z,M,m,w,h,cx,cy,rb*(1-.35f*v),c,aa*fa*.7f,z);} } }
}
