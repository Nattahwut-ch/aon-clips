import math, subprocess, sys, os, json, random
from PIL import Image, ImageDraw, ImageFont
# Short: why "บาท" (originally a unit of weight ~15 g). Look: sticker/doodle on bright textured background. Mascot = บ่าวอ้น
W,H,FPS=1080,1920,30
F="/usr/share/fonts/opentype/tlwg/Loma-Bold.otf"
_fc={}
def font(s):
    s=max(8,int(s))
    if s not in _fc: _fc[s]=ImageFont.truetype(F,s,layout_engine=ImageFont.Layout.RAQM)
    return _fc[s]
B="/home/claude/build_s"
BLK=(15,15,20); WHITE=(255,255,255); YEL=(255,214,0); RED=(232,40,50); BLUE=(30,110,230); SKY=(80,190,255)
ORG=(255,130,20); PINK=(255,90,150); GRN=(40,190,90); CREAM=(255,246,220); SKIN=(255,214,170); NAVY=(20,30,70)

T=[[0.81,3.79,"[excited] รู้ไหม คำว่า บาท เมื่อก่อน ไม่ใช่ เงิน แต่คือ น้ำหนัก!"],[4.35,5.02,"ย้อนกลับไปก่อน…"],
[5.50,8.25,"[excited] บาท คือ หน่วยเงินของไทย ที่เราใช้จ่ายกันทุกวัน"],[8.70,13.17,"หนึ่งบาท แบ่งเป็น หนึ่งร้อย สตางค์ จ่ายตลาด จ่ายค่ารถ ก็ใช้บาท"],
[13.64,17.03,"บ่าวอ้น ก็นับเงินทุกวัน ไม่เคยสงสัย ว่าทำไมเรียกว่า บาท"],[17.59,19.61,"แต่เมื่อก่อน บาท เป็นหน่วย วัดน้ำหนัก ของโลหะ"],[19.78,21.41,"ประมาณ สิบห้ากรัม"],
[22.03,24.89,"คนสมัยก่อน ชั่งเงิน ชั่งทอง ซื้อของกัน"],[25.39,27.77,"ทุกวันนี้ ทองคำ ก็ยังซื้อขาย เป็นบาท"],[28.21,32.80,"[laughs softly] บ่าวอ้น เคยคิดว่า บาท เป็นชื่อ ของลุงเจ้าของร้าน"],
[33.29,35.28,"สรุป บาท คือ น้ำหนัก ที่กลายเป็น หน่วยเงิน!"],[35.76,38.45,"ชอบคลิปแบบนี้ กดติดตาม บ่าวอ้น อินดี้ ไว้เลยครับ!"]]
DUR=T[-1][1]+1.6
# scene per line
SC=["hook","rewind","what","satang","daily","weight","gram","old","gold","funny","payoff","cta"]
assert len(SC)==len(T)
def scene_at(t):
    k=0
    for i,(a,b,_) in enumerate(T):
        if t>=a-0.12: k=i
    return k

# ---------- helpers
def tw(d,s,f): return d.textlength(s,font=f)
def text_c(d,cx,y,s,size,fill=WHITE,stroke=8,sc=BLK,maxw=980):
    f=font(size)
    while tw(d,s,f)>maxw and size>20: size-=3; f=font(size)
    w=tw(d,s,f); d.text((cx-w/2,y),s,font=f,fill=fill,stroke_width=stroke,stroke_fill=sc)
def pop(t,start=0.0,dur=0.3):
    u=(t-start)/dur
    if u<=0: return 0
    if u>=1: return 1
    return u+0.35*math.sin(u*math.pi)
def burst(d,cx,cy,col1,col2,t,n=18):
    d.rectangle((0,0,W,H),fill=col1)
    for k in range(n):
        a=t*0.4+k*2*math.pi/n; a2=a+math.pi/n
        d.polygon([(cx,cy),(cx+2600*math.cos(a),cy+2600*math.sin(a)),(cx+2600*math.cos(a2),cy+2600*math.sin(a2))],fill=col2)
def speedlines(d,cx,cy,t,col=WHITE,n=40):
    rnd=random.Random(int(t*12))
    for k in range(n):
        a=rnd.random()*2*math.pi; r1=rnd.randint(420,620); r2=r1+rnd.randint(200,500)
        d.line((cx+r1*math.cos(a),cy+r1*math.sin(a),cx+r2*math.cos(a),cy+r2*math.sin(a)),fill=col,width=rnd.randint(4,10))
# halftone overlay
HT=Image.new("RGBA",(W,H)); _d=ImageDraw.Draw(HT)
for y in range(0,H,22):
    for x in range((y//22)%2*11,W,22): _d.ellipse((x-4,y-4,x+4,y+4),fill=(0,0,0,12))
def boom(fr,cx,cy,txt,size,s,col=YEL,rot=0):
    if s<=0: return
    L=Image.new("RGBA",(700,420)); d=ImageDraw.Draw(L); c=(350,210)
    pts=[]
    for k in range(24):
        r=(190 if k%2==0 else 120)*min(s,1.15); a=k*2*math.pi/24
        pts.append((c[0]+r*1.5*math.cos(a),c[1]+r*math.sin(a)))
    d.polygon(pts,fill=col,outline=BLK,width=8)
    f=font(size*min(s,1.15)); w=tw(d,txt,f); d.text((c[0]-w/2,c[1]-size*min(s,1.15)*0.7),txt,font=f,fill=RED,stroke_width=7,stroke_fill=BLK)
    L=L.rotate(rot,resample=Image.BICUBIC); fr.alpha_composite(L,(int(cx-350),int(cy-210)))
def capbox(d,x,y,txt,size=54,bg=YEL,fg=BLK,rot=0):
    f=font(size); w=tw(d,txt,f)
    d.rectangle((x-6,y-6,x+w+46,y+size+38),fill=BLK); d.rectangle((x,y,x+w+40,y+size+32),fill=bg)
    d.text((x+20,y+8),txt,font=f,fill=fg)
def panel(d,box,col):
    d.rectangle(box,fill=col,outline=BLK,width=12)

# ---------- characters (pre-rendered sprites at 2x then downscaled)
def _aon(d,s,mood,blink,arm):
    # body
    d.rounded_rectangle(s(150,560,550,900),radius=120,fill=ORG,outline=BLK,width=14)
    d.polygon(s(300,560,350,640,400,560),fill=WHITE,outline=BLK)
    d.rectangle(s(150,740,550,780),fill=YEL); d.ellipse(s(280,650,420,790),fill=WHITE,outline=BLK,width=8)
    d.text(s(318,650)[0:2] if False else (s(316,0)[0],s(0,652)[1]),"อ",font=font(110*2),fill=RED)
    # arms
    if arm=="wave":
        d.line(s(520,620,650,430),fill=SKIN,width=60); d.ellipse(s(610,360,700,450),fill=SKIN,outline=BLK,width=10)
    elif arm=="point":
        d.line(s(520,640,690,560),fill=SKIN,width=60); d.ellipse(s(660,520,740,600),fill=SKIN,outline=BLK,width=10)
    elif arm=="cheek":
        d.line(s(180,640,150,470),fill=SKIN,width=60); d.ellipse(s(110,400,200,490),fill=SKIN,outline=BLK,width=10)
        d.line(s(520,640,550,470),fill=SKIN,width=60); d.ellipse(s(500,400,590,490),fill=SKIN,outline=BLK,width=10)
    elif arm=="chin":
        d.line(s(520,660,420,520),fill=SKIN,width=60); d.ellipse(s(380,470,460,550),fill=SKIN,outline=BLK,width=10)
    # head
    d.ellipse(s(110,60,590,520),fill=SKIN,outline=BLK,width=14)
    d.chord(s(110,40,590,330),180,360,fill=BLK); d.polygon(s(300,70,350,-20,380,80),fill=BLK)
    d.ellipse(s(95,270,150,350),fill=SKIN,outline=BLK,width=10); d.ellipse(s(550,270,605,350),fill=SKIN,outline=BLK,width=10)
    # cheeks
    d.ellipse(s(160,360,240,410),fill=(255,150,150)); d.ellipse(s(460,360,540,410),fill=(255,150,150))
    # eyes
    ey=270
    if blink:
        for x in (250,450): d.line(s(x-45,ey,x+45,ey),fill=BLK,width=14)
    elif mood=="shock":
        for x in (250,450): d.ellipse(s(x-62,ey-70,x+62,ey+70),fill=WHITE,outline=BLK,width=12); d.ellipse(s(x-18,ey-20,x+18,ey+20),fill=BLK)
    elif mood=="happy":
        for x in (250,450): d.arc(s(x-50,ey-40,x+50,ey+40),200,340,fill=BLK,width=16)
    else:
        for x in (250,450):
            d.ellipse(s(x-45,ey-55,x+45,ey+55),fill=WHITE,outline=BLK,width=10)
            ox=14 if mood=="think" else 0; oy=-14 if mood=="think" else 0
            d.ellipse(s(x-24+ox,ey-28+oy,x+24+ox,ey+28+oy),fill=BLK); d.ellipse(s(x-10+ox,ey-20+oy,x+4+ox,ey-6+oy),fill=WHITE)
    # brows
    if mood=="shock":
        d.line(s(190,150,300,170),fill=BLK,width=16); d.line(s(400,170,510,150),fill=BLK,width=16)
    elif mood=="think":
        d.line(s(195,185,300,170),fill=BLK,width=16); d.line(s(400,160,510,185),fill=BLK,width=16)
    else:
        d.arc(s(190,160,310,220),200,340,fill=BLK,width=14); d.arc(s(390,160,510,220),200,340,fill=BLK,width=14)
    # mouth
    if mood=="shock":
        d.ellipse(s(290,380,410,500),fill=(120,20,30),outline=BLK,width=12); d.ellipse(s(315,440,385,490),fill=(240,90,100))
    elif mood=="happy" or mood=="smile":
        d.chord(s(260,350,440,470),0,180,fill=(120,20,30),outline=BLK,width=12); d.chord(s(300,420,400,470),0,180,fill=(240,90,100))
    else:
        d.line(s(310,420,390,410),fill=BLK,width=12)
def aon_sprite(mood,blink=False,arm=None,size=700):
    S=2; im=Image.new("RGBA",(780*S,940*S)); d=ImageDraw.Draw(im)
    _aon(d,lambda *v:[(x+30)*S for x in v],mood,blink,arm)
    return im.resize((int(780*size/940),size),Image.LANCZOS)
_AC={}
def aon(fr,cx,cy,h,t,mood="smile",arm=None,squash=0.0):
    blink=(t%3.1)<0.12 and mood!="shock"
    key=(mood,blink,arm,h)
    if key not in _AC: _AC[key]=aon_sprite(mood,blink,arm,h)
    im=_AC[key]
    if squash:
        im=im.resize((int(im.width*(1+squash)),int(im.height*(1-squash))))
    fr.alpha_composite(im,(int(cx-im.width/2),int(cy-im.height)))
def sweat(d,x,y,t,s=1.0):
    yy=y+((t*120)%60)
    d.polygon([(x,yy-30*s),(x-16*s,yy+6*s),(x+16*s,yy+6*s)],fill=(120,200,255)); d.ellipse((x-16*s,yy-8*s,x+16*s,yy+24*s),fill=(120,200,255),outline=BLK,width=3)

def bus(fr,cx,cy,s,t,col=BLUE,face=True,label="รถเมล์"):
    L=Image.new("RGBA",(int(760*s),int(460*s))); d=ImageDraw.Draw(L)
    def S(*v): return [x*s for x in v]
    d.rounded_rectangle(S(10,40,750,360),radius=50*s,fill=col,outline=BLK,width=int(12*s))
    for x in range(60,520,120): d.rounded_rectangle(S(x,80,x+95,180),radius=14*s,fill=(200,240,255),outline=BLK,width=int(6*s))
    d.rounded_rectangle(S(560,70,720,230),radius=20*s,fill=(200,240,255),outline=BLK,width=int(6*s))
    d.rectangle(S(10,250,750,280),fill=WHITE)
    if label: d.text((60*s,190*s),label,font=font(52*s),fill=WHITE,stroke_width=int(5*s),stroke_fill=BLK)
    wy=360
    for x in (160,600):
        d.ellipse(S(x-70,wy-70,x+70,wy+70),fill=BLK); d.ellipse(S(x-30,wy-30,x+30,wy+30),fill=(190,190,200))
        a=t*8; d.line(S(x,wy,x+28*math.cos(a),wy+28*math.sin(a)),fill=BLK,width=int(6*s))
    if face:
        d.ellipse(S(590,110,630,150),fill=BLK); d.ellipse(S(660,110,700,150),fill=BLK); d.arc(S(600,150,690,210),20,160,fill=BLK,width=int(8*s))
    fr.alpha_composite(L,(int(cx-L.width/2),int(cy-L.height/2)))
def envelope(fr,cx,cy,s,rot=0,txt="MAIL"):
    L=Image.new("RGBA",(int(420*s),int(300*s))); d=ImageDraw.Draw(L)
    def S(*v): return [x*s for x in v]
    d.rectangle(S(10,10,410,290),fill=CREAM,outline=BLK,width=int(10*s))
    d.line(S(10,10,210,170,410,10),fill=BLK,width=int(8*s))
    d.rectangle(S(320,30,390,100),fill=RED,outline=BLK,width=int(5*s))
    if txt: f=font(60*s); w=tw(d,txt,f); d.text((210*s-w/2,190*s),txt,font=f,fill=RED)
    L=L.rotate(rot,expand=True,resample=Image.BICUBIC); fr.alpha_composite(L,(int(cx-L.width/2),int(cy-L.height/2)))
def mailbag(fr,cx,cy,s):
    L=Image.new("RGBA",(int(260*s),int(300*s))); d=ImageDraw.Draw(L)
    def S(*v): return [x*s for x in v]
    d.ellipse(S(10,60,250,290),fill=(190,140,80),outline=BLK,width=int(8*s)); d.polygon(S(80,70,130,10,180,70),fill=(190,140,80),outline=BLK)
    d.line(S(90,70,170,70),fill=BLK,width=int(10*s)); d.text((70*s,140*s),"เมล์",font=font(56*s),fill=WHITE,stroke_width=int(4*s),stroke_fill=BLK)
    fr.alpha_composite(L,(int(cx-L.width/2),int(cy-L.height/2)))
def boat(fr,cx,cy,s,t):
    L=Image.new("RGBA",(int(700*s),int(360*s))); d=ImageDraw.Draw(L)
    def S(*v): return [x*s for x in v]
    d.polygon(S(10,200,690,200,600,330,100,330),fill=(160,90,40),outline=BLK)
    d.rectangle(S(180,90,520,200),fill=WHITE,outline=BLK,width=int(8*s))
    for x in range(210,500,90): d.rectangle(S(x,115,x+60,165),fill=(200,240,255),outline=BLK,width=int(4*s))
    d.rectangle(S(320,20,360,90),fill=RED,outline=BLK,width=int(4*s))
    fr.alpha_composite(L,(int(cx-L.width/2),int(cy-L.height/2+6*math.sin(t*3))))
def city(d,t,y=1250,col=(60,90,170)):
    for k,(x,h) in enumerate([(-40,520),(150,700),(330,460),(500,780),(700,560),(880,690)]):
        x=x-(t*30)%60
        d.rectangle((x,y-h,x+170,y),fill=col,outline=BLK,width=6)
        for wy in range(y-h+40,y-40,90):
            for wx in (x+30,x+100): d.rectangle((wx,wy,wx+40,wy+50),fill=YEL if (wx+wy)%3 else (255,255,200),outline=BLK,width=3)
    d.rectangle((0,y,W,y+260),fill=(70,70,80));
    for k in range(-1,8): xx=k*200-int(t*500)%200; d.rectangle((xx,y+120,xx+110,y+140),fill=WHITE)

# ---------- subtitle with highlighted chunk, progress bar, tag
def subtitle(d,t):
    cur=None
    for a,b,s in T:
        if a-0.1<=t<b+0.25: cur=(a,b,s)
    if not cur: return
    a,b,s=cur; s=s.replace("[excited] ","").replace("[laughs softly] ","")
    words=s.split(" "); L=[len(w) for w in words]; tot=sum(L); u=max(0,min(0.999,(t-a)/max(0.1,b-a))); acc=0; hi=0
    for i,l in enumerate(L):
        if u*tot>=acc: hi=i
        acc+=l
    size=62; f=font(size)
    lines=[s]
    if tw(d,s,f)>960:   # wrap in two lines
        best=None
        for mid in range(1,len(words)):
            a2=" ".join(words[:mid]); b2=" ".join(words[mid:]); m=max(tw(d,a2,f),tw(d,b2,f))
            if best is None or m<best[0]: best=(m,[a2,b2])
        lines=best[1]
        size=58; f=font(size)
        while max(tw(d,l,f) for l in lines)>960: size-=2; f=font(size)
    hgt=len(lines)*(size+18)+40; y0=1560
    wmax=max(tw(d,l,f) for l in lines)
    d.rounded_rectangle((W/2-wmax/2-30,y0,W/2+wmax/2+30,y0+hgt),radius=26,fill=(0,0,0,215))
    wi=0
    for li,l in enumerate(lines):
        x=W/2-tw(d,l,f)/2; y=y0+20+li*(size+18)
        for w in l.split(" "):
            col=YEL if wi==hi else WHITE
            d.text((x,y),w,font=f,fill=col,stroke_width=4,stroke_fill=BLK); x+=tw(d,w+" ",f); wi+=1
def chrome(d,t):
    d.rectangle((0,0,W,14),fill=(0,0,0,140)); d.rectangle((0,0,int(W*min(1,t/DUR)),14),fill=YEL)
    f=font(34); s="บ่าวอ้น อินดี้"; w=tw(d,s,f)
    d.rounded_rectangle((W-w-60,34,W-24,92),radius=26,fill=RED,outline=BLK,width=4); d.text((W-w-42,40),s,font=f,fill=WHITE)

def lantern(fr,cx,cy,s,t):
    L=Image.new("RGBA",(int(200*s),int(340*s))); d=ImageDraw.Draw(L)
    def S(*v): return [x*s for x in v]
    d.line(S(100,0,100,50),fill=BLK,width=int(8*s)); d.ellipse(S(10,50,190,260),fill=RED,outline=BLK,width=int(10*s))
    d.arc(S(50,50,150,260),90,270,fill=(255,120,100),width=int(6*s)); d.rectangle(S(60,40,140,70),fill=YEL,outline=BLK,width=int(6*s)); d.rectangle(S(60,245,140,275),fill=YEL,outline=BLK,width=int(6*s))
    for x in (80,100,120): d.line(S(x,275,x-6+ (x-100)//2,330),fill=YEL,width=int(6*s))
    L=L.rotate(8*math.sin(t*3+cx),expand=True,resample=Image.BICUBIC); fr.alpha_composite(L,(int(cx-L.width/2),int(cy-L.height/2)))
def sun(d,cx,cy,t):
    burst(d,cx,cy,(255,200,60),(255,160,30),t*0.3,n=22); d.ellipse((cx-150,cy-150,cx+150,cy+150),fill=YEL,outline=BLK,width=10)

GOLD=(255,200,40); MINT=(150,235,200); LAV=(190,170,255); PNK=(255,170,205); NIGHT=(40,30,90)

def sparkle(d,x,y,r,col=WHITE):
    d.polygon([(x,y-r),(x+r*0.25,y-r*0.25),(x+r,y),(x+r*0.25,y+r*0.25),(x,y+r),(x-r*0.25,y+r*0.25),(x-r,y),(x-r*0.25,y-r*0.25)],fill=col,outline=BLK)
CORAL=(255,110,100); TEAL=(40,160,170); MUST=(245,190,60); CRM=(255,244,224); DTEAL=(25,110,125)
_aon_orig=aon
def aon(fr,cx,cy,h,t,mood="smile",arm=None,squash=0.0):
    blink=(t%3.1)<0.12 and mood!="shock"
    key=(mood,blink,arm,h)
    if key not in _AC: _AC[key]=aon_sprite(mood,blink,arm,h)
    im=_AC[key]
    if squash: im=im.resize((int(im.width*(1+squash)),int(im.height*(1-squash))))
    sh=Image.new("RGBA",im.size,(0,0,0,0)); sh.putalpha(im.split()[3].point(lambda v:int(v*0.35)))
    x,y=int(cx-im.width/2),int(cy-im.height)
    fr.alpha_composite(sh,(x+12,y+16)); fr.alpha_composite(im,(x,y))
def paper_bg(fr,cols,t,base=(250,235,210)):
    d=ImageDraw.Draw(fr); d.rectangle((0,0,W,H),fill=cols[0])
    for i,c in enumerate(cols[1:]):
        y0=420+i*330
        pts=[(x,y0+60*math.sin(x/170+t*0.8+i*1.7)) for x in range(-20,W+60,40)]
        poly=pts+[(W+20,H+20),(-20,H+20)]
        sh=Image.new("RGBA",(W,H),(0,0,0,0)); ImageDraw.Draw(sh).polygon([(x+0,y-14) for x,y in pts]+[(W+20,H+20),(-20,H+20)],fill=(0,0,0,70))
        fr.alpha_composite(sh); d=ImageDraw.Draw(fr); d.polygon(poly,fill=c)
    return ImageDraw.Draw(fr)
def pshadow(fr,L,x,y,off=(10,14)):
    sh=Image.new("RGBA",L.size,(0,0,0,0)); sh.putalpha(L.split()[3].point(lambda v:int(v*0.35))); fr.alpha_composite(sh,(x+off[0],y+off[1])); fr.alpha_composite(L,(x,y))
def nibpen(fr,cx,cy,s,rot,t=0):
    L=Image.new("RGBA",(int(300*s),int(900*s))); d=ImageDraw.Draw(L)
    def S(*v): return [x*s for x in v]
    d.polygon(S(150,880,95,640,205,640),fill=(210,215,225),outline=BLK); d.line(S(95,640,150,880,205,640,95,640),fill=BLK,width=int(8*s))
    d.line(S(150,700,150,860),fill=BLK,width=int(5*s)); d.ellipse(S(140,690,160,710),fill=BLK)
    d.rounded_rectangle(S(80,300,220,650),radius=30*s,fill=TEAL,outline=BLK,width=int(10*s))
    d.rounded_rectangle(S(100,60,200,310),radius=40*s,fill=CORAL,outline=BLK,width=int(10*s)); d.line(S(120,100,120,280),fill=(255,200,190),width=int(10*s))
    L=L.rotate(rot,expand=True,resample=Image.BICUBIC); pshadow(fr,L,int(cx-L.width/2),int(cy-L.height/2))
def quill(fr,cx,cy,s,rot):
    L=Image.new("RGBA",(int(300*s),int(900*s))); d=ImageDraw.Draw(L)
    def S(*v): return [x*s for x in v]
    d.polygon(S(150,20,250,200,265,450,180,700,150,880,130,700,40,450,60,200),fill=(250,250,245),outline=BLK); d.line(S(150,20,250,200,265,450,180,700,150,880,130,700,40,450,60,200,150,20),fill=BLK,width=int(8*s))
    d.line(S(150,40,150,880),fill=BLK,width=int(8*s))
    for y in range(120,680,60): d.line(S(150,y,235,y-50),fill=(190,190,200),width=int(4*s)); d.line(S(150,y,65,y-50),fill=(190,190,200),width=int(4*s))
    d.polygon(S(150,880,138,720,162,720),fill=(230,200,120),outline=BLK)
    L=L.rotate(rot,expand=True,resample=Image.BICUBIC); pshadow(fr,L,int(cx-L.width/2),int(cy-L.height/2))
def chick(fr,cx,cy,s,t,pen=False):
    L=Image.new("RGBA",(int(640*s),int(640*s))); d=ImageDraw.Draw(L)
    def S(*v): return [x*s for x in v]
    d.ellipse(S(60,100,580,600),fill=(255,245,225),outline=BLK,width=int(14*s))
    d.ellipse(S(220,20,320,130),fill=RED,outline=BLK,width=int(8*s)); d.ellipse(S(290,0,400,120),fill=RED,outline=BLK,width=int(8*s)); d.ellipse(S(370,30,460,130),fill=RED,outline=BLK,width=int(8*s))
    for x in (230,410): d.ellipse(S(x-45,240,x+45,340),fill=WHITE,outline=BLK,width=int(8*s)); d.ellipse(S(x-14,275,x+14,310),fill=BLK)
    d.polygon(S(250,380,390,380,320,500),fill=(255,170,30),outline=BLK); d.line(S(250,380,390,380,320,500,250,380),fill=BLK,width=int(8*s))
    d.ellipse(S(120,370,190,420),fill=(255,150,150,200)); d.ellipse(S(450,370,520,420),fill=(255,150,150,200))
    pshadow(fr,L,int(cx-L.width/2),int(cy-L.height/2+6*math.sin(t*4)))
def crow(fr,cx,cy,s,t):
    L=Image.new("RGBA",(int(640*s),int(640*s))); d=ImageDraw.Draw(L)
    def S(*v): return [x*s for x in v]
    d.ellipse(S(60,100,580,600),fill=(50,50,70),outline=BLK,width=int(14*s))
    for x in (230,410): d.ellipse(S(x-45,240,x+45,340),fill=WHITE,outline=BLK,width=int(8*s)); d.ellipse(S(x-14,275,x+14,310),fill=BLK)
    d.polygon(S(250,380,390,380,320,520),fill=(255,190,40),outline=BLK)
    pshadow(fr,L,int(cx-L.width/2),int(cy-L.height/2+6*math.sin(t*4)))
def inkbottle(fr,cx,cy,s):
    L=Image.new("RGBA",(int(340*s),int(380*s))); d=ImageDraw.Draw(L)
    def S(*v): return [x*s for x in v]
    d.rounded_rectangle(S(30,120,310,360),radius=50*s,fill=(30,40,110),outline=BLK,width=int(10*s)); d.rectangle(S(110,50,230,130),fill=(240,240,245),outline=BLK,width=int(8*s))
    d.rounded_rectangle(S(70,200,270,300),radius=14*s,fill=CRM,outline=BLK,width=int(6*s)); d.text((170*s-font(60*s).getlength("หมึก")/2,208*s),"หมึก",font=font(60*s),fill=BLK)
    d.line(S(60,150,60,330),fill=(110,130,230),width=int(10*s))
    pshadow(fr,L,int(cx-L.width/2),int(cy-L.height))
def pcap(d,fr,x,y,txt,size=64,bg=CRM,fg=BLK):
    f=font(size); w=tw(d,txt,f); L=Image.new("RGBA",(int(w+60),int(size+50)),(0,0,0,0)); dd=ImageDraw.Draw(L)
    dd.rounded_rectangle((0,0,w+59,size+49),radius=18,fill=bg,outline=BLK,width=5); dd.text((30,14),txt,font=f,fill=fg)
    pshadow(fr,L,int(x),int(y)); return ImageDraw.Draw(fr)


from PIL import ImageFilter
def stick(L,w=14):
    al=L.split()[3]; big=al.filter(ImageFilter.MaxFilter(w*2+1))
    out=Image.new("RGBA",L.size,(0,0,0,0)); wh=Image.new("RGBA",L.size,(255,255,255,255)); out.paste(wh,mask=big)
    sh=Image.new("RGBA",L.size,(0,0,0,0)); sh.paste(Image.new("RGBA",L.size,(0,0,0,70)),mask=big)
    out.alpha_composite(L); return out,sh
def put(fr,L,x,y,w=14):
    P=Image.new("RGBA",(L.width+60,L.height+60),(0,0,0,0)); P.alpha_composite(L,(30,30))
    s,sh=stick(P,w); fr.alpha_composite(sh,(int(x-30+8),int(y-30+12))); fr.alpha_composite(s,(int(x-30),int(y-30)))
def aon(fr,cx,cy,h,t,mood="smile",arm=None,squash=0.0):
    blink=(t%3.1)<0.12 and mood!="shock"
    key=(mood,blink,arm,h)
    if key not in _AC: _AC[key]=aon_sprite(mood,blink,arm,h)
    im=_AC[key]
    if squash: im=im.resize((int(im.width*(1+squash)),int(im.height*(1-squash))))
    put(fr,im,cx-im.width/2,cy-im.height,10)
def sbg(fr,col,t,pat="dots"):
    d=ImageDraw.Draw(fr); d.rectangle((0,0,W,H),fill=col); dk=tuple(max(0,c-28) for c in col)
    if pat=="dots":
        for yy in range(-40,H,90):
            for xx in range((yy//90)%2*45-45,W+45,90): d.ellipse((xx+(t*15)%90-7,yy-7,xx+(t*15)%90+7,yy+7),fill=dk)
    else:
        for x in range(0,W,90): d.line((x,0,x,H),fill=dk,width=3)
        for y in range(0,H,90): d.line((0,y,W,y),fill=dk,width=3)
    for i,(x,y) in enumerate([(90,300),(980,260),(70,1250),(1000,1180),(540,230)]):
        r=22+6*math.sin(t*3+i)
        if i%3==0: sparkle(d,x,y,r*1.4,WHITE)
        elif i%3==1: d.arc((x-40,y-30,x+40,y+30),0,300,fill=BLK,width=6)
        else: d.line((x-40,y,x-20,y-18,x,y,x+20,y-18,x+40,y),fill=BLK,width=6)
    return d
def bcoin(fr,cx,cy,s,rot=0,txt="฿"):
    L=Image.new("RGBA",(int(300*s),int(300*s))); d=ImageDraw.Draw(L)
    d.ellipse((10*s,10*s,290*s,290*s),fill=(255,205,50),outline=BLK,width=int(12*s)); d.ellipse((50*s,50*s,250*s,250*s),outline=(220,150,20),width=int(8*s))
    f=font(150*s); w=d.textlength(txt,font=f); d.text((150*s-w/2,70*s),txt,font=f,fill=(200,120,10),stroke_width=int(3*s),stroke_fill=BLK)
    d.line((60*s,90*s,100*s,60*s),fill=WHITE,width=int(10*s))
    L=L.rotate(rot,expand=True,resample=Image.BICUBIC); put(fr,L,cx-L.width/2,cy-L.height/2,8)
def scale(fr,cx,cy,s,tilt,left=None,right=None):
    L=Image.new("RGBA",(int(900*s),int(820*s))); d=ImageDraw.Draw(L)
    def S(*v): return [x*s for x in v]
    d.polygon(S(380,780,520,780,490,260,410,260),fill=(130,130,150),outline=BLK); d.rounded_rectangle(S(300,740,600,810),radius=30*s,fill=(100,100,125),outline=BLK,width=int(10*s))
    a=math.radians(tilt); cx0,cy0=450,250; ex=360*math.cos(a); ey=360*math.sin(a)
    d.line(S(cx0-ex,cy0-ey,cx0+ex,cy0+ey),fill=BLK,width=int(26*s)); d.line(S(cx0-ex,cy0-ey,cx0+ex,cy0+ey),fill=(230,190,70),width=int(14*s))
    d.ellipse(S(cx0-30,cy0-30,cx0+30,cy0+30),fill=(230,190,70),outline=BLK,width=int(8*s))
    pans=[]
    for sg in (-1,1):
        px=cx0+sg*ex; py=cy0+sg*ey
        d.line(S(px,py,px-150,py+260),fill=BLK,width=int(6*s)); d.line(S(px,py,px+150,py+260),fill=BLK,width=int(6*s))
        d.chord(S(px-200,py+180,px+200,py+400),0,180,fill=(240,190,60),outline=BLK,width=int(10*s)); pans.append((px,py+240))
    put(fr,L,cx-L.width/2,cy-L.height/2,12)
    ox=cx-L.width/2; oy=cy-L.height/2
    return [(ox+px*s,oy+py*s) for px,py in pans]
def weight(fr,cx,cy,s,txt="15 g"):
    L=Image.new("RGBA",(int(260*s),int(240*s))); d=ImageDraw.Draw(L)
    d.polygon((60*s,230*s,200*s,230*s,240*s,80*s,20*s,80*s),fill=(90,100,120),outline=BLK); d.line((60*s,230*s,200*s,230*s,240*s,80*s,20*s,80*s,60*s,230*s),fill=BLK,width=int(8*s))
    d.ellipse((90*s,20*s,170*s,100*s),outline=BLK,width=int(10*s)); f=font(60*s); w=d.textlength(txt,font=f); d.text((130*s-w/2,130*s),txt,font=f,fill=WHITE,stroke_width=3,stroke_fill=BLK)
    put(fr,L,cx-L.width/2,cy-L.height,6)
def lump(fr,cx,cy,s,col=(215,220,230)):
    L=Image.new("RGBA",(int(240*s),int(160*s))); d=ImageDraw.Draw(L)
    d.polygon((20*s,150*s,220*s,150*s,200*s,70*s,150*s,20*s,80*s,30*s,30*s,80*s),fill=col,outline=BLK); d.line((20*s,150*s,220*s,150*s,200*s,70*s,150*s,20*s,80*s,30*s,30*s,80*s,20*s,150*s),fill=BLK,width=int(8*s)); d.line((70*s,70*s,110*s,50*s),fill=WHITE,width=int(10*s))
    put(fr,L,cx-L.width/2,cy-L.height,6)
def goldbar(fr,cx,cy,s):
    L=Image.new("RGBA",(int(560*s),int(300*s))); d=ImageDraw.Draw(L)
    d.polygon((90*s,280*s,470*s,280*s,550*s,100*s,10*s,100*s),fill=(255,205,50),outline=BLK); d.line((90*s,280*s,470*s,280*s,550*s,100*s,10*s,100*s,90*s,280*s),fill=BLK,width=int(10*s))
    d.polygon((10*s,100*s,550*s,100*s,500*s,20*s,60*s,20*s),fill=(255,230,120),outline=BLK); d.line((60*s,150*s,200*s,150*s),fill=WHITE,width=int(14*s))
    f=font(70*s); w=d.textlength("1 บาท",font=f); d.text((280*s-w/2,170*s),"1 บาท",font=f,fill=(150,90,10))
    put(fr,L,cx-L.width/2,cy-L.height/2,12)
def lab(d,fr,x,y,txt,size=64,bg=WHITE,fg=BLK,rot=0):
    f=font(size); w=tw(d,txt,f); L=Image.new("RGBA",(int(w+60),int(size+50)),(0,0,0,0)); dd=ImageDraw.Draw(L)
    dd.rounded_rectangle((0,0,w+59,size+49),radius=20,fill=bg,outline=BLK,width=6); dd.text((30,14),txt,font=f,fill=fg)
    if rot: L=L.rotate(rot,expand=True,resample=Image.BICUBIC)
    put(fr,L,x,y,8); return ImageDraw.Draw(fr)
BYEL=(255,226,70); BPNK=(255,150,190); BBLU=(110,200,255); BGRN=(130,230,150); BPUR=(190,160,255); BOR=(255,185,110)

def render(t):
    k=scene_at(t); a=T[k][0]-0.12; lt=t-a; sc=SC[k]
    fr=Image.new("RGBA",(W,H),WHITE); d=ImageDraw.Draw(fr)
    zoom=1.0; shake=(0,0); bob=0.04*abs(math.sin(t*6))
    if sc=="hook":
        d=sbg(fr,BYEL,t,"grid")
        pans=scale(fr,780,1000,0.85,10*math.sin(t*3)+14)
        weight(fr,pans[1][0],pans[1][1]+30,0.7); bcoin(fr,pans[0][0],pans[0][1]-90,0.5,t*40)
        aon(fr,300,1530,1080,t,"shock",arm="cheek",squash=0.04*math.sin(t*18) if lt<0.6 else 0)
        sweat(d,120,800,t,1.4); sparkle(d,930,560,50,WHITE)
        s=pop(lt,0.12,0.35)
        if s:
            d=ImageDraw.Draw(fr); d.rectangle((0,110,W,470),fill=BLK)
            text_c(d,540,125,"บาท = น้ำหนัก?!",int(130*min(s,1.1)),fill=YEL,stroke=10,sc=RED)
            text_c(d,540,300,"ไม่ใช่เงินมาก่อน",int(100*min(s,1.1)),fill=WHITE,stroke=8)
        zoom=1.0+0.12*max(0,1-lt/0.4); shake=(int(14*math.sin(t*70)) if lt<0.5 else 0, int(10*math.cos(t*60)) if lt<0.5 else 0)
    elif sc=="rewind":
        d.rectangle((0,0,W,H),fill=(40,40,60))
        for y in range(0,H,8): d.line((0,y,W,y),fill=(60,60,90),width=2)
        off=int((lt*2400)%H)
        for k2 in range(6): d.rectangle((0,(off+k2*330)%H,W,(off+k2*330)%H+18),fill=(255,255,255,90))
        cx,cy=540,760; d.ellipse((cx-230,cy-230,cx+230,cy+230),fill=WHITE,outline=BLK,width=14)
        for h in range(12): a2=h*math.pi/6; d.line((cx+190*math.cos(a2),cy+190*math.sin(a2),cx+215*math.cos(a2),cy+215*math.sin(a2)),fill=BLK,width=8)
        a2=-t*14; d.line((cx,cy,cx+170*math.cos(a2),cy+170*math.sin(a2)),fill=RED,width=14); a3=-t*3; d.line((cx,cy,cx+110*math.cos(a3),cy+110*math.sin(a3)),fill=BLK,width=18)
        for i in range(2): x=380+i*110; d.polygon([(x,1130),(x+110,1060),(x+110,1200)],fill=YEL,outline=BLK)
        text_c(d,540,1250,"ย้อนกลับไปก่อน…",90,fill=WHITE,stroke=8); shake=(int(8*math.sin(t*50)),0)
    elif sc=="what":
        d=sbg(fr,BPNK,t)
        for i in range(6):
            p=(lt*0.6+i*0.17)%1; bcoin(fr,150+i*160,200+p*1100,0.45,t*60+i*40)
        s=pop(lt,0.1,0.4); bcoin(fr,540,760,1.9*min(s,1.1) if s else 0.01,math.sin(t*3)*8)
        aon(fr,230,1530,560,t,"happy",arm="point",squash=bob)
        d=lab(d,fr,500,1130,"หน่วยเงินไทย",70,bg=BYEL)
        if pop(lt,1.0): d=lab(d,fr,560,1270,"ใช้ทุกวัน",70,bg=WHITE)
    elif sc=="satang":
        d=sbg(fr,BBLU,t,"grid")
        d=lab(d,fr,60,150,"1 บาท",90,bg=BYEL); bcoin(fr,760,260,0.5)
        d=ImageDraw.Draw(fr); text_c(d,540,380,"= 100 สตางค์",96,fill=WHITE,stroke=10)
        n=int(min(1,lt/2.0)*60)
        for i in range(n):
            r,c=divmod(i,10); bcoin(fr,120+c*92,620+r*100,0.26,0,txt="สต.") if False else bcoin(fr,120+c*92,620+r*100,0.26,0,txt="")
        if pop(lt,0.6): d=lab(d,fr,60,1260,"จ่ายตลาด",64,bg=WHITE)
        if pop(lt,2.0): d=lab(d,fr,500,1260,"ค่ารถ",64,bg=WHITE)
    elif sc=="daily":
        d=sbg(fr,BGRN,t)
        aon(fr,360,1530,900,t,"happy",squash=bob)
        for i in range(4): bcoin(fr,700+(i%2)*160,1250-i*20-(abs(math.sin(t*5+i))*40),0.35,i*20)
        for i,(x,y) in enumerate([(840,420),(960,640),(700,560)]):
            s=pop(lt,1.2+i*0.4)
            if s: text_c(d,x,y,"?",int(190*min(s,1.1)),fill=WHITE,stroke=12)
        d=lab(d,fr,60,150,"นับเงินทุกวัน",72,bg=WHITE)
    elif sc=="weight":
        d=sbg(fr,BPUR,t,"grid")
        pans=scale(fr,540,1000,1.0,8*math.sin(t*2)+10)
        lump(fr,pans[0][0],pans[0][1]-40,0.8); weight(fr,pans[1][0],pans[1][1]-40,0.75,"")
        d=lab(d,fr,60,150,"หน่วยวัดน้ำหนัก",76,bg=YEL)
        if pop(lt,0.8): d=lab(d,fr,60,290,"ของโลหะ",76,bg=WHITE)
        aon(fr,170,1530,420,t,"smile",squash=bob)
    elif sc=="gram":
        burst(d,540,760,(255,215,60),(255,235,120),t); speedlines(d,540,760,t)
        s=pop(lt,0.1,0.4); pans=scale(fr,540,1000,0.9,0)
        weight(fr,pans[1][0],pans[1][1]-30,0.7,"15 g"); lump(fr,pans[0][0],pans[0][1]-30,0.7)
        d=ImageDraw.Draw(fr)
        if s: text_c(d,540,230,"ราว 15 กรัม",int(170*min(s,1.1)),fill=WHITE,stroke=12,sc=RED)
        aon(fr,170,1530,420,t,"shock",squash=bob)
    elif sc=="old":
        d=sbg(fr,BOR,t)
        tl=14*math.sin(lt*2.2)
        pans=scale(fr,540,980,0.95,tl)
        lump(fr,pans[0][0],pans[0][1]-30,0.7,(240,240,250)); lump(fr,pans[1][0],pans[1][1]-30,0.7,(255,205,50))
        d=lab(d,fr,60,150,"ชั่งเงิน",80,bg=WHITE)
        if pop(lt,0.8): d=lab(d,fr,60,290,"ชั่งทอง",80,bg=YEL)
        aon(fr,170,1530,420,t,"happy",squash=bob)
    elif sc=="gold":
        burst(d,540,780,(255,220,90),(255,238,140),t)
        s=pop(lt,0.1,0.4); goldbar(fr,540,800,1.5*min(s,1.1) if s else 0.01)
        for i,(x,y,r) in enumerate([(130,380,60),(950,420,50),(850,1150,44),(200,1150,40)]): sparkle(d,x,y+8*math.sin(t*5+i),r)
        d=lab(d,fr,60,1180,"ทองคำ ก็ซื้อขายเป็นบาท",60,bg=WHITE)
        aon(fr,880,1530,420,t,"happy",arm="wave",squash=bob)
    elif sc=="funny":
        d=sbg(fr,BPNK,t,"grid")
        aon(fr,330,1530,1000,t,"think",arm="chin"); sweat(d,150,780,t,1.3)
        s=pop(lt,0.3,0.4)
        if s:
            d.rounded_rectangle((470,170,1040,640),radius=70,fill=WHITE,outline=BLK,width=10); d.polygon([(560,640),(600,760),(660,640)],fill=WHITE,outline=BLK)
            d.rounded_rectangle((520,250,990,360),radius=14,fill=(160,100,50),outline=BLK,width=8); text_c(d,755,270,"ร้านลุงบาท",72,fill=YEL,stroke=6,maxw=430)
            d.ellipse((650,400,860,600),fill=SKIN,outline=BLK,width=8); d.arc((690,470,820,560),20,160,fill=BLK,width=8); d.ellipse((700,450,730,480),fill=BLK); d.ellipse((780,450,810,480),fill=BLK)
            d.line((690,420,740,412),fill=WHITE,width=10); d.line((770,412,820,420),fill=WHITE,width=10)
        if pop(lt,1.8): boom(fr,800,1050,"ผิด!",96,pop(lt,1.8),col=YEL,rot=-8)
    elif sc=="payoff":
        d=sbg(fr,BGRN,t,"grid")
        pans=scale(fr,600,1000,0.95,0); lump(fr,pans[0][0],pans[0][1]-30,0.7); bcoin(fr,pans[1][0],pans[1][1]-120,0.55,t*40)
        aon(fr,170,1530,420,t,"happy",squash=bob)
        d.rounded_rectangle((60,150,1020,340),radius=30,fill=WHITE,outline=BLK,width=10)
        text_c(d,540,175,"น้ำหนัก กลายเป็น เงิน",92,fill=RED,stroke=0)
        if pop(lt,0.8): boom(fr,860,470,"ปัง!",80,pop(lt,0.8),col=YEL,rot=8)
    elif sc=="cta":
        burst(d,540,800,RED,(255,90,90),t)
        aon(fr,540,1450,900,t,"happy",arm="wave",squash=0.04*abs(math.sin(t*6)))
        s=pop(lt,0.2)
        if s:
            bw,bh=int(760*min(s,1.1)),int(170*min(s,1.1))
            d.rounded_rectangle((540-bw//2,330-bh//2,540+bw//2,330+bh//2),radius=bh//2,fill=WHITE,outline=BLK,width=10)
            text_c(d,540,330-int(62*min(s,1.1)),"กดติดตาม",int(96*min(s,1.1)),fill=RED,stroke=0)
        text_c(d,540,150,"บ่าวอ้น อินดี้",90,fill=YEL,stroke=10)
    fr.alpha_composite(HT)
    if zoom!=1.0 or shake!=(0,0):
        z=fr.resize((int(W*zoom),int(H*zoom))); ox=(z.width-W)//2+shake[0]; oy=(z.height-H)//2+shake[1]
        fr=Image.new("RGBA",(W,H),BLK); fr.alpha_composite(z,(-ox,-oy))
    d=ImageDraw.Draw(fr); subtitle(d,t); chrome(d,t)
    return fr.convert("RGB")

def sfx():
    ev=[]
    for i,(a,b,_) in enumerate(T):
        kind={"hook":"boom","rewind":"rewind","satang":"pop","gram":"boom","gold":"ding","payoff":"ding","cta":"ding","what":"pop"}.get(SC[i],"whoosh")
        ev.append((max(0,a-0.1),kind))
    gens={"pop":"sine=f=900:d=0.12,afade=t=out:st=0.02:d=0.1,asetrate=44100*1.5,aresample=44100,volume=0.5",
          "whoosh":"anoisesrc=d=0.35:c=pink:a=0.5,highpass=f=800,afade=t=in:d=0.15,afade=t=out:st=0.15:d=0.2,volume=0.35",
          "ding":"sine=f=1568:d=0.7,afade=t=out:st=0.05:d=0.65,volume=0.35",
          "boom":"sine=f=70:d=0.5,afade=t=out:st=0.05:d=0.45,volume=0.9",
          "rewind":"anoisesrc=d=0.7:c=white:a=0.4,bandpass=f=2500,tremolo=f=18:d=0.9,afade=t=out:st=0.4:d=0.3,volume=0.4"}
    ins=["-i",f"{B}/voice4.mp3"]; fl=["[0]aresample=44100,aformat=channel_layouts=mono,volume=1.0[v]"]
    for j,(st,kind) in enumerate(ev):
        ins+=["-f","lavfi","-i",gens[kind]]; fl.append(f"[{j+1}]aformat=channel_layouts=mono,adelay={int(st*1000)}[s{j}]")
    fl.append("[v]"+"".join(f"[s{j}]" for j in range(len(ev)))+f"amix={len(ev)+1}:normalize=0,apad,atrim=0:{DUR:.2f},loudnorm=I=-14:TP=-1.5[out]")
    subprocess.run(["ffmpeg","-y","-loglevel","error"]+ins+["-filter_complex",";".join(fl),"-map","[out]","-ar","44100","-ac","2",f"{B}/mix4.wav"],check=True)

if __name__=="__main__":
    m=sys.argv[1]
    if m=="stills":
        ims=[render(float(x)).resize((270,480)) for x in sys.argv[2:]]
        sh=Image.new("RGB",(270*6,480*((len(ims)+5)//6)))
        for i,im in enumerate(ims): sh.paste(im,((i%6)*270,(i//6)*480))
        sh.save(f"{B}/sheet.jpg",quality=85)
    elif m=="video":
        N=int(DUR*FPS)
        p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i",f"{B}/mix4.wav",
            "-c:v","libx264","-preset","veryfast","-crf","21","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","-shortest","-movflags","+faststart",sys.argv[2]],stdin=subprocess.PIPE)
        for f in range(N): p.stdin.write(render(f/FPS).tobytes())
        p.stdin.close(); p.wait()
    elif m=="sfx": sfx()
