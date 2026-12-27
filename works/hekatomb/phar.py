"""Pharaon Hekatomb I, the black draco-sphinx (2026-12-27): Semptriolix's panther body and wings, with a
nemes, a uraeus, a false beard and a broad collar, built as small 3D meshes that turn with the head."""
import os, sys; sys.path[:0]=[os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','semptriolix')]
from parts import *
import parts as PT
EM=np.array([.05,.37,.18]); EML=np.array([.15,.85,.38]); IVO=np.array([.80,.76,.62]); INK=np.array([.035,.04,.032]); GOLD=np.array([.72,.56,.20])
VIEW=np.array([0,-.70,.714]); LIGHT=np.array([-.55,-.25,.80]); LIGHT/=np.linalg.norm(LIGHT)
class Mesh:
    """quads in body axes (right, up, forward; feet), painted by depth on a supersampled canvas"""
    S=4
    def __init__(s,d,rot=0.): s.R,s.U,s.F=P3.facing_axes(d); s.q=[]; s.c,s.sn=math.cos(rot),math.sin(rot)
    def grid(s,P,col,origin,off=(0,0,0),dark=.45,bias=0.,outer=False):
        """P[i][j] points, col(i,j) colour"""
        A=np.array(P,float)+np.array(off,float); W=A[...,0:1]*s.R+A[...,1:2]*s.U+A[...,2:3]*s.F; n,m=W.shape[:2]
        for i in range(n-1):
            for j in range(m-1):
                q=W[[i,i+1,i+1,i],[j,j,j+1,j+1]]
                if np.isnan(q).any(): continue
                c=col(i,j)
                if c is None: continue
                nn=np.cross(q[2]-q[0],q[3]-q[1]); L=np.linalg.norm(nn)
                if L<1e-9: continue
                nn/=L; ce=q.mean(0); out=ce-W.reshape(-1,3)[~np.isnan(W.reshape(-1,3)).any(1)].mean(0)*np.array([1,1,.6])
                if nn@out<0: nn=-nn
                inside=nn@VIEW<0; sh=.62+.62*max(0,nn@LIGHT)
                if inside and outer: continue
                if inside: sh=.30*dark/.45
                x=q[:,0]*P3.PXF; y=-(q[:,2]*.92+q[:,1]*.70)*P3.PXF; x,y=x*s.c-y*s.sn,x*s.sn+y*s.c
                s.q.append((ce@VIEW+bias,np.stack([x+origin[0],y+origin[1]],1),np.clip(np.array(c)*sh,0,1)))
    def paint(s,lo,hi):
        S=s.S; I=np.zeros((CH*S,CW*S,3),np.float32); M=np.zeros((CH*S,CW*S),np.uint8)
        for z,p,c in sorted(s.q,key=lambda e:e[0]):
            if lo<=z<hi:
                k=np.round(p*S*8).astype(np.int32); cv2.fillConvexPoly(I,k,tuple(map(float,c)),cv2.LINE_8,3); cv2.fillConvexPoly(M,k,255,cv2.LINE_8,3); cv2.polylines(M,[k],True,255,1,cv2.LINE_8,3); cv2.polylines(I,[k],True,tuple(map(float,c)),1,cv2.LINE_8,3)
        a=cv2.resize(M.astype(np.float32)/255,(CW,CH),interpolation=cv2.INTER_AREA); c=cv2.resize(I,(CW,CH),interpolation=cv2.INTER_AREA)/np.maximum(a,1e-3)[...,None]
        ring=np.clip(cv2.dilate(a,np.ones((3,3),np.uint8))-a,0,1)*.8; al=a+ring*(1-a); rgb=(c*a[...,None]+np.array([.01,.02,.01])*(ring*(1-a))[...,None])/np.maximum(al,1e-3)[...,None]
        return np.dstack([rgb,al]).astype(np.float32)
def nemes(M,o,st,metal,k=1.0):
    """the striped royal headcloth: a band on the brow, a dome, wings behind the ears, two lappets on the chest, gathered at the back"""
    nf,nh=48,30; P=[]
    for i in range(nh+1):
        t=i/nh; row=[]                                       # t: 0 the crown .. 1 the lappets' ends
        for j in range(nf+1):
            ph=(j/nf*2-1)*math.pi; a=abs(ph)                  # 0: the face
            fr=math.cos(ph)
            if t<.36: u=t/.36; h=.70*math.cos(u*math.pi/2)+.02; r=1.03*math.sin(u*math.pi/2)**.72; bk=0.
            else: u=(t-.36)/.64; h=.02-1.72*u; r=1.03+.66*math.sin(min(1,u*1.5)*math.pi/2)*(1-.35*max(0,u-.6)/.4); bk=.62*u**.9
            wide=1.30-.42*(0 if t<.36 else min(1,max(0,u-.35)/.4))          # how far round the face is open
            op=(h<.50) and a<wide
            hem=(t>.36) and u>.72 and 1.95<a<2.55                          # the cloth is cut between the lappets and the queue
            row.append((np.nan,)*3 if op or hem else (math.sin(ph)*r,h+.10*(1-fr)*(t<.36),fr*r*(1.0 if fr>0 else 1.05)-bk*(.55+.45*max(0,-fr))))
        P.append(row)
    def col(i,j):
        t=i/nh
        if 0.215<t<.29 and abs((j/nf*2-1)*math.pi)<1.75: return metal                  # the brow band
        return st[0] if int(i*.5+ .001)%2 else st[1]
    M.grid((np.array(P)*k),col,o,off=(0,.12,-.42))
def head_gear(M,o,metal,chin):
    # uraeus: a rearing cobra on the brow
    P=[[( .13*math.cos(a)*w,.50+.62*t, .62+.30*math.sin(t*2.6)+.10*math.sin(a)) for a in np.linspace(0,2*math.pi,7)] for t,w in((0,.8),(.35,.9),(.6,1.9),(.8,1.8),(1,.7))]
    M.grid(P,lambda i,j:metal if i!=2 else EML,o,bias=.6)
    # the false beard, held by the chin
    P=[[((.17-.05*t+(.05 if t>.85 else 0))*math.cos(a),-1.02-1.05*t,1.12+.18*t+(.17-.05*t)*math.sin(a)) for a in np.linspace(0,2*math.pi,7)] for t in np.linspace(0,1,8)]
    M.grid(P,lambda i,j:metal if i%2 else INK*1.6,chin,bias=.5)
def collar(M,o,metal,pitch=.35):
    """the broad collar, round the base of the neck, spreading over the shoulders and the chest"""
    N=np.array([0,math.sin(pitch),math.cos(pitch)]); V=np.array([0,math.cos(pitch),-math.sin(pitch)]); X=np.array([1.,0,0]); P=[]
    for i in range(9):
        t=i/8; row=[]
        for p in np.linspace(-math.pi,math.pi,41):
            low=max(0,-math.cos(p)); r=1.05+(.50+.36*low)*t; row.append(X*math.sin(p)*r*.92+V*math.cos(p)*r-N*(.95-.45*low)*t)
        P.append(row)
    C=[metal,INK*1.4,EM,EM,INK*1.4,IVO,EM,metal]
    M.grid(P,lambda i,j:(INK*1.4 if (i==5 and j%3==0) else C[i]),o,outer=True)
def tuft(L,tip,dr,col,ring):
    dr=dr/(np.linalg.norm(dr)+1e-9); n=np.array([-dr[1],dr[0]])
    for j in range(-3,4):
        v=dr+n*j*.17; line(L,70+j*.001,tip-dr*5,tip+v*(9-abs(j)*1.1),2.0,INK); line(L,70.1+j*.001,tip-dr*3,tip+v*(8-abs(j)*1.1),1.1,col*(1.2-.12*abs(j)))
    line(L,70.2,tip-dr*6.0-n*1.8,tip-dr*6.0+n*1.8,1.5,ring)
def horns2(L,d,hb,k=.92):
    R,U,F=P3.facing_axes(d)
    for side in(-1,1):
        P=[np.array(p,float)*k for p in((.55*side,.10,.10),(1.45*side,.45,-.75),(2.05*side,1.10,-.10),(1.55*side,1.15,1.0))]; q=[]
        for i in range(12):
            t=i/11; p=sum(math.comb(3,j)*(1-t)**(3-j)*t**j*P[j] for j in range(4)); x,y,dp=P3.proj(R*p[0]+U*p[1]+F*p[2]); q.append((np.array([hb[0]+x,hb[1]+y]),dp,2.7*(1-t)**.8+.7))
        for i in range(11):
            (a,da,w),(b,_,_)=q[i],q[i+1]; line(L,60+da,a,b,w+.8,(.05,.05,.04)); line(L,60.001+da,a+(0,-.3),b+(0,-.3),w*.66,(.80,.77,.64) if i%2 else (.60,.57,.46))
def frame(act,d,k,ver='A',cast=0.):
    n,s=ACT[act]; N=count(act,d); u=k/max(1,N); I,Lm=nat(n,s*9+d,k); hd,mz,wt,rp=[np.array(p) for p in track(act,d)[k]]
    C,S=skin(I,Lm,I>1,wt,d,I==1); f=lambda p:np.array([FX+(p[0]-NX)*SC,FY+(p[1]-NY)*SC]); hd,mz,wt,rp=map(f,(hd,mz,wt,rp))
    s0=np.array(PTS[d],float); v0=s0[1]-s0[0]; v1=mz-hd; rot=math.atan2(v1[1],v1[0])-math.atan2(v0[1],v0[0]); rot=(rot+math.pi)%(2*math.pi)-math.pi; rot=float(np.clip(rot,-.7,.7)) if np.linalg.norm(v0)>6 and act not in('die','dead') else (rot if act in('die','dead') and 2<=d<=6 else 0.)
    if act not in('a2','die','dead') and (act,d) not in MARK:                          # the muzzle follows the head: its own track is less sure
        rot=float(np.clip(rot*.5,-.3,.3)); c_,s_=math.cos(rot),math.sin(rot); mz=hd+np.array([v0[0]*c_-v0[1]*s_,v0[0]*s_+v0[1]*c_])*SC
    at=math.sin(math.pi*u); s2=math.sin(2*math.pi*u); q=0.
    if act=='die': q=min(1,1.1*u); q=q*q*(3-2*q)
    if act=='dead': q=1.
    o,fl={'walk':(.92,.28+.14*s2),'stand':(.92+.02*s2,.27+.05*s2),'idle':(.92+.02*s2,.27+.05*s2),'hit':(.92+.05*at,.28+.25*at),'a1':(.92+.08*at,.28+.25*at),'a2':(.92+.08*at,.30+.40*at),'a3':(.95,.28+.2*at),'die':(.92-.42*q,.28-.52*q),'dead':(.5,-.24)}[act]
    o,fl=o+(1-o)*cast,fl+.38*cast
    near=1 if P3.facing_axes(d)[0][1]<0 else -1; fls={near:fl,-near:fl}
    if d in(5,6,7): fls[near]=fl-({5:.72,6:.74,7:.42}[d]+(.35*at if act in('a1','a2','a3') else 0)+.3*cast)*(1-q)
    if d==8: fls={1:fl-.12,-1:fl-.12}
    rear=d<=1 and act=='a2' and wt[1]>hd[1]-9
    L=P3.Layers(CW,CH); lit=P3.MEM_LIT.copy(); P3.MEM_LIT=lit+(np.array([.10,.75,.28])-lit)*.55*cast; seg=wings(L,d,wt+np.array([0,1.0]),rp,o,fls,1.62); P3.MEM_LIT=lit
    if rear: L.items=[(z-60,k_,v_) for z,k_,v_ in L.items]; seg=[]
    metal,st={'A':(IVO,(EM*1.15,INK*1.4)),'B':(GOLD,(GOLD*.95,EM*.45)),'C':(IVO,(IVO*.95,EM*.75))}[ver]
    b=(I>1).astype(np.uint8); o_=cv2.dilate(cv2.morphologyEx(b,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9))),np.ones((3,3),np.uint8))&b
    r0=np.array(track(act,d)[k][3],float); bt=None
    if act=='walk' and k in FLY and d!=8:                       # in the air: where it must point
        if (d,k) not in {(0,6),(0,7),(0,8),(1,6),(1,7),(1,8)}:
            bk,zz=FLY[k]; a_=math.radians(d*22.5); t0=np.array(TIP[d,k]) if (d,k) in TIP else np.array([bk*math.sin(a_),-bk*math.cos(a_)*.70-zz*.92])
            if np.hypot(*t0)>14:
                ys,xs=np.nonzero(b); e=r0+t0; D=np.hypot(xs-e[0],ys-e[1])-.35*((xs-r0[0])*t0[0]+(ys-r0[1])*t0[1])/np.hypot(*t0); j=D.argmin(); p=np.array([xs[j],ys[j]],float); bt=(0,p if np.hypot(*(p-e))<9 else e,r0)
    else:
        nn_,lab,st_,_=cv2.connectedComponentsWithStats(b-o_,connectivity=8)
        for i in range(1,nn_):
            m=(lab==i); ys,xs=np.nonzero(m); D=np.hypot(xs-r0[0],ys-r0[1])
            if D.min()>=17 or len(xs)<=14: continue
            cur=np.zeros(b.shape,np.uint8); j=D.argmin(); cur[ys[j],xs[j]]=1; path=[(xs[j],ys[j])]; mm=m.astype(np.uint8)      # walk along it to its end
            while True:
                nx=cv2.dilate(cur,np.ones((3,3),np.uint8))&mm; new=nx&~cur
                if not new.any(): break
                yy_,xx_=np.nonzero(new); path.append((xx_.mean(),yy_.mean())); cur=nx
            back=((xs-r0[0])*-sv(d)[0]+(ys-r0[1])*-sv(d)[1]).mean()
            if len(path)>12 and (back>0 or act in('die','dead') or d==0) and (bt is None or len(path)>bt[0]): bt=(len(path),np.array(path[-1],float),np.array(path[-7],float))
    TL=P3.Layers(CW,CH)
    if bt: t1,t2=f(bt[1]),f(bt[2]); tuft(TL,t1,t1-t2,EM*1.25,GOLD if ver=='B' else IVO)
    if d>=5: horns2(L,d,hd+np.array([0,-3.5]))
    H=P3.Layers(CW,CH); 
    if d<5: horns2(H,d,hd+np.array([0,-3.5]))
    m=np.zeros((CH,CW),np.uint8)
    for a,b in seg: cv2.line(m,T(int(round(v)) for v in a),T(int(round(v)) for v in b),255,7)
    B=C.copy(); B[...,:3]*=1-.35*cv2.GaussianBlur(m,(0,0),3).astype(np.float32)[...,None]/255
    nk=hd+(wt-hd)*.62+np.array([0,8.0]); MC=Mesh(d,rot*.5); collar(MC,nk,metal)
    HO=hd+(mz-hd)*.12+np.array([0,1.5]); MH=Mesh(d,rot); nemes(MH,HO,st,metal); 
    v0s,mzs=(s0[1]-s0[0])*SC,None; off=v0s*.12+np.array([0,1.5])-v0s; c_,s_=math.cos(rot),math.sin(rot)          # from the muzzle, as standing, turned with the head
    head_gear(MH,HO,metal,mz+np.array([off[0]*c_-off[1]*s_,off[0]*s_+off[1]*c_]))
    img=over(over(L.render('back'),B),TL.render('front'))
    if d>=5: img=over(img,MC.paint(-9e9,9e9)); img=over(img,MH.paint(-9e9,9e9)); img=over(img,L.render('front'))
    else:
        img=over(img,MC.paint(-9e9,9e9)); img=over(img,L.render('front')); img=over(img,MH.paint(-9e9,-.05))
        fc=np.zeros((CH,CW),np.uint8); c=hd+(mz-hd)*.62+np.array([0,.5]); dv=mz-hd; an=math.degrees(math.atan2(dv[1],dv[0])); cv2.ellipse(fc,T(int(round(v)) for v in c),(int(5+np.linalg.norm(dv)*.60),8),an,0,360,255,-1)
        F_=C.copy(); F_[...,3]*=(fc>0); F_[...,:3]=np.clip(F_[...,:3]*1.35+.01,0,1); img=over(img,F_)
        R=P3.facing_axes(d)[0]; lat=np.array(P3.proj(R)[:2]); e=hd+(mz-hd)*.46+np.array([0,.3])
        for sd in((-1,1) if d<=2 else (near,)):
            x,y=e+lat*sd*.34; x,y=int(round(x)),int(round(y)); g=(.62,1,.15,1) if cast<.3 else (.55,1,.55,1); img[y,x]=g; img[y,x+(1 if sd>0 else -1)]=(.35,.85,.12,1); 
            if cast>.5: img[y-1,x]=(.25,.9,.35,1); img[y,x-(1 if sd>0 else -1)]=(.25,.9,.35,1)
        img=over(img,MH.paint(-.05,9e9)); img=over(img,H.render('front'))
    return img,S&(img[...,3]<.5)
