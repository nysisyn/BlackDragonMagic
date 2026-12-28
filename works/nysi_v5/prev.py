import sys, numpy as np, build_v5 as B
from PIL import Image
def comp(im, sh, bg=(.42,.41,.34)):
    a=(im[...,3:]>=.5)*1.; b=np.ones(im.shape[:2]+(3,))*np.array(bg); b[sh]*=.6; return ((b*(1-a)+np.clip(im[...,:3],0,1)*a)*255).astype(np.uint8)
if __name__=='__main__':       # prev.py out zoom "ACT:d:k,k,k" ...   one row each
    x0,y0,x1,y1=(int(v*B.K) for v in __import__('os').environ.get('CROP','85,65,225,225').split(',')) if 0 else [int(int(v)*B.K) for v in __import__('os').environ.get('CROP','85,65,225,225').split(',')]
    R=[]
    for s in sys.argv[3:]:
        a,d,k=s.split(':'); R.append(np.hstack([comp(*B.frame(a,int(d),int(q)))[y0:y1,x0:x1] for q in k.split(',')]))
    im=np.vstack(R); z=int(sys.argv[2]); Image.fromarray(np.repeat(np.repeat(im,z,0),z,1)).save(sys.argv[1]); print(im.shape)
