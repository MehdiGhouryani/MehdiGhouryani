"""Render an original, self-contained looping coding-cat GIF."""
from PIL import Image, ImageDraw
from pathlib import Path
import math

W,H,S=480,224,3
OUT_W,OUT_H=720,336
N=120
out=Path("dist"); out.mkdir(exist_ok=True)
def render(i,dark):
    t=2*math.pi*i/N
    bg="#101722" if dark else "#f1f5f7"
    desk="#344358" if dark else "#b5c5ce"
    ink="#0b101a"
    fur="#222b38"; cream="#303d50"; shade="#43546a"
    pink="#645c83"; mint="#77f5bf"; purple="#9b98f4"
    im=Image.new("RGB",(W*S,H*S),bg)
    d=ImageDraw.Draw(im)
    def b(a):return tuple(round(v*S) for v in a)
    def rr(a,r,fill,outline=None,w=2):d.rounded_rectangle(b(a),radius=round(r*S),fill=fill,outline=outline,width=round(w*S))
    def el(a,fill,outline=None,w=2):d.ellipse(b(a),fill=fill,outline=outline,width=round(w*S))
    def line(p,fill,w=2):d.line([b(x) for x in p],fill=fill,width=round(w*S),joint="curve")
    def poly(p,fill):d.polygon([b(x) for x in p],fill=fill)
    # Soft geometric backdrop; tiny twinkling stars, no text.
    el((119,7,351,212),"#1d2c3e" if dark else "#e1e9ef")
    for j,(x,y) in enumerate([(74,62),(389,51),(410,104),(110,28),(345,24)]):
        r=2+2*(.5+.5*math.sin(t*2+j))
        c=mint if j%2==0 else purple
        line([(x-r,y),(x+r,y)],c,1.6);line([(x,y-r),(x,y+r)],c,1.6)
    # Desk and a cup of tea.
    el((86,176,394,201),"#0a121d" if dark else "#d7e1e8")
    rr((75,182,405,193),5,desk)
    rr((103,193,119,209),4,desk);rr((360,193,376,209),4,desk)
    el((309,171,365,183),"#26364a" if dark else "#a8bac6")
    rr((327,147,350,180),6,"#3c777a",ink,1.5)
    d.arc(b((344,152,360,171)),start=-90,end=90,fill=ink,width=round(2*S))
    el((329,148,348,153),"#93634d")
    # A tiny paw-print on the mug.
    el((335,164,343,170),"#92e8c8")
    for dx,dy in ((-4,-3),(0,-5),(4,-3)):
        el((337+dx,162+dy,340+dx,165+dy),"#568d89")
    for j in range(2):
        pts=[(336+j*8+2*math.sin(t*2+k*.4+j),143-k*1.7) for k in range(10)]
        line(pts,"#8299ae" if dark else "#92a4b1",1.1)
    # Curving, softly swishing tail.
    pts=[(155-37*math.sin(k/18*math.pi/2),169-30*math.sin(k/18*math.pi)+7*math.sin(t+k*.10)*k/18) for k in range(19)]
    line(pts,ink,19);line(pts,shade,15)
    x,y=pts[-1];el((x-7,y-7,x+7,y+7),shade)
    # Body and cream chest.
    breath=1.3*math.sin(t*2)
    el((142-breath,112,235+breath,182),fur,ink,2.4)
    el((161-breath*.5,131,219+breath*.5,182),cream)
    bob=1.2*math.sin(t*2)
    cy=87+bob
    # Ears, head and little tufts.
    poly([(140,cy-8),(145,cy-48),(175,cy-26)],ink)
    poly([(144,cy-11),(148,cy-41),(171,cy-25)],fur)
    poly([(149,cy-15),(151,cy-32),(163,cy-23)],pink)
    poly([(204,cy-27),(232,cy-48),(240,cy-6)],ink)
    poly([(209,cy-25),(229,cy-41),(236,cy-10)],fur)
    poly([(218,cy-23),(228,cy-32),(232,cy-16)],pink)
    el((136,cy-34,242,cy+40),fur,ink,2.4)
    d.arc(b((140,cy-31,239,cy+36)),start=192,end=285,fill=shade,width=round(1.6*S))
    el((157,cy+2,221,cy+36),cream)
    for x in (181,190,199):
        line([(x,cy-31),(x,cy-23)],shade,3)
    # Emerald eyes, relaxed confident lids, tiny muzzle.
    blink=min(abs(i/N-.24),abs(i/N-.76))
    openness=.10+.90*min(1,blink/.035)
    gaze=1.6*math.sin(t)
    for j,x in enumerate((165,212)):
        mid=cy-3.5
        if openness<.24:
            line([(x-9,cy-3),(x,cy-1),(x+9,cy-3)],"#86b8ac",1.8)
        else:
            h=7.6*openness
            el((x-10,mid-h,x+10,mid+h),"#0e1722")
            el((x-8.5,mid-h*.85,x+8.5,mid+h*.85),"#9df6ae")
            el((x-5,mid-h*.72,x+5,mid+h*.72),"#4ecf89")
            el((x+gaze-2.5,mid-h*.8,x+gaze+2.5,mid+h*.8),"#101923")
            if openness>.65:el((x+gaze-1.7,mid-h*.62,x+gaze+.6,mid-h*.29),"#f0fff7")
            line([(x-10,mid-h*.65),(x,mid-h*.95),(x+10,mid-h*.55)],fur,1.9)
    poly([(185,cy+8),(193,cy+8),(189,cy+12)],"#9a93b1")
    line([(189,cy+12),(189,cy+16),(184,cy+18),(180,cy+16)],"#9aa9ba",1.25)
    line([(189,cy+16),(194,cy+18),(198,cy+15)],"#9aa9ba",1.25)
    for a in (-1,1):
        x=144 if a==-1 else 234
        for k in range(2):line([(x,cy+10+k*5),(x+a*12,cy+7+k*7)],"#687c92",1.15)
    # Laptop, with a softly glowing screen and animated code strokes.
    rr((215,99,310,164),8,ink)
    rr((219,103,306,160),5,"#16283c")
    rr((224,108,301,111),1,"#2a4357")
    for x in (228,232,236):el((x,108,x+2,110),"#7dd8c2")
    for j,(length,color) in enumerate([(43,mint),(61,purple),(32,"#ffd18c"),(51,mint),(39,purple)]):
        yy=116+j*7
        end=length*(.65+.35*(.5+.5*math.sin(t*2+j*1.5)))
        rr((230,yy,230+end,yy+3),1.5,color)
    if i%24<12:rr((230+39,145,232+39,151),1,mint)
    el((296,106,299,109),"#a5b9d1")
    rr((205,163,318,177),5,"#50657d",ink,1.6)
    rr((241,166,282,170),2,"#7792ad")
    # Alternating typing paws, in front of keyboard.
    for j,x in enumerate((211,235)):
        y=162+2.8*math.sin(t*8+j*math.pi)
        el((x-9,y-7,x+10,y+6),cream,ink,1.5)
        line([(x+2,y+1),(x+2,y+4)],shade,1)
    # Small terminal status glyph, with a gentle pulse instead of floating hearts.
    pulse=.5+.5*math.sin(t*2)
    status="#77f5bf" if pulse>.3 else "#4b9f90"
    line([(267,65),(273,71),(267,77)],status,2)
    line([(278,77),(289,77)],status,2)
    return im.resize((OUT_W,OUT_H),Image.Resampling.LANCZOS)

for dark in (False,True):
    frames=[render(i,dark) for i in range(N)]
    # A shared palette avoids distracting color flicker.
    atlas=Image.new("RGB",(OUT_W,OUT_H*12))
    for j in range(12):atlas.paste(frames[j*10],(0,j*OUT_H))
    palette=atlas.quantize(colors=256,method=Image.Quantize.MEDIANCUT)
    frames=[f.quantize(palette=palette,dither=Image.Dither.NONE) for f in frames]
    path=out/("coding-cat-dark.gif" if dark else "coding-cat.gif")
    frames[0].save(path,save_all=True,append_images=frames[1:],duration=50,loop=0,optimize=True,disposal=1)
    with Image.open(path) as im:
        assert im.is_animated and im.n_frames>=110 and im.size==(OUT_W,OUT_H)
        assert im.info.get("loop")==0
        assert path.stat().st_size<3_000_000
        im.seek(0); first=im.convert("RGB").tobytes()
        im.seek(25); assert first!=im.convert("RGB").tobytes()
        print(path,im.size,im.n_frames,"frames; verified motion; bytes",path.stat().st_size)
