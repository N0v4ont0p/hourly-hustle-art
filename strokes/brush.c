// A bristle-level oil paint simulator. Every pixel finds its place (s along, y across) on the stroke; there the brush has
// left grooves, clumps, pushed-up edges, a wet pile where it landed, and separate dry streaks where it ran out of paint.
#include <math.h>
#include <stdint.h>
#include <stdlib.h>
#define MIN(a,b) ((a)<(b)?(a):(b))
#define MAX(a,b) ((a)>(b)?(a):(b))
static inline float cl(float x,float a,float b){return x<a?a:x>b?b:x;}
static inline float ss(float a,float b,float x){x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);}
static inline float mix(float a,float b,float t){return a+(b-a)*t;}
static inline uint32_t hs(int x,int y,uint32_t s){uint32_t h=(uint32_t)x*374761393u+(uint32_t)y*668265263u+s*2246822519u;h=(h^(h>>13))*1274126177u;h^=h>>16;h*=2654435761u;return h^(h>>15);}
static inline float h1(int x,int y,uint32_t s){return hs(x,y,s)*(1.f/4294967296.f);}
// gradient noise, about -1..1
static float gn(float x,float y,uint32_t s){
  float fx=floorf(x),fy=floorf(y);int ix=(int)fx,iy=(int)fy;float u=x-fx,v=y-fy;
  float U=u*u*u*(u*(u*6-15)+10),V=v*v*v*(v*(v*6-15)+10),r[4];
  for(int k=0;k<4;k++){int a=k&1,b=k>>1;float t=h1(ix+a,iy+b,s)*6.2831853f;r[k]=cosf(t)*(u-a)+sinf(t)*(v-b);}
  return mix(mix(r[0],r[1],U),mix(r[2],r[3],U),V)*1.55f;
}
static float fbm(float x,float y,uint32_t s,int o){float a=0,w=.5f,n=0;for(int i=0;i<o;i++){a+=w*gn(x,y,s+i*17);n+=w;w*=.5f;x=x*2.03f+5.1f;y=y*2.03f-3.7f;}return a/n;}
// 1 value per bristle: noise that is rough across and very smooth along
static inline float br(float y,float s,float p,float l,uint32_t sd){return gn(y/p,s/l,sd);}

typedef struct{int W,H;float*C,*A,*Z,*G;}Cv;   // color(3), cover, height, gloss
typedef struct{float len,wid,dry,thick,pitch,load,c0,c1,c2,marb,accent,drag,skip,lump,wave,film;}Pr;

static void ramp(const float*pg,int n,float p,float*c){
  p=cl(p,0,.9999f)*(n-1);int i=(int)p;float t=p-i;t=t*t*(3-2*t);
  // pigments mix like paint (partly multiplied), not like light
  for(int k=0;k<3;k++){float a=pg[i*3+k],b=pg[i*3+3+k];float m=expf(mix(logf(a+.012f),logf(b+.012f),t))-.012f,l=mix(a,b,t);c[k]=mix(l,m,.45f);}
}
void stroke(Cv*cv,const float*X,const float*Y,const float*S,const float*Q,int n,const float*pg,int np,const float*acc,const Pr*P,uint32_t sd){
  const int W=cv->W,H=cv->H;const float w=P->wid,L=P->len,cap=w*.62f;     // w: half width, px
  float x0=1e9,x1=-1e9,y0=1e9,y1=-1e9;for(int i=0;i<n;i++){x0=MIN(x0,X[i]);x1=MAX(x1,X[i]);y0=MIN(y0,Y[i]);y1=MAX(y1,Y[i]);}
  float R=w*1.35f;int ax=MAX(0,(int)(x0-R)),bx=MIN(W-1,(int)(x1+R)),ay=MAX(0,(int)(y0-R)),by=MIN(H-1,(int)(y1+R));
  float*Cu=malloc(sizeof(float)*4*(size_t)W*H);for(size_t i=0;i<(size_t)W*H;i++){Cu[i*4]=cv->C[i*3];Cu[i*4+1]=cv->C[i*3+1];Cu[i*4+2]=cv->C[i*3+2];Cu[i*4+3]=cv->A[i];}
  for(int py=ay;py<=by;py++)for(int px=ax;px<=bx;px++){
    // every passage of the stroke over this pixel, first to last (a loop can cross itself)
    int hit[4],nh=0;float pd=1e18f,cd;cd=(px-X[0])*(px-X[0])+(py-Y[0])*(py-Y[0]);
    for(int i=0;i<n;i++){float nd=i+1<n?(px-X[i+1])*(px-X[i+1])+(py-Y[i+1])*(py-Y[i+1]):1e18f;if(cd<=pd&&cd<nd&&cd<R*R*1.2f&&nh<4)hit[nh++]=i;pd=cd;cd=nd;}
    for(int q=0;q<nh;q++){
      int i=hit[q];float tx,ty,s,y,al;
      {int a=i>0?i-1:0,b=i<n-1?i+1:n-1;tx=X[b]-X[a];ty=Y[b]-Y[a];float tl=sqrtf(tx*tx+ty*ty)+1e-6f;tx/=tl;ty/=tl;al=(px-X[i])*tx+(py-Y[i])*ty;}
      if((i==0&&al<0)||(i==n-1&&al>0)){s=S[i]+al;y=-(px-X[i])*ty+(py-Y[i])*tx;}
      else{int j=al>=0?i:i-1;j=MAX(0,MIN(n-2,j));float sl=S[j+1]-S[j]+1e-6f,f=al>=0?al/sl:1+al/sl;f=cl(f,0,1);
        int a=MAX(0,j-1),b=MIN(n-1,j+2);float ax_=(X[j+1]-X[a])*.5f,ay_=(Y[j+1]-Y[a])*.5f,bx_=(X[b]-X[j])*.5f,by_=(Y[b]-Y[j])*.5f,qx,qy;
        for(int z=0;z<3;z++){float f2=f*f,f3=f2*f,h0=2*f3-3*f2+1,h2=f3-2*f2+f,h3=-2*f3+3*f2,h4=f3-f2,d0=6*f2-6*f,d2=3*f2-4*f+1,d4=3*f2-2*f;
          qx=h0*X[j]+h2*ax_+h3*X[j+1]+h4*bx_;qy=h0*Y[j]+h2*ay_+h3*Y[j+1]+h4*by_;tx=d0*(X[j]-X[j+1])+d2*ax_+d4*bx_;ty=d0*(Y[j]-Y[j+1])+d2*ay_+d4*by_;
          float tt=tx*tx+ty*ty+1e-6f;f=cl(f+((px-qx)*tx+(py-qy)*ty)/tt,-.5f,1.5f);}
        float tl=sqrtf(tx*tx+ty*ty)+1e-6f;tx/=tl;ty/=tl;s=S[j]+f*sl;y=-(px-qx)*ty+(py-qy)*tx;}
      if(s<-cap*.5f||s>L)continue;
      float yn=y/w;                                                    // -1..1 across, before the edge
      // the brush wobbles a little, all bristles together
      float wob=w*(.050f*gn(s/(w*3.1f),yn*.7f,sd+1)+.018f*gn(s/(w*.9f),yn*1.3f,sd+2))*P->wave,yy=y+wob;
      float side=y>0?1:-1;uint32_t es=sd+(y>0?31:47);
      // outline: a round, lumpy landing; pushed-out paint along the edges; it narrows as clumps of bristles lift off
      float e=1+.050f*gn(s/(w*1.3f),.5f,es)+.032f*gn(s/(w*.38f),1.5f,es)+.014f*gn(s/(w*.12f),2.5f,es)*ss(.55f,.05f,s/L);
      e*=Q[i];float xr=MAX(0,1-(s+cap*.05f)/cap);                       // a rounded, uneven landing, with no seam at its middle
      if(xr>0){float an=atan2f(yn/e,xr+1e-4f);xr*=1+.10f*gn(an*1.9f,3.3f,sd+60)+.05f*gn(an*5.3f,1.3f,sd+61);}
      float rr=sqrtf(xr*xr+yn*yn/(e*e)),in=(1-rr)*w*mix(1,.72f,ss(0,1,xr));if(in<=0)continue;
      float u=s/L,p=P->pitch;
      // how far each clump and each bristle carries its paint
      float reach=1-.24f*ss(-.5f,.7f,br(yy,0,w*.34f,1e6f,sd+5))-.13f*ss(-.4f,.6f,br(yy,s,w*.10f,w*30,sd+6))-.09f*(br(yy,s,w*.030f,w*22,sd+7)+.4f)-.05f*fabsf(yn);
      float v=(reach-u)/(.16f+.30f*P->dry);                            // >1 loaded, 0 empty
      float st=.34f*br(yy,s,w*.050f,w*2.6f,sd+8)+.50f*br(yy,s,p*1.7f,w*1.7f,sd+9)+.50f*br(yy,s,p*.85f,w*.75f,sd+10)+.34f*gn(yy/(p*1.1f),s/(w*.16f),sd+11)+.22f*fbm(s/(w*.30f),yy/(w*.10f),sd+17,2);
      float k=v+st*(.75f*ss(1.5f,.0f,v)+P->skip*.30f)-.10f*P->skip;
      float a=ss(.02f,.20f,k);if(a<=.003f)continue;
      float wet=ss(.15f,1.15f,v);                                      // 1: thick and glossy, 0: a dry film
      // height: clumps, bristle grooves with sharp crests, chatter of the brush, the pile at the start, the pushed-up edge
      float g1=br(yy,s,w*.17f,w*2.4f,sd+12),g2=br(yy,s,w*.062f,w*3.4f,sd+13),g3=br(yy,s,p*1.75f,w*4.2f,sd+14),g4=br(yy,s,p*.95f,w*2.2f,sd+15);
      float cr=1-fabsf(g3)*1.9f,c2=1-fabsf(g2)*1.8f;
      float am=ss(-.55f,.45f,gn(yy/(w*.13f),s/(w*.8f),sd+50)),a2=ss(-.5f,.5f,gn(yy/(w*.09f)+3,s/(w*1.3f),sd+51));
      float gr=.58f*g1+.46f*c2*(.45f+.75f*a2)+.27f*cr*(.20f+.95f*am)+.13f*g4*am+.20f*fbm(s/(w*.20f),yy/(w*.075f),sd+52,3);
      float land=ss(1.0f,.05f,s/(w*1.15f)+.22f*gn(yn*2.1f,s/w,sd+19))*P->lump;                    // the landing zone
      float wx=fbm(s/(w*.95f),y/(w*.80f),sd+20,2),wyy=fbm(s/(w*.95f)+7,y/(w*.80f)-4,sd+21,2);
      float rn=in/w,f0=gn(rn*3.1f+wx*1.7f,yn*1.25f+wyy*1.5f+s/w*.5f,sd+22),f1=gn(rn*1.7f-wyy*1.4f,yn*1.9f+wx,sd+25);      // paint pushed back into folds, round the landing
      float fold=(1-sqrtf(f0*f0+.004f)*2.2f)*.62f+(1-sqrtf(f1*f1+.006f)*2.0f)*.45f;
      float T=w*.105f*P->thick*mix(.16f,1,wet);
      float h=T*(.62f+.60f*gr*(1-.72f*land))+w*.26f*P->thick*land*(.34f+.50f*fold+.34f*wx);
      h+=T*.16f*gn(s/(w*.42f)+.9f*gn(yy/(w*.5f),s/w,sd+23),yy/(w*.11f),sd+24)*ss(.1f,.8f,wet);   // paint is never even along a bristle
      float ew=w*(.055f+.028f*gn(s/(w*.8f),4,es)),ed=(in-ew*1.15f)/ew;   // a bead of paint along each side
      h+=w*.085f*P->thick*wet*(.45f+.75f*ss(-.5f,.7f,gn(s/(w*.65f),6,es)))*expf(-ed*ed);
      float rl=cl(in/(w*(.030f+.055f*wet)),0,1);h=MAX(h,.02f*w*.2f)*sqrtf(1-(1-rl)*(1-rl));   // it rolls down to the glass
      h*=ss(0,.42f,k)*.75f+.25f*a;
      a*=ss(0,1.0f,in/MAX(1.f,w*.010f));
      // color: pigments only half mixed on the brush, drawn out along it; swirls where it landed
      float mk=.75f*fbm(s/(w*2.4f)+wx*.5f*land,yy/(w*.34f)+wyy*1.6f*land,sd+30,3)+.36f*br(yy,s,w*.070f,w*5.5f,sd+31)+.26f*br(yy,s,p*1.9f,w*5,sd+32)+.13f*br(yy,s,p*.8f,w*3,sd+33);
      float cp=P->c0+P->c1*u+P->c2*yn+P->marb*mk,c[3];ramp(pg,np,cp,c);
      float ac=ss(.40f,.62f,.62f*br(yy,s,w*.050f,w*4,sd+34)+.45f*br(yy,s,w*.016f,w*3,sd+35)+.5f*gn(s/(w*2.2f),yn*1.4f,sd+36)+P->accent-.30f);
      for(int z=0;z<3;z++)c[z]=mix(c[z],acc[z],ac*.85f);
      // it drags the wet paint below along with it, in streaks
      if(P->drag>0){
        float back=w*(.3f+.9f*h1((int)floorf(yy/p),0,sd+40));int bx2=(int)(px-tx*back),by2=(int)(py-ty*back);
        if(bx2>=0&&by2>=0&&bx2<W&&by2<H){float*u4=Cu+4*((size_t)by2*W+bx2);float d=u4[3]*P->drag*ss(-.05f,.55f,.7f*br(yy,s,w*.05f,w*2.2f,sd+41)+.6f*br(yy,s,p*1.6f,w*2,sd+42));for(int z=0;z<3;z++)c[z]=mix(c[z],u4[z],d*.8f);}
      }
      float thin=mix(1-P->film*.42f,1,ss(.0f,.55f,k*.6f+wet*.6f));a*=thin; // a starved bristle leaves a film that light passes
      size_t o=(size_t)py*W+px;float A0=cv->A[o];
      for(int z=0;z<3;z++)cv->C[o*3+z]=mix(A0>0?cv->C[o*3+z]:c[z],c[z],a);
      cv->Z[o]=mix(cv->Z[o],h+cv->Z[o]*mix(.50f,.03f,wet),a);
      cv->G[o]=mix(cv->G[o],mix(.35f,1,wet),a);
      cv->A[o]=1-(1-A0)*(1-a);
    }
  }
  free(Cu);
}
// a flung drop: a dome, drawn out in its flight, with a thin tail
void drop(Cv*cv,float cx,float cy,float r,float ex,float ang,const float*col,float hh,uint32_t sd){
  float ca=cosf(ang),sa=sinf(ang),R=r*(ex+1.6f);int W=cv->W,H=cv->H;
  for(int y=MAX(0,(int)(cy-R));y<=MIN(H-1,(int)(cy+R));y++)for(int x=MAX(0,(int)(cx-R));x<=MIN(W-1,(int)(cx+R));x++){
    float dx=x-cx,dy=y-cy,u=(dx*ca+dy*sa)/r,v=(-dx*sa+dy*ca)/r;
    float t=u<0?-u/ex:u;float ww=(u<0&&ex>1.25f)?powf(MAX(0,1-t),.85f)*(1-.25f*ss(0,.5f,t)):sqrtf(MAX(0,1-t*t));
    ww*=1+.10f*gn(u*1.3f,v>0?2:5,sd);if(ww<=.02f)continue;float q=fabsf(v)/ww;if(q>=1)continue;
    float d=sqrtf(1-q*q)*sqrtf(MAX(0,ww)),in=(1-q)*ww*r,a=ss(0,1.3f,in);
    float h=hh*r*d*(1+.10f*gn(u*1.7f,v*1.7f,sd+3));size_t o=(size_t)y*W+x;float A0=cv->A[o],f=1+.14f*gn(u*.9f,v*2.2f,sd+5);
    for(int z=0;z<3;z++)cv->C[o*3+z]=mix(A0>0?cv->C[o*3+z]:col[z]*f,cl(col[z]*f,0,1),a);
    cv->Z[o]=mix(cv->Z[o],h+cv->Z[o]*.5f,a);cv->G[o]=mix(cv->G[o],1,a);cv->A[o]=1-(1-A0)*(1-a);
  }
}
// how much of the key light reaches each point over the relief (soft: 5 rays)
void shadow(const float*Z,int W,int H,float lx,float ly,float lz,float reach,float*out){
  float ll=sqrtf(lx*lx+ly*ly),dx=lx/ll,dy=ly/ll,sl=lz/ll;int N=22;
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){float z=Z[(size_t)y*W+x],m=0;
    for(int i=1;i<=N;i++){float t=reach*i*i/(float)(N*N)+.8f;int X=(int)(x+dx*t+.5f),Y=(int)(y+dy*t+.5f);if(X<0||Y<0||X>=W||Y>=H)break;float o=(Z[(size_t)Y*W+X]-z-t*sl)/(t*.30f+1.2f);if(o>m)m=o;}
    out[(size_t)y*W+x]=1-ss(0,1,m);}
}
