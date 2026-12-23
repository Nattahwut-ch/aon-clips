import math, subprocess, sys, os, json, random
from PIL import Image, ImageDraw, ImageFont
# Short: why "โอเลี้ยง" is called that (โอ=ดำ, เลี้ยง=เย็น, Teochew). Look: comic-book panels + halftone. Mascot = บ่าวอ้น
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

T=[[0.03,2.96,"[excited] รู้ไหม โอเลี้ยง ไม่ได้แปลว่า ใครเลี้ยงนะ!"],[3.42,4.08,"ย้อนกลับไปก่อน…"],
[4.66,8.79,"[excited] โอเลี้ยง คือ กาแฟดำ ใส่น้ำแข็ง เครื่องดื่มยอดฮิต ริมทาง"],[8.99,13.90,"ร้านกาแฟโบราณ ชงกาแฟผง กับน้ำตาล เทใส่แก้ว ใส่น้ำแข็งเต็มแก้ว"],
[14.14,17.63,"บ่าวอ้น ก็สั่งทุกเช้า ไม่เคยสงสัยเลย ว่าชื่อมาจากไหน"],[17.98,20.40,"แต่จริงๆ แล้ว มันเป็นคำ ภาษาจีนแต้จิ๋ว"],[20.67,21.69,"โอ แปลว่า ดำ"],[22.05,23.04,"เลี้ยง แปลว่า เย็น"],
[23.39,27.19,"รวมกัน ก็คือ กาแฟดำเย็น! ตรงตัวสุดๆ"],[27.68,29.99,"[laughs softly] บ่าวอ้น เคยคิดว่า โอ้โห ใครเลี้ยง"],[30.37,33.25,"สรุปแล้ว ไม่ใช่ ใครเลี้ยง แต่คือ ดำเย็น!"],[33.66,36.30,"ชอบคลิปแบบนี้ กดติดตาม บ่าวอ้น อินดี้ ไว้เลยครับ!"]]
DUR=T[-1][1]+1.6
# scene per line
SC=["hook","rewind","what","brew","morning","reveal","o","liang","combine","funny","payoff","cta"]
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

COF=(60,30,18); COF2=(110,60,35); ICE=(200,240,255)
def glass(fr,cx,cy,s,t,face="smile",fill=1.0,liq=COF,shades=False,frost=False):
    L=Image.new("RGBA",(int(520*s),int(760*s))); d=ImageDraw.Draw(L)
    def S(*v): return [x*s for x in v]
    d.polygon(S(70,120,450,120,400,720,120,720),fill=(235,248,255,255),outline=BLK)
    top=720-(600*fill)
    d.polygon(S(70+ (120-top+120)*0 ,top,450,top,400,720,120,720) if False else S(120+ (top-120)/600*(-50)*-1*0+ (70-120)*(720-top)/600*-1*0 + 0,top,0,0,0,0) if False else S(100,top,430,top,400,720,120,720),fill=liq)
    for k in range(4):
        x=170+k*60+8*math.sin(t*3+k); y=top+40+((k*90+t*40)%140)
        if fill>0.5: d.rounded_rectangle(S(x,y,x+85,y+85),radius=14*s,fill=(ICE[0],ICE[1],ICE[2],200),outline=BLK,width=int(5*s))
    d.polygon(S(70,120,450,120,400,720,120,720),outline=BLK,fill=None,width=int(14*s)) if False else d.line(S(70,120,120,720,400,720,450,120,70,120),fill=BLK,width=int(14*s),joint="curve")
    d.line(S(110,160,150,640),fill=(255,255,255,170),width=int(16*s))
    d.line(S(330,120,380,-40),fill=RED,width=int(22*s)); d.line(S(330,120,380,-40),fill=BLK,width=int(4*s))
    if fill>0.6:
        ey=330
        for x in (210,310):
            if face=="shock": d.ellipse(S(x-38,ey-48,x+38,ey+48),fill=WHITE,outline=BLK,width=int(8*s)); d.ellipse(S(x-12,ey-12,x+12,ey+12),fill=BLK)
            else: d.ellipse(S(x-30,ey-40,x+30,ey+40),fill=WHITE,outline=BLK,width=int(8*s)); d.ellipse(S(x-12,ey-12,x+14,ey+16),fill=BLK)
        if shades: d.rounded_rectangle(S(150,ey-40,370,ey+20),radius=18*s,fill=BLK); d.line(S(260,ey-30,260,ey),fill=WHITE,width=int(4*s))
        if face=="shock": d.ellipse(S(225,420,295,500),fill=(120,20,30),outline=BLK,width=int(8*s))
        else: d.chord(S(205,400,315,490),0,180,fill=(120,20,30),outline=BLK,width=int(8*s))
        d.ellipse(S(150,400,200,435),fill=(255,150,150,200)); d.ellipse(S(320,400,370,435),fill=(255,150,150,200))
    fr.alpha_composite(L,(int(cx-L.width/2),int(cy-L.height)))
def ice_cube(fr,x,y,s,rot):
    L=Image.new("RGBA",(int(120*s),int(120*s))); d=ImageDraw.Draw(L)
    d.rounded_rectangle((8*s,8*s,112*s,112*s),radius=16*s,fill=ICE+(230,),outline=BLK,width=int(6*s)); d.line((24*s,26*s,50*s,26*s),fill=WHITE,width=int(8*s))
    L=L.rotate(rot,expand=True,resample=Image.BICUBIC); fr.alpha_composite(L,(int(x-L.width/2),int(y-L.height/2)))
def pot(fr,cx,cy,s,tilt):
    L=Image.new("RGBA",(int(560*s),int(420*s))); d=ImageDraw.Draw(L)
    def S(*v): return [x*s for x in v]
    d.polygon(S(100,100,420,100,460,380,60,380),fill=(190,190,205),outline=BLK); d.line(S(100,100,420,100,460,380,60,380,100,100),fill=BLK,width=int(10*s))
    d.polygon(S(420,130,540,60,550,100,440,190),fill=(170,170,185),outline=BLK)
    d.arc(S(-30,130,100,320),90,270,fill=BLK,width=int(22*s)); d.rectangle(S(190,50,330,100),fill=RED,outline=BLK,width=int(6*s))
    L=L.rotate(tilt,expand=True,resample=Image.BICUBIC); fr.alpha_composite(L,(int(cx-L.width/2),int(cy-L.height/2)))
def lantern(fr,cx,cy,s,t):
    L=Image.new("RGBA",(int(200*s),int(340*s))); d=ImageDraw.Draw(L)
    def S(*v): return [x*s for x in v]
    d.line(S(100,0,100,50),fill=BLK,width=int(8*s)); d.ellipse(S(10,50,190,260),fill=RED,outline=BLK,width=int(10*s))
    d.arc(S(50,50,150,260),90,270,fill=(255,120,100),width=int(6*s)); d.rectangle(S(60,40,140,70),fill=YEL,outline=BLK,width=int(6*s)); d.rectangle(S(60,245,140,275),fill=YEL,outline=BLK,width=int(6*s))
    for x in (80,100,120): d.line(S(x,275,x-6+ (x-100)//2,330),fill=YEL,width=int(6*s))
    L=L.rotate(8*math.sin(t*3+cx),expand=True,resample=Image.BICUBIC); fr.alpha_composite(L,(int(cx-L.width/2),int(cy-L.height/2)))
def coin(fr,x,y,s):
    L=Image.new("RGBA",(int(100*s),int(100*s))); d=ImageDraw.Draw(L)
    d.ellipse((4*s,4*s,96*s,96*s),fill=YEL,outline=BLK,width=int(7*s)); d.text((50*s-font(54*s).getlength("฿")/2,18*s),"฿",font=font(54*s),fill=BLK)
    fr.alpha_composite(L,(int(x-L.width/2),int(y-L.height/2)))
def sun(d,cx,cy,t):
    burst(d,cx,cy,(255,200,60),(255,160,30),t*0.3,n=22); d.ellipse((cx-150,cy-150,cx+150,cy+150),fill=YEL,outline=BLK,width=10)

def render(t):
    k=scene_at(t); a=T[k][0]-0.12; lt=t-a; sc=SC[k]
    fr=Image.new("RGBA",(W,H),WHITE); d=ImageDraw.Draw(fr)
    zoom=1.0; shake=(0,0); bob=0.04*abs(math.sin(t*6))
    if sc=="hook":
        burst(d,540,820,YEL,(255,170,0),t); speedlines(d,540,820,t)
        glass(fr,780,980,1.05,t,"shock",squash:=1.0) if False else glass(fr,810,1230,0.85,t,"shock")
        aon(fr,330,1530,1080,t,"shock",arm="cheek",squash=0.04*math.sin(t*18) if lt<0.6 else 0)
        sweat(d,150,800,t,1.4)
        for i,(x,y) in enumerate([(930,520),(620,480),(160,560)]): text_c(d,x,y,"?",int(150*min(1.1,pop(lt,0.3+i*0.2))),fill=WHITE,stroke=10)
        s=pop(lt,0.12,0.35)
        if s:
            d=ImageDraw.Draw(fr); d.rectangle((0,110,W,470),fill=BLK)
            text_c(d,540,130,"โอเลี้ยง",int(150*min(s,1.1)),fill=YEL,stroke=10,sc=RED)
            text_c(d,540,305,"ไม่ใช่ \"เลี้ยง\"?!",int(110*min(s,1.1)),fill=WHITE,stroke=8)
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
        d.rectangle((0,0,W,H),fill=(255,190,90))
        for x in range(-100,W+200,160): d.polygon([(x+(t*40)%160,0),(x+80+(t*40)%160,0),(x-60+(t*40)%160,H),(x-140+(t*40)%160,H)],fill=(255,170,60))
        glass(fr,640,1200,1.35,t,"smile")
        aon(fr,200,1500,640,t,"smile",arm="point",squash=bob)
        for i,(tx,y,bg) in enumerate([("กาแฟดำ",170,YEL),("+ น้ำแข็ง",300,WHITE),("เครื่องดื่มริมทาง",430,PINK)]):
            if pop(lt,0.15+i*0.5): capbox(d,60,y,tx,66,bg=bg)
    elif sc=="brew":
        panel(d,(20,140,1060,820),(255,225,150)); panel(d,(20,840,1060,1520),(150,220,255))
        pot(fr,380,420,0.95,-25-10*math.sin(t*3))
        for i in range(5):
            y=470+((t*500+i*70)%260); d.line((590,470,590,y),fill=COF2,width=14) if i==0 else None
        d.ellipse((530,720,680,790),fill=COF,outline=BLK,width=6)
        capbox(d,560,190,"ชงกาแฟผง",58,bg=WHITE); capbox(d,560,300,"+ น้ำตาล",58,bg=YEL)
        f=min(1,max(0.12,lt/2.8)); glass(fr,280,1480,1.0,t,"smile",fill=f)
        for i in range(4):
            y=900+((t*450+i*130)%520); ice_cube(fr,640+(i%2)*120,y,0.55,t*90+i*40)
        capbox(d,560,880,"เทใส่แก้ว",58,bg=WHITE)
        if pop(lt,1.6): capbox(d,560,1380,"ใส่น้ำแข็งเต็มแก้ว!",54,bg=YEL)
    elif sc=="morning":
        sun(d,540,520,t); speedlines(d,540,520,t,col=(255,240,180),n=25)
        aon(fr,360,1500,900,t,"happy",arm="wave",squash=bob)
        glass(fr,830,1480,0.85,t,"smile")
        capbox(d,60,150,"สั่งทุกเช้า ☀",66,bg=WHITE) if False else capbox(d,60,150,"สั่งทุกเช้า",66,bg=WHITE)
        for i,(x,y) in enumerate([(840,820),(960,640),(700,700)]):
            s=pop(lt,1.4+i*0.35)
            if s: text_c(d,x,y,"?",int(190*min(s,1.1)),fill=WHITE,stroke=12)
    elif sc=="reveal":
        burst(d,540,800,(150,40,200),(190,70,230),t); 
        for x,y in [(110,330),(970,330),(110,1180),(970,1180)]: lantern(fr,x,y,0.9,t)
        s=pop(lt,0.1,0.4); d=ImageDraw.Draw(fr)
        bw=int(900*min(s,1.1)); d.rounded_rectangle((540-bw//2,500,540+bw//2,800),radius=40,fill=RED,outline=BLK,width=12)
        if s: text_c(d,540,515,"ภาษาจีน",int(110*min(s,1.1)),fill=YEL,stroke=8); text_c(d,540,665,"แต้จิ๋ว",int(100*min(s,1.1)),fill=WHITE,stroke=8)
        aon(fr,540,1520,760,t,"shock",arm="point",squash=bob)
        if pop(lt,0.9): boom(fr,830,1000,"อ๋อ!",90,pop(lt,0.9),col=WHITE,rot=10)
    elif sc=="o":
        d.rectangle((0,0,W,H),fill=YEL); speedlines(d,540,760,t,col=(255,240,120),n=30)
        s=pop(lt,0.1,0.35); d.ellipse((540-330*min(s,1.1),600-330*min(s,1.1),540+330*min(s,1.1),600+330*min(s,1.1)),fill=BLK,outline=WHITE,width=12)
        if s: text_c(d,540,470,"โอ",int(330*min(s,1.1)),fill=WHITE,stroke=0)
        glass(fr,540,1300,0.8,t,"smile",liq=(20,12,10)) if False else None
        if pop(lt,0.5): capbox(d,300,930,"= ดำ",120,bg=WHITE)
        glass(fr,880,1480,0.75,t,"smile",liq=(15,10,10),shades=True)
        aon(fr,230,1500,520,t,"smile",arm="point",squash=bob)
    elif sc=="liang":
        d.rectangle((0,0,W,H),fill=(70,190,255)); speedlines(d,540,760,t,col=WHITE,n=30)
        for i in range(6):
            ice_cube(fr,120+i*170,250+((t*160+i*140)%1100)*0.9,0.7,t*60+i*30)
        s=pop(lt,0.1,0.35); R=330*min(s,1.1); d.ellipse((540-R,600-R,540+R,600+R),fill=WHITE,outline=BLK,width=12)
        if s: text_c(d,540,420,"เลี้ยง",int(240*min(s,1.1)),fill=(20,110,230),stroke=0,maxw=620)
        if pop(lt,0.5): capbox(d,200,980,"= เย็น ❄",120,bg=YEL) if False else capbox(d,300,930,"= เย็น",120,bg=YEL)
        aon(fr,230,1500,520,t,"happy",squash=bob)
        glass(fr,880,1480,0.75,t,"smile")
    elif sc=="combine":
        d.rectangle((0,0,W,H),fill=(255,230,170)); 
        for yy in range(0,H,60): d.line((0,yy,W,yy),fill=(255,215,140),width=3)
        s1=pop(lt,0.1); s2=pop(lt,1.0); s3=pop(lt,2.0); aon(fr,160,1500,480,t,"smile",arm="point",squash=bob)
        if s1: d.ellipse((90,150,430,490),fill=BLK,outline=WHITE,width=10); text_c(d,260,245,"โอ",150,fill=WHITE,stroke=0); capbox(d,100,500,"ดำ",64,bg=WHITE)
        if s2: text_c(d,540,260,"+",190,fill=RED,stroke=10); d.ellipse((650,150,990,490),fill=(70,190,255),outline=BLK,width=10); text_c(d,820,260,"เลี้ยง",110,fill=WHITE,stroke=6,maxw=300); capbox(d,720,500,"เย็น",64,bg=WHITE)
        if s3:
            text_c(d,160,700,"=",200,fill=RED,stroke=10); glass(fr,700,1300,1.0,t,"smile",shades=True)
            boom(fr,300,1000,"กาแฟดำเย็น!",58,s3,col=YEL,rot=-6)
    elif sc=="funny":
        burst(d,540,800,(255,140,170),(255,110,150),t*0.6)
        aon(fr,330,1530,1000,t,"think",arm="chin")
        s=pop(lt,0.3,0.4)
        if s:
            bw=int(640*min(s,1.1)); d.rounded_rectangle((460,170,460+bw,520),radius=70,fill=WHITE,outline=BLK,width=10)
            d.polygon([(560,520),(600,640),(660,520)],fill=WHITE,outline=BLK)
            text_c(d,780,225,"โอ้โห",110,fill=RED,stroke=0,maxw=520); text_c(d,780,360,"ใครเลี้ยง?",100,fill=BLK,stroke=0,maxw=520)
        for i in range(5):
            p=(lt*0.7+i*0.2)%1; coin(fr,640+i*70,1100-p*500,0.9)
        glass(fr,870,1480,0.75,t,"shock")
    elif sc=="payoff":
        burst(d,540,780,(60,200,110),(40,170,90),t)
        glass(fr,700,1180,1.25,t,"smile",shades=True)
        aon(fr,230,1500,720,t,"happy",squash=bob)
        d.rounded_rectangle((60,150,1020,330),radius=30,fill=WHITE,outline=BLK,width=10)
        text_c(d,540,175,"ไม่ใช่ ใครเลี้ยง ❌",96,fill=RED,stroke=0) if False else text_c(d,540,175,"ไม่ใช่ ใครเลี้ยง!",96,fill=RED,stroke=0)
        if pop(lt,0.9): capbox(d,120,380,"แต่คือ ดำ + เย็น!",72,bg=YEL)
        if pop(lt,0.9): boom(fr,330,860,"ปัง!",90,pop(lt,0.9),col=YEL,rot=-8)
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
        kind={"hook":"boom","rewind":"rewind","reveal":"ding","combine":"ding","cta":"ding","brew":"pop","o":"pop","liang":"pop","payoff":"ding"}.get(SC[i],"whoosh")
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
        ims=[render(float(x)).resize((270,480)) for x in sys.argv[2:]]
        sh=Image.new("RGB",(270*6,480*((len(ims)+5)//6)))
        for i,im in enumerate(ims): sh.paste(im,((i%6)*270,(i//6)*480))
        sh.save(f"{B}/sheet.jpg",quality=85)
    elif m=="video":
        N=int(DUR*FPS)
        p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i",f"{B}/mix.wav",
            "-c:v","libx264","-preset","veryfast","-crf","21","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","-shortest","-movflags","+faststart",sys.argv[2]],stdin=subprocess.PIPE)
        for f in range(N): p.stdin.write(render(f/FPS).tobytes())
        p.stdin.close(); p.wait()
    elif m=="sfx": sfx()
