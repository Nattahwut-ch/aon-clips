import math, subprocess, sys, os, json, random
from PIL import Image, ImageDraw, ImageFont
# Short: why "ปากกา" (earlier called ปากไก่ = quill). Look: papercut / layered paper with drop shadows. Mascot = บ่าวอ้น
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

T=[[0.75,3.43,"[excited] รู้ไหม ปากกา เมื่อก่อน เขาเรียกว่า ปากไก่!"],[3.83,4.59,"ย้อนกลับไปก่อน…"],
[4.98,8.11,"[excited] ปากกา คือ เครื่องเขียน ที่ใช้ จุ่มหมึก แล้วเขียน"],[8.47,13.91,"ปลายปากกา เป็นโลหะ ผ่าตรงกลาง ให้หมึกไหลลงมา เวลาเขียน"],
[14.27,18.30,"บ่าวอ้น ก็ใช้ ทุกวัน ไม่เคยคิด ว่าชื่อมาจากไหน"],[18.53,20.53,"แต่ก่อนนั้น คนเขียนด้วย ขนปีกนก หรือขนห่าน"],[20.84,23.01,"เรียกว่า ปากไก่"],
[23.19,25.10,"ต่อมา มีคนทำ ปลายปากไก่ ด้วยเหล็ก ให้ทนกว่า"],[25.27,27.27,"ก็เลยเรียกใหม่ว่า ปากกา มาแทนปากไก่!"],[27.79,30.79,"[laughs softly] บ่าวอ้น เคยคิดว่า ปากกา คือ ปากของนกกา"],
[31.19,33.71,"สรุป ปากกา คือ รุ่นต่อจาก ปากไก่!"],[34.05,36.80,"ชอบคลิปแบบนี้ กดติดตาม บ่าวอ้น อินดี้ ไว้เลยครับ!"]]
DUR=T[-1][1]+1.6
# scene per line
SC=["hook","rewind","what","nib","daily","quill","reveal","steel","rename","funny","payoff","cta"]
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

def render(t):
    k=scene_at(t); a=T[k][0]-0.12; lt=t-a; sc=SC[k]
    fr=Image.new("RGBA",(W,H),WHITE); d=ImageDraw.Draw(fr)
    zoom=1.0; shake=(0,0); bob=0.04*abs(math.sin(t*6))
    if sc=="hook":
        d=paper_bg(fr,[CORAL,(255,150,120),MUST,TEAL],t)
        chick(fr,790,860,0.95,t); nibpen(fr,800,1100,0.62,-70,t)
        aon(fr,280,1530,1080,t,"shock",arm="cheek",squash=0.04*math.sin(t*18) if lt<0.6 else 0)
        sweat(d,120,800,t,1.4); sparkle(d,930,520,50,YEL); sparkle(d,640,1250,36,WHITE)
        s=pop(lt,0.12,0.35)
        if s:
            d=ImageDraw.Draw(fr); d.rectangle((0,110,W,470),fill=BLK)
            text_c(d,540,125,"ปากกา = ปากไก่?!",int(120*min(s,1.1)),fill=YEL,stroke=10,sc=RED)
            text_c(d,540,300,"ชื่อเดิมของมัน",int(100*min(s,1.1)),fill=WHITE,stroke=8)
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
        d=paper_bg(fr,[TEAL,(60,185,190),CRM,MUST],t)
        inkbottle(fr,300,1300,1.5)
        dip=abs(math.sin(lt*2.2)); nibpen(fr,430,700+dip*380,0.85,20,t)
        aon(fr,830,1530,640,t,"happy",arm="point",squash=bob)
        d=pcap(d,fr,60,150,"จุ่มหมึก",76,bg=YEL)
        if pop(lt,1.3): d=pcap(d,fr,60,290,"แล้วเขียน",76,bg=CRM)
    elif sc=="nib":
        d=paper_bg(fr,[(70,60,140),(95,80,170),(120,100,200)],t)
        d.polygon([(540,1250),(300,640),(780,640)],fill=(215,220,230),outline=BLK); d.line([(300,640),(540,1250),(780,640),(300,640)],fill=BLK,width=14)
        d.rounded_rectangle((300,420,780,660),radius=40,fill=TEAL,outline=BLK,width=12)
        d.line((540,760,540,1220),fill=BLK,width=12); d.ellipse((520,740,560,780),fill=BLK)
        for i in range(3):
            y=1230+((t*300+i*160)%320); d.ellipse((525,y,555,y+46),fill=(30,40,160),outline=BLK,width=4)
        pcap(d,fr,60,150,"ปลายเป็นโลหะ",70,bg=CRM) if True else None
        d=ImageDraw.Draw(fr)
        if pop(lt,1.2): d=pcap(d,fr,60,290,"ผ่าตรงกลาง",70,bg=YEL)
        if pop(lt,2.6): d=pcap(d,fr,560,1300,"หมึกไหลลง",64,bg=WHITE)
    elif sc=="daily":
        d=paper_bg(fr,[MUST,(255,210,100),CORAL,CRM],t)
        aon(fr,360,1530,900,t,"happy",squash=bob); nibpen(fr,780,1100,0.55,35+10*math.sin(t*6),t)
        for i,(x,y) in enumerate([(840,420),(940,640),(700,560)]):
            s=pop(lt,1.2+i*0.4)
            if s: text_c(d,x,y,"?",int(190*min(s,1.1)),fill=WHITE,stroke=12)
        d=pcap(d,fr,60,150,"ใช้ทุกวัน",76,bg=WHITE)
    elif sc=="quill":
        d=paper_bg(fr,[(236,214,170),(222,190,140),(200,165,115)],t)
        quill(fr,600,900,1.2,25+8*math.sin(t*2))
        d=pcap(d,fr,60,150,"ขนปีกนก",76,bg=WHITE)
        if pop(lt,0.9): d=pcap(d,fr,60,290,"หรือขนห่าน",76,bg=YEL)
        aon(fr,200,1530,520,t,"smile",arm="point",squash=bob)
    elif sc=="reveal":
        burst(d,540,800,(255,200,60),(255,225,110),t); speedlines(d,540,800,t)
        s=pop(lt,0.1,0.4); chick(fr,540,800,1.15*min(s,1.1) if s else 0.01,t)
        quill(fr,880,1130,0.6,40)
        if s: d=pcap(d,fr,440,1120,"ปากไก่!",120,bg=WHITE)
        aon(fr,200,1530,520,t,"shock",squash=bob)
    elif sc=="steel":
        d=paper_bg(fr,[TEAL,(60,185,190),CRM],t)
        panel_l=(20,140,520,1000); panel_r=(560,140,1060,1000)
        d.rounded_rectangle(panel_l,radius=30,fill=CRM,outline=BLK,width=10); d.rounded_rectangle(panel_r,radius=30,fill=(215,230,245),outline=BLK,width=10)
        quill(fr,270,560,0.8,20); nibpen(fr,810,580,0.6,0,t)
        d=ImageDraw.Draw(fr); text_c(d,270,180,"ปากไก่",80,fill=BLK,stroke=0); 
        if pop(lt,0.6): text_c(d,810,180,"ปลายเหล็ก",80,fill=BLK,stroke=0)
        d.polygon([(500,520),(560,570),(500,620)],fill=RED,outline=BLK)
        if pop(lt,1.2): d=pcap(d,fr,330,1060,"ทนกว่า!",100,bg=YEL)
        aon(fr,200,1530,480,t,"smile",squash=bob)
    elif sc=="rename":
        burst(d,540,780,(255,120,110),(255,150,130),t*0.6)
        s=pop(lt,0.1); s2=pop(lt,0.7)
        if s: d=pcap(d,fr,120,260,"ปากไก่",130,bg=WHITE)
        text_c(d,540,520,"⬇",150,fill=YEL,stroke=10) if False else d.polygon([(450,520),(630,520),(540,640)],fill=YEL,outline=BLK)
        if s2: d=pcap(d,fr,120,720,"ปากกา",150,bg=YEL)
        nibpen(fr,830,1100,0.6,30,t)
        aon(fr,250,1530,560,t,"happy",arm="wave",squash=bob)
        if pop(lt,1.0): boom(fr,830,380,"เปลี่ยนชื่อ!",56,pop(lt,1.0),col=YEL,rot=8)
    elif sc=="funny":
        d=paper_bg(fr,[(255,170,200),(255,140,180),MUST],t)
        aon(fr,330,1530,1000,t,"think",arm="chin"); sweat(d,150,780,t,1.3)
        s=pop(lt,0.3,0.4)
        if s:
            bw=int(520*min(s,1.1)); d.rounded_rectangle((460,170,460+bw,700),radius=70,fill=WHITE,outline=BLK,width=10)
            d.polygon([(560,700),(600,820),(660,700)],fill=WHITE,outline=BLK)
        crow(fr,720,440,0.55,t)
        if pop(lt,1.6): boom(fr,800,1050,"ผิด!",96,pop(lt,1.6),col=YEL,rot=-8)
    elif sc=="payoff":
        d=paper_bg(fr,[TEAL,(60,185,190),MUST,CRM],t)
        nibpen(fr,700,1000,1.0,15,t)
        aon(fr,230,1530,720,t,"happy",squash=bob)
        d.rounded_rectangle((60,150,1020,340),radius=30,fill=WHITE,outline=BLK,width=10)
        text_c(d,540,175,"ปากกา",100,fill=RED,stroke=0); d=pcap(d,fr,120,380,"= รุ่นต่อจากปากไก่",70,bg=YEL)
        if pop(lt,0.8): boom(fr,860,800,"ปัง!",80,pop(lt,0.8),col=YEL,rot=8)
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
        kind={"hook":"boom","rewind":"rewind","reveal":"boom","rename":"ding","payoff":"ding","cta":"ding","nib":"pop","steel":"pop"}.get(SC[i],"whoosh")
        ev.append((max(0,a-0.1),kind))
    gens={"pop":"sine=f=900:d=0.12,afade=t=out:st=0.02:d=0.1,asetrate=44100*1.5,aresample=44100,volume=0.5",
          "whoosh":"anoisesrc=d=0.35:c=pink:a=0.5,highpass=f=800,afade=t=in:d=0.15,afade=t=out:st=0.15:d=0.2,volume=0.35",
          "ding":"sine=f=1568:d=0.7,afade=t=out:st=0.05:d=0.65,volume=0.35",
          "boom":"sine=f=70:d=0.5,afade=t=out:st=0.05:d=0.45,volume=0.9",
          "rewind":"anoisesrc=d=0.7:c=white:a=0.4,bandpass=f=2500,tremolo=f=18:d=0.9,afade=t=out:st=0.4:d=0.3,volume=0.4"}
    ins=["-i",f"{B}/voice3.mp3"]; fl=["[0]aresample=44100,aformat=channel_layouts=mono,volume=1.0[v]"]
    for j,(st,kind) in enumerate(ev):
        ins+=["-f","lavfi","-i",gens[kind]]; fl.append(f"[{j+1}]aformat=channel_layouts=mono,adelay={int(st*1000)}[s{j}]")
    fl.append("[v]"+"".join(f"[s{j}]" for j in range(len(ev)))+f"amix={len(ev)+1}:normalize=0,apad,atrim=0:{DUR:.2f},loudnorm=I=-14:TP=-1.5[out]")
    subprocess.run(["ffmpeg","-y","-loglevel","error"]+ins+["-filter_complex",";".join(fl),"-map","[out]","-ar","44100","-ac","2",f"{B}/mix3.wav"],check=True)

if __name__=="__main__":
    m=sys.argv[1]
    if m=="stills":
        ims=[render(float(x)).resize((270,480)) for x in sys.argv[2:]]
        sh=Image.new("RGB",(270*6,480*((len(ims)+5)//6)))
        for i,im in enumerate(ims): sh.paste(im,((i%6)*270,(i//6)*480))
        sh.save(f"{B}/sheet.jpg",quality=85)
    elif m=="video":
        N=int(DUR*FPS)
        p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i",f"{B}/mix3.wav",
            "-c:v","libx264","-preset","veryfast","-crf","21","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","-shortest","-movflags","+faststart",sys.argv[2]],stdin=subprocess.PIPE)
        for f in range(N): p.stdin.write(render(f/FPS).tobytes())
        p.stdin.close(); p.wait()
    elif m=="sfx": sfx()
