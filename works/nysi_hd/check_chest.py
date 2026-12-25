"""Finds frames where pale skin is left under the face (the chest showing):
pale compact pixels below the face's top + 12, between the horns' width,
not turned into the jerkin."""
import sys, glob, os; sys.path.insert(0,'../animate_breath'); sys.path.insert(0,'.')
import bamread, numpy as np, cv2
import masculine as M
res=[]
files = sys.argv[1:] or sorted(glob.glob('../../bam/nyhd*.bam'))
for path in files:
    frs,pal,cyc,tr=bamread.read(path); H=M.hsv_pal(pal)
    seen={}
    for c,cy in enumerate(cyc):
        for k,fi in enumerate(cy):
            if fi in seen: continue
            f,gx,gy=frs[fi]; img,sh=M.transform(f,pal,H); L=dict(M.LAST)
            h,s,v=H[f][...,0],H[f][...,1],H[f][...,2]; op=img[...,3]>0.5
            warm=(h<0.2)|(h>0.9)
            sk=op&warm&(s<0.42)&(v>0.33)
            sk=cv2.morphologyEx(sk.astype(np.uint8),cv2.MORPH_OPEN,M.K3).astype(bool)
            hb=L['hb']
            if hb is None: seen[fi]=-1; res.append((os.path.basename(path),c,k,-1)); continue
            x0,y0,x1,y1=hb; cx=(x0+x1)/2; hw=max(0.75*(x1-x0),14)
            yy,xx=np.mgrid[:f.shape[0],:f.shape[1]]
            ys=np.nonzero(op.any(1))[0]; yb=int(y0+0.78*(ys.max()-y0))
            band=(yy>=y1+2)&(yy<=y1+22)&(np.abs(xx-cx)<=hw)
            left=sk&band&~L['pale']
            seen[fi]=int(left.sum()); res.append((os.path.basename(path),c,k,seen[fi]))
bad=[r for r in res if r[3]>=10 or r[3]<0]
print(len(res),'frames,',len(bad),'suspect'); 
for r in sorted(bad,key=lambda r:-r[3])[:40]: print(r)
