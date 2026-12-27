"""Semptriolix, the black manti-drake (2026-12-27): the game's panther (MGCP), black scales with an
olive sheen, a spiked mane, black dragon horns, bat wings along the spine, a scorpion's tail."""
import sys, os, math, numpy as np, cv2
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[os.path.join(HERE,'..',x) for x in('mantidrake','animate_breath')]
import bamread, parts3d as P3
SRC=os.path.join(HERE,'src'); SC=1.38
NW,NH,NX,NY=250,260,125,150                                  # native working canvas
CW,CH,FX,FY=420,360,210,235
P3.MEM_DARK=np.array([.02,.025,.008]); P3.MEM_LIT=np.array([.30,.38,.09])
BLK=(.05,.053,.042); SHEEN=(.20,.22,.14); IV=(.78,.74,.60); IVD=(.45,.42,.32)
# action -> (bam, set)
ACT=dict(walk=('g11',0),idle=('g1',1),stand=('g12',2),hit=('g13',3),die=('g14',4),dead=('g15',5),a1=('g2',0),a2=('g21',1),a3=('g22',2))
# standing pose, by direction: head, muzzle, withers, rump (native px from the frame's centre)
PTS={0:((0,3),(0,17),(0,-14),(0,-36)),1:((-19,2),(-22,17),(-7,-13),(10,-36)),2:((-29,-7),(-39,4),(-14,-20),(15,-33)),
3:((-39,-15),(-49,-7),(-19,-23),(18,-29)),4:((-42,-27),(-51,-20),(-19,-29),(21,-24)),5:((-37,-37),(-46,-31),(-17,-33),(21,-17)),
6:((-28,-45),(-36,-42),(-12,-36),(19,-9)),7:((-14,-49),(-19,-51),(-7,-35),(12,-2)),8:((0,-51),(0,-56),(0,-36),(0,1))}
LEAP={0:[((280,265),(280,315),(280,215),(280,180)),((282,165),(282,225),(282,165),(282,240)),((280,360),(280,415),(280,300),(280,200)),((278,425),(278,470),(280,365),(280,215))],
1:[((228,265),(215,310),(250,225),(318,185)),((240,170),(225,215),(285,162),(325,190)),((190,350),(175,400),(225,300),(310,205)),((195,420),(185,465),(235,350),(305,215))],
2:[((190,250),(160,280),(245,205),(350,190)),((215,160),(180,200),(270,155),(350,195)),((125,315),(95,345),(195,265),(325,205)),((145,375),(110,395),(205,310),(315,220))],
3:[((170,222),(128,250),(245,195),(375,210)),((195,145),(150,165),(270,155),(375,210)),((80,262),(38,290),(160,245),(350,220)),((110,335),(68,365),(170,300),(335,235))],
4:[((160,180),(115,212),(240,185),(385,245)),((185,118),(142,132),(270,155),(380,225)),((70,212),(28,232),(155,210),(355,235)),((95,288),(50,312),(175,270),(345,245))],
5:[((165,155),(125,175),(255,185),(380,280)),((190,92),(152,100),(275,150),(375,265)),((90,152),(52,175),(170,185),(355,260)),((115,235),(75,250),(185,245),(340,250))],
6:[((200,135),(155,150),(262,180),(370,300)),((215,75),(178,80),(285,140),(370,285)),((140,115),(105,118),(200,165),(345,280)),((155,205),(118,212),(215,225),(340,265))],
7:[((235,122),(205,125),(285,185),(335,330)),((245,70),(222,65),(300,150),(335,305)),((205,95),(190,80),(270,165),(325,295)),((215,180),(195,172),(270,225),(320,290))],
8:[((278,118),(278,98),(280,185),(280,340)),((278,65),(278,40),(278,165),(278,320)),((282,85),(282,65),(282,165),(280,310)),((278,175),(278,155),(278,225),(278,320))]}
# head and muzzle marked by eye where the tracking loses them (4x close-ups, centre at 45, 50): the head sweeps in the claw, turns when hit
MARK={('a1',0):{2:((252,232),(262,290)),4:((315,225),(322,268)),6:((298,220),(302,262)),8:((200,232),(202,270)),10:((105,245),(115,290))},
('a1',1):{2:((185,235),(180,305)),4:((252,240),(250,305)),6:((235,230),(232,290)),8:((130,215),(115,262)),10:((48,215),(45,265))},
('a1',2):{2:((120,240),(90,290)),4:((180,255),(168,310)),6:((168,250),(160,290)),8:((75,195),(68,250)),10:((25,170),(5,212))},
('hit',0):{1:((205,215),(235,262)),2:((255,200),(297,226)),3:((255,200),(297,226)),4:((210,215),(232,262)),5:((178,262),(178,312))},
('hit',1):{1:((148,218),(145,265)),2:((200,210),(232,252)),3:((200,210),(232,252)),4:((148,218),(145,265)),5:((115,250),(95,285))}}
_b={}; _t={}
def bam(n):
    if n not in _b: _b[n]=bamread.read(f'{SRC}/mgcp{n}.bam')
    return _b[n]
def nat(n,c,k):
    """index frame on the native canvas"""
    fr,pal,cy,_=bam(n); f,gx,gy=fr[cy[c][k]]; I=np.zeros((NH,NW),np.uint8); h,w=f.shape; x,y=NX-gx,NY-gy; I[y:y+h,x:x+w]=f
    L=(pal[:,:3].astype(np.float32)@np.array([.3,.59,.11],np.float32))/255; L[:2]=0
    return I,L[I]
def count(act,d): n,s=ACT[act]; return len(bam(n)[2][s*9+d])
def grey(L,I): return (np.clip(L*1.9,0,1)**.6*225+25*(I>1)).astype(np.uint8)
def step(g0,g1,pts,win):
    """follow points from one frame to the next: patch match, then keep"""
    out=[]
    for (x,y),w in zip(pts,win):
        x0,y0=int(round(x)),int(round(y)); r=w; s=13
        T=g0[y0-r:y0+r+1,x0-r:x0+r+1]; A=g1[y0-r-s:y0+r+s+1,x0-r-s:x0+r+s+1]
        if T.shape!=(2*r+1,2*r+1) or A.shape[0]<T.shape[0]+2 or A.shape[1]<T.shape[1]+2: out.append((x,y)); continue
        M=cv2.matchTemplate(A,T,cv2.TM_CCOEFF_NORMED); yy,xx=np.mgrid[0:M.shape[0],0:M.shape[1]]
        M=M-.0011*((xx-s)**2+(yy-s)**2); j,i=np.unravel_index(M.argmax(),M.shape); out.append((x+i-s,y+j-s))
    return out
WIN=(8,6,9,8)
def track(act,d):
    """head, muzzle, withers, rump on every frame of an action (native canvas)"""
    if (act,d) in _t: return _t[act,d]
    n,s=ACT[act]; N=count(act,d); c=s*9+d
    p0=[(NX+x,NY+y) for x,y in PTS[d]]
    I0,L0=nat('g12',18+d,0); G0=grey(L0,I0); G=[grey(*nat(n,c,k)[::-1]) for k in range(N)]
    if act=='dead': r=[track('die',d)[-1]]*N; _t[act,d]=r; return r
    f=[step(G0,G[0],p0,WIN)]
    for k in range(1,N): f.append(step(G[k-1],G[k],f[-1],WIN))
    if act in('a1','a2','a3','hit','stand','idle'):          # ends as it began: follow it backwards too
        b=[step(G0,G[-1],p0,WIN)]
        for k in range(N-2,-1,-1): b.append(step(G[k+1],G[k],b[-1],WIN))
        b=b[::-1]; f=[[tuple(np.array(a)*(1-k/(N-1))+np.array(e)*(k/(N-1))) for a,e in zip(f[k],b[k])] for k in range(N)]
    if act=='a2':                                             # the leap: marked by eye on frames 4 6 8 10 (LEAP), the rest between
        from scipy.interpolate import PchipInterpolator
        st_=np.array(PTS[d],float); ky=[st_,st_]+[np.array(q,float)/4-(70,85) for q in LEAP[d]]+[st_]; g=PchipInterpolator([0,1.5,4,6,8,10,13],np.array(ky))
        r=[[(NX+x,NY+y) for x,y in g(k)] for k in range(N)]; _t[act,d]=r; return r
    if act=='walk':                                           # a cycle: spread the drift
        e=step(G[-1],G[0],f[-1],WIN); f=[[tuple(np.array(a)-(np.array(z)-np.array(o))*(k/N)) for a,z,o in zip(f[k],e,f[0])] for k in range(N)]
    A=np.array(f,float); 
    if N>4:
        S=A.copy(); 
        for k in range(N):
            i0,i1=(k-1,(k+1)%N) if act=='walk' else (max(0,k-1),min(N-1,k+1)); S[k]=(A[i0]+2*A[k]+A[i1])/4
        A=S
    if (act,d) in MARK:
        from scipy.interpolate import PchipInterpolator
        M=MARK[act,d]; ks=sorted(M); st_=np.array(PTS[d][:2],float); ky=[st_]+[np.array(M[k],float)/4-(45,50) for k in ks]+([st_] if ks[-1]<N-1 else [])
        g=PchipInterpolator([0]+ks+([N-1] if ks[-1]<N-1 else []),np.array(ky))
        for k in range(N): A[k][:2]=g(k)+(NX,NY)
    _t[act,d]=[[tuple(p) for p in r] for r in A]; return _t[act,d]
def sv(d):
    a=math.radians(d*22.5); return np.array([-math.sin(a),math.cos(a)*.75])
# running, in the air: the panther's tail lies among its hind legs; where it points (backwards, up), native px
FLY={6:(25,-33),7:(28,-28),8:(33,-23),9:(38,-18),10:(42,-14),11:(46,-3)}
# nothing to erase: the tail is hidden, or lies between the stretched legs
HID={(0,6),(0,7),(0,8),(1,6),(1,7),(1,8),(1,9),(2,8),(2,9),(3,8),(3,9),(4,8),(4,9),(5,7),(5,8),(5,9),(6,7),(6,8),(6,9),(6,10),(7,10)}
TIP={(7,9):(12.6,42.7)}
def fly_tail(I,rump,d,k):
    """erase only the thin strip of the tail, found near where it must be; the legs stay"""
    if (d,k) in HID: return I>1
    b=(I>1); a=math.radians(d*22.5); bk,z=FLY[k]; t0=np.array([bk*math.sin(a),-bk*math.cos(a)*.70-z*.92]); r=np.array(rump,float)
    if (d,k) in TIP: t0=np.array(TIP[d,k])
    L=np.hypot(*t0)
    if L<7: return b
    yy,xx=np.mgrid[0:NH,0:NW]; best=None; P=np.linspace(.12,1,26)
    def curve(t,c):
        n=np.array([-t[1],t[0]])/(np.hypot(*t)+1e-9); return [r+t*s+n*c*4*s*(1-s) for s in P]
    def at(M,p): 
        x,y=int(round(p[0])),int(round(p[1])); return M[y,x] if 0<=x<NW and 0<=y<NH else 0
    lum=b.astype(np.float32)
    for sc in((.95,1.,1.05) if (d,k) in TIP else (.8,.9,1.,1.1)):
        for da in (range(-6,7,3) if (d,k) in TIP else range(-20,21,4)):
            q=math.radians(da); t=np.array([t0[0]*math.cos(q)-t0[1]*math.sin(q),t0[0]*math.sin(q)+t0[1]*math.cos(q)])*sc; n=np.array([-t[1],t[0]])/np.hypot(*t)
            for c in(-5,-2.5,0,2.5,5):
                C=curve(t,c); inn=np.mean([at(lum,p) for p in C]); out=np.mean([(at(lum,p+n*4)+at(lum,p-n*4))/2 for p in C[8:]]); end=at(lum,C[-1]+t/np.hypot(*t)*4)
                v=1.6*inn-out-.5*end-.006*abs(da)-.02*abs(c)-.25*abs(sc-1)
                if best is None or v>best[0]: best=(v,C)
    m=np.zeros((NH,NW),np.uint8); Q=np.array(best[1]); cv2.polylines(m,[np.round(Q*8).astype(np.int32)],False,255,4 if (d,k) in TIP else 6,cv2.LINE_8,3)
    out=b&~(m>0); keep=cv2.morphologyEx(out.astype(np.uint8),cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5))).astype(bool)&b
    n_,lab,st,_=cv2.connectedComponentsWithStats(keep.astype(np.uint8),connectivity=8)
    for i in range(1,n_):
        if st[i,4]<45: keep[lab==i]=False                     # crumbs of the tail
    return keep
def no_tail(I,rump,d,lie=False):
    """the panther's own tail off: the thin part behind the rump"""
    b=(I>1).astype(np.uint8); o=cv2.morphologyEx(b,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9)))
    o=cv2.dilate(o,np.ones((3,3),np.uint8))&b
    n,lab,st,_=cv2.connectedComponentsWithStats(b-o,connectivity=8); out=b.copy(); r=np.array(rump); cand=[]
    for i in range(1,n):
        ys,xs=np.nonzero(lab==i); D=np.hypot(xs-r[0],ys-r[1])
        if lie:
            bw=st[i,4]/max(1.,D.max()-D.min())
            if D.min()<22 and D.max()-D.min()>12 and bw<9 and ys.min()<r[1]-2: out[ys,xs]=0
            continue
        if D.min()<17 and D.max()>17 and len(xs)>14:
            back=((xs-r[0])*-sv(d)[0]+(ys-r[1])*-sv(d)[1])
            if back.mean()>1 or d in(0,): cand.append((D.max(),i))
    if cand: out[lab==max(cand)[1]]=0                         # one tail: the longest
    n,lab,st,_=cv2.connectedComponentsWithStats(out,connectivity=8)
    if n>2: out=(lab==1+st[1:,4].argmax()).astype(np.uint8)
    return out.astype(bool)
def shadow(I,rump,d):
    """the shadow without the panther's tail"""
    s=(I==1).astype(np.uint8); full=((I>=1)).astype(np.uint8); o=cv2.morphologyEx(full,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7))); o=cv2.dilate(o,np.ones((3,3),np.uint8))
    yy,xx=np.mgrid[0:NH,0:NW]; b=(xx-rump[0])*-sv(d)[0]+(yy-rump[1])*-sv(d)[1]
    s=s.astype(bool)&~((o==0)&((b>2)|(np.hypot(xx-rump[0],yy-rump[1])>25)&(b>-6)))
    n,lab,st,_=cv2.connectedComponentsWithStats(s.astype(np.uint8),connectivity=8)
    for i in range(1,n):
        if st[i,4]<45: s[lab==i]=False
    return s
def skin(I,L,mask,wth,d,shd):
    W,H=round(NW*SC),round(NH*SC); m=cv2.resize(mask.astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)
    l=np.where(mask,L,0); l=cv2.resize(l.astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)/np.maximum(m,.2)
    l=np.clip(l+.7*(l-cv2.GaussianBlur(l,(0,0),1.1)),0,1); t=np.clip(l/.62,0,1)
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32); s=sv(d); s=s/np.linalg.norm(s); u=(xx-wth[0]*SC)*s[0]+(yy-wth[1]*SC)*s[1]; v=-(xx-wth[0]*SC)*s[1]+(yy-wth[1]*SC)*s[0]
    q=np.floor(u/3.0); a=((u/3.0)%1)-.5; e=((v/3.4+.5*(q%2))%1)-.5; sc=np.clip(1.0-3.2*(a*a+e*e),0,1)            # small overlapping scales
    t=t*(.86+.30*sc)
    rgb=np.array([.026,.029,.022])+(np.clip(t,0,1)**1.15)[...,None]*np.array([.43,.47,.30]); hi=np.clip(t-.72,0,1)[...,None]; rgb=rgb+hi*np.array([.6,.6,.45])
    C=np.zeros((CH,CW,4),np.float32); ox,oy=round(FX-NX*SC),round(FY-NY*SC)
    S=np.zeros((CH,CW),bool); sh=cv2.resize(shd.astype(np.float32),(W,H))>.5
    def put(D,A):
        x0,y0=max(0,ox),max(0,oy); x1,y1=min(CW,ox+W),min(CH,oy+H); D[y0:y1,x0:x1]=A[y0-oy:y1-oy,x0-ox:x1-ox]
    put(C,np.dstack([np.clip(rgb,0,1),(m>.5).astype(np.float32)])); put(S,sh); return C,S
