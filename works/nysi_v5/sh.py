import sys; sys.path.insert(0,'/home/claude/icons')
import anim, numpy as np
from PIL import Image
anim.B='/home/claude/nysi5/'; G={}
A1=['WK','SC','SD','GH','DE','TW','SL','GU']; A2=['A1','A2','A3','A4','A5','SP','CA']
def cell(a,d,k,l=88,r=92,u=126,dn=68,bg=(107,104,86)):
    g='g1' if a in A1 else 'g2'; b=G.setdefault(g,anim.Bm('nysn'+g)); c=(A1 if g=='g1' else A2).index(a)*9+d; f,x,y=b.get(c,k); im=np.tile(np.array(bg,np.uint8),(u+dn,l+r,1)); q=im[u-y:u-y+f.shape[0],l-x:l-x+f.shape[1]]; q[f==1]=(q[f==1]*.6).astype(np.uint8); q[f>1]=b.pal[f[f>1]]; return im
if __name__=='__main__':
    o,z=sys.argv[1],int(sys.argv[2]); R=[]
    for s in sys.argv[3:]:
        a,k=s.split(':'); R.append(np.hstack([cell(a,d,int(k)) for d in range(9)]))
    im=np.vstack(R); Image.fromarray(np.repeat(np.repeat(im,z,0),z,1)).save(o)
