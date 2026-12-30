"""Procedural New Year animation. pip install numpy pillow opencv-python
Run: python london_fireworks.py --preview   or   python london_fireworks.py
No external images needed. Press Esc to close preview.
"""
import argparse, math, os
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

W,H=720,900
FPS=30
DURATION=13
RIVER=745
rng=np.random.default_rng(2027)
GOLD=np.array([255,190,85],dtype=np.float32)

def font(size):
    for path in ['DejaVuSerif-BoldItalic.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSerif-BoldItalic.ttf','C:/Windows/Fonts/georgiaz.ttf','/System/Library/Fonts/Supplemental/Georgia Bold Italic.ttf']:
        try: return ImageFont.truetype(path,size)
        except OSError: pass
    return ImageFont.load_default(size=size)

def skyline():
    yy,xx=np.mgrid[:H,:W]; a=np.zeros((H,W,3),np.float32)
    haze=np.exp(-((yy-RIVER)/170)**2)*(.55+.45*np.exp(-((xx-W/2)/310)**2))
    a[:]=[3,6,17]; a+=haze[...,None]*[10,13,23]
    im=Image.fromarray(a.astype('uint8')); d=ImageDraw.Draw(im)
    for _ in range(130):
        x,y=rng.integers(0,W),rng.integers(0,560); v=int(rng.integers(18,65)); d.point((x,y),fill=(v,v,v+10))
    for x in range(-5,W,15):
        h=int(rng.integers(12,58)); d.rectangle((x,RIVER-h,x+13,RIVER),fill=(9,15,26))
        for y in range(RIVER-h+5,RIVER-3,9):
            if rng.random()<.6: d.rectangle((x+4,y,x+6,y+2),fill=(103,77,40))
    # Palace of Westminster and Elizabeth Tower (stylised).
    d.rectangle((25,680,286,RIVER),fill=(19,20,29),outline=(112,83,43))
    for x in range(30,285,12):
        d.polygon([(x,680),(x+4,665),(x+8,680)],fill=(82,63,40)); d.line((x+4,680,x+4,RIVER),fill=(89,66,37))
        for y in (692,712,731): d.rectangle((x+2,y,x+5,y+8),fill=(166,112,48))
    x=103
    d.rectangle((x-20,574,x+20,RIVER),fill=(34,28,30),outline=(189,137,67),width=2)
    d.polygon([(x-24,574),(x-15,551),(x,510),(x+15,551),(x+24,574)],fill=(44,37,34),outline=(202,149,70))
    d.line((x,510,x,492),fill=(225,171,88),width=2)
    for z in (-15,-9,9,15): d.line((x+z,621,x+z,742),fill=(126,88,45),width=2)
    d.rectangle((x-18,580,x+18,622),outline=(210,158,78),width=2)
    d.ellipse((x-15,585,x+15,615),fill=(250,211,127),outline=(255,235,170),width=2)
    for i in range(12):
        q=i*math.tau/12; d.point((x+12*math.sin(q),600-12*math.cos(q)),fill=(60,40,25))
    d.line((x,600,x,589),fill=(48,34,25),width=2); d.line((x,600,x-3,591),fill=(48,34,25),width=2)
    for y in range(635,739,17): d.rectangle((x-4,y,x+4,y+9),fill=(174,116,48))
    # London Eye: two rims, spokes, capsules, A-frame.
    cx,cy,r=548,631,105
    d.line((cx-46,RIVER,cx,cy,cx+42,RIVER),fill=(124,133,160),width=4)
    for i in range(32):
        q=i*math.tau/32; px=cx+r*math.cos(q); py=cy+r*math.sin(q)
        d.line((cx,cy,px,py),fill=(56,75,112),width=1)
        d.ellipse((px-5,py-3,px+5,py+3),fill=(125,170,220),outline=(185,211,244))
    for rr in (r,r-5): d.ellipse((cx-rr,cy-rr,cx+rr,cy+rr),outline=(105,151,211),width=2)
    d.ellipse((cx-5,cy-5,cx+5,cy+5),fill=(190,215,245))
    d.line((0,RIVER,W,RIVER),fill=(151,116,66),width=2)
    return np.asarray(im).astype(np.float32)

BASE=skyline()

def text_points(text,size,y):
    mask=Image.new('L',(W,H)); d=ImageDraw.Draw(mask); f=font(size)
    while d.textbbox((0,0),text,font=f)[2]>W-55: size-=2; f=font(size)
    l,t,r,b=d.textbbox((0,0),text,font=f); d.text(((W-r-l)/2,y-t),text,font=f,fill=255)
    ys,xs=np.where(np.asarray(mask)>100); idx=rng.choice(len(xs),min(len(xs),12500),replace=False)
    return np.column_stack((xs[idx],ys[idx])).astype(float)

TEXT=np.concatenate([text_points('Happy New Year',77,245),text_points('2027',220,340)])
N=len(TEXT); ORIGIN=np.column_stack((rng.normal(W/2,155,N),rng.normal(340,140,N)))
DRIFT=rng.normal(0,24,(N,2)); PHASE=rng.uniform(0,6.28,N)
DIGITS=[text_points(str(n),120,105) for n in (3,2,1)]

def burst(t,x,y,n,speed,color):
    angle=rng.uniform(0,math.tau,n); rad=speed*rng.uniform(.12,1,n)**.4
    return (t,np.array([x,y]),np.column_stack((np.cos(angle)*rad,np.sin(angle)*rad)),np.array(color),rng.uniform(.55,1,n))
BURSTS=[burst(3.15,360,310,2300,215,GOLD)]
for i in range(10):
    q=i*math.tau/10; BURSTS.append(burst(4.0+i*.075,360+190*math.cos(q),320+145*math.sin(q),280,105,GOLD))
BURSTS += [burst(6.0,90,205,430,105,[255,100,120]),burst(6.2,630,200,430,110,[120,185,255])]

def scatter(layer,p,brightness,color):
    xy=np.rint(p).astype(int); valid=(xy[:,0]>=0)&(xy[:,0]<W)&(xy[:,1]>=0)&(xy[:,1]<RIVER)
    x,y=xy[valid].T; b=np.broadcast_to(brightness,(len(p),))[valid]
    np.add.at(layer,(y,x),b[:,None]*color)

def render(t):
    light=np.zeros_like(BASE)
    if t<3:
        i=min(2,int(t)); p=DIGITS[i]; scatter(light,p,.55+.4*np.sin(np.arange(len(p))*1.7+t*12)**2,GOLD)
    if .5<t<3.15:
        u=(t-.5)/2.65; y=RIVER-435*u; x=360+12*math.sin(u*4)
        k=np.arange(180); p=np.column_stack((x+np.sin(k*2.3+t*8)*k*.09,y+k*.38)); scatter(light,p,np.exp(-k/55)*1.8,GOLD)
        scatter(light,np.array([[x,y]]),12,GOLD)
    for start,center,v,color,weight in BURSTS:
        age=t-start
        if 0<=age<3.1:
            for trail in range(7):
                a=max(0,age-trail*.045); p=center+v*(1-np.exp(-a*.8))/.8+[0,31*a*a]
                scatter(light,p,weight*np.exp(-age*.9)*(1-trail/8)*1.6,color)
    if 5.0<t<12.8:
        u=np.clip((t-5)/1.5,0,1); u=u*u*(3-2*u); p=ORIGIN*(1-u)+TEXT*u
        fall=max(0,t-8.6); p=p+DRIFT*fall+[0,42*fall*fall]; p[:,0]+=np.sin(PHASE+t*3)*.7
        bright=(.5+.5*np.sin(PHASE+t*8)**2)*min(1,(t-5)*2)*np.exp(-fall*.65)
        scatter(light,p,bright,GOLD)
        if fall>0:
            for j in range(1,5): scatter(light,p-[0,j*fall*3],bright*(.55-j*.09),GOLD)
    glow=cv2.GaussianBlur(light,(0,0),2.1)*2.3+cv2.GaussianBlur(light,(0,0),12)*4
    frame=BASE+light+glow
    # Ripple-distorted reflections of skyline and fireworks in the Thames.
    for y in range(RIVER+1,H):
        depth=y-RIVER; sy=max(0,int(RIVER-depth*3.1)); shift=int(7*math.sin(y*.29+t*3)+4*math.sin(y*.77-t*2))
        frame[y]+=np.roll(frame[sy],shift,axis=0)*(.30*np.exp(-depth/105))*(.55+.45*math.sin(y*1.8+t*2)**2)
    return np.clip(frame,0,255).astype(np.uint8)

def main():
    import time
    window = "London New Year 2027 - Esc to exit"
    cv2.namedWindow(window, cv2.WINDOW_NORMAL)
    cv2.resizeWindow(window, 540, 960)
    start = time.perf_counter()
    try:
        while True:
            t = (time.perf_counter() - start) % DURATION
            frame = cv2.cvtColor(render(t), cv2.COLOR_RGB2BGR)
            cv2.imshow(window, frame)
            if cv2.waitKey(1) & 0xff in (27, ord('q')):
                break
            if cv2.getWindowProperty(window, cv2.WND_PROP_VISIBLE) < 1:
                break
    finally:
        cv2.destroyAllWindows()

if __name__ == '__main__':
    main()
