import math, subprocess, sys, os, json, random, re
from PIL import Image, ImageDraw, ImageFont, ImageFilter
# Generic vertical short (1080x1920) generator. Mascot = บ่าวอ้น. Usage:
#   short_kit.py <spec.json> timing|render|mux|still <t>
# spec: {"slug","look","lines":[{"t":text,"s":scene,"c":caption}]}; voice mp3 at B/<slug>/voice.mp3
W,H,FPS=1080,1920,30
F="/usr/share/fonts/opentype/tlwg/Loma-Bold.otf"
_fc={}
def font(s):
    s=max(8,int(s))
    if s not in _fc: _fc[s]=ImageFont.truetype(F,s,layout_engine=ImageFont.Layout.RAQM)
    return _fc[s]
B="/home/claude/build_k"
BLK=(20,16,28); WHITE=(255,255,255); YEL=(255,214,0); RED=(232,50,60); SKIN=(255,214,170)
LOOKS={
 "pastel":dict(bg=((255,205,230),(180,222,255)),pat="clouds",fill=WHITE,stroke=(110,70,160),acc=(255,120,170),acc2=(120,210,190),fx="shadow",bar=(255,120,170)),
 "papercut":dict(bg=((50,160,140),(250,215,130)),pat="waves",fill=(255,248,225),stroke=(20,90,80),acc=(240,110,70),acc2=(40,120,110),fx="shadow",bar=(240,110,70)),
 "sticker":dict(bg=((255,243,170),(255,214,120)),pat="doodle",fill=BLK,stroke=WHITE,acc=(255,90,120),acc2=(60,160,250),fx="outline",bar=(255,90,120)),
 "anime":dict(bg=((235,50,140),(40,200,210)),pat="rays",fill=WHITE,stroke=(120,20,90),acc=(255,230,80),acc2=(255,255,255),fx="none",bar=(255,230,80)),
 "comic":dict(bg=((255,225,60),(255,170,40)),pat="halftone",fill=WHITE,stroke=BLK,acc=(230,40,50),acc2=(40,120,230),fx="outline_blk",bar=(230,40,50)),
 "neon":dict(bg=((14,10,40),(50,10,70)),pat="grid",fill=(120,255,250),stroke=(255,40,160),acc=(255,60,170),acc2=(80,255,240),fx="glow",bar=(80,255,240)),
 "retro":dict(bg=((240,190,60),(215,80,50)),pat="retro",fill=(255,244,214),stroke=(110,25,20),acc=(30,130,140),acc2=(255,244,214),fx="shadow",bar=(30,130,140)),
}
# ---------- helpers
def tw(d,s,f): return d.textlength(s,font=f)
def text_c(d,cx,y,s,size,fill=WHITE,stroke=8,sc=BLK,maxw=980):
    f=font(size)
    while tw(d,s,f)>maxw and size>24: size-=3; f=font(size)
    w=tw(d,s,f); d.text((cx-w/2,y),s,font=f,fill=fill,stroke_width=stroke,stroke_fill=sc)
def pop(t,start=0.0,dur=0.3):
    u=(t-start)/dur
    if u<=0: return 0
    if u>=1: return 1
    return u+0.35*math.sin(u*math.pi)
def spr(w,h,fn):
    S=2; im=Image.new("RGBA",(w*S,h*S)); d=ImageDraw.Draw(im)
    fn(d,lambda *v:[x*S for x in v],S); return im.resize((w,h),Image.LANCZOS)
def sclim(im,f): return im.resize((max(1,int(im.width*f)),max(1,int(im.height*f))),Image.LANCZOS)
def rot(im,a): return im.rotate(a,resample=Image.BICUBIC,expand=True)
# ---------- icons (400x400)
def o(S,w=5): return dict(outline=BLK,width=w*S)
def _cup(d,s,S):
    d.polygon(s(110,130,290,130,265,360,135,360),fill=(205,238,255),outline=BLK); d.polygon(s(122,200,278,200,262,352,138,352),fill=(250,170,40))
    d.line(s(110,130,290,130,265,360,135,360,110,130),fill=BLK,width=5*S); d.line(s(235,30,205,270),fill=(235,50,60),width=18*S); d.line(s(230,50,222,110),fill=WHITE,width=10*S)
def _jar(d,s,S):
    d.ellipse(s(90,120,310,380),fill=(205,140,70),**o(S)); d.rectangle(s(150,70,250,140),fill=(205,140,70),**o(S)); d.ellipse(s(135,50,265,100),fill=WHITE,**o(S))
    d.arc(s(130,200,270,320),20,160,fill=(130,80,30),width=8*S)
def _grass(d,s,S):
    for x,h,l in [(150,60,-30),(200,20,0),(250,60,30),(110,110,-50),(290,110,50)]:
        d.polygon(s(x,380,x+l*0.6-12,h+60,x+l,h,x+l*0.6+12,h+60,x+14,380),fill=(90,190,70),outline=BLK)
def _pencil(d,s,S):
    d.rectangle(s(160,70,240,300),fill=(250,205,40),**o(S)); d.polygon(s(160,300,240,300,200,375),fill=(235,195,140),outline=BLK); d.polygon(s(188,345,212,345,200,375),fill=BLK)
    d.rectangle(s(160,40,240,80),fill=(120,130,150),**o(S)); d.rectangle(s(160,10,240,45),fill=(250,140,170),**o(S)); d.line(s(200,70,200,300),fill=(200,160,20),width=4*S)
def _pstraw(d,s,S):
    for k in range(9):
        a=(90+k*30,40+k*38); b=(a[0]+30,a[1]+38); c=(235,50,60) if k%2==0 else WHITE
        d.polygon(s(a[0]-16,a[1],a[0]+16,a[1],b[0]+16,b[1],b[0]-16,b[1]),fill=c,outline=BLK)
def _umb(d,s,S,col=(235,60,90)):
    d.chord(s(20,50,380,330),180,360,fill=col,outline=BLK,width=5*S)
    for x in (110,200,290): d.line(s(200,50,x,190),fill=BLK,width=3*S)
    d.line(s(200,190,200,330),fill=BLK,width=9*S); d.arc(s(200,300,250,370),0,180,fill=BLK,width=9*S)
def _sun(d,s,S):
    for k in range(12):
        a=k*math.pi/6; d.line(s(200+110*math.cos(a),200+110*math.sin(a),200+180*math.cos(a),200+180*math.sin(a)),fill=(255,180,20),width=14*S)
    d.ellipse(s(90,90,310,310),fill=(255,214,40),**o(S))
def _drop(d,s,S):
    for x,y in [(110,80),(250,60),(180,200),(300,230),(90,250)]:
        d.polygon(s(x,y,x+22,y+50,x-22,y+50),fill=(90,170,255),outline=BLK); d.ellipse(s(x-22,y+30,x+22,y+74),fill=(90,170,255),outline=BLK,width=3*S)
def _elev(d,s,S):
    d.rectangle(s(80,10,320,390),outline=BLK,width=7*S); d.line(s(200,10,200,140),fill=BLK,width=8*S)
    d.rectangle(s(120,140,280,330),fill=(185,195,210),**o(S)); d.line(s(200,140,200,330),fill=BLK,width=4*S); d.ellipse(s(180,100,220,140),fill=(250,205,40),**o(S))
def _scissors(d,s,S):
    d.line(s(120,320,280,60),fill=(170,175,190),width=18*S); d.line(s(280,320,120,60),fill=(140,145,160),width=18*S)
    d.ellipse(s(70,300,160,390),outline=(230,60,60),width=14*S); d.ellipse(s(240,300,330,390),outline=(230,60,60),width=14*S)
def _bean(d,s,S):
    d.ellipse(s(80,110,320,300),fill=(120,70,40),**o(S)); d.arc(s(110,140,290,280),200,340,fill=(80,40,20),width=7*S)
    d.ellipse(s(150,60,250,150),fill=(120,70,40),**o(S))
def _bar(d,s,S):
    d.rectangle(s(110,60,290,350),fill=(110,60,35),**o(S))
    for r in range(4):
        for c in range(2): d.rectangle(s(125+c*80,75+r*68,195+c*80,125+r*68),fill=(140,80,45),outline=(80,40,20),width=3*S)
    d.polygon(s(110,300,290,300,290,350,110,350),fill=(225,225,235),outline=BLK)
def _mug(d,s,S):
    d.rectangle(s(90,150,270,340),fill=WHITE,**o(S)); d.arc(s(230,190,340,300),270,90,fill=BLK,width=10*S); d.ellipse(s(90,130,270,180),fill=(80,45,25),**o(S))
    for x in (140,190,240): d.arc(s(x-20,30,x+20,110),90,270,fill=(220,220,230),width=8*S)
def _goat(d,s,S):
    for x in (120,170,240,290): d.line(s(x,270,x,370),fill=BLK,width=12*S)
    d.ellipse(s(80,170,320,300),fill=WHITE,**o(S)); d.ellipse(s(250,100,350,200),fill=WHITE,**o(S)); d.polygon(s(300,110,340,40,330,120),fill=(200,180,120),outline=BLK)
    d.ellipse(s(300,130,318,148),fill=BLK); d.polygon(s(330,170,360,190,330,205),fill=(230,200,190),outline=BLK); d.line(s(80,200,40,170),fill=BLK,width=8*S)
def _cherry(d,s,S):
    d.line(s(200,40,150,250),fill=(60,130,50),width=8*S); d.line(s(200,40,260,230),fill=(60,130,50),width=8*S); d.ellipse(s(210,40,300,90),fill=(80,180,70),**o(S))
    d.ellipse(s(90,240,210,360),fill=(220,30,50),**o(S)); d.ellipse(s(200,220,320,340),fill=(220,30,50),**o(S)); d.ellipse(s(115,265,140,295),fill=WHITE)
def _cone(d,s,S):
    d.polygon(s(120,210,280,210,200,390),fill=(225,175,95),outline=BLK)
    for k in range(4): d.line(s(130+k*30,214,200-20+k*13,370),fill=(170,120,50),width=4*S); d.line(s(270-k*30,214,200+20-k*13,370),fill=(170,120,50),width=4*S)
    d.ellipse(s(110,110,290,250),fill=(250,150,190),**o(S)); d.ellipse(s(130,40,270,160),fill=(255,250,235),**o(S)); d.ellipse(s(185,10,215,40),fill=(220,30,50),**o(S))
def _waffle(d,s,S):
    d.ellipse(s(40,40,360,360),fill=(225,175,95),**o(S))
    for k in range(1,6): d.line(s(40+k*53,70,40+k*53,330),fill=(170,120,50),width=5*S); d.line(s(70,40+k*53,330,40+k*53),fill=(170,120,50),width=5*S)
def _glasses(d,s,S):
    d.ellipse(s(30,130,190,290),fill=(210,238,255),outline=BLK,width=10*S); d.ellipse(s(210,130,370,290),fill=(210,238,255),outline=BLK,width=10*S)
    d.arc(s(170,150,230,210),200,340,fill=BLK,width=9*S); d.line(s(30,170,6,120),fill=BLK,width=9*S); d.line(s(370,170,394,120),fill=BLK,width=9*S); d.arc(s(50,150,110,200),200,260,fill=WHITE,width=8*S)
def _book(d,s,S):
    d.polygon(s(30,110,200,150,200,350,30,310),fill=(250,245,225),**o(S)); d.polygon(s(370,110,200,150,200,350,370,310),fill=(250,245,225),**o(S))
    for k in range(5): d.line(s(60,150+k*30,170,180+k*30),fill=(140,140,150),width=5*S); d.line(s(340,150+k*30,230,180+k*30),fill=(140,140,150),width=5*S)
def _rock(d,s,S):
    d.polygon(s(60,300,90,160,190,90,300,130,350,250,290,340,140,350),fill=(70,72,82),**o(S)); d.polygon(s(120,170,190,120,230,160,150,200),fill=(110,114,128))
def _clay(d,s,S):
    d.ellipse(s(40,170,230,350),fill=(170,110,70),**o(S)); d.ellipse(s(160,130,360,340),fill=(170,110,70),**o(S)); d.ellipse(s(70,200,330,330),fill=(170,110,70)); d.arc(s(80,200,160,280),200,260,fill=(210,160,120),width=8*S)
def _tower(d,s,S):
    d.rectangle(s(120,40,280,390),fill=(120,150,200),**o(S))
    for r in range(8):
        for c in range(3): d.rectangle(s(140+c*48,64+r*42,170+c*48,92+r*42),fill=(255,236,120),outline=BLK,width=2*S)
def _bulb(d,s,S):
    d.ellipse(s(100,40,300,250),fill=(255,236,90),**o(S)); d.rectangle(s(155,245,245,330),fill=(150,150,160),**o(S)); d.polygon(s(170,330,230,330,200,370),fill=BLK)
def _star(d,s,S):
    pts=[]
    for k in range(10):
        a=math.radians(-90+k*36); r=170 if k%2==0 else 75; pts+=[200+r*math.cos(a),210+r*math.sin(a)]
    d.polygon(s(*pts),fill=(255,214,40),outline=BLK)
def _person(d,s,S,col=(70,100,200)):
    d.ellipse(s(140,20,260,140),fill=SKIN,**o(S)); d.rounded_rectangle(s(120,145,280,290),radius=40*S,fill=col,**o(S))
    d.rectangle(s(135,285,185,385),fill=(40,40,70)); d.rectangle(s(215,285,265,385),fill=(40,40,70)); d.ellipse(s(172,70,188,90),fill=BLK); d.ellipse(s(212,70,228,90),fill=BLK)
def _crown(d,s,S):
    d.polygon(s(70,300,50,120,140,210,200,90,260,210,350,120,330,300),fill=(255,205,40),**o(S))
    for x in (50,200,350): d.ellipse(s(x-20,(100 if x==200 else 100)-10,x+20,(100 if x==200 else 100)+30),fill=RED,outline=BLK,width=3*S)
def _host(d,s,S):
    d.rounded_rectangle(s(90,250,310,390),radius=50*S,fill=(240,120,40),**o(S)); d.text(s(165,290),"อ้น",font=font(56*S),fill=WHITE)
    d.ellipse(s(70,40,330,280),fill=SKIN,**o(S)); d.chord(s(64,20,336,190),180,360,fill=(30,110,200),outline=BLK,width=5*S); d.rectangle(s(220,100,380,130),fill=(30,110,200),**o(S))
    for x in (150,250): d.ellipse(s(x-18,160,x+18,200),fill=BLK); d.ellipse(s(x-7,166,x+5,180),fill=WHITE)
    d.arc(s(140,190,260,255),20,160,fill=BLK,width=7*S); d.ellipse(s(88,200,128,228),fill=(250,150,150)); d.ellipse(s(272,200,312,228),fill=(250,150,150))
def _wifi(d,s,S):
    for r in (60,120,180): d.arc(s(200-r,300-r,200+r,300+r),225,315,fill=BLK,width=26*S); d.arc(s(200-r,300-r,200+r,300+r),225,315,fill=(60,140,250),width=16*S)
    d.ellipse(s(175,275,225,325),fill=(60,140,250),**o(S))
def _phone(d,s,S):
    d.rounded_rectangle(s(120,20,280,380),radius=34*S,fill=(40,44,60),**o(S)); d.rounded_rectangle(s(135,55,265,335),radius=12*S,fill=(150,215,255)); d.ellipse(s(185,342,215,372),fill=(90,94,110))
def _face(d,s,S):
    d.ellipse(s(40,40,360,360),fill=(255,214,40),**o(S)); d.ellipse(s(120,130,160,190),fill=BLK); d.ellipse(s(240,130,280,190),fill=BLK); d.arc(s(110,170,290,310),20,160,fill=BLK,width=14*S)
def _corn(d,s,S):
    d.ellipse(s(120,30,280,380),fill=(255,210,50),**o(S))
    for r in range(7):
        for c in range(3): d.ellipse(s(150+c*38,60+r*44,178+c*38,90+r*44),fill=(240,170,20))
    d.polygon(s(120,380,200,200,60,260),fill=(90,180,70),outline=BLK); d.polygon(s(280,380,200,200,340,260),fill=(70,160,60),outline=BLK)
def _popcorn(d,s,S):
    for x,y in [(110,110),(190,70),(270,110),(150,170),(240,165),(200,120)]: d.ellipse(s(x-55,y-45,x+55,y+45),fill=(255,248,225),**o(S))
    d.polygon(s(80,200,320,200,285,380,115,380),fill=RED,outline=BLK)
    for x in (140,200,260): d.line(s(x,205,x-10 if x<200 else x+10 if x>200 else x,378),fill=WHITE,width=14*S)
def _ac(d,s,S):
    d.rounded_rectangle(s(30,80,370,230),radius=30*S,fill=(235,240,250),**o(S)); d.line(s(60,205,340,205),fill=(150,160,180),width=8*S)
    for x in (110,200,290): d.line(s(x,250,x-20,330),fill=(120,190,255),width=10*S); d.ellipse(s(x-40,330,x-6,352),fill=(120,190,255))
def _light(d,s,S):
    d.rounded_rectangle(s(120,20,280,380),radius=40*S,fill=(40,44,56),**o(S))
    for y,c in ((90,(235,50,60)),(200,(255,200,40)),(310,(60,200,90))): d.ellipse(s(150,y-45,250,y+45),fill=c,outline=BLK,width=4*S)
def _shades(d,s,S):
    d.rounded_rectangle(s(30,110,190,250),radius=50*S,fill=(30,30,40),**o(S)); d.rounded_rectangle(s(210,110,370,250),radius=50*S,fill=(30,30,40),**o(S))
    d.arc(s(170,110,230,170),200,340,fill=BLK,width=10*S); d.line(s(30,140,6,110),fill=BLK,width=10*S); d.line(s(370,140,394,110),fill=BLK,width=10*S); d.arc(s(50,130,110,190),200,260,fill=(120,120,140),width=8*S)
def _brush(d,s,S):
    d.rounded_rectangle(s(60,260,340,330),radius=30*S,fill=(60,170,240),**o(S)); d.rectangle(s(250,200,340,265),fill=WHITE,**o(S))
    for x in range(255,340,14): d.line(s(x,140,x,205),fill=(70,120,230),width=9*S)
def _watch(d,s,S):
    d.rectangle(s(150,10,250,120),fill=(140,90,50),**o(S)); d.rectangle(s(150,280,250,390),fill=(140,90,50),**o(S))
    d.ellipse(s(80,100,320,300),fill=WHITE,**o(S)); d.line(s(200,200,200,135),fill=BLK,width=10*S); d.line(s(200,200,250,220),fill=RED,width=8*S)
def _snow(d,s,S):
    for k in range(6):
        a=k*math.pi/3; d.line(s(200,200,200+160*math.cos(a),200+160*math.sin(a)),fill=(120,200,255),width=14*S)
    d.ellipse(s(170,170,230,230),fill=(210,240,255),**o(S,3))
def _paper(d,s,S):
    for k in range(4): d.rectangle(s(90+k*12,50+k*14,290+k*12,330+k*14),fill=WHITE,**o(S,4))
    for y in (120,160,200): d.line(s(130,y,300,y),fill=(150,150,160),width=6*S)
def _train(d,s,S):
    d.rounded_rectangle(s(50,120,350,300),radius=26*S,fill=(60,110,200),**o(S)); d.rectangle(s(70,150,180,230),fill=(210,235,255)); d.rectangle(s(200,150,330,230),fill=(210,235,255))
    for x in (110,200,290): d.ellipse(s(x-28,280,x+28,336),fill=(50,50,60),**o(S,4))
def _stick(d,s,S):
    d.polygon(s(60,330,90,360,340,90,310,60),fill=(150,100,55),outline=BLK); d.polygon(s(310,60,340,90,375,70,330,30),fill=(120,200,70),outline=BLK)
def _bottle(d,s,S):
    d.rounded_rectangle(s(120,120,280,385),radius=36*S,fill=(215,45,40),**o(S)); d.rectangle(s(160,60,240,125),fill=(215,45,40),**o(S)); d.rectangle(s(152,25,248,65),fill=WHITE,**o(S))
    d.rounded_rectangle(s(140,200,260,310),radius=16*S,fill=(255,244,214),**o(S,3)); d.ellipse(s(172,228,228,284),fill=(235,70,50),**o(S,3))
def _tomato(d,s,S):
    d.ellipse(s(50,110,350,370),fill=(232,55,45),**o(S)); d.polygon(s(200,140,130,90,190,100,200,45,215,100,275,90),fill=(70,160,60),outline=BLK); d.ellipse(s(95,165,145,215),fill=(255,150,140))
def _fish(d,s,S):
    d.ellipse(s(40,120,300,280),fill=(120,170,215),**o(S)); d.polygon(s(285,200,385,110,370,200,385,290),fill=(120,170,215),outline=BLK); d.ellipse(s(90,160,125,195),fill=WHITE,**o(S,3)); d.ellipse(s(100,170,118,188),fill=BLK); d.arc(s(130,150,210,250),290,70,fill=BLK,width=6*S)
def _carrot(d,s,S,col=(250,135,30)):
    for x in (150,200,250): d.ellipse(s(x-28,15,x+28,135),fill=(80,175,60),**o(S))
    d.polygon(s(120,120,280,120,205,390),fill=col,outline=BLK); d.line(s(120,120,280,120,205,390,120,120),fill=BLK,width=5*S)
    for y,x in ((175,150),(235,215),(300,185)): d.line(s(x,y,x+40,y+6),fill=BLK,width=5*S)
def _bubble(d,s,S):
    d.rounded_rectangle(s(30,60,370,340),radius=24*S,fill=(190,225,250),**o(S))
    for r in range(3):
        for c in range(4):
            x,y=80+c*80,110+r*90; d.ellipse(s(x-33,y-33,x+33,y+33),fill=(235,248,255),outline=(70,120,180),width=4*S); d.arc(s(x-20,y-20,x+10,y+10),180,270,fill=WHITE,width=7*S)
def _barcode(d,s,S):
    d.rounded_rectangle(s(30,70,370,330),radius=20*S,fill=WHITE,**o(S)); x=62
    for w,g in [(10,8),(5,6),(16,8),(5,5),(8,10),(14,6),(5,8),(10,6),(18,8),(5,6),(8,8),(12,6),(6,8),(10,0)]:
        d.rectangle(s(x,100,x+w,280),fill=BLK); x+=w+g
def _stairs(d,s,S):
    for k in range(6): d.rectangle(s(40+k*55,330-k*50,110+k*55,370-k*50),fill=(160,170,190),**o(S,4))
    d.line(s(40,250,330,0),fill=(230,60,60),width=18*S); d.line(s(330,0,385,0),fill=(230,60,60),width=18*S)
def _suitcase(d,s,S):
    d.line(s(150,110,150,30,250,30,250,110),fill=BLK,width=14*S); d.rounded_rectangle(s(80,100,320,345),radius=34*S,fill=(40,150,200),**o(S))
    for x in (140,200,260): d.line(s(x,130,x,315),fill=(20,100,150),width=12*S)
    for x in (125,275): d.ellipse(s(x-28,340,x+28,396),fill=(50,50,60),**o(S,4))
def _keyboard(d,s,S):
    d.rounded_rectangle(s(15,90,385,310),radius=22*S,fill=(60,66,90),**o(S))
    for r,row in enumerate(["QWERTY","ASDFGH","ZXCVBN"]):
        for c,ch in enumerate(row):
            x,y=34+c*55+r*13,108+r*65; d.rounded_rectangle(s(x,y,x+48,y+52),radius=9*S,fill=WHITE,outline=BLK,width=3*S); d.text(s(x+11,y+8),ch,font=font(32*S),fill=BLK)
def _balloon(d,s,S):
    for x,y,c in ((135,150,(235,60,70)),(270,130,(60,140,240)),(200,95,(255,200,40))):
        d.line(s(x,y+80,200,390),fill=BLK,width=3*S); d.ellipse(s(x-70,y-85,x+70,y+85),fill=c,**o(S)); d.ellipse(s(x-42,y-55,x-14,y-15),fill=WHITE)
def _chopsticks(d,s,S):
    for a,b in (((70,20),(195,380)),((330,20),(215,380))):
        d.line(s(*a,*b),fill=BLK,width=30*S); d.line(s(*a,*b),fill=(190,125,65),width=20*S)
def _yoyo(d,s,S):
    d.line(s(200,0,200,170),fill=BLK,width=8*S); d.ellipse(s(70,120,330,380),fill=(230,50,60),**o(S)); d.ellipse(s(125,175,275,325),fill=(255,214,40),**o(S)); d.ellipse(s(175,225,225,275),fill=WHITE,**o(S))
def _moon(d,s,S):
    d.ellipse(s(40,40,360,360),fill=(255,236,150),**o(S))
    for x,y,r in ((130,130,40),(255,170,28),(170,265,52),(285,275,22)): d.ellipse(s(x-r,y-r,x+r,y+r),fill=(225,200,110),**o(S,3))
def _mallow(d,s,S):
    for x,y,c in ((140,250,(255,250,250)),(270,265,(255,190,215)),(200,130,(255,250,250))):
        d.rounded_rectangle(s(x-75,y-65,x+75,y+70),radius=34*S,fill=c,**o(S)); d.ellipse(s(x-75,y-90,x+75,y-35),fill=c,**o(S))
        d.ellipse(s(x-28,y,x-12,y+18),fill=BLK); d.ellipse(s(x+12,y,x+28,y+18),fill=BLK); d.arc(s(x-14,y+10,x+14,y+34),20,160,fill=BLK,width=5*S)
def _donut(d,s,S):
    d.ellipse(s(30,50,370,370),fill=(220,160,90),**o(S)); d.ellipse(s(55,60,345,335),fill=(255,125,170),**o(S)); d.ellipse(s(145,150,255,255),fill=(0,0,0,0),outline=BLK,width=6*S)
    for k,(x,y) in enumerate(((100,130),(160,95),(250,100),(300,160),(290,260),(220,300),(130,285),(90,210))): d.line(s(x,y,x+22,y+(12 if k%2 else -12)),fill=((255,214,0),(80,190,255),WHITE)[k%3],width=10*S)
def _brick(d,s,S):
    for x0,y0,c in ((40,240,(225,45,45)),(120,135,(255,205,0)),(70,30,(40,120,220))):
        for k in range(3): d.rounded_rectangle(s(x0+18+k*72,y0,x0+68+k*72,y0+35),radius=8*S,fill=c,**o(S,4))
        d.rectangle(s(x0,y0+30,x0+230,y0+125),fill=c,**o(S))
def _mirror(d,s,S):
    d.rectangle(s(178,280,222,385),fill=(190,130,70),**o(S)); d.ellipse(s(70,15,330,300),fill=(235,175,60),**o(S)); d.ellipse(s(100,45,300,270),fill=(200,235,255),**o(S))
    d.line(s(140,120,190,80),fill=WHITE,width=18*S); d.line(s(150,175,240,95),fill=WHITE,width=10*S)
def _kiwi(d,s,S):
    d.ellipse(s(40,50,360,350),fill=(150,105,60),**o(S)); d.ellipse(s(65,75,335,325),fill=(150,200,60),**o(S,3)); d.ellipse(s(155,160,245,240),fill=(245,245,200))
    for k in range(16):
        a=k*math.pi/8; x,y=200+85*math.cos(a),200+72*math.sin(a); d.ellipse(s(x-8,y-8,x+8,y+8),fill=BLK)
def _fork(d,s,S):
    for x in (135,178,222,265): d.rounded_rectangle(s(x-13,15,x+13,160),radius=12*S,fill=(195,205,220),**o(S,4))
    d.rounded_rectangle(s(122,130,278,210),radius=36*S,fill=(195,205,220),**o(S,4)); d.rounded_rectangle(s(178,195,222,385),radius=20*S,fill=(195,205,220),**o(S,4))
def _sushi(d,s,S):
    d.rounded_rectangle(s(50,200,350,330),radius=60*S,fill=WHITE,**o(S)); d.rounded_rectangle(s(35,120,365,235),radius=55*S,fill=(250,120,80),**o(S))
    for x in (100,160,220,280): d.line(s(x,135,x-30,215),fill=(255,200,180),width=10*S)
    d.rectangle(s(175,118,225,332),fill=(30,70,50),**o(S,4))
def _sax(d,s,S):
    g=(245,190,40)
    d.line(s(150,40,230,60,230,260,215,320,170,345,120,330,100,280),fill=BLK,width=66*S,joint="curve"); d.line(s(150,40,230,60,230,260,215,320,170,345,120,330,100,280),fill=g,width=52*S,joint="curve")
    d.polygon(s(55,190,145,190,130,295,72,295),fill=g,outline=BLK); d.ellipse(s(50,165,150,215),fill=(120,85,20),**o(S))
    for y in (110,155,200,245): d.ellipse(s(215,y-12,245,y+18),fill=WHITE,**o(S,3))
def _bag(d,s,S):
    d.arc(s(100,40,190,190),180,360,fill=BLK,width=20*S); d.arc(s(210,40,300,190),180,360,fill=BLK,width=20*S)
    d.polygon(s(75,115,325,115,345,375,55,375),fill=(215,235,250),outline=BLK); d.line(s(75,115,325,115,345,375,55,375,75,115),fill=BLK,width=5*S); d.line(s(130,160,115,340),fill=WHITE,width=14*S)
def _chess(d,s,S):
    d.rectangle(s(183,20,217,110),fill=(70,60,90),**o(S)); d.rectangle(s(150,45,250,75),fill=(70,60,90),**o(S))
    d.polygon(s(125,120,275,120,240,300,160,300),fill=(70,60,90),outline=BLK); d.rounded_rectangle(s(110,105,290,145),radius=18*S,fill=(100,85,130),**o(S)); d.rounded_rectangle(s(95,295,305,375),radius=24*S,fill=(100,85,130),**o(S))
def _tree(d,s,S):
    d.rectangle(s(175,230,225,385),fill=(150,100,55),**o(S))
    for x,y,r in ((125,200,75),(275,200,75),(200,120,100),(200,210,75)): d.ellipse(s(x-r,y-r,x+r,y+r),fill=(70,175,75),**o(S))
    for x,y,r in ((125,200,70),(275,200,70),(200,120,95),(200,210,70)): d.ellipse(s(x-r,y-r,x+r,y+r),fill=(70,175,75))
ICONS={"mallow":_mallow,"donut":_donut,"brick":_brick,"mirror":_mirror,"kiwi":_kiwi,"fork":_fork,"sushi":_sushi,"sax":_sax,"bag":_bag,"chess":_chess,"tree":_tree,"moon":_moon,"bottle":_bottle,"tomato":_tomato,"fish":_fish,"carrot":_carrot,"pcarrot":lambda d,s,S:_carrot(d,s,S,(140,70,170)),"bubble":_bubble,"barcode":_barcode,"stairs":_stairs,"suitcase":_suitcase,"keyboard":_keyboard,"balloon":_balloon,"chopsticks":_chopsticks,"yoyo":_yoyo,"cup":_cup,"jar":_jar,"grass":_grass,"pencil":_pencil,"pstraw":_pstraw,"umb":_umb,"umb2":lambda d,s,S:_umb(d,s,S,(60,140,230)),"sun":_sun,"drop":_drop,"elev":_elev,"scissors":_scissors,"bean":_bean,"bar":_bar,"mug":_mug,"goat":_goat,"cherry":_cherry,"cone":_cone,"waffle":_waffle,"glasses":_glasses,"book":_book,"rock":_rock,"clay":_clay,"tower":_tower,"bulb":_bulb,"star":_star,"person":_person,"crown":_crown,"host":_host,"wifi":_wifi,"phone":_phone,"face":_face,"corn":_corn,"popcorn":_popcorn,"ac":_ac,"light":_light,"shades":_shades,"brush":_brush,"watch":_watch,"snow":_snow,"paper":_paper,"train":_train,"stick":_stick}
_base={}
def icon(name,look):
    k=(name,look)
    if k in _base: return _base[k]
    im=spr(400,400,ICONS[name]); fx=LOOKS[look]["fx"]
    if fx in("outline","outline_blk"):
        a=im.split()[3]; big=a.filter(ImageFilter.MaxFilter(21)); L=Image.new("RGBA",(400,400),(255,255,255,0)); col=WHITE if fx=="outline" else BLK
        L.paste(Image.new("RGBA",(400,400),col),(0,0),big); L.alpha_composite(im); im=L
    elif fx=="shadow":
        a=im.split()[3]; sh=Image.new("RGBA",(400,400),(0,0,0,0)); sh.paste(Image.new("RGBA",(400,400),(0,0,0,110)),(14,16),a); sh.alpha_composite(im); im=sh
    elif fx=="glow":
        g=im.filter(ImageFilter.GaussianBlur(14)); g2=Image.new("RGBA",(400,400),(0,0,0,0)); g2.alpha_composite(g); g2.alpha_composite(g); g2.alpha_composite(im); im=g2
    _base[k]=im; return im
def put(fr,im,cx,cy):
    fr.alpha_composite(im,(int(cx-im.width/2),int(cy-im.height/2)))
# ---------- backgrounds
_bgc={}
def grad(c1,c2):
    im=Image.new("RGB",(W,H)); d=ImageDraw.Draw(im)
    for y in range(H):
        u=y/H; d.line([(0,y),(W,y)],fill=tuple(int(c1[k]*(1-u)+c2[k]*u) for k in range(3)))
    return im.convert("RGBA")
def background(look,t):
    L=LOOKS[look]
    if look not in _bgc:
        im=grad(*L["bg"]); d=ImageDraw.Draw(im); rnd=random.Random(5); p=L["pat"]
        if p in("halftone","retro","clouds"):
            for y in range(0,H,26):
                for x in range((y//26)%2*13,W,26): d.ellipse((x-4,y-4,x+4,y+4),fill=(0,0,0,34) if p!="clouds" else (255,255,255,60))
        if p=="doodle":
            for _ in range(60):
                x,y=rnd.randint(0,W),rnd.randint(0,H); c=rnd.choice([(255,150,170,200),(120,190,250,200),(120,220,150,200)])
                if rnd.random()<0.5: d.ellipse((x-14,y-14,x+14,y+14),outline=c,width=6)
                else: d.line([(x+i*10,y+(8 if i%2 else -8)) for i in range(6)],fill=c,width=6)
        if p=="waves":
            cols=[(40,140,125),(50,160,140),(240,190,100),(245,150,90)]
            for k,c in enumerate(cols):
                pts=[(x,1050+k*170+40*math.sin(x/110+k)) for x in range(0,W+20,20)]+[(W,H),(0,H)]
                d.polygon([(x+8,y+14) for x,y in pts],fill=(0,0,0,70)); d.polygon(pts,fill=c)
        if p=="grid":
            for x in range(-W,2*W,90): d.line((540+(x-540)*0.2,1100,x,H),fill=(255,60,170,150),width=3)
            for k in range(14): y=1100+(k**1.6)*14; d.line((0,y,W,y),fill=(255,60,170,150),width=3)
        if p=="retro":
            d.rectangle((0,1500,W,1560),fill=(30,130,140)); d.rectangle((0,1560,W,1610),fill=(255,244,214))
        _bgc[look]=im
    fr=_bgc[look].copy(); d=ImageDraw.Draw(fr,"RGBA"); p=L["pat"]
    if p in("rays","halftone","retro"):
        n=18; al=40 if p=="rays" else 28
        for k in range(n):
            a=t*0.25+k*2*math.pi/n; a2=a+math.pi/n
            d.polygon([(540,760),(540+2600*math.cos(a),760+2600*math.sin(a)),(540+2600*math.cos(a2),760+2600*math.sin(a2))],fill=(255,255,255,al))
    if p=="clouds":
        for k in range(5):
            x=((k*330+t*40)%(W+500))-250; y=200+k*330%1500
            for dx,dy,r in [(0,0,70),(70,-20,90),(150,0,70)]: d.ellipse((x+dx-r,y+dy-r*0.7,x+dx+r,y+dy+r*0.7),fill=(255,255,255,170))
    if p=="grid":
        for k in range(5): y=1100+((t*90+k*60)%300)**1.25*1.2; d.line((0,y,W,y),fill=(80,255,240,120),width=3)
    if p=="rays" and int(t*10)%2==0:
        rnd=random.Random(int(t*10))
        for _ in range(26):
            a=rnd.random()*2*math.pi; r1=rnd.randint(520,760); r2=r1+rnd.randint(200,520); d.line((540+r1*math.cos(a),760+r1*math.sin(a)*1.3,540+r2*math.cos(a),760+r2*math.sin(a)*1.3),fill=(255,255,255,90),width=rnd.randint(3,8))
    return fr
def sparkle(d,x,y,r,col):
    d.polygon([(x,y-r),(x+r*0.28,y-r*0.28),(x+r,y),(x+r*0.28,y+r*0.28),(x,y+r),(x-r*0.28,y+r*0.28),(x-r,y),(x-r*0.28,y-r*0.28)],fill=col)
def sparkles(d,t,L,cx=540,cy=900,rx=420,ry=380,n=7):
    for k in range(n):
        a=k*2.4+t*0.7; sparkle(d,cx+rx*math.cos(a),cy+ry*math.sin(a*1.3),18+9*math.sin(t*3+k),(L["acc"],WHITE,L["acc2"])[k%3])
def bubble(fr,cx,cy,r,txt,size,L,sc=1):
    if sc<=0: return
    rr=int(r*sc); d=ImageDraw.Draw(fr); d.ellipse((cx-rr,cy-rr,cx+rr,cy+rr),fill=L["acc"],outline=WHITE,width=7)
    f=font(max(10,size*sc)); w=tw(d,txt,f); d.text((cx-w/2,cy-size*sc*0.7),txt,font=f,fill=WHITE,stroke_width=4,stroke_fill=BLK)
# ---------- scenes
def scene(fr,d,kind,arg,lt,t,L,look):
    cx=540
    if kind=="hero":
        names=arg.split("+"); n=len(names)
        for i,nm in enumerate(names):
            p=pop(lt,0.05+i*0.2);
            if not p: continue
            sz=(1.9 if n==1 else 1.15)*p; x=cx if n==1 else 300+i*480; tilt=6*math.sin(t*2+i)
            im=rot(sclim(icon(nm,look),sz),tilt); put(fr,im,x,880+14*math.sin(t*3+i)-(0 if n==1 else 0))
        sparkles(d,t,L)
    elif kind=="pair":
        a,b=arg.split(">"); put(fr,sclim(icon(a,look),1.35*pop(lt,0.05)+0.01),270,880+10*math.sin(t*3))
        ar=pop(lt,0.5)
        if ar: d.polygon([(500,860),(560,860),(560,820),(640,880),(560,940),(560,900),(500,900)],fill=L["acc"],outline=WHITE)
        if pop(lt,0.9): put(fr,sclim(icon(b,look),1.35*pop(lt,0.9)),820,880+10*math.sin(t*3+1))
    elif kind=="big":
        p=pop(lt,0.0,0.4); text_c(d,cx,720,arg,int(300*max(0.05,p)),fill=L["fill"],stroke=14,sc=L["stroke"],maxw=980); sparkles(d,t,L)
        put(fr,sclim(icon("host",look),0.9),cx,1330)
    elif kind=="rewind":
        r=260; d.ellipse((cx-r,860-r,cx+r,860+r),fill=WHITE,outline=BLK,width=12)
        for k in range(12): a=k*math.pi/6; d.line((cx+r*0.85*math.cos(a),860+r*0.85*math.sin(a),cx+r*0.7*math.cos(a),860+r*0.7*math.sin(a)),fill=BLK,width=8)
        a=-t*5; d.line((cx,860,cx+r*0.65*math.cos(a),860+r*0.65*math.sin(a)),fill=BLK,width=14); a2=-t*0.8*5/12; d.line((cx,860,cx+r*0.4*math.cos(a2),860+r*0.4*math.sin(a2)),fill=RED,width=16)
        text_c(d,cx,1180,"ย้อนกลับไปก่อน…",84,fill=L["fill"],stroke=12,sc=L["stroke"])
    elif kind=="host":
        put(fr,sclim(icon("host",look),1.6),400,950+12*math.sin(t*3)); bubble(fr,800,620,190,arg or "สวัสดี!",86,L,pop(lt,0.25))
    elif kind=="q":
        bubble(fr,cx,860,330,"?",420,L,pop(lt,0.1)); sparkles(d,t,L)
    elif kind=="row":
        nm,n=arg.split("*"); n=int(n)
        for i in range(n):
            p=pop(lt,0.05+i*0.2)
            if p: put(fr,sclim(icon(nm,look),0.8*p),150+i*(780/(max(1,n-1))),880+8*math.sin(t*4+i))
    elif kind=="cta":
        p=pop(lt,0.05); d.rounded_rectangle((100,620,980,1020),radius=80,fill=RED,outline=WHITE,width=12)
        text_c(d,cx,670,"กดติดตาม",int(190*max(0.3,p)),fill=WHITE,stroke=10,sc=BLK); text_c(d,cx,900,"บ่าวอ้น อินดี้",96,fill=YEL,stroke=8,sc=BLK)
        put(fr,sclim(icon("host",look),1.0),cx,1340+10*math.sin(t*4)); sparkles(d,t,L)
    else: raise ValueError(kind)
def caption(d,txt,lt,L):
    if not txt: return
    p=pop(lt,0.0,0.3); text_c(d,540,330-int(40*(1-min(p,1))),txt,92,fill=L["fill"],stroke=14,sc=L["stroke"],maxw=960)
def subtitle(d,text,t,a,b,L):
    chunks=text.split();
    if not chunks: return
    tot=sum(len(c) for c in chunks); span=max(0.3,b-a); cum=0; cur=0
    for i,c in enumerate(chunks):
        if t>=a+span*cum/tot: cur=i
        cum+=len(c)
    size=62; f=font(size); sp=tw(d,"  ",f)
    def width(ws,f): return sum(tw(d,w,f) for w in ws)+sp*max(0,len(ws)-1)
    best=None
    for i in range(1,len(chunks)):
        m=max(width(chunks[:i],f),width(chunks[i:],f))
        if best is None or m<best[0]: best=(m,i)
    lines=[(0,len(chunks))] if width(chunks,f)<=960 or len(chunks)==1 else [(0,best[1]),(best[1],len(chunks))]
    while max(width(chunks[a2:b2],f) for a2,b2 in lines)>980 and size>46: size-=2; f=font(size); sp=tw(d,"  ",f)
    lh=size*1.45; boxh=lh*len(lines)+30; y0=1560; bw=max(width(chunks[a2:b2],f) for a2,b2 in lines)
    d.rounded_rectangle((540-bw/2-36,y0-12,540+bw/2+36,y0-12+boxh+12),radius=34,fill=(0,0,0,205))
    for li,(a2,b2) in enumerate(lines):
        x=540-width(chunks[a2:b2],f)/2; y=y0+li*lh
        for i in range(a2,b2):
            d.text((x,y),chunks[i],font=f,fill=YEL if i==cur else WHITE,stroke_width=3,stroke_fill=BLK); x+=tw(d,chunks[i],f)+sp
# ---------- pipeline
def load(spec_path):
    S=json.load(open(spec_path)); S["dir"]=f"{B}/{S['slug']}"; os.makedirs(S["dir"],exist_ok=True); return S
def strip_tags(s): return re.sub(r"\[[^\]]*\]\s*","",s).strip()
def make_timing(S):
    v=S["dir"]+"/voice.mp3"; wav=S["dir"]+"/voice.wav"
    subprocess.run(["ffmpeg","-y","-loglevel","error","-i",v,"-ar","44100","-ac","1",wav],check=True)
    dur=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",wav]))
    r=subprocess.run(["ffmpeg","-i",wav,"-af","silencedetect=noise=-32dB:d=0.17","-f","null","-"],capture_output=True,text=True).stderr
    st=[float(x) for x in re.findall(r"silence_start: ([\d.]+)",r)]; en=[float(x) for x in re.findall(r"silence_end: ([\d.]+)",r)]
    lead=en[0] if st and st[0]<0.05 and en else 0.0
    gaps=[(a+b)/2 for a,b in zip(st,en) if lead+0.3<(a+b)/2<dur-0.3]
    L=[strip_tags(x["t"]) for x in S["lines"]]; tot=sum(len(x) for x in L); cum=0; bounds=[lead]
    for l in L[:-1]:
        cum+=len(l); tgt=lead+cum/tot*(dur-lead); g=min(gaps,key=lambda x:abs(x-tgt)) if gaps else tgt
        if abs(g-tgt)>1.6: g=tgt
        if g<=bounds[-1]+0.35: g=max(tgt,bounds[-1]+0.35)
        bounds.append(g)
    bounds.append(dur)
    T=[[round(bounds[k]+0.04,2),round(bounds[k+1]-0.03,2),L[k]] for k in range(len(L))]
    json.dump({"T":T,"dur":dur},open(S["dir"]+"/timing.json","w"),ensure_ascii=False); print(S["slug"],"voice",round(dur,1),"s",len(gaps),"gaps")
def frame(S,T,t):
    look=S["look"]; L=LOOKS[look]; k=0
    for i,(a,b,_) in enumerate(T):
        if t>=a-0.12: k=i
    a,b,txt=T[k]; ln=S["lines"][k]; lt=max(0,t-a+0.12)
    fr=background(look,t); ov=Image.new("RGBA",(W,H)); d=ImageDraw.Draw(ov)
    kind,_,arg=ln["s"].partition(":")
    scene(ov,d,kind,arg,lt,t,L,look); caption(d,ln.get("c",""),lt,L)
    # top progress bar + tag
    d.rectangle((0,0,int(W*min(1,t/DURS[0])),14),fill=L["bar"])
    f=font(40); tg="บ่าวอ้น อินดี้"; w=tw(d,tg,f); d.rounded_rectangle((36,40,36+w+44,112),radius=22,fill=L["acc"],outline=WHITE,width=4); d.text((58,48),tg,font=f,fill=WHITE)
    subtitle(d,txt,t,a,b,L)
    fr.alpha_composite(ov); return fr.convert("RGB")
DURS=[40]
def render(S):
    j=json.load(open(S["dir"]+"/timing.json")); T=j["T"]; dur=T[-1][1]+1.3; DURS[0]=dur; N=int(dur*FPS)
    out=S["dir"]+"/video.mp4"
    p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","21","-pix_fmt","yuv420p",out],stdin=subprocess.PIPE)
    for f in range(N): p.stdin.write(frame(S,T,f/FPS).tobytes())
    p.stdin.close(); assert p.wait()==0
    return dur
SFX={"pop":"sine=frequency=700:duration=0.12","ding":"sine=frequency=1320:duration=0.5","whoosh":"anoisesrc=d=0.35:c=pink","boom":"sine=frequency=70:duration=0.4","rewind":"sine=frequency=500:duration=0.7"}
def mux(S,dur):
    j=json.load(open(S["dir"]+"/timing.json")); T=j["T"]; ev=[]
    for k,ln in enumerate(S["lines"]):
        kind=ln["s"].partition(":")[0]; ev.append((max(0,T[k][0]-0.1),{"rewind":"rewind","cta":"ding","q":"boom"}.get(kind,"pop" if k%2 else "whoosh")))
    ins=["-i",S["dir"]+"/voice.wav"]; fl=["[1]aresample=44100,volume=1.0[v]"]; mix=["[v]"]
    for i,(t0,kd) in enumerate(ev):
        ins+=["-f","lavfi","-i",SFX[kd]]; vol={"pop":0.10,"ding":0.14,"whoosh":0.05,"boom":0.22,"rewind":0.07}[kd]
        fl.append(f"[{i+2}]aresample=44100,afade=t=out:st=0.05:d=0.3,volume={vol},adelay={int(t0*1000)}[s{i}]"); mix.append(f"[s{i}]")
    fl.append("".join(mix)+f"amix={len(mix)}:normalize=0,apad,atrim=0:{dur:.2f},loudnorm=I=-14:TP=-1.5:LRA=11[out]")
    subprocess.run(["ffmpeg","-y","-loglevel","error","-i",S["dir"]+"/video.mp4"]+ins+["-filter_complex",";".join(fl),"-map","0:v","-map","[out]","-c:v","copy","-c:a","aac","-b:a","160k","-shortest","-movflags","+faststart",S["dir"]+"/final.mp4"],check=True)
if __name__=="__main__":
    S=load(sys.argv[1]); m=sys.argv[2]
    if m=="timing": make_timing(S)
    elif m=="still":
        T=json.load(open(S["dir"]+"/timing.json"))["T"]; DURS[0]=T[-1][1]+1.3
        for x in sys.argv[3:]: frame(S,T,float(x)).save(f"{S['dir']}/still_{x}.jpg",quality=85)
    elif m=="all":
        make_timing(S); d=render(S); mux(S,d); print("done",S["slug"])
    elif m=="render": d=render(S); mux(S,d)
    elif m=="mux":
        T=json.load(open(S["dir"]+"/timing.json"))["T"]; mux(S,T[-1][1]+1.3)
