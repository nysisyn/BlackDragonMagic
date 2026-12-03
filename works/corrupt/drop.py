"""Corrupt Water's drop (2026-12-03): a black drop falls, splashes on the ground
into a crown of droplets, spreads an oily black-green slick with ripples, and
fades: 26 RGBA frames of 72 x 120, the ground point at (36, 100)."""
import math, random
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
W,H=72,120; GX,GY=36,100   # ground point
N=26
def frames(seed=1):
    rnd=random.Random(seed); out=[]
    noise=np.asarray(Image.effect_noise((W,H),90).filter(ImageFilter.GaussianBlur(4)),'float32')/255; noise=(noise-noise.min())/(noise.max()-noise.min()+1e-6)
    for f in range(N):
        im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
        # slick: grows after impact (f>=7), stays, fades at the end
        if f>=7:
            t=min(1,(f-7)/6); fade=1 if f<20 else (N-f)/6
            rx=26*(0.4+0.6*t); ry=rx*0.42
            yy,xx=np.mgrid[0:H,0:W]
            e=((xx-GX)/rx)**2+((yy-GY)/ry)**2
            edge=1-e+ (noise-0.5)*1.4           # irregular rim
            a=np.clip(edge*3,0,1)*0.78*fade
            a=np.asarray(Image.fromarray((a*255).astype('uint8')).filter(ImageFilter.GaussianBlur(1)),'float32')/255
            sh=np.clip((noise-0.45)*3,0,1)       # oily sheen blotches
            r=12+40*sh; g=14+58*sh; b=10+14*sh
            arr=np.dstack([r,g,b,a*255]).clip(0,255).astype('uint8')
            im=Image.alpha_composite(im,Image.fromarray(arr,'RGBA')); d=ImageDraw.Draw(im)
            # ripples
            for k in range(2):
                rr=(f-7-k*3)*2.6
                if 2<rr<30:
                    al=int(110*max(0,1-rr/30)*fade)
                    d.ellipse([GX-rr,GY-rr*0.42,GX+rr,GY+rr*0.42],outline=(60,80,40,al))
        if f<7:   # falling drop with a short streak
            y=GY-90+f*13
            d.line([GX,y-22,GX,y],fill=(30,45,32,150),width=2)
            d.ellipse([GX-2.5,y-3,GX+2.5,y+3],fill=(18,26,20,255))
            d.point((GX-1,y-1),fill=(150,220,120,255))
        elif f<12: # splash crown + droplets
            t=f-7
            for j in range(7):
                a=-math.pi*(j+0.5)/7
                dx=math.cos(a)*(3+t*3.2); dy=math.sin(a)*(5+t*4)-0+ t*t*1.1
                d.ellipse([GX+dx-1.5,GY+dy-1.5,GX+dx+1.5,GY+dy+1.5],fill=(20,32,22,230))
                d.point((GX+dx,GY+dy-1),fill=(120,190,90,int(255*(1-t/5))))
        out.append(im)
    return out


SW, SH, SX, SY = 160, 150, 80, 120     # a shower: three drops in one puff


def shower(seed=0):
    """Three drops (of frames()) at different spots and moments in one puff,
    so that the very large storm stays dense: 40 frames, 160 x 150."""
    rnd = random.Random(100 + seed)
    drops = [(frames(seed * 3 + k), rnd.randint(-50, 50), rnd.randint(-18, 18), rnd.randint(0, 14)) for k in range(3)]
    out = []
    for f in range(40):
        im = Image.new('RGBA', (SW, SH))
        for fr, dx, dy, d in sorted(drops, key=lambda x: x[2]):
            k = f - d
            if 0 <= k < len(fr): im.alpha_composite(fr[k], (SX + dx - GX, SY + dy - GY))
        out.append(im)
    return out
