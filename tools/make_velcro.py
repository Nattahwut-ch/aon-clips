import math, subprocess, sys, os, json, random
from PIL import Image, ImageDraw, ImageFont
# Short: Velcro (ตีนตุ๊กแก) idea came from burrs on a dog. Look: comic-book panels + halftone. Mascot = บ่าวอ้น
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

T=[[0.83,3.71,"[excited] รู้ไหม ตีนตุ๊กแก ได้ไอเดีย มาจาก เมล็ดติดขนหมา!"],[4.20,4.86,"ย้อนกลับไปก่อน…"],
[5.31,9.02,"[excited] ตีนตุ๊กแก คือ แถบสองข้าง ที่กดติดกันได้ ดึงออกได้"],[9.37,14.16,"ข้างหนึ่ง เป็นห่วงนุ่มๆ อีกข้าง เป็นตะขอเล็กๆ พอกดติดกัน ก็ยึดแน่น"],
[14.50,18.54,"บ่าวอ้น ก็ใช้ติดรองเท้า ติดกระเป๋า ไม่เคยสงสัย ว่ามาจากไหน"],[18.87,22.30,"ชื่อสากล เรียกว่า เวลโคร ส่วนคนไทย เรียกกันว่า ตีนตุ๊กแก"],[22.48,28.12,"เรื่องเริ่มเมื่อ แปดสิบกว่าปีก่อน นักประดิษฐ์ชาวสวิส ชื่อ จอร์จ เดอ เมสทรัล"],
[28.35,32.09,"ไปเดินป่ากับสุนัข กลับมา เจอเมล็ดหนาม ติดเต็มขนหมา"],[32.36,36.65,"เขาลองส่อง ด้วยกล้องจุลทรรศน์ ก็เจอ ตะขอเล็กๆ เป็นร้อย ที่เกี่ยวห่วงได้"],[37.05,40.22,"[laughs softly] บ่าวอ้น เคยคิดว่า ทำมาจาก เท้าตุ๊กแก"],
[40.61,44.12,"สรุป ตีนตุ๊กแก คือ ไอเดีย จากเมล็ดหนาม ติดขนหมา!"],[44.44,47.20,"ชอบคลิปแบบนี้ กดติดตาม บ่าวอ้น อินดี้ ไว้เลยครับ!"]]
DUR=T[-1][1]+1.6
# scene per line
SC=["hook","rewind","what","how","daily","names","inventor","hike","micro","funny","payoff","cta"]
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

BRN=(120,75,40)
def burr(fr,cx,cy,s,rot=0):
    L=Image.new("RGBA",(int(300*s),int(300*s))); d=ImageDraw.Draw(L); c=150*s
    for k in range(18):
        a=k*2*math.pi/18; x1=c+60*s*math.cos(a); y1=c+60*s*math.sin(a); x2=c+125*s*math.cos(a); y2=c+125*s*math.sin(a)
        d.line((x1,y1,x2,y2),fill=BLK,width=int(14*s)); d.line((x1,y1,x2,y2),fill=(150,100,50),width=int(7*s)); d.ellipse((x2-10*s,y2-10*s,x2+10*s,y2+10*s),fill=(150,100,50),outline=BLK,width=int(3*s))
    d.ellipse((c-75*s,c-75*s,c+75*s,c+75*s),fill=BRN,outline=BLK,width=int(8*s))
    L=L.rotate(rot,expand=True,resample=Image.BICUBIC); fr.alpha_composite(L,(int(cx-L.width/2),int(cy-L.height/2)))
def dog(fr,cx,cy,s,t,burrs=True,mood="smile"):
    L=Image.new("RGBA",(int(700*s),int(700*s))); d=ImageDraw.Draw(L)
    def S(*v): return [x*s for x in v]
    d.ellipse(S(40,160,230,520),fill=(150,95,50),outline=BLK,width=int(12*s)); d.ellipse(S(470,160,660,520),fill=(150,95,50),outline=BLK,width=int(12*s))
    d.ellipse(S(130,60,570,560),fill=(235,190,130),outline=BLK,width=int(14*s))
    for x in (270,430):
        d.ellipse(S(x-50,230,x+50,340),fill=WHITE,outline=BLK,width=int(8*s)); d.ellipse(S(x-16,270,x+18,312),fill=BLK)
    d.ellipse(S(290,350,410,430),fill=BLK); d.chord(S(290,420,410,520),0,180,fill=(120,20,30),outline=BLK,width=int(8*s)); d.ellipse(S(325,470,375,520),fill=(240,100,110))
    if burrs:
        pass
    fr.alpha_composite(L,(int(cx-L.width/2),int(cy-L.height/2+6*math.sin(t*4))))
    if burrs:
        for (bx,by,r) in [(-150,-90,0.28),(180,-60,0.3),(-190,120,0.26),(150,170,0.3),(10,-230,0.26)]:
            burr(fr,cx+bx*s*1.4,cy+by*s*1.4,s*r*1.7,bx)
def strip(fr,cx,cy,s,kind,rot=0):
    L=Image.new("RGBA",(int(620*s),int(260*s))); d=ImageDraw.Draw(L)
    col=(50,50,60) if kind=="loop" else (200,205,215)
    d.rounded_rectangle((10*s,10*s,610*s,250*s),radius=24*s,fill=col,outline=BLK,width=int(10*s))
    for x in range(40,590,45):
        for y in (60,120,180):
            if kind=="loop": d.arc((x*s-18*s,y*s-14*s,x*s+18*s,y*s+22*s),180,360,fill=(150,150,170),width=int(6*s))
            else: d.arc((x*s-4*s,y*s-20*s,x*s+22*s,y*s+10*s),270,120,fill=BLK,width=int(6*s)); d.line((x*s-4*s,y*s-5*s,x*s-4*s,y*s+25*s),fill=BLK,width=int(6*s))
    L=L.rotate(rot,expand=True,resample=Image.BICUBIC); fr.alpha_composite(L,(int(cx-L.width/2),int(cy-L.height/2)))
def gecko(fr,cx,cy,s,t):
    L=Image.new("RGBA",(int(640*s),int(640*s))); d=ImageDraw.Draw(L)
    def S(*v): return [x*s for x in v]
    d.polygon(S(310,300,350,300,370,620,320,560,300,620),fill=(90,190,90),outline=BLK)
    d.ellipse(S(180,180,460,460),fill=(110,205,100),outline=BLK,width=int(12*s))
    for (x,y) in [(150,200),(490,200),(150,430),(490,430)]: d.ellipse(S(x-45,y-45,x+45,y+45),fill=(90,190,90),outline=BLK,width=int(10*s))
    for x in (270,370): d.ellipse(S(x-30,230,x+30,300),fill=WHITE,outline=BLK,width=int(7*s)); d.ellipse(S(x-10,255,x+12,285),fill=BLK)
    d.arc(S(270,320,370,380),20,160,fill=BLK,width=int(8*s))
    fr.alpha_composite(L,(int(cx-L.width/2),int(cy-L.height/2)))
def mount(d,y,col,col2):
    d.polygon([(-50,y),(300,y-420),(560,y-120),(780,y-360),(1130,y)],fill=col,outline=BLK)
    d.polygon([(300,y-420),(250,y-330),(300,y-350),(350,y-310)],fill=WHITE); d.polygon([(780,y-360),(730,y-290),(780,y-310),(830,y-270)],fill=WHITE)

def render(t):
    k=scene_at(t); a=T[k][0]-0.12; lt=t-a; sc=SC[k]
    fr=Image.new("RGBA",(W,H),WHITE); d=ImageDraw.Draw(fr)
    zoom=1.0; shake=(0,0); bob=0.04*abs(math.sin(t*6))
    if sc=="hook":
        burst(d,540,820,YEL,(255,170,0),t); speedlines(d,540,820,t)
        dog(fr,790,1020,0.8,t,True)
        aon(fr,300,1550,1150,t,"shock",arm="cheek",squash=0.04*math.sin(t*18) if lt<0.6 else 0)
        sweat(d,110,740,t,1.5); sparkle(d,930,520,50,WHITE)
        s=pop(lt,0.12,0.35)
        if s:
            d=ImageDraw.Draw(fr); d.rectangle((0,110,W,470),fill=BLK)
            text_c(d,540,125,"ตีนตุ๊กแก",int(150*min(s,1.1)),fill=YEL,stroke=10,sc=RED)
            text_c(d,540,300,"มาจากขนหมา?!",int(115*min(s,1.1)),fill=WHITE,stroke=8)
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
        d.rectangle((0,0,W,H),fill=SKY); speedlines(d,540,700,t,col=WHITE,n=25)
        p=min(1,lt/1.4); gap=int((1-p)*300)
        strip(fr,540,640-gap,1.3,"loop"); strip(fr,540,980+gap,1.3,"hook")
        if p>=1: boom(fr,830,810,"แกร๊ก!",70,pop(lt,1.4),col=YEL,rot=-8)
        capbox(d,60,150,"กดติดกัน",76,bg=YEL)
        if pop(lt,1.8): capbox(d,60,290,"ดึงออกได้",76,bg=WHITE)
        aon(fr,230,1540,430,t,"happy",squash=bob)
    elif sc=="how":
        panel(d,(20,140,1060,820),(255,225,150)); panel(d,(20,840,1060,1520),(190,225,255))
        strip(fr,540,500,1.3,"loop"); capbox(d,60,180,"ห่วงนุ่มๆ",64,bg=WHITE)
        if pop(lt,1.2): strip(fr,540,1160,1.3,"hook"); capbox(d,60,880,"ตะขอเล็กๆ",64,bg=WHITE)
        if pop(lt,2.8): boom(fr,860,820,"แน่น!",70,pop(lt,2.8),col=YEL,rot=8)
    elif sc=="daily":
        d.rectangle((0,0,W,H),fill=(255,190,80)); speedlines(d,540,700,t,col=(255,220,140),n=25)
        aon(fr,360,1550,950,t,"happy",squash=bob)
        strip(fr,810,1220,0.6,"hook",rot=15); strip(fr,830,1330,0.6,"loop",rot=15)
        for i,(x,y) in enumerate([(850,430),(960,640),(700,600)]):
            s=pop(lt,1.4+i*0.4)
            if s: text_c(d,x,y,"?",int(190*min(s,1.1)),fill=WHITE,stroke=12)
        capbox(d,60,150,"ติดรองเท้า ติดกระเป๋า",58,bg=WHITE)
    elif sc=="names":
        panel(d,(20,140,1060,820),(130,210,255)); panel(d,(20,840,1060,1520),(255,170,200))
        capbox(d,60,180,"ชื่อสากล",58,bg=WHITE); text_c(d,540,330,"เวลโคร",190,fill=YEL,stroke=12)
        if pop(lt,1.0): capbox(d,60,880,"ภาษาไทย",58,bg=WHITE); text_c(d,540,1030,"ตีนตุ๊กแก",170,fill=WHITE,stroke=12,sc=MAG if 'MAG' in globals() else RED)
    elif sc=="inventor":
        d.rectangle((0,0,W,H),fill=(150,210,255)); mount(d,1000,(120,150,200),WHITE); mount(d,1250,(90,120,180),WHITE)
        d.ellipse((780,150,960,330),fill=YEL,outline=BLK,width=8)
        inventor(fr,330,1530,900,t)
        capbox(d,60,150,"นักประดิษฐ์ชาวสวิส",62,bg=WHITE)
        if pop(lt,1.2): capbox(d,60,280,"จอร์จ เดอ เมสทรัล",62,bg=YEL)
        if pop(lt,2.8): capbox(d,580,1100,"80+ ปีก่อน",64,bg=WHITE)
    elif sc=="hike":
        d.rectangle((0,0,W,H),fill=(150,220,160)); mount(d,900,(90,170,110),WHITE)
        for x in (120,900):
            d.polygon([(x,1000),(x-90,1300),(x+90,1300)],fill=(40,140,70),outline=BLK); d.rectangle((x-20,1300,x+20,1380),fill=BRN)
        dog(fr,540,1130,0.95,t,False)
        for i in range(6):
            p=(lt*0.4+i*0.17)%1; burr(fr,150+i*155,200+p*1000,0.4,t*60+i*30)
        capbox(d,60,150,"เดินป่ากับสุนัข",66,bg=WHITE)
        if pop(lt,1.5): capbox(d,60,290,"เมล็ดหนามติดเต็มขนหมา",56,bg=YEL)
    elif sc=="micro":
        d.rectangle((0,0,W,H),fill=(30,30,60)); speedlines(d,540,740,t,col=(90,90,140),n=30)
        d.ellipse((90,190,990,1090),fill=(235,245,230),outline=WHITE,width=18)
        for i in range(5):
            x=240+i*150; y=640
            d.arc((x-40,y-130,x+80,y+10),270,120,fill=BLK,width=16); d.line((x-40,y-70,x-40,y+250),fill=BLK,width=16)
            d.arc((x+60,y+230,x+180,y+370),180,360,fill=RED,width=14) if i<4 else None
        for i in range(4): d.arc((300+i*150-60,820,300+i*150+60,960),180,360,fill=RED,width=14)
        capbox(d,60,150,"ตะขอเล็กๆ เป็นร้อย",64,bg=YEL)
        if pop(lt,1.2): boom(fr,850,1150,"ว้าว!",80,pop(lt,1.2),col=YEL,rot=8)
        aon(fr,200,1540,360,t,"shock",squash=bob)
    elif sc=="funny":
        d.rectangle((0,0,W,H),fill=(255,170,200)); speedlines(d,540,800,t,col=(255,210,225),n=25)
        aon(fr,330,1560,1000,t,"think",arm="chin"); sweat(d,150,800,t,1.3)
        s=pop(lt,0.3,0.4)
        if s: d.rounded_rectangle((470,170,1040,700),radius=70,fill=WHITE,outline=BLK,width=10); d.polygon([(560,700),(600,820),(660,700)],fill=WHITE,outline=BLK)
        gecko(fr,755,440,0.7,t)
        if pop(lt,1.6): boom(fr,800,1050,"ผิด!",96,pop(lt,1.6),col=YEL,rot=-8)
    elif sc=="payoff":
        panel(d,(20,140,1060,820),(255,214,100)); panel(d,(20,840,1060,1520),(130,210,255))
        burr(fr,300,480,1.5,t*20); capbox(d,560,260,"เมล็ดหนาม",76,bg=WHITE)
        s=pop(lt,1.0)
        strip(fr,300,1180,0.8,"hook")
        if s: capbox(d,560,980,"ตีนตุ๊กแก",80,bg=YEL); capbox(d,560,1130,"= ไอเดียเดียวกัน",60,bg=WHITE)
        boom(fr,880,830,"ปัง!",70,pop(lt,0.4),col=YEL,rot=-8)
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
        kind={"hook":"boom","rewind":"rewind","what":"pop","how":"pop","micro":"ding","payoff":"ding","cta":"ding","funny":"boom"}.get(SC[i],"whoosh")
        ev.append((max(0,a-0.1),kind))
    gens={"pop":"sine=f=900:d=0.12,afade=t=out:st=0.02:d=0.1,asetrate=44100*1.5,aresample=44100,volume=0.5",
          "whoosh":"anoisesrc=d=0.35:c=pink:a=0.5,highpass=f=800,afade=t=in:d=0.15,afade=t=out:st=0.15:d=0.2,volume=0.35",
          "ding":"sine=f=1568:d=0.7,afade=t=out:st=0.05:d=0.65,volume=0.35",
          "boom":"sine=f=70:d=0.5,afade=t=out:st=0.05:d=0.45,volume=0.9",
          "rewind":"anoisesrc=d=0.7:c=white:a=0.4,bandpass=f=2500,tremolo=f=18:d=0.9,afade=t=out:st=0.4:d=0.3,volume=0.4"}
    ins=["-i",f"{B}/voice6.mp3"]; fl=["[0]aresample=44100,aformat=channel_layouts=mono,volume=1.0[v]"]
    for j,(st,kind) in enumerate(ev):
        ins+=["-f","lavfi","-i",gens[kind]]; fl.append(f"[{j+1}]aformat=channel_layouts=mono,adelay={int(st*1000)}[s{j}]")
    fl.append("[v]"+"".join(f"[s{j}]" for j in range(len(ev)))+f"amix={len(ev)+1}:normalize=0,apad,atrim=0:{DUR:.2f},loudnorm=I=-14:TP=-1.5[out]")
    subprocess.run(["ffmpeg","-y","-loglevel","error"]+ins+["-filter_complex",";".join(fl),"-map","[out]","-ar","44100","-ac","2",f"{B}/mix6.wav"],check=True)

if __name__=="__main__":
    m=sys.argv[1]
    if m=="stills":
        ims=[render(float(x)).resize((270,480)) for x in sys.argv[2:]]
        sh=Image.new("RGB",(270*6,480*((len(ims)+5)//6)))
        for i,im in enumerate(ims): sh.paste(im,((i%6)*270,(i//6)*480))
        sh.save(f"{B}/sheet.jpg",quality=85)
    elif m=="video":
        N=int(DUR*FPS)
        p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i",f"{B}/mix6.wav",
            "-c:v","libx264","-preset","veryfast","-crf","21","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","-shortest","-movflags","+faststart",sys.argv[2]],stdin=subprocess.PIPE)
        for f in range(N): p.stdin.write(render(f/FPS).tobytes())
        p.stdin.close(); p.wait()
    elif m=="sfx": sfx()
