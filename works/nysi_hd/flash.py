"""Temporal check of the built BAMs: per cycle, the skin left (bright, warm,
little saturated, ringed by dark) per frame; frames well above their
cycle's median are listed (a chest flashing)."""
import sys, glob, os; sys.path.insert(0,'../animate_breath'); sys.path.insert(0,'.')
import bamread, numpy as np, cv2
from masculine import hsv_pal, K3
out=[]
for o in sorted(glob.glob('out/nynd*.bam')):
    frs,pal,cyc,tr=bamread.read(o); H=hsv_pal(pal); cnt={}
    for i,(f,gx,gy) in enumerate(frs):
        h,s,v=H[f][...,0],H[f][...,1],H[f][...,2]; op=f>1; warm=(h<0.2)|(h>0.9)
        sk=cv2.morphologyEx((op&warm&(s<0.42)&(v>0.40)).astype(np.uint8),cv2.MORPH_OPEN,K3)
        n,lab,st,_=cv2.connectedComponentsWithStats(sk,connectivity=8); dark=op&(v<=0.22); tot=0
        for j in range(1,n):
            if st[j,4]<12: continue
            m=(lab==j).astype(np.uint8); ring=cv2.dilate(m,np.ones((5,5),np.uint8)).astype(bool)&~m.astype(bool)
            if (dark&ring).sum()/max(1,ring.sum())>=0.40: tot+=st[j,4]
        cnt[i]=tot
    for c,cy in enumerate(cyc):
        if not cy: continue
        vals=[cnt[i] for i in cy]; med=np.median(vals)
        for k,i in enumerate(cy):
            if cnt[i]>med+20: out.append((cnt[i]-med,os.path.basename(o)[4:-4],c,k))
out.sort(reverse=True); print(len(out)); print(out[:30])
