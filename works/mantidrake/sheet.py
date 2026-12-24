import sys; sys.path.insert(0,'/home/claude/blackdragonmagic/works/animate_breath'); import bamread, numpy as np
from PIL import Image
G1=bamread.read('out/nymdg1.bam'); G1E=bamread.read('out/nymdg1e.bam'); G2=bamread.read('out/nymdg2.bam'); G2E=bamread.read('out/nymdg2e.bam')
rows=[]
for (W_,E_,base,kf) in ((G1,G1E,8,0),(G1,G1E,0,3),(G2,G2E,0,5),(G1,G1E,24,3),(G1,G1E,32,99),(G1,G1E,40,0)):
    row=Image.new('RGB',(8*170,170),(61,51,38))
    for d in range(8):
        B=W_ if d<5 else E_
        fr,pal,cyc,tr=B; c=cyc[base+d]
        if not c: continue
        f,gx,gy=fr[c[min(kf,len(c)-1)]]
        rgb=pal[f][...,:3].astype(float); a=np.where(f==0,0,np.where(f==1,0.45,1.0)); rgb[f==1]=0
        t=np.zeros((170,170,3))+np.array([61,51,38])
        x0,y0=85-gx,130-gy; h,w=f.shape
        ys0,xs0=max(0,-y0),max(0,-x0); y1,x1=min(h,170-y0),min(w,170-x0)
        if y1>ys0 and x1>xs0:
            sub=t[y0+ys0:y0+y1,x0+xs0:x0+x1]; aa=a[ys0:y1,xs0:x1][...,None]
            t[y0+ys0:y0+y1,x0+xs0:x0+x1]=sub*(1-aa)+rgb[ys0:y1,xs0:x1]*aa
        row.paste(Image.fromarray(t.astype(np.uint8)),(d*170,0))
    rows.append(row)
s=Image.new('RGB',(1360,170*len(rows)))
for i,r in enumerate(rows): s.paste(r,(0,i*170))
s.save(sys.argv[1] if len(sys.argv)>1 else '/tmp/msheet.png')
