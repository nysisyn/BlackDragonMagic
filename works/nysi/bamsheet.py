import sys; sys.path.insert(0,'/home/claude/blackdragonmagic/works/animate_breath'); import bamread, numpy as np
from PIL import Image
OUT=sys.argv[1]; dst=sys.argv[2]
G1=bamread.read(OUT+'/nysng1.bam'); G2=bamread.read(OUT+'/nysng2.bam')
rows=[]
for B,base,k in ((G1,18,0),(G1,0,3),(G2,0,7),(G2,45,20),(G1,36,18)):
    row=Image.new('RGB',(9*110,130),(61,51,38))
    for d in range(9):
        fr,pal,cyc,tr=B; c=cyc[base+d]; f,gx,gy=fr[c[min(k,len(c)-1)]]
        rgb=pal[f][...,:3].copy(); a=np.where(f==0,0,np.where(f==1,0.45,1.0))
        rgb[f==1]=0
        t=np.zeros((130,110,3))+np.array([61,51,38])
        x0,y0=55-gx,105-gy; h,w=f.shape
        ys0,xs0=max(0,-y0),max(0,-x0); y1,x1=min(h,130-y0),min(w,110-x0)
        sub=t[y0+ys0:y0+y1,x0+xs0:x0+x1]; aa=a[ys0:y1,xs0:x1][...,None]
        t[y0+ys0:y0+y1,x0+xs0:x0+x1]=sub*(1-aa)+rgb[ys0:y1,xs0:x1]*aa
        row.paste(Image.fromarray(t.astype(np.uint8)),(d*110,0))
    rows.append(row)
s=Image.new('RGB',(990,650))
for i,r in enumerate(rows): s.paste(r,(0,i*130))
s.resize((1980,1300),Image.NEAREST).save(dst)
