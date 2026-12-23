import math, subprocess, sys, os, json, random
from PIL import Image, ImageDraw, ImageFont
# Short: why Thai buses are called "รถเมล์". Look: retro Thai movie-poster (sunburst rays, extruded lettering, film grain). Mascot: บ่าวอ้น
W,H,FPS=1080,1920,30
F="/usr/share/fonts/opentype/tlwg/Loma-Bold.otf"
_fc={}
def font(s):
    s=max(8,int(s))
    if s not in _fc: _fc[s]=ImageFont.truetype(F,s,layout_engine=ImageFont.Layout.RAQM)
    return _fc[s]
B="/home/claude/build_s"
BLK=(15,15,20); WHITE=(255,255,255); YEL=(255,214,0); RED=(232,40,50); BLUE=(30,110,230); SKY=(80,190,255)
ORG=(255,130,20); DRED=(160,24,34); MUST=(246,184,40); TEAL=(18,118,128); CRP=(250,236,200); INK=(34,18,16); KHK=(190,170,90); PINK=(255,90,150); GRN=(40,190,90); CREAM=(255,246,220); SKIN=(255,214,170); NAVY=(20,30,70)

T=json.load(open(f"{B}/timing.json"))   # list of [start,end,text]
DUR=T[-1][1]+1.6
# scene per line
SC=["hook","rewind","what_bus","how","think","mail","oldtime","twopanel","laugh","time","payoff","cta"]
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
# film grain overlay (3 variants)
import numpy as np
_rng=np.random.default_rng(7); GR=[]
for _k in range(3):
    a=_rng.integers(0,255,(H,W),dtype=np.uint8); al=np.where(a>250,40,np.where(a<4,35,0)).astype(np.uint8)
    rgba=np.zeros((H,W,4),np.uint8); rgba[...,0:3]=np.where(a[...,None]>128,255,0); rgba[...,3]=al
    GR.append(Image.fromarray(rgba,"RGBA"))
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

def bus(fr,cx,cy,s,t,col=BLUE,face=True,label="รถเมล์",pax=False):
    L=Image.new("RGBA",(int(760*s),int(460*s))); d=ImageDraw.Draw(L)
    def S(*v): return [x*s for x in v]
    d.rounded_rectangle(S(10,40,750,360),radius=50*s,fill=col,outline=BLK,width=int(12*s))
    for x in range(60,520,120): d.rounded_rectangle(S(x,80,x+95,180),radius=14*s,fill=(200,240,255),outline=BLK,width=int(6*s))
    d.rounded_rectangle(S(560,70,720,230),radius=20*s,fill=(200,240,255),outline=BLK,width=int(6*s))
    d.rectangle(S(10,250,750,280),fill=WHITE)
    if label: d.text((60*s,190*s),label,font=font(52*s),fill=WHITE,stroke_width=int(5*s),stroke_fill=BLK)
    if pax:
        for x in range(60,520,120):
            hc=[(255,214,170),(230,170,120),(255,190,150)][(x//120)%3]
            d.ellipse(S(x+22,100,x+72,150),fill=hc,outline=BLK,width=int(4*s)); d.chord(S(x+20,95,x+74,135),180,360,fill=BLK)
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


# ---------- poster-style helpers
def ext_text(d,cx,y,s,size,fill=MUST,shadow=DRED,depth=10,maxw=1000):
    f=font(size)
    while tw(d,s,f)>maxw and size>24: size-=3; f=font(size)
    w=tw(d,s,f); x=cx-w/2
    for k in range(depth,0,-2): d.text((x+k,y+k),s,font=f,fill=shadow,stroke_width=7,stroke_fill=INK)
    d.text((x,y),s,font=f,fill=fill,stroke_width=7,stroke_fill=INK)
def star(d,x,y,r,col=MUST):
    pts=[]
    for k in range(10):
        rr=r if k%2==0 else r*0.45; a=-math.pi/2+k*math.pi/5; pts.append((x+rr*math.cos(a),y+rr*math.sin(a)))
    d.polygon(pts,fill=col,outline=INK)
def poster_frame(d):
    d.rectangle((22,22,W-22,H-22),outline=CRP,width=12); d.rectangle((40,40,W-40,H-40),outline=INK,width=4)
    for x,y in ((40,40),(W-40,40),(40,H-40),(W-40,H-40)): star(d,x,y,26)
def sunburst(d,cx,cy,c1,c2,t,n=20):
    burst(d,cx,cy,c1,c2,t,n)
def postman(fr,cx,cy,h,t,bag=True):
    s=h/700; L=Image.new("RGBA",(int(500*s),int(700*s))); d=ImageDraw.Draw(L)
    def S(*v): return [x*s for x in v]
    d.rounded_rectangle(S(90,330,410,690),radius=int(70*s),fill=KHK,outline=INK,width=int(10*s))
    d.rectangle(S(90,480,410,510),fill=DRED)
    d.ellipse(S(80,60,420,400),fill=SKIN,outline=INK,width=int(10*s))
    d.chord(S(70,20,430,260),180,360,fill=KHK,outline=INK,width=int(8*s)); d.rectangle(S(60,150,440,185),fill=KHK,outline=INK,width=int(6*s))
    d.ellipse(S(225,95,275,140),fill=MUST,outline=INK,width=int(4*s))
    for x in (190,310): d.ellipse(S(x-26,220,x+26,280),fill=WHITE,outline=INK,width=int(6*s)); d.ellipse(S(x-10,238,x+10,262),fill=INK)
    d.polygon(S(170,330,250,300,330,330,300,350,250,335,200,350),fill=INK)
    d.arc(S(200,330,300,380),20,160,fill=INK,width=int(8*s))
    d.line(S(120,560,60,470),fill=KHK,width=int(50*s)); d.line(S(380,560,440,470),fill=KHK,width=int(50*s))
    fr.alpha_composite(L,(int(cx-L.width/2),int(cy-L.height)))
def mailbag_face(fr,cx,cy,s,t):
    mailbag(fr,cx,cy,s)
def clock(d,cx,cy,r,t):
    d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=CRP,outline=INK,width=14)
    for h in range(12): a=h*math.pi/6; d.line((cx+(r-40)*math.cos(a),cy+(r-40)*math.sin(a),cx+(r-16)*math.cos(a),cy+(r-16)*math.sin(a)),fill=INK,width=8)
    a=-t*14; d.line((cx,cy,cx+(r-50)*math.cos(a),cy+(r-50)*math.sin(a)),fill=RED,width=14); a=-t*3; d.line((cx,cy,cx+(r-100)*math.cos(a),cy+(r-100)*math.sin(a)),fill=INK,width=18)

def render(t):
    k=scene_at(t); a=T[k][0]-0.12; lt=t-a; sc=SC[k]
    fr=Image.new("RGBA",(W,H),WHITE); d=ImageDraw.Draw(fr)
    zoom=1.0; shake=(0,0)
    if sc=="hook":
        sunburst(d,540,800,DRED,(205,50,40),t); speedlines(d,540,800,t,col=MUST)
        bus(fr,830,560,0.72,t,col=TEAL)
        for i in range(5):
            p=(lt*1.1+i*0.2)%1; envelope(fr,520-p*520+i*30,560-p*220+70*math.sin(i),0.5,rot=25*math.sin(t*3+i))
        aon(fr,400,1530,1180,t,"shock",arm="cheek",squash=0.04*math.sin(t*18) if lt<0.6 else 0)
        sweat(d,820,980,t,1.6); sweat(d,150,900,t+0.3,1.3)
        if int(t*8)%2==0: star(d,900,1150,50); star(d,160,1250,34,WHITE)
        s=pop(lt,0.12,0.35)
        if s:
            d=ImageDraw.Draw(fr); d.rectangle((0,130,W,350),fill=INK); d.rectangle((0,130,W,350),outline=MUST,width=6)
            ext_text(d,540,160,"รถเมล์ ขนจดหมาย?!",int(104*min(s,1.1)))
        zoom=1.0+0.12*max(0,1-lt/0.4); shake=(int(14*math.sin(t*70)) if lt<0.5 else 0, int(10*math.cos(t*60)) if lt<0.5 else 0)
    elif sc=="rewind":
        d.rectangle((0,0,W,H),fill=(30,60,70))
        for y in range(0,H,8): d.line((0,y,W,y),fill=(45,90,100),width=2)
        off=int((lt*2600)%H)
        for k2 in range(6): d.rectangle((0,(off+k2*330)%H,W,(off+k2*330)%H+22),fill=(255,255,255,100))
        clock(d,540,720,250,t)
        for i in range(2): x=370+i*120-int((lt*600)%80); d.polygon([(x,1100),(x+110,1030),(x+110,1170)],fill=MUST,outline=INK)
        ext_text(d,540,1200,"ย้อนกลับไปก่อน…",96)
        ext_text(d,540,1340,"เรื่องมันเป็นแบบนี้",64,fill=CRP)
        shake=(int(8*math.sin(t*50)),0)
    elif sc=="what_bus":
        d.rectangle((0,0,W,H),fill=TEAL); sunburst(d,540,900,TEAL,(30,140,150),t,16); city(d,t,col=(20,70,90))
        x=1350-min(1,lt/0.8)*730; bus(fr,x,1130,1.15,t,col=MUST,pax=True)
        aon(fr,230,1520,720,t,"smile",arm="point",squash=0.03*abs(math.sin(t*6)))
        capbox(d,60,150,"รถโดยสารประจำทาง",68); capbox(d,200,290,"วิ่งตามเส้นทาง ทุกวัน",52,bg=WHITE)
    elif sc=="how":
        d.rectangle((0,0,W,H),fill=MUST); speedlines(d,540,700,t,col=(255,225,140),n=28)
        aon(fr,320,1530,800,t,"happy",arm="wave",squash=0.04*abs(math.sin(t*7)))
        bus(fr,830,1100,0.75,t,col=DRED,pax=True)
        bx,by=860,440; d.ellipse((bx-100,by-100,bx+100,by+100),fill=YEL,outline=INK,width=10); d.text((bx-34,by-52),"฿",font=font(100),fill=INK)
        for i,(n,st) in enumerate([("ขึ้นรถ",0.1),("จ่ายตังค์",0.8),("กดกริ่ง",1.7)]):
            if pop(lt,st): capbox(d,60,170+i*130,f"{i+1}. {n}",64,bg=[WHITE,CRP,PINK][i])
        s=pop(lt,2.2)
        if s: boom(fr,830,250,"ติ๊ง!",84,s)
    elif sc=="think":
        burst(d,540,900,(90,40,150),(125,70,190),t*0.5)
        aon(fr,540,1570,1150,t,"think",arm="chin")
        for i in range(3):
            s=pop(lt,0.2+i*0.3); x=[190,880,780][i]; y=[360,330,560][i]
            if s: text_c(d,x,y-60,"?",int(190*min(s,1.1)),fill=MUST,stroke=10)
        ext_text(d,540,150,"ทำไมเรียก \"รถเมล์\"?",96)
    elif sc=="mail":
        burst(d,540,700,DRED,(205,50,40),t); speedlines(d,540,700,t,col=MUST)
        s=pop(lt,0.1,0.4); envelope(fr,540,640,1.5*min(s,1.1) if s else 0.01,rot=6*math.sin(t*3))
        if pop(lt,1.3): capbox(d,120,1010,"Mail = ไปรษณีย์",76,bg=MUST)
        ext_text(d,540,140,"เมล์ = MAIL",120)
        aon(fr,880,1540,540,t,"shock",arm="point")
        if pop(lt,2.3): boom(fr,250,1340,"อ๋อ!",96,pop(lt,2.3),col=WHITE,rot=10)
    elif sc=="oldtime":
        d.rectangle((0,0,W,H),fill=(222,190,130)); sunburst(d,540,800,(222,190,130),(205,170,110),t*0.3,22)
        d.rectangle((0,1060,W,1400),fill=(70,140,170))
        for k2 in range(8): xx=(k2*160-int(t*60))%1200-60; d.arc((xx,1090,xx+140,1130),200,340,fill=WHITE,width=6)
        postman(fr,230,1020,620,t)
        bus(fr,740,880,0.66,t,col=DRED,face=False,label="")
        boat(fr,720,1240,0.8,t)
        p=min(1,lt/0.9); mailbag(fr,420+(1-p)*-0+0,330+p*480,0.6) if lt<1.0 else mailbag(fr,740,810,0.5)
        if lt>1.8:
            p2=min(1,(lt-1.8)/0.8); mailbag(fr,500+p2*220,300+p2*800,0.55) if p2<1 else mailbag(fr,720,1130,0.5)
        capbox(d,60,150,"ไปรษณีย์ยุคแรก ฝากถุงจดหมาย",56,bg=WHITE)
        if pop(lt,0.9): boom(fr,800,520,"ตุ้บ!",80,pop(lt,0.9),rot=8)
    elif sc=="twopanel":
        panel(d,(20,140,1060,820),MUST); panel(d,(20,840,1060,1520),(90,200,255))
        bus(fr,420,520,0.85,t,col=DRED,label="")
        mailbag(fr,880,440,0.7)
        capbox(d,60,170,"รถ + ถุงเมล์ = รถเมล์",60,bg=WHITE)
        s=pop(lt,1.0)
        boat(fr,420,1240,0.9,t); mailbag(fr,880,1150,0.7)
        if s: capbox(d,60,880,"เรือ + ถุงเมล์ = เรือเมล์",60,bg=WHITE)
        if pop(lt,0.2): boom(fr,920,250,"รถเมล์!",70,pop(lt,0.2),rot=-8)
    elif sc=="laugh":
        burst(d,540,800,TEAL,(30,150,160),t); 
        postman(fr,230,1480,620,t); envelope(fr,440,1050,0.55,rot=10*math.sin(t*5))
        bus(fr,740,800,0.95,t,col=DRED,label="ไปรษณีย์")
        aon(fr,820,1530,640,t,"happy",squash=0.05*abs(math.sin(t*9)))
        boom(fr,300,430,"555",100,pop(lt,0.15),col=YEL,rot=-8)
    elif sc=="time":
        d.rectangle((0,0,W,H),fill=(255,150,70)); speedlines(d,540,900,t,col=(255,200,140),n=30)
        clock(d,860,330,150,t*0.6)
        bus(fr,700,900,1.0,t,col=TEAL,pax=True)
        for i in range(4):
            p=min(1,max(0,(lt-0.2*i)/0.6)); 
            if p<1: envelope(fr,160+i*130,1330-p*160+0,0.3,rot=15*i)
        if pop(lt,0.9): capbox(d,60,190,"คนขึ้นเต็มคัน!",72,bg=WHITE)
        if pop(lt,1.6): capbox(d,60,330,"ไม่ใช่ถุงจดหมาย",56,bg=CRP)
        aon(fr,200,1530,480,t,"smile",arm="wave",squash=0.04*abs(math.sin(t*6)))
    elif sc=="payoff":
        d.rectangle((0,0,W,H),fill=(255,120,150)); sunburst(d,540,800,(255,120,150),(255,170,110),t*0.5,20); city(d,t,col=(120,40,110))
        bus(fr,560,1120,1.05,t,col=TEAL,pax=True)
        mailbag(fr,560,730,0.5)
        aon(fr,890,1530,600,t,"happy",squash=0.04*abs(math.sin(t*6)))
        ext_text(d,540,150,"ชื่อยังติดปาก!",104)
        capbox(d,60,330,"แม้ไม่ขนจดหมายแล้ว",60,bg=WHITE)
        if int(t*6)%2==0: star(d,150,640,40); star(d,930,560,34,WHITE)
    elif sc=="cta":
        burst(d,540,800,DRED,(205,50,40),t)
        aon(fr,540,1450,900,t,"happy",arm="wave",squash=0.04*abs(math.sin(t*6)))
        s=pop(lt,0.2)
        if s:
            bw,bh=int(760*min(s,1.1)),int(170*min(s,1.1))
            d.rounded_rectangle((540-bw//2,330-bh//2,540+bw//2,330+bh//2),radius=bh//2,fill=WHITE,outline=INK,width=10)
            text_c(d,540,330-int(62*min(s,1.1)),"กดติดตาม",int(96*min(s,1.1)),fill=DRED,stroke=0)
        ext_text(d,540,150,"บ่าวอ้น อินดี้",92)
    poster_frame(d)
    fr.alpha_composite(GR[int(t*12)%3])
    if zoom!=1.0 or shake!=(0,0):
        z=fr.resize((int(W*zoom),int(H*zoom))); ox=(z.width-W)//2+shake[0]; oy=(z.height-H)//2+shake[1]
        fr=Image.new("RGBA",(W,H),BLK); fr.alpha_composite(z,(-ox,-oy))
    d=ImageDraw.Draw(fr); subtitle(d,t); chrome(d,t)
    return fr.convert("RGB")

def sfx():
    ev=[]
    for i,(a,b,_) in enumerate(T):
        kind={"hook":"boom","rewind":"rewind","mail":"ding","cta":"ding","split":"pop","how":"pop","twopanel":"pop","laugh":"boing"}.get(SC[i],"whoosh")
        ev.append((max(0,a-0.1),kind))
    ev+=[(T[3][0]+2.2,"ding"),(T[6][0]+0.9,"pop"),(T[5][0]+2.3,"ding")]
    gens={"pop":"sine=f=900:d=0.12,afade=t=out:st=0.02:d=0.1,asetrate=44100*1.5,aresample=44100,volume=0.5",
          "whoosh":"anoisesrc=d=0.35:c=pink:a=0.5,highpass=f=800,afade=t=in:d=0.15,afade=t=out:st=0.15:d=0.2,volume=0.35",
          "ding":"sine=f=1568:d=0.7,afade=t=out:st=0.05:d=0.65,volume=0.35",
          "boing":"sine=f=420:d=0.35,vibrato=f=14:d=0.8,afade=t=out:st=0.1:d=0.25,volume=0.45",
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
        ims=[render(float(x)).resize((270,480)) for x in sys.argv[2:]]
        cols=6; rows=(len(ims)+cols-1)//cols
        sh=Image.new("RGB",(270*cols,480*rows))
        for i,im in enumerate(ims): sh.paste(im,((i%cols)*270,(i//cols)*480))
        sh.save(f"{B}/sheet.jpg",quality=85)
    elif m=="video":
        N=int(DUR*FPS)
        p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i",f"{B}/mix.wav",
            "-c:v","libx264","-preset","veryfast","-crf","23","-maxrate","7M","-bufsize","14M","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","-shortest","-movflags","+faststart",sys.argv[2]],stdin=subprocess.PIPE)
        for f in range(N): p.stdin.write(render(f/FPS).tobytes())
        p.stdin.close(); p.wait()
    elif m=="sfx": sfx()
