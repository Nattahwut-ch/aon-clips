import math, subprocess, sys, os, json, random
from PIL import Image, ImageDraw, ImageFont
# Short: microwave oven story (Spencer, magnetron, legend of melted candy). Look: retro Thai movie-poster colours (mustard/red/teal) + halftone. Mascot = บ่าวอ้น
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

T=[[0.71,4.18,"[excited] รู้ไหม เล่ากันว่า ไมโครเวฟ เกิดจาก ขนมละลาย ในกระเป๋า!"],[4.62,5.32,"ย้อนกลับไปก่อน…"],
[5.67,8.60,"[excited] ไมโครเวฟ คือ เตาที่ อุ่นอาหาร ได้ในไม่กี่นาที"],[8.93,12.60,"ใส่อาหารในเตา กดปุ่ม คลื่นไมโครเวฟ ก็ทำให้อาหาร ร้อนขึ้น"],
[12.89,15.96,"บ่าวอ้น ก็อุ่นข้าว ทุกวัน ไม่เคยสงสัย ว่าใครคิดค้น"],[16.40,18.28,"ชายคนหนึ่ง ชื่อ เพอร์ซี สเปนเซอร์"],[18.53,21.43,"ทำงานกับ หลอดแมกนีตรอน ที่บริษัท เรย์ธีออน ในอเมริกา"],[21.78,25.42,"เล่ากันว่า เขายืนหน้าเรดาร์ แล้ว ขนมในกระเป๋า ละลาย!"],
[25.74,28.14,"เขาสงสัย เลยลอง เอาข้าวโพด มาวางหน้าหลอด"],[28.35,31.85,"ก็ได้ ป๊อปคอร์น ไมโครเวฟ อันแรกของโลก"],[32.01,33.34,"แล้วก็สร้าง กล่องโลหะ"],[33.57,35.49,"ใส่ตัวกำเนิดคลื่นไว้ข้างใน กลายเป็น เตาไมโครเวฟ เครื่องแรก!"],[35.94,39.22,"[laughs softly] บ่าวอ้น เคยคิดว่า ข้างใน มีเตาถ่าน เล็กๆ"],
[39.72,43.11,"สรุป ไมโครเวฟ เริ่มจาก ความสงสัย ว่าทำไม ขนมละลาย!"],[43.57,46.30,"ชอบคลิปแบบนี้ กดติดตาม บ่าวอ้น อินดี้ ไว้เลยครับ!"]]
DUR=T[-1][1]+1.6
# scene per line
SC=["hook","rewind","what","how","daily","spencer","spencer","melt","popcorn","popcorn","box","box","funny","payoff","cta"]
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

def sparkle(d,x,y,r,col=WHITE):
    d.polygon([(x,y-r),(x+r*0.25,y-r*0.25),(x+r,y),(x+r*0.25,y+r*0.25),(x,y+r),(x-r*0.25,y+r*0.25),(x-r,y),(x-r*0.25,y-r*0.25)],fill=col,outline=BLK)
def inventor(fr,cx,cy,h,t,mood="smile"):
    L=Image.new("RGBA",(700,900)); d=ImageDraw.Draw(L)
    d.rounded_rectangle((150,520,550,880),radius=100,fill=(70,90,150),outline=BLK,width=14); d.polygon((300,520,350,600,400,520),fill=WHITE,outline=BLK)
    d.ellipse((130,100,570,520),fill=SKIN,outline=BLK,width=14)
    d.rounded_rectangle((170,60,530,150),radius=30,fill=(60,40,30),outline=BLK,width=12); d.rectangle((120,130,580,170),fill=(60,40,30),outline=BLK,width=10)
    for x in (260,440): d.ellipse((x-40,260,x+40,350),fill=WHITE,outline=BLK,width=10); d.ellipse((x-14,290,x+16,326),fill=BLK)
    d.polygon((230,400,350,370,470,400,440,440,350,420,260,440),fill=(70,45,30),outline=BLK)
    if mood=="smile": d.chord((290,430,410,500),0,180,fill=(120,20,30),outline=BLK,width=8)
    else: d.line((310,470,390,470),fill=BLK,width=10)
    im=L.resize((int(700*h/900),h),Image.LANCZOS); fr.alpha_composite(im,(int(cx-im.width/2),int(cy-h)))


MUS=(236,176,50); PRED=(200,45,45); PTEAL=(30,130,140); PCRM=(246,232,192); PBRN=(60,35,25)
def pbg(fr,t,c1,c2,c3):
    d=ImageDraw.Draw(fr); d.rectangle((0,0,W,H),fill=c1)
    n=24
    for k in range(n):
        a=k*2*math.pi/n+t*0.12; a2=a+math.pi/n
        d.polygon([(540,800),(540+2600*math.cos(a),800+2600*math.sin(a)),(540+2600*math.cos(a2),800+2600*math.sin(a2))],fill=c2)
    d.rectangle((0,0,W,H),outline=c3,width=34); d.rectangle((26,26,W-26,H-26),outline=PCRM,width=8)
    return d
def microwave(fr,cx,cy,s,t,face=True,glow=False,food=None,melt=None,rot=0):
    L=Image.new("RGBA",(int(820*s),int(620*s))); d=ImageDraw.Draw(L)
    def S(*v): return [x*s for x in v]
    d.rounded_rectangle(S(20,30,800,590),radius=50*s,fill=(215,215,225),outline=BLK,width=int(14*s))
    d.rounded_rectangle(S(60,80,560,540),radius=30*s,fill=(255,235,150) if glow else (50,60,80),outline=BLK,width=int(12*s))
    d.rounded_rectangle(S(600,80,760,260),radius=14*s,fill=(30,30,40),outline=BLK,width=int(8*s)); d.text((620*s,110*s),"3:00",font=font(50*s),fill=(255,80,60))
    for i in range(3): d.ellipse(S(640,310+i*85,720,390+i*85),fill=(240,240,245),outline=BLK,width=int(8*s))
    if food=="bowl":
        d.chord(S(220,360,400,500),0,180,fill=WHITE,outline=BLK,width=int(8*s)); d.ellipse(S(230,350,390,380),fill=(250,250,240),outline=BLK,width=int(6*s))
    if melt is not None:
        d.rounded_rectangle(S(190,360,430,440),radius=12*s,fill=(110,60,30),outline=BLK,width=int(8*s))
    if face:
        for x in (250,400): d.ellipse(S(x-35,170,x+35,260),fill=WHITE,outline=BLK,width=int(8*s)); d.ellipse(S(x-12,205,x+14,242),fill=BLK)
        d.chord(S(270,270,380,340),0,180,fill=(120,20,30),outline=BLK,width=int(8*s))
    L=L.rotate(rot,expand=True,resample=Image.BICUBIC); fr.alpha_composite(L,(int(cx-L.width/2),int(cy-L.height/2+6*math.sin(t*4))))
def choc(fr,cx,cy,s,melt=0.0):
    L=Image.new("RGBA",(int(420*s),int(360*s))); d=ImageDraw.Draw(L)
    d.rounded_rectangle((20*s,30*s,400*s,200*s),radius=16*s,fill=(110,60,30),outline=BLK,width=int(10*s))
    for x in range(110,400,90): d.line((x*s,30*s,x*s,200*s),fill=(80,40,20),width=int(6*s))
    d.line((30*s,60*s,130*s,60*s),fill=(170,110,70),width=int(10*s))
    for i,x in enumerate((90,200,310)):
        l=int((40+110*melt)*(1+0.4*(i%2))); d.rounded_rectangle((x*s-22*s,190*s,x*s+22*s,(190+l)*s),radius=22*s,fill=(110,60,30),outline=BLK,width=int(6*s))
    fr.alpha_composite(L,(int(cx-L.width/2),int(cy-L.height/2)))
def magnetron(fr,cx,cy,s):
    L=Image.new("RGBA",(int(520*s),int(400*s))); d=ImageDraw.Draw(L)
    d.rounded_rectangle((120*s,100*s,400*s,300*s),radius=40*s,fill=(190,130,70),outline=BLK,width=int(12*s))
    for x in range(140,390,34): d.line((x*s,100*s,x*s,300*s),fill=BLK,width=int(6*s))
    d.rectangle((220*s,40*s,300*s,100*s),fill=(200,200,210),outline=BLK,width=int(8*s)); d.rectangle((230*s,300*s,290*s,370*s),fill=(200,200,210),outline=BLK,width=int(8*s))
    fr.alpha_composite(L,(int(cx-L.width/2),int(cy-L.height/2)))
def dish(fr,cx,cy,s,t):
    L=Image.new("RGBA",(int(500*s),int(560*s))); d=ImageDraw.Draw(L)
    d.arc((20*s,20*s,480*s,420*s),95,265,fill=BLK,width=int(26*s)) if False else None
    d.chord((40*s,40*s,300*s,440*s),90,270,fill=(220,225,235),outline=BLK,width=int(12*s)); d.line((170*s,240*s,330*s,240*s),fill=BLK,width=int(14*s)); d.ellipse((310*s,215*s,360*s,265*s),fill=RED,outline=BLK,width=int(8*s))
    d.rectangle((150*s,440*s,190*s,540*s),fill=(110,110,125),outline=BLK,width=int(8*s))
    fr.alpha_composite(L,(int(cx-L.width/2),int(cy-L.height/2)))
def waves(d,x,y,t,n=4,col=(255,90,60),w=14):
    for i in range(n):
        ph=(t*3+i*0.7); pts=[(x+j*14,y+i*50+14*math.sin(j*0.7+ph)) for j in range(22)]
        d.line(pts,fill=col,width=w)
def kernel(fr,cx,cy,s,popped):
    L=Image.new("RGBA",(int(160*s),int(160*s))); d=ImageDraw.Draw(L)
    if popped:
        for (x,y,r) in [(60,70,45),(100,60,40),(80,100,45),(40,100,35),(115,100,35)]: d.ellipse(((x-r)*s,(y-r)*s,(x+r)*s,(y+r)*s),fill=(255,250,225),outline=BLK,width=int(5*s))
        d.ellipse((70*s,110*s,110*s,150*s),fill=(250,200,60),outline=BLK,width=int(4*s))
    else:
        d.ellipse((40*s,30*s,120*s,140*s),fill=(250,200,60),outline=BLK,width=int(6*s))
    fr.alpha_composite(L,(int(cx-L.width/2),int(cy-L.height/2)))
def pcap(d,fr,x,y,txt,size=64,bg=PCRM,fg=PBRN,edge=PRED):
    f=font(size); w=tw(d,txt,f); d.rectangle((x-6,y-6,x+w+46,y+size+38),fill=edge); d.rectangle((x,y,x+w+40,y+size+32),fill=bg,outline=BLK,width=4); d.text((x+20,y+8),txt,font=f,fill=fg); return d

def render(t):
    k=scene_at(t); sc=SC[k]; j=k
    while j>0 and SC[j-1]==sc: j-=1
    a=T[j][0]-0.12; lt=t-a
    fr=Image.new("RGBA",(W,H),WHITE); d=ImageDraw.Draw(fr)
    zoom=1.0; shake=(0,0); bob=0.04*abs(math.sin(t*6))
    if sc=="hook":
        d=pbg(fr,t,MUS,(245,195,80),PRED); speedlines(d,540,850,t,col=PCRM,n=26)
        microwave(fr,790,1050,0.8,t,True,True,None,melt=1)
        choc(fr,830,640,0.7,melt=0.6+0.4*math.sin(t*3))
        aon(fr,280,1550,1150,t,"shock",arm="cheek",squash=0.04*math.sin(t*18) if lt<0.6 else 0)
        sweat(d,110,740,t,1.5)
        s=pop(lt,0.12,0.35)
        if s:
            d=ImageDraw.Draw(fr); d.rectangle((0,110,W,470),fill=PRED)
            text_c(d,540,125,"เล่ากันว่า",int(100*min(s,1.1)),fill=PCRM,stroke=8,sc=PBRN); text_c(d,540,260,"ขนมละลาย = ไมโครเวฟ?!",int(105*min(s,1.1)),fill=YEL,stroke=10,sc=PBRN)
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
        d=pbg(fr,t,PTEAL,(40,150,160),MUS)
        microwave(fr,540,820,1.15,t,True,True,"bowl")
        d=pcap(d,fr,60,150,"อุ่นอาหาร",76); 
        if pop(lt,0.9): d=pcap(d,fr,60,290,"ไม่กี่นาที",76,bg=YEL)
        aon(fr,220,1550,420,t,"happy",squash=bob)
    elif sc=="how":
        d=pbg(fr,t,MUS,(245,195,80),PTEAL)
        microwave(fr,400,820,0.9,t,False,True,"bowl"); waves(d,600,680,t)
        d=pcap(d,fr,60,150,"กดปุ่ม",76)
        if pop(lt,1.0): d=pcap(d,fr,60,290,"คลื่นไมโครเวฟ",70,bg=YEL)
        if pop(lt,2.3): d=pcap(d,fr,60,1300,"อาหารร้อนขึ้น!",70,bg=PCRM)
        for i in range(3):
            p=(lt*0.8+i*0.33)%1; text_c(d,300+i*110,700-p*160,"~",90,fill=WHITE,stroke=6)
        aon(fr,860,1550,430,t,"happy",squash=bob)
    elif sc=="daily":
        d=pbg(fr,t,PRED,(215,65,65),MUS)
        aon(fr,400,1550,980,t,"smile",squash=bob)
        microwave(fr,840,1100,0.45,t,True,True,"bowl")
        for i,(x,y) in enumerate([(850,430),(960,640),(700,520)]):
            s=pop(lt,1.4+i*0.4)
            if s: text_c(d,x,y,"?",int(190*min(s,1.1)),fill=YEL,stroke=12,sc=PBRN)
        d=pcap(d,fr,60,150,"อุ่นข้าวทุกวัน",72)
    elif sc=="spencer":
        d=pbg(fr,t,PTEAL,(40,150,160),MUS)
        inventor(fr,330,1550,900,t); magnetron(fr,820,1000,0.9)
        d=pcap(d,fr,60,150,"เพอร์ซี สเปนเซอร์",66)
        if pop(lt,1.0): d=pcap(d,fr,60,290,"หลอดแมกนีตรอน",66,bg=YEL)
        if pop(lt,3.0): d=pcap(d,fr,60,1330,"บริษัท เรย์ธีออน",62,bg=PCRM) if False else pcap(d,fr,580,1250,"เรย์ธีออน",66,bg=PCRM)
    elif sc=="melt":
        d=pbg(fr,t,MUS,(245,195,80),PRED)
        dish(fr,800,760,1.1,t); waves(d,610,640,t,3,(255,255,255),10)
        inventor(fr,330,1550,900,t)
        choc(fr,330,1100,0.7,melt=min(1,lt/1.8)); 
        if pop(lt,1.4): boom(fr,780,1200,"ละลาย!",80,pop(lt,1.4),col=YEL,rot=-8)
        d=pcap(d,fr,60,150,"เล่ากันว่า…",80)
    elif sc=="popcorn":
        d=pbg(fr,t,PRED,(215,65,65),MUS)
        magnetron(fr,260,640,0.9); waves(d,430,600,t,3,(255,230,90),12)
        for i in range(6):
            p=(lt*0.5+i*0.17)%1; popped=p>0.5
            kernel(fr,700+(i%3)*130, 620+(i//3)*180 - (math.sin(p*math.pi)*220 if popped else 0),1.0,popped)
        d=pcap(d,fr,60,150,"เอาข้าวโพดวาง",70)
        if pop(lt,1.6): boom(fr,540,1100,"ป๊อป!",100,pop(lt,1.6),col=YEL,rot=-8)
        if pop(lt,2.8): d=pcap(d,fr,100,1330,"ป๊อปคอร์นไมโครเวฟ อันแรกของโลก",50,bg=PCRM) if False else pcap(d,fr,60,1300,"ป๊อปคอร์นอันแรกของโลก",58,bg=YEL)
        aon(fr,900,1550,360,t,"shock",squash=bob)
    elif sc=="box":
        d=pbg(fr,t,PTEAL,(40,150,160),MUS)
        s=pop(lt,0.2,0.4); microwave(fr,540,800,1.25*min(s,1.1) if s else 0.01,t,True,True,"bowl")
        magnetron(fr,200,1400,0.5)
        d=pcap(d,fr,60,150,"กล่องโลหะ + ตัวกำเนิดคลื่น",58)
        if pop(lt,1.6): boom(fr,400,1380,"เครื่องแรก!",64,pop(lt,1.6),col=YEL,rot=8)
        aon(fr,860,1550,330,t,"happy",squash=bob)
    elif sc=="funny":
        d=pbg(fr,t,(220,120,60),(235,140,75),MUS)
        aon(fr,330,1560,1000,t,"think",arm="chin"); sweat(d,150,800,t,1.3)
        s=pop(lt,0.3,0.4)
        if s: d.rounded_rectangle((470,170,1040,700),radius=70,fill=WHITE,outline=BLK,width=10); d.polygon([(560,700),(600,820),(660,700)],fill=WHITE,outline=BLK)
        d.rounded_rectangle((620,330,880,560),radius=20,fill=(60,60,70),outline=BLK,width=8)
        for i in range(4): d.ellipse((660+i*50,470-(abs(math.sin(t*6+i))*30),700+i*50,520),fill=(255,110,30),outline=BLK,width=4)
        if pop(lt,1.6): boom(fr,800,1050,"ผิด!",96,pop(lt,1.6),col=YEL,rot=-8)
    elif sc=="payoff":
        d=pbg(fr,t,MUS,(245,195,80),PTEAL)
        choc(fr,300,650,0.9,melt=0.7); d=pcap(d,fr,60,200,"ความสงสัย",70)
        text_c(d,540,860,"=",160,fill=PRED,stroke=10,sc=PBRN)
        s=pop(lt,1.0)
        if s: microwave(fr,540,1220,0.8,t,True,True,"bowl"); d=pcap(d,fr,560,360,"ไมโครเวฟ",80,bg=YEL)
        boom(fr,880,830,"ปัง!",70,pop(lt,0.4),col=YEL,rot=-8)
    elif sc=="cta":
        burst(d,540,800,PRED,(215,65,65),t)
        aon(fr,540,1450,900,t,"happy",arm="wave",squash=0.04*abs(math.sin(t*6)))
        s=pop(lt,0.2)
        if s:
            bw,bh=int(760*min(s,1.1)),int(170*min(s,1.1))
            d.rounded_rectangle((540-bw//2,330-bh//2,540+bw//2,330+bh//2),radius=bh//2,fill=PCRM,outline=PBRN,width=10)
            text_c(d,540,330-int(62*min(s,1.1)),"กดติดตาม",int(96*min(s,1.1)),fill=PRED,stroke=0)
        text_c(d,540,150,"บ่าวอ้น อินดี้",90,fill=YEL,stroke=10,sc=PBRN)
    fr.alpha_composite(HT)
    if zoom!=1.0 or shake!=(0,0):
        z=fr.resize((int(W*zoom),int(H*zoom))); ox=(z.width-W)//2+shake[0]; oy=(z.height-H)//2+shake[1]
        fr=Image.new("RGBA",(W,H),BLK); fr.alpha_composite(z,(-ox,-oy))
    d=ImageDraw.Draw(fr); subtitle(d,t); chrome(d,t)
    return fr.convert("RGB")

def sfx():
    ev=[]
    for i,(a,b,_) in enumerate(T):
        kind={"hook":"boom","rewind":"rewind","what":"pop","how":"pop","popcorn":"pop","box":"ding","payoff":"ding","cta":"ding","funny":"boom","melt":"boom"}.get(SC[i],"whoosh")
        ev.append((max(0,a-0.1),kind))
    gens={"pop":"sine=f=900:d=0.12,afade=t=out:st=0.02:d=0.1,asetrate=44100*1.5,aresample=44100,volume=0.5",
          "whoosh":"anoisesrc=d=0.35:c=pink:a=0.5,highpass=f=800,afade=t=in:d=0.15,afade=t=out:st=0.15:d=0.2,volume=0.35",
          "ding":"sine=f=1568:d=0.7,afade=t=out:st=0.05:d=0.65,volume=0.35",
          "boom":"sine=f=70:d=0.5,afade=t=out:st=0.05:d=0.45,volume=0.9",
          "rewind":"anoisesrc=d=0.7:c=white:a=0.4,bandpass=f=2500,tremolo=f=18:d=0.9,afade=t=out:st=0.4:d=0.3,volume=0.4"}
    ins=["-i",f"{B}/voice8s.mp3"]; fl=["[0]aresample=44100,aformat=channel_layouts=mono,volume=1.0[v]"]
    for j,(st,kind) in enumerate(ev):
        ins+=["-f","lavfi","-i",gens[kind]]; fl.append(f"[{j+1}]aformat=channel_layouts=mono,adelay={int(st*1000)}[s{j}]")
    fl.append("[v]"+"".join(f"[s{j}]" for j in range(len(ev)))+f"amix={len(ev)+1}:normalize=0,apad,atrim=0:{DUR:.2f},loudnorm=I=-14:TP=-1.5[out]")
    subprocess.run(["ffmpeg","-y","-loglevel","error"]+ins+["-filter_complex",";".join(fl),"-map","[out]","-ar","44100","-ac","2",f"{B}/mix8.wav"],check=True)

if __name__=="__main__":
    m=sys.argv[1]
    if m=="stills":
        ims=[render(float(x)).resize((270,480)) for x in sys.argv[2:]]
        sh=Image.new("RGB",(270*6,480*((len(ims)+5)//6)))
        for i,im in enumerate(ims): sh.paste(im,((i%6)*270,(i//6)*480))
        sh.save(f"{B}/sheet.jpg",quality=85)
    elif m=="video":
        N=int(DUR*FPS)
        p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i",f"{B}/mix8.wav",
            "-c:v","libx264","-preset","veryfast","-crf","21","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","-shortest","-movflags","+faststart",sys.argv[2]],stdin=subprocess.PIPE)
        for f in range(N): p.stdin.write(render(f/FPS).tobytes())
        p.stdin.close(); p.wait()
    elif m=="sfx": sfx()
