"""Scans the built BAMs (out/) for pale skin left on the chest: bright,
little saturated, warm pixels just under the horns' bottom, near the middle.
Prints the worst frames and saves a contact sheet of them (/tmp/worst.png)."""
import sys, glob, os, colorsys; sys.path.insert(0,'../animate_breath'); sys.path.insert(0,'.')
import bamread, numpy as np, cv2
from PIL import Image
from masculine import hsv_pal, head_box
res=[]
for path in sorted(glob.glob('../../bam/nyhd*.bam')):
    o=path.replace('../../bam/nyhd','out/nynd')
    frs,pal,cyc,tr=bamread.read(path); H=hsv_pal(pal)
    of,opal,ocyc,_=bamread.read(o); OH=hsv_pal(opal)
    for c,cy in enumerate(cyc):
        for k,fi in enumerate(cy):
            f,gx,gy=frs[fi]; g,_,_=of[ocyc[c][k]]
            h,s,v=H[f][...,0],H[f][...,1],H[f][...,2]
            hb=head_box((f>1)&(h>0.075)&(h<0.16)&(s>0.42)&(v>0.42))
            if hb is None: continue
            x0,y0,x1,y1=hb; cx=(x0+x1)/2; hw=0.5*(x1-x0)
            oh,os_,ov=OH[g][...,0],OH[g][...,1],OH[g][...,2]
            pale=(g>1)&((oh<0.2)|(oh>0.9))&(os_<0.42)&(ov>0.45)
            pale=cv2.morphologyEx(pale.astype(np.uint8),cv2.MORPH_OPEN,np.ones((2,2),np.uint8)).astype(bool)
            yy,xx=np.mgrid[:g.shape[0],:g.shape[1]]
            band=(yy>=y1-1)&(yy<=y1+16)&(np.abs(xx-cx)<=hw)
            res.append((int((pale&band).sum()),os.path.basename(o),c,k,ocyc[c][k]))
res.sort(reverse=True); print(len(res)); print(res[:24])
cells=[]
for n,name,c,k,fi in res[:24]:
    of,opal,ocyc,_=bamread.read('out/'+name); g,gx,gy=of[fi]
    rgb=opal[g][...,:3].copy(); rgb[g==0]=40; rgb[g==1]=20
    im=Image.fromarray(rgb.astype(np.uint8)); cv=Image.new('RGB',(130,130),(40,40,40)); cv.paste(im,(65-gx+0,120-gy)); cells.append(cv)
sheet=Image.new('RGB',(130*8,130*3))
for i,cv in enumerate(cells): sheet.paste(cv,((i%8)*130,(i//8)*130))
sheet.resize((130*8*2,130*3*2),Image.NEAREST).save('/tmp/worst.png')
