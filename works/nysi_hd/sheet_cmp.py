"""Contact sheet: recoloured original (top) / built (bottom) for chosen frames:
args name:cycle:frame ..."""
import sys; sys.path.insert(0,'../animate_breath'); sys.path.insert(0,'.')
import bamread, numpy as np
from PIL import Image
from recolor import recolor_palette
def cell(path, c, k, recol):
    frs,pal,cyc,tr=bamread.read(path)
    if recol: pal=recolor_palette(pal.astype(np.float64),'acid')
    f,gx,gy=frs[cyc[c][k]]; rgb=pal[f][...,:3].astype(np.float64).copy(); rgb[f==0]=40; rgb[f==1]=20
    im=Image.fromarray(np.clip(rgb,0,255).astype(np.uint8)); cv=Image.new('RGB',(200,150),(40,40,40)); cv.paste(im,(100-gx,110-gy)); return cv
args=[a.split(':') for a in sys.argv[1:]]
sheet=Image.new('RGB',(200*len(args),300))
for i,(n,c,k) in enumerate(args):
    sheet.paste(cell(f'../../bam/nyhd{n}.bam',int(c),int(k),True),(i*200,0))
    sheet.paste(cell(f'out/nynd{n}.bam',int(c),int(k),False),(i*200,150))
sheet.resize((sheet.width*2,600),Image.NEAREST).save('/tmp/sheet.png'); print(sheet.size)
