/* Nysi V5's renderer: a small ray marcher (smoothly joined round cones) and
   triangles (the wings' membranes), in the game's oblique view: screen
   x = x P, y = -(.92 z + .70 y) P. gcc -O3 -march=native -ffast-math -shared -fPIC render.c -o render.so -lm */
#include <math.h>
#include <stdlib.h>
#include <string.h>
#define NP 18
typedef struct {float x,y,z;} V;
static inline V v3(float x,float y,float z){V r={x,y,z};return r;}
static inline V add(V a,V b){return v3(a.x+b.x,a.y+b.y,a.z+b.z);}
static inline V sub(V a,V b){return v3(a.x-b.x,a.y-b.y,a.z-b.z);}
static inline V mul(V a,float s){return v3(a.x*s,a.y*s,a.z*s);}
static inline float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static inline V cross(V a,V b){return v3(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}
static inline V nrm(V a){return mul(a,1.f/sqrtf(dot(a,a)+1e-20f));}
static inline float cl(float x,float a,float b){return x<a?a:x>b?b:x;}
static inline float ss(float a,float b,float x){x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);}
static float hash(int i,int j){unsigned h=(unsigned)i*374761393u+(unsigned)j*668265263u;h=(h^(h>>13))*1274126177u;return ((h^(h>>16))&65535)/65535.f;}
static float noise(float x,float y){int i=(int)floorf(x),j=(int)floorf(y);float u=x-i,v=y-j;u=u*u*(3-2*u);v=v*v*(3-2*v);
 return (hash(i,j)*(1-u)+hash(i+1,j)*u)*(1-v)+(hash(i,j+1)*(1-u)+hash(i+1,j+1)*u)*v;}
/* prim: 0 group 1 mat 2-4 a 5-7 b 8 ra 9 rb 10-12 n 13 s 14 k 15 h0 (length before a) 16 total length 17 bias */
static inline float prim(const float*q,V p){
  V a=v3(q[2],q[3],q[4]),n=v3(q[10],q[11],q[12]);float s=q[13];V pa=sub(p,a),ba=v3(q[5]-q[2],q[6]-q[3],q[7]-q[4]);
  if(s<1){pa=add(pa,mul(n,dot(pa,n)*(1/s-1)));}
  float r1=q[8],r2=q[9],l2=dot(ba,ba);
  float d;
  if(l2<1e-8f) d=sqrtf(dot(pa,pa))-r1; else {
   float rr=r1-r2,a2=l2-rr*rr;
   if(a2<=0){float da=sqrtf(dot(pa,pa))-r1;V pb=sub(pa,ba);float db=sqrtf(dot(pb,pb))-r2;d=da<db?da:db;}
   else{float il2=1/l2,y=dot(pa,ba),z=y-l2;V w=sub(mul(pa,l2),mul(ba,y));float x2=dot(w,w),y2=y*y*l2,z2=z*z*l2;
    float k=(rr>0?1:rr<0?-1:0)*rr*rr*x2;
    if((z>0?1:-1)*a2*z2>k) d=sqrtf(x2+z2)*il2-r2;
    else if((y>0?1:-1)*a2*y2<k) d=sqrtf(x2+y2)*il2-r1;
    else d=(sqrtf(x2*a2*il2)+y*rr)*il2-r1;}}
  return s<1?d*s:d;}
static float map(const float*P,const int*L,int n,V p,int*best){
  float D=1e9,g=1e9,bd=1e9;int cg=-1,bi=-1;float gb=1e9;int gi=-1;
  for(int i=0;i<=n;i++){
    const float*q=i<n?P+NP*L[i]:0;int gr=q?(int)q[0]:-2;
    if(gr!=cg){ if(cg>=0&&g<D){D=g;bi=gi;} g=1e9;gb=1e9;cg=gr; if(!q)break;}
    float d=prim(q,p),k=q[14];
    if(d<gb){gb=d;gi=L[i];}
    if(g>1e8||k<=0) g=d<g?d:g; else {float h=cl(.5f+.5f*(g-d)/k,0,1); g=g*(1-h)+d*h-k*h*(1-h);}
  }
  if(best)*best=bi; (void)bd; return D;}
static void shade(const float*q,V p,V n,V v,float ao,float t,float*out){
  int m=(int)q[1];V a=v3(q[2],q[3],q[4]),b=v3(q[5],q[6],q[7]),ba=sub(b,a);float L=sqrtf(dot(ba,ba))+1e-6f;V ax=mul(ba,1/L);
  V pa=sub(p,a);float h=dot(pa,ax);V nf=v3(q[10],q[11],q[12]);V rd=sub(pa,mul(ax,h));V sd=cross(ax,nf);float an=atan2f(dot(rd,sd),dot(rd,nf));
  float H=h+q[15],r=sqrtf(dot(rd,rd)),U=H/(q[16]+1e-6f);
  float c[3]={.5,.5,.5},sp=.15,gl=14,em=0,rimk=1;
  #define C(x,y,z) c[0]=x,c[1]=y,c[2]=z
  if(m==0){C(.66f,.475f,.36f);sp=.06f;rimk=.5f; }
  else if(m==14){float z=noise(an*3.2f+7,H*9)*.6f+noise(an*7+3,H*21)*.4f;float w=fmaxf(1-ss(.16f,.42f,U+.34f*(z-.5f)),ss(.66f,.92f,U+.30f*(z-.5f)));
     float row=H/.105f,rn=floorf(row),cu=an*1.75f+(((int)rn)&1?.5f:0),fu=cu-floorf(cu)-.5f,fr=row-rn;float ed=ss(.62f,.9f,fr+1.6f*fu*fu);
     w=ss(.35f,.65f,w);C(.66f*(1-w)+.075f*w*(1.3f-ed),.475f*(1-w)+.130f*w*(1.3f-ed),.36f*(1-w)+.066f*w*(1.3f-ed));sp=.10f+.4f*w;gl=18;rimk=.5f+.5f*w;}
  else if(m==1){C(.060f,.062f,.072f);float s=.5f+.5f*sinf(an*9+H*4);for(int i=0;i<3;i++)c[i]*=.65f+.9f*s;sp=.42f;gl=16;}
  else if(m==2){C(.115f,.122f,.108f);float s=noise(H*9+3,an*2.5f);for(int i=0;i<3;i++)c[i]*=.75f+.5f*s;sp=.30f;gl=18;}
  else if(m==3){C(.090f,.105f,.080f);float s=.5f+.5f*sinf(an*5+H*7+3*noise(H*4,an));for(int i=0;i<3;i++)c[i]*=.70f+.55f*s;sp=.08f;
     }
  else if(m==4){C(.080f,.080f,.066f);sp=.40f;gl=22;}
  else if(m==5||m==11){ /* scales: rows of overlapping plates */
     float cw=m==5?.17f:.24f, row=H/cw; float rn=floorf(row),cu=an*(m==5?.17f:.26f)/cw*1.15f+(((int)rn)&1?.5f:0);float fu=cu-floorf(cu)-.5f,fr=row-rn;
     float e=fr-(1-4*fu*fu*.8f)*.55f-.40f; float edge=ss(-.22f,.0f,e)*(1-ss(0,.10f,e))+ss(.40f,.5f,fabsf(fu))*.6f; float lit=(1-fr)*.6f+.5f;
     C(.070f,.125f,.062f); c[0]*=lit;c[1]*=lit;c[2]*=lit; for(int i=0;i<3;i++)c[i]*=1-.75f*cl(edge,0,1);
     if(m==11){float under=ss(1.9f,2.7f,fabsf(an));c[0]+=.10f*under;c[1]+=.12f*under;c[2]+=.05f*under;}
     sp=.55f;gl=20;}
  else if(m==6){ /* horn and bone: rings */
     C(.66f,.60f,.45f); if(q[16]>.8f){float s=.5f+.5f*cosf(H*6.2832f/.135f);float dk=.42f+.58f*ss(.10f,.55f,s);for(int i=0;i<3;i++)c[i]*=dk;c[2]*=.95f;float tip=ss(.0f,.25f,U);for(int i=0;i<3;i++)c[i]*=.70f+.30f*tip;}
     sp=.35f;gl=24;rimk=.4f;}
  else if(m==7){C(.075f,.088f,.062f);sp=.50f;gl=16;}
  else if(m==8){C(.42f,.84f,.24f);em=1;}
  else if(m==9){C(.13f,.135f,.115f);sp=.9f;gl=26;}
  else if(m==10){C(.66f,.60f,.46f);sp=.18f;rimk=.4f;}
  else if(m==12){C(.36f,.47f,.22f);sp=.5f;}
  else if(m==13){C(.20f,.34f,.13f);sp=.25f;}
  if(em>0){out[0]=c[0];out[1]=c[1];out[2]=c[2];return;}
  V l1=nrm(v3(-.52f,-.62f,.72f)),l2=nrm(v3(.70f,.50f,.55f));
  float d1=cl(dot(n,l1)*.85f+.15f,0,1),d2=cl(dot(n,l2),0,1),up=.5f+.5f*n.z;
  V hv=nrm(add(l1,v));float s1=powf(cl(dot(n,hv),0,1),gl)*sp;float fr=powf(1-cl(dot(n,v),0,1),2.5f);
  float A=.34f*ao;
  float r1=1.22f*d1*(.45f+.55f*ao);
  float rim=(fr*(.30f+.7f*d2)*.20f+d2*.07f)*rimk*(.4f+.6f*ao);
  out[0]=c[0]*(A*(.7f+.4f*up)+r1*1.04f)+s1*.60f*ao+rim*.62f;
  out[1]=c[1]*(A*(.75f+.4f*up)+r1)+s1*.62f*ao+rim*1.0f;
  out[2]=c[2]*(A*(.8f+.35f*up)+r1*.93f)+s1*.52f*ao+rim*.60f;
}
/* P: prims (n x NP); T: triangles, 3 x (x y z nx ny nz s t e) ; out: W*H*4 at final size; ssn: samples a side */
void render(const float*P,int n,const float*T,int nt,int W,int H,float fx,float fy,float px,int S,float em,float*out){
  int w=W*S,h=H*S;float pp=px*S;float*zb=malloc(sizeof(float)*w*h),*col=calloc(w*h*4,sizeof(float));
  for(int i=0;i<w*h;i++)zb[i]=-1e9;
  V v=nrm(v3(0,-.92f,.70f));float iy=1/v.y;
  V l1=nrm(v3(-.52f,-.62f,.72f)),lb=nrm(v3(.2f,.75f,.6f));
  #define SX(p) (fx*S+(p).x*pp)
  #define SY(p) (fy*S-(.92f*(p).z+.70f*(p).y)*pp)
  for(int k=0;k<nt;k++){const float*q=T+27*k;V a=v3(q[0],q[1],q[2]),b=v3(q[9],q[10],q[11]),c=v3(q[18],q[19],q[20]);
    float x0=SX(a),y0=SY(a),x1=SX(b),y1=SY(b),x2=SX(c),y2=SY(c);float ar=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0);if(fabsf(ar)<1e-6f)continue;
    int i0=(int)floorf(fminf(x0,fminf(x1,x2))),i1=(int)ceilf(fmaxf(x0,fmaxf(x1,x2))),j0=(int)floorf(fminf(y0,fminf(y1,y2))),j1=(int)ceilf(fmaxf(y0,fmaxf(y1,y2)));
    if(i0<0)i0=0;if(j0<0)j0=0;if(i1>w-1)i1=w-1;if(j1>h-1)j1=h-1;
    for(int j=j0;j<=j1;j++)for(int i=i0;i<=i1;i++){float X=i+.5f,Y=j+.5f;
      float wb=((X-x0)*(y2-y0)-(x2-x0)*(Y-y0))/ar,wc=((x1-x0)*(Y-y0)-(X-x0)*(y1-y0))/ar,wa=1-wb-wc;if(wa<-1e-4f||wb<-1e-4f||wc<-1e-4f)continue;
      float yy=wa*a.y+wb*b.y+wc*c.y,t=yy*iy;if(t<=zb[j*w+i])continue;
      float f[9];for(int e=3;e<9;e++)f[e]=wa*q[e]+wb*q[9+e]+wc*q[18+e];
      float s=f[6],tt=f[7],e=f[8];int pan=(int)floorf(tt);float ft=tt-pan;   /* s: from the wrist 0 to the edge 1, ft: across */
      zb[j*w+i]=t;V nn=nrm(v3(f[3],f[4],f[5]));if(dot(nn,v)<0)nn=mul(nn,-1);
      float d1=cl(dot(nn,l1),0,1),th=cl(-dot(nn,lb),0,1)*0+cl(dot(mul(nn,-1),lb),0,1),fr=powf(1-cl(dot(nn,v),0,1),3);
      float ve=fabsf(ft-.5f)*s;float vein=1-ss(.010f,.030f,ve);           /* veins: one down the middle, branches */
      float br=fabsf(fmodf(s*6.5f-fabsf(ft-.5f)*3.2f+10,1.f)-.5f);vein=fmaxf(vein,(1-ss(.03f,.10f,br))*.55f);
      float w1=noise(s*7+pan*9,ft*5),w2=noise(s*19+pan*5,ft*13);
      float g=(.20f+.80f*d1+.42f*th)*(.78f+.30f*w1+.16f*w2);float dk=1-.72f*ss(.35f,1.f,s);
      float str=ss(.0f,.16f,fminf(ft,1-ft));                      /* dark beside the fingers */
      dk*=.50f+.50f*str;
      float c0[3]={.030f+.265f*g*dk,.038f+.320f*g*dk,.014f+.092f*g*dk};
      for(int z=0;z<3;z++)c0[z]*=1-.42f*vein;
      float hl=ss(.42f,.5f,fabsf(ft-.25f)*0+.0f);(void)hl;c0[0]+=fr*.05f;c0[1]+=fr*.09f;c0[2]+=fr*.04f;
      if(em>.005f){float R=.15f+.80f*em;float q_=1-ss(R*.45f,R,e+.10f*(w1-.5f));q_*=cl(em*2.5f,0,1);float ee=q_*(.80f+.30f*w1-.25f*(1-str)*.8f);float vv=vein*.45f*q_;
        c0[0]=c0[0]*(1-ee)+.045f*ee+.30f*vv+.10f*q_*q_*ss(.5f,0,e);c0[1]=c0[1]*(1-ee)+.74f*ee+.30f*vv+.12f*q_*ss(.5f,0,e);c0[2]=c0[2]*(1-ee)+.31f*ee+.32f*vv+.12f*q_*ss(.5f,0,e);}
      float*o=col+4*(j*w+i);o[0]=c0[0];o[1]=c0[1];o[2]=c0[2];o[3]=1;}
  }
  int TS=8;int*Lx=malloc(sizeof(int)*n);
  float*bb=malloc(sizeof(float)*6*n);
  for(int k=0;k<n;k++){const float*q=P+NP*k;V a=v3(q[2],q[3],q[4]),b=v3(q[5],q[6],q[7]);float r=fmaxf(q[8],q[9])+q[14]*.6f+.16f;float rx=r*pp,ry=r*1.16f*pp;
    bb[6*k]=fminf(SX(a),SX(b))-rx;bb[6*k+1]=fmaxf(SX(a),SX(b))+rx;bb[6*k+2]=fminf(SY(a),SY(b))-ry;bb[6*k+3]=fmaxf(SY(a),SY(b))+ry;
    float ta=a.y*iy,tb=b.y*iy;bb[6*k+4]=fminf(ta,tb)-2*r;bb[6*k+5]=fmaxf(ta,tb)+2*r;}
  for(int J=0;J<h;J+=TS)for(int I=0;I<w;I+=TS){int c=0;float t1=-1e9,t0=1e9;
    for(int k=0;k<n;k++)if(bb[6*k]<I+TS&&bb[6*k+1]>I&&bb[6*k+2]<J+TS&&bb[6*k+3]>J){Lx[c++]=k;if(bb[6*k+5]>t1)t1=bb[6*k+5];if(bb[6*k+4]<t0)t0=bb[6*k+4];}
    if(!c)continue;
    for(int j=J;j<J+TS&&j<h;j++)for(int i=I;i<I+TS&&i<w;i++){
      V o=v3((i+.5f-fx*S)/pp,0,(fy*S-j-.5f)/(pp*.92f));float t=t1,zl=zb[j*w+i];if(zl>t0)t0=t0;int hit=0,b=-1;
      for(int st=0;st<70;st++){V p=add(o,mul(v,t));float d=map(P,Lx,c,p,0);if(d<.004f){hit=1;break;}t-=d*.92f;if(t<t0||t<zl)break;}
      if(!hit)continue;V p=add(o,mul(v,t));map(P,Lx,c,p,&b);if(b<0)continue;
      float tb=t+P[NP*b+17];if(tb<=zl)continue;
      const float E=.012f;V n_=v3(0,0,0);static const float K[4][3]={{1,-1,-1},{-1,-1,1},{-1,1,-1},{1,1,1}};
      for(int z=0;z<4;z++){V k=v3(K[z][0],K[z][1],K[z][2]);n_=add(n_,mul(k,map(P,Lx,c,add(p,mul(k,E)),0)));}n_=nrm(n_);
      float oc=0,sc=1;for(int z=1;z<=4;z++){float hh=.05f*z*z*.5f+.01f;float d=map(P,Lx,c,add(p,mul(n_,hh)),0);oc+=(hh-d)*sc;sc*=.62f;}float ao=cl(1-2.6f*oc,0.08f,1);
      float*O=col+4*(j*w+i);shade(P+NP*b,p,n_,v,ao,t,O);O[3]=1;zb[j*w+i]=t;}
  }
  /* lines where the depth jumps, then the reduction */
  for(int j=0;j<H;j++)for(int i=0;i<W;i++){float a[4]={0,0,0,0};
    for(int y=0;y<S;y++)for(int x=0;x<S;x++){int q=(j*S+y)*w+i*S+x;float*c=col+4*q;if(c[3]<=0)continue;float dk=1;int r=S*3/4;
      int nb[4]={i*S+x>=r?q-r:q,i*S+x<w-r?q+r:q,j*S+y>=r?q-r*w:q,j*S+y<h-r?q+r*w:q};
      for(int z=0;z<4;z++)if(zb[nb[z]]>zb[q]+.42f&&col[4*nb[z]+3]>0)dk=.45f;
      for(int z=0;z<3;z++)a[z]+=cl(c[z],0,1)*dk;a[3]+=1;}
    float*o=out+4*(j*W+i);if(a[3]>0){for(int z=0;z<3;z++)o[z]=a[z]/a[3];o[3]=a[3]/(S*S);}else o[0]=o[1]=o[2]=o[3]=0;}
  free(zb);free(col);free(Lx);free(bb);}
