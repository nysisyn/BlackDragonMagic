import sys; sys.path.insert(0,'/home/claude/icons'); sys.path.insert(0,'/tmp'); sys.path.insert(0,'/home/claude/blackdragonmagic/works/nysi_v5')
import anim, sh, numpy as np, os
from PIL import Image
O='/home/claude/icons/apercus/'; A1,A2=sh.A1,sh.A2; BD=(107,104,86); anim.B='/home/claude/nysi5/'; V5={g:anim.Bm('nysn'+g) for g in('g1','g2')}; anim.B='/home/claude/blackdragonmagic/bam/'; V4={g:anim.Bm('nysn'+g) for g in('g1','g2')}
def cell(V,a,d,k,box,bg=BD):
    l,r,u,dn=box; g='g1' if a in A1 else 'g2'; b=V[g]; c=(A1 if g=='g1' else A2).index(a)*9+d; f,x,y=b.get(c,min(k,b.cyc[c][0]-1)); im=np.tile(np.array(bg,np.uint8),(400,400,1)); q=im[250-y:250-y+f.shape[0],200-x:200-x+f.shape[1]]; q[f==1]=(q[f==1]*.6).astype(np.uint8); q[f>1]=b.pal[f[f>1]]; return im[250-u:250+dn,200-l:200+r]
def n(V,a): g='g1' if a in A1 else 'g2'; return V[g].cyc[(A1 if g=='g1' else A2).index(a)*9][0]
def gif(path,rows,seq,box,z,dur=85):       # rows: [[(V,d),...],...]; seq: [(act,repeats)]
    L=[]
    for a,rp in seq:
        N=n(rows[0][0][0],a)
        for k in range(N*rp): L.append(np.vstack([np.hstack([cell(V,a,d,k%N,box) for V,d in r]) for r in rows]))
    L=[np.repeat(np.repeat(i,z,0),z,1) for i in L]; pal=Image.fromarray(np.vstack(L[::max(1,len(L)//6)])).quantize(255,dither=0); Q=[Image.fromarray(i).quantize(palette=pal,dither=0) for i in L]; Q[0].save(O+path,save_all=True,append_images=Q[1:],duration=dur,loop=0); print(path,L[0].shape,len(L),os.path.getsize(O+path)//1000,'ko')
if __name__=='__main__':
    gif('nysi-v4-v5.gif',[[(V4,2),(V5,2)]],[('SD',2),('WK',4),('SP',1),('CA',1)],(82,90,124,42),5)
    gif('nysi-v5-directions.gif',[[(V5,0),(V5,2)],[(V5,4),(V5,8)]],[('SD',2),('WK',4),('SC',2)],(56,56,82,40),6)
    gif('nysi-v5-combat.gif',[[(V5,1),(V5,3)]],[(a,1) for a in('SC','A1','SC','A5','SC','A2','SC','A3','SC','A4','GH','SC','DE')]+[('TW',2),('GU',1)],(84,86,126,66),5)
    sep=np.hstack([cell(V,'SD',d,0,(50,54,82,36)) for V,d in((V4,0),(V5,0),(V4,2),(V5,2))]); sep2=np.hstack([cell(V,'WK',d,1,(50,54,82,36)) for V,d in((V4,3),(V5,3),(V4,8),(V5,8))]); i=np.vstack([sep,sep2]); Image.fromarray(np.repeat(np.repeat(i,6,0),6,1)).save(O+'nysi-v4-v5.png')
    import model as M, motion, post
    M.DETAIL=True
    P=motion.pose('SD',0,1); P=dict(P,tail_out=1,o=.36); ims=[]
    for d,W in ((1,760),(3,760)):
        F,_=M.figure(dict(P,swing=P['swing']+(.35 if d==1 else 0)),d); im=M.render(F,W,1000,W//2-20,850,112,3); a=im[...,3:]; g=np.linspace(.30,.12,1000)[:,None,None]*np.array([.95,1.,.86]); ims.append(np.clip(g*(1-a)+np.clip(im[...,:3],0,1)**.9*a,0,1))
    Image.fromarray((np.hstack(ims)*255).astype(np.uint8)).save(O+'nysi-v5-portrait.png')
