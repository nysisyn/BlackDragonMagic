from semp import *
T=tuple
def line(L,z,a,b,w,c): L.items.append((z,'line',(T(a),T(b),w,T(c))))
def bone(L,z,a,b,w0,w1,col,hi,n=6):
    a,b=np.array(a,float),np.array(b,float)
    for k in range(n):
        p=a+(b-a)*k/n; q=a+(b-a)*(k+1)/n; w=w0+(w1-w0)*k/n; line(L,z,p,q,w,col); line(L,z+.0005,(p[0]-.2,p[1]-w*.22),(q[0]-.2,q[1]-w*.22),w*.38,hi)
def wings(L,d,wth,rump,o,flaps,scale):
    P3.WING_SCALE=scale; R,U,F=P3.facing_axes(d); sp=(rump-wth)*.80; near=1 if R[1]<0 else -1
    if d in(0,8): wax={-1:(d,1),1:(d,1)}
    elif d<=4: wax={near:(d*.42,1),-near:(d*.22,0)}
    else: a={5:6.9,6:7.4,7:7.7}[d]; wax={near:(a,1),-near:(a,1)}
    light=np.array([-.55,.15,.82]); light/=np.linalg.norm(light); view=np.array([0,-.7,.7]); view/=np.linalg.norm(view); seg=[]
    for side in(-1,1):
        ax=P3.facing_axes(wax[side][0]); fl=flaps[side]; bones,_,_,_=P3.wing_local(side,o,fl,fl-.06)
        root,elbow,wrist=bones[0][0],bones[0][1],bones[1][1]; tips=[b[1] for b in bones[2:]]
        lat=np.array(P3.proj(R*side*.30)[:2]); base=wth+lat; W=lambda v:ax[0]*v[0]+ax[1]*v[1]+ax[2]*v[2]; S=lambda v:base+np.array(P3.proj(W(v-root))[:2])
        rt,el,wr=S(root),S(elbow),S(wrist); tp=[S(t) for t in tips]; hip=base+sp; dep=30 if wax[side][1] else -20
        q=[W(root),W(wrist),W(tips[1])]; n=np.cross(q[1]-q[0],q[2]-q[0]); n/=np.linalg.norm(n)+1e-9
        if n@view<0:n=-n
        dif=max(0,float(n@light)); hi=P3.MEM_DARK+(P3.MEM_LIT-P3.MEM_DARK)*(.42+.45*dif); lo=(P3.MEM_DARK+(P3.MEM_LIT-P3.MEM_DARK)*(.05+.14*dif))*1.6; bk=np.array(BLK)*.8
        def poly(p,g0,c0,g1,c1,z): L.items.append((dep+z,'poly',(p,.97,((T(g0),T(c0)),(T(g1),T(np.minimum(1,c1)))))))
        ms,fp=(rt+hip)/2,(wr+tp[-1])/2; c=hip+(tp[-1]-hip)*.5; c=c+(wr-c)*.22
        poly(['scallop',T(wr),T(tp[-1]),T(c),T(hip)],ms,bk,fp,hi,0); poly([T(rt),T(wr),T(hip)],ms,bk,fp,hi,.001); poly([T(rt),T(el),T(wr)],rt,bk,wr,hi,.002)
        for a,b in zip(tp[:-1],tp[1:]):
            m=(a+b)/2; c=m+(wr-m)*.30; poly(['scallop',T(wr),T(a),T(c),T(b)],wr,hi*1.15,(a+b)/2,lo,.003); line(L,dep+.004,wr,c,.45,np.minimum(1,hi*1.35))
        for t in(.35,.68): e=rt+(hip-rt)*t; a=el+(wr-el)*t; line(L,dep+.004,a,e+(a-e)*.18,.5,hi*.62)
        for t in tp: bone(L,dep+.010,wr,t,1.2,.5,P3.BONE,P3.BONE_HI); line(L,dep+.0112,t,t+(t-wr)/(np.linalg.norm(t-wr)+1e-9)*1.8,.8,P3.SPIKE)
        bone(L,dep+.012,el,wr,2.6,1.7,P3.BONE,P3.BONE_HI); line(L,dep+.0125,wr,wr+np.array([0,-3.5]),.9,P3.SPIKE)
        bone(L,dep+.014,rt+sp*.10-lat*.6,rt+(el-rt)*.55,7.4,4.4,BLK,SHEEN); bone(L,dep+.013,rt+(el-rt)*.5,el,4.2,2.8,BLK,SHEEN)
        bone(L,dep+.0135,rt+sp*.42-lat*.6,rt+(el-rt)*.35,4.8,3.4,BLK,(.13,.145,.10))
        if dep>0: seg.append((base,hip))
    return seg
def tail(L,d,rump,wth,phase,strike,limp):
    """a scorpion's: grows out of the rump, segmented, spiked, over the back; the stinger strikes forwards"""
    R,U,F=P3.facing_axes(d); G=((.7,-.15),(-1.3,-.1),(-3.6,1.2),(-3.0,5.6),(.2,6.3),(1.7,4.1)); K=((.7,-.15),(-1.2,.3),(-2.4,3.6),(.4,6.6),(4.4,5.8),(6.0,2.9)); D=((.7,-.2),(-.8,-.5),(-2.0,-1.7),(-3.2,-1.9),(-4.4,-1.7),(-5.2,-1.5))
    C=[np.array(g,float)*(1-strike)+np.array(k,float)*strike for g,k in zip(G,K)]; C=[c*(1-limp)+np.array(e,float)*limp for c,e in zip(C,D)]
    if d in(3,4,5,6): pass
    n=40; m=len(C)-1; P=[]
    for i in range(n):
        s=i/(n-1); p=sum(math.comb(m,k)*(1-s)**(m-k)*s**k*C[k] for k in range(m+1)); side=.38*math.sin(phase-s*2.6)*s+(.55*s if d in(0,8) else 0)
        x,y,_=P3.proj(R*side+U*p[1]+F*p[0]); P.append(rump+np.array([x,y]))
    dep=-12 if d<=4 else 45; J=9
    for i in range(n-1):
        s=i/(n-1); g=s*J; ph=g-int(g); w=(8.0*(1-s)**.7+3.4)*(.86+.24*math.sin(math.pi*ph)); a,b=P[i],P[i+1]; t=(b-a)/(np.linalg.norm(b-a)+1e-9); nr=np.array([-t[1],t[0]])
        z=dep+i*.002; line(L,z,a,b,w,BLK); side_=-1 if nr[1]>0 else 1; up=nr*side_
        line(L,dep+.10+i*.0005,a+up*w*.20,b+up*w*.20,w*.30,np.array(SHEEN)*(.62+.75*math.sin(math.pi*ph))); line(L,dep+.12+i*.0005,a+up*w*.27,b+up*w*.27,w*.10,np.array(SHEEN)*(.7+1.1*math.sin(math.pi*ph)))
        if ph<J/(n-1) and i>2:
            line(L,dep+.14+i*.0005,a+nr*w*.46,a-nr*w*.46,1.0,(.008,.008,.008))
            out=nr if (nr@(a-(P[0]*.4+P[-1]*.6)))>0 else -nr; ln=2.6+3.6*s
            if s<.93: line(L,z-.0004,a+out*w*.3,a+out*(w*.45+ln)-t*1.2,1.5,IVD); line(L,z-.0003,a+out*w*.45,a+out*(w*.45+ln)-t*1.2,.8,IV)
    a=P[-1]; t=(P[-1]-P[-4]); t/=np.linalg.norm(t)+1e-9; nr=np.array([-t[1],t[0]]); z=dep+.2
    for k in(-1,1):                                         # the quills it shoots, a fan round the bulb
        for j in(0,1,2): v=-t*(.30+.30*j)+nr*k*(.85-.05*j); v/=np.linalg.norm(v); line(L,z-.02,a-t*j*2.6,a-t*j*2.6+v*(8.0-j*.8),1.6,IVD); line(L,z-.019,a-t*j*2.6+v*2.5,a-t*j*2.6+v*(8.0-j*.8),.8,IV)
    b=a+t*2.6; L.items.append((z,'circle',(T(b),4.3,BLK))); L.items.append((z+.001,'circle',((b[0]-.9,b[1]-1.1),1.6,np.array(SHEEN)*1.3)))
    dn=nr if nr[1]>0 else -nr
    q=[b+t*3.0,b+t*7.4+dn*.4,b+t*10.8+dn*2.6,b+t*12.0+dn*6.0]
    for j in range(3): line(L,z+.002+j*.001,q[j],q[j+1],3.2-j*.85,IV if j<2 else (.16,.15,.12))
def mane(L,d,head,muz,wth,phase,z0):
    rng=np.random.default_rng(5); ax=wth-head; ln=np.linalg.norm(ax)+1e-9; 
    back=ax/ln; R,U,F=P3.facing_axes(d); lat=np.array(P3.proj(R)[:2]); lat/=max(6,np.linalg.norm(lat)); 
    for k in range(120):
        s=rng.uniform(-.02,.78); an=rng.uniform(0,2*math.pi); r=np.array([math.cos(an),math.sin(an)*.85-.15]); base=head+ax*s+r*rng.uniform(1.5,6.0)*(1-.35*s)
        v=r*rng.uniform(.55,1.0)+back*rng.uniform(.25,.75); v/=np.linalg.norm(v); l=rng.uniform(6,12.5)*(1-.25*s); v=v+np.array([math.sin(phase+k)*.07,0]); tip=base+v*l; mid=base+v*l*.55
        z=z0-s*.5+k*1e-4; line(L,z,base,mid,2.5,(.030,.034,.024)); line(L,z+5e-5,mid,tip,1.15,(.19,.235,.065) if k%3 else (.08,.095,.04)); 
        if k%3==0: line(L,z+6e-5,base+v*1.5,mid,.7,(.11,.125,.07))
def horns(L,d,hb):
    R,U,F=P3.facing_axes(d)
    for side in(-1,1):
        P=[np.array(p,float) for p in((.26*side,.05,.0),(1.0*side,.50,-.85),(1.65*side,1.05,-.25),(1.25*side,1.0,.95))]; q=[]
        for i in range(12):
            t=i/11; p=sum(math.comb(3,j)*(1-t)**(3-j)*t**j*P[j] for j in range(4)); x,y,dp=P3.proj(R*p[0]+U*p[1]+F*p[2]); q.append((np.array([hb[0]+x,hb[1]+y]),dp,2.7*(1-t)**.8+.7))
        for i in range(11):
            (a,da,w),(b,_,_)=q[i],q[i+1]; line(L,60+da,a,b,w+.8,(.05,.05,.04)); line(L,60.001+da,a+(0,-.3),b+(0,-.3),w*.66,(.80,.77,.64) if i%2 else (.60,.57,.46))
def over(dst,src):
    sa=src[...,3:]; rgb=src[...,:3]*sa+dst[...,:3]*dst[...,3:]*(1-sa); al=sa+dst[...,3:]*(1-sa); return np.concatenate([np.where(al>1e-4,rgb/np.maximum(al,1e-4),0),al],-1)
def frame(act,d,k):
    n,s=ACT[act]; N=count(act,d); u=k/max(1,N); I,Lm=nat(n,s*9+d,k); hd,mz,wt,rp=[np.array(p) for p in track(act,d)[k]]
    rear=d<=1 and act=='a2' and wt[1]>hd[1]-9; mask=(I>1) if rear and d==0 else (fly_tail(I,rp,d,k) if act=='walk' and k in FLY and d!=8 else no_tail(I,rp,d,act in('die','dead'))); C,S=skin(I,Lm,mask,wt,d,(I==1) if act=='walk' and k in FLY and k not in(6,11) else shadow(I,rp,d)); f=lambda p:np.array([FX+(p[0]-NX)*SC,FY+(p[1]-NY)*SC]); hd,mz,wt,rp=map(f,(hd,mz,wt,rp))
    at=math.sin(math.pi*u); s2=math.sin(2*math.pi*u); q=0.
    if act=='die': q=min(1,1.1*u); q=q*q*(3-2*q)
    if act=='dead': q=1.
    o,fl,st={'walk':(.92,.28+.14*s2,.0),'stand':(.92+.02*s2,.27+.05*s2,.05*s2),'idle':(.92+.02*s2,.27+.05*s2,.05*s2),'hit':(.92+.05*at,.28+.25*at,0),'a1':(.92+.08*at,.28+.25*at,.25*at),'a2':(.92+.08*at,.30+.40*at,.15*at),'a3':(.95,.28+.2*at,min(1,1.25*at**1.6)),'die':(.92-.42*q,.28-.52*q,0),'dead':(.5,-.24,0)}[act]
    near=1 if P3.facing_axes(d)[0][1]<0 else -1; fls={near:fl,-near:fl}
    if d in(5,6,7): fls[near]=fl-({5:.72,6:.74,7:.42}[d]+(.35*at if act in('a1','a2','a3') else 0))*(1-q)
    if d==8: near=1; fls={1:fl-.12,-1:fl-.12}
    L=P3.Layers(CW,CH); seg=wings(L,d,wt+np.array([0,1.0]),rp,o,fls,1.58)
    if rear: L.items=[(z-60,k_,v_) for z,k_,v_ in L.items]; seg=[]
    tail(L,d,rp+np.array([0,1.5]),wt,2*math.pi*u,st,q); mane(L,d,hd,mz,wt,2*math.pi*u,20 if d<=4 else 24); horns(L,d,hd+(hd-mz)*.10+np.array([0,-3.0]))
    m=np.zeros((CH,CW),np.uint8)
    for a,b in seg: cv2.line(m,T(int(round(v)) for v in a),T(int(round(v)) for v in b),255,7)
    B=C.copy(); B[...,:3]*=1-.35*cv2.GaussianBlur(m,(0,0),3).astype(np.float32)[...,None]/255
    img=over(L.render('back'),B); L1=P3.Layers(CW,CH); L1.items=[i for i in L.items if i[0]>=0 and i[0]<26]; L2=P3.Layers(CW,CH); L2.items=[i for i in L.items if i[0]>=26]
    img=over(img,L1.render('front'))
    if d<=5:                                                 # the face over the mane
        fc=np.zeros((CH,CW),np.uint8); c=hd+(mz-hd)*.45; dv=mz-hd; an=math.degrees(math.atan2(dv[1],dv[0])); cv2.ellipse(fc,T(int(round(v)) for v in c),(int(6+np.linalg.norm(dv)*.55),8),an,0,360,255,-1)
        F_=C.copy(); F_[...,3]*=(fc>0); img=over(img,F_)
        R=P3.facing_axes(d)[0]; lat=np.array(P3.proj(R)[:2]); e=hd+(mz-hd)*.42+np.array([0,-.5])
        for sd in((-1,1) if d<=2 else (near,)):
            x,y=e+lat*sd*.33; x,y=int(round(x)),int(round(y)); img[y,x]=(.62,1,.15,1); img[y,x+(1 if sd>0 else -1)]=(.35,.75,.08,1)
    img=over(img,L2.render('front')); return img,S&(img[...,3]<.5)
BG=np.array([120,116,98],np.float32)
def comp(img,S):
    o=np.tile(BG/255,(CH,CW,1)); o[S]*=.6; a=img[...,3:]>.5; return (np.where(a,img[...,:3],o)*255).clip(0,255).astype(np.uint8)
