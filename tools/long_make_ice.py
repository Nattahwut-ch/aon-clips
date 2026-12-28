import math, subprocess, sys, os, json, random
from PIL import Image, ImageDraw, ImageFont, ImageOps
# Long landscape video: "น้ำแข็งเมืองไทย อดีต vs ปัจจุบัน" — split-screen past (sepia paper) vs present (icy colour). 1920x1080.
W,H,FPS=1920,1080,25
F="/usr/share/fonts/opentype/tlwg/Loma-Bold.otf"
_fc={}
def font(s):
    s=int(s)
    if s not in _fc: _fc[s]=ImageFont.truetype(F,s,layout_engine=ImageFont.Layout.RAQM)
    return _fc[s]
B="/home/claude/build"
WHITE=(255,255,255); BLK=(25,22,30); INK=(30,30,45)
SEP=(120,78,40); SEPD=(70,45,22); PAPER=(238,218,178)
ICE=(40,150,220); ICED=(15,70,130); FROST=(220,244,255); ORANGE=(250,130,40); RED=(225,60,60); GREEN=(40,170,100); GOLD=(250,200,60)
SKIN=(240,200,160)
TOPIC="น้ำแข็งเมืองไทย อดีต vs ปัจจุบัน"

TIMING=json.load(open(f"{B}/timing2.json"))
DISP=[("พุทธศักราช สองพันสี่ร้อยห้า ถึง สองพันสี่ร้อยสิบเอ็ด","พ.ศ. 2405–2411"),("พุทธศักราช สองพันสี่ร้อยสามสิบสอง","พ.ศ. 2432"),
 ("พุทธศักราช สองพันสี่ร้อยสี่สิบแปด","พ.ศ. 2448"),("หนึ่งพันแปดร้อยห้าสิบสี่","ค.ศ. 1854"),("หนึ่งพันแปดร้อยหกสิบเอ็ด","ค.ศ. 1861"),
 ("หนึ่งพันแปดร้อยหกสิบหก","ค.ศ. 1866"),("ทศวรรษ หนึ่งพันแปดร้อยเจ็ดสิบ","ทศวรรษ 1870"),("ร้อยหกสิบปี","160 ปี"),("สิบห้าวัน","15 วัน"),
 ("หกสิบสี่อัฐ","64 อัฐ"),("สี่อัฐ","4 อัฐ"),("หนึ่งบาท","1 บาท")]
def disp(s):
    for a,b in DISP: s=s.replace(a," "+b+" ")
    return " ".join(s.split())
for c in TIMING:
    for s in c["segs"]: s[2]=disp(s[2])
NCH=len(TIMING)
LEAD=0.4; GAP=0.5; TITLE=3.6; ENDPAD=3.0
blocks=[]; t=0.0; audio_offsets=[]
blocks.append(("pad",t,LEAD,0)); t+=LEAD
for i,c in enumerate(TIMING):
    if i>0: blocks.append(("title",t,GAP+TITLE,i)); t+=GAP+TITLE
    audio_offsets.append(t); blocks.append(("chap",t,c["dur"],i)); t+=c["dur"]
blocks.append(("end",t,ENDPAD,NCH-1)); t+=ENDPAD
TOTAL=t

# scene: (kind, side, *args).  side L = past wide, R = present wide, S = split
PLAN=[
[(("show","R",["sun","tea"]),"ร้อนนี้ต้องชาเย็น"),(("show","R",["bag","tube"]),"ถุงละไม่กี่บาท"),(("rewind","S"),"ย้อนไป ~160 ปี"),
 (("nope","L",["cube"]),"ยังไม่เคยเห็นน้ำแข็ง"),(("crowd","L",0),"ไม่เชื่อว่ามีจริง!"),(("host","S","สวัสดีครับ!"),"บ่าวอ้น พาย้อนเวลา"),
 (("pair","S","jar","fridge","โอ่งดินเผา","ตู้เย็น"),"ของเดียวกัน ต่างกันมาก"),(("sides","S"),"ซ้าย อดีต • ขวา ปัจจุบัน"),
 (("pair","S","codd","can","น้ำมะเน็ด","น้ำอัดลม"),"น้ำแข็ง & น้ำซ่า"),(("show","L",["jar","steam"]),"โอ่ง » เรือข้ามทะเล"),
 (("trio","S"),"3 เรื่องเด็ดวันนี้"),(("rewind","S"),"ไปกันเลย!")],
[(("show","L",["sun","house"]),"เมืองร้อนมาแต่ไหนแต่ไร"),(("nolist","L",["fridge","aircon","cube"]),"ไม่มีสักอย่าง!"),(("ask","L","glass"),"ดื่มน้ำเย็นยังไง?"),
 (("show","L",["jar","jar2"]),"ตุ่ม • โอ่งดินเผา"),(("evap","L",0),"น้ำซึมออกผิวโอ่ง"),(("evap","L",1),"ระเหย พาความร้อนออก"),(("thermo","L"),"เย็นกว่าอากาศนิดหน่อย"),
 (("show","L",["tree","jar","ladle"]),"ตั้งในที่ร่ม"),(("show","L",["tree","fan","river"]),"ร่มไม้ • ลม • พัด"),(("stilt","L"),"ใต้ถุนสูง ลมผ่าน"),
 (("swipe","R"),"ฝั่งปัจจุบัน"),(("show","R",["fridge","glass"]),"เปิดตู้เย็นก็เจอ"),(("map","S",0),"น้ำแข็งเดินทางไกล")],
[(("map","S",1),"อีกฟากโลก: อเมริกา"),(("pond","L"),"ตัดน้ำแข็งจากทะเลสาบ"),(("king","L"),"ราชาน้ำแข็ง"),
 (("year","L","ค.ศ. 1854","สิงคโปร์นำเข้าน้ำแข็ง","ship"),"น้ำแข็งจากอเมริกา"),(("year","L","ค.ศ. 1861","สิงคโปร์ทำน้ำแข็งเอง","factory"),"มีโรงงานแล้ว"),
 (("bigq","L","แล้วสยามล่ะ?"),"แล้วสยามล่ะ?"),(("year","L","พ.ศ. 2405–2411","น้ำแข็งก้อนแรก (ตามบันทึก)","cube"),"ก้อนแรกมาถึง"),
 (("map","S",2),"เรือกลไฟ ~15 วัน"),(("crate","L"),"หีบไม้ + ขี้เลื่อย"),(("theory","L"),"มาจากไหนกันแน่?"),(("pricey","L"),"แพง & มีน้อย"),
 (("lux","L"),"ของหรู"),(("show","L",["icecream"]),"ทำไอศกรีม!"),(("crowd","L",1),"ไม่เชื่อว่ามีจริง"),(("pedestal","L"),"ตั้งให้ดูกับตา"),(("nokid","L"),"ของแสลง?")],
[(("pair","S","cube","bag","หายาก","หาง่าย"),"ใกล้กันขึ้นทุกที"),(("news","L","BANGKOK TIMES","พ.ศ. 2432","ขายน้ำแข็ง"),"โฆษณาในหนังสือพิมพ์"),
 (("price","L"),"4 อัฐ / ปอนด์"),(("coins","L"),"64 อัฐ = 1 บาท"),(("year","L","พ.ศ. 2448","โรงน้ำแข็งที่คนทั้งพระนครรู้จัก","factory"),"โรงน้ำแข็งเกิดขึ้น"),
 (("sign","L"),"ย่านสะพานเหล็กล่าง ถ.เจริญกรุง"),(("namecard","L"),"ผู้ก่อตั้ง"),(("bigtext","L","โรงน้ำแข็งนายเลิศ","ชื่อที่คนเรียกติดปาก"),"เรียกกันติดปาก"),
 (("biz","L"),"เรือเมล์ • รถเมล์ขาว"),(("medal","L"),"แห่งแรกของไทย?"),(("pair","S","steam","factory","รอเรือ 15 วัน","ผลิตในเมือง"),"ไม่ต้องรอเรือ"),
 (("cheaper","S"),"ราคาถูกลง"),(("spread","S"),"กระจายสู่หัวเมือง"),(("jobs","S"),"อาชีพใหม่")],
[(("show","L",["cart"]),"ของกินเล่นแบบใหม่"),(("syrup","L"),"ราดน้ำหวาน"),(("shave","L"),"ใช้กบไส"),(("bigtext","L","น้ำแข็งไส","ไส + น้ำแข็ง"),"ที่มาของชื่อ"),
 (("bowl","R",0),"ราดนมข้นหวาน"),(("bowl","R",1),"ใส่เครื่องสารพัด"),(("fizz","S"),"น้ำซ่ายุคแรก"),
 (("news","L","BANGKOK RECORDER","ค.ศ. 1866","โซดา • น้ำมะเน็ด"),"โฆษณาน้ำซ่า"),(("word","L"),"Lemonade » มะเน็ด"),
 (("pair","S","lemon","soda","มะนาวแท้?","แต่งรส แต่งสี"),"ไม่ใช่มะนาวแท้"),(("codd","L",0),"ขวดลูกแก้ว"),
 (("year","L","ทศวรรษ 1870","ไฮแรม คอดด์ • อังกฤษ","codd"),"ผู้คิดค้นขวด"),(("codd","L",1),"กระแทกลูกแก้วเปิด"),(("fair","L"),"งานวัด • โรงหนัง"),
 (("pair","S","codd","can","น้ำมะเน็ด","น้ำอัดลม"),"หายไปตามเวลา")],
[(("show","R",["bag","glass"]),"ของธรรมดาที่สุด"),(("store","R"),"ร้านสะดวกซื้อ"),(("nolist","R",["crate","steam","crowdi"]),"ไม่ต้องแล้ว!"),
 (("types","R",0),"หลอดเล็ก • หลอดใหญ่"),(("types","R",1),"น้ำแข็งกั๊ก"),(("types","R",2),"น้ำแข็งเกล็ด"),(("drinks","R"),"ใส่ได้ทุกแก้ว"),
 (("show","R",["sun","tea"]),"เพื่อนคู่แก้ว"),(("bigq","R","เลือกยังไง?"),"วิธีเลือกน้ำแข็ง"),(("label","R",0),"ดูเครื่องหมาย อย."),
 (("label","R",1),"ข้อความสีน้ำเงิน"),(("label","R",2),"มั่นใจขึ้น"),(("pair","S","pedestal","glass","ตั้งโชว์","ทุกแก้ว"),"จากก้อนเดียว สู่ทุกแก้ว")],
[(("sides","S"),"สรุป อดีต vs ปัจจุบัน"),(("pair","S","jar","fridge","โอ่งดินเผา","ตู้เย็น"),"น้ำเย็น"),(("show","L",["steam","crate"]),"เรือ 15 วัน + ขี้เลื่อย"),
 (("show","R",["factory","store"]),"ผลิตทุกวัน ส่งใกล้บ้าน"),(("pedestal","L"),"ต้องตั้งให้ดู"),(("show","R",["bag"]),"ใครก็ซื้อได้"),
 (("pair","S","factory","store","โรงน้ำแข็งนายเลิศ","ตู้ร้านสะดวกซื้อ"),"ที่มาของน้ำแข็ง"),(("pair","S","codd","can","ขวดลูกแก้ว","กระป๋องเย็นเจี๊ยบ"),"น้ำซ่า"),
 (("pair","S","steam","tea","ก้อนแรกข้ามทะเล","ชาเย็นแก้วนี้"),"ครั้งหน้าที่ดื่ม…"),(("comment","S"),"คอมเมนต์บอกบ่าวอ้น"),(("subscribe","S"),"กดติดตาม")],
]
for i,c in enumerate(TIMING): assert len(PLAN[i])==len(c["segs"]),(i,len(PLAN[i]),len(c["segs"]))
DPOS={"L":1500,"R":420,"S":960}

def grad(c1,c2,w=W,h=H,horiz=False):
    im=Image.new("RGB",(w,h)); d=ImageDraw.Draw(im)
    n=w if horiz else h
    for y in range(n):
        u=y/n; col=tuple(int(c1[k]*(1-u)+c2[k]*u) for k in range(3))
        d.line([(y,0),(y,h)] if horiz else [(0,y),(w,y)],fill=col)
    return im
def past_bg():
    im=grad((244,226,188),(214,186,140)); d=ImageDraw.Draw(im,"RGBA"); rnd=random.Random(5)
    for _ in range(2600):
        x,y=rnd.randint(0,W),rnd.randint(0,H); r=rnd.choice((1,1,2)); d.ellipse((x,y,x+r,y+r),fill=(120,80,40,rnd.randint(20,60)))
    for y in range(140,900,64): d.line((0,y,W,y),fill=(150,110,70,28),width=2)
    for k in range(40):  # vignette
        a=int(3+k*1.6); d.rectangle((k*6,k*6,W-k*6,H-k*6),outline=(90,55,25,max(0,26-k)),width=6)
    return im.convert("RGBA")
def now_bg():
    im=grad((226,247,255),(140,205,240)); d=ImageDraw.Draw(im,"RGBA"); rnd=random.Random(9)
    for _ in range(90):
        x,y=rnd.randint(0,W),rnd.randint(120,900); r=rnd.randint(6,22)
        d.regular_polygon((x,y,r),6,fill=(255,255,255,rnd.randint(40,90)))
    for k in range(6): d.line((0,300+k*120,W,220+k*120),fill=(255,255,255,30),width=30)
    return im.convert("RGBA")
PBG=past_bg(); NBG=now_bg()
def sepia(im):
    a=im.getchannel("A"); g=ImageOps.grayscale(im.convert("RGB"))
    s=ImageOps.colorize(g,(60,35,15),(250,232,195)).convert("RGBA"); s.putalpha(a); return s

def tw(d,s,f): return d.textlength(s,font=f)
def text_c(d,cx,y,s,size,fill=WHITE,stroke=6,sc=BLK,maxw=1700):
    f=font(size)
    while tw(d,s,f)>maxw and size>20: size-=2; f=font(size)
    w=tw(d,s,f); d.text((cx-w/2,y),s,font=f,fill=fill,stroke_width=stroke,stroke_fill=sc)
def spr(w,h,fn):
    S=2; im=Image.new("RGBA",(w*S,h*S)); d=ImageDraw.Draw(im)
    fn(d,lambda *v:[x*S for x in v],S); return im.resize((w,h),Image.LANCZOS)

# ---------- sprites
def _cube(d,s,S):  # 260x260
    d.polygon(s(40,90,150,40,240,80,130,130),fill=(225,248,255),outline=BLK); d.polygon(s(40,90,130,130,130,240,40,200),fill=(150,210,245),outline=BLK)
    d.polygon(s(130,130,240,80,240,190,130,240),fill=(110,185,235),outline=BLK)
    for p in ((40,90,150,40,240,80,130,130,40,90),(130,130,130,240),(130,240,40,200,40,90),(240,80,240,190,130,240)): d.line(s(*p),fill=BLK,width=5*S)
    d.line(s(70,110,100,95),fill=WHITE,width=8*S); d.line(s(60,130,60,170),fill=WHITE,width=7*S)
def _bag(d,s,S):  # 300x400 ice bag with tubes
    d.rounded_rectangle(s(30,60,270,390),radius=40*S,fill=(235,248,255),outline=BLK,width=5*S)
    d.polygon(s(100,60,200,60,175,15,125,15),fill=(235,248,255),outline=BLK); d.rectangle(s(110,20,190,40),fill=RED)
    rnd=random.Random(2)
    for k in range(22):
        x,y=rnd.randint(60,220),rnd.randint(170,350); d.rounded_rectangle(s(x,y,x+34,y+44),radius=10*S,fill=(170,220,248),outline=(90,150,200),width=3*S); d.ellipse(s(x+10,y+12,x+24,y+30),fill=WHITE)
    d.rounded_rectangle(s(55,85,245,150),radius=14*S,fill=WHITE,outline=ICE,width=4*S); d.text(s(78,90),"น้ำแข็ง",font=font(44*S),fill=ICE)
def _tube(d,s,S):  # 200x200 single tube ice
    d.rounded_rectangle(s(40,20,160,180),radius=34*S,fill=(190,232,252),outline=BLK,width=5*S); d.ellipse(s(78,60,122,140),fill=WHITE,outline=(120,180,220),width=3*S)
def _glass(d,s,S,liq=(190,230,250)):  # 220x320
    d.polygon(s(30,30,190,30,170,300,50,300),fill=(240,250,255),outline=BLK); d.polygon(s(38,90,182,90,170,295,50,295),fill=liq)
    for x,y in ((70,110),(120,140),(80,190),(130,220)): d.rounded_rectangle(s(x,y,x+50,y+50),radius=10*S,fill=(230,250,255,230),outline=(120,170,210),width=3*S)
    d.line(s(30,30,190,30,170,300,50,300,30,30),fill=BLK,width=5*S); d.line(s(150,0,120,200),fill=(240,80,90),width=10*S)
def _sun(d,s,S):  # 280x280
    for k in range(12):
        a=k*math.pi/6; d.line(s(140+80*math.cos(a),140+80*math.sin(a),140+130*math.cos(a),140+130*math.sin(a)),fill=(250,170,30),width=14*S)
    d.ellipse(s(60,60,220,220),fill=(255,210,60),outline=BLK,width=5*S); d.arc(s(100,120,180,185),20,160,fill=BLK,width=6*S)
    d.ellipse(s(100,105,115,120),fill=BLK); d.ellipse(s(165,105,180,120),fill=BLK)
def _jar(d,s,S,col=(170,95,55)):  # 300x340 clay jar
    d.ellipse(s(20,60,280,330),fill=col,outline=BLK,width=5*S); d.rounded_rectangle(s(80,30,220,90),radius=16*S,fill=col,outline=BLK,width=5*S)
    d.ellipse(s(75,20,225,55),fill=(120,65,35),outline=BLK,width=4*S)
    for y in (150,210,260): d.arc(s(40,y-60,260,y+30),20,160,fill=(120,65,35),width=5*S)
def _fridge(d,s,S):  # 260x420
    d.rounded_rectangle(s(20,10,240,410),radius=24*S,fill=(240,245,250),outline=BLK,width=5*S); d.line(s(20,150,240,150),fill=BLK,width=5*S)
    d.rounded_rectangle(s(190,60,205,120),radius=6*S,fill=(150,160,170)); d.rounded_rectangle(s(190,190,205,290),radius=6*S,fill=(150,160,170))
    d.text(s(50,50),"❄",font=font(10*S),fill=ICE) if False else d.regular_polygon(s(90,80,30),6,fill=(150,210,245))
def _aircon(d,s,S):  # 380x170
    d.rounded_rectangle(s(10,20,370,150),radius=24*S,fill=(245,248,252),outline=BLK,width=5*S); d.line(s(30,120,350,120),fill=(150,160,170),width=6*S)
    d.ellipse(s(320,40,340,60),fill=GREEN)
def _house(d,s,S):  # 460x420 Thai stilt house
    d.polygon(s(30,170,230,20,430,170),fill=(150,90,50),outline=BLK); d.line(s(30,170,230,20,430,170,30,170),fill=BLK,width=5*S)
    d.line(s(30,170,10,140),fill=BLK,width=6*S); d.line(s(430,170,450,140),fill=BLK,width=6*S)
    d.rectangle(s(70,170,390,280),fill=(200,150,95),outline=BLK,width=5*S)
    for x in (110,290): d.rectangle(s(x,195,x+60,255),fill=(90,55,30),outline=BLK,width=3*S)
    for x in (80,190,300,380): d.rectangle(s(x-8,280,x+8,410),fill=(120,75,40),outline=BLK,width=3*S)
    d.line(s(330,280,420,400),fill=(120,75,40),width=10*S)
def _tree(d,s,S):  # 320x420
    d.rectangle(s(140,220,180,410),fill=(110,70,40),outline=BLK,width=4*S)
    for x,y,r in ((160,130,110),(80,180,80),(240,180,80),(160,60,70)): d.ellipse(s(x-r,y-r,x+r,y+r),fill=(70,150,70),outline=BLK,width=4*S)
def _ladle(d,s,S):  # 260x160 coconut-shell ladle
    d.chord(s(20,30,140,150),0,180,fill=(130,80,40),outline=BLK,width=5*S); d.line(s(130,90,250,40),fill=(110,70,40),width=14*S)
def _fan(d,s,S):  # 240x300 hand fan
    d.pieslice(s(10,10,230,230),200,340,fill=(220,170,90),outline=BLK,width=5*S)
    for a in range(205,340,15): d.line(s(120,120,120+110*math.cos(math.radians(a)),120+110*math.sin(math.radians(a))),fill=(150,100,50),width=3*S)
    d.line(s(120,120,120,290),fill=(110,70,40),width=14*S)
def _river(d,s,S):  # 460x160
    for k in range(4): d.arc(s(-20+k*110,40,110+k*110,130),200,340,fill=(80,150,200),width=10*S)
    for k in range(4): d.arc(s(30+k*110,90,160+k*110,160),200,340,fill=(80,150,200),width=10*S)
def _steam(d,s,S):  # 560x320 steamship
    d.polygon(s(20,190,540,190,490,290,70,290),fill=(60,60,80),outline=BLK); d.line(s(20,190,540,190,490,290,70,290,20,190),fill=BLK,width=5*S)
    d.rectangle(s(150,120,420,190),fill=(240,235,220),outline=BLK,width=5*S)
    for x in (180,240,300,360): d.ellipse(s(x,140,x+30,170),fill=(150,200,230),outline=BLK,width=2*S)
    d.rectangle(s(260,40,310,120),fill=(200,60,50),outline=BLK,width=5*S); d.rectangle(s(260,40,310,60),fill=BLK)
    d.line(s(440,190,440,60),fill=BLK,width=5*S)
def _ship(d,s,S):  # 560x320 sailing cargo ship w/ ice blocks
    d.polygon(s(20,200,540,200,480,290,80,290),fill=(140,90,50),outline=BLK); d.line(s(20,200,540,200,480,290,80,290,20,200),fill=BLK,width=5*S)
    d.line(s(280,200,280,20),fill=BLK,width=7*S); d.polygon(s(285,30,285,180,440,170),fill=(245,240,225),outline=BLK); d.polygon(s(275,40,275,180,140,170),fill=(245,240,225),outline=BLK)
    for x in (100,160,360,420): d.rectangle(s(x,160,x+50,200),fill=(180,225,250),outline=BLK,width=3*S)
def _crate(d,s,S):  # 380x300
    d.rectangle(s(20,80,360,290),fill=(190,140,80),outline=BLK,width=6*S)
    for y in (140,200,250): d.line(s(20,y,360,y),fill=(140,95,50),width=5*S)
    d.line(s(20,80,360,290),fill=(140,95,50),width=8*S)
    d.polygon(s(20,80,360,80,330,40,50,40),fill=(215,180,120),outline=BLK)
    rnd=random.Random(4)
    for _ in range(80): x,y=rnd.randint(40,340),rnd.randint(44,78); d.ellipse(s(x,y,x+6,y+4),fill=(230,200,140))
    d.rounded_rectangle(s(140,10,240,70),radius=8*S,fill=(200,235,250),outline=BLK,width=4*S)
def _factory(d,s,S):  # 480x330
    d.rectangle(s(20,140,460,320),fill=(150,140,170),outline=BLK,width=5*S)
    for k in range(3): d.polygon(s(20+k*147,140,20+k*147,70,167+k*147,140),fill=(110,100,140),outline=BLK)
    d.rectangle(s(380,20,420,140),fill=(90,80,110),outline=BLK,width=4*S)
    for x in (60,170,280): d.rectangle(s(x,190,x+70,250),fill=(180,225,250),outline=BLK,width=3*S)
    d.rectangle(s(380,240,430,320),fill=(70,60,90),outline=BLK,width=3*S)
def _store(d,s,S):  # 520x380 convenience store fridge with ice bags
    d.rounded_rectangle(s(20,20,500,370),radius=20*S,fill=(60,170,110),outline=BLK,width=5*S); d.rectangle(s(50,70,470,350),fill=(225,245,255),outline=BLK,width=4*S)
    d.rectangle(s(20,20,500,60),fill=(240,120,40),outline=BLK,width=4*S); d.text(s(170,22),"ICE",font=font(32*S),fill=WHITE)
    for r in range(2):
        for k in range(5):
            x=70+k*80; y=90+r*130; d.rounded_rectangle(s(x,y,x+64,y+115),radius=14*S,fill=(240,250,255),outline=(90,150,200),width=3*S); d.rectangle(s(x+10,y+20,x+54,y+40),fill=ICE)
def _codd(d,s,S):  # 180x420 Codd bottle
    d.rounded_rectangle(s(30,170,150,410),radius=30*S,fill=(120,190,150),outline=BLK,width=5*S)
    d.polygon(s(50,175,130,175,110,110,70,110),fill=(120,190,150),outline=BLK); d.rounded_rectangle(s(62,40,118,115),radius=14*S,fill=(120,190,150),outline=BLK,width=5*S)
    d.line(s(70,90,110,90),fill=BLK,width=4*S); d.ellipse(s(70,48,110,88),fill=(200,240,255),outline=BLK,width=3*S)
    d.line(s(55,200,55,380),fill=(200,240,220),width=8*S)
def _can(d,s,S):  # 200x340
    d.rounded_rectangle(s(30,30,170,320),radius=26*S,fill=(220,50,60),outline=BLK,width=5*S); d.rectangle(s(30,120,170,220),fill=WHITE)
    d.text(s(55,135),"ซ่า!",font=font(46*S),fill=(220,50,60)); d.ellipse(s(45,20,155,45),fill=(200,200,210),outline=BLK,width=3*S)
def _icecream(d,s,S):  # 260x360
    d.polygon(s(60,170,200,170,130,350),fill=(220,170,100),outline=BLK)
    for k in range(5): d.line(s(70+k*28,175,130,340),fill=(180,130,70),width=3*S)
    d.ellipse(s(40,40,220,200),fill=(250,245,230),outline=BLK,width=5*S); d.ellipse(s(70,0,190,110),fill=(250,200,210),outline=BLK,width=5*S)
def _person(d,s,S,col=(60,90,180),kid=False):  # 150x335
    d.ellipse(s(40,0,110,70),fill=SKIN,outline=BLK,width=3*S); d.chord(s(38,-4,112,50),180,360,fill=BLK)
    d.rounded_rectangle(s(25,75,125,230),radius=30*S,fill=col,outline=BLK,width=3*S)
    d.rectangle(s(40,225,65,330),fill=(50,50,60)); d.rectangle(s(85,225,110,330),fill=(50,50,60))
def _pedestal(d,s,S):  # 320x420
    d.rectangle(s(70,200,250,410),fill=(230,220,200),outline=BLK,width=5*S); d.rectangle(s(40,180,280,215),fill=(210,195,170),outline=BLK,width=5*S)
    d.rectangle(s(40,390,280,415),fill=(210,195,170),outline=BLK,width=5*S)
    c=spr(260,260,_cube).resize((180,180)); return c
def _news(d,s,S):  # 480x380
    d.rectangle(s(20,20,460,370),fill=(245,236,215),outline=BLK,width=5*S); d.line(s(40,90,440,90),fill=BLK,width=4*S)
    for y in range(120,350,28): d.line(s(40,y,220 if y>200 else 440,y),fill=(150,140,120),width=5*S)
    d.rectangle(s(240,210,440,350),fill=(210,200,180),outline=BLK,width=3*S)
def _coin(d,s,S):  # 140x140
    d.ellipse(s(10,10,130,130),fill=(200,140,60),outline=BLK,width=5*S); d.ellipse(s(35,35,105,105),outline=(150,95,40),width=5*S)
def _baht(d,s,S):  # 200x200
    d.ellipse(s(10,10,190,190),fill=(230,200,90),outline=BLK,width=6*S); d.text(s(70,40),"฿",font=font(110*S),fill=(150,100,30))
def _bus(d,s,S):  # 520x280 white bus
    d.rounded_rectangle(s(20,40,500,230),radius=30*S,fill=(250,250,245),outline=BLK,width=5*S)
    for x in range(50,420,80): d.rectangle(s(x,70,x+60,130),fill=(170,215,240),outline=BLK,width=3*S)
    d.rectangle(s(440,70,480,180),fill=(170,215,240),outline=BLK,width=3*S); d.rectangle(s(20,160,500,175),fill=(220,60,60))
    for x in (110,400): d.ellipse(s(x-40,190,x+40,270),fill=(40,40,45),outline=BLK,width=4*S); d.ellipse(s(x-15,215,x+15,245),fill=(200,200,210))
def _boat(d,s,S):  # 460x240 river ferry
    d.polygon(s(20,140,440,140,400,220,60,220),fill=(60,110,170),outline=BLK); d.line(s(20,140,440,140,400,220,60,220,20,140),fill=BLK,width=5*S)
    d.rectangle(s(90,60,360,140),fill=(240,235,220),outline=BLK,width=5*S); d.rectangle(s(80,45,370,65),fill=(200,60,50),outline=BLK,width=3*S)
    for x in (110,180,250,310): d.rectangle(s(x,80,x+40,115),fill=(170,215,240))
def _medal(d,s,S):  # 260x360
    d.polygon(s(80,10,130,140,180,10,150,10,130,70,110,10),fill=RED,outline=BLK)
    d.ellipse(s(30,120,230,320),fill=GOLD,outline=BLK,width=6*S); text_c(d,130*S,170*S,"1",110*S,fill=(150,100,30),stroke=0)
def _cart(d,s,S):  # 460x360 ice-dessert pushcart
    d.rectangle(s(40,150,380,280),fill=(200,60,50),outline=BLK,width=5*S); d.rectangle(s(60,90,360,150),fill=(220,240,250),outline=BLK,width=4*S)
    for x in (80,160,240): d.rounded_rectangle(s(x,40,x+50,95),radius=10*S,fill=[(250,80,90),(90,190,90),(250,200,50)][(x//80-1)%3],outline=BLK,width=3*S)
    d.line(s(380,170,450,120),fill=(90,60,40),width=12*S)
    for x in (110,320): d.ellipse(s(x-50,250,x+50,350),fill=(60,60,65),outline=BLK,width=5*S); d.ellipse(s(x-15,285,x+15,315),fill=(200,200,210))
def _plane(d,s,S):  # 300x200 wood shaving plane
    d.rounded_rectangle(s(20,70,280,170),radius=16*S,fill=(180,120,60),outline=BLK,width=5*S); d.polygon(s(120,40,170,40,150,150,130,150),fill=(170,175,185),outline=BLK)
    d.ellipse(s(200,40,260,90),fill=(150,95,45),outline=BLK,width=4*S)
def _bowl(d,s,S):  # 400x330
    d.chord(s(30,-10,370,220),0,180,fill=(240,240,250),outline=BLK,width=5*S)
    d.chord(s(70,10,330,230),180,360,fill=(250,250,255),outline=(170,200,230),width=4*S)
    d.chord(s(110,20,260,140),180,360,fill=(240,90,110)); d.chord(s(170,40,320,160),180,360,fill=(90,190,90))
    d.rectangle(s(30,102,370,108),fill=BLK)
def _lemon(d,s,S):  # 260x200
    d.ellipse(s(20,30,240,180),fill=(250,230,70),outline=BLK,width=5*S); d.ellipse(s(225,90,250,120),fill=(250,230,70),outline=BLK,width=4*S)
    d.line(s(100,40,90,10),fill=(80,150,60),width=8*S)
def _soda(d,s,S):  # 220x340 glass with fizzy yellow
    _glass(d,s,S,(240,230,140))
def _thermo(d,s,S):  # 120x420
    d.rounded_rectangle(s(40,20,80,340),radius=20*S,fill=WHITE,outline=BLK,width=5*S); d.ellipse(s(20,320,100,400),fill=RED,outline=BLK,width=5*S)
def _host(d,s,S):  # บ่าวอ้น 300x480 (ice-blue shirt variant)
    d.rounded_rectangle(s(55,250,245,470),radius=50*S,fill=(60,160,230),outline=BLK,width=5*S)
    d.text(s(112,320),"อ้น",font=font(48*S),fill=WHITE)
    d.ellipse(s(40,30,260,250),fill=SKIN,outline=BLK,width=5*S)
    d.chord(s(36,10,264,170),180,360,fill=(250,130,40),outline=BLK,width=5*S); d.rectangle(s(150,80,290,105),fill=(250,130,40),outline=BLK,width=4*S)
    for x in (110,190): d.ellipse(s(x-16,125,x+16,160),fill=BLK); d.ellipse(s(x-6,130,x+4,142),fill=WHITE)
    d.arc(s(100,160,200,220),20,160,fill=BLK,width=6*S)
    d.ellipse(s(60,170,95,195),fill=(250,150,150)); d.ellipse(s(205,170,240,195),fill=(250,150,150))
    d.line(s(240,330,285,260),fill=SKIN,width=22*S); d.polygon(s(250,215,300,225,295,270,260,265),fill=(220,245,255),outline=BLK)  # holding ice glass
def _beer(d,s,S): _glass(d,s,S,(240,190,60))
def _coffee(d,s,S): _glass(d,s,S,(120,75,45))
def _tea(d,s,S): _glass(d,s,S,(240,140,60))

SP={}
for k,f,sz in [("cube",_cube,(260,260)),("bag",_bag,(300,400)),("tube",_tube,(200,200)),("glass",_glass,(220,320)),("tea",_tea,(220,320)),("sun",_sun,(280,280)),
    ("jar",_jar,(300,340)),("fridge",_fridge,(260,420)),("aircon",_aircon,(380,170)),("house",_house,(460,420)),("tree",_tree,(320,420)),("ladle",_ladle,(260,160)),
    ("fan",_fan,(240,300)),("river",_river,(460,160)),("steam",_steam,(560,320)),("ship",_ship,(560,320)),("crate",_crate,(380,300)),("factory",_factory,(480,330)),
    ("store",_store,(520,380)),("codd",_codd,(180,420)),("can",_can,(200,340)),("icecream",_icecream,(260,360)),("news",_news,(480,380)),("coin",_coin,(140,140)),
    ("baht",_baht,(200,200)),("bus",_bus,(520,280)),("boat",_boat,(460,240)),("medal",_medal,(260,360)),("cart",_cart,(460,360)),("plane",_plane,(300,200)),
    ("bowl",_bowl,(400,330)),("lemon",_lemon,(260,200)),("soda",_soda,(220,340)),("thermo",_thermo,(120,420)),("host",_host,(300,480)),("beer",_beer,(220,320)),
    ("coffee",_coffee,(220,320))]:
    SP[k]=spr(*sz,f)
SP["jar2"]=spr(300,340,lambda d,s,S:_jar(d,s,S,(140,80,50)))
ped=Image.new("RGBA",(320,420)); dd=ImageDraw.Draw(ped); _pedestal(dd,lambda *v:list(v),1); ped.alpha_composite(SP["cube"].resize((180,180)),(70,10)); SP["pedestal"]=ped
SP["people"]=[spr(150,335,lambda d,s,S,c=c:_person(d,s,S,c)) for c in [(60,90,180),(200,70,90),(60,150,90),(220,160,40),(140,80,170)]]
SP["kid"]=SP["people"][3].resize((105,235))
cr=Image.new("RGBA",(420,340))
for j in range(3): cr.alpha_composite(SP["people"][j],(j*135,0))
SP["crowdi"]=cr
_sc={}
def scl(n,f=0.6,sep=False):
    key=(n if isinstance(n,str) else id(n),round(f,3),sep)
    if key not in _sc:
        im=SP[n] if isinstance(n,str) else n
        im=im.resize((max(1,int(im.width*f)),max(1,int(im.height*f))),Image.LANCZOS)
        if sep: im=sepia(im)
        _sc[key]=im
        if len(_sc)>500: _sc.clear()
    return _sc[key]
def put(fr,im,cx,cy,bob=0.0,t=0):
    y=cy+bob*math.sin(t*2.2); fr.alpha_composite(im,(int(cx-im.width/2),int(y-im.height/2)))
def pop(t,start=0.0,dur=0.35):
    u=(t-start)/dur
    if u<=0: return 0
    if u>=1: return 1
    return u+0.3*math.sin(u*math.pi)
def ease(u): u=max(0,min(1,u)); return u*u*(3-2*u)
def popin(fr,n,cx,cy,lt,start=0.0,f=1.0,bob=0,gt=0,sep=False):
    p=pop(lt,start)
    if p>0.05: put(fr,scl(n,round(f*min(1.1,p),2),sep),cx,cy,bob,gt)
def pill(d,cx,cy,txt,size=48,bg=SEP,fg=WHITE,ol=WHITE,maxw=900):
    f=font(size)
    while tw(d,txt,f)>maxw and size>20: size-=2; f=font(size)
    w=tw(d,txt,f)
    d.rounded_rectangle((cx-w/2-28,cy-size*0.6-12,cx+w/2+28,cy+size*0.75+10),radius=int(size*0.8),fill=bg,outline=ol,width=4)
    d.text((cx-w/2,cy-size*0.62),txt,font=f,fill=fg)
def arrow(d,x1,y1,x2,y2,col=GOLD,w=14):
    d.line((x1,y1,x2,y2),fill=col,width=w); a=math.atan2(y2-y1,x2-x1)
    d.polygon([(x2+30*math.cos(a),y2+30*math.sin(a)),(x2+26*math.cos(a+2.3),y2+26*math.sin(a+2.3)),(x2+26*math.cos(a-2.3),y2+26*math.sin(a-2.3))],fill=col)
def cross(d,cx,cy,r=60,col=RED,w=20):
    d.line((cx-r,cy-r,cx+r,cy+r),fill=col,width=w); d.line((cx-r,cy+r,cx+r,cy-r),fill=col,width=w)
def check(d,cx,cy,r=60,col=GREEN):
    d.line((cx-r,cy,cx-r*0.3,cy+r*0.7),fill=col,width=20); d.line((cx-r*0.3,cy+r*0.7,cx+r,cy-r*0.6),fill=col,width=20)
def card(d,x0,y0,x1,y1,past=True):
    if past: d.rectangle((x0+10,y0+10,x1+10,y1+10),fill=(90,55,25,90)); d.rectangle((x0,y0,x1,y1),fill=(250,240,215),outline=SEPD,width=6)
    else: d.rounded_rectangle((x0+10,y0+10,x1+10,y1+10),radius=30,fill=(10,60,110,80)); d.rounded_rectangle((x0,y0,x1,y1),radius=30,fill=WHITE,outline=ICE,width=8)
def flakes(d,t,x0,x1,n=18,seed=1):
    rnd=random.Random(seed)
    for k in range(n):
        x=rnd.uniform(x0,x1)+20*math.sin(t+k); y=(rnd.uniform(0,700)+t*60)%700+200
        d.regular_polygon((x,y,rnd.randint(5,10)),6,fill=(255,255,255,170))
def sweat(d,x,y,t):
    for k in range(3):
        u=(t*0.9+k*0.33)%1; d.ellipse((x+k*30-8,y+u*90-12,x+k*30+8,y+u*90+12),fill=(120,190,240,int(230*(1-u))))
def qmark(d,x,y,t,size=110,col=SEPD):
    text_c(d,x,y+10*math.sin(t*3),"?",size,fill=col,stroke=5,sc=WHITE)

def regions(D):
    return (D/2, (D+W)/2)
def visual(fr,d,sc,lt,gt,D):
    kind=sc[0]; side=sc[1]; Lc,Rc=regions(D); cy=540
    sep=side=="L"; cx=Lc if side=="L" else (Rc if side=="R" else 960)
    if kind=="show":
        items=sc[2]; n=len(items); span=(D-160) if side=="L" else (W-D-160)
        for j,it in enumerate(items):
            x=cx+(j-(n-1)/2)*min(460,span/max(1,n)); f=1.35 if n<3 else 1.0
            if it in ("sun",): f*=0.9
            popin(fr,it,x,cy,lt,0.1+j*0.25,f,6,gt+j,sep)
        if "sun" in items: sweat(d,cx+230,380,gt)
    elif kind=="pair":
        a,b,la,lb=sc[2],sc[3],sc[4],sc[5]
        popin(fr,a,Lc,cy-20,lt,0.05,1.0,5,gt,True); popin(fr,b,Rc,cy-20,lt,0.35,1.0,5,gt+1,False)
        if lt>0.4: pill(d,Lc,785,la,50,SEP,maxw=D-140)
        if lt>0.7: pill(d,Rc,785,lb,50,ICE,maxw=W-D-140)
    elif kind=="rewind":
        r=230; d.ellipse((960-r,cy-r,960+r,cy+r),fill=(255,255,255,235),outline=BLK,width=10)
        for k in range(12): a=k*math.pi/6; d.line((960+r*0.85*math.cos(a),cy+r*0.85*math.sin(a),960+r*0.95*math.cos(a),cy+r*0.95*math.sin(a)),fill=BLK,width=8)
        a1=-gt*6; a2=-gt*0.8
        d.line((960,cy,960+r*0.75*math.cos(a1),cy+r*0.75*math.sin(a1)),fill=RED,width=10); d.line((960,cy,960+r*0.5*math.cos(a2),cy+r*0.5*math.sin(a2)),fill=BLK,width=16)
        for k in range(3):
            a=-gt*2+k*2.1; d.arc((960-r-60,cy-r-60,960+r+60,cy+r+60),math.degrees(a),math.degrees(a)+40,fill=SEPD,width=14)
        if lt>0.3: pill(d,960,775,"ย้อนเวลา ~160 ปี",52,SEPD)
    elif kind=="nope":
        popin(fr,"cube",cx,cy,lt,0.1,1.2,5,gt,True)
        if lt>0.5: cross(d,cx,cy,150,RED,26)
        qmark(d,cx+250,320,gt); qmark(d,cx-260,360,gt+1,90)
    elif kind=="crowd":
        ppl=SP["people"]
        if sc[2]==0:
            for j in range(3): put(fr,scl(ppl[j],1.0,True),cx-330+j*330,cy+60,8*abs(math.sin(gt*3+j)),0)
            if lt>0.3: pill(d,cx-330,280,"น้ำแข็ง?",48,SEPD)
            if lt>0.8: pill(d,cx+300,300,"ไม่จริงหรอก!",48,RED)
        else:
            put(fr,scl("cube",0.7,True),cx,cy+120)
            for j in range(4): put(fr,scl(ppl[j],0.9,True),cx-480+j*320 if j<2 else cx+160+(j-2)*320,cy+40,6*abs(math.sin(gt*3+j)),0)
            for j in range(3): qmark(d,cx-300+j*300,280,gt+j,90)
    elif kind=="host":
        put(fr,scl("host",1.2),960,cy+40,8,gt)
        if lt>0.2:
            f=font(72); w=tw(d,sc[2],f); x=960+90; y=230
            d.rounded_rectangle((x,y,x+w+70,y+110),radius=40,fill=WHITE,outline=BLK,width=5); d.polygon([(x+40,y+105),(x+10,y+170),(x+110,y+105)],fill=WHITE,outline=BLK)
            d.text((x+35,y+12),sc[2],font=f,fill=INK)
        put(fr,scl("jar",0.7,True),Lc-120,cy+150,4,gt); put(fr,scl("bag",0.6),Rc+150,cy+150,4,gt+1)
    elif kind=="sides":
        p=ease(lt/0.6)
        text_c(d,Lc-(1-p)*300,360,"อดีต",190,fill=SEPD,stroke=8,sc=PAPER)
        text_c(d,Rc+(1-p)*300,360,"ปัจจุบัน",190,fill=ICED,stroke=8,sc=WHITE)
        if lt>0.6: arrow(d,Lc+80,700,Lc-120,700,SEPD,16); arrow(d,Rc-80,700,Rc+120,700,ICED,16)
        if lt>0.4: text_c(d,960,560,"VS",120,fill=RED,stroke=8,sc=WHITE)
    elif kind=="trio":
        for j,(it,lab,sp) in enumerate((("factory","โรงน้ำแข็ง",True),("bowl","น้ำแข็งไส",False),("codd","น้ำมะเน็ด",True))):
            x=420+j*540; popin(fr,it,x,cy-30,lt,0.1+j*0.4,0.85 if it!="codd" else 0.8,5,gt+j,sp)
            if lt>0.4+j*0.4: pill(d,x,785,lab,52,SEP if sp else ICE)
    elif kind=="nolist":
        items=sc[2]; n=len(items)
        for j,it in enumerate(items):
            x=cx+(j-(n-1)/2)*min(400,(D-150 if side=="L" else W-D-150)/n); f=0.75 if it not in ("aircon",) else 0.8
            if it=="crowdi": f=0.6
            popin(fr,it,x,cy,lt,0.1+j*0.35,f,4,gt+j,sep)
            if lt>0.4+j*0.35: cross(d,x,cy,95,RED,18)
    elif kind=="ask":
        put(fr,scl(SP["people"][0],1.1,True),cx-200,cy+40,4,gt); popin(fr,"glass",cx+150,cy+60,lt,0.2,0.8,4,gt,True)
        sweat(d,cx-230,300,gt); qmark(d,cx+170,280,gt,150)
    elif kind=="evap":
        put(fr,scl("jar",1.55,True),cx-120,cy+40)
        for k in range(14):
            yy=340+k*34; xx=cx-120+190*math.sqrt(max(0,1-((yy-cy-40)/270)**2))+8
            d.ellipse((xx-6,yy-6,xx+6,yy+6),fill=(60,40,25))
        if sc[2]==0:
            for k in range(6):
                u=(gt*0.6+k/6)%1; yy=360+k*60; xx=cx+80+u*60
                d.ellipse((xx-12,yy-16,xx+12,yy+16),fill=(110,180,230,int(255*(1-u*0.3))))
            if lt>0.5: pill(d,cx+330,320,"น้ำซึม",50,SEP)
        else:
            for k in range(6):
                u=(gt*0.5+k/6)%1; x=cx+120+k*35; y=700-u*420
                d.line((x,y,x+20*math.sin(u*9),y-50),fill=(255,120,60,int(220*(1-u))),width=8)
                d.ellipse((x-6,y-6,x+6,y+6),fill=(140,200,240,int(220*(1-u))))
            if lt>0.4: pill(d,cx+330,300,"ระเหย = พาความร้อนออก",44,SEP,maxw=520)
    elif kind=="thermo":
        put(fr,scl("jar",1.1,True),cx-260,cy+60)
        for j,(x,lv,lab) in enumerate(((cx+120,0.75,"อากาศ"),(cx+380,0.55,"น้ำในโอ่ง"))):
            put(fr,scl("thermo",1.0),x,cy)
            h=int(300*min(lv,lv*ease(lt/1.2))); d.rounded_rectangle((x-12,cy+150-h,x+12,cy+160),radius=10,fill=RED)
            pill(d,x,cy+270,lab,40,SEP)
        if lt>1.3: arrow(d,cx+250,330,cx+250,410,ICE,12)
    elif kind=="stilt":
        put(fr,scl("house",1.3,True),cx,cy+20)
        for k in range(4):
            u=(gt*0.5+k*0.25)%1; x=cx-500+u*1000; y=cy+170+k*18
            d.line((x,y,x+120,y),fill=(90,150,200,int(255*math.sin(u*math.pi))),width=10)
        if lt>0.6: pill(d,cx,280,"ลมพัดผ่านใต้ถุน",48,SEP)
    elif kind=="swipe":
        put(fr,scl("fridge",1.0),Rc-200,cy,4,gt); put(fr,scl("aircon",0.9),Rc+260,cy-120,3,gt+1); put(fr,scl("glass",0.75),Rc+260,cy+120,4,gt+2)
        flakes(d,gt,D,W)
    elif kind=="map":
        x0,y0,x1,y1=150,230,1770,860
        d.rounded_rectangle((x0,y0,x1,y1),radius=30,fill=(205,232,245,235),outline=SEPD,width=8)
        conts=[((240,300,640,560),"อเมริกา"),((820,280,1060,460),"ยุโรป"),((1250,330,1560,560),"เอเชีย")]
        for (a,b,c,e),lab in conts: d.ellipse((a,b,c,e),fill=(214,190,140),outline=SEPD,width=4)
        pts={"us":(420,420),"sg":(1440,640),"bk":(1400,500)}
        d.ellipse((1380,600,1500,680),fill=(214,190,140),outline=SEPD,width=4)
        for k,(x,y) in pts.items(): d.ellipse((x-16,y-16,x+16,y+16),fill=RED,outline=WHITE,width=4)
        pill(d,420,500,"อเมริกา",38,SEP); pill(d,1600,690,"สิงคโปร์",38,SEP); pill(d,1580,470,"สยาม",38,SEP)
        m=sc[2]
        if m==0:
            p=ease(lt/3); pts2=[(420+(1440-420)*u,420+(640-420)*u+180*math.sin(u*math.pi)) for u in [k/40*p for k in range(41)]]
            d.line(pts2,fill=(60,120,200),width=8); put(fr,scl("cube",0.35),pts2[-1][0],pts2[-1][1]-30)
        elif m==1:
            r=60+20*math.sin(gt*5); d.ellipse((420-r,420-r,420+r,420+r),outline=RED,width=8); put(fr,scl("ship",0.45,True),560+30*math.sin(gt),720)
        else:
            p=ease(lt/3.0); x=1440+(1400-1440)*p; y=640+(500-640)*p
            d.line((1440,640,1400,500),fill=(60,120,200),width=8); put(fr,scl("steam",0.3,True),x-40,y-10)
            d.rounded_rectangle((300,620,900,800),radius=24,fill=WHITE,outline=SEPD,width=6); text_c(d,600,660,"~15 วัน / เที่ยว",70,fill=SEPD,stroke=0)
    elif kind=="pond":
        d.ellipse((cx-560,cy+60,cx+560,cy+300),fill=(170,215,240),outline=SEPD,width=6)
        for j in range(4):
            x=cx-360+j*180; y=cy+150+20*(j%2)
            d.rectangle((x-60,y-40,x+60,y+40),fill=(225,245,255),outline=SEPD,width=4)
        put(fr,scl(SP["people"][1],0.9,True),cx+380,cy-30,0,0)
        a=math.sin(gt*5)*0.3; d.line((cx+330,cy-40,cx+250+40*a,cy+120),fill=(110,110,120),width=12)
        for k in range(12): x=(k*160+gt*30)%(D-100)+50; d.regular_polygon((x,280+(k*47)%200,8),6,fill=(255,255,255,200))
        if lt>0.4: pill(d,cx-200,300,"หน้าหนาว น้ำแข็งจับตัว",46,SEP)
    elif kind=="king":
        put(fr,scl("ship",1.2,True),cx+40*math.sin(gt*0.7),cy+80,6,gt)
        p=pop(lt,0.3,0.4)
        if p>0.05:
            y=300; s=min(1,p); d.polygon([(cx-140*s,y+70),(cx-140*s,y-40*s),(cx-70*s,y+10),(cx,y-70*s),(cx+70*s,y+10),(cx+140*s,y-40*s),(cx+140*s,y+70)],fill=GOLD,outline=BLK)
        if lt>0.6: pill(d,cx,785,"“ราชาน้ำแข็ง”",54,SEPD)
    elif kind=="year":
        put(fr,scl(sc[4],1.0 if sc[4]!="codd" else 0.9,True),cx+330 if side=="L" else cx-330,cy+20,4,gt)
        s=min(1,pop(lt,0.1,0.4)); bx=cx-300 if side=="L" else cx+300
        if s>0.05:
            bw=int(620*s); card(d,bx-bw//2,330,bx+bw//2,660,True)
            if s>0.8:
                text_c(d,bx,380,sc[2],84,fill=SEPD,stroke=0,maxw=560)
                text_c(d,bx,520,sc[3],40,fill=INK,stroke=0,maxw=560)
    elif kind=="bigq":
        s=min(1,pop(lt,0.05,0.4)); col=SEPD if side=="L" else ICED
        text_c(d,cx,cy-140,sc[2],int(150*max(0.1,s)),fill=col,stroke=8,sc=WHITE,maxw=1100)
        qmark(d,cx+380,250,gt,120,col); qmark(d,cx-420,300,gt+1,90,col)
        put(fr,scl("cube" if side=="L" else "bag",0.6,side=="L"),cx,cy+190,6,gt)
    elif kind=="crate":
        put(fr,scl("crate",1.4,True),cx,cy+60)
        for k in range(30):
            u=(gt*0.7+k/30)%1; x=cx-200+(k*53)%400; y=220+u*200
            d.ellipse((x-4,y-3,x+4,y+3),fill=(200,160,100,int(255*(1-u))))
        if lt>0.5: pill(d,cx-300,785,"หีบไม้",46,SEP)
        if lt>1.0: pill(d,cx+300,785,"ขี้เลื่อย",46,SEP)
    elif kind=="theory":
        for j,(x,lab,it) in enumerate(((cx-330,"ผลิตที่สิงคโปร์?","factory"),(cx+330,"น้ำแข็งธรรมชาติ?","pond"))):
            if lt>0.2+j*0.6:
                card(d,x-290,300,x+290,760,True)
                if it=="factory": put(fr,scl("factory",0.85,True),x,500)
                else:
                    d.ellipse((x-200,460,x+200,600),fill=(170,215,240),outline=SEPD,width=5)
                    for k in range(3): d.rectangle((x-150+k*110,500,x-90+k*110,550),fill=(225,245,255),outline=SEPD,width=3)
                text_c(d,x,660,lab,44,fill=SEPD,stroke=0,maxw=540)
        qmark(d,cx,240,gt,100)
    elif kind=="pricey":
        put(fr,scl("cube",0.9,True),cx-300,cy+40,5,gt)
        for k in range(min(8,int(lt*4)+1)): put(fr,scl("coin",0.8,True),cx+250,cy+230-k*36)
        if lt>0.6: pill(d,cx+250,280,"แพงมาก",54,RED)
        if lt>1.4: pill(d,cx-300,785,"มีน้อยมาก",48,SEP)
    elif kind=="lux":
        put(fr,scl("pedestal",1.2,True),cx,cy+40)
        for k in range(8):
            a=gt*1.5+k*0.785; x=cx+300*math.cos(a); y=cy-60+180*math.sin(a)
            r=14+6*math.sin(gt*6+k); d.polygon([(x,y-r),(x+r*0.3,y),(x,y+r),(x-r*0.3,y)],fill=GOLD); d.polygon([(x-r,y),(x,y+r*0.3),(x+r,y),(x,y-r*0.3)],fill=GOLD)
        if lt>0.5: pill(d,cx,250,"ของหรูของคนชั้นสูง",50,SEPD)
    elif kind=="pedestal":
        put(fr,scl("pedestal",1.1,True),cx,cy+20)
        for j in range(4):
            x=cx-480+j*320 if j<2 else cx+160+(j-2)*320; put(fr,scl(SP["people"][j],0.75,True),x,cy+140,6*abs(math.sin(gt*3+j)),0)
        if lt>0.4: pill(d,cx,250,"ของจริงนะ!",56,SEPD)
    elif kind=="nokid":
        put(fr,scl(SP["people"][2],1.0,True),cx-300,cy+30); put(fr,scl("kid",1.0,True),cx-80,cy+80,4,gt)
        put(fr,scl("cube",0.6,True),cx+250,cy+60,5,gt)
        if lt>0.5: cross(d,cx+250,cy+60,110,RED,18)
        if lt>0.9: pill(d,cx+250,290,"ของแสลง!",52,RED)
    elif kind=="news":
        put(fr,scl("news",1.4,True),cx-180,cy+40)
        f=font(46); d.text((cx-180-300+60,cy+40-250+40),sc[2],font=f,fill=SEPD)
        s=min(1,pop(lt,0.4,0.4))
        if s>0.05:
            bx=cx+400; card(d,bx-240,330,bx+240,560,True)
            if s>0.8: text_c(d,bx,360,sc[3],76,fill=SEPD,stroke=0,maxw=440); text_c(d,bx,470,sc[4],42,fill=INK,stroke=0,maxw=440)
    elif kind=="price":
        put(fr,scl("cube",0.9,True),cx-380,cy+20,4,gt)
        for k in range(4):
            if lt>0.3+k*0.25: put(fr,scl("coin",0.9,True),cx-40+k*120,cy+20)
        if lt>1.4: pill(d,cx+140,300,"4 อัฐ / ปอนด์",64,SEPD)
        if lt>2.0: pill(d,cx+140,780,"บริษัท แอนเดอร์สัน",44,SEP)
    elif kind=="coins":
        for k in range(min(64,int(lt*30))):
            r,cc=divmod(k,16); put(fr,scl("coin",0.45,True),cx-520+cc*68,360+r*80)
        if lt>2.0:
            text_c(d,cx-120,700,"64 อัฐ  =",70,fill=SEPD,stroke=0); put(fr,scl("baht",0.65,True),cx+240,740)
    elif kind=="sign":
        put(fr,scl("factory",1.45,True),cx,cy+60)
        d.rectangle((cx-260,250,cx+260,350),fill=(250,240,215),outline=SEPD,width=6); text_c(d,cx,260,"น้ำแข็งสยาม",70,fill=SEPD,stroke=0)
        if lt>0.6: pill(d,cx,790,"สะพานเหล็กล่าง • ถ.เจริญกรุง",44,SEP)
    elif kind=="namecard":
        card(d,cx-480,300,cx+480,760,True)
        d.ellipse((cx-420,380,cx-220,580),fill=(214,190,140),outline=SEPD,width=6); d.ellipse((cx-370,400,cx-270,500),fill=(180,150,110)); d.chord((cx-410,490,cx-230,640),180,360,fill=(180,150,110))
        text_c(d,cx+110,390,"นายเลิศ เศรษฐบุตร",64,fill=SEPD,stroke=0,maxw=560)
        if lt>1.2: text_c(d,cx+110,500,"ต่อมาคือ",40,fill=INK,stroke=0); text_c(d,cx+110,570,"พระยาภักดีนรเศรษฐ",56,fill=SEPD,stroke=0,maxw=560)
    elif kind=="bigtext":
        s=min(1,pop(lt,0.05,0.45))
        card(d,cx-560,320,cx+560,700,side=="L")
        if s>0.8: text_c(d,cx,380,sc[2],120,fill=SEPD if side=="L" else ICED,stroke=0,maxw=1040); text_c(d,cx,560,sc[3],50,fill=INK,stroke=0)
        put(fr,scl("cube",0.5,side=="L"),cx+520,300,6,gt)
    elif kind=="biz":
        put(fr,scl("boat",1.0,True),cx-300,cy+20+8*math.sin(gt*2)); put(fr,scl("bus",0.95,True),cx+320,cy+40,3,gt)
        if lt>0.3: pill(d,cx-300,780,"เรือเมล์",50,SEP)
        if lt>0.8: pill(d,cx+320,780,"รถเมล์ขาว",50,SEP)
    elif kind=="medal":
        put(fr,scl("factory",1.0,True),cx-260,cy+60); popin(fr,"medal",cx+330,cy,lt,0.3,1.0,6,gt,True)
        if lt>0.7: pill(d,cx,250,"หลายแหล่งว่า “แห่งแรก”",50,SEPD)
    elif kind=="cheaper":
        x0,y0,x1,y1=300,300,1620,780
        d.line((x0,y1,x1,y1),fill=BLK,width=8); d.line((x0,y0,x0,y1),fill=BLK,width=8)
        p=ease(lt/2.5); pts=[(x0+20+u*(x1-x0-60),y0+40+(y1-y0-120)*(1-math.exp(-3*u))) for u in [k/40*p for k in range(41)]]
        d.line(pts,fill=RED,width=14); put(fr,scl("coin",0.5),pts[-1][0],pts[-1][1]-50)
        pill(d,x0+180,y0-30,"ราคา",44,SEP); pill(d,x1-120,y1+50,"เวลา",40,ICE)
        if lt>2.5: pill(d,1300,420,"คนธรรมดาเข้าถึงได้",50,GREEN)
    elif kind=="spread":
        put(fr,scl("factory",0.75,True),960,cy)
        for k in range(8):
            a=k*math.pi/4; p=ease((lt-0.2-k*0.15)/0.8); r=380*p
            x=960+r*math.cos(a)*1.4; y=cy+r*math.sin(a)*0.8
            if p>0: d.line((960,cy,x,y),fill=(150,110,70),width=6); d.ellipse((x-22,y-22,x+22,y+22),fill=RED,outline=WHITE,width=4)
        if lt>1.5: pill(d,960,780,"หัวเมืองใหญ่รอบกรุงเทพ",46,SEP)
    elif kind=="jobs":
        x=Lc-200+((lt*80)%400); put(fr,scl("cart",0.9,True),x,cy+40,3*abs(math.sin(gt*6)),0)
        put(fr,scl("store",0.85),Rc,cy+20,3,gt)
        if lt>0.4: pill(d,Lc,785,"คนขนส่งน้ำแข็ง",46,SEP,maxw=D-140)
        if lt>0.9: pill(d,Rc,785,"ร้านขายน้ำแข็ง",46,ICE,maxw=W-D-140)
    elif kind=="syrup":
        put(fr,scl("cube",1.3,True),cx,cy+80)
        for k in range(8):
            u=(gt*1.2+k/8)%1; d.ellipse((cx-20+6*math.sin(k)-8,260+u*220-8,cx-20+6*math.sin(k)+8,260+u*220+8),fill=(200,50,60))
        d.polygon([(cx-90,210),(cx+40,210),(cx+10,260),(cx-50,260)],fill=(200,60,60),outline=BLK)
        if lt>0.6: pill(d,cx+380,320,"ราดน้ำหวาน",50,SEP)
    elif kind=="shave":
        put(fr,scl("cube",1.3,True),cx,cy+120)
        x=cx-160+140*math.sin(gt*4); put(fr,scl("plane",1.0,True),x,cy-120)
        for k in range(16):
            u=(gt*1.5+k/16)%1; xx=x+(k%5-2)*30; yy=cy-60+u*300
            d.regular_polygon((xx,yy,7),6,fill=(255,255,255,int(230*(1-u))))
        if lt>0.4: pill(d,cx+400,300,"กบไส",56,SEP)
    elif kind=="bowl":
        put(fr,scl("bowl",1.25),cx,cy+40,4,gt)
        if sc[2]==0:
            p=ease(lt/1.2); d.line((cx-60,280,cx-60,280+150*p),fill=(250,248,235),width=24)
            d.rounded_rectangle((cx-120,195,cx,285),radius=14,fill=(250,245,225),outline=BLK,width=5); text_c(d,cx-60,212,"นม",40,fill=(40,90,170),stroke=0)
            if lt>1.0: pill(d,cx+380,300,"นมข้นหวาน",50,ICE)
        else:
            labs=["ลอดช่อง","ทับทิมกรอบ","เฉาก๊วย","ลูกชิด"]; cols=[(90,190,90),(230,70,90),(60,50,50),(240,240,220)]
            for j,l in enumerate(labs):
                if lt>0.2+j*0.45:
                    x=cx-480+j*320; y=300 if j%2==0 else 360
                    pill(d,x,y,l,44,cols[j],WHITE if j!=3 else INK,ICE)
    elif kind=="fizz":
        put(fr,scl("codd",1.0,True),Lc,cy,4,gt); put(fr,scl("can",1.0),Rc,cy,4,gt+1)
        for x0 in (Lc,Rc):
            for k in range(10):
                u=(gt*0.8+k/10)%1; x=x0+40*math.sin(k*2+gt); y=cy-150-u*200
                d.ellipse((x-10,y-10,x+10,y+10),outline=(255,255,255,int(255*(1-u))),width=4)
        if lt>0.4: text_c(d,960,250,"ซ่า~",110,fill=ICED,stroke=6,sc=WHITE)
    elif kind=="word":
        card(d,cx-560,300,cx+560,700,True)
        text_c(d,cx,340,"Lemonade",110,fill=INK,stroke=0)
        if lt>0.8: arrow(d,cx,480,cx,540,SEPD,14)
        if lt>1.2: text_c(d,cx,560,"“มะเน็ด”",100,fill=SEPD,stroke=0)
    elif kind=="codd":
        put(fr,scl("codd",1.7,True),cx-120,cy+40)
        if sc[2]==0:
            r=70+10*math.sin(gt*5); d.ellipse((cx-120-r,cy-235-r,cx-120+r,cy-235+r),outline=RED,width=8)
            if lt>0.5: pill(d,cx+320,330,"ลูกแก้วปิดปากขวด",48,SEP)
        else:
            y=180+40*max(0,math.sin(gt*4)); d.line((cx-120,y-130,cx-120,y),fill=(130,85,45),width=22)
            if lt>0.5: pill(d,cx+320,330,"แรงแก๊สดันปิดแน่น",46,SEP)
            if lt>1.6: pill(d,cx+320,460,"ใช้ไม้กระแทกเปิด",46,SEPD)
    elif kind=="fair":
        for j in range(3):
            x=cx-460+j*460; d.polygon([(x-180,380),(x,280),(x+180,380)],fill=[(200,70,60),(220,170,60),(80,140,90)][j],outline=BLK)
            d.rectangle((x-150,380,x+150,620),fill=(240,230,200),outline=BLK,width=5)
            put(fr,scl("codd",0.5,True),x-60,540); put(fr,scl("codd",0.5,True),x+40,540)
        for k in range(10): x=200+k*130; d.ellipse((x-10,260+12*math.sin(gt*3+k)-10,x+10,260+12*math.sin(gt*3+k)+10),fill=GOLD)
        if lt>0.5: pill(d,cx,785,"งานวัด • โรงหนัง • ร้านค้า",48,SEP)
    elif kind=="store":
        put(fr,scl("store",1.4),cx,cy+40,0,gt); flakes(d,gt,D,W,14)
        if lt>0.5: pill(d,cx,250,"น้ำแข็งถุงในตู้แช่",50,ICE)
    elif kind=="types":
        m=sc[2]
        if m==0:
            popin(fr,"tube",cx-250,cy,lt,0.1,0.8,5,gt); popin(fr,"tube",cx+250,cy,lt,0.5,1.4,5,gt+1)
            if lt>0.4: pill(d,cx-250,785,"หลอดเล็ก",50,ICE)
            if lt>0.8: pill(d,cx+250,785,"หลอดใหญ่",50,ICE)
        elif m==1:
            for j,(x,y,f,a) in enumerate(((cx-280,cy+40,0.9,12),(cx,cy-40,1.1,-8),(cx+280,cy+60,0.8,20))):
                if lt>0.1+j*0.3: put(fr,scl("cube",f).rotate(a,expand=True,resample=Image.BICUBIC),x,y,5,gt+j)
            if lt>0.6: pill(d,cx,785,"น้ำแข็งกั๊ก",54,ICE)
        else:
            d.chord((cx-360,cy-60,cx+360,cy+360),180,360,fill=(245,252,255),outline=ICE,width=6)
            for k in range(60): rr=random.Random(k); x=cx+rr.uniform(-300,300); y=cy+rr.uniform(-40,140); d.regular_polygon((x,y,rr.randint(6,12)),6,fill=(190,230,250))
            if lt>0.4: pill(d,cx,785,"น้ำแข็งเกล็ด",54,ICE)
    elif kind=="drinks":
        for j,(it,lab) in enumerate((("glass","น้ำเปล่า"),("tea","ชาเย็น"),("coffee","กาแฟ"),("beer","เบียร์"))):
            x=cx-480+j*320; popin(fr,it,x,cy,lt,0.1+j*0.35,0.95,5,gt+j)
            if lt>0.3+j*0.35: pill(d,x,785,lab,46,ICE)
    elif kind=="label":
        m=sc[2]; put(fr,scl("bag",1.5),cx-280,cy+40)
        card(d,cx+20,300,cx+720,720,False)
        d.rounded_rectangle((cx+70,350,cx+250,450),radius=16,fill=WHITE,outline=GREEN,width=8); text_c(d,cx+160,360,"อย.",60,fill=GREEN,stroke=0)
        d.line((cx+280,380,cx+680,380),fill=(160,170,180),width=8); d.line((cx+280,420,cx+600,420),fill=(160,170,180),width=8)
        if m>=1:
            text_c(d,cx+370,500,"น้ำแข็งใช้รับประทานได้",48,fill=(20,60,200),stroke=0,maxw=620)
            if m==1: d.rounded_rectangle((cx+50,485,cx+690,575),radius=14,outline=RED,width=6)
        else:
            r=110+10*math.sin(gt*5); d.ellipse((cx+160-r,400-r*0.6,cx+160+r,400+r*0.6),outline=RED,width=7)
        if m==2 and lt>0.3: check(d,cx+370,640,60)
    elif kind=="comment":
        put(fr,scl("host",1.1),Lc,cy+40,6,gt)
        card(d,D+80,300,W-80,740,False)
        for j,l in enumerate(("หลอดเล็ก?","หลอดใหญ่?","น้ำแข็งไส?")):
            if lt>0.3+j*0.7:
                y=350+j*125; d.ellipse((D+120,y,D+190,y+70),fill=[ICE,ORANGE,RED][j]); text_c(d,D+(W-D)/2+40,y+4,l,54,fill=INK,stroke=0,maxw=W-D-320)
    elif kind=="subscribe":
        put(fr,scl("host",1.1),Lc,cy+40,6,gt)
        p=pop(lt,0.1,0.4); s=1+0.06*math.sin(gt*6)
        if p>0.05:
            bw,bh=int(700*s*min(1,p)),int(160*s*min(1,p))
            d.rounded_rectangle((Rc-bw//2,520-bh//2,Rc+bw//2,520+bh//2),radius=40,fill=(230,30,40),outline=WHITE,width=8)
            if p>0.8: text_c(d,Rc,470,"กดติดตาม",92,fill=WHITE,stroke=4)
        text_c(d,Rc,680,"บ่าวอ้น อินดี้",80,fill=ORANGE,stroke=6,sc=WHITE)
        put(fr,scl("cube",0.3),Rc+360*math.cos(gt),320+20*math.sin(gt*2))
    else:
        raise ValueError(kind)

def background(D,gt):
    fr=NBG.copy(); fr.paste(PBG.crop((0,0,int(D),H)),(0,0))
    d=ImageDraw.Draw(fr,"RGBA")
    # jagged ice-crack divider
    pts=[]; rnd=random.Random(7)
    for k in range(0,23): y=100+k*40; pts.append((D+(rnd.uniform(-16,16) if 0<k<22 else 0),y))
    d.line(pts,fill=WHITE,width=14); d.line(pts,fill=(120,190,235),width=5)
    return fr

def header(d,i):
    d.rectangle((0,0,W,96),fill=(30,40,60))
    d.rectangle((0,0,W//2,96),fill=(90,58,30)); d.rectangle((0,90,W,96),fill=GOLD)
    f=font(42); s=TOPIC; w=tw(d,s,f); d.text((40,22),s,font=f,fill=WHITE)
    if i>0 and i<NCH-1: lab=f"บทที่ {i}/5"
    elif i==0: lab="เปิดเรื่อง"
    else: lab="สรุป"
    f3=font(38); w3=tw(d,lab,f3); d.text((W/2+40,26),lab,font=f3,fill=(200,230,250))
    f2=font(38); tag="บ่าวอ้น อินดี้"; w2=tw(d,tag,f2)
    d.rounded_rectangle((W-w2-90,16,W-30,82),radius=33,fill=ORANGE,outline=WHITE,width=4)
    d.text((W-w2-60,25),tag,font=f2,fill=WHITE)
def tabs(d,D):
    pill(d,D-95,880,"อดีต",34,SEPD,maxw=300); pill(d,D+120,880,"ปัจจุบัน",34,ICED,maxw=300)
def caption(d,txt,lt,cx):
    s=min(1,lt/0.25); size=48; f=font(size)
    while tw(d,txt,f)>900: size-=2; f=font(size)
    w=tw(d,txt,f); y=120-(1-s)*60; cx=max(w/2+60,min(W-w/2-60,cx))
    d.rounded_rectangle((cx-w/2-34,y,cx+w/2+34,y+size+28),radius=int((size+28)/2),fill=WHITE,outline=GOLD,width=4)
    d.text((cx-w/2,y+3),txt,font=f,fill=INK)
def subtitle(d,s):
    if not s: return
    size=50; f=font(size)
    while tw(d,s,f)>1700: size-=2; f=font(size)
    w=tw(d,s,f)
    d.rounded_rectangle(((W-w)/2-34,928,(W+w)/2+34,928+size+46),radius=18,fill=(15,20,35,215),outline=(200,235,255,200),width=3)
    d.text(((W-w)/2,940),s,font=f,fill=WHITE,stroke_width=3,stroke_fill=BLK)

def find_block(gt):
    for b in blocks:
        if b[1]<=gt<b[1]+b[2]: return b
    return blocks[-1]

TBG_L=PBG.copy(); TBG_R=NBG.copy()
def title_card(i,lt,gt):
    fr=Image.new("RGBA",(W,H),(20,25,40,255)); p=ease(lt/0.7)
    # diagonal halves slide in
    mask=Image.new("L",(W,H),0); md=ImageDraw.Draw(mask); off=int((1-p)*1100)
    md.polygon([(0-off,0),(1160-off,0),(760-off,H),(0-off,H)],fill=255); fr.paste(TBG_L,(0,0),mask)
    mask2=Image.new("L",(W,H),0); m2=ImageDraw.Draw(mask2)
    m2.polygon([(1160+off,0),(W+off,0),(W+off,H),(760+off,H)],fill=255); fr.paste(TBG_R,(0,0),mask2)
    d=ImageDraw.Draw(fr,"RGBA")
    if p>0.95: d.line((1160,0,760,H),fill=WHITE,width=16)
    put(fr,scl("jar",0.8,True),230,330,6,gt); put(fr,scl("bag",0.75),1700,330,6,gt+1)
    name=TIMING[i]["name"]
    q=pop(lt,0.5,0.45)
    if q>0.05:
        s=min(1.05,q); r=int(150*s)
        d.regular_polygon((960,330,r),6,fill=(225,248,255),outline=ICED,width=10)
        if s>0.9:
            if i<NCH-1: text_c(d,960,250,str(i),150,fill=ICED,stroke=0)
            else: text_c(d,960,282,"สรุป",90,fill=ICED,stroke=0)
        if s>0.9:
            if i<NCH-1:
                parts=name.split(" ",2); rest=parts[2] if len(parts)>2 else name
                d.rounded_rectangle((260,560,1660,760),radius=30,fill=(30,40,60,235),outline=GOLD,width=8)
                text_c(d,960,600,rest,90,fill=WHITE,stroke=0,maxw=1320)
                pill(d,960,830,"บทที่ "+str(i),44,SEPD)
            else:
                d.rounded_rectangle((260,560,1660,760),radius=30,fill=(30,40,60,235),outline=GOLD,width=8)
                text_c(d,960,600,"อดีต VS ปัจจุบัน",100,fill=WHITE,stroke=0)
    header(ImageDraw.Draw(fr),i)
    return fr.convert("RGB")

def scene_at(i,k): return PLAN[i][k][0]
def render(gt):
    kind,bs,bd,i=find_block(gt)
    lt_block=gt-bs
    if kind=="title": return title_card(i,lt_block,gt)
    if kind=="pad":
        D=420; fr=background(D,gt); ov=Image.new("RGBA",(W,H)); visual(ov,ImageDraw.Draw(ov),PLAN[0][0][0],0,gt,D); fr.alpha_composite(ov); header(ImageDraw.Draw(fr),0); return fr.convert("RGB")
    if kind=="end":
        D=960; fr=background(D,gt); ov=Image.new("RGBA",(W,H)); visual(ov,ImageDraw.Draw(ov),("subscribe","S"),lt_block+3,gt,D); fr.alpha_composite(ov); header(ImageDraw.Draw(fr),NCH-1); return fr.convert("RGB")
    segs=TIMING[i]["segs"]; at=lt_block
    k=0
    for j,(a,b,_) in enumerate(segs):
        if at>=a-0.25: k=j
    a=segs[k][0]-0.25 if k>0 else 0
    lt=at-a; dur=segs[k][1]-a
    sc,cap=PLAN[i][k]
    prev=PLAN[i][k-1][0][1] if k>0 else (PLAN[i-1][-1][0][1] if i>0 else "R")
    D0=DPOS[prev]; D1=DPOS[sc[1]]; D=D0+(D1-D0)*ease(lt/0.6)
    fr=background(D,gt); ov=Image.new("RGBA",(W,H)); d2=ImageDraw.Draw(ov)
    visual(ov,d2,sc,lt,gt,D1 if lt>0.6 else D)
    fr.alpha_composite(ov)
    d=ImageDraw.Draw(fr,"RGBA")
    Lc,Rc=regions(D)
    ccx=Lc if sc[1]=="L" else (Rc if sc[1]=="R" else 960)
    header(d,i); tabs(d,D); caption(d,cap,lt,ccx)
    sub=None
    for (sa,sb,s) in segs:
        if sa-0.15<=at<sb+0.1: sub=s
    if sub is None:
        prv=[s for (sa,sb,s) in segs if sb<=at]
        sub=prv[-1] if prv and at<segs[-1][1]+0.3 else None
    subtitle(d,sub)
    return fr.convert("RGB")

def build_audio():
    # soft ice-clink chime on each chapter card
    subprocess.run(["ffmpeg","-y","-loglevel","error","-f","lavfi","-i","sine=frequency=2093:duration=0.6","-f","lavfi","-i","sine=frequency=2637:duration=0.7",
        "-filter_complex","[0]afade=t=out:st=0.02:d=0.55,volume=0.10[a];[1]adelay=120,afade=t=out:st=0.02:d=0.6,volume=0.08[b];[a][b]amix=2:normalize=0","-ar","44100","-ac","1",f"{B}/clink.wav"],check=True)
    ins=[]; fl=[]
    for i in range(NCH): ins+=["-i",f"{B}/audio/stp{i}.wav"]
    ins+=["-i",f"{B}/clink.wav"]; n=NCH
    for i in range(n): fl.append(f"[{i}]aresample=44100,aformat=channel_layouts=mono,adelay={int(audio_offsets[i]*1000)}[v{i}]")
    titles=[b for b in blocks if b[0]=="title"]
    fl.append(f"[{n}]asplit={len(titles)}"+"".join(f"[c{k}]" for k in range(len(titles))))
    for k,b in enumerate(titles): fl.append(f"[c{k}]adelay={int((b[1]+GAP+0.4)*1000)}[d{k}]")
    fl.append("".join(f"[v{i}]" for i in range(n))+"".join(f"[d{k}]" for k in range(len(titles)))
              +f"amix={n+len(titles)}:normalize=0,apad,atrim=0:{TOTAL:.3f},loudnorm=I=-16:TP=-1.5:LRA=11[out]")
    subprocess.run(["ffmpeg","-y","-loglevel","error"]+ins+["-filter_complex",";".join(fl),"-map","[out]","-ar","44100","-ac","2","-c:a","pcm_s16le",f"{B}/voice_full.wav"],check=True)

def render_range(idx,a,b):
    fin=f"{B}/part{idx:02d}.mp4"
    if os.path.exists(fin): return fin
    tmp=fin+".tmp.mp4"
    p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
        "-c:v","libx264","-preset","veryfast","-crf","21","-pix_fmt","yuv420p","-threads","1",tmp],stdin=subprocess.PIPE)
    for f in range(a,b): p.stdin.write(render(f/FPS).tobytes())
    p.stdin.close(); assert p.wait()==0; os.rename(tmp,fin); return fin

def thumb(path):
    # vertical split: sepia left / icy right, jagged crack, giant two-line title band across the middle
    D=960; im=background(D,0); d=ImageDraw.Draw(im,"RGBA")
    put(im,scl("crate",1.15,True),430,690); put(im,scl("cube",0.9,True),430,470)
    put(im,scl("bag",1.15),1430,640); put(im,scl("tea",0.95),1720,700)
    for x,y in ((250,300),(640,330)): text_c(d,x,y,"?",130,fill=SEPD,stroke=6,sc=WHITE)
    d.rounded_rectangle((40,30,620,190),radius=30,fill=SEPD,outline=WHITE,width=6); text_c(d,330,42,"อดีต",92,fill=WHITE,stroke=0)
    d.rounded_rectangle((1300,30,1880,190),radius=30,fill=ICED,outline=WHITE,width=6); text_c(d,1590,42,"ปัจจุบัน",92,fill=WHITE,stroke=0)
    d.rectangle((0,785,W,1080),fill=(20,25,40,235)); d.rectangle((0,785,W,812),fill=GOLD)
    text_c(d,960,815,"คนไทยเคยไม่เชื่อว่ามีน้ำแข็ง!",120,fill=WHITE,stroke=8,maxw=1820)
    text_c(d,960,965,"ก้อนแรกนั่งเรือมา 15 วัน",70,fill=GOLD,stroke=5,maxw=1500)
    f2=font(46); tag="บ่าวอ้น อินดี้"; w2=tw(d,tag,f2)
    d.rounded_rectangle((960-w2/2-40,210,960+w2/2+40,290),radius=36,fill=ORANGE,outline=WHITE,width=5); d.text((960-w2/2,220),tag,font=f2,fill=WHITE)
    im.convert("RGB").resize((1280,720),Image.LANCZOS).save(path,quality=90)

if __name__=="__main__":
    mode=sys.argv[1]
    if mode=="info": print("TOTAL",TOTAL,audio_offsets)
    elif mode=="stills":
        for x in sys.argv[2:]: render(float(x)).save(f"{B}/still_{x}.jpg",quality=85)
    elif mode=="keys":
        os.makedirs(f"{B}/keys",exist_ok=True)
        for i,c in enumerate(TIMING):
            if sys.argv[2:] and str(i) not in sys.argv[2:]: continue
            off=[b for b in blocks if b[0]=="chap" and b[3]==i][0][1]
            for k,(a,b,_) in enumerate(c["segs"]):
                render(off+min(b-0.1,a+1.8)).resize((640,360)).save(f"{B}/keys/{i}_{k:02d}.jpg",quality=70)
    elif mode=="titles":
        os.makedirs(f"{B}/keys",exist_ok=True)
        for b in blocks:
            if b[0]=="title": render(b[1]+2.5).resize((640,360)).save(f"{B}/keys/t{b[3]}.jpg",quality=70)
    elif mode=="audio": build_audio()
    elif mode=="thumb": thumb(sys.argv[2])
    elif mode=="part":
        idx=int(sys.argv[2]); n=int(sys.argv[3]); N=int(round(TOTAL*FPS))
        chunk=math.ceil(N/n); render_range(idx,idx*chunk,min(N,(idx+1)*chunk))
