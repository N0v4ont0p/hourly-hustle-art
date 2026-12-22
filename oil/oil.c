// Thick oil paint: every stroke carries bristle grooves, half-mixed pigments and a height map that is lit afterwards.
#include <math.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
typedef float f;
static inline f clampf(f x,f a,f b){return x<a?a:x>b?b:x;}
static inline f sst(f a,f b,f x){f t=clampf((x-a)/(b-a),0,1);return t*t*(3-2*t);}
static inline f lerp(f a,f b,f t){return a+(b-a)*t;}
static inline uint32_t hsh(int32_t x,int32_t y,uint32_t s){uint32_t h=s^((uint32_t)x*374761393u)^((uint32_t)y*668265263u);h=(h^(h>>13))*1274126177u;h^=h>>16;h*=2246822519u;return h^(h>>13);}
static inline f rnd(int32_t x,int32_t y,uint32_t s){return (hsh(x,y,s)&0xFFFFFF)/16777215.0f;}
static f vn(f x,f y,uint32_t s){f fx=floorf(x),fy=floorf(y);int32_t i=(int32_t)fx,j=(int32_t)fy;f u=x-fx,v=y-fy;u=u*u*(3-2*u);v=v*v*(3-2*v);
  return lerp(lerp(rnd(i,j,s),rnd(i+1,j,s),u),lerp(rnd(i,j+1,s),rnd(i+1,j+1,s),u),v);}
static f fbm(f x,f y,uint32_t s){return (vn(x,y,s)+0.5f*vn(x*2.03f+7.1f,y*2.03f+3.3f,s+1)+0.25f*vn(x*4.1f+1.7f,y*4.1f+9.2f,s+2))/1.75f;}

typedef struct{int W,H; f*C;f*A;f*Ht;f*E;f*G;} Cv; // C rgb, E rgb emission, G gloss

// P: 0 load length(px, where it runs dry) 1 tail(px) 2 relief 3 gloss 4 emission 5 edge roughness 6 streak px 7 alpha
//    8 startcap(px) 9 wet pick-up 10 groove depth 11 dry amount over the whole stroke 12 pigment contrast 13 streak length px
void stroke(Cv*c,const f*px,const f*py,const f*ps,const f*hw,int n,const f*pig,int np,const f*P,uint32_t seed){
  int W=c->W,H=c->H; f mx=0; f x0=1e9,y0=1e9,x1=-1e9,y1=-1e9;
  for(int i=0;i<n;i++){if(hw[i]>mx)mx=hw[i]; if(px[i]<x0)x0=px[i]; if(px[i]>x1)x1=px[i]; if(py[i]<y0)y0=py[i]; if(py[i]>y1)y1=py[i];}
  f R=mx*1.25f+3; int X0=(int)fmaxf(0,x0-R),X1=(int)fminf(W-1,x1+R),Y0=(int)fmaxf(0,y0-R),Y1=(int)fminf(H-1,y1+R);
  f L=ps[n-1]; const int ST=6;
  f load=P[0],tail=P[1],rel=P[2],gloss=P[3],em=P[4],rough=P[5],stw=P[6],alp=P[7],cap=P[8],wet=P[9],gro=P[10],dry=P[11],pc=P[12],stl=P[13];
  #pragma omp parallel for schedule(dynamic,8)
  for(int y=Y0;y<=Y1;y++) for(int x=X0;x<=X1;x++){
    f bd=1e18f;int bi=0;
    for(int i=0;i<n;i+=ST){f dx=x-px[i],dy=y-py[i],d=dx*dx+dy*dy;if(d<bd){bd=d;bi=i;}}
    { int i=n-1; f dx=x-px[i],dy=y-py[i],d=dx*dx+dy*dy;if(d<bd){bd=d;bi=i;} }
    if(bd>(R+ST*4)*(R+ST*4)*1.6f) continue;
    int a=bi-ST<0?0:bi-ST,b=bi+ST>n-1?n-1:bi+ST;
    for(int i=a;i<=b;i++){f dx=x-px[i],dy=y-py[i],d=dx*dx+dy*dy;if(d<bd){bd=d;bi=i;}}
    int i0=bi>0?bi-1:0,i1=bi<n-1?bi+1:n-1; f tx=px[i1]-px[i0],ty=py[i1]-py[i0],tl=sqrtf(tx*tx+ty*ty)+1e-6f;tx/=tl;ty/=tl;
    f dx=x-px[bi],dy=y-py[bi]; f al=dx*tx+dy*ty, la=-dx*ty+dy*tx; f s=ps[bi]+al; f w=hw[bi]; if(w<0.3f)continue;
    f t=la/w;
    // the outline wanders
    f en=(vn(s/ (mx*0.9f+4),t>0?3.5f:9.5f,seed+11)-0.5f)*2*rough + (vn(s/7.f,t>0?1.5f:5.5f,seed+12)-0.5f)*rough*0.8f;
    f at=fabsf(t)*(1+en*0.35f);
    if(at>1.12f) continue;
    f lat=t*w; // px across
    f wob=(vn(s/(stl*0.7f),lat/(mx*0.6f+3),seed+21)-0.5f)*mx*0.16f; f lt=lat+wob;
    // each bristle starts and stops at its own place
    f br=vn(lt/2.6f,0.5f,seed+31), br2=vn(lt/9.f,4.5f,seed+32);
    f bs=-cap*(sqrtf(fmaxf(0,1-at*at)))*(0.55f+0.6f*br2)+ (br-0.5f)*cap*0.35f;
    f be=L-tail*(0.65f*br+0.35f*br2)*(1)+ (1-at*at)*mx*0.12f;
    f cs=sst(bs-1.2f,bs+1.2f,s)*(1-sst(be-1.5f,be+2.5f,s));
    if(cs<=0.002f) continue;
    f edge=1-sst(1-1.6f/w-0.02f,1+0.6f/w,at);
    // running dry: gaps open between the bristles
    f used=clampf(s/load,0,1.6f); f d0=dry+ (1-dry)*powf(used,2.6f)*0.9f; 
    f gn=0.62f*vn(lt/2.1f,s/(stl*0.45f),seed+41)+0.38f*vn(lt/6.5f,s/(stl*0.25f),seed+42);
    f grain=vn(x/2.2f,y/2.2f,77); gn=gn*0.86f+grain*0.14f;
    f cov=1; if(d0>0.01f){f th=d0*0.86f; cov=sst(th-0.09f,th+0.07f,gn);}
    f A=edge*cs*cov*alp; if(A<=0.002f) continue;
    // half-mixed pigments in long streaks
    f v=0.50f*vn(lt/(stw*3.2f),s/(stl*2.2f),seed+51)+0.34f*vn(lt/stw,s/(stl*1.2f),seed+52)+0.16f*vn(lt/(stw*0.34f),s/(stl*0.6f),seed+53);
    v=clampf((v-0.5f)*pc+0.5f,0,0.9999f)*(np-1); int k=(int)v; f fr=v-k; fr=sst(0.22f,0.78f,fr);
    f col[3]; for(int q=0;q<3;q++) col[q]=lerp(pig[k*3+q],pig[(k+1<np?k+1:k)*3+q],fr);
    f sh=0.93f+0.14f*vn(lt/1.7f,s/(stl*0.5f),seed+54); for(int q=0;q<3;q++) col[q]*=sh;
    // height: grooves, a ridge pushed out at each side, a heap where the brush lands and lifts, slow swell
    f g1=vn(lt/2.3f,s/(stl*1.1f),seed+61),g2=vn(lt/5.5f,s/(stl*1.4f),seed+62),g3=vn(lt/14.f,s/(stl*0.8f),seed+63);
    f body=0.55f+gro*(0.42f*(g1-0.5f)+0.50f*(g2-0.5f)+0.45f*(g3-0.5f));
    f er=expf(-powf((at-0.90f)/0.075f,2))*0.42f*(0.4f+1.1f*vn(s/28.f,t>0?2.5f:7.5f,seed+64));
    f hs=expf(-powf((s-bs-4)/(6.f+mx*0.05f),2))*0.45f + expf(-powf((be-s-3)/6.f,2))*0.30f*(br);
    f chat=(vn(s/9.f,lt/40.f,seed+65)-0.5f)*0.10f;
    f fall=1-0.55f*clampf(used,0,1);
    f h=rel*(body+er+hs+chat)*fall*sst(0,0.35f,(1-at)*w/6.f+0.12f)*(0.35f+0.65f*cov);
    int id=y*W+x; f*cc=c->C+id*3; f oA=c->A[id];
    f pk=wet*oA*vn(lt/4.f,s/(stl*0.8f),seed+71);
    f nA=A+oA*(1-A);
    for(int q=0;q<3;q++){f nc=lerp(col[q],cc[q],pk); cc[q]=nA>1e-4f?(nc*A+cc[q]*oA*(1-A))/nA:nc; c->E[id*3+q]=c->E[id*3+q]*(1-A)+nc*em*A;}
    c->Ht[id]=lerp(c->Ht[id],c->Ht[id]*0.10f+h,A); c->G[id]=lerp(c->G[id],gloss,A); c->A[id]=nA;
  }
}
// a drop: a wobbly dome, or a flat splash when dome is small
void drop(Cv*c,f cx,f cy,f r,f ex,f ang,const f*col,f dome,f gloss,f em,f alp,uint32_t seed){
  int W=c->W,H=c->H; f R=r*ex*1.4f+2; f ca=cosf(ang),sa=sinf(ang);
  for(int y=(int)fmaxf(0,cy-R);y<=(int)fminf(H-1,cy+R);y++)for(int x=(int)fmaxf(0,cx-R);x<=(int)fminf(W-1,cx+R);x++){
    f dx=x-cx,dy=y-cy; f u=(dx*ca+dy*sa)/ex,v=-dx*sa+dy*ca; if(u<0&&ex>1.3f) v*=1+(-u/r)*0.55f; f th=atan2f(v,u);
    f rr=r*(0.90f+0.20f*(vn(cosf(th)*0.9f+5,sinf(th)*0.9f+5,seed)*0.7f+0.3f*vn(cosf(th)*2+15,sinf(th)*2+5,seed+3))); f d=sqrtf(u*u+v*v); f A=(1-sst(rr-0.9f,rr+0.9f,d))*alp; if(A<=0.002f)continue;
    f q=clampf(d/rr,0,1); f h=dome*sqrtf(fmaxf(0,1-q*q*0.98f)); int id=y*W+x; f*cc=c->C+id*3; f oA=c->A[id],nA=A+oA*(1-A);
    for(int k=0;k<3;k++){cc[k]=nA>1e-4f?(col[k]*A+cc[k]*oA*(1-A))/nA:col[k]; c->E[id*3+k]=c->E[id*3+k]*(1-A)+col[k]*em*A;}
    c->Ht[id]=lerp(c->Ht[id],c->Ht[id]*0.35f+h,A); c->G[id]=lerp(c->G[id],gloss,A); c->A[id]=nA; }
}
// cellular cracks: F2-F1 distance in units of cell, and the cell's own random value
void cells(int W,int H,f cx,f cy,uint32_t seed,f*edge,f*id){
  #pragma omp parallel for
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){ f wx=x+(vn(x/9.f,y/9.f,seed+5)-0.5f)*cx*0.5f, wy=y+(vn(x/9.f+40,y/9.f,seed+6)-0.5f)*cy*0.5f; f u=wx/cx,v=wy/cy; int i=(int)floorf(u),j=(int)floorf(v); f a=9,b=9;f r=0;
    for(int q=-1;q<=1;q++)for(int p=-1;p<=1;p++){f ox=i+p+rnd(i+p,j+q,seed),oy=j+q+rnd(i+p,j+q,seed+1); f d=sqrtf((u-ox)*(u-ox)+(v-oy)*(v-oy)); if(d<a){b=a;a=d;r=rnd(i+p,j+q,seed+2);}else if(d<b)b=d;}
    edge[y*W+x]=b-a; id[y*W+x]=r; }
}
void noise2(int W,int H,f sx,f sy,uint32_t seed,f*o){
  #pragma omp parallel for
  for(int y=0;y<H;y++)for(int x=0;x<W;x++)o[y*W+x]=fbm(x/sx,y/sy,seed);}
