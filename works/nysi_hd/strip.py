"""Every frame of some cycles, cropped on the upper body, side by side
(built BAMs): a chest flashing shows as a pale blob in one cell."""
import sys; sys.path.insert(0,'../animate_breath'); sys.path.insert(0,'.')
import bamread, numpy as np
from PIL import Image
rows=[]
for spec in sys.argv[1:]:
    n,c=spec.split(':'); frs,pal,cyc,tr=bamread.read(f'out/nynd{n}.bam'); cells=[]
    for i in cyc[int(c)]:
        f,gx,gy=frs[i]; rgb=pal[f][...,:3].copy(); rgb[f==0]=40; rgb[f==1]=20
        im=Image.fromarray(rgb.astype(np.uint8)); cv=Image.new('RGB',(70,70),(40,40,40)); cv.paste(im,(35-gx,95-gy)); cells.append(cv)
    row=Image.new('RGB',(70*len(cells),70)); [row.paste(cv,(j*70,0)) for j,cv in enumerate(cells)]; rows.append(row)
W=max(r.width for r in rows); sheet=Image.new('RGB',(W,70*len(rows)),(60,60,60))
for j,r in enumerate(rows): sheet.paste(r,(0,70*j))
sheet.resize((W*2,140*len(rows)),Image.NEAREST).save('/tmp/strip.png'); print(sheet.size)
