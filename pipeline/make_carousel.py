"""Carrossel próprio do Clipe Milk (1080x1350), mesmo visual do make_story.py.
uso: python3 make_carousel.py spec.json  -> spec: {"outdir":..., "streamer":..., "fonte":..., "slides":[{"kicker","big","emoji","sub"}]}"""
import json, sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H = 1080, 1350
HERE = os.path.dirname(os.path.abspath(__file__))
FB="/usr/share/fonts/opentype/inter/Inter-Black.otf"; FBo="/usr/share/fonts/opentype/inter/Inter-Bold.otf"; FS="/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"; FE="/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
PINK,YEL,WH,PUR=(255,64,160),(255,214,0),(255,255,255),(120,40,200)
spec=json.load(open(sys.argv[1])); os.makedirs(spec["outdir"],exist_ok=True)
def f(p,n): return ImageFont.truetype(p,n)
def glow(r,c):
    g=Image.new("RGBA",(r*4,r*4),(0,0,0,0)); ImageDraw.Draw(g).ellipse((r,r,3*r,3*r),fill=c+(85,)); return g.filter(ImageFilter.GaussianBlur(r//2))
def lines(text,font,maxw,d):
    out,cur=[],[]
    for w in text.split():
        t=" ".join(x.strip("*") for x in cur+[w])
        if d.textlength(t,font=font)<=maxw or not cur: cur.append(w)
        else: out.append(cur); cur=[w]
    if cur: out.append(cur)
    return out
n=len(spec["slides"])
for i,s in enumerate(spec["slides"],1):
    im=Image.new("RGB",(W,H),(8,4,18)); d=ImageDraw.Draw(im)
    for y in range(H):
        k=y/H; d.line([(0,y),(W,y)],fill=(int(18+30*(1-k)),int(6+4*k),int(38+20*(1-k))))
    im=im.convert("RGBA"); im.alpha_composite(glow(300,PINK),(-500,-300)); im.alpha_composite(glow(260,PUR),(300,650))
    d=ImageDraw.Draw(im)
    av=os.path.join(HERE,"assets","avatar_clipemilk.png")
    if os.path.exists(av): im.alpha_composite(Image.open(av).convert("RGBA").resize((84,84)),(48,44))
    d.text((150,50),"Clipe Milk",font=f(FBo,36),fill=WH); d.text((150,92),"@clipemilk",font=f(FS,28),fill=(170,160,200))
    d.text((W-130,62),f"{i}/{n}",font=f(FBo,34),fill=(200,190,230))
    # bloco central
    blk=Image.new("RGBA",(W,1000),(0,0,0,0)); bd=ImageDraw.Draw(blk); y=0
    if s.get("emoji"):
        e=Image.new("RGBA",(160,160),(0,0,0,0)); ImageDraw.Draw(e).text((10,10),s["emoji"],font=f(FE,109),embedded_color=True)
        blk.alpha_composite(e.resize((240,240),Image.LANCZOS),((W-240)//2,y)); y+=260
    if s.get("kicker"):
        kf=f(FBo,36); kt=s["kicker"].upper(); tw=bd.textlength(kt,font=kf)
        bd.rounded_rectangle(((W-tw)/2-26,y,(W+tw)/2+26,y+64),32,fill=PINK); bd.text(((W-tw)/2,y+11),kt,font=kf,fill=WH); y+=96
    big=s.get("big",""); size=100 if len(big)<=22 else 84 if len(big)<=40 else 70; bf=f(FB,size); hl=[False]
    for ln in lines(big,bf,960,bd):
        plain=" ".join(w.strip("*") for w in ln); x=(W-bd.textlength(plain,font=bf))/2
        for w in ln:
            if w.startswith("*"): hl[0]=True
            col=YEL if hl[0] else WH
            if w.endswith("*"): hl[0]=False
            ww=w.strip("*")+" "; bd.text((x,y),ww,font=bf,fill=col,stroke_width=5,stroke_fill=(10,0,25)); x+=bd.textlength(ww,font=bf)
        y+=int(size*1.12)
    if s.get("sub"):
        sf=f(FS,44)
        for ln in lines(s["sub"],sf,900,bd):
            p=" ".join(ln); bd.text(((W-bd.textlength(p,font=sf))/2,y+18),p,font=sf,fill=(225,215,245)); y+=58
    blk=blk.crop((0,0,W,y+40)); im.alpha_composite(blk,(0,(H-blk.height)//2+20))
    ft=f"Baseado na live de {spec['streamer']} · {spec['fonte']}"; ff=f(FS,28)
    d.text(((W-d.textlength(ft,font=ff))/2,H-80),ft,font=ff,fill=(190,180,215))
    if i<n: d.text((W-200,H-150),"arrasta →",font=f(FBo,34),fill=PINK)
    im.convert("RGB").save(os.path.join(spec["outdir"],f"slide_{i}.jpg"),quality=93)
print("ok",n)
