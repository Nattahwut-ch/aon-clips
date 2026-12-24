import math, subprocess, sys, os, json, random
from PIL import Image, ImageDraw, ImageFont
# Short: why matches are called "ไม้ขีดไฟ" (บ่าวอ้น). Look: neon night glow (navy/pink/cyan) with halftone.
W,H,FPS=1080,1920,30
F="/usr/share/fonts/opentype/tlwg/Loma-Bold.otf"
_fc={}
def font(s):
    s=max(8,int(s))
    if s not in _fc: _fc[s]=ImageFont.truetype(F,s,layout_engine=ImageFont.Layout.RAQM)
    return _fc[s]
B=os.environ.get("BUILD","/home/claude/build_s")
BLK=(15,15,20); WHITE=(255,255,255); YEL=(255,214,0); RED=(232,40,50); BLUE=(30,110,230); SKY=(80,190,255)
ORG=(255,130,20); PINK=(255,90,150); GRN=(40,190,90); CREAM=(255,246,220); SKIN=(255,214,170); NAVY=(20,30,70)

T=json.load(open(f"{B}/timing.json"))   # list of [start,end,text]
DUR=T[-1][1]+1.6
# scene per line
SC=["hook","rewind","what","strike","old","chemist","stir","spark","year","thai","payoff","laugh","cta"]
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
    for x in range((y//22)%2*11,W,22): _d.ellipse((x-4,y-4,x+4,y+4),fill=(0,0,0,38))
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

# ---------- train-specific props
def smoke(d,x,y,t,n=5,col=(235,235,245)):
    for i in range(n):
        p=((t*0.8)+i/n)%1; r=40+p*80
        cx=x+p*140+12*math.sin(t*3+i); cy=y-p*260
        d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=col+(int(255*(1-p*0.6)),),outline=BLK,width=5)
def flame(fr,cx,cy,s,t):
    L=Image.new("RGBA",(int(300*s),int(380*s))); d=ImageDraw.Draw(L)
    def S(*v): return [x*s for x in v]
    w=8*math.sin(t*14)
    d.polygon(S(150,0,250+w,170,280,290,150,370,20,290,60-w,160),fill=RED,outline=BLK)
    d.polygon(S(150,90,220+w,200,230,290,150,340,70,290,90-w,200),fill=ORG)
    d.polygon(S(150,180,190,260,170,320,130,320,110,260),fill=YEL)
    fr.alpha_composite(L,(int(cx-L.width/2),int(cy-L.height)))
def logs(fr,cx,cy,s):
    L=Image.new("RGBA",(int(420*s),int(220*s))); d=ImageDraw.Draw(L)
    def S(*v): return [x*s for x in v]
    for (x,y) in [(20,120),(20,30),(120,120),(210,120),(70,70)]:
        d.rounded_rectangle(S(x,y,x+190,y+80),radius=40*s,fill=(150,90,40),outline=BLK,width=int(8*s)); d.ellipse(S(x+150,y+15,x+185,y+65),fill=(220,170,100),outline=BLK,width=int(4*s))
    fr.alpha_composite(L,(int(cx-L.width/2),int(cy-L.height/2)))
def coal(fr,cx,cy,s):
    L=Image.new("RGBA",(int(300*s),int(200*s))); d=ImageDraw.Draw(L)
    def S(*v): return [x*s for x in v]
    for (x,y,r) in [(60,120,50),(150,110,60),(230,125,48),(110,50,45),(190,50,40)]:
        d.ellipse(S(x-r,y-r,x+r,y+r),fill=(45,45,60),outline=BLK,width=int(6*s)); d.ellipse(S(x-r*0.5,y-r*0.6,x-r*0.1,y-r*0.2),fill=(110,110,140))
    fr.alpha_composite(L,(int(cx-L.width/2),int(cy-L.height/2)))
def train(fr,cx,cy,s,t,col=(200,35,60),steam=True,face=True,modern=False):
    L=Image.new("RGBA",(int(900*s),int(640*s))); d=ImageDraw.Draw(L)
    def S(*v): return [x*s for x in v]
    if modern:
        d.rounded_rectangle(S(20,160,880,470),radius=120*s,fill=(235,240,250),outline=BLK,width=int(12*s))
        d.rectangle(S(20,330,880,380),fill=(30,110,230)); 
        for x in range(120,640,140): d.rounded_rectangle(S(x,210,x+100,300),radius=16*s,fill=(120,200,255),outline=BLK,width=int(6*s))
        d.polygon(S(660,200,860,300,660,300),fill=(120,200,255),outline=BLK)
        base=470
    else:
        d.rounded_rectangle(S(30,230,640,430),radius=90*s,fill=(40,40,55),outline=BLK,width=int(12*s))   # boiler
        d.rectangle(S(470,120,860,430),fill=col,outline=BLK,width=int(12*s))                              # cab
        d.rectangle(S(500,150,830,260),fill=(180,235,255),outline=BLK,width=int(8*s))
        d.rectangle(S(450,100,880,130),fill=BLK)
        d.polygon(S(70,230,150,230,175,130,45,130),fill=(40,40,55),outline=BLK)                              # chimney
        d.rectangle(S(30,430,880,470),fill=YEL,outline=BLK,width=int(6*s))
        d.polygon(S(10,360,30,470,-10,470),fill=BLK)
        base=470
    for x in ([170,360,560,780] if not modern else [150,330,560,760]):
        r=62 if not modern else 48
        d.ellipse(S(x-r,base-r+40,x+r,base+r+40),fill=BLK); d.ellipse(S(x-r*0.55,base-r*0.55+40,x+r*0.55,base+r*0.55+40),fill=(200,200,215))
        a=t*9; d.line(S(x,base+40,x+r*0.5*math.cos(a),base+40+r*0.5*math.sin(a)),fill=BLK,width=int(6*s))
    if face and not modern:
        d.ellipse(S(130,290,190,350),fill=WHITE,outline=BLK,width=int(6*s)); d.ellipse(S(250,290,310,350),fill=WHITE,outline=BLK,width=int(6*s))
        d.ellipse(S(150,308,180,338),fill=BLK); d.ellipse(S(270,308,300,338),fill=BLK)
        d.chord(S(160,340,290,420),0,180,fill=(120,20,30),outline=BLK,width=int(6*s))
    fr.alpha_composite(L,(int(cx-L.width/2),int(cy-L.height/2)))
    if steam and not modern:
        d=ImageDraw.Draw(fr); smoke(d,cx-L.width/2+110*s,cy-L.height/2+110*s,t)
def rails(d,t,y=1330,col=(120,80,40)):
    d.rectangle((0,y-20,W,y+300),fill=(60,50,70))
    for k in range(-1,9): xx=k*150-int(t*600)%150; d.rectangle((xx,y+10,xx+70,y+90),fill=col,outline=BLK,width=4)
    d.rectangle((0,y,W,y+18),fill=(200,200,215),outline=BLK,width=3); d.rectangle((0,y+110,W,y+128),fill=(200,200,215),outline=BLK,width=3)
def sparkles(d,t,n=12,seed=3):
    rnd=random.Random(seed)
    for i in range(n):
        x=rnd.randint(60,1020); y=rnd.randint(380,1250); ph=(t*2+rnd.random())%1; r=int(10+26*math.sin(ph*math.pi))
        d.polygon([(x,y-r*2),(x+r*0.5,y-r*0.5),(x+r*2,y),(x+r*0.5,y+r*0.5),(x,y+r*2),(x-r*0.5,y+r*0.5),(x-r*2,y),(x-r*0.5,y-r*0.5)],fill=WHITE)
MAG=(225,40,140); TEAL=(0,170,175); PUR=(60,25,110); DRED=(150,20,40)

# ---------- eraser-specific props
BRD=(235,185,110); CRUST=(170,100,40); PEN=(250,200,30)
def paper(fr,cx,cy,s,scribble=True,faded=0.0,rot=0):
    L=Image.new("RGBA",(int(520*s),int(660*s))); d=ImageDraw.Draw(L)
    def S(*v): return [x*s for x in v]
    d.rectangle(S(10,10,510,650),fill=(255,252,240),outline=BLK,width=int(10*s))
    for y in range(90,640,60): d.line(S(40,y,480,y),fill=(150,190,230),width=int(3*s))
    if scribble:
        c=int(70+160*faded)
        for k in range(7): d.line(S(70,130+k*50,440,120+k*50+(k%2)*24),fill=(c,c,c),width=int(9*s))
    L=L.rotate(rot,expand=True,resample=Image.BICUBIC); fr.alpha_composite(L,(int(cx-L.width/2),int(cy-L.height/2)))
def eraser(fr,cx,cy,s,face=True,rot=0):
    L=Image.new("RGBA",(int(520*s),int(300*s))); d=ImageDraw.Draw(L)
    def S(*v): return [x*s for x in v]
    d.rounded_rectangle(S(10,40,510,280),radius=50*s,fill=(255,120,160),outline=BLK,width=int(12*s))
    d.rounded_rectangle(S(260,40,510,280),radius=50*s,fill=(40,120,230),outline=BLK,width=int(12*s)); d.rectangle(S(260,52,300,268),fill=(40,120,230))
    d.line(S(260,40,260,280),fill=BLK,width=int(8*s))
    if face:
        for x in (90,190): d.ellipse(S(x-28,100,x+28,170),fill=WHITE,outline=BLK,width=int(6*s)); d.ellipse(S(x-10,125,x+10,155),fill=BLK)
        d.chord(S(95,175,185,245),0,180,fill=(120,20,30),outline=BLK,width=int(6*s))
    L=L.rotate(rot,expand=True,resample=Image.BICUBIC); fr.alpha_composite(L,(int(cx-L.width/2),int(cy-L.height/2)))
def bread(fr,cx,cy,s,face=True,rot=0):
    L=Image.new("RGBA",(int(460*s),int(460*s))); d=ImageDraw.Draw(L)
    def S(*v): return [x*s for x in v]
    d.rounded_rectangle(S(30,120,430,430),radius=70*s,fill=CRUST,outline=BLK,width=int(12*s))
    d.ellipse(S(20,30,240,210),fill=CRUST,outline=BLK,width=int(12*s)); d.ellipse(S(220,30,440,210),fill=CRUST,outline=BLK,width=int(12*s))
    d.rounded_rectangle(S(65,150,395,400),radius=50*s,fill=BRD)
    d.ellipse(S(70,70,230,190),fill=BRD); d.ellipse(S(230,70,390,190),fill=BRD)
    if face:
        for x in (160,300): d.ellipse(S(x-30,210,x+30,280),fill=WHITE,outline=BLK,width=int(6*s)); d.ellipse(S(x-10,235,x+10,265),fill=BLK)
        d.arc(S(170,290,290,360),20,160,fill=BLK,width=int(10*s))
    L=L.rotate(rot,expand=True,resample=Image.BICUBIC); fr.alpha_composite(L,(int(cx-L.width/2),int(cy-L.height/2)))
def pencil(fr,cx,cy,s,rot=0):
    L=Image.new("RGBA",(int(560*s),int(110*s))); d=ImageDraw.Draw(L)
    def S(*v): return [x*s for x in v]
    d.rectangle(S(90,20,470,90),fill=PEN,outline=BLK,width=int(8*s)); d.polygon(S(90,20,10,55,90,90),fill=(240,200,150),outline=BLK); d.polygon(S(10,55,40,42,40,68),fill=BLK)
    d.rectangle(S(470,20,540,90),fill=(255,120,160),outline=BLK,width=int(8*s)); d.rectangle(S(450,20,470,90),fill=(200,200,210),outline=BLK)
    L=L.rotate(rot,expand=True,resample=Image.BICUBIC); fr.alpha_composite(L,(int(cx-L.width/2),int(cy-L.height/2)))
def oldman(fr,cx,cy,h,t):
    s=h/700; L=Image.new("RGBA",(int(520*s),h)); d=ImageDraw.Draw(L)
    def S(*v): return [x*s for x in v]
    d.rounded_rectangle(S(80,380,440,700),radius=80*s,fill=(70,60,110),outline=BLK,width=int(12*s)); d.polygon(S(230,380,260,450,290,380),fill=WHITE,outline=BLK)
    d.ellipse(S(100,40,420,400),fill=SKIN,outline=BLK,width=int(12*s))
    d.chord(S(95,20,425,260),180,360,fill=(235,235,240),outline=BLK,width=int(8*s)); d.ellipse(S(60,160,130,260),fill=(235,235,240)); d.ellipse(S(390,160,460,260),fill=(235,235,240))
    for x in (200,320): d.ellipse(S(x-45,190,x+45,280),fill=WHITE,outline=BLK,width=int(8*s)); d.ellipse(S(x-14,218,x+14,252),fill=BLK)
    d.line(S(245,235,275,235),fill=BLK,width=int(8*s))
    d.polygon(S(170,300,350,300,260,385),fill=(235,235,240),outline=BLK)
    d.arc(S(220,300,300,340),20,160,fill=BLK,width=int(6*s))
    im=L; fr.alpha_composite(im,(int(cx-im.width/2),int(cy-im.height)))
def rubberball(fr,cx,cy,s):
    L=Image.new("RGBA",(int(300*s),int(300*s))); d=ImageDraw.Draw(L)
    def S(*v): return [x*s for x in v]
    d.ellipse(S(10,10,290,290),fill=(70,50,45),outline=BLK,width=int(10*s)); d.ellipse(S(60,50,130,120),fill=(140,110,100))
    fr.alpha_composite(L,(int(cx-L.width/2),int(cy-L.height/2)))
def crumbs(d,t,x,y,n=14):
    rnd=random.Random(5)
    for i in range(n):
        p=((t*1.2)+rnd.random())%1; cx=x+rnd.randint(-160,160)+p*rnd.randint(-80,80); cy=y+p*260
        d.ellipse((cx-9,cy-9,cx+9,cy+9),fill=BRD,outline=BLK,width=3)
def sparkles(d,t,n=12,seed=3):
    rnd=random.Random(seed)
    for i in range(n):
        x=rnd.randint(60,1020); y=rnd.randint(380,1250); ph=(t*2+rnd.random())%1; r=int(10+26*math.sin(ph*math.pi))
        d.polygon([(x,y-r*2),(x+r*0.5,y-r*0.5),(x+r*2,y),(x+r*0.5,y+r*0.5),(x,y+r*2),(x-r*0.5,y+r*0.5),(x-r*2,y),(x-r*0.5,y-r*0.5)],fill=WHITE)
# retro Thai movie-poster palette
MUST=(240,170,30); POSTRED=(200,40,40); POSTTEAL=(20,130,130); POSTCRM=(250,235,200); INK=(40,20,30); MAROON=(120,25,40)

# ---------- match-specific props
NAV=(14,10,48); NAV2=(45,22,110); NPINK=(255,60,180); NCY=(0,225,255); NYEL=(255,240,60); NGRN=(80,255,150)
def match(fr,cx,cy,s,rot=0,lit=False,t=0):
    L=Image.new("RGBA",(int(300*s),int(620*s))); d=ImageDraw.Draw(L)
    def S(*v): return [x*s for x in v]
    d.rounded_rectangle(S(125,170,175,610),radius=14*s,fill=(235,190,120),outline=BLK,width=int(8*s))
    d.ellipse(S(100,110,200,230),fill=RED,outline=BLK,width=int(8*s)); d.ellipse(S(120,130,150,165),fill=(255,150,150))
    if lit:
        w=10*math.sin(t*16); d.polygon(S(150,-5,215+w,70,215,110,150,170,85,110,85-w,60),fill=ORG,outline=BLK)
        d.polygon(S(150,50,185,100,170,150,130,150,115,100),fill=YEL)
    L=L.rotate(rot,expand=True,resample=Image.BICUBIC); fr.alpha_composite(L,(int(cx-L.width/2),int(cy-L.height/2)))
def matchbox(fr,cx,cy,s,rot=0,face=True):
    L=Image.new("RGBA",(int(520*s),int(340*s))); d=ImageDraw.Draw(L)
    def S(*v): return [x*s for x in v]
    d.rounded_rectangle(S(10,30,510,320),radius=24*s,fill=(230,60,60),outline=BLK,width=int(12*s))
    d.rectangle(S(10,230,510,300),fill=(70,50,50),outline=BLK,width=int(6*s))
    d.rectangle(S(60,70,460,150),fill=NYEL,outline=BLK,width=int(6*s)); d.text((130*s,76*s),"MATCH",font=font(64*s),fill=RED)
    if face:
        for x in (200,320): d.ellipse(S(x-22,168,x+22,222),fill=WHITE,outline=BLK,width=int(5*s)); d.ellipse(S(x-8,188,x+8,210),fill=BLK)
    L=L.rotate(rot,expand=True,resample=Image.BICUBIC); fr.alpha_composite(L,(int(cx-L.width/2),int(cy-L.height/2)))
def flints(fr,cx,cy,s):
    L=Image.new("RGBA",(int(500*s),int(260*s))); d=ImageDraw.Draw(L)
    def S(*v): return [x*s for x in v]
    d.polygon(S(20,220,120,60,230,100,260,230),fill=(110,110,125),outline=BLK); d.polygon(S(250,230,300,70,420,50,480,200),fill=(150,150,165),outline=BLK)
    fr.alpha_composite(L,(int(cx-L.width/2),int(cy-L.height/2)))
def pot(fr,cx,cy,s,t):
    L=Image.new("RGBA",(int(420*s),int(380*s))); d=ImageDraw.Draw(L)
    def S(*v): return [x*s for x in v]
    d.polygon(S(70,100,350,100,320,360,100,360),fill=(190,230,250),outline=BLK); d.polygon(S(85,200,335,200,315,350,105,350),fill=NGRN,outline=BLK)
    for i in range(3):
        p=(t*1.5+i/3)%1; x=140+i*70; y=200-p*110; r=14+p*8; d.ellipse(S(x-r,y-r,x+r,y+r),outline=BLK,fill=(200,255,220),width=int(4*s))
    fr.alpha_composite(L,(int(cx-L.width/2),int(cy-L.height/2)))
def stick(fr,cx,cy,s,rot=0):
    L=Image.new("RGBA",(int(520*s),int(60*s))); d=ImageDraw.Draw(L)
    d.rounded_rectangle((10*s,8*s,510*s,52*s),radius=20*s,fill=(200,140,70),outline=BLK,width=int(7*s))
    L=L.rotate(rot,expand=True,resample=Image.BICUBIC); fr.alpha_composite(L,(int(cx-L.width/2),int(cy-L.height/2)))
def candle(fr,cx,cy,s,t):
    L=Image.new("RGBA",(int(200*s),int(520*s))); d=ImageDraw.Draw(L)
    def S(*v): return [x*s for x in v]
    d.rounded_rectangle(S(50,200,150,510),radius=20*s,fill=(255,245,225),outline=BLK,width=int(8*s)); d.line(S(100,200,100,170),fill=BLK,width=int(8*s))
    w=8*math.sin(t*13); d.polygon(S(100,20,145+w,110,150,160,100,190,50,160,55-w,110),fill=ORG,outline=BLK); d.polygon(S(100,90,125,140,100,180,75,140),fill=YEL)
    fr.alpha_composite(L,(int(cx-L.width/2),int(cy-L.height/2)))
# ---------- scenes
def render(t):
    k=scene_at(t); a=T[k][0]-0.12; lt=t-a; sc=SC[k]
    fr=Image.new("RGBA",(W,H),WHITE); d=ImageDraw.Draw(fr)
    zoom=1.0; shake=(0,0)
    if sc=="hook":
        burst(d,540,800,NAV,NAV2,t); speedlines(d,540,800,t,col=NCY); sparkles(d,t)
        match(fr,760,600,1.15,rot=15,lit=True,t=t); matchbox(fr,260,700,0.8,rot=-12)
        aon(fr,500,1530,1150,t,"shock",arm="cheek",squash=0.04*math.sin(t*18) if lt<0.6 else 0)
        sweat(d,860,1000,t,1.5); sweat(d,150,960,t+0.3,1.2)
        s=pop(lt,0.15,0.35)
        if s:
            d=ImageDraw.Draw(fr); d.rectangle((0,120,W,330),fill=BLK)
            text_c(d,540,150,"เผลอขูด = ไฟลุก?!",int(112*min(s,1.1)),fill=NYEL,stroke=10,sc=NPINK)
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
        text_c(d,540,1250,"ย้อนกลับไปก่อน…",90,fill=WHITE,stroke=8)
        shake=(int(8*math.sin(t*50)),0)
    elif sc=="what":
        burst(d,540,800,NAV,NAV2,t*0.5); sparkles(d,t,14,4)
        match(fr,300,820,1.3,rot=-8,lit=False); matchbox(fr,700,900,1.0,rot=6)
        capbox(d,60,160,"ก้านไม้ + หัวไม้ขีด",70,bg=NYEL)
        aon(fr,880,1540,520,t,"smile",arm="wave",squash=0.03*abs(math.sin(t*6)))
    elif sc=="strike":
        burst(d,540,850,NAV2,(90,45,170),t); speedlines(d,540,850,t,col=NPINK,n=30)
        matchbox(fr,540,1000,1.2)
        x=300+min(1,(lt%1.0)/0.5)*420
        match(fr,x,760,1.0,rot=70,lit=(lt%1.0)>0.45,t=t)
        capbox(d,60,150,"ขีดข้างกล่อง!",80,bg=NCY)
        boom(fr,780,430,"ฟู่!",90,pop(lt,0.5),col=NYEL,rot=8)
        aon(fr,160,1540,420,t,"happy",arm="point")
    elif sc=="old":
        d.rectangle((0,0,W,H),fill=(70,50,90)); speedlines(d,540,800,t,col=(110,80,130),n=24)
        flints(fr,540,900,1.4)
        for i in range(5):
            p=((lt*2+i*0.2)%1); x=420+i*60; y=780-p*160; d.ellipse((x-8,y-8,x+8,y+8),fill=NYEL)
        capbox(d,60,150,"สมัยก่อน ใช้หินสับไฟ",66,bg=WHITE)
        aon(fr,200,1540,640,t,"think",arm="chin")
        if pop(lt,1.4): capbox(d,520,1180,"นานมาก!",72,bg=NPINK,fg=WHITE)
    elif sc=="chemist":
        d.rectangle((0,0,W,H),fill=(40,60,130)); sparkles(d,t,16,9)
        oldman(fr,360,1500,860,t); pot(fr,820,760,1.1,t)
        capbox(d,60,150,"นักเคมีอังกฤษ",70,bg=NYEL)
        if pop(lt,1.0): capbox(d,60,300,"จอห์น วอล์กเกอร์",64,bg=WHITE)
    elif sc=="stir":
        d.rectangle((0,0,W,H),fill=(35,80,90)); speedlines(d,540,900,t,col=(60,150,150),n=24)
        pot(fr,540,900,1.9,t)
        stick(fr,540+60*math.sin(t*5),700,1.4,rot=60+15*math.sin(t*5))
        capbox(d,60,150,"คนส่วนผสมด้วยไม้",70,bg=NGRN)
        oldman(fr,880,1500,560,t)
    elif sc=="spark":
        burst(d,540,800,DRED,ORG,t); speedlines(d,540,800,t,col=NYEL)
        s=pop(lt,0.2,0.3)
        match(fr,540,700,1.4*min(max(s,0.2),1.1),rot=10,lit=lt>0.5,t=t)
        capbox(d,60,150,"ขูดไม้ปุ๊บ ลุกเป็นไฟ!",66,bg=NYEL)
        aon(fr,200,1540,640,t,"shock",arm="cheek"); sweat(d,330,1100,t,1.2)
        boom(fr,820,1200,"ปัง!",96,pop(lt,0.5),col=WHITE,rot=-8)
    elif sc=="year":
        d.rectangle((0,0,W,H),fill=(245,215,160)); speedlines(d,540,800,t,col=(225,190,130),n=26)
        s=pop(lt,0.2,0.4); text_c(d,540,420,"~200",int(300*min(s,1.1)),fill=POSTRED,stroke=14)
        text_c(d,540,760,"ปีก่อน",160,fill=INK,stroke=0)
        capbox(d,60,150,"เล่ากันว่า...",66,bg=WHITE)
        matchbox(fr,300,1240,0.6,rot=-8); match(fr,760,1230,0.7,rot=15)
        d.rectangle((0,0,W,H),outline=(120,80,40),width=24)
    elif sc=="thai":
        panel(d,(20,140,1060,820),NAV2); panel(d,(20,840,1060,1520),(60,20,120))
        text_c(d,540,230,"ไม้ขีด",170,fill=NYEL,stroke=12,sc=NPINK)
        capbox(d,160,520,"= ต้องขีด",72,bg=WHITE); match(fr,880,520,0.6,rot=40)
        if pop(lt,1.6):
            text_c(d,540,920,"ไฟ",170,fill=NCY,stroke=12,sc=NAV)
            capbox(d,160,1200,"= ลุกเป็นไฟ",72,bg=WHITE); flame(fr,880,1330,0.7,t)
        aon(fr,200,1540,360,t,"happy",arm="point") if False else None
    elif sc=="payoff":
        burst(d,540,760,NAV,NAV2,t); speedlines(d,540,760,t,col=NCY); sparkles(d,t)
        matchbox(fr,330,820,1.0,rot=-6); match(fr,780,780,1.1,rot=12,lit=True,t=t)
        aon(fr,500,1540,760,t,"happy",squash=0.04*abs(math.sin(t*6)))
        capbox(d,60,150,"เผลอขูด → ของใช้ทุกบ้าน".replace("→","="),62,bg=NYEL)
        if pop(lt,1.0): boom(fr,830,430,"อ๋อ!",90,pop(lt,1.0),col=WHITE,rot=-8)
    elif sc=="laugh":
        burst(d,540,900,NAV2,(90,45,170),t)
        candle(fr,800,1050,1.2,t)
        aon(fr,300,1540,880,t,"happy",squash=0.05*abs(math.sin(t*9)))
        capbox(d,60,150,"ขอบคุณนักเคมีด้วยนะ",64,bg=WHITE)
        boom(fr,300,560,"ฮ่าๆ",84,pop(lt,0.3),col=WHITE,rot=-8)
    elif sc=="cta":
        burst(d,540,800,NAV,NPINK,t); sparkles(d,t)
        aon(fr,540,1450,900,t,"happy",arm="wave",squash=0.04*abs(math.sin(t*6)))
        s=pop(lt,0.2)
        if s:
            bw,bh=int(760*min(s,1.1)),int(170*min(s,1.1))
            d.rounded_rectangle((540-bw//2,330-bh//2,540+bw//2,330+bh//2),radius=bh//2,fill=WHITE,outline=BLK,width=10)
            text_c(d,540,330-int(62*min(s,1.1)),"กดติดตาม",int(96*min(s,1.1)),fill=NPINK,stroke=0)
        text_c(d,540,150,"บ่าวอ้น อินดี้",90,fill=NYEL,stroke=10)
    fr.alpha_composite(HT)
    if zoom!=1.0 or shake!=(0,0):
        z=fr.resize((int(W*zoom),int(H*zoom))); ox=(z.width-W)//2+shake[0]; oy=(z.height-H)//2+shake[1]
        fr=Image.new("RGBA",(W,H),BLK); fr.alpha_composite(z,(-ox,-oy))
    d=ImageDraw.Draw(fr); subtitle(d,t); chrome(d,t)
    return fr.convert("RGB")

def sfx():
    ev=[]
    for i,(a,b,_) in enumerate(T):
        kind={"hook":"boom","rewind":"rewind","spark":"boom","payoff":"ding","cta":"ding","strike":"pop","thai":"pop","chemist":"pop"}.get(SC[i],"whoosh")
        ev.append((max(0,a-0.1),kind))
    gens={"pop":"sine=f=900:d=0.12,afade=t=out:st=0.02:d=0.1,asetrate=44100*1.5,aresample=44100,volume=0.5",
          "whoosh":"anoisesrc=d=0.35:c=pink:a=0.5,highpass=f=800,afade=t=in:d=0.15,afade=t=out:st=0.15:d=0.2,volume=0.35",
          "ding":"sine=f=1568:d=0.7,afade=t=out:st=0.05:d=0.65,volume=0.35",
          "boom":"sine=f=70:d=0.5,afade=t=out:st=0.05:d=0.45,volume=0.9",
          "rewind":"anoisesrc=d=0.7:c=white:a=0.4,bandpass=f=2500,tremolo=f=18:d=0.9,afade=t=out:st=0.4:d=0.3,volume=0.4"}
    ins=["-i",f"{B}/voice.mp3"]; fl=["[0]aresample=44100,aformat=channel_layouts=mono,volume=1.0[v]"]
    for j,(st,kind) in enumerate(ev):
        ins+=["-f","lavfi","-i",gens[kind]]; fl.append(f"[{j+1}]aformat=channel_layouts=mono,adelay={int(st*1000)}[s{j}]")
    fl.append("[v]"+"".join(f"[s{j}]" for j in range(len(ev)))+f"amix={len(ev)+1}:normalize=0,apad,atrim=0:{DUR:.2f},loudnorm=I=-14:TP=-1.5[out]")
    subprocess.run(["ffmpeg","-y","-loglevel","error"]+ins+["-filter_complex",";".join(fl),"-map","[out]","-ar","44100","-ac","2",f"{B}/mix.wav"],check=True)

if __name__=="__main__":
    m=sys.argv[1]
    if m=="stills":
        ims=[render(float(x)).resize((360,640)) for x in sys.argv[2:]]
        sh=Image.new("RGB",(360*len(ims),640))
        for i,im in enumerate(ims): sh.paste(im,(i*360,0))
        sh.save(f"{B}/sheet.jpg",quality=85)
    elif m=="video":
        N=int(DUR*FPS)
        p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i",f"{B}/mix.wav",
            "-c:v","libx264","-preset","veryfast","-crf","21","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","-shortest","-movflags","+faststart",f"{B}/test.mp4"],stdin=subprocess.PIPE)
        for f in range(N): p.stdin.write(render(f/FPS).tobytes())
        p.stdin.close(); p.wait()
    elif m=="sfx": sfx()
