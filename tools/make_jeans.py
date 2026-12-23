import math, subprocess, sys, os, json, random
from multiprocessing import Pool
from PIL import ImageFilter
from PIL import Image, ImageDraw, ImageFont
# Short clip: why jeans/denim are named after cities. Look: neon night-market glow. Mascot: บ่าวอ้น
W,H,FPS=1080,1920,30
F="/usr/share/fonts/opentype/tlwg/Loma-Bold.otf"
_fc={}
def font(s):
    s=max(8,int(s))
    if s not in _fc: _fc[s]=ImageFont.truetype(F,s,layout_engine=ImageFont.Layout.RAQM)
    return _fc[s]
B=os.environ.get("BUILD","/home/claude/build_j")
BLK=(15,15,20); WHITE=(255,255,255); YEL=(255,214,0); RED=(232,40,50); BLUE=(30,110,230); SKY=(80,190,255)
ORG=(255,130,20); PINK=(255,90,150); GRN=(40,190,90); CREAM=(255,246,220); SKIN=(255,214,170); NAVY=(20,30,70)

T=json.load(open(f"{B}/timing.json"))   # list of [start,end,text]
DUR=T[-1][1]+1.6
# scene per line
SC=["hook","rewind","what","how","sailor","gen","denim","means","twocity","sum","closet","cta"]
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

# ---------- neon night-market look
NPK=(255,40,160); NCY=(0,230,255); NLM=(150,255,60); NPU=(120,60,255); NBG1=(16,6,44); NBG2=(78,18,120); DEN=(36,84,170); DEN2=(70,130,220)
_gl={}
def neon_layer(txt,size,col):
    k=(txt,size,col)
    if k in _gl: return _gl[k]
    f=font(size); w=int(f.getlength(txt))+120; h=int(size*1.9)+120
    L=Image.new("RGBA",(w,h),(0,0,0,0)); d=ImageDraw.Draw(L)
    d.text((60,60),txt,font=f,fill=col,stroke_width=10,stroke_fill=col)
    g1=L.filter(ImageFilter.GaussianBlur(22)); g2=L.filter(ImageFilter.GaussianBlur(8))
    out=Image.new("RGBA",(w,h),(0,0,0,0)); out.alpha_composite(g1); out.alpha_composite(g1); out.alpha_composite(g2)
    d=ImageDraw.Draw(out); d.text((60,60),txt,font=f,fill=(255,255,255),stroke_width=3,stroke_fill=col)
    _gl[k]=out; return out
def neon(fr,cx,cy,txt,size,col,t=0,flick=True,s=1.0):
    im=neon_layer(txt,int(size),col)
    if s!=1.0: im=im.resize((max(1,int(im.width*s)),max(1,int(im.height*s))))
    if flick and (int(t*9)%23==0): im=im.point(lambda v:int(v*0.55))
    fr.alpha_composite(im,(int(cx-im.width/2),int(cy-im.height/2)))
def vgrad(c1,c2,h=H,w=W):
    g=Image.new("RGBA",(1,h)); 
    for y in range(h):
        u=y/(h-1); g.putpixel((0,y),tuple(int(c1[i]*(1-u)+c2[i]*u) for i in range(3))+(255,))
    return g.resize((w,h))
_bg={}
def market_strip():
    if "m" in _bg: return _bg["m"]
    S=Image.new("RGBA",(W*2,H)); S.alpha_composite(vgrad(NBG1,NBG2,H,W*2)); d=ImageDraw.Draw(S); rnd=random.Random(3)
    for off in (0,W):
        # skyline
        for x,hh in [(0,380),(170,520),(360,330),(520,600),(720,430),(900,560)]:
            d.rectangle((off+x,1230-hh,off+x+160,1230),fill=(28,12,70))
            for wy in range(1230-hh+30,1200,70):
                for wx in (x+25,x+95):
                    if rnd.random()<0.5: d.rectangle((off+wx,wy,off+wx+28,wy+36),fill=(255,200,90) if rnd.random()<0.6 else (120,230,255))
        # stalls
        for x,col in [(30,NPK),(380,NCY),(730,NLM)]:
            d.polygon([(off+x,1000),(off+x+300,1000),(off+x+330,1090),(off+x-30,1090)],fill=col,outline=BLK)
            for k in range(5): d.polygon([(off+x-30+k*72,1090),(off+x+k*60+42,1000),(off+x+k*60+60,1000),(off+x-30+k*72+72,1090)],fill=WHITE) if k%2==0 else None
            d.rectangle((off+x,1090,off+x+300,1280),fill=(40,16,80),outline=BLK,width=5)
            d.rectangle((off+x+10,1120,off+x+290,1170),fill=(255,220,150))
    d.rectangle((0,1280,W*2,H),fill=(24,8,56))
    for y in range(1300,H,38): d.line((0,y,W*2,y),fill=(60,24,110),width=3)
    for x in range(0,W*2,220): d.polygon([(x,1280),(x+40,1280),(x+120,H),(x-80,H)],fill=(34,14,76))
    _bg["m"]=S; return S
def market(fr,pan):
    S=market_strip(); x=int(pan)%W; fr.alpha_composite(S.crop((x,0,x+W,H)))
def bulbs(fr,t,y0=170):
    d=ImageDraw.Draw(fr)
    d.line([(x,y0+55*math.sin(x/W*math.pi)) for x in range(0,W+1,20)],fill=(10,10,14),width=5)
    for i in range(14):
        x=i*80+20; y=y0+55*math.sin(x/W*math.pi)+10
        col=[YEL,NPK,NCY,NLM][i%4]; on=0.6+0.4*math.sin(t*5+i*1.7)
        r=int(26*on); d.ellipse((x-r,y-r,x+r,y+r),fill=col+(70,)); d.ellipse((x-11,y-11,x+11,y+11),fill=col,outline=BLK,width=2)
def sparkle(d,x,y,r,col=WHITE):
    d.polygon([(x,y-r),(x+r*0.22,y-r*0.22),(x+r,y),(x+r*0.22,y+r*0.22),(x,y+r),(x-r*0.22,y+r*0.22),(x-r,y),(x-r*0.22,y-r*0.22)],fill=col,outline=BLK)
def sparkles(d,t,pts,col=YEL):
    for i,(x,y) in enumerate(pts):
        r=18+14*abs(math.sin(t*5+i*2)); sparkle(d,x,y,r,col)

def jeans(fr,cx,cy,s,rot=0,face=None,col=DEN,t=0):
    L=Image.new("RGBA",(int(520*s),int(700*s)),(0,0,0,0)); d=ImageDraw.Draw(L)
    def S(*v): return [x*s for x in v]
    lw=int(10*s)
    d.polygon(S(70,40,450,40,480,660,300,660,260,260,220,660,40,660),fill=col,outline=BLK,width=lw)
    d.polygon(S(70,40,450,40,455,120,65,120),fill=DEN2,outline=BLK,width=lw)
    d.polygon(S(120,125,260,260,400,125),fill=(25,60,130),outline=BLK,width=int(6*s))
    for x in (110,260,410): d.rectangle(S(x-9,28,x+9,135),fill=DEN2,outline=BLK,width=int(4*s))
    d.ellipse(S(244,68,276,100),fill=YEL,outline=BLK,width=int(5*s))
    d.line(S(260,150,260,280),fill=YEL,width=int(6*s))
    d.arc(S(100,140,230,260),0,180,fill=YEL,width=int(6*s)); d.arc(S(290,140,420,260),0,180,fill=YEL,width=int(6*s))
    d.line(S(70,620,230,620),fill=(150,190,240),width=int(8*s)); d.line(S(300,620,470,620),fill=(150,190,240),width=int(8*s))
    if face:
        for x in (190,330):
            d.ellipse(S(x-34,330,x+34,410),fill=WHITE,outline=BLK,width=int(7*s)); d.ellipse(S(x-14,355,x+14,390),fill=BLK)
        if face=="shock": d.ellipse(S(225,430,295,500),fill=(120,20,30),outline=BLK,width=int(7*s))
        else: d.chord(S(215,420,305,490),0,180,fill=(120,20,30),outline=BLK,width=int(7*s))
    if rot: L=L.rotate(rot,expand=True,resample=Image.BICUBIC)
    fr.alpha_composite(L,(int(cx-L.width/2),int(cy-L.height/2)))
def pin(fr,cx,cy,s,col=RED,t=0):
    yy=cy+8*math.sin(t*5)
    L=Image.new("RGBA",(int(160*s),int(220*s)),(0,0,0,0)); d=ImageDraw.Draw(L)
    def S(*v): return [x*s for x in v]
    d.polygon(S(80,210,20,100,140,100),fill=col,outline=BLK); d.ellipse(S(10,10,150,150),fill=col,outline=BLK,width=int(8*s)); d.ellipse(S(52,52,108,108),fill=WHITE,outline=BLK,width=int(5*s))
    d.polygon(S(80,210,22,108,138,108),fill=col); d.line(S(20,100,80,210,140,100),fill=BLK,width=int(8*s))
    fr.alpha_composite(L,(int(cx-L.width/2),int(yy-L.height)))
def flag(d,x,y,w,h,kind):
    cs={"it":[(0,150,70),WHITE,(220,40,50)],"fr":[(30,70,200),WHITE,(220,40,50)]}[kind]
    for i,c in enumerate(cs): d.rectangle((x+i*w/3,y,x+(i+1)*w/3,y+h),fill=c)
    d.rectangle((x,y,x+w,y+h),outline=BLK,width=8)
def ship(fr,cx,cy,s,t):
    L=Image.new("RGBA",(int(760*s),int(620*s)),(0,0,0,0)); d=ImageDraw.Draw(L)
    def S(*v): return [x*s for x in v]
    d.polygon(S(40,420,720,420,620,580,150,580),fill=(150,80,36),outline=BLK,width=int(10*s))
    d.line(S(380,40,380,430),fill=(90,50,20),width=int(16*s))
    d.polygon(S(390,60,390,380,640,380),fill=CREAM,outline=BLK,width=int(8*s)); d.polygon(S(370,90,370,380,150,380),fill=WHITE,outline=BLK,width=int(8*s))
    d.polygon(S(380,40,380,0,460,20),fill=RED,outline=BLK)
    for x in (230,380,530): d.ellipse(S(x-24,470,x+24,518),fill=(255,220,120),outline=BLK,width=int(6*s))
    L=L.rotate(5*math.sin(t*2.2),resample=Image.BICUBIC)
    fr.alpha_composite(L,(int(cx-L.width/2),int(cy-L.height/2+10*math.sin(t*2.6))))
def sailor(fr,cx,cy,h,t,wave=False,mood="happy"):
    s=h/900; L=Image.new("RGBA",(int(560*s),int(900*s)),(0,0,0,0)); d=ImageDraw.Draw(L)
    def S(*v): return [x*s for x in v]
    d.polygon(S(130,780,230,780,250,890,100,890),fill=(40,70,150),outline=BLK); d.polygon(S(330,780,430,780,460,890,310,890),fill=(40,70,150),outline=BLK)
    d.rectangle(S(120,420,440,800),fill=DEN,outline=BLK,width=int(10*s))
    d.rounded_rectangle(S(100,400,460,640),radius=int(60*s),fill=WHITE,outline=BLK,width=int(10*s))
    for y in range(440,640,50): d.line(S(110,y,450,y),fill=(30,70,190),width=int(14*s))
    d.polygon(S(210,400,280,500,350,400),fill=(30,70,190),outline=BLK)
    if wave: d.line(S(450,470,540,330),fill=SKIN,width=int(46*s)); d.ellipse(S(510,280,580,350),fill=SKIN,outline=BLK,width=int(8*s))
    d.ellipse(S(120,130,440,430),fill=SKIN,outline=BLK,width=int(10*s))
    d.ellipse(S(120,60,440,230),fill=WHITE,outline=BLK,width=int(10*s)); d.rectangle(S(122,170,438,215),fill=(30,70,190),outline=BLK,width=int(6*s)); d.ellipse(S(240,100,320,160),fill=NPK,outline=BLK,width=int(5*s))
    for x in (215,345): d.ellipse(S(x-34,260,x+34,340),fill=WHITE,outline=BLK,width=int(8*s)); d.ellipse(S(x-14,285,x+14,320),fill=BLK)
    d.chord(S(220,340,340,420),0,180,fill=(120,20,30),outline=BLK,width=int(8*s))
    d.ellipse(S(130,330,185,375),fill=(255,150,150)); d.ellipse(S(375,330,430,375),fill=(255,150,150))
    fr.alpha_composite(L,(int(cx-L.width/2),int(cy-L.height)))
def scissors(fr,cx,cy,s,t):
    L=Image.new("RGBA",(int(300*s),int(220*s)),(0,0,0,0)); d=ImageDraw.Draw(L)
    def S(*v): return [x*s for x in v]
    op=abs(math.sin(t*14))*18
    d.line(S(40,110-op,260,110+10),fill=(210,210,220),width=int(18*s)); d.line(S(40,110+op,260,110-10),fill=(190,190,205),width=int(18*s))
    d.ellipse(S(0,40-op,60,100-op),outline=RED,width=int(10*s)); d.ellipse(S(0,120+op,60,180+op),outline=RED,width=int(10*s))
    fr.alpha_composite(L,(int(cx-L.width/2),int(cy-L.height/2)))
def swatch(fr,cx,cy,s,rot):
    L=Image.new("RGBA",(int(500*s),int(500*s)),(0,0,0,0)); d=ImageDraw.Draw(L)
    d.rectangle((10*s,10*s,490*s,490*s),fill=DEN,outline=BLK,width=int(12*s))
    for k in range(-500,520,34): d.line((k*s,500*s,(k+500)*s,0),fill=DEN2,width=int(10*s))
    for k in range(0,500,34): d.line((0,k*s,500*s,(k+0)*s) if False else (10*s,k*s,490*s,k*s),fill=(25,60,130),width=int(3*s))
    L=L.rotate(rot,expand=True,resample=Image.BICUBIC); fr.alpha_composite(L,(int(cx-L.width/2),int(cy-L.height/2)))
def wob(t,a=0.04,f=7): return a*abs(math.sin(t*f))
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


def card(d,cx,cy,w,h,txt,size,bg,fg=BLK,s=1.0,rot=0):
    w=int(w*s); h=int(h*s)
    d.rounded_rectangle((cx-w/2-8,cy-h/2-8,cx+w/2+8,cy+h/2+8),radius=34,fill=BLK); d.rounded_rectangle((cx-w/2,cy-h/2,cx+w/2,cy+h/2),radius=30,fill=bg)
    f=font(size*s); 
    while tw(d,txt,f)>w-30 and size>20: size-=3; f=font(size*s)
    d.text((cx-tw(d,txt,f)/2,cy-size*s*0.62),txt,font=f,fill=fg)

def render(t):
    k=scene_at(t); a=T[k][0]-0.12; lt=t-a; sc=SC[k]
    fr=Image.new("RGBA",(W,H),BLK); d=ImageDraw.Draw(fr)
    zoom=1.0+0.07*max(0,1-lt/0.3); shake=(0,0)
    if sc=="hook":
        burst(d,540,780,NPK,(120,0,200),t); speedlines(d,540,780,t)
        jeans(fr,215,860,0.62,rot=-22+8*math.sin(t*6),face="shock")
        pin(fr,905,940,1.1,col=(0,170,70),t=t)
        d=ImageDraw.Draw(fr)
        aon(fr,540,1560,1150,t,"shock",arm="cheek",squash=0.045*math.sin(t*18) if lt<0.7 else 0.01*math.sin(t*6))
        d=ImageDraw.Draw(fr); sweat(d,870,640,t,1.5); sweat(d,190,560,t+0.3,1.2)
        sparkles(d,t,[(120,430),(960,470),(860,1100),(110,1150)],col=NCY)
        s=pop(lt,0.12,0.35)
        if s:
            d.rectangle((0,120,W,340),fill=BLK)
            text_c(d,540,150,"ยีนส์ = ชื่อเมือง?!",int(118*min(s,1.1)),fill=YEL,stroke=12,sc=NPK)
        if lt<0.6: zoom=1.0+0.14*max(0,1-lt/0.4)
        shake=(int(14*math.sin(t*70)) if lt<0.5 else 0, int(10*math.cos(t*60)) if lt<0.5 else 0)
    elif sc=="rewind":
        d.rectangle((0,0,W,H),fill=(14,10,40))
        for y in range(0,H,8): d.line((0,y,W,y),fill=(40,20,90),width=2)
        off=int((lt*2400)%H)
        for k2 in range(6): d.rectangle((0,(off+k2*330)%H,W,(off+k2*330)%H+18),fill=(0,230,255,110))
        cx,cy=540,760; d.ellipse((cx-230,cy-230,cx+230,cy+230),fill=WHITE,outline=NPK,width=16)
        for h in range(12): a2=h*math.pi/6; d.line((cx+190*math.cos(a2),cy+190*math.sin(a2),cx+215*math.cos(a2),cy+215*math.sin(a2)),fill=BLK,width=8)
        a2=-t*14; d.line((cx,cy,cx+170*math.cos(a2),cy+170*math.sin(a2)),fill=RED,width=14); a3=-t*3; d.line((cx,cy,cx+110*math.cos(a3),cy+110*math.sin(a3)),fill=BLK,width=18)
        for i in range(2): x=380+i*110; d.polygon([(x,1130),(x+110,1060),(x+110,1200)],fill=YEL,outline=BLK)
        neon(fr,540,1330,"ย้อนกลับไปก่อน…",84,NCY,t,flick=False)
        shake=(int(8*math.sin(t*50)),0)
    elif sc=="what":
        market(fr,t*40); bulbs(fr,t)
        d=ImageDraw.Draw(fr)
        neon(fr,540,470,"ยีนส์",230,NPK,t)
        s=pop(lt,0.3,0.3)
        if s: card(d,540,260,760,110,"ผ้าหนา ทนทาน",64,YEL,s=min(s,1.08))
        s=pop(lt,1.6,0.3)
        if s: card(d,540,700,800,110,"สีน้ำเงิน ใครก็ใส่",60,WHITE,s=min(s,1.08))
        d.line((0,880,W,880),fill=(10,10,14),width=8)
        for i in range(4):
            sw=6*math.sin(t*2.5+i); jeans(fr,150+i*260,1070+abs(sw)*2,0.52,rot=sw,col=[DEN,(50,110,200),(30,60,130),(60,100,180)][i])
        d=ImageDraw.Draw(fr)
        aon(fr,800,1560,820,t,"happy",arm="point",squash=wob(t,0.03,6))
    elif sc=="how":
        d.rectangle((0,0,W,H),fill=BLK)
        d.rectangle((20,140,1060,820),fill=(0,150,210),outline=BLK,width=12); d.rectangle((20,840,1060,1520),fill=(255,60,170),outline=BLK,width=12)
        # panel A: work
        card(d,330,240,520,100,"ใส่ทำงาน",60,YEL)
        d.rectangle((250,420,290,720),fill=(120,70,30),outline=BLK,width=8); d.rectangle((170,400,370,470),fill=(170,170,185),outline=BLK,width=8)
        jeans(fr,720,520,0.62,rot=6*math.sin(t*3),face="happy")
        d=ImageDraw.Draw(fr)
        if pop(lt,1.1):
            s=pop(lt,1.1,0.3); card(d,330,930,520,100,"ใส่เที่ยว",60,WHITE,s=min(s,1.08))
            # sunglasses
            d.ellipse((130,1100,330,1240),fill=BLK); d.ellipse((350,1100,550,1240),fill=BLK); d.rectangle((320,1130,360,1150),fill=BLK)
            d.line((140,1120,320,1130),fill=(255,255,255,120),width=6)
            sparkles(d,t,[(150,1060),(560,1070),(340,1280)],col=YEL)
        aon(fr,830,1520,640,t,"happy",arm="wave",squash=wob(t,0.04,7))
        s=pop(lt,2.4,0.3)
        if s: boom(fr,330,1370,"หลายตัว!",64,s,col=YEL,rot=-6)
    elif sc=="sailor":
        d.rectangle((0,0,W,H),fill=(8,10,40)); d.rectangle((0,0,W,H),fill=0) if False else None
        fr.alpha_composite(vgrad((10,8,50),(30,50,140),1250)) 
        d=ImageDraw.Draw(fr)
        d.ellipse((780,200,960,380),fill=(255,250,200),outline=BLK,width=8)
        for i in range(30): d.ellipse(((i*97)%W,(i*53)%700,((i*97)%W)+6,((i*53)%700)+6),fill=WHITE)
        d.rectangle((0,1150,W,H),fill=(10,40,110))
        for r in range(7):
            yy=1180+r*55
            pts=[(x,yy+14*math.sin(x/70+t*3+r)) for x in range(0,W+1,30)]; d.line(pts,fill=NCY if r%2==0 else (60,140,255),width=6)
        ship(fr,600,860,1.0,t)
        d=ImageDraw.Draw(fr)
        s=pop(lt,0.2,0.3)
        if s: card(d,540,240,800,110,"หลายร้อยปีก่อน",64,YEL,s=min(s,1.08))
        s=pop(lt,1.8,0.3)
        if s:
            flag(d,130,370,150,100,"it"); card(d,640,420,560,100,"เจนัว • อิตาลี",56,WHITE,s=min(s,1.08))
        sailor(fr,300,1560,880,t,wave=True)
        s=pop(lt,3.2,0.3)
        if s: boom(fr,820,1330,"ผ้าหนา!",70,s,col=YEL,rot=8)
        d=ImageDraw.Draw(fr)
        if lt>3.2: 
            jeans(fr,760,1000+10*math.sin(t*4),0.4,rot=-10,face="happy")
    elif sc=="gen":
        burst(d,540,800,(60,10,140),(100,30,190),t*0.6)
        flag(d,60,170,150,100,"fr"); card(d,600,220,640,100,"คนฝรั่งเศส",58,WHITE,s=min(pop(lt,0.1,0.3),1.08) or 0.01)
        d=ImageDraw.Draw(fr)
        if lt>1.0:
            s=pop(lt,1.0,0.3); card(d,540,520,820,140,"เมือง เจนัว = Gênes",64,NCY,s=min(s,1.08))
        if lt>2.2:
            s=pop(lt,2.2,0.35); neon(fr,540,840,"Gen",250,NPK,t,s=min(s,1.1))
        if lt>2.9:
            s=pop(lt,2.9,0.35); d=ImageDraw.Draw(fr)
            d.polygon([(480,1010),(600,1010),(600,970),(680,1040),(600,1110),(600,1070),(480,1070)],fill=YEL,outline=BLK)
            neon(fr,620,1230,"JEANS",200,YEL,t,s=min(s,1.1))
            boom(fr,880,1000,"เพี้ยน!",64,s,col=NLM,rot=10)
        d=ImageDraw.Draw(fr)
        aon(fr,130,1560,400,t,"think" if lt<2.9 else "shock",arm="chin" if lt<2.9 else "cheek",squash=wob(t,0.03,6))
    elif sc=="denim":
        d.rectangle((0,0,W,H),fill=(14,50,120)); speedlines(d,540,780,t,col=(90,160,255),n=26)
        swatch(fr,540,740,1.2,t*25)
        d=ImageDraw.Draw(fr)
        neon(fr,540,360,"DENIM",170,NCY,t)
        s=pop(lt,1.5,0.3)
        if s:
            flag(d,80,1150,150,100,"fr"); card(d,640,1200,620,100,"เมืองนีมส์ ฝรั่งเศส",54,WHITE,s=min(s,1.08)); pin(fr,880,1130,0.8,col=RED,t=t)
        card(d,540,170,700,90,"ส่วนผ้า",54,YEL,s=min(pop(lt,0.15,0.3),1.08) or 0.01)
        aon(fr,200,1560,620,t,"smile",arm="point",squash=wob(t,0.03,6))
    elif sc=="means":
        d.rectangle((0,0,W,H),fill=(20,10,50)); speedlines(d,540,800,t,col=(80,40,160),n=20)
        d=ImageDraw.Draw(fr)
        card(d,540,230,760,100,"แปลว่า…",60,YEL,s=min(pop(lt,0.1,0.3),1.08) or 0.01)
        s=pop(lt,0.7,0.3)
        if s: card(d,540,520,900,150,"ผ้าจากเมืองนีมส์",70,WHITE,s=min(s,1.08))
        s=pop(lt,1.0,0.3)
        if s: neon(fr,540,760,"de Nîmes",170,NCY,t,s=min(s,1.1))
        if lt>2.0:
            p=min(1,(lt-2.0)/0.9); scissors(fr,150+p*780,980,1.1,t)
        if lt>3.0:
            s=pop(lt,3.0,0.35); neon(fr,540,1150,"denim",250,NPK,t,s=min(s,1.1))
            boom(fr,880,1000,"สั้นลง!",60,s,col=YEL,rot=8)
        d=ImageDraw.Draw(fr)
        aon(fr,880,1560,520,t,"happy" if lt>3 else "smile",squash=wob(t,0.03,6)) if lt>3.0 else None
    elif sc=="twocity":
        d.rectangle((0,0,W,H),fill=BLK)
        d.rectangle((20,140,1060,820),fill=(30,120,70),outline=BLK,width=12); d.rectangle((20,840,1060,1520),fill=(40,70,200),outline=BLK,width=12)
        flag(d,60,190,170,110,"it"); card(d,640,245,620,100,"เจนัว = JEANS",58,WHITE)
        flag(d,60,1340,170,110,"fr"); card(d,640,1395,620,100,"นีมส์ = DENIM",58,WHITE)
        s=pop(lt,0.3,0.4); jeans(fr,540,830,0.85*min(s,1.1) if s else 0.01,rot=10*math.sin(t*4),face="happy")
        d=ImageDraw.Draw(fr)
        s=pop(lt,1.6,0.3)
        if s: boom(fr,830,830,"ปัง!",90,s,col=YEL,rot=-8)
        sparkles(d,t,[(150,700),(930,560),(160,1330),(930,1380)],col=WHITE)
    elif sc=="sum":
        burst(d,540,800,(20,160,200),(10,110,170),t*0.5)
        s=pop(lt,0.8,0.3)
        if s: card(d,540,260,940,140,"ยีนส์ = เจนัว",88,YEL,s=min(s,1.08))
        s=pop(lt,2.7,0.3)
        if s: card(d,540,470,940,140,"เดนิม = นีมส์",88,WHITE,s=min(s,1.08))
        d=ImageDraw.Draw(fr)
        jeans(fr,790,1030,0.95,rot=6*math.sin(t*3),face="happy")
        aon(fr,260,1560,780,t,"smile",arm="chin",squash=wob(t,0.03,5))
        d=ImageDraw.Draw(fr); sparkles(d,t,[(560,760),(980,760),(620,1380)],col=WHITE)
    elif sc=="closet":
        market(fr,t*20); d=ImageDraw.Draw(fr)
        d.rectangle((70,330,1010,1450),fill=(120,70,40),outline=BLK,width=14); d.rectangle((110,370,970,1410),fill=(70,34,70),outline=BLK,width=8)
        d.line((110,560,970,560),fill=(200,200,210),width=12)
        for i in range(5):
            sw=5*math.sin(t*3+i); jeans(fr,210+i*165,820,0.46,rot=sw,col=[DEN,DEN2,(30,60,130),DEN,(50,110,200)][i])
        d=ImageDraw.Draw(fr)
        flag(d,230,610,110,70,"it"); flag(d,720,610,110,70,"fr")
        card(d,540,190,900,120,"ชื่อเมืองยุโรป",70,YEL,s=min(pop(lt,0.1,0.3),1.08) or 0.01)
        s=pop(lt,1.0,0.3)
        if s: card(d,540,330,900,100,"อยู่ในตู้เสื้อผ้า",60,WHITE,s=min(s,1.08))
        aon(fr,540,1560,760,t,"happy",arm="wave",squash=wob(t,0.04,6))
        d=ImageDraw.Draw(fr); sparkles(d,t,[(140,1000),(940,1000),(300,420),(780,440)],col=YEL)
        s=pop(lt,1.9,0.3)
        if s: boom(fr,830,1250,"ว้าว!",80,s,col=NLM,rot=8)
    elif sc=="cta":
        burst(d,540,800,NPK,(150,20,120),t); speedlines(d,540,800,t)
        aon(fr,540,1450,900,t,"happy",arm="wave",squash=wob(t,0.04,6))
        s=pop(lt,0.2)
        if s:
            bw,bh=int(760*min(s,1.1)),int(170*min(s,1.1))
            d.rounded_rectangle((540-bw//2,400-bh//2,540+bw//2,400+bh//2),radius=bh//2,fill=WHITE,outline=BLK,width=10)
            text_c(d,540,400-int(62*min(s,1.1)),"กดติดตาม",int(96*min(s,1.1)),fill=RED,stroke=0)
        text_c(d,540,120,"บ่าวอ้น อินดี้",90,fill=YEL,stroke=10,sc=NPK)
    fr.alpha_composite(HT)
    if zoom!=1.0 or shake!=(0,0):
        z=fr.resize((int(W*zoom),int(H*zoom))); ox=(z.width-W)//2+shake[0]; oy=(z.height-H)//2+shake[1]
        fr=Image.new("RGBA",(W,H),BLK); fr.alpha_composite(z,(-ox,-oy))
    d=ImageDraw.Draw(fr); subtitle(d,t); chrome(d,t)
    return fr.convert("RGB")

def sfx():
    ev=[]
    kinds={"hook":"boom","rewind":"rewind","gen":"ding","denim":"ding","sum":"ding","cta":"ding","closet":"ding","how":"pop","what":"pop","twocity":"pop","means":"pop"}
    for i,(a,b,_) in enumerate(T): ev.append((max(0,a-0.1),kinds.get(SC[i],"whoosh")))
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

def _rb(f): return render(f/FPS).tobytes()
if __name__=="__main__":
    m=sys.argv[1]
    if m=="stills":
        ims=[render(float(x)).resize((360,640)) for x in sys.argv[2:]]
        sh=Image.new("RGB",(360*len(ims),640))
        for i,im in enumerate(ims): sh.paste(im,(i*360,0))
        sh.save(f"{B}/sheet.jpg",quality=85)
    elif m=="video":
        N=int(DUR*FPS); out=sys.argv[2]
        p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i",f"{B}/mix.wav",
            "-c:v","libx264","-preset","veryfast","-crf","21","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","-shortest","-movflags","+faststart",out],stdin=subprocess.PIPE)
        with Pool(2) as pool:
            for b in pool.imap(_rb,range(N),chunksize=6): p.stdin.write(b)
        p.stdin.close(); p.wait()
    elif m=="sfx": sfx()
