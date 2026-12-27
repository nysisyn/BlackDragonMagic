"""Aquazz'atrix, the black dracolisk (2026-12-27): the game's basilisk (MBAS,
in src/, not committed) x1.4, black with an olive sheen, with black dragon
horns and bat wings whose membrane runs along the spine (wings()).
ver: 'A' body only, 'B' + horns, 'C' + horns and wings (the one validated)."""
import sys, os, math, numpy as np, cv2
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[os.path.join(HERE,'..',x) for x in('mantidrake','animate_breath')]
import bamread, parts3d as P3
from PIL import Image
SC=1.4; CW,CH,FX,FY=380,320,190,215
P3.MEM_DARK=np.array([.02,.025,.008]); P3.MEM_LIT=np.array([.30,.38,.09]); 
_c={}
def load(n):
    if n not in _c: _c[n]=bamread.read(os.path.join(HERE,'src',n+'.bam'))
    return _c[n]
def lut(pal):
    p=pal[:,:3].astype(np.float32)/255; out=np.zeros((256,3),np.float32); eye=np.zeros(256,bool)
    for i in range(2,256):
        r,g,b=p[i]
        if g>.45 and g>1.35*r and g>1.3*b: eye[i]=True; out[i]=(min(1,r*.9+.1),min(1,g*1.1),b*.6); continue
        l=.3*r+.59*g+.11*b; t=min(1,l/.80)
        out[i]=np.array([.028,.031,.026])+t**1.75*np.array([.235,.262,.165])
        if t>.80: out[i]+= (t-.80)*np.array([.75,.75,.58])
    return np.minimum(out,1),eye
def raw(f,cyc,k):
    fr,pal,cy,_=load(f); a,gx,gy=fr[cy[cyc][k]]; L,eye=lut(pal); h,w=a.shape
    b=(a>1)[...,None].astype(np.float32); rgba=np.concatenate([L[a]*b,b],-1)
    W,H=round(w*SC),round(h*SC)
    B=cv2.resize(rgba,(W,H),interpolation=cv2.INTER_CUBIC); al=B[...,3:]; B[...,:3]=np.where(al>.05,B[...,:3]/np.maximum(al,.05),0)
    rgb=B[...,:3]; rgb=np.clip(rgb+.55*(rgb-cv2.GaussianBlur(rgb,(0,0),1.0)),0,1)
    sh=cv2.resize((a==1).astype(np.float32),(W,H))>.5
    C=np.zeros((CH,CW,4),np.float32); S=np.zeros((CH,CW),bool); ox,oy=round(FX-gx*SC),round(FY-gy*SC)
    C[oy:oy+H,ox:ox+W]=np.dstack([rgb,(al[...,0]>.5)]); S[oy:oy+H,ox:ox+W]=sh
    ys,xs=np.nonzero(eye[a]); e=None if len(xs)==0 else np.array([ox+(xs.mean()+.5)*SC,oy+(ys.mean()+.5)*SC])
    return C,S,e
def sv(d):
    a=math.radians(d*45); v=np.array([-math.sin(a),math.cos(a)*.75]); return v
# shoulder point on the canvas, by direction (set by eye on the standing frame)
SHO={}
def shoulder(d):
    if d not in SHO:
        C,S,e=raw('mbasg1',8+d,0); SHO[d]=(e-sv(d)*39+np.array([0,2 if d in(1,2) else 0]),e)
    return SHO[d]
SPINE={0:(0,-24),1:(23,-13),2:(31,3),3:(15,21),4:(0,25)}      # along the back, from the shoulders to the rump (px)
ROOT={0:(0,0),1:(0,2),2:(0,2),3:(5,1),4:(0,0)}
SKIN=(.075,.082,.062); SKIN_HI=(.19,.21,.14)
def wings(L,sh,d,o,flaps,wax,far_behind,fold=0):
    """bat wings on a horizontal body: the membrane's inner edge runs along the spine, a shoulder muscle covers the joint"""
    R,U,F=P3.facing_axes(d*2); px=P3.PXF; sp=np.array(SPINE[d],float); lines=[]
    light=np.array([-.55,.15,.82]); light/=np.linalg.norm(light); view=np.array([0,-.7,.7]); view/=np.linalg.norm(view)
    for side in(-1,1):
        near=wax[side][1]; ax=P3.facing_axes(wax[side][0]); fl=flaps[side]
        bones,panels,claws,joints=P3.wing_local(side,o,fl,fl-.06)
        root=bones[0][0]; elbow=bones[0][1]; wrist=bones[1][1]; tips=[b[1] for b in bones[2:]]
        lat=np.array(P3.proj(R*side*.30)[:2]); base=sh+np.array(ROOT[d],float)+lat
        W=lambda v:ax[0]*v[0]+ax[1]*v[1]+ax[2]*v[2]
        S=lambda v:base+np.array(P3.proj(W(v-root))[:2])
        rt,el,wr=S(root),S(elbow),S(wrist); tp=[S(t) for t in tips]; hip=base+sp
        dep=(30 if near else 20) if not(far_behind and not near) else -20
        q=[W(root),W(wrist),W(tips[1])]; n=np.cross(q[1]-q[0],q[2]-q[0]); n/=np.linalg.norm(n)+1e-9
        if n@view<0:n=-n
        dif=max(0,float(n@light)); hi=P3.MEM_DARK+(P3.MEM_LIT-P3.MEM_DARK)*(.42+.45*dif); lo=P3.MEM_DARK+(P3.MEM_LIT-P3.MEM_DARK)*(.05+.14*dif)
        body=np.array(SKIN)*.75
        def poly(pts,g0,c0,g1,c1,z): L.items.append((dep+z,'poly',(pts,.97,((tuple(g0),tuple(c0)),(tuple(g1),tuple(c1))))))
        T=tuple
        # inner membrane: from the body's own black at the spine to olive outwards
        midsp=(rt+hip)/2; far_pt=(wr+tp[-1])/2
        c=hip+(tp[-1]-hip)*.5; c=c+(wr-c)*.22
        poly(['scallop',T(wr),T(tp[-1]),T(c),T(hip)],midsp,body,far_pt,hi*1.0,0)
        poly([T(rt),T(wr),T(hip)],midsp,body,far_pt,hi*1.0,.001)
        poly([T(rt),T(el),T(wr)],rt,body,wr,hi*1.0,.002)
        for a,b in zip(tp[:-1],tp[1:]):
            m=(a+b)/2; c=m+(wr-m)*.30; poly(['scallop',T(wr),T(a),T(c),T(b)],wr,hi*1.15,(a+b)/2,lo*1.6,.003); L.items.append((dep+.004,'line',(T(wr),T(c),.45,T(np.minimum(1,hi*1.35)))))
        # folds running from the arm to the back
        for t in(.35,.68):
            e=rt+(hip-rt)*t; a=el+(wr-el)*t; L.items.append((dep+.004,'line',(T(a),T(e+(a-e)*.18),.5,T(hi*.62))))
        def bone(a,b,w0,w1,z,col=P3.BONE,h=P3.BONE_HI):
            n=6
            for k in range(n):
                p=a+(b-a)*k/n; q=a+(b-a)*(k+1)/n; w=w0+(w1-w0)*k/n
                L.items.append((dep+z,'line',(T(p),T(q),w,col))); L.items.append((dep+z+.0005,'line',((p[0]-.2,p[1]-w*.22),(q[0]-.2,q[1]-w*.22),w*.38,h)))
        for t in tp: bone(wr,t,1.2,.5,.010); L.items.append((dep+.0112,'line',(T(t),T(t+(t-wr)/(np.linalg.norm(t-wr)+1e-9)*1.8),.8,P3.SPIKE)))
        bone(el,wr,2.6,1.7,.012); th=wr+np.array([0,-3.5]); L.items.append((dep+.0125,'line',(T(wr),T(th),.9,P3.SPIKE)))
        # shoulder: scaled muscle, wide on the back, narrowing into the arm
        s0=rt+sp*.10-lat*.6; bone(s0,rt+(el-rt)*.55,8.0,4.6,.014,SKIN,SKIN_HI); bone(rt+(el-rt)*.5,el,4.4,2.8,.013,SKIN,SKIN_HI)
        s1=rt+sp*.42-lat*.6; bone(s1,rt+(el-rt)*.35,5.0,3.6,.0135,SKIN,(.13,.145,.10))
        if dep>0: lines.append((base,hip))
    return lines
def over(dst,src):
    sa=src[...,3:]; rgb=src[...,:3]*sa+dst[...,:3]*dst[...,3:]*(1-sa); al=sa+dst[...,3:]*(1-sa)
    return np.concatenate([np.where(al>1e-4,rgb/np.maximum(al,1e-4),0),al],-1)
def frame(f,base,d,k,n,ver,kind,u=None):
    C,S,e=raw(f,base+d,k); 
    if ver=='A': return C,S
    s0,e0=shoulder(d); u=k/max(1,n) if u is None else u; ee=e if e is not None else e0
    if kind=='die': ee = e if e is not None else e0
    sh=s0+.35*(ee-e0); at=math.sin(math.pi*u)
    q=min(1,1.15*u); q=q*q*(3-2*q)
    o,fl={'stand':(.92+.03*math.sin(6.283*u),.26+.05*math.sin(6.283*u)),'walk':(.92,.26+.15*math.sin(6.283*u)),
          'atk':(.92+.08*at,.26+.34*at),'hit':(.92+.05*at,.26+.22*at),'die':(.92-.42*q,.26-.50*q)}[kind]
    sh=sh+np.array([0,-9.0*(1-.6*q if kind=='die' else 1)])
    L=P3.Layers(CW,CH); d16=d*2; R,U,F=P3.facing_axes(d16); P3.WING_SCALE=1.70
    if ver=='C':
        near=-1 if d==3 else (1 if R[1]<0 else -1); dr=(.72+(.42*at if kind=='atk' else 0))*(1-q if kind=='die' else 1) if d==3 else 0
        if d in(0,4): wax={-1:(d16,True),1:(d16,True)}
        else: wax={near:({1:.84,2:1.68,3:7.4}[d],True),-near:({1:.44,2:.88,3:7.4}[d],False)}
        ln=wings(L,sh,d,o,{near:fl-dr,-near:fl},wax,kind=='die' and d==2 and q>.3)      # (the far wing over the far legs; falling, in profile, behind the head)
        m=np.zeros((CH,CW),np.uint8)                                   # the wings' contact shadow on the back
        for p0,p1 in ln: cv2.line(m,tuple(int(round(v)) for v in p0),tuple(int(round(v)) for v in p1),255,7)
        k_=cv2.GaussianBlur(m,(0,0),3).astype(np.float32)[...,None]/255; C=C.copy(); C[...,:3]*=1-.35*k_
    hb=ee-sv(d)*9+np.array([0,-2.0])
    for side in(-1,1):
        P=[np.array(p,float) for p in((.28*side,.0,.0),(1.05*side,.35,-.95),(1.75*side,.95,-.35),(1.35*side,.95,.85))]
        pts=[]
        for i in range(12):
            t=i/11; p=sum(math.comb(3,j)*(1-t)**(3-j)*t**j*P[j] for j in range(4)); w=R*p[0]+U*p[1]+F*p[2]; x,y,dp=P3.proj(w); pts.append((hb[0]+x,hb[1]+y,dp,2.5*(1-t)**.8+.6))
        for i in range(11):
            a,b=pts[i],pts[i+1]
            L.items.append((50+a[2],'line',(a[:2],b[:2],a[3]+.7,(.05,.05,.04)))); L.items.append((50.001+a[2],'line',((a[0],a[1]-.3),(b[0],b[1]-.3),a[3]*.65,(.80,.77,.64) if i%2 else (.62,.59,.48))))
    img=over(over(L.render('back'),C),L.render('front'))
    return img,S&(img[...,3]<.5)
BG=np.array([120,116,98],np.float32)
def comp(img,S,bg=BG):
    o=np.tile(bg/255,(CH,CW,1)); o[S]*=.6; a=(img[...,3:]>.5); return (np.where(a,img[...,:3],o)*255).clip(0,255).astype(np.uint8)
