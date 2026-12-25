import math, subprocess, sys, os, json, random
from PIL import Image, ImageDraw, ImageFont
# Long landscape video: "5 สิ่งประดิษฐ์ที่เกิดโดยบังเอิญ" (บ่าวอ้น อินดี้) — Top-5 countdown style. 1920x1080.
W,H,FPS=1920,1080,25
F="/usr/share/fonts/opentype/tlwg/Loma-Bold.otf"
_fc={}
def font(s):
    s=int(s)
    if s not in _fc: _fc[s]=ImageFont.truetype(F,s,layout_engine=ImageFont.Layout.RAQM)
    return _fc[s]
B="/home/claude/build"
WHITE=(255,255,255); BLK=(18,18,28); MAG=(235,50,140); CYAN=(40,220,240); LIME=(170,240,60); GOLD=(255,200,40)
INK=(25,20,60); RED=(225,50,50); BAMBOO=(205,170,90); PAPER=(250,240,215); SKIN=(240,200,160)
TOPIC="5 สิ่งประดิษฐ์ บังเอิญ"
RANK=[None,5,4,3,2,1,None]

TIMING=json.load(open(f"{B}/timing.json"))
for c in TIMING:
    for s in c["segs"]:
        s[2]=s[2].replace("ถึง20","ถึง 20").replace("ราว88","ราว 88").replace("ราว90","ราว 90")
LEAD=0.4; GAP=0.5; TITLE=4.0; ENDPAD=3.0
blocks=[]; t=0.0; audio_offsets=[]
blocks.append(("pad",t,LEAD,0)); t+=LEAD
for i,c in enumerate(TIMING):
    if i>0:
        blocks.append(("title",t,GAP+TITLE,i)); t+=GAP+TITLE
    audio_offsets.append(t)
    blocks.append(("chap",t,c["dur"],i)); t+=c["dur"]
blocks.append(("end",t,ENDPAD,6)); t+=ENDPAD
TOTAL=t


PLAN=[
[("host_hi","สวัสดีครับ บ่าวอ้นเอง"),("objects5","ของใช้ใกล้ตัว"),("oops","เกิดจากความผิดพลาด!"),("swap","ตั้งใจอย่างหนึ่ง ได้อีกอย่าง"),("flopwin","ล้มเหลว กลายเป็นของที่ใช้ทั่วโลก"),("countdown","นับถอยหลัง 5 สิ่งประดิษฐ์"),("trophy_q","อันดับ 1 คืออะไร?"),("host_go","ไปเริ่มกันเลย!")],
[("rankcard","อันดับ 5"),("big:1943","ค.ศ. 1943 • อเมริกา"),("engineer","ริชาร์ด เจมส์"),("ship","สปริงพยุงเครื่องมือบนเรือ"),("shelf_fall","สปริงตกจากชั้น"),("slinky_walk","พลิกตัวลงมาเป็นท่อน"),("slinky_walk","เหมือนกำลังเดิน!"),("idea","นี่แหละ ของเล่นเด็ก"),("talk","เบตตี้ ตั้งชื่อ สลิงกี้"),("store","วางขายในห้าง ขายดีมาก"),("years","หลายสิบปี ยังมีขาย"),("shelf_fall","สปริงตก = ของเล่นใหม่")],
[("rankcard","อันดับ 4"),("can","ตอนแรกไม่ใช่ของเล่น"),("wall_clean","ถูคราบเขม่าบนผนัง"),("coal","สมัยใช้ถ่านหิน ผนังสกปรก"),("wall_clean","ก้อนนิ่มๆ ไว้ถูผนัง"),("sales_down","เปลี่ยนเชื้อเพลิง ขายไม่ดี"),("kids_play","เด็กๆ เอาไปปั้นเล่น"),("colors","เติมสี ขายเป็นของเล่น"),("can","เด็กทั่วโลกรู้จัก"),("idea","แค่ยังไม่เจอลูกค้าที่ใช่")],
[("rankcard","อันดับ 3"),("tube","กาวตราช้าง = ซุปเปอร์กลู"),("lens","ปี 1942 หาพลาสติกใส"),("sticky_hand","ติดทุกอย่างที่แตะ"),("trash","ใช้ไม่ได้! โยนทิ้ง"),("big:1951","เจออีกครั้ง"),("idea","ความเหนียว คือจุดเด่น"),("drop_stick","หยดเดียว ติดแล้ว"),("home","อยู่ในบ้านเกือบทุกหลัง"),("sticky_hand","ระวังนิ้วติดกัน!")],
[("rankcard","อันดับ 2"),("big:1938","นักเคมี รอย พลันเคตต์"),("gas_tank","ทดลองก๊าซทำความเย็น"),("gas_tank","เปิดวาล์ว ก๊าซไม่ออก"),("gas_tank","ถังยังหนักอยู่"),("cut_tank","ตัดถังออกดู"),("powder","ผงสีขาว ลื่นมาก"),("slide","ลื่น ทนร้อน ไม่ติด"),("pan_egg","นำไปเคลือบกระทะ"),("pan_egg","ไข่ไม่ติดกระทะ")],
[("rankcard","อันดับ 1"),("big:1968","นักเคมี สเปนเซอร์ ซิลเวอร์"),("weak_glue","ได้กาวติดเบาๆ ลอกง่าย"),("question","เอาไปทำอะไรดี?"),("talk","เล่าให้เพื่อนฟังหลายปี"),("big:1974","อาร์ต ฟราย"),("bookmark_fall","ที่คั่นหนังสือเพลงหลุด"),("idea","นึกถึงกาวของซิลเวอร์"),("note_stick","แปะได้ ลอกได้ ไม่ทิ้งรอย"),("notes_desk","โต๊ะทำงานทั่วโลก"),("trophy","กาวล้มเหลว รอวันที่เหมาะ")],
[("recap0","สรุป TOP 5"),("recap5","5 • สลิงกี้"),("recap4","4 • แป้งโดว์"),("recap3","3 • กาวตราช้าง"),("recap2","2 • เทฟลอน"),("recap1","1 • โพสต์อิท"),("idea","ผิดพลาด แค่ยังหาที่ใช้ไม่เจอ"),("subscribe","กดติดตาม บ่าวอ้น อินดี้"),("host_hi","สวัสดีครับ!")],
]
for i,c in enumerate(TIMING): assert len(PLAN[i])==len(c["segs"]),(i,len(PLAN[i]),len(c["segs"]))

BGS=[((70,150,235),(170,220,250)),((60,110,230),(150,200,250)),((235,100,60),(250,190,110)),((30,150,120),(120,220,170)),((70,70,110),(150,150,190)),((250,190,40),(255,240,150)),((15,25,70),(50,80,160))]
ACC=[MAG,LIME,GOLD,CYAN,LIME,MAG,GOLD]

def grad(c1,c2,w=W,h=H):
    im=Image.new("RGB",(w,h)); d=ImageDraw.Draw(im)
    for y in range(h):
        u=y/h; d.line([(0,y),(w,y)],fill=tuple(int(c1[k]*(1-u)+c2[k]*u) for k in range(3)))
    return im.convert("RGBA")
BGIM=[grad(*c) for c in BGS]

def tw(d,s,f): return d.textlength(s,font=f)
def text_c(d,cx,y,s,size,fill=WHITE,stroke=6,sc=BLK,maxw=1700):
    f=font(size)
    while tw(d,s,f)>maxw and size>20: size-=2; f=font(size)
    w=tw(d,s,f); d.text((cx-w/2,y),s,font=f,fill=fill,stroke_width=stroke,stroke_fill=sc)
def spr(w,h,fn):
    S=2; im=Image.new("RGBA",(w*S,h*S)); d=ImageDraw.Draw(im)
    fn(d,lambda *v:[x*S for x in v],S); return im.resize((w,h),Image.LANCZOS)

# ---------- sprites
def _person(d,s,S,col=(60,90,180),hair=BLK):  # 150x335
    d.ellipse(s(40,0,110,70),fill=SKIN,outline=BLK,width=3*S); d.chord(s(38,-4,112,50),180,360,fill=hair)
    d.rounded_rectangle(s(25,75,125,230),radius=30*S,fill=col,outline=BLK,width=3*S)
    d.rectangle(s(40,225,65,330),fill=(50,50,60)); d.rectangle(s(85,225,110,330),fill=(50,50,60))
def _ship(d,s,S):
    d.polygon(s(20,260,420,260,370,330,70,330),fill=(120,70,40),outline=BLK)
    d.rectangle(s(205,40,220,262),fill=(90,50,30)); d.rectangle(s(120,90,135,262),fill=(90,50,30))
    d.polygon(s(225,50,370,230,225,230),fill=(250,245,230),outline=BLK); d.polygon(s(137,90,60,230,137,230),fill=(240,235,215),outline=BLK)
    d.rectangle(s(222,30,270,55),fill=(40,60,170)); d.rectangle(s(238,30,254,55),fill=WHITE)
def _book(d,s,S,col=(150,40,50)):  # 300x220
    d.rounded_rectangle(s(10,30,290,210),radius=10*S,fill=col,outline=BLK,width=4*S)
    d.rectangle(s(30,40,280,195),fill=(245,235,210)); d.line(s(150,40,150,195),fill=(150,140,120),width=3*S)
    for y in range(60,190,22): d.line(s(45,y,135,y),fill=(170,160,140),width=3*S); d.line(s(165,y,265,y),fill=(170,160,140),width=3*S)
def _sun(d,s,S):
    for k in range(12):
        a=math.radians(k*30); d.line(s(150+100*math.cos(a),150+100*math.sin(a),150+145*math.cos(a),150+145*math.sin(a)),fill=GOLD,width=12*S)
    d.ellipse(s(65,65,235,235),fill=(255,215,60),outline=(240,150,30),width=6*S)
def _cloud(d,s,S):
    for x,y,r in ((70,70,50),(130,50,60),(190,75,45),(110,90,50)): d.ellipse(s(x-r,y-r,x+r,y+r),fill=(255,255,255,235))
def _bulb(d,s,S):
    d.ellipse(s(30,10,210,190),fill=(255,230,90),outline=BLK,width=5*S); d.rectangle(s(85,180,155,240),fill=(160,160,170),outline=BLK,width=4*S)
    for y in (195,212,228): d.line(s(85,y,155,y),fill=BLK,width=2*S)
def _clock(d,s,S):
    d.ellipse(s(10,10,290,290),fill=WHITE,outline=BLK,width=8*S)
    for k in range(12):
        a=math.radians(k*30); d.line(s(150+110*math.cos(a),150+110*math.sin(a),150+125*math.cos(a),150+125*math.sin(a)),fill=BLK,width=5*S)
def _trophy(d,s,S):
    d.chord(s(60,20,340,300),0,180,fill=GOLD,outline=BLK,width=5*S); d.rectangle(s(60,20,340,160),fill=GOLD,outline=BLK,width=5*S)
    d.arc(s(10,40,110,180),90,270,fill=GOLD,width=18*S); d.arc(s(290,40,390,180),270,90,fill=GOLD,width=18*S)
    d.rectangle(s(180,290,220,350),fill=(220,170,30)); d.rounded_rectangle(s(110,350,290,400),radius=10*S,fill=(120,70,30),outline=BLK,width=4*S)
def _host(d,s,S):  # บ่าวอ้น host 300x470: round face, cap, shirt
    d.rounded_rectangle(s(55,250,245,460),radius=50*S,fill=(240,120,40),outline=BLK,width=5*S)
    d.text(s(108,300),"อ้น",font=font(48*S),fill=WHITE)
    d.ellipse(s(40,30,260,250),fill=SKIN,outline=BLK,width=5*S)
    d.chord(s(36,10,264,170),180,360,fill=(30,110,200),outline=BLK,width=5*S); d.rectangle(s(150,80,290,105),fill=(30,110,200),outline=BLK,width=4*S)
    for x in (110,190): d.ellipse(s(x-16,135,x+16,170),fill=BLK); d.ellipse(s(x-6,140,x+4,152),fill=WHITE)
    d.arc(s(100,165,200,225),20,160,fill=BLK,width=6*S)
    d.ellipse(s(60,175,95,200),fill=(250,150,150)); d.ellipse(s(205,175,240,200),fill=(250,150,150))

# ---------- new sprites (accidental inventions)
CAN_COLS=[(230,60,60),(60,120,230),(250,200,40),(60,170,80),(230,100,200)]
def _can(d,s,S,col=(230,60,60)):  # 230x270 play-dough tub
    d.rounded_rectangle(s(25,70,205,255),radius=24*S,fill=col,outline=BLK,width=5*S)
    d.rounded_rectangle(s(12,35,218,85),radius=18*S,fill=WHITE,outline=BLK,width=5*S)
    d.rectangle(s(45,130,185,190),fill=WHITE); d.text(s(62,138),"โดว์",font=font(44*S),fill=col)
def _tube(d,s,S):  # 160x380 glue tube
    d.rectangle(s(58,6,102,70),fill=(250,250,250),outline=BLK,width=4*S)
    d.polygon(s(58,70,102,70,126,125,34,125),fill=(240,240,240),outline=BLK)
    d.rectangle(s(34,125,126,352),fill=(235,60,60),outline=BLK,width=5*S)
    d.rectangle(s(34,205,126,275),fill=WHITE); d.text(s(44,212),"กาว",font=font(50*S),fill=(235,60,60))
    d.rectangle(s(34,352,126,372),fill=(170,170,180),outline=BLK,width=4*S)
def _drop(d,s,S,col=(150,215,255)):  # 100x145
    d.polygon(s(50,4,94,92,6,92),fill=col,outline=BLK); d.ellipse(s(6,50,94,140),fill=col,outline=BLK,width=4*S)
    d.polygon(s(50,12,86,88,14,88),fill=col); d.ellipse(s(14,52,86,134),fill=col); d.ellipse(s(26,84,42,112),fill=WHITE)
def _note(d,s,S,col=(255,226,60)):  # 260x260 sticky note
    d.rectangle(s(14,14,254,254),fill=(0,0,0,70)); d.rectangle(s(6,6,246,246),fill=col,outline=BLK,width=4*S)
    for y in (70,110,150): d.line(s(34,y,200,y),fill=(160,120,20),width=5*S)
    d.polygon(s(246,170,170,246,246,246),fill=(215,180,30))
def _pan(d,s,S):  # 520x240
    d.rounded_rectangle(s(370,100,512,134),radius=14*S,fill=(130,80,40),outline=BLK,width=4*S)
    d.ellipse(s(8,40,400,215),fill=(50,50,60),outline=BLK,width=5*S); d.ellipse(s(34,56,374,184),fill=(95,95,108),outline=BLK,width=4*S)
def _egg(d,s,S):  # 150x120 fried egg
    d.ellipse(s(4,10,146,112),fill=WHITE,outline=(200,200,200),width=3*S); d.ellipse(s(48,34,100,86),fill=(255,190,20),outline=(220,140,0),width=3*S); d.ellipse(s(58,42,70,54),fill=(255,240,160))
def _tank(d,s,S):  # 220x420 gas cylinder
    d.rectangle(s(88,40,132,100),fill=(150,150,160),outline=BLK,width=4*S); d.rectangle(s(64,18,156,46),fill=(230,60,60),outline=BLK,width=4*S)
    d.rounded_rectangle(s(26,92,194,410),radius=72*S,fill=(90,130,200),outline=BLK,width=5*S)
    d.rectangle(s(26,210,194,270),fill=(250,230,80)); d.text(s(56,214),"ก๊าซ",font=font(46*S),fill=BLK)
def _powder(d,s,S):  # 300x150
    d.polygon(s(10,140,70,80,120,40,150,20,185,45,230,85,290,140),fill=(250,250,255),outline=(170,170,190))
    for x,y in [(100,90),(160,70),(210,105),(140,115)]: d.ellipse(s(x-9,y-9,x+9,y+9),fill=(225,225,240))
def _lens(d,s,S):  # 240x240
    d.ellipse(s(6,6,234,234),fill=(205,235,255,210),outline=BLK,width=7*S)
    d.line(s(120,16,120,224),fill=BLK,width=3*S); d.line(s(16,120,224,120),fill=BLK,width=3*S); d.ellipse(s(80,80,160,160),outline=BLK,width=3*S)
    d.arc(s(30,30,120,120),200,260,fill=WHITE,width=8*S)
def _coil(d,s,S):  # 340x140 spring
    for k in range(10):
        x=20+k*30; d.ellipse(s(x,14,x+36,126),outline=BLK,width=11*S); d.ellipse(s(x,14,x+36,126),outline=(205,210,225),width=6*S)
def _bin(d,s,S):  # 220x260 trash bin
    d.polygon(s(30,70,190,70,172,250,48,250),fill=(120,130,150),outline=BLK); d.rectangle(s(14,44,206,74),fill=(150,160,180),outline=BLK,width=4*S)
    for x in (80,110,140): d.line(s(x,90,x+4,230),fill=(80,90,110),width=5*S)
def _wallhand(d,s,S):  # skin hand 150x180
    d.ellipse(s(20,50,130,170),fill=SKIN,outline=BLK,width=5*S)
    for k,x in enumerate((26,52,80,106)): d.rounded_rectangle(s(x,6+abs(k-1.5)*14,x+26,100),radius=12*S,fill=SKIN,outline=BLK,width=4*S)
def _blob(d,s,S,col=(250,130,170)):  # 200x150
    d.ellipse(s(10,30,120,140),fill=col,outline=BLK,width=5*S); d.ellipse(s(70,10,190,120),fill=col,outline=BLK,width=5*S); d.ellipse(s(20,36,180,130),fill=col)
    d.arc(s(30,44,90,100),200,260,fill=WHITE,width=7*S)
SP={}
for k,f,sz in [("person_",_person,(150,335)),("ship",_ship,(440,340)),("book",_book,(300,220)),("sun",_sun,(300,300)),("cloud",_cloud,(260,150)),("bulb",_bulb,(240,250)),("clock",_clock,(300,300)),("trophy",_trophy,(400,410)),("host",_host,(300,470)),
    ("tube",_tube,(160,380)),("drop",_drop,(100,145)),("note",_note,(260,260)),("pan",_pan,(520,240)),("egg",_egg,(150,120)),("tank",_tank,(220,420)),("powder",_powder,(300,150)),("lens",_lens,(240,240)),("coil",_coil,(340,140)),("bin",_bin,(220,260)),("hand",_wallhand,(150,180))]:
    if k!="person_": SP[k]=spr(*sz,f)
SP["person"]=[spr(150,335,lambda d,s,S,c=c:_person(d,s,S,c)) for c in [(60,90,180),(220,60,60),(60,150,80),(230,160,40),(150,70,170)]]
SP["can"]=[spr(230,270,lambda d,s,S,c=c:_can(d,s,S,c)) for c in CAN_COLS]
SP["blob"]=[spr(200,150,lambda d,s,S,c=c:_blob(d,s,S,c)) for c in CAN_COLS]
SP["note_c"]=[spr(260,260,lambda d,s,S,c=c:_note(d,s,S,c)) for c in [(255,226,60),(255,140,190),(120,220,250),(150,240,120),(255,170,70)]]
def scl(n,f=0.6):
    im=SP[n] if not isinstance(SP[n],list) else SP[n][0]; return im.resize((max(1,int(im.width*f)),max(1,int(im.height*f))),Image.LANCZOS)
def sclim(im,f): return im.resize((max(1,int(im.width*f)),max(1,int(im.height*f))),Image.LANCZOS)
def rot(im,a): return im.rotate(a,resample=Image.BICUBIC,expand=True)
def put(fr,im,cx,cy,bob=0.0,t=0):
    y=cy+bob*math.sin(t*2.2); fr.alpha_composite(im,(int(cx-im.width/2),int(y-im.height/2)))
def pop(t,start=0.0,dur=0.35):
    u=(t-start)/dur
    if u<=0: return 0
    if u>=1: return 1
    return u+0.3*math.sin(u*math.pi)
def label(fr,cx,cy,txt,size=44,bg=INK,fg=WHITE):
    d=ImageDraw.Draw(fr); f=font(size); w=tw(d,txt,f)
    d.rounded_rectangle((cx-w/2-22,cy-size*0.55-10,cx+w/2+22,cy+size*0.75+6),radius=12,fill=bg,outline=WHITE,width=3)
    d.text((cx-w/2,cy-size*0.62),txt,font=f,fill=fg)
def bubble(fr,cx,cy,r,txt,size,col,scale=1):
    if scale<=0: return
    rr=int(r*scale); d=ImageDraw.Draw(fr)
    d.ellipse((cx-rr,cy-rr,cx+rr,cy+rr),fill=col,outline=WHITE,width=6)
    f=font(max(10,size*scale)); w=tw(d,txt,f)
    d.text((cx-w/2,cy-size*scale*0.72),txt,font=f,fill=WHITE,stroke_width=4,stroke_fill=BLK)
def clouds(fr,t,n=4,y0=250):
    for k in range(n):
        x=((k*520+t*25)%(W+400))-200; put(fr,SP["cloud"],x,y0+k%2*120)
def bignum(d,cx,cy,s,size,col,t=0):
    f=font(size); w=tw(d,s,f)
    d.text((cx-w/2+10,cy-size*0.62+10),s,font=f,fill=(0,0,0))
    d.text((cx-w/2,cy-size*0.62),s,font=f,fill=col,stroke_width=8,stroke_fill=WHITE)
def arrow(d,x1,y1,x2,y2,col=GOLD,w=12):
    d.line((x1,y1,x2,y2),fill=col,width=w); a=math.atan2(y2-y1,x2-x1)
    p=[(x2+28*math.cos(a),y2+28*math.sin(a)),(x2+22*math.cos(a+2.3),y2+22*math.sin(a+2.3)),(x2+22*math.cos(a-2.3),y2+22*math.sin(a-2.3))]
    d.polygon(p,fill=col)
def card(d,x0,y0,x1,y1,col=WHITE,ol=INK):
    d.rounded_rectangle((x0+10,y0+10,x1+10,y1+10),radius=26,fill=(0,0,0,90)); d.rounded_rectangle((x0,y0,x1,y1),radius=26,fill=col,outline=ol,width=6)
def people_row(fr,n,x0,x1,y,scale,t):
    for k in range(n):
        x=x0+(x1-x0)*k/max(1,n-1); im=SP["person"][k%5].resize((int(150*scale),int(335*scale)))
        put(fr,im,x,y,3*abs(math.sin(t*4+k)),0)
def sparkle(d,x,y,r,col=GOLD):
    d.polygon([(x,y-r),(x+r*0.28,y-r*0.28),(x+r,y),(x+r*0.28,y+r*0.28),(x,y+r),(x-r*0.28,y+r*0.28),(x-r,y),(x-r*0.28,y-r*0.28)],fill=col,outline=BLK)
def sparkles(d,gt,cx=960,cy=560,rx=600,ry=260,n=6):
    for k in range(n):
        a=k*2.4+gt*0.6; r=22+10*math.sin(gt*3+k); sparkle(d,cx+rx*math.cos(a),cy+ry*math.sin(a*1.3),r,(GOLD,WHITE,CYAN)[k%3])
def ring_coil(d,x0,y0,x1,y1,n,r,arc=0.0,w=0.34):
    for k in range(n):
        u=k/max(1,n-1); x=x0+(x1-x0)*u; y=y0+(y1-y0)*u-arc*math.sin(math.pi*u)
        d.ellipse((x-r*w,y-r,x+r*w,y+r),outline=BLK,width=12); d.ellipse((x-r*w,y-r,x+r*w,y+r),outline=(205,210,228),width=6)
def stairs(d,x0,y0,n,sw,sh,col=(150,110,70)):
    for i in range(n):
        d.rectangle((x0+i*sw,y0+i*sh,x0+(i+1)*sw,1000),fill=col,outline=BLK,width=5)

def icon(fr,d,ch,cx,cy,k,gt):
    if ch==1: ring_coil(d,cx-170*k,cy,cx+170*k,cy,10,70*k)
    elif ch==2: put(fr,sclim(SP["can"][0],1.1*k),cx,cy,6,gt)
    elif ch==3: put(fr,rot(sclim(SP["tube"],0.9*k),20),cx,cy,6,gt)
    elif ch==4: put(fr,sclim(SP["pan"],0.8*k),cx,cy,6,gt)
    elif ch==5: put(fr,rot(sclim(SP["note"],1.0*k),-8),cx,cy,6,gt)

def visual(fr,d,key,lt,gt,ch):
    cx=960; acc=ACC[ch]
    if key=="sky":
        clouds(fr,gt)
    elif key=="rankcard":
        n=RANK[ch]; p=pop(lt,0.05,0.45)
        r=int(200*min(1.1,max(0.01,p))); d.ellipse((560-r,560-r,560+r,560+r),fill=INK,outline=WHITE,width=10)
        bignum(d,560,575,str(n),int(280*min(1.1,max(0.01,p))),acc)
        if pop(lt,0.3): icon(fr,d,ch,1300,540,1.2*pop(lt,0.3),gt)
        text_c(d,1180,790,TIMING[ch]["name"].split(" ",2)[-1],84,fill=GOLD,stroke=8,maxw=1100)
    elif key.startswith("big:"):
        s=key[4:]; p=pop(lt,0.0,0.4)
        bignum(d,cx,540,s,int(300*max(0.05,p)),acc)
        sparkles(d,gt)
    elif key=="host_hi" or key=="host_go":
        put(fr,SP["host"],520,610,10,gt); bubble(fr,1250,520,230,"สวัสดี!" if key=="host_hi" else "ไปเลย!",100,MAG,pop(lt,0.3))
        sparkles(d,gt,1250,520,380,240,5)
    elif key=="objects5":
        names=["coil","can","tube","pan","note"]
        for k,nm in enumerate(names):
            p=pop(lt,0.2+k*0.35)
            if not p: continue
            x=300+k*330; card(d,x-150,330,x+150,760,col=(255,255,255,235))
            icon(fr,d,k+1,x,545,0.5*p,gt)
    elif key=="oops":
        p=pop(lt,0.1,0.4); n=14; pts=[]
        for k in range(n*2):
            a=k*math.pi/n; rr=(330 if k%2==0 else 210)*max(0.05,p)+8*math.sin(gt*20+k); pts.append((cx+rr*math.cos(a),540+rr*0.8*math.sin(a)))
        d.polygon(pts,fill=GOLD,outline=BLK); text_c(d,cx,470,"อุ๊ปส์!",150,fill=RED,stroke=8,sc=WHITE)
    elif key=="swap":
        card(d,200,330,800,780); card(d,1120,330,1720,780,col=(255,250,200))
        put(fr,SP["bulb"],500,520,8,gt); text_c(d,500,655,"ที่ตั้งใจทำ",64,fill=INK,stroke=0)
        arrow(d,860,555,1060,555,GOLD,18)
        if pop(lt,0.6):
            put(fr,rot(sclim(SP["note"],0.9),8),1420,520,8,gt); text_c(d,1420,655,"ที่ได้จริง!",64,fill=RED,stroke=0)
    elif key=="flopwin":
        card(d,160,340,660,780); text_c(d,410,440,"ล้มเหลว",96,fill=RED,stroke=0); text_c(d,410,590,"X",200,fill=RED,stroke=0)
        arrow(d,700,560,900,560,GOLD,18)
        if pop(lt,0.5):
            card(d,940,340,1760,780,col=(220,255,220)); people_row(fr,5,1060,1650,630,0.9,gt); text_c(d,1350,380,"คนทั้งโลกใช้",64,fill=INK,stroke=0)
    elif key=="countdown":
        for k,n in enumerate([5,4,3,2,1]):
            p=pop(lt,0.1+k*0.7,0.4)
            if p: bubble(fr,300+k*330,560,120,str(n),150,(MAG,LIME,GOLD,CYAN,RED)[k],p)
    elif key=="trophy_q":
        put(fr,SP["trophy"],700,570,10,gt); bubble(fr,1250,500,190,"?",260,MAG,pop(lt,0.3)); text_c(d,1250,760,"อันดับ 1",80,fill=GOLD)
    elif key=="year":
        pass
    elif key=="engineer":
        put(fr,SP["person"][0].resize((225,502)),620,600,6,gt); ring_coil(d,780,620,1100,620,9,60,0)
        label(fr,1250,380,"วิศวกรทหารเรือ",60)
    elif key=="ship":
        put(fr,SP["ship"],cx,560,14,gt); d.rectangle((0,780,W,1080),fill=(30,110,200,200))
        for k in range(6): d.arc((k*340-120+30*math.sin(gt*2+k),770,k*340+120,830),0,180,fill=WHITE,width=6)
        label(fr,cx,300,"เรือรบ",60)
    elif key=="shelf_fall":
        d.rectangle((560,430,1360,470),fill=(150,100,50),outline=BLK,width=6); d.rectangle((0,860,W,1080),fill=(190,150,100))
        u=min(1,max(0,(lt-0.6)/0.9)); y=380+420*u*u; a=-35*u
        im=rot(sclim(SP["coil"],0.8),a); put(fr,im,960+120*u,y if u>0 else 380)
        if u>=1:
            for k in range(6): d.ellipse((1080+k*28-10,845-(lt*30)%25,1080+k*28+10,865),fill=WHITE)
    elif key=="slinky_walk":
        stairs(d,260,430,6,230,95); ph=(lt*0.9)%1; k=int(lt*0.9)%4
        p0=(260+k*230+115,430+k*95-70); p1=(p0[0]+230,p0[1]+95)
        front=min(1,ph*2); back=max(0,ph*2-1)
        ax=(p0[0]+(p1[0]-p0[0])*back,p0[1]+(p1[1]-p0[1])*back); bx=(p0[0]+(p1[0]-p0[0])*front,p0[1]+(p1[1]-p0[1])*front)
        ring_coil(d,ax[0]-110,ax[1],bx[0]+110,bx[1],14,62,arc=150*math.sin(math.pi*ph))
    elif key=="idea":
        for k in range(10):
            a=k*0.63+gt; d.line((cx+190*math.cos(a),530+190*math.sin(a),cx+300*math.cos(a),530+300*math.sin(a)),fill=GOLD,width=14)
        put(fr,sclim(SP["bulb"],1.6),cx,540,10,gt)
    elif key=="store":
        d.rectangle((400,360,1520,850),fill=(255,240,210),outline=BLK,width=8); d.polygon([(380,360),(1540,360),(1480,260),(440,260)],fill=RED,outline=BLK)
        d.rounded_rectangle((640,280,1280,350),radius=14,fill=WHITE); text_c(d,cx,285,"ห้างสรรพสินค้า",52,fill=INK,stroke=0)
        d.rectangle((860,560,1060,850),fill=(120,190,230),outline=BLK,width=6); people_row(fr,4,520,1400,740,0.6,gt)
        label(fr,cx,930-80,"ขายดีมาก!",60,bg=MAG)
    elif key=="years":
        d.line((300,600,1620,600),fill=WHITE,width=14); arrow(d,1500,600,1640,600,WHITE,14)
        for x,t in [(340,"1943"),(1560,"ทุกวันนี้")]:
            d.ellipse((x-26,574,x+26,626),fill=GOLD,outline=BLK,width=5); text_c(d,x,650,t,70,fill=WHITE)
        u=min(1,lt/2.5); ring_coil(d,300+u*1260-120,470,300+u*1260+120,470,8,52)
    elif key=="can":
        for k in range(3):
            put(fr,SP["can"][k],560+k*400,560+(k==1)*-40,12,gt+k)
        sparkles(d,gt)
    elif key=="wall_clean":
        d.rectangle((300,300,1620,860),fill=(250,235,200),outline=BLK,width=8)
        for x in range(340,1620,90): d.line((x,300,x,860),fill=(235,215,170),width=10)
        bx=380+min(1,lt/3.5)*1150
        for k,(sx,sy) in enumerate([(500,420),(700,640),(900,470),(1100,720),(1300,450),(1480,680),(800,380),(1200,560)]):
            if sx>bx: d.ellipse((sx-70,sy-45,sx+70,sy+45),fill=(70,60,60,200))
        put(fr,sclim(SP["blob"][0],1.3),bx,560+30*math.sin(gt*5),0)
    elif key=="coal":
        d.rounded_rectangle((640,520,1280,860),radius=30,fill=(60,60,70),outline=BLK,width=8); d.rectangle((760,640,1160,800),fill=(255,130,30))
        for k in range(7): d.ellipse((780+k*52,700-(k%2)*30,860+k*52,780-(k%2)*30),fill=(30,30,34),outline=(255,200,60),width=3)
        for k in range(8):
            yy=480-((gt*90+k*70)%420); d.ellipse((900+30*math.sin(gt+k)-50-k*6,yy-50,900+30*math.sin(gt+k)+50+k*6,yy+50),fill=(90,90,100,150))
    elif key=="sales_down":
        d.line((420,300,420,840),fill=WHITE,width=10); d.line((420,840,1500,840),fill=WHITE,width=10)
        u=min(1,lt/1.8); pts=[(450+1000*v/20*u,360+420*(v/20)**1.2*u+(0 if v==0 else 20*math.sin(v))) for v in range(21)]
        d.line(pts,fill=RED,width=16,joint="curve"); text_c(d,cx+200,330,"ยอดขายลดลง",80,fill=RED,stroke=6)
    elif key=="kids_play":
        for k in range(3):
            x=520+k*440; put(fr,SP["person"][k+1].resize((225,502)),x,600,10,gt+k)
            bl=SP["blob"][k+2]; put(fr,sclim(bl,0.8),x+90,500+30*math.sin(gt*4+k),0)
        sparkles(d,gt,cx,520,700,220,7)
    elif key=="colors":
        for k in range(10):
            p=pop(lt,0.1+k*0.25)
            if p: put(fr,sclim(SP["blob"][k%5],0.9*p),360+(k%5)*300,430+(k//5)*260,6,gt+k)
    elif key=="tube":
        put(fr,rot(SP["tube"].resize((240,570)),-18),700,570,8,gt);
        if pop(lt,0.5):
            y=800-60*abs(math.sin(gt*3)); put(fr,sclim(SP["drop"],1.5),1040,y);
        label(fr,1300,430,"ซุปเปอร์กลู",76,bg=MAG)
    elif key=="lens":
        put(fr,sclim(SP["lens"],1.9),cx-150,560,6,gt); label(fr,1400,430,"พลาสติกใส",72,bg=INK)
    elif key=="sticky_hand":
        d.rounded_rectangle((900,360,1500,820),radius=30,fill=(220,230,250),outline=BLK,width=8)
        sh=18*math.sin(gt*14); put(fr,rot(sclim(SP["hand"],2.2),-30),840+sh,600,0)
        for k in range(5): d.line((960,480+k*70,1000+sh*2,500+k*68),fill=(150,215,255),width=8)
        bubble(fr,1250,320,100,"ติด!",90,RED,pop(lt,0.3))
    elif key=="trash":
        put(fr,SP["bin"],1300,700,0); u=min(1,lt/1.2); x=500+800*u; y=520-300*math.sin(math.pi*u)+300*u
        put(fr,rot(SP["tube"].resize((140,330)),-60*u),x,y); label(fr,cx,330,"ใช้ไม่ได้! โยนทิ้ง",72,bg=RED)
    elif key=="drop_stick":
        d.rectangle((560,520,940,640),fill=(180,130,70),outline=BLK,width=6); d.rectangle((980,520,1360,640),fill=(180,130,70),outline=BLK,width=6)
        u=min(1,lt/1.5)
        if u<1: put(fr,SP["drop"],cx,380+u*120)
        else:
            d.rectangle((560,520,1360,640),fill=(180,130,70),outline=BLK,width=6); bubble(fr,cx,780,110,"ติด!",100,LIME,pop(lt,1.5))
    elif key=="home":
        d.polygon([(420,500),(cx,260),(1500,500)],fill=RED,outline=BLK); d.rectangle((520,500,1400,860),fill=(255,240,210),outline=BLK,width=8)
        d.rectangle((600,580,860,780),fill=(150,210,240),outline=BLK,width=6); put(fr,rot(SP["tube"].resize((100,240)),15),1120,690,6,gt)
    elif key=="gas_tank":
        put(fr,sclim(SP["tank"],1.3),700,590,8,gt)
        for k in range(3): bubble(fr,1100+k*220,420+(k%2)*160,70,"?",90,MAG,pop(lt,0.3+k*0.4))
    elif key=="cut_tank":
        put(fr,sclim(SP["tank"],1.3),640,590)
        d.line((520,590,780,590),fill=RED,width=10);
        if pop(lt,0.4): put(fr,sclim(SP["powder"],1.4),1200,720); sparkles(d,gt,1200,600,300,100,5)
    elif key=="powder":
        put(fr,sclim(SP["powder"],2.1),cx,640,0); sparkles(d,gt,cx,520,500,160,8); label(fr,cx,330,"ผงสีขาว ลื่นมาก",80,bg=MAG)
    elif key in ("pan_egg","slide"):
        put(fr,rot(sclim(SP["pan"],1.7),-6),cx-80,640)
        u=(lt*0.6)%1; put(fr,rot(sclim(SP["egg"],1.1),-6),cx-380+u*520,610-u*30)
        for k in range(3): d.line((cx-440+u*520-k*30,640+k*26,cx-380+u*520-k*30,640+k*26),fill=WHITE,width=8)
        if key=="slide":
            for k in range(7): d.polygon([(cx-420+k*110,860),(cx-390+k*110,780-20*math.sin(gt*8+k)),(cx-360+k*110,860)],fill=(255,150,30))
    elif key=="weak_glue":
        put(fr,rot(SP["tube"].resize((200,475)),-20),620,580,8,gt)
        ang=-25*min(1,lt/1.2); card(d,1000,360,1500,760); d.polygon([(1100,480),(1400,480),(1400,640),(1100,640)],fill=(255,226,60),outline=BLK)
        d.polygon([(1400,480),(1400+60*math.sin(gt*2)+60,540),(1400,640)],fill=(255,226,60),outline=BLK); label(fr,1250,830,"ติดเบาๆ ลอกง่าย",60)
    elif key=="question":
        bubble(fr,cx,540,230,"?",320,MAG,pop(lt,0.2)); sparkles(d,gt)
    elif key=="talk":
        put(fr,SP["person"][0].resize((225,502)),480,620,6,gt); put(fr,SP["person"][2].resize((225,502)),1440,620,6,gt+1)
        bubble(fr,640,360,120,"...",110,MAG,pop(lt,0.3)); bubble(fr,1280,360,120,"?",140,CYAN,pop(lt,1.0))
    elif key=="bookmark_fall":
        put(fr,sclim(SP["book"],2.4),cx,640,0)
        for k in range(3):
            u=((lt*0.6+k*0.33)%1); put(fr,rot(sclim(SP["note"],0.35),90*u+k*30),700+k*260+60*math.sin(u*6),360+u*400)
        label(fr,cx,300,"ที่คั่นหลุดร่วง",72,bg=RED)
    elif key=="note_stick":
        d.rounded_rectangle((420,330,1500,860),radius=24,fill=(190,150,100),outline=BLK,width=8)
        u=min(1,lt/1.0); x=cx+(1-u)*520; y=560-(1-u)*220; put(fr,rot(SP["note"],8*(1-u)),x,y)
        if u>=1: bubble(fr,1340,420,90,"แปะ!",70,LIME,pop(lt,1.0))
    elif key=="notes_desk":
        d.rectangle((0,820,W,1080),fill=(150,100,50))
        for k in range(14):
            p=pop(lt,0.1+k*0.22)
            if p: put(fr,rot(sclim(SP["note_c"][k%5],0.9*p),-12+k*5%25),260+(k%7)*230,420+(k//7)*250,4,gt+k)
    elif key=="trophy":
        put(fr,SP["trophy"],cx,560,10,gt); sparkles(d,gt)
    elif key.startswith("recap"):
        on=99 if key=="recap0" else 5-int(key[-1])
        items=["5  สลิงกี้","4  แป้งโดว์","3  กาวตราช้าง","2  เทฟลอน","1  โพสต์อิท"]
        for k,s in enumerate(items):
            p=pop(lt,0.1+k*0.15);
            if not p: continue
            y=320+k*118; hot=(k==on)
            d.rounded_rectangle((520,y-48,1400,y+48),radius=24,fill=(GOLD if hot else (255,255,255,235)),outline=INK,width=6); text_c(d,cx,y-40,s,64,fill=INK,stroke=0)
    elif key=="subscribe":
        p=pop(lt,0.1); d.rounded_rectangle((560,380,1360,730),radius=60,fill=RED,outline=WHITE,width=10)
        text_c(d,cx,440,"กดติดตาม",150*max(0.3,p),fill=WHITE,stroke=8); text_c(d,cx,608,"บ่าวอ้น อินดี้",84,fill=GOLD,stroke=6)
        put(fr,sclim(SP["host"],0.7),300,700,10,gt); sparkles(d,gt)
    else:
        raise ValueError(key)

def bgdeco(fr,d,i,gt):
    # diagonal light rays — countdown-show stage look
    for k in range(8):
        a=math.radians(-60+k*17+3*math.sin(gt*0.3))
        b=math.radians(90)+a
        d.polygon([(960,1150),(960+1900*math.cos(b-0.05),1150-1900*math.sin(b-0.05)),(960+1900*math.cos(b+0.05),1150-1900*math.sin(b+0.05))],fill=(255,255,255,22))

def header(d,chap):
    f=font(40); s=TOPIC
    r=RANK[chap]; t2=(f"อันดับ {r}" if r else ("สรุป" if chap==6 else ""))
    w=tw(d,s,f)
    d.rounded_rectangle((36,28,36+w+60,100),radius=14,fill=WHITE,outline=INK,width=4)
    d.text((66,38),s,font=f,fill=INK)
    if t2:
        x=36+w+80; w3=tw(d,t2,f)
        d.rounded_rectangle((x,28,x+w3+60,100),radius=14,fill=ACC[chap] if chap else MAG,outline=INK,width=4); d.text((x+30,38),t2,font=f,fill=INK)
    f2=font(38); tag="บ่าวอ้น อินดี้"; w2=tw(d,tag,f2)
    d.rounded_rectangle((W-w2-90,28,W-36,100),radius=14,fill=MAG,outline=WHITE,width=4)
    d.text((W-w2-63,40),tag,font=f2,fill=WHITE)
    # countdown ladder (top-right under tag)
    for k,n in enumerate([5,4,3,2,1]):
        x=W-330+k*60; y=150; on=(r==n)
        d.ellipse((x-24,y-24,x+24,y+24),fill=(GOLD if on else (255,255,255,90)),outline=INK if on else (255,255,255,140),width=3)
        ff=font(30); ww=tw(d,str(n),ff); d.text((x-ww/2,y-22),str(n),font=ff,fill=INK)

def caption(d,txt,lt,chap):
    s=min(1,lt/0.25)
    size=62; f=font(size)
    while tw(d,txt,f)>1150: size-=2; f=font(size)
    w=tw(d,txt,f); x=(W-w)/2 - (1-s)*80; y=125
    d.rounded_rectangle((x-30,y-4,x+w+30,y+size+30),radius=12,fill=INK)
    d.rectangle((x-30,y-4,x-14,y+size+30),fill=ACC[chap])
    d.text((x,y+2),txt,font=f,fill=WHITE)

def subtitle(d,s):
    if not s: return
    size=50; f=font(size)
    while tw(d,s,f)>1700: size-=2; f=font(size)
    w=tw(d,s,f)
    d.rounded_rectangle(((W-w)/2-34,928,(W+w)/2+34,928+size+46),radius=22,fill=(0,0,0,190))
    d.text(((W-w)/2,940),s,font=f,fill=WHITE,stroke_width=3,stroke_fill=BLK)

def find_block(gt):
    for b in blocks:
        if b[1]<=gt<b[1]+b[2]: return b
    return blocks[-1]

def title_card(fr,d,i,lt,gt):
    n=RANK[i]
    clouds(fr,gt,4,300)
    p=pop(lt,0.15,0.5)
    r=int(230*min(1.1,max(0.01,p)))
    d.ellipse((960-r,560-r,960+r,560+r),fill=INK,outline=WHITE,width=10)
    d.arc((960-r-26,560-r-26,960+r+26,560+r+26),-90,-90+360*min(1,lt/3.5),fill=ACC[i],width=24)
    if n:
        bignum(d,960,570,str(n),int(300*min(1.1,max(0.01,p))),ACC[i])
        if p: text_c(d,960,215-int(20*(1-min(p,1))),"อันดับ",70,fill=WHITE)
        name=TIMING[i]["name"].split(" ",2)[-1]
    else:
        bignum(d,960,600,"TOP 5",int(130*min(1.1,max(0.01,p))),ACC[i]); name="สรุป 5 สิ่งประดิษฐ์บังเอิญ"
    if lt>0.6: text_c(d,960,880,name,90,fill=GOLD,stroke=8)
    for k in range(2): icon(fr,d,1+(k*3+i)%5,300+k*1320,420,0.7,gt)

def render(gt):
    kind,bs,bd,i=find_block(gt)
    lt_block=gt-bs
    fr=BGIM[i].copy(); ov=Image.new("RGBA",(W,H)); od=ImageDraw.Draw(ov)
    bgdeco(ov,od,i,gt); fr.alpha_composite(ov)
    d=ImageDraw.Draw(fr)
    if kind in("title","pad"):
        if kind=="pad":
            visual(fr,d,"sky",lt_block,gt,0); header(d,0)
        else:
            ov2=Image.new("RGBA",(W,H)); d2=ImageDraw.Draw(ov2); title_card(ov2,d2,i,lt_block,gt); fr.alpha_composite(ov2)
            header(ImageDraw.Draw(fr),i)
        return fr.convert("RGB")
    if kind=="end":
        ov2=Image.new("RGBA",(W,H)); d2=ImageDraw.Draw(ov2); visual(ov2,d2,"subscribe",lt_block+3,gt,6); fr.alpha_composite(ov2); header(ImageDraw.Draw(fr),6)
        return fr.convert("RGB")
    segs=TIMING[i]["segs"]; at=lt_block
    k=0
    for j,(a,b,_) in enumerate(segs):
        if at>=a-0.25: k=j
    a=segs[k][0]-0.25 if k>0 else 0
    lt=at-a
    key,cap=PLAN[i][k]
    ov2=Image.new("RGBA",(W,H)); d2=ImageDraw.Draw(ov2)
    visual(ov2,d2,key,lt,gt,i)
    fr.alpha_composite(ov2)
    d=ImageDraw.Draw(fr)
    caption(d,cap,lt,i); header(d,i)
    sub=None
    for (sa,sb,s) in segs:
        if sa-0.15<=at<sb+0.1: sub=s
    if sub is None:
        prev=[s for (sa,sb,s) in segs if sb<=at]
        sub=prev[-1] if prev and at<segs[-1][1]+0.3 else None
    subtitle(d,sub)
    return fr.convert("RGB")

def build_audio():
    subprocess.run(["ffmpeg","-y","-loglevel","error","-f","lavfi","-i","sine=frequency=660:duration=0.5","-f","lavfi","-i","sine=frequency=990:duration=0.7",
        "-filter_complex","[0]afade=t=out:st=0.05:d=0.45,volume=0.18[a];[1]adelay=220,afade=t=out:st=0.2:d=0.7,volume=0.14[b];[a][b]amix=2:normalize=0","-ar","44100","-ac","1",f"{B}/chime.wav"],check=True)
    ins=[]; fl=[]
    for i in range(len(TIMING)): ins+=["-i",f"{B}/audio/st{i}.wav"]
    ins+=["-i",f"{B}/chime.wav"]
    n=len(TIMING)
    for i in range(n):
        ms=int(audio_offsets[i]*1000)
        fl.append(f"[{i}]aresample=44100,aformat=channel_layouts=mono,adelay={ms}[v{i}]")
    titles=[b for b in blocks if b[0]=="title"]
    fl.append(f"[{n}]asplit={len(titles)}"+"".join(f"[c{k}]" for k in range(len(titles))))
    for k,b in enumerate(titles): fl.append(f"[c{k}]adelay={int((b[1]+GAP)*1000)}[d{k}]")
    fl.append("".join(f"[v{i}]" for i in range(n))+"".join(f"[d{k}]" for k in range(len(titles)))+f"amix={n+len(titles)}:normalize=0,apad,atrim=0:{TOTAL:.3f},loudnorm=I=-16:TP=-1.5:LRA=11[out]")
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
    im=grad((250,190,40),(255,120,60)); ovl=Image.new("RGBA",(W,H)); d=ImageDraw.Draw(ovl)
    for k in range(9):
        a=math.radians(-60+k*15); d.polygon([(420,1150),(420+1800*math.cos(a-0.05),1150-1800*abs(math.sin(a-0.05))),(420+1800*math.cos(a+0.05),1150-1800*abs(math.sin(a+0.05)))],fill=(255,255,255,40))
    im.alpha_composite(ovl)
    put(im,rot(sclim(SP["note"],1.3),12),1560,300); put(im,rot(sclim(SP["tube"],0.9),-14),1240,260)
    d=ImageDraw.Draw(im)
    d.ellipse((60,250,700,890),fill=INK,outline=GOLD,width=18)
    bignum(d,380,600,"5",470,GOLD)
    d.rounded_rectangle((760,500,1880,700),radius=26,fill=WHITE,outline=INK,width=8)
    text_c(d,1320,520,"สิ่งประดิษฐ์ บังเอิญ",120,fill=INK,stroke=0,maxw=1060)
    d.rounded_rectangle((820,740,1820,900),radius=26,fill=MAG,outline=WHITE,width=8)
    text_c(d,1320,760,"เกิดจากความผิดพลาด!",92,fill=WHITE,stroke=6,maxw=940)
    f2=font(54); tag="บ่าวอ้น อินดี้"; w2=tw(d,tag,f2)
    d.rounded_rectangle((60,60,60+w2+70,150),radius=20,fill=MAG,outline=WHITE,width=5); d.text((95,72),tag,font=f2,fill=WHITE)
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
                render(off+(a+b)/2).resize((960,540)).save(f"{B}/keys/{i}_{k:02d}.jpg",quality=70)
    elif mode=="audio": build_audio()
    elif mode=="thumb": thumb(sys.argv[2])
    elif mode=="part":
        idx=int(sys.argv[2]); n=int(sys.argv[3]); N=int(round(TOTAL*FPS))
        chunk=math.ceil(N/n); render_range(idx,idx*chunk,min(N,(idx+1)*chunk))
