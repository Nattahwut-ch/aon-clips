import math, subprocess, sys, os, json, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
# Short: Thai words from Portuguese (สบู่ ขนมปัง เลหลัง). Look: sticker/doodle on bright dotted background.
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

T=json.load(open(f"{B}/timing.json"))   # list of [start,end,text]
DUR=T[-1][1]+1.6
# scene per line
SC=["hook","rewind","think","what","how","ship","cargo","soap","sim","bread","crowd","payoff","cta"]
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
    for x in range((y//22)%2*11,W,22): _d.ellipse((x-4,y-4,x+4,y+4),fill=(255,255,255,40))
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
def stick(im,w=8):
    base=Image.new("RGBA",(im.width+2*w,im.height+2*w),(0,0,0,0)); m=Image.new("L",base.size,0); m.paste(im.split()[3],(w,w))
    m=m.filter(ImageFilter.MaxFilter(2*w+1)); base.paste(Image.new("RGBA",base.size,(255,255,255,255)),(0,0),m); base.alpha_composite(im,(w,w)); return base
def aon(fr,cx,cy,h,t,mood="smile",arm=None,squash=0.0):
    blink=(t%3.1)<0.12 and mood!="shock"
    key=(mood,blink,arm,h)
    if key not in _AC: _AC[key]=stick(aon_sprite(mood,blink,arm,h),8)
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


# ---------- props (sticker style, cached)
_PC={}
def prop(kind,s,t=0,**k):
    key=(kind,round(s*20)/20,tuple(sorted(k.items())))
    if key in _PC: return _PC[key]
    s=key[1]; L=Image.new("RGBA",(int(520*s),int(420*s))); d=ImageDraw.Draw(L)
    def S(*v): return [x*s for x in v]
    lw=int(9*s)
    if kind=="soap":
        d.rounded_rectangle(S(30,120,490,360),radius=70*s,fill=(255,120,190),outline=BLK,width=lw)
        d.rounded_rectangle(S(60,140,300,200),radius=28*s,fill=(255,190,225))
        for (x,y,r) in [(90,70,40),(180,40,26),(420,80,34),(350,30,22)]:
            d.ellipse(S(x-r,y-r,x+r,y+r),fill=(200,240,255),outline=BLK,width=int(5*s))
        for x in (190,330): d.ellipse(S(x-30,200,x+30,270),fill=WHITE,outline=BLK,width=int(6*s)); d.ellipse(S(x-12,225,x+12,258),fill=BLK)
        d.arc(S(220,260,300,320),20,160,fill=BLK,width=int(8*s))
    elif kind=="bread":
        d.rounded_rectangle(S(30,110,490,370),radius=120*s,fill=(235,160,60),outline=BLK,width=lw)
        d.rounded_rectangle(S(60,130,300,190),radius=28*s,fill=(255,205,120))
        for x in (170,260,350): d.arc(S(x-40,120,x+40,200),200,340,fill=BLK,width=int(7*s))
        for x in (190,330): d.ellipse(S(x-30,210,x+30,280),fill=WHITE,outline=BLK,width=int(6*s)); d.ellipse(S(x-12,235,x+12,268),fill=BLK)
        d.chord(S(230,280,290,340),0,180,fill=(120,20,30),outline=BLK,width=int(5*s))
    elif kind=="gavel":
        d.rounded_rectangle(S(60,40,360,170),radius=24*s,fill=(150,90,40),outline=BLK,width=lw)
        d.rectangle(S(160,160,230,400),fill=(190,130,70),outline=BLK,width=lw)
        d.rectangle(S(100,50,130,160),fill=YEL)
    elif kind=="ship":
        d.polygon(S(30,250,490,250,420,380,100,380),fill=(150,80,40),outline=BLK)
        d.line(S(30,250,490,250,420,380,100,380,30,250),fill=BLK,width=lw)
        d.line(S(260,20,260,250),fill=BLK,width=int(12*s))
        d.polygon(S(270,30,270,200,430,200),fill=WHITE,outline=BLK); d.polygon(S(250,50,250,200,110,200),fill=(255,235,200),outline=BLK)
        d.rectangle(S(255,20,330,50),fill=RED,outline=BLK)
        for x in (150,260,370): d.ellipse(S(x-18,285,x+18,321),fill=(200,240,255),outline=BLK,width=int(5*s))
    im=stick(L,6); _PC[key]=im; return im
def put(fr,im,cx,cy,rot=0,squash=0.0):
    if squash: im=im.resize((int(im.width*(1+squash)),int(im.height*(1-squash))))
    if rot: im=im.rotate(rot,expand=True,resample=Image.BICUBIC)
    fr.alpha_composite(im,(int(cx-im.width/2),int(cy-im.height/2)))
def bg(d,c1,c2,t,step=64,r=7):
    d.rectangle((0,0,W,H),fill=c1); ox=int(t*20)%step
    for y in range(-step,H+step,step):
        for x in range(-step+(y//step%2)*step//2,W+step,step): d.ellipse((x+ox-r,y-r,x+ox+r,y+r),fill=c2)
def waves(d,y,t,col=(40,120,230)):
    d.rectangle((0,y,W,H),fill=col)
    for k in range(-1,8): xx=k*170-int(t*120)%170; d.arc((xx,y-40,xx+170,y+40),180,360,fill=WHITE,width=8)
def arrow(d,x1,y,x2,col=BLK):
    d.line((x1,y,x2,y),fill=col,width=18); d.polygon([(x2+40,y),(x2-10,y-40),(x2-10,y+40)],fill=col)

# ---------- scenes
def render(t):
    k=scene_at(t); a=T[k][0]-0.12; lt=t-a; sc=SC[k]
    fr=Image.new("RGBA",(W,H),WHITE); d=ImageDraw.Draw(fr)
    zoom=1.0; shake=(0,0); bob=lambda f=6,a_=0.05: a_*abs(math.sin(t*f))
    if sc=="hook":
        burst(d,540,800,(255,60,150),(255,120,190),t); speedlines(d,540,800,t)
        aon(fr,540,1540,1150,t,"shock",arm="cheek",squash=0.04*math.sin(t*18) if lt<0.6 else 0)
        put(fr,prop("soap",0.8),190,640+20*math.sin(t*5),rot=12*math.sin(t*3)); put(fr,prop("bread",0.8),890,660+20*math.cos(t*5),rot=-12*math.sin(t*3))
        sweat(d,860,700,t,1.5); sweat(d,230,840,t+0.3,1.2)
        s=pop(lt,0.12,0.35)
        if s:
            d.rectangle((0,110,W,430),fill=BLK)
            text_c(d,540,130,"สบู่ ขนมปัง",int(130*min(s,1.1)),fill=YEL,stroke=10,sc=RED)
            text_c(d,540,275,"คำโปรตุเกส?!",int(130*min(s,1.1)),fill=WHITE,stroke=10,sc=RED)
        zoom=1.0+0.12*max(0,1-lt/0.4); shake=(int(14*math.sin(t*70)) if lt<0.5 else 0,int(10*math.cos(t*60)) if lt<0.5 else 0)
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
    elif sc=="think":
        bg(d,(40,190,170),(90,225,205),t)
        aon(fr,540,1540,1100,t,"think",arm="chin")
        for i in range(3):
            s=pop(lt,0.2+i*0.25); x=[200,860,780][i]; y=[420,380,640][i]
            if s: text_c(d,x,y-60,"?",int(170*min(s,1.1)),fill=YEL,stroke=10)
        put(fr,prop("soap",0.5),170,230+10*math.sin(t*4),rot=-10); put(fr,prop("bread",0.5),900,210+10*math.cos(t*4),rot=10)
        text_c(d,540,330,"มาจากไหนนะ?",100,fill=WHITE,stroke=10)
    elif sc=="what":
        bg(d,(255,205,40),(255,235,130),t)
        aon(fr,260,1540,760,t,"smile",arm="point",squash=bob())
        s=pop(lt,0.15,0.4)
        if s: text_c(d,540,170,"คำยืม",int(230*min(s,1.1)),fill=RED,stroke=14)
        capbox(d,500,560,"ภาษาอื่น",70,bg=(90,200,255)); arrow(d,640,760,820)
        if pop(lt,0.9): capbox(d,520,900,"ภาษาไทย",70,bg=WHITE)
        if pop(lt,1.6): boom(fr,780,1250,"ยืมมา!",80,pop(lt,1.6),col=YEL,rot=-8)
    elif sc=="how":
        bg(d,(255,130,40),(255,175,90),t)
        aon(fr,330,1540,760,t,"happy",arm="wave",squash=bob(7,0.04))
        put(fr,prop("soap",0.95),780,450+25*math.sin(t*5),rot=8*math.sin(t*3))
        put(fr,prop("bread",0.95),780,880+25*math.cos(t*5),rot=-8*math.sin(t*3))
        if pop(lt,0.3): capbox(d,60,170,"ใช้ทุกวัน!",72,bg=WHITE)
        if pop(lt,1.6): boom(fr,250,720,"ไม่รู้ตัว!",76,pop(lt,1.6),col=YEL,rot=-6)
    elif sc=="ship":
        bg(d,(110,205,255),(170,230,255),t); waves(d,1050,t)
        x=1250-min(1,lt/1.2)*750; put(fr,prop("ship",1.7),x,860+14*math.sin(t*3),rot=3*math.sin(t*2))
        aon(fr,270,1540,620,t,"smile",arm="point",squash=bob())
        capbox(d,60,160,"ราว 500 ปีก่อน",68,bg=YEL); 
        if pop(lt,1.0): capbox(d,60,300,"โปรตุเกส ถึง อยุธยา",62,bg=WHITE)
    elif sc=="cargo":
        bg(d,(255,230,120),(255,245,190),t)
        put(fr,prop("ship",1.0),540,360+10*math.sin(t*3))
        s1=pop(lt,0.3); s2=pop(lt,0.9)
        if s1: put(fr,prop("soap",1.0*min(s1,1.1)),290,880)
        if s2: put(fr,prop("bread",1.0*min(s2,1.1)),790,880)
        if s1: boom(fr,300,1150,"สบู่!",84,s1,col=(255,150,200),rot=-8)
        if s2: boom(fr,800,1150,"ปัง!",84,s2,col=(255,200,90),rot=8)
        aon(fr,540,1540,420,t,"happy",squash=bob())
    elif sc=="soap":
        bg(d,(255,110,180),(255,160,210),t)
        put(fr,prop("soap",1.5),540,480+14*math.sin(t*4),rot=6*math.sin(t*2.5))
        text_c(d,540,150,"สบู่",190,fill=WHITE,stroke=14)
        s=pop(lt,0.9,0.4)
        if s: capbox(d,60,860,"โปรตุเกส: sabão",68,bg=YEL); text_c(d,390,1010,"ซา-เบา",int(170*min(s,1.1)),fill=YEL,stroke=14,sc=BLK,maxw=700)
        aon(fr,900,1540,400,t,"happy",squash=bob())
    elif sc=="sim":
        panel(d,(20,140,1060,820),(255,160,210)); panel(d,(20,840,1060,1520),(120,220,255))
        put(fr,prop("soap",0.9),270,480,rot=-6); text_c(d,720,360,"สบู่",190,fill=WHITE,stroke=12)
        text_c(d,720,560,"ซา-เบา",110,fill=YEL,stroke=10)
        put(fr,prop("bread",0.9),270,1180,rot=6); text_c(d,720,1030,"ขนมปัง",150,fill=WHITE,stroke=12)
        text_c(d,720,1220,"pão = ปัง",110,fill=YEL,stroke=10)
        s=pop(lt,0.3)
        if s: boom(fr,540,830,"คล้ายมาก!",76,s,col=YEL,rot=-4)
    elif sc=="bread":
        bg(d,(255,170,50),(255,205,110),t)
        put(fr,prop("bread",1.6),540,520+14*math.sin(t*4),rot=5*math.sin(t*2.5))
        text_c(d,540,140,"ขนม + ปัง",170,fill=WHITE,stroke=14)
        s=pop(lt,1.0,0.4)
        if s: capbox(d,120,900,"ปัง = pão (ขนมปังโปรตุเกส)",58,bg=WHITE); boom(fr,830,1150,"ปัง!",100,s,col=YEL,rot=8)
        aon(fr,230,1540,560,t,"smile",arm="point",squash=bob())
    elif sc=="crowd":
        bg(d,(120,90,230),(160,130,250),t)
        for i,(x,h,mo) in enumerate([(200,640,"happy"),(540,820,"smile"),(880,600,"happy")]):
            aon(fr,x,1540,h,t+i*0.4,mo,arm="wave" if i!=1 else None,squash=bob(6+i,0.05))
        for i,(txt,x,y,c) in enumerate([("ขอสบู่!",260,330,(255,150,200)),("ขนมปัง!",720,260,(255,200,90)),("เลหลัง!",500,520,WHITE)]):
            if pop(lt,0.2+i*0.55): capbox(d,x-150,y,txt,70,bg=c)
        put(fr,prop("gavel",0.7),880,820+20*math.sin(t*6),rot=-25)
    elif sc=="payoff":
        burst(d,540,780,(255,190,0),(255,225,90),t); speedlines(d,540,780,t)
        for i,(txt,c) in enumerate([("สบู่",(255,150,200)),("ขนมปัง",(255,200,90)),("เลหลัง",(190,150,250))]):
            if pop(lt,0.3+i*0.6): capbox(d,140,150+i*150,txt,84,bg=c)
        put(fr,prop("gavel",1.0),820,330+20*math.sin(t*6),rot=-20)
        s=pop(lt,2.4)
        if s: boom(fr,540,740,"โปรตุเกสฝาก!",76,s,col=WHITE,rot=-4)
        aon(fr,540,1540,640,t,"happy",arm="wave",squash=bob(6,0.04))
    elif sc=="cta":
        burst(d,540,800,RED,(255,90,90),t)
        aon(fr,540,1450,900,t,"happy",arm="wave",squash=bob(6,0.04))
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
        kind={"hook":"boom","rewind":"rewind","payoff":"ding","cta":"ding","cargo":"pop","soap":"pop","sim":"ding","bread":"pop","how":"pop","what":"pop"}.get(SC[i],"whoosh")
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

def _r(i): return render(i/FPS).tobytes()
if __name__=="__main__":
    m=sys.argv[1]
    if m=="stills":
        ims=[render(float(x)).resize((270,480)) for x in sys.argv[2:]]
        sh=Image.new("RGB",(270*7,480*((len(ims)+6)//7)))
        for i,im in enumerate(ims): sh.paste(im,((i%7)*270,(i//7)*480))
        sh.save(f"{B}/sheet.jpg",quality=85)
    elif m=="video":
        from multiprocessing import Pool
        N=int(DUR*FPS); out=sys.argv[2]
        p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i",f"{B}/mix.wav",
            "-c:v","libx264","-preset","veryfast","-crf","21","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","-shortest","-movflags","+faststart",out],stdin=subprocess.PIPE)
        with Pool(os.cpu_count()) as pool:
            for b in pool.imap(_r,range(N),chunksize=8): p.stdin.write(b)
        p.stdin.close(); p.wait()
    elif m=="sfx": sfx()
