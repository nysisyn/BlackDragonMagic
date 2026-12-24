import sys; sys.path.insert(0,'/home/claude/nysi_model')
import build_nysi as B, numpy as np
from PIL import Image
out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/horns.png'
tiles=[]
for d in (0,1,2,4,6,8):
    img=B.sequence('SD','cemw1g1',9,d,{})[0][0]
    a=img[...,3:]>=0.5; rgb=np.where(a,img[...,:3],np.array([61,51,38])/255)
    full=Image.fromarray((np.clip(rgb,0,1)*255).astype(np.uint8))
    ys,xs=np.nonzero(a[...,0]); 
    t=full.crop((B.FX-24,B.FY-66,B.FX+24,B.FY-30))
    tiles.append(t.resize((288,216),Image.NEAREST))
s=Image.new('RGB',(288*6,216))
for i,t in enumerate(tiles): s.paste(t,(i*288,0))
s.save(out)
