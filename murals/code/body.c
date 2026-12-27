// Two people, seen from behind, as round forms in real light. Gives color, material, screen normal per pixel; the painter does the rest.
#include <math.h>
#include <stdint.h>
#include <stddef.h>
typedef struct{float x,y,z;}V;
static inline V v3(float x,float y,float z){V r={x,y,z};return r;}
static inline V add(V a,V b){return v3(a.x+b.x,a.y+b.y,a.z+b.z);} static inline V sub(V a,V b){return v3(a.x-b.x,a.y-b.y,a.z-b.z);} static inline V mul(V a,float k){return v3(a.x*k,a.y*k,a.z*k);}
static inline float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;} static inline float len(V a){return sqrtf(dot(a,a));} static inline V nrm(V a){return mul(a,1/(len(a)+1e-9f));}
static inline float cl(float x,float a,float b){return x<a?a:x>b?b:x;} static inline float sm(float a,float b,float x){x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);} static inline float mixf(float a,float b,float t){return a+(b-a)*t;}
static inline float smin(float a,float b,float k){float h=cl(.5f+.5f*(b-a)/k,0,1);return mixf(b,a,h)-k*h*(1-h);} static inline float smax(float a,float b,float k){return -smin(-a,-b,k);}
static inline float hs(int x,int y,int z){uint32_t h=x*374761393u+y*668265263u+z*2147483647u;h=(h^(h>>13))*1274126177u;return ((h^(h>>16))&0xffffff)/16777215.f;}
static float ns(V p){int X=floorf(p.x),Y=floorf(p.y),Z=floorf(p.z);float x=p.x-X,y=p.y-Y,z=p.z-Z;x=x*x*(3-2*x);y=y*y*(3-2*y);z=z*z*(3-2*z);
 float a=mixf(mixf(hs(X,Y,Z),hs(X+1,Y,Z),x),mixf(hs(X,Y+1,Z),hs(X+1,Y+1,Z),x),y),b=mixf(mixf(hs(X,Y,Z+1),hs(X+1,Y,Z+1),x),mixf(hs(X,Y+1,Z+1),hs(X+1,Y+1,Z+1),x),y);return mixf(a,b,z);}
static inline float rc(V p,V a,V b,float r1,float r2){V d=sub(b,a),q=sub(p,a);float t=cl(dot(q,d)/(dot(d,d)+1e-9f),0,1);return len(sub(q,mul(d,t)))-mixf(r1,r2,t);}
static inline float el(V p,V c,V r){V q=sub(p,c);float k0=len(v3(q.x/r.x,q.y/r.y,q.z/r.z)),k1=len(v3(q.x/(r.x*r.x),q.y/(r.y*r.y),q.z/(r.z*r.z)));return k0*(k0-1)/(k1+1e-6f);}
static inline float bx(V p,V c,V h,float r){V q=v3(fabsf(p.x-c.x)-h.x+r,fabsf(p.y-c.y)-h.y+r,fabsf(p.z-c.z)-h.z+r);V m=v3(q.x>0?q.x:0,q.y>0?q.y:0,q.z>0?q.z:0);float i=fmaxf(q.x,fmaxf(q.y,q.z));return len(m)+(i<0?i:0)-r;}
enum{SKIN=1,HAIR,TOP,LEGS,SHOE,PACK,PACK2,STRAP,BELT,SOLE,GROUND};
static float gwid=1;
#define T(d_,m_) {float D_=(d_);if(D_<d){d=D_;*m=m_;}}
static float hand(V p,V w,V dir,float s){V e=add(w,mul(dir,.066f*s));float d=rc(p,w,e,  .026f*s,.031f*s);V f=add(e,mul(dir,.070f*s));d=smin(d,rc(p,add(e,v3(.008,0,.008)),add(f,v3(.004,.006,.012)),.019f*s,.011f*s),.02f);d=smin(d,rc(p,add(e,v3(-.010,0,-.006)),add(f,v3(-.010,.004,.004)),.018f*s,.011f*s),.02f);V t=add(w,add(mul(dir,.05f*s),v3(0,0,.028f*s)));return smin(d,rc(p,t,add(t,add(mul(dir,.05f*s),v3(0,0,.012f))),.013f*s,.010f*s),.012f);}
static float fold(V p,float f,float a){float n=ns(mul(p,f));float r=1-fabsf(2*n-1);return a*r*r;}
static float walker(V p,int*m){ float d=1e9;
 // hoodie
 V q=p;q.z/=.76f; float b=rc(q,v3(0,.95,0),v3(0,1.33,0),.148f,.152f)*.80f; b=smin(b,rc(p,v3(-.135,1.385,0),v3(.135,1.385,0),.074f,.074f),.06f); b=smax(b,.875f-p.y,.02f);
 V sR=v3(.178,1.385,0),eR=v3(.232,1.135,.03),wR=v3(.215,.955,.19), sL=v3(-.178,1.385,0),eL=v3(-.246,1.145,-.075),wL=v3(-.268,.915,-.055);
 float a=smin(rc(p,sR,eR,.072f,.060f),rc(p,eR,wR,.060f,.044f),.03f); a=fminf(a,smin(rc(p,sL,eL,.072f,.060f),rc(p,eL,wL,.060f,.044f),.03f));
 b=smin(b,a,.035f); b=smin(b,el(p,v3(0,1.452,-.062),v3(.118,.052,.078)),.03f); float ne=fminf(len(sub(p,eL)),len(sub(p,eR))); b+=.004f-fold(v3(p.x,p.y*2.1f+p.x*1.3f,p.z),13,.010f)*(.5f+1.0f*sm(.22f,.02f,ne)+.7f*sm(1.02f,.90f,p.y)); T(b,TOP)
 // jeans
 V hR=v3(.082,.90,0),kR=v3(.098,.505,-.005),nR=v3(.105,.150,-.285), hL=v3(-.082,.90,0),kL=v3(-.092,.515,.150),nL=v3(-.095,.115,.235);
 float j=smin(rc(p,hR,kR,.098f,.068f),rc(p,kR,nR,.068f,.056f),.03f), i=smin(rc(p,hL,kL,.098f,.068f),rc(p,kL,nL,.068f,.056f),.03f); j=smin(j,i,.018f); j=smin(j,el(p,v3(0,.905,-.012),v3(.150,.115,.118)),.04f); float nk=fminf(len(sub(p,kL)),len(sub(p,kR))),na=fminf(len(sub(p,nL)),len(sub(p,nR)));
 j+=.003f-fold(v3(p.x*1.2f,p.y*2.4f,p.z),12,.009f)*(.25f+1.f*sm(.20f,.02f,nk)+1.3f*sm(.20f,.03f,na)); T(j,LEGS)
 // shoes: the back heel lifts
 float s=rc(p,v3(.106,.105,-.325),v3(.110,.045,-.175),.050f,.040f), s2=rc(p,v3(-.098,.065,.225),v3(-.105,.045,.395),.050f,.040f); T(fminf(s,s2),SHOE)
 T(rc(p,v3(.106,.066,-.352),v3(.110,.014,-.170),.043f,.030f),SOLE) T(smax(rc(p,v3(-.098,.018,.215),v3(-.105,.018,.400),.050f,.042f),fabsf(p.y-.018f)-.018f,.008f),SOLE)
 // backpack
 float P=bx(p,v3(0,1.185,-.205),v3(.158,.225,.092),.070f); P=smin(P,el(p,v3(0,1.32,-.20),v3(.140,.115,.088)),.05f); P+=.003f-fold(v3(p.x,p.y,p.z),10,.006f); float zp=fabsf(len(v3(p.x/1.0f,(p.y-1.215f)*.92f,0))-.150f); P+=.004f*sm(.010f,.0f,zp)*(p.z<-.24f); T(P,PACK)
 float Q=bx(p,v3(0,1.075,-.300),v3(.122,.098,.040),.035f)+.002f-fold(p,14,.004f); T(Q,PACK2) T(bx(p,v3(.172,1.07,-.195),v3(.022,.085,.055),.02f),PACK2) T(bx(p,v3(-.172,1.07,-.195),v3(.022,.085,.055),.02f),PACK2)
 for(int k=-1;k<=1;k+=2){ float u=rc(v3(p.x,p.y,p.z),v3(k*.092,1.375,-.150),v3(k*.108,1.462,-.030),.019f,.021f);u=smin(u,rc(p,v3(k*.108,1.462,-.030),v3(k*.118,1.400,.090),.021f,.021f),.02f);T(u,STRAP) T(rc(p,v3(k*.150,1.02,-.17),v3(k*.165,.985,-.05),.010f,.010f),STRAP)}
 {V c=sub(p,v3(0,1.425,-.185));float r=sqrtf(c.x*c.x+c.y*c.y)-.032f;T(sqrtf(r*r+c.z*c.z)-.008f,STRAP)}
 T(rc(p,v3(.050,1.02,-.342),v3(.052,.955,-.345),.006f,.011f),STRAP)
 // hands, neck, head
 T(hand(p,wR,nrm(v3(-.05,-.55,.55)),1.f),SKIN) T(hand(p,wL,nrm(v3(-.02,-1,.10)),1.f),SKIN)
 T(rc(p,v3(0,1.42,-.005),v3(0,1.53,.005),.050f,.048f),SKIN) T(smin(el(p,v3(.004,1.598,.018),v3(.072,.106,.086)),fminf(el(p,v3(.080,1.592,.008),v3(.012,.030,.019)),el(p,v3(-.074,1.592,.008),v3(.012,.030,.019))),.008f),SKIN)
 {V h=p; float ang=atan2f(h.x,-(h.z+.01f)); float g=el(h,v3(.002,1.642,-.004),v3(.093,.098,.112)); g=smin(g,el(h,v3(0,1.572,-.042),v3(.080,.078,.062)),.03f); g=smax(g,(1.508f+.012f*sinf(ang*9)+.010f*sinf(ang*23+1))-h.y,.012f); g=smax(g,(h.z-.035f)-.9f*(h.y-1.60f),.02f); float st=ns(v3(ang*9,h.y*7,2)); g+=-.010f*st+.004f+.0035f*sinf(ang*46+st*7+h.y*20); T(g*.8f,HAIR)}
 return d; }
static float jumpsuit(V p,int*m){ float d=1e9; // standing, weight on one leg, hands in the pockets, head turned to the light
 float tw=.10f*sm(.95f,1.4f,p.y); V o=p; {float c=cosf(tw),s=sinf(tw);p.x=o.x*c-o.z*s;p.z=o.x*s+o.z*c;} p.x-=.018f*sm(.9f,1.2f,p.y)-.02f*sm(1.2f,1.45f,p.y);
 V q=p;q.z/=.74f; float w=1.075f; float b=rc(q,v3(0,1.13,0),v3(0,1.34,0),.128f,.156f)*.80f; b=smin(b,rc(p,v3(-.140,1.388,0),v3(.140,1.388,0),.070f,.070f),.055f); b=smin(b,rc(q,v3(0,1.075,0),v3(0,.95,0),.118f,.160f)*.80f,.035f);
 V sR=v3(.182,1.385,0),eR=v3(.268,1.140,-.060),wR=v3(.190,.955,.035), sL=v3(-.182,1.385,0),eL=v3(-.236,1.130,-.030),wL=v3(-.232,.900,.045);
 float a=smin(rc(p,sR,eR,.076f,.066f),rc(p,eR,mul(add(eR,wR),.5f),.066f,.056f),.03f);a=fminf(a,smin(rc(p,sL,eL,.076f,.066f),rc(p,eL,mul(add(eL,wL),.5f),.066f,.056f),.03f)); b=smin(b,a,.04f);
 V hR=v3(.088,.90,0),kR=v3(.100,.50,.015),nR=v3(.100,.12,-.02), hL=v3(-.088,.89,0),kL=v3(-.120,.50,.085),nL=v3(-.150,.12,.05);
 float j=smin(rc(p,hR,kR,.112f,.092f),rc(p,kR,nR,.092f,.082f),.05f),i=smin(rc(p,hL,kL,.112f,.092f),rc(p,kL,nL,.092f,.082f),.05f); j=smin(j,i,.02f); j=smin(j,el(p,v3(0,.905,-.02),v3(.166,.130,.132)),.05f); b=smin(b,j,.05f); b=smax(b,.085f-p.y,.01f);
 float ne=fminf(len(sub(p,eL)),len(sub(p,eR))),nk=fminf(len(sub(p,kL)),len(sub(p,kR))),be=fabsf(p.y-w); b+=.006f-fold(v3(p.x*1.1f,p.y*1.5f-fabsf(p.x)*1.6f,p.z),10,.013f)*(.45f+1.1f*sm(.20f,.02f,ne)+.8f*sm(.22f,.03f,nk)+.9f*sm(.16f,.01f,be)); b+=.006f*sm(.007f,0,fabsf(p.y-(1.315f-.05f*p.x*p.x*8)))*(p.z<0)+.005f*sm(.006f,0,fabsf(p.x))*(p.y<w&&p.y>.62f&&p.z<0); T(b,TOP)
 {float g=rc(q,v3(0,1.12,0),v3(0,1.04,0),.150f,.150f)*.80f;g=smax(g,fabsf(p.y-1.080f-.05f*p.x)-.021f,.006f);T(g,BELT)}
 T(smax(fabsf(len(v3(p.x,0,(p.z+.004f)*1.05f))-(.072f-.25f*(p.y-1.46f)))-.007f,fabsf(p.y-1.452f-.012f*(p.z<0))-.030f,.008f),TOP)
 for(int k=0;k<2;k++){V e=k?eL:eR,u=k?wL:wR;V h=mul(add(e,u),.5f);V dd=nrm(sub(u,e));T(rc(p,sub(h,mul(dd,.012f)),add(h,mul(dd,.022f)),.062f,.060f),TOP) T(rc(p,h,u,.039f,.030f),SKIN) } T(hand(p,wL,nrm(v3(.04,-1,.16)),1.f),SKIN)
 T(fminf(rc(p,v3(.100,.055,-.05),v3(.112,.045,.12),.050f,.040f),rc(p,v3(-.150,.055,.02),v3(-.185,.045,.18),.050f,.040f)),SHOE)
 T(rc(p,v3(0,1.42,0),v3(.006,1.53,.010),.047f,.045f),SKIN)
 {V h=sub(p,v3(.008,1.60,.012)); float t=.40f,c=cosf(t),s=sinf(t); V r=v3(h.x*c-h.z*s,h.y,h.x*s+h.z*c); // the head looks to the right, to the sun
  float f=el(r,v3(0,-.004,.006),v3(.070,.105,.085)); f=smin(f,rc(r,v3(0,-.022,.086),v3(0,-.034,.098),.010f,.010f),.018f); f=smin(f,el(r,v3(0,-.080,.055),v3(.030,.026,.030)),.03f); f=smin(f,el(r,v3(.072,-.008,.0),v3(.011,.029,.018)),.006f); T(f,SKIN)
  float ang=atan2f(r.x,-(r.z+.01f)); float g=el(r,v3(0,.040,-.014),v3(.092,.097,.108)); float lk=ns(v3(ang*3,p.y*5,1)); g=smin(g,rc(r,v3(0,-.02,-.055),v3(.0,-.165-.02f*lk,-.070),.074f,.050f),.05f); g=smin(g,rc(r,v3(-.050,-.02,-.02),v3(-.060,-.150,-.030),.040f,.026f),.04f); g=smax(g,(r.z-.028f)-.85f*(r.y-.012f),.02f); float st=ns(v3(ang*9,p.y*6,2)); g+=-.010f*st+.004f+.0035f*sinf(ang*44+st*8+p.y*14); g=smin(g,rc(r,v3(-.03,-.14,-.085),v3(-.105,-.19,-.120),.018f,.003f),.03f); T(g*.75f,HAIR)}
 return d*.95f; }
static float map(V p,int sc,int*m){return sc==0?walker(p,m):jumpsuit(p,m);}
static float shadow(V p,V l,int sc){float r=1,t=.02f;int m;for(int i=0;i<46&&t<3.2f;i++){V q=add(p,mul(l,t));if(q.y>1.9f||fabsf(q.x)>.65f&&q.x*l.x>0||fabsf(q.z)>.75f&&q.z*l.z>0)break;float d=map(q,sc,&m);if(d<.0015f)return 0;float k=11*d/t;if(k<r)r=k;t+=cl(d*.9f,.010f,.12f);}return cl(r,0,1);}
// cam: position; the picture plane is upright: x=cx+f*X/Z, y=cy-f*Y/Z
void render(int w,int h,int sc,float yaw,float cxm,float cym,float czm,float f,float cx,float cy,const float*sun,const float*suncol,const float*sky,const float*bounce,const float*alb,float*C,uint8_t*M,float*N,float*Zd,float*Sh){
 float cyw=cosf(yaw),syw=sinf(yaw); V L=nrm(v3(sun[0],sun[1],sun[2])); V Lb=v3(L.x*cyw-L.z*syw,L.y,L.x*syw+L.z*cyw);
 #pragma omp parallel for schedule(dynamic,8)
 for(int j=0;j<h;j++)for(int i=0;i<w;i++){ size_t o=(size_t)j*w+i; V dw=nrm(v3((i+.5f-cx)/f,(cy-j-.5f)/f,1)),ow=v3(cxm,cym,czm); V rd=v3(dw.x*cyw-dw.z*syw,dw.y,dw.x*syw+dw.z*cyw),ro=v3(ow.x*cyw-ow.z*syw,ow.y,ow.x*syw+ow.z*cyw);
  // a box round the body
  float t0=0,t1=1e9; float O[3]={ro.x,ro.y,ro.z},D[3]={rd.x,rd.y,rd.z},A[3]={-.48f,-.02f,-.55f},B[3]={.48f,1.82f,.58f}; for(int k=0;k<3;k++){float a=(A[k]-O[k])/(D[k]+1e-9f),b=(B[k]-O[k])/(D[k]+1e-9f);if(a>b){float t=a;a=b;b=t;}if(a>t0)t0=a;if(b<t1)t1=b;}
  int m=0;float t=t0;int hit=0; if(t1>t0)for(int k=0;k<120&&t<t1;k++){float d=map(add(ro,mul(rd,t)),sc,&m);if(d<.0007f){hit=1;break;}t+=d*.85f;}
  Sh[o]=1; if(hit){ V p=add(ro,mul(rd,t)); int q; float e=.0014f; V n=nrm(v3(map(add(p,v3(e,0,0)),sc,&q)-map(sub(p,v3(e,0,0)),sc,&q),map(add(p,v3(0,e,0)),sc,&q)-map(sub(p,v3(0,e,0)),sc,&q),map(add(p,v3(0,0,e)),sc,&q)-map(sub(p,v3(0,0,e)),sc,&q)));
    float ao=1,k=1; for(int s=1;s<=5;s++){float r=.022f*s*1.3f;float g=map(add(p,mul(n,r)),sc,&q);ao-=(r-g)*k*2.4f;k*=.72f;} ao=cl(ao,.12f,1); float nl=dot(n,Lb),sh=nl>0?shadow(add(p,mul(n,.004f)),Lb,sc):0; float fr=powf(1-cl(-dot(n,rd),0,1),3.f), up=.5f+.5f*n.y; float wrap=cl((nl+.25f)/1.25f,0,1); const float*a=alb+m*3; float back=cl(dot(rd,Lb),0,1);
    for(int c=0;c<3;c++){ float l=suncol[c]*(cl(nl,0,1)*sh*.92f+wrap*.05f)+sky[c]*up*ao+bounce[c]*(1-up)*ao*cl(1.4f-p.y*.55f,.3f,1.3f); float v=a[c]*l; v+=suncol[c]*fr*sm(-.05f,.45f,dot(n,Lb))*(.25f+.75f*sh)*(m==HAIR?.55f:.42f*(.25f+a[c]))+sky[c]*fr*ao*.07f; if(m==HAIR){float ang=atan2f(p.x,-p.z);v*=.72f+.56f*ns(v3(ang*30,p.y*4,5));} C[o*3+c]=v;}
    M[o]=m; V nw=v3(n.x*cyw+n.z*syw,n.y,-n.x*syw+n.z*cyw); N[o*2]=nw.x;N[o*2+1]=-nw.y; Zd[o]=t*dot(dw,v3(0,0,1)); }
  else if(dw.y<-1e-4f){ float g=-ow.y/dw.y; V p=add(ow,mul(dw,g)); M[o]=GROUND; Zd[o]=g*dw.z; N[o*2]=0;N[o*2+1]=-1; V pb=v3(p.x*cyw-p.z*syw,p.y,p.x*syw+p.z*cyw); if(len(pb)<7) Sh[o]=shadow(add(pb,v3(0,.003f,0)),Lb,sc); C[o*3]=p.x;C[o*3+1]=p.z;C[o*3+2]=0; }
  else {M[o]=0;Zd[o]=1e6;} }
}
