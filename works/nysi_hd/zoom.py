import sys; sys.path.insert(0,'../animate_breath'); sys.path.insert(0,'.')
import bamread, numpy as np
from PIL import Image
from masculine import transform, hsv_pal
from recolor import recolor_palette
def pair(name,c,k,box):
    frs,pal,cyc,tr=bamread.read(f'../../bam/{name}.bam'); H=hsv_pal(pal); f,gx,gy=frs[cyc[c][k]]
    p2=recolor_palette(pal.astype(np.float64),'acid'); a=p2[f][...,:3].copy(); a[f==0]=40; a[f==1]=20
    img,sh=transform(f,pal,H); b=img[...,:3]*255; b[img[...,3]<0.5]=40; b[sh]=20
    y0,y1,x0,x1=box; y1=min(y1,f.shape[0]); x1=min(x1,f.shape[1])
    both=np.concatenate([a[y0:y1,x0:x1],np.full((y1-y0,3,3),90),b[y0:y1,x0:x1]],1).astype(np.uint8)
    return Image.fromarray(both).resize((both.shape[1]*6,both.shape[0]*6),Image.NEAREST)
sel=[(sys.argv[i],int(sys.argv[i+1]),int(sys.argv[i+2])) for i in range(1,len(sys.argv),3)]
B=tuple(int(x) for x in __import__("os").environ.get("BOX","0,75,5,85").split(","))
ims=[pair(n,c,k,B) for n,c,k in sel]
sheet=Image.new('RGB',(max(i.width for i in ims),sum(i.height for i in ims)),(90,90,90)); y=0
for i in ims: sheet.paste(i,(0,y)); y+=i.height
sheet.save('/tmp/zoom.png'); print(sheet.size)
