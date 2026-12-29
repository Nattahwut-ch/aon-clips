import math, subprocess, sys, os, json, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
# Long landscape video: "สมุดบันทึกตลาดน้ำ" — scrapbook / notebook style (kraft desk, ruled page, polaroids, tape, stamps, sticky notes). 1920x1080.
W,H,FPS=1920,1080,25
FB="/usr/share/fonts/opentype/tlwg/Loma-Bold.otf"; FO="/usr/share/fonts/opentype/tlwg/Loma-BoldOblique.otf"
_fc={}
def font(s,o=False):
    s=int(s); k=(s,o)
    if k not in _fc: _fc[k]=ImageFont.truetype(FO if o else FB,s,layout_engine=ImageFont.Layout.RAQM)
    return _fc[k]
B="/home/claude/build_fm"
WHITE=(255,255,255); BLK=(30,26,30); INK=(45,40,70); BLUEINK=(35,60,140)
KRAFT=(160,118,74); KRAFTD=(110,78,46); PAGE=(251,246,232); RULE=(190,208,230); MARGIN=(230,130,130)
WATER=(70,160,170); WATERD=(40,115,130); WOOD=(140,85,45); WOODD=(95,55,28); STRAW=(220,180,100); MOHOM=(40,60,120)
STAMP=(200,50,55); TAPE=(245,222,130,175); TAPE2=(170,215,235,175)
YEL=(255,236,130); PINK=(255,185,195); MINT=(175,232,200); SKY=(175,212,250)
SKIN=(240,200,160); ORANGE=(245,130,45); GREEN=(70,160,80); LEAF=(60,140,70)
TOPIC="สมุดบันทึกตลาดน้ำ"

TIMING=json.load(open(f"{B}/timing.json"))
DISP=[("พุทธศักราช สองพันสามร้อยยี่สิบห้า","พ.ศ. 2325"),("คริสต์ศักราช หนึ่งพันแปดร้อยหกสิบเอ็ด","ค.ศ. 1861"),
 ("สิบหก มีนาคม หนึ่งพันแปดร้อยหกสิบสี่","16 มีนาคม 1864"),("หนึ่งพันแปดร้อยหกสิบสอง","1862"),("หนึ่งพันแปดร้อยหกสิบสี่","1864"),
 ("หนึ่งพันแปดร้อยแปดสิบแปด","1888"),("พุทธศักราช สองพันสี่ร้อยเก้า ถึง สองพันสี่ร้อยสิบเอ็ด","พ.ศ. 2409–2411"),
 ("สามสิบสองกิโลเมตร","32 กิโลเมตร"),("สองร้อยสาย","200 สาย"),("พุทธศักราช สองพันห้าร้อยสี่สิบเจ็ด","พ.ศ. 2547"),
 ("สองพันห้าร้อยสี่สิบสอง","2542"),("สองพันห้าร้อยห้าสิบ","2550"),("สองพันห้าร้อยยี่สิบสี่","2524"),("สองพันห้าร้อยสิบสี่","2514"),
 ("พุทธศักราช สองพันห้าร้อยสิบ","พ.ศ. 2510"),("ราวร้อยกิโลเมตร","ราว 100 กิโลเมตร"),("เจ็ดโมงถึงเก้าโมงเช้า","07:00–09:00 น."),
 ("ศตวรรษที่สิบเก้า","ศตวรรษที่ 19"),("ทั้งห้าหน้า","ทั้ง 5 หน้า"),("พฤษภาคม ถึงตุลาคม","พฤษภาคม–ตุลาคม")]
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

def tw(d,s,f): return d.textlength(s,font=f)
def text_c(d,cx,y,s,size,fill=INK,stroke=0,sc=WHITE,maxw=1700,o=False):
    f=font(size,o)
    while tw(d,s,f)>maxw and size>20: size-=2; f=font(size,o)
    w=tw(d,s,f); d.text((cx-w/2,y),s,font=f,fill=fill,stroke_width=stroke,stroke_fill=sc)
def ease(u): u=max(0,min(1,u)); return u*u*(3-2*u)
def spr(w,h,fn):
    S=2; im=Image.new("RGBA",(w*S,h*S)); d=ImageDraw.Draw(im)
    fn(d,lambda *v:[x*S for x in v],S); return im.resize((w,h),Image.LANCZOS)

# ---------------- sprites (drawn, flat, outlined)
def _ngob(d,s,S,cx=100,cy=60,r=80):
    d.polygon(s(cx-r,cy+22,cx,cy-38,cx+r,cy+22),fill=STRAW,outline=WOODD); d.line(s(cx-r*0.6,cy+5,cx+r*0.6,cy+5),fill=WOODD,width=3*S)
def _vendor(d,s,S,ox=0,oy=0,shirt=MOHOM):  # seated vendor ~ 140x170 at offset
    d.rounded_rectangle(s(ox+30,oy+80,ox+110,oy+170),radius=28*S,fill=shirt,outline=BLK,width=4*S)
    d.ellipse(s(ox+42,oy+34,ox+98,oy+92),fill=SKIN,outline=BLK,width=4*S)
    d.ellipse(s(ox+56,oy+56,ox+62,oy+62),fill=BLK); d.ellipse(s(ox+78,oy+56,ox+84,oy+62),fill=BLK)
    d.arc(s(ox+58,oy+62,ox+82,oy+80),20,160,fill=BLK,width=3*S)
    d.polygon(s(ox-5,oy+46,ox+70,oy-4,ox+145,oy+46),fill=STRAW,outline=WOODD); d.line(s(ox+25,oy+30,ox+115,oy+30),fill=WOODD,width=3*S)
def _boat(d,s,S,goods="fruit",vendor=True,shirt=MOHOM):  # 520x260
    if vendor: _vendor(d,s,S,300,20,shirt)
    d.polygon(s(10,150,510,150,470,230,60,230),fill=WOOD,outline=BLK); d.line(s(30,165,490,165),fill=WOODD,width=6*S)
    d.line(s(250,40,330,250),fill=WOODD,width=8*S); d.ellipse(s(310,225,350,255),fill=WOODD)  # paddle
    if goods=="fruit":
        for k,(x,c) in enumerate(((80,(250,210,60)),(130,(120,190,70)),(180,(250,140,50)),(110,(230,70,60)),(160,(250,210,60)),(210,(140,200,90)))):
            y=128 if k<3 else 100; d.ellipse(s(x-28,y-24,x+28,y+24),fill=c,outline=BLK,width=3*S)
    elif goods=="noodle":
        d.rounded_rectangle(s(60,80,200,150),radius=10*S,fill=(200,200,210),outline=BLK,width=4*S)
        for k in range(3): d.arc(s(80+k*30,30-k*6,120+k*30,80),200,340,fill=(220,220,230),width=4*S)
        d.chord(s(200,100,280,150),0,180,fill=(240,240,240),outline=BLK,width=3*S)
    elif goods=="veg":
        for k in range(5): x=70+k*45; d.polygon(s(x,150,x-25,90,x+5,60,x+30,95),fill=(80,170,80) if k%2 else (60,140,60),outline=BLK)
    elif goods=="coconut":
        for k in range(4): x=80+k*55; d.ellipse(s(x-30,95,x+30,150),fill=(110,170,70),outline=BLK,width=3*S)
def _stilt(d,s,S):  # 440x400 Thai house on stilts facing water
    for x in (70,170,270,370): d.rectangle(s(x,240,x+16,400),fill=WOODD)
    d.rectangle(s(40,170,410,250),fill=(190,130,80),outline=BLK,width=5*S)
    for k in range(6): d.line(s(60+k*60,175,60+k*60,245),fill=(150,95,55),width=4*S)
    d.polygon(s(10,175,225,30,440,175),fill=(170,70,50),outline=BLK); d.polygon(s(190,60,225,10,260,60),fill=(170,70,50),outline=BLK)
    d.rectangle(s(190,190,260,250),fill=(90,55,30),outline=BLK,width=4*S)
    d.rectangle(s(40,250,410,262),fill=WOODD); d.rectangle(s(150,262,300,300),fill=(160,110,65),outline=BLK,width=3*S)  # landing steps
def _tree(d,s,S):  # 300x400 palm-ish
    d.line(s(150,390,160,150),fill=(120,80,45),width=24*S)
    for a in range(0,360,45):
        r=math.radians(a); d.line(s(160,150,160+130*math.cos(r),150+70*math.sin(r)),fill=LEAF,width=26*S)
    d.ellipse(s(140,140,180,180),fill=(110,80,40))
def _banana(d,s,S):  # 220x200 bunch of bananas
    for k in range(4):
        x0,y0=95+k*8,45; x1,y1=30+k*48,185; mx,my=x0+70-k*10,120
        pts=[((1-u)**2*x0+2*u*(1-u)*mx+u*u*x1,(1-u)**2*y0+2*u*(1-u)*my+u*u*y1) for u in [q/14 for q in range(15)]]
        d.line(s(*[v for pt in pts for v in pt]),fill=BLK,width=40*S,joint="curve")
        d.line(s(*[v for pt in pts for v in pt]),fill=(250,215,60),width=32*S,joint="curve")
        d.ellipse(s(x1-10,y1-10,x1+10,y1+10),fill=(90,70,30))
    d.rectangle(s(85,15,140,50),fill=GREEN,outline=BLK,width=3*S)
def _pomelo(d,s,S): d.ellipse(s(20,30,200,200),fill=(170,215,90),outline=BLK,width=5*S); d.line(s(110,30,120,5),fill=WOODD,width=8*S); d.polygon(s(120,15,170,0,160,25),fill=GREEN)
def _coconut(d,s,S): d.ellipse(s(20,20,200,200),fill=(110,170,70),outline=BLK,width=5*S); d.ellipse(s(80,60,140,110),fill=(150,200,100))
def _fish(d,s,S): d.ellipse(s(20,40,190,130),fill=(150,170,190),outline=BLK,width=4*S); d.polygon(s(180,85,240,40,240,130),fill=(130,150,175),outline=BLK); d.ellipse(s(50,70,66,86),fill=BLK)
def _rice(d,s,S): d.polygon(s(40,60,200,60,180,200,60,200),fill=(235,220,180),outline=BLK); d.ellipse(s(40,30,200,90),fill=(250,250,245),outline=BLK,width=4*S)
def _bowl(d,s,S):  # 300x240 boat noodle bowl
    for k in range(3): d.arc(s(80+k*45,0+k*5,130+k*45,90),200,340,fill=(200,200,210),width=5*S)
    d.chord(s(20,60,280,240),0,180,fill=(250,250,250),outline=BLK,width=5*S); d.ellipse(s(20,110,280,170),fill=(150,70,40),outline=BLK,width=5*S)
    for k in range(5): d.arc(s(60+k*30,120,120+k*30,160),180,360,fill=(250,230,170),width=5*S)
    d.ellipse(s(170,115,220,145),fill=(90,170,70)); d.line(s(230,60,280,140),fill=WOODD,width=8*S); d.line(s(250,55,295,135),fill=WOODD,width=8*S)
def _horse(d,s,S):  # 520x300 horse carriage
    d.ellipse(s(40,90,230,190),fill=(150,100,60),outline=BLK,width=4*S); d.polygon(s(190,110,250,30,280,50,230,130),fill=(150,100,60),outline=BLK)
    d.ellipse(s(240,20,300,70),fill=(150,100,60),outline=BLK,width=4*S)
    for x in (70,110,170,200): d.line(s(x,180,x,270),fill=(120,80,45),width=12*S)
    d.rounded_rectangle(s(290,80,500,200),radius=20*S,fill=(40,60,90),outline=BLK,width=5*S); d.rectangle(s(320,100,470,150),fill=(200,220,240),outline=BLK,width=3*S)
    for x in (330,460): d.ellipse(s(x-45,180,x+45,270),fill=(60,40,25),outline=BLK,width=5*S); d.ellipse(s(x-12,213,x+12,237),fill=STRAW)
    d.line(s(230,150,300,150),fill=BLK,width=5*S)
def _tram(d,s,S):  # 560x300
    d.line(s(150,0,150,60),fill=BLK,width=4*S); d.line(s(110,0,190,0),fill=BLK,width=4*S)
    d.rounded_rectangle(s(20,60,540,250),radius=26*S,fill=(200,60,50),outline=BLK,width=6*S); d.rectangle(s(20,200,540,250),fill=(240,200,60),outline=BLK,width=5*S)
    for k in range(5): d.rectangle(s(50+k*96,90,120+k*96,170),fill=(210,235,250),outline=BLK,width=4*S)
    for x in (110,450): d.ellipse(s(x-35,235,x+35,295),fill=(60,60,60),outline=BLK,width=4*S)
def _person(d,s,S,col=(60,90,180),hat=None):  # 150x330
    d.rounded_rectangle(s(30,120,120,280),radius=30*S,fill=col,outline=BLK,width=5*S)
    d.rectangle(s(45,270,70,330),fill=(50,50,60)); d.rectangle(s(80,270,105,330),fill=(50,50,60))
    d.ellipse(s(30,20,120,115),fill=SKIN,outline=BLK,width=5*S)
    for x in (60,90): d.ellipse(s(x-6,58,x+6,70),fill=BLK)
    d.arc(s(55,75,95,100),20,160,fill=BLK,width=4*S)
    if hat=="top": d.rectangle(s(40,-10,110,30),fill=BLK); d.rectangle(s(20,25,130,36),fill=BLK)
    if hat=="ngob": d.polygon(s(5,45,75,-15,145,45),fill=STRAW,outline=WOODD)
def _car(d,s,S):  # 420x220
    d.rounded_rectangle(s(20,90,400,180),radius=30*S,fill=(70,130,200),outline=BLK,width=5*S); d.polygon(s(100,90,150,30,290,30,340,90),fill=(70,130,200),outline=BLK)
    d.polygon(s(125,85,160,42,215,42,215,85),fill=(210,235,250)); d.polygon(s(230,85,230,42,280,42,315,85),fill=(210,235,250))
    for x in (110,310): d.ellipse(s(x-38,145,x+38,215),fill=(50,50,50),outline=BLK,width=4*S)
def _train(d,s,S):  # 520x260 steam train
    d.rectangle(s(60,90,380,210),fill=(50,60,70),outline=BLK,width=5*S); d.rectangle(s(380,40,500,210),fill=(150,40,40),outline=BLK,width=5*S)
    d.rectangle(s(90,30,140,90),fill=(50,60,70),outline=BLK,width=4*S); d.rectangle(s(400,60,480,120),fill=(210,235,250),outline=BLK,width=4*S)
    for x in (110,220,330,450): d.ellipse(s(x-40,180,x+40,260),fill=(30,30,30),outline=BLK,width=4*S)
    for k in range(3): d.ellipse(s(70+k*30,-30-k*10,150+k*30,30-k*10),fill=(230,230,230))
def _camera(d,s,S):  # 320x260 movie camera
    d.rounded_rectangle(s(40,110,240,220),radius=16*S,fill=(50,50,60),outline=BLK,width=5*S)
    for x in (90,190): d.ellipse(s(x-55,10,x+55,120),fill=(70,70,80),outline=BLK,width=5*S); d.ellipse(s(x-15,50,x+15,80),fill=(160,160,170))
    d.polygon(s(240,140,310,110,310,220,240,190),fill=(80,80,90),outline=BLK)
def _clap(d,s,S):  # 300x260 clapperboard
    d.rectangle(s(30,90,270,250),fill=(40,40,45),outline=BLK,width=5*S)
    d.polygon(s(30,90,260,20,275,60,45,130),fill=WHITE,outline=BLK)
    for k in range(5): d.polygon(s(60+k*45,80-k*13,85+k*45,72-k*13,95+k*45,105-k*13,70+k*45,113-k*13),fill=BLK)
    d.text(s(60,150),"ACTION!",font=font(36*S),fill=WHITE)
def _plane(d,s,S):  # 420x220
    d.rounded_rectangle(s(30,90,390,140),radius=25*S,fill=WHITE,outline=BLK,width=5*S); d.polygon(s(170,110,250,110,180,210,140,210),fill=(200,210,230),outline=BLK)
    d.polygon(s(170,110,250,110,190,20,155,20),fill=(200,210,230),outline=BLK); d.polygon(s(40,110,80,110,60,50,35,50),fill=ORANGE,outline=BLK)
    for k in range(6): d.ellipse(s(250+k*20,100,262+k*20,112),fill=SKY)
def _duck(d,s,S):  # 280x220 roast/braised duck on plate
    d.ellipse(s(10,150,270,215),fill=WHITE,outline=BLK,width=4*S); d.ellipse(s(40,60,240,180),fill=(150,80,35),outline=BLK,width=5*S)
    d.ellipse(s(70,80,140,120),fill=(185,110,55)); d.line(s(210,80,250,40),fill=(150,80,35),width=16*S)
def _book(d,s,S):  # 260x300
    d.rectangle(s(30,20,230,280),fill=(120,50,60),outline=BLK,width=6*S); d.rectangle(s(30,20,55,280),fill=(90,35,45))
    d.rectangle(s(75,70,210,130),fill=PAGE,outline=BLK,width=3*S); d.text(s(88,78),"แผลเก่า",font=font(32*S),fill=INK)
    d.polygon(s(120,170,160,170,140,200),fill=(230,80,90)); d.ellipse(s(118,158,142,182),fill=(230,80,90)); d.ellipse(s(138,158,162,182),fill=(230,80,90))
def _jar(d,s,S): d.ellipse(s(30,60,230,280),fill=(170,95,55),outline=BLK,width=5*S); d.rectangle(s(80,30,180,80),fill=(150,80,45),outline=BLK,width=5*S)
def _firefly(d,s,S): d.ellipse(s(10,10,90,90),fill=(250,250,150,90)); d.ellipse(s(35,35,65,65),fill=(255,255,180))
def _raft(d,s,S):  # 460x260 floating raft house
    d.rectangle(s(20,200,440,240),fill=(130,90,55),outline=BLK,width=5*S)
    for k in range(5): d.ellipse(s(30+k*85,215,110+k*85,255),fill=(90,90,90),outline=BLK,width=3*S)
    d.rectangle(s(60,90,400,200),fill=(200,150,90),outline=BLK,width=5*S); d.polygon(s(30,95,230,10,430,95),fill=(120,120,130),outline=BLK)
    d.rectangle(s(180,120,280,200),fill=(110,70,40),outline=BLK,width=4*S)
def _temple(d,s,S):  # 360x360 simple temple roof
    d.rectangle(s(60,200,300,350),fill=(250,240,220),outline=BLK,width=5*S)
    for k,(a,b) in enumerate(((30,200),(60,140),(100,85))): d.polygon(s(a,b+20,180,b-50,360-a,b+20),fill=(200,70,40) if k%2==0 else (40,110,60),outline=BLK)
    d.rectangle(s(150,260,210,350),fill=(170,110,40),outline=BLK,width=4*S)
def _host(d,s,S):  # บ่าวอ้น 300x480, scrapbook variant: holding a pencil + notebook
    d.rounded_rectangle(s(55,250,245,470),radius=50*S,fill=(70,140,110),outline=BLK,width=5*S)
    d.text(s(112,320),"อ้น",font=font(48*S),fill=WHITE)
    d.ellipse(s(40,30,260,250),fill=SKIN,outline=BLK,width=5*S)
    d.chord(s(36,10,264,170),180,360,fill=(250,130,40),outline=BLK,width=5*S); d.rectangle(s(150,80,290,105),fill=(250,130,40),outline=BLK,width=4*S)
    for x in (110,190): d.ellipse(s(x-16,125,x+16,160),fill=BLK); d.ellipse(s(x-6,130,x+4,142),fill=WHITE)
    d.arc(s(100,160,200,220),20,160,fill=BLK,width=6*S)
    d.ellipse(s(60,170,95,195),fill=(250,150,150)); d.ellipse(s(205,170,240,195),fill=(250,150,150))
    d.rectangle(s(-0,300,90,400),fill=PAGE,outline=BLK,width=4*S)
    for k in range(4): d.line(s(10,320+k*20,80,320+k*20),fill=RULE,width=3*S)
    d.line(s(240,330,285,260),fill=SKIN,width=22*S); d.line(s(270,290,300,200),fill=(250,200,60),width=12*S); d.polygon(s(294,205,306,205,300,185),fill=BLK)

SP={}
for k,f,sz in [("ngob",lambda d,s,S:_ngob(d,s,S),(200,100)),("boat",lambda d,s,S:_boat(d,s,S,"fruit"),(520,260)),("boatn",lambda d,s,S:_boat(d,s,S,"noodle",shirt=(170,60,60)),(520,260)),
    ("boatv",lambda d,s,S:_boat(d,s,S,"veg",shirt=(60,120,70)),(520,260)),("boatc",lambda d,s,S:_boat(d,s,S,"coconut",shirt=(120,70,140)),(520,260)),("boate",lambda d,s,S:_boat(d,s,S,"fruit",False),(520,260)),
    ("stilt",_stilt,(440,400)),("tree",_tree,(300,400)),("banana",_banana,(220,200)),("pomelo",_pomelo,(220,220)),("coconut",_coconut,(220,220)),
    ("fish",_fish,(250,170)),("rice",_rice,(240,220)),("bowl",_bowl,(300,240)),("horse",_horse,(520,300)),("tram",_tram,(560,300)),
    ("person",lambda d,s,S:_person(d,s,S),(150,330)),("consul",lambda d,s,S:_person(d,s,S,(40,40,60),"top"),(150,330)),("buyer",lambda d,s,S:_person(d,s,S,(200,90,90)),(150,330)),
    ("kid",lambda d,s,S:_person(d,s,S,(240,170,50)),(150,330)),("vendorp",lambda d,s,S:_person(d,s,S,MOHOM,"ngob"),(150,330)),
    ("car",_car,(420,220)),("train",_train,(520,260)),("camera",_camera,(320,260)),("clap",_clap,(300,260)),("plane",_plane,(420,220)),
    ("duck",_duck,(280,220)),("book",_book,(260,300)),("jar",_jar,(260,300)),("firefly",_firefly,(100,100)),("raft",_raft,(460,260)),("temple",_temple,(360,360)),
    ("host",_host,(310,480))]:
    SP[k]=spr(*sz,f)
_sc={}
def scl(n,f=1.0):
    key=(n,round(f,3))
    if key not in _sc:
        im=SP[n]; _sc[key]=im.resize((max(1,int(im.width*f)),max(1,int(im.height*f))),Image.LANCZOS)
    return _sc[key]
def put(fr,im,cx,cy,bob=0.0,t=0):
    y=cy+bob*math.sin(t*2.2); fr.alpha_composite(im,(int(cx-im.width/2),int(y-im.height/2)))

# ---------------- scrapbook pieces (cached)
_cache={}
def tape(d,cx,cy,ang,L=150,Wd=46,col=TAPE):
    a=math.radians(ang); ca,sa=math.cos(a),math.sin(a)
    pts=[(cx+dx*ca-dy*sa,cy+dx*sa+dy*ca) for dx,dy in ((-L/2,-Wd/2),(L/2,-Wd/2),(L/2,Wd/2),(-L/2,Wd/2))]
    d.polygon(pts,fill=col)
def rot(im,ang):
    return im.rotate(ang,resample=Image.BICUBIC,expand=True)
def shadowed(im,off=12,blur=10,alpha=90):
    sh=Image.new("RGBA",(im.width+off*2+blur*2,im.height+off*2+blur*2))
    a=im.getchannel("A").point(lambda v: alpha if v>0 else 0)
    blk=Image.new("RGBA",im.size,(40,25,10,0)); blk.putalpha(a); sh.alpha_composite(blk,(blur+off,blur+off))
    sh=sh.filter(ImageFilter.GaussianBlur(blur/2)); sh.alpha_composite(im,(blur,blur)); return sh
def polaroid_img(content,label,ang,tapecol=TAPE):
    key=("pol",id(content) if not isinstance(content,str) else content,label,ang)
    if key in _cache: return _cache[key]
    im=SP[content] if isinstance(content,str) else content
    if isinstance(content,str) and max(im.width,im.height)<380:
        f=380/max(im.width,im.height); im=im.resize((int(im.width*f),int(im.height*f)),Image.LANCZOS)
    pw=max(im.width+60,360); ph=im.height+60+(90 if label else 30)
    p=Image.new("RGBA",(pw,ph),(255,255,255,255)); d=ImageDraw.Draw(p)
    d.rectangle((25,25,pw-25,25+im.height+10),fill=(232,240,236))
    p.alpha_composite(im,((pw-im.width)//2,30))
    if label: text_c(d,pw/2,im.height+52,label,46,fill=BLUEINK,maxw=pw-40,o=True)
    d.rectangle((0,0,pw-1,ph-1),outline=(215,210,200),width=2)
    out=shadowed(rot(p,ang)); dd=ImageDraw.Draw(out)
    tape(dd,out.width/2,30,ang*0.5-4,170,48,tapecol)
    _cache[key]=out; return out
def sticky_img(lines,col,w=520,ang=3,big=78):
    key=("st",tuple(lines),col,w,ang,big)
    if key in _cache: return _cache[key]
    tmp=ImageDraw.Draw(Image.new("RGBA",(10,10)))
    hgt=60+sum((big if j==0 else 46)+26 for j in range(len(lines)))+30
    p=Image.new("RGBA",(w,hgt),col+(255,)); d=ImageDraw.Draw(p)
    d.rectangle((0,0,w,36),fill=tuple(max(0,c-25) for c in col))
    y=60
    for j,s in enumerate(lines):
        sz=big if j==0 else 46; text_c(d,w/2,y,s,sz,fill=INK if j==0 else BLUEINK,maxw=w-50,o=(j>0)); y+=sz+26
    out=shadowed(rot(p,ang),8,8,80); _cache[key]=out; return out
def stamp_img(top,bot,col=STAMP,ang=-12):
    key=("sp",top,bot,col,ang)
    if key in _cache: return _cache[key]
    r=210; p=Image.new("RGBA",(2*r+20,2*r+20)); d=ImageDraw.Draw(p)
    c=(r+10,r+10); d.ellipse((10,10,2*r+10,2*r+10),outline=col+(230,),width=12); d.ellipse((34,34,2*r-14,2*r-14),outline=col+(230,),width=4)
    text_c(d,c[0],c[1]-95,top,92 if len(top)<=9 else 70,fill=col+(235,),maxw=330)
    d.line((70,c[1]+18,2*r-50,c[1]+18),fill=col+(230,),width=5)
    text_c(d,c[0],c[1]+38,bot,46,fill=col+(235,),maxw=320)
    rnd=random.Random(len(top)+len(bot))
    for _ in range(140):  # worn ink speckles
        x=rnd.randint(10,2*r+10); y=rnd.randint(10,2*r+10); d.ellipse((x-3,y-3,x+3,y+3),fill=(0,0,0,0))
    out=rot(p,ang); _cache[key]=out; return out
def ticket_img(title,sub,col=(240,120,90),ang=-4):
    key=("tk",title,sub,col,ang)
    if key in _cache: return _cache[key]
    w,h=640,280; p=Image.new("RGBA",(w,h)); d=ImageDraw.Draw(p)
    d.rounded_rectangle((0,0,w,h),radius=20,fill=col+(255,))
    d.rectangle((470,0,w,h),fill=tuple(min(255,c+30) for c in col)+(255,))
    for y in range(10,h,28): d.ellipse((462,y,478,y+14),fill=(0,0,0,0))
    d.ellipse((-25,h/2-25,25,h/2+25),fill=(0,0,0,0)); d.ellipse((w-25,h/2-25,w+25,h/2+25),fill=(0,0,0,0))
    d.rectangle((24,22,446,h-22),outline=WHITE,width=4)
    text_c(d,235,40,"ตั๋วเรือ • ตลาดน้ำ",34,fill=WHITE,maxw=400)
    text_c(d,235,95,title,70,fill=WHITE,maxw=400)
    text_c(d,235,190,sub,40,fill=(255,245,220),maxw=400,o=True)
    text_c(d,555,95,"No.",36,fill=WHITE); text_c(d,555,140,"%03d"%(len(title)*7%1000),44,fill=WHITE)
    out=shadowed(rot(p,ang),8,8,80); _cache[key]=out; return out

# ---------------- desk + page backgrounds (pre-rendered)
def make_desk():
    im=Image.new("RGBA",(W,H),KRAFT+(255,)); d=ImageDraw.Draw(im); rnd=random.Random(3)
    for _ in range(2600):
        x=rnd.randint(0,W); y=rnd.randint(0,H); c=rnd.randint(-18,18)
        d.line((x,y,x+rnd.randint(10,60),y),fill=(KRAFT[0]+c,KRAFT[1]+c,KRAFT[2]+c),width=2)
    return im
DESK=make_desk()
def make_page(rul=True):
    im=DESK.copy(); d=ImageDraw.Draw(im)
    d.rectangle((70,112,1870,918),fill=(80,55,30))  # shadow
    d.rectangle((56,100,1856,906),fill=PAGE)
    if rul:
        for y in range(160,906,46): d.line((56,y,1856,y),fill=RULE,width=2)
        d.line((170,100,170,906),fill=MARGIN,width=3)
    for y in range(130,890,62): d.ellipse((70,y,92,y+22),fill=KRAFTD)  # binder holes
    return im
PAGEBG=make_page()

def header(d,i,tag=True):
    # masking tape title strip + sticky page label + stamp-like channel tag
    tape(d,420,52,-1.5,700,70,TAPE)
    text_c(d,420,22,TOPIC,48,fill=INK,maxw=640,o=True)
    lab="เปิดสมุด" if i==0 else ("ปิดสมุด" if i==NCH-1 else f"หน้า {i}/5")
    d.rectangle((900,14,1150,86),fill=PINK); d.rectangle((900,14,1150,26),fill=(235,160,170))
    text_c(d,1025,28,lab,40,fill=INK,maxw=230)
    tg="บ่าวอ้น อินดี้"; f=font(40); w=tw(d,tg,f)
    d.rounded_rectangle((W-w-110,14,W-40,86),radius=12,outline=STAMP,width=5,fill=(255,250,240))
    d.text((W-w-75,24),tg,font=f,fill=STAMP)
def caption(d,txt,lt):
    if not txt: return
    p=ease(lt/0.4); size=50; f=font(size,True)
    while tw(d,txt,f)>1000: size-=2; f=font(size,True)
    w=tw(d,txt,f); x0=230; y=128
    d.rectangle((x0-16,y+8,x0-16+(w+32)*p,y+size+18),fill=(255,235,90,170))  # highlighter swipe
    d.text((x0,y),txt,font=f,fill=INK)
def subtitle(d,s):
    if not s: return
    size=50; f=font(size)
    if tw(d,s,f)<=1720:
        w=tw(d,s,f)
        d.rounded_rectangle(((W-w)/2-34,930,(W+w)/2+34,930+size+44),radius=14,fill=(35,25,15,225),outline=(250,230,170,220),width=3)
        d.text(((W-w)/2,941),s,font=f,fill=WHITE,stroke_width=3,stroke_fill=BLK); return
    sp=[k for k,c in enumerate(s) if c==" "]; mid=len(s)/2
    k=min(sp,key=lambda k:abs(k-mid)) if sp else len(s)//2
    L=[s[:k].strip(),s[k:].strip()]; size=44; f=font(size)
    while max(tw(d,x,f) for x in L)>1720 and size>30: size-=2; f=font(size)
    w=max(tw(d,x,f) for x in L)
    d.rounded_rectangle(((W-w)/2-30,918,(W+w)/2+30,918+2*size+60),radius=14,fill=(35,25,15,225),outline=(250,230,170,220),width=3)
    for j,x in enumerate(L):
        ww=tw(d,x,f); d.text(((W-ww)/2,926+j*(size+16)),x,font=f,fill=WHITE,stroke_width=3,stroke_fill=BLK)
def doodle_arrow(d,x1,y1,x2,y2,col=BLUEINK,w=8):
    mx=(x1+x2)/2; my=min(y1,y2)-60; pts=[]
    for k in range(21):
        u=k/20; pts.append(((1-u)**2*x1+2*u*(1-u)*mx+u*u*x2,(1-u)**2*y1+2*u*(1-u)*my+u*u*y2))
    d.line(pts,fill=col,width=w,joint="curve"); a=math.atan2(pts[-1][1]-pts[-3][1],pts[-1][0]-pts[-3][0])
    d.line((x2,y2,x2-34*math.cos(a-0.5),y2-34*math.sin(a-0.5)),fill=col,width=w); d.line((x2,y2,x2-34*math.cos(a+0.5),y2-34*math.sin(a+0.5)),fill=col,width=w)
def scribble_circle(d,cx,cy,rx,ry,p=1.0,col=STAMP,w=7):
    n=int(60*p)
    if n<2: return
    pts=[(cx+rx*math.cos(-1.4+k/60*2.15*math.pi)*(1+0.03*math.sin(k)),cy+ry*math.sin(-1.4+k/60*2.15*math.pi)) for k in range(n)]
    d.line(pts,fill=col,width=w,joint="curve")

# ---------------- animated mini-scenes (drawn into an RGBA canvas)
def klong_scene(w,h,t,opt):
    key=("kbg",w,h,opt.get("eve",False),opt.get("mist",False),opt.get("houses",True))
    if key not in _cache:
        im=Image.new("RGBA",(w,h)); d=ImageDraw.Draw(im)
        top,bot=((250,170,110),(120,80,140)) if opt.get("eve") else ((190,225,250),(245,240,215))
        for y in range(int(h*0.55)):
            u=y/(h*0.55); d.line((0,y,w,y),fill=tuple(int(top[k]*(1-u)+bot[k]*u) for k in range(3)))
        d.ellipse((w*0.75,h*0.06,w*0.75+110,h*0.06+110),fill=(255,240,170) if not opt.get("eve") else (255,200,120))
        d.rectangle((0,int(h*0.46),w,int(h*0.58)),fill=(95,150,85))
        if opt.get("houses",True):
            for x in range(-40,w,330): im.alpha_composite(scl("stilt",0.55),(x,int(h*0.58)-220))
            for x in range(150,w,330): im.alpha_composite(scl("tree",0.5),(x,int(h*0.58)-195))
        d.rectangle((0,int(h*0.56),w,h),fill=WATER if not opt.get("eve") else (60,80,120))
        _cache[key]=im
    im=_cache[key].copy(); d=ImageDraw.Draw(im,"RGBA")
    wy=int(h*0.56)
    for k in range(9):  # ripples
        y=wy+30+k*((h-wy-30)/9); off=(t*40*(1+k%3*0.3)+k*70)%140
        for x in range(-140,w,140): d.line((x+off,y,x+off+60,y),fill=(255,255,255,90),width=4)
    boats=opt.get("boats",["boat","boatn","boatv"])
    for j,b in enumerate(boats):
        sp=opt.get("speed",40)*(0.7+0.25*j); f=opt.get("bf",0.62)*(1-0.12*(j%2))
        bim=scl(b,round(f,2)); x=((t*sp+j*w/len(boats)+opt.get("phase",0)) % (w+bim.width))-bim.width
        y=wy+20+(j%2)*55+6*math.sin(t*2+j)-bim.height*0.5
        im.alpha_composite(bim,(int(x),int(y)))
    if opt.get("mist"):
        for k in range(4):
            x=((t*15+k*400)%(w+600))-500; d.ellipse((x,wy-60+k*14,x+600,wy+10+k*14),fill=(255,255,255,38))
    if opt.get("ff"):
        rnd=random.Random(5)
        for k in range(26):
            x=rnd.uniform(0,w)+20*math.sin(t*1.3+k); y=rnd.uniform(h*0.15,h*0.6)+15*math.cos(t*1.7+k)
            a=int(140+110*math.sin(t*4+k*1.7)); d.ellipse((x-9,y-9,x+9,y+9),fill=(255,255,150,max(0,a)))
    return im
def road_scene(w,h,t,opt):
    key=("rbg",w,h)
    if key not in _cache:
        im=Image.new("RGBA",(w,h),(200,225,245,255)); d=ImageDraw.Draw(im)
        for k,x in enumerate(range(0,w,170)):
            hh=int(h*0.3)+(k%3)*30; d.rectangle((x,int(h*0.62)-hh,x+160,int(h*0.62)),fill=((230,210,170),(210,190,160),(240,225,190))[k%3],outline=BLK,width=3)
            for r in range(2): d.rectangle((x+25,int(h*0.62)-hh+30+r*60,x+70,int(h*0.62)-hh+70+r*60),fill=(120,90,60)); d.rectangle((x+95,int(h*0.62)-hh+30+r*60,x+140,int(h*0.62)-hh+70+r*60),fill=(120,90,60))
        d.rectangle((0,int(h*0.62),w,h),fill=(150,140,130)); d.rectangle((0,int(h*0.62),w,int(h*0.66)),fill=(200,190,175))
        for y in (int(h*0.86),int(h*0.9)): d.line((0,y,w,y),fill=(90,80,75),width=5)
        _cache[key]=im
    im=_cache[key].copy()
    items=opt.get("items",["tram"])
    for j,b in enumerate(items):
        bim=scl(b,opt.get("f",0.6)); sp=60+j*25
        x=((t*sp+j*w/len(items))%(w+bim.width))-bim.width; y=int(h*0.86)-bim.height+8
        im.alpha_composite(bim,(int(x),y))
    return im
def map_scene(w,h,lt,mode):
    im=Image.new("RGBA",(w,h),(246,238,214,255)); d=ImageDraw.Draw(im)
    for x in range(0,w,60): d.line((x,0,x,h),fill=(230,220,195),width=1)
    for y in range(0,h,60): d.line((0,y,w,y),fill=(230,220,195),width=1)
    p=ease(lt/1.6)
    def river(pts,col=WATERD,wd=26,pp=1.0):
        n=max(2,int(len(pts)*pp)); d.line(pts[:n],fill=col,width=wd,joint="curve")
    def wiggle(x0,y0,x1,y1,amp=30,n=40,ph=0):
        return [(x0+(x1-x0)*k/n+amp*math.sin(k*0.5+ph)*(1 if abs(x1-x0)<abs(y1-y0) else 0),y0+(y1-y0)*k/n+amp*math.sin(k*0.5+ph)*(1 if abs(x1-x0)>=abs(y1-y0) else 0)) for k in range(n+1)]
    if mode in ("ayut","bkk","road"):
        main=wiggle(w*0.45,0,w*0.5,h,60,50); river(main,WATERD,34,1.0 if mode!="ayut" else p)
        if mode=="ayut":
            ring=[(w*0.5+170*math.cos(a/30*2*math.pi),h*0.5+120*math.sin(a/30*2*math.pi)) for a in range(31)]
            river(ring,WATER,20,p); text_c(d,w*0.5,h*0.5-200,"อยุธยา",52,fill=INK,stroke=6,sc=(246,238,214))
            for k in range(6):
                a=k/6*2*math.pi; x0=w*0.5+170*math.cos(a); y0=h*0.5+120*math.sin(a)
                river([(x0,y0),(x0+150*math.cos(a),y0+110*math.sin(a))],WATER,10,ease((lt-0.8)/1.0))
        else:
            for k in range(7):
                y=h*(0.12+k*0.12); river(wiggle(w*0.48,y,w*(0.05 if k%2 else 0.95),y+30,12,20,k),WATER,12,ease((lt-0.2*k)/1.2) if mode=="bkk" else 1)
            text_c(d,w*0.25,h*0.03,"แม่น้ำเจ้าพระยา",40,fill=WATERD,o=True,stroke=5,sc=(246,238,214))
            if mode=="road":
                q=ease((lt-0.3)/1.6); n=max(2,int(30*q))
                pts=[(w*0.55+40*math.sin(k*0.3),h*(0.05+0.9*k/29)) for k in range(30)]
                d.line(pts[:n],fill=(120,110,100),width=30,joint="curve"); d.line(pts[:n],fill=(250,230,120),width=4)
                if q>0.7: text_c(d,w*0.78,h*0.45,"ถนนเจริญกรุง",44,fill=STAMP,o=True)
                for k in range(4):
                    if q>0.3+k*0.15:
                        y=h*(0.12+k*0.24); d.line((w*0.6,y,w*0.92,y+20),fill=(120,110,100),width=14)
    elif mode=="dns":
        river(wiggle(w*0.12,0,w*0.1,h,30,40),WATERD,32); river(wiggle(w*0.88,0,w*0.9,h,30,40,1),WATERD,32)
        text_c(d,w*0.24,h*0.04,"แม่กลอง",44,fill=WATERD,o=True,stroke=5,sc=(246,238,214)); text_c(d,w*0.76,h*0.04,"ท่าจีน",44,fill=WATERD,o=True,stroke=5,sc=(246,238,214))
        line=[(w*0.12+(w*0.76)*k/40,h*0.55+10*math.sin(k*0.7)) for k in range(41)]
        river(line,(30,100,200),20,p)
        for k in range(10):
            if lt>1.0+k*0.12:
                x=w*(0.18+k*0.07); d.line((x,h*0.55,x+(-30 if k%2 else 30),h*(0.3 if k%2 else 0.8)),fill=WATER,width=8)
        if p>0.95: text_c(d,w*0.5,h*0.86,"คลองดำเนินสะดวก ~32 กม.",52,fill=STAMP,o=True,stroke=6,sc=(246,238,214))
    return im

# ---------------- scene plan: per line (scene, caption)
PLAN=[
[(("klong",{"mist":True,"boats":["boate","boatv"],"speed":25},"เช้ามืดริมคลอง"),"เช้ามืดริมคลอง"),
 (("klong",{"boats":["boat","boatn","boatv"],"speed":45},"เรือมาทีละลำ"),"ผัก • ผลไม้ • ก๋วยเตี๋ยว"),
 (("note",["ไม่มีรถ","ไม่มีถนน","แต่คือ ตลาด!"],YEL,("boat",0.7)),"ไม่มีถนน แต่คือตลาด"),
 (("bigword","ตลาดน้ำ","ตลาดที่ลอยอยู่บนน้ำ"),"ตลาดน้ำ"),
 (("pol2","stilt","ชีวิตริมคลอง","boatc","ไม่ใช่ที่เที่ยว"),"ครั้งหนึ่ง…"),
 (("pol3",[("buyer","ซื้อ"),("boat","ขาย"),("kid","เดินทาง")]),"ชีวิตประจำวัน"),
 (("pol_q","boate","เกือบหายไปหมด?"),"ทำไมเกือบหายไป?"),
 (("pol2","plane","ทั่วโลกบินมา","boat","มาดูตลาดน้ำ"),"ทำไมคนทั้งโลกมาดู?"),
 (("host","สวัสดีครับ!"),"บ่าวอ้น"),
 (("notebook",),"เปิดสมุดบันทึก"),
 (("collage",),"ภาพวาด • ตั๋วเรือ • แผนที่"),
 (("host","ไปพลิกหน้าแรก!"),"ไปกันเลย")],
[(("note",["หน้า 1","เมืองที่ถนน","คือสายน้ำ"],MINT,None),"หน้า 1"),
 (("map","ayut"),"อยุธยา เมืองล้อมน้ำ"),
 (("klong",{"boats":["boat","boatc","boatv","boatn"],"speed":30,"houses":False},"ตลาดบนน้ำ"),"ตลาดบนน้ำทั่วไป"),
 (("note",["\"เหมือนเวนิส\"","บันทึกนักเดินทาง","ชาวโปรตุเกส"],SKY,None),"เปรียบเหมือนเวนิส"),
 (("stamp","VENICE","OF THE EAST",("boate",0.8)),"เวนิสตะวันออก"),
 (("stamp","2325","สร้างกรุงเทพฯ",("stilt",0.8)),"ที่ลุ่มริมเจ้าพระยา"),
 (("list",["ป้องกันเมือง","ทดน้ำ","เส้นทางสัญจร"]),"ขุดคลองไว้ทำอะไร?"),
 (("map","bkk"),"คลองหลายร้อยกิโลเมตร"),
 (("klong",{"boats":["boate"],"speed":20},"หันหน้าบ้านลงคลอง"),"หน้าบ้านหันลงคลอง"),
 (("pol3",[("temple","ไปวัด"),("person","หาญาติ"),("rice","ซื้อกับข้าว")]),"ทุกคนต้องลงเรือ"),
 (("pol2","kid","หัดพายเรือ","boate","ตั้งแต่เด็ก"),"เด็กริมคลอง"),
 (("versus","ตลาดบนน้ำ","ตลาดบนบก"),"ศตวรรษที่ 19"),
 (("tide",),"น้ำขึ้น • น้ำลง"),
 (("ticket","ใบแรก","ถนนเส้นแรก = สายน้ำ",(240,120,90)),"แปะตั๋วใบแรก"),
 (("host","ค้าขายกันยังไง?"),"พลิกหน้าต่อไป")],
[(("note",["หน้า 2","ชีวิตแม่ค้า","บนเรือ"],PINK,None),"หน้า 2"),
 (("klong",{"mist":True,"boats":["boatv","boat"],"speed":30},"เช้ามืด อากาศเย็น"),"เริ่มแต่เช้ามืด"),
 (("pol2","stilt","สวนริมคลอง","boatv","พายออกมาขาย"),"ชาวสวนขายเอง"),
 (("pol","boate","เรือไม้ลำเล็ก"),"พาย/แจว คนเดียว"),
 (("pol2","vendorp","เสื้อม่อฮ่อม","ngob","หมวกงอบ"),"ภาพจำแม่ค้า"),
 (("list",["กันแดด","กันฝน","มองเห็นแต่ไกล"]),"ประโยชน์ของงอบ"),
 (("pol3",[("banana","กล้วย"),("coconut","มะพร้าว"),("pomelo","ส้มโอ")]),"ของบนเรือ"),
 (("pol","boatn","ครัวลอยน้ำ"),"ทำก๋วยเตี๋ยวบนเรือ"),
 (("pol","bowl","ก๋วยเตี๋ยวเรือ"),"ที่มาของชื่อ"),
 (("barter",),"แลกของกันตรงๆ"),
 (("pol2","raft","ท่าน้ำหน้าบ้าน","buyer","ลูกค้ารอ"),"ลูกค้าอยู่ไหน?"),
 (("klong",{"boats":["boat","boatc"],"speed":20},"เรียกเข้ามา ต่อราคา"),"ต่อราคาริมตลิ่ง"),
 (("list",["พบปะ","คุยข่าว","นัดหมาย"]),"ศูนย์กลางชุมชน"),
 (("bigword","ตลาดน้ำ","ชื่อเดิมยาวกว่านี้"),"เรื่องของชื่อ"),
 (("shrink",),"ย่อจนเหลือ ตลาดน้ำ"),
 (("pol","vendorp","แม่ค้าคนนี้"),"เรื่องเริ่มเปลี่ยน…")],
[(("note",["หน้า 3","เมื่อถนน","มาถึง"],YEL,None),"หน้า 3"),
 (("klong",{"boats":["boate","boatc"],"speed":35,"houses":True},"เรือ = ทางหลัก"),"กลางศตวรรษที่ 19"),
 (("stamp","1861","กงสุลบ่นไม่สบาย",("consul",0.9)),"ค.ศ. 1861"),
 (("pol2","horse","อยากนั่งรถม้า","consul","ไม่มีถนน!"),"ไม่มีถนนดีๆ"),
 (("note",["คำขอ:","สร้างถนน","ฝั่งตะวันออกของแม่น้ำ"],SKY,("consul",0.6)),"ยื่นขอสร้างถนน"),
 (("stamp","1862","เริ่มสร้างถนน",("car",0.0)),"เริ่มสร้าง"),
 (("stamp","1864","16 มี.ค. ถนนเจริญกรุง",("horse",0.7)),"เปิดใช้"),
 (("medal","สร้างด้วยวิธีสมัยใหม่","ถนนสายแรกของไทย"),"สายแรกแบบสมัยใหม่"),
 (("road",{"items":["tram"]},"รถรางสายแรก 1888"),"รถรางสายแรก"),
 (("map","road"),"เมืองโตตามถนน"),
 (("road",{"items":["horse","car"]},"คลองถูกถมเป็นถนน"),"คลองถูกถม"),
 (("pol2","train","ทางรถไฟ","car","ทางบก"),"คนหันไปทางบก"),
 (("pol_x","boate","ปิดตัวไป"),"ค่อยๆ เงียบ"),
 (("map","road"),"ถนนทับแผนที่คลอง"),
 (("host","คลองไหนนะ?"),"แต่ยังมีอีกคลอง…")],
[(("note",["หน้า 4","คลอง","ดำเนินสะดวก"],MINT,None),"หน้า 4"),
 (("stamp","2409–2411","ขุดคลอง",("boate",0.0)),"ขุดคลอง"),
 (("map","dns"),"แม่กลอง – ท่าจีน"),
 (("bigword","ดำเนินสะดวก","= เดินทางสะดวก"),"ชื่อบอกอยู่แล้ว"),
 (("map","dns"),"คลองซอย ~200 สาย"),
 (("pol3",[("tree","สวนผลไม้"),("stilt","ชุมชน"),("boat","ตลาดน้ำ")]),"ตลาดเกิดตามมา"),
 (("pol2","temple","ข้างวัด","boate","ตลาดลาดพลี"),"ตลาดลาดพลี"),
 (("stamp","2510","ลาดพลีปิดตัว",("car",0.7)),"ถนนมาแทน"),
 (("stamp","2514","ททท. โปรโมท",("plane",0.8)),"เริ่มโปรโมท"),
 (("stamp","2524","ถนนถึงคลองต้นเข็ม",("car",0.8)),"ถนนตัดถึง"),
 (("klong",{"boats":["boat","boatn","boatc","boatv"],"speed":28},"ตลาดน้ำดำเนินสะดวก"),"ตลาดแบบที่รู้จัก"),
 (("note",["ราชบุรี","ห่างกรุงเทพฯ","~100 กม."],YEL,("boat",0.6)),"อยู่ที่ไหน?"),
 (("clock",),"07:00–09:00 น."),
 (("klong",{"boats":["boat","boatv","boatc","boatn","boat"],"speed":18,"bf":0.55},"ภาพจำของเมืองไทย"),"ภาพจำทั่วโลก"),
 (("pol2","camera","James Bond","boate","ฉากไล่ล่าในคลอง"),"The Man with the Golden Gun"),
 (("pol2","clap","ฉากหลังหนัง","boat","ตลาดน้ำ"),"หนังอีกหลายเรื่อง"),
 (("postcard",),"โปสการ์ดตลาดน้ำ")],
[(("note",["หน้า 5","ตลาดน้ำ","ยุคใหม่"],PINK,None),"หน้า 5"),
 (("ticket","อัมพวา","สมุทรสงคราม",(90,140,200)),"ใบแรก อัมพวา"),
 (("stamp","2547","ฟื้นฟูอัมพวา",("stilt",0.7)),"ฟื้นฟูชุมชน"),
 (("klong",{"eve":True,"boats":["boatn","boat"],"speed":22},"ตลาดน้ำยามเย็น"),"ศุกร์–อาทิตย์"),
 (("klong",{"eve":True,"ff":True,"boats":["boate"],"speed":12,"houses":True},"หิ่งห้อย"),"พ.ค.–ต.ค."),
 (("ticket","คลองลัดมะยม","2542 • ฝั่งเดียว",(120,170,90)),"ใบที่สอง"),
 (("note",["2550","ขยายเป็น","สองฝั่งคลอง"],MINT,("boate",0.55)),"สองฝั่งคลอง"),
 (("ticket","ตลิ่งชัน","เสาร์ • อาทิตย์ • วันหยุด",(220,150,60)),"ใบที่สาม"),
 (("pol2","raft","ของกินบนแพ","fish","ฝูงปลา"),"แพ & ปลา"),
 (("ticket","ดอนหวาย","ริมแม่น้ำท่าจีน",(180,90,120)),"ใบที่สี่"),
 (("pol2","book","นวนิยาย แผลเก่า","boate","ตลาดน้ำขวัญเรียม"),"ขวัญ & เรียม"),
 (("ticket","คลองแห","หาดใหญ่ • ภาคใต้",(80,150,150)),"ไปทางใต้"),
 (("pol_x","rice","ไม่ใช่ที่ซื้อกับข้าว"),"วันนี้…"),
 (("pol3",[("boate","นั่งเรือ"),("bowl","ก๋วยเตี๋ยวเรือ"),("stilt","ชีวิตริมคลอง")]),"ยังมีชีวิตอยู่")],
[(("host","ทวนบันทึกกัน!"),"ปิดสมุด"),
 (("recap",1,"เวนิสตะวันออก","boate"),"หน้า 1"),
 (("recap",2,"งอบ • ก๋วยเตี๋ยวเรือ","bowl"),"หน้า 2"),
 (("recap",3,"เจริญกรุง 1864","horse"),"หน้า 3"),
 (("recap",4,"ดำเนินสะดวก 32 กม.","boat"),"หน้า 4"),
 (("recap",5,"อัมพวา ฟื้นคืนชีพ","stilt"),"หน้า 5"),
 (("klong",{"mist":True,"boats":["boat","boatv","boatn"],"speed":25},"ไปแต่เช้า!"),"ทิปไปเที่ยว"),
 (("pol","bowl","ชามเล็กๆ ส่งจากเรือ"),"อย่าลืมก๋วยเตี๋ยวเรือ"),
 (("comment",),"คอมเมนต์บอกบ่าวอ้น"),
 (("subscribe",),"กดติดตาม")],
]
for i,c in enumerate(TIMING): assert len(PLAN[i])==len(c["segs"]),(i,len(PLAN[i]),len(c["segs"]))

def slide(lt,start=0.0,dist=70):
    u=ease((lt-start)/0.45); return u,(1-u)*dist
def place(fr,im,cx,cy,lt,start=0.0,bob=4,gt=0):
    u,dy=slide(lt,start)
    if u<=0.02: return
    if u<0.999:
        im2=im.copy(); a=im2.getchannel("A").point(lambda v,u=u:int(v*u)); im2.putalpha(a); im=im2
    put(fr,im,cx,cy+dy,bob,gt)
def frame_scene(fr,img,cx,cy,label,ang=0):
    # animated polaroid (no cache): white frame around a live canvas
    pw,ph=img.width+50,img.height+110
    p=Image.new("RGBA",(pw,ph),(255,255,255,255)); p.alpha_composite(img,(25,25)); d=ImageDraw.Draw(p)
    if label: text_c(d,pw/2,img.height+38,label,50,fill=BLUEINK,maxw=pw-40,o=True)
    if ang: p=rot(p,ang)
    fr.alpha_composite(p,(int(cx-p.width/2),int(cy-p.height/2)))
    dd=ImageDraw.Draw(fr,"RGBA"); tape(dd,cx-pw/2+40,cy-ph/2+20,-35,160,46); tape(dd,cx+pw/2-40,cy-ph/2+20,35,160,46)

def visual(fr,d,sc,lt,gt):
    kind=sc[0]; cy=560
    if kind=="klong":
        img=klong_scene(1180,560,gt,sc[1]); frame_scene(fr,img,1010,545,sc[2],0)
    elif kind=="road":
        img=road_scene(1180,560,gt,sc[1]); frame_scene(fr,img,1010,545,sc[2],0)
    elif kind=="map":
        img=map_scene(1180,600,lt,sc[1]); frame_scene(fr,img,1010,530,None,0)
        if sc[1]=="dns" and lt>2.0: text_c(d,1010,330,"+ คลองซอย ~200 สาย",46,fill=BLUEINK,o=True,stroke=5,sc=(246,238,214))
    elif kind=="pol":
        place(fr,polaroid_img(sc[1],sc[2],-3),1010,cy,lt,0.05,5,gt)
    elif kind in ("pol_q","pol_x"):
        place(fr,polaroid_img(sc[1],sc[2],3),1010,cy,lt,0.05,4,gt)
        if kind=="pol_q":
            for k,(x,y) in enumerate(((640,330),(1390,360),(1440,700))): text_c(d,x,y+8*math.sin(gt*3+k),"?",140,fill=STAMP,stroke=6,sc=PAGE)
        elif lt>0.6:
            p=ease((lt-0.6)/0.4); d.line((800,350,800+420*p,350+380*p),fill=STAMP,width=22);
            if p>0.99: d.line((1220,350,800,730),fill=STAMP,width=22)
    elif kind=="pol2":
        place(fr,polaroid_img(sc[1],sc[2],-5),700,cy,lt,0.05,5,gt)
        place(fr,polaroid_img(sc[3],sc[4],4,TAPE2),1330,cy+10,lt,0.45,5,gt+1)
    elif kind=="pol3":
        for j,(s,l) in enumerate(sc[1]):
            im=polaroid_img(s,l,(-5,3,-2)[j],(TAPE,TAPE2,TAPE)[j])
            if im.width>520: im=im.resize((int(im.width*0.78),int(im.height*0.78)))
            place(fr,im,480+j*530,cy+(0,25,-10)[j],lt,0.05+j*0.4,5,gt+j)
    elif kind=="note":
        lines,col,extra=sc[1],sc[2],sc[3]
        st=sticky_img(lines,col,620,3,96 if lines[0].startswith("หน้า") else 80)
        if extra and extra[1]>0:
            place(fr,st,780,cy-10,lt,0.05,3,gt); place(fr,polaroid_img(extra[0],None,5),1390,cy,lt,0.45,5,gt+1)
        else:
            place(fr,st,1010,cy-10,lt,0.05,3,gt)
            if lines[0].startswith("หน้า"): put(fr,scl("host",0.62),1560,cy+120,6,gt)
    elif kind=="bigword":
        u,dy=slide(lt,0.05)
        if u>0.05:
            text_c(d,1010,300+dy,sc[1],190,fill=INK,stroke=10,sc=WHITE,maxw=1500)
            d.line((620,560,620+780*ease((lt-0.4)/0.5),560),fill=STAMP,width=10)
        if lt>0.6: text_c(d,1010,610,sc[2],70,fill=BLUEINK,o=True,maxw=1400)
        put(fr,scl("boate",0.55),1010,800,5,gt)
    elif kind=="stamp":
        top,bot,extra=sc[1],sc[2],sc[3]
        if extra[1]>0: place(fr,polaroid_img(extra[0],None,-4),700,cy,lt,0.05,5,gt)
        if lt>0.35:
            u=min(1,(lt-0.35)/0.18); f=1.8-0.8*ease(u)
            st=stamp_img(top,bot); im=st if f<1.01 else st.resize((int(st.width*f),int(st.height*f)))
            cx=1330 if extra[1]>0 else 1010
            fr.alpha_composite(im,(int(cx-im.width/2),int(cy-im.height/2)))
    elif kind=="ticket":
        place(fr,ticket_img(sc[1],sc[2],sc[3]),1010,cy-20,lt,0.05,4,gt)
        put(fr,scl("boate",0.5),1450,780,4,gt)
    elif kind=="list":
        items=sc[1]
        for j,s in enumerate(items):
            y=290+j*170; st=lt-0.2-j*0.45
            if st>0:
                d.rounded_rectangle((560,y,620,y+60),radius=8,outline=INK,width=6)
                if st>0.25: d.line((570,y+30,588,y+52,640,y-10),fill=GREEN,width=12)
                d.rectangle((690,y+40,690+620*ease(st/0.5),y+70),fill=(255,225,90,150))
                text_c(d,1000,y-14,s,80,fill=INK,o=True,maxw=700)
        put(fr,scl("host",0.62),1580,cy+110,6,gt)
    elif kind=="versus":
        place(fr,polaroid_img("boat","ตลาดบนน้ำ",-4),680,cy,lt,0.05,5,gt)
        place(fr,polaroid_img("temple","ตลาดบนบก",4,TAPE2),1340,cy+20,lt,0.3,5,gt+1)
        if lt>0.7: text_c(d,1010,400,">",200,fill=STAMP,stroke=8,sc=PAGE)
        if lt>0.9: text_c(d,1010,700,"มากกว่า!",70,fill=STAMP,o=True)
    elif kind=="tide":
        img=klong_scene(1180,560,gt,{"boats":["boate"],"speed":20}); frame_scene(fr,img,1010,545,"น้ำขึ้นน้ำลง",0)
        lvl=60*math.sin(gt*1.2); dd=ImageDraw.Draw(fr,"RGBA")
        dd.rectangle((445,600+lvl,1575,795),fill=(50,140,160,90))
        x=1700; y=520+lvl*0.5; d.line((x,y-110,x,y+110),fill=BLUEINK,width=12)
        d.polygon([(x-36,y-90),(x+36,y-90),(x,y-150)],fill=BLUEINK); d.polygon([(x-36,y+90),(x+36,y+90),(x,y+150)],fill=BLUEINK)
    elif kind=="barter":
        place(fr,polaroid_img("veg_pol" if False else "fish","ปลา",-4),640,cy,lt,0.05,5,gt)
        place(fr,polaroid_img("banana","ผลไม้",4,TAPE2),1380,cy,lt,0.3,5,gt+1)
        if lt>0.6:
            doodle_arrow(d,860,420,1160,420,BLUEINK,9); doodle_arrow(d,1160,720,860,720,BLUEINK,9)
            text_c(d,1010,520,"แลก!",90,fill=STAMP,o=True)
    elif kind=="shrink":
        p=ease(lt/1.6); s=int(140-50*p)
        text_c(d,1010,330,"ตลาด … … … น้ำ" if p<0.5 else "ตลาดน้ำ",s+40,fill=INK,stroke=8,sc=WHITE,maxw=1400)
        if lt>0.5: doodle_arrow(d,700,620,1300,620,STAMP,10)
        if lt>1.0: text_c(d,1010,680,"ย่อให้สั้น เรียกง่าย",64,fill=BLUEINK,o=True)
    elif kind=="medal":
        place(fr,polaroid_img("horse","ถนนเจริญกรุง",-4),700,cy,lt,0.05,5,gt)
        if lt>0.4:
            r=170; cx=1340
            d.polygon([(cx-70,cy+40),(cx-120,cy+260),(cx-20,cy+200)],fill=STAMP); d.polygon([(cx+70,cy+40),(cx+120,cy+260),(cx+20,cy+200)],fill=STAMP)
            d.ellipse((cx-r,cy-r-40,cx+r,cy+r-40),fill=(250,205,70),outline=WOODD,width=8)
            text_c(d,cx,cy-150,"No.1",80,fill=WOODD); text_c(d,cx,cy-50,sc[2],38,fill=WOODD,maxw=300)
            text_c(d,cx,cy+250,sc[1],46,fill=BLUEINK,o=True,maxw=520)
    elif kind=="clock":
        cx,cyy,r=760,cy,220; d.ellipse((cx-r,cyy-r,cx+r,cyy+r),fill=WHITE,outline=INK,width=10)
        d.pieslice((cx-r+16,cyy-r+16,cx+r-16,cyy+r-16),-90+210,-90+270,fill=(255,225,110))
        for k in range(12): a=k*math.pi/6; d.line((cx+r*0.82*math.cos(a),cyy+r*0.82*math.sin(a),cx+r*0.93*math.cos(a),cyy+r*0.93*math.sin(a)),fill=INK,width=8)
        hh=7+2*ease(lt/2.5); a1=(hh/12)*2*math.pi-math.pi/2; a2=(hh%1)*2*math.pi-math.pi/2
        d.line((cx,cyy,cx+r*0.5*math.cos(a1),cyy+r*0.5*math.sin(a1)),fill=INK,width=16); d.line((cx,cyy,cx+r*0.75*math.cos(a2),cyy+r*0.75*math.sin(a2)),fill=STAMP,width=8)
        place(fr,sticky_img(["07:00–09:00","คึกคักที่สุด","เรือแน่นคลอง!"],YEL,560,-3,80),1380,cy,lt,0.3,3,gt)
    elif kind=="notebook":
        p=ease(lt/0.8); bx=1010
        d.rectangle((bx-420,250,bx+420,850),fill=(120,60,50),outline=BLK,width=6)
        d.rectangle((bx-400,270,bx+400,830),fill=(140,75,60))
        w=int(380*(1-p))
        d.rectangle((bx,280,bx+390,820),fill=PAGE,outline=BLK,width=3); d.rectangle((bx-390,280,bx,820),fill=PAGE,outline=BLK,width=3)
        for y in range(330,820,40): d.line((bx-380,y,bx-20,y),fill=RULE,width=2); d.line((bx+20,y,bx+380,y),fill=RULE,width=2)
        if w>4: d.rectangle((bx-w,262,bx,838),fill=(150,80,62),outline=BLK,width=4)
        if p>0.95:
            text_c(d,bx-200,350,"บันทึก",64,fill=INK,o=True); text_c(d,bx-200,440,"ตลาดน้ำ",80,fill=STAMP,o=True)
            put(fr,scl("boat",0.6),bx+200,520,4,gt)
        put(fr,scl("host",0.62),1620,cy+120,6,gt)
    elif kind=="collage":
        place(fr,polaroid_img("boat","ภาพวาด",-6),560,cy,lt,0.05,5,gt)
        place(fr,ticket_img("ตลาดน้ำ","ตั๋วเรือ",(240,120,90),6).resize((480,232)),1040,cy-120,lt,0.4,4,gt+1)
        mim=map_scene(420,300,3,"bkk"); place(fr,shadowed(rot(mim,-3),8,8,80),1050,cy+180,lt,0.8,4,gt+2)
        place(fr,sticky_img(["เรื่องเล่า","ที่ไม่เคยรู้"],PINK,380,4,60),1520,cy,lt,1.2,4,gt+3)
    elif kind=="postcard":
        p=Image.new("RGBA",(1100,640),(255,252,240,255)); dd=ImageDraw.Draw(p)
        k=klong_scene(620,520,gt,{"boats":["boat","boatn"],"speed":25,"bf":0.45}); p.alpha_composite(k,(30,60))
        dd.line((690,60,690,580),fill=(200,190,170),width=3); text_c(dd,880,70,"POSTCARD",52,fill=STAMP)
        for y in (250,330,410,490): dd.line((720,y,1060,y),fill=(190,180,160),width=3)
        text_c(dd,890,200,"สวัสดีจาก",44,fill=BLUEINK,o=True); text_c(dd,890,270,"ตลาดน้ำ!",60,fill=BLUEINK,o=True)
        dd.rectangle((960,120,1060,220),outline=STAMP,width=5); text_c(dd,1010,145,"TH",44,fill=STAMP)
        fr.alpha_composite(shadowed(p,10,10,90),(1010-570,545-340))
        tape(d,520,230,-30); tape(d,1500,230,30)
    elif kind=="host":
        put(fr,scl("host",1.15),720,cy+20,8,gt)
        if lt>0.2:
            f=font(78,True); w=tw(d,sc[1],f); x=900; y=270
            d.rounded_rectangle((x,y,x+w+80,y+130),radius=45,fill=WHITE,outline=INK,width=6); d.polygon([(x+50,y+125),(x+10,y+200),(x+130,y+125)],fill=WHITE,outline=INK)
            d.text((x+40,y+16),sc[1],font=f,fill=INK)
        put(fr,scl("boat",0.55),1400,720,5,gt)
    elif kind=="recap":
        n,txt,s=sc[1],sc[2],sc[3]
        for j in range(1,6):  # mini pages row
            x=380+(j-1)*300; done=j<n or (j==n and lt>0.3)
            d.rectangle((x-120,240,x+120,420),fill=(YEL,PINK,MINT,SKY,YEL)[j-1] if done else (235,228,210),outline=INK,width=4)
            text_c(d,x,300,f"หน้า {j}",48,fill=INK)
            if done and j<n: d.line((x-60,380,x-20,405,x+60,345),fill=GREEN,width=10)
        pim=polaroid_img(s,txt,(-4 if n%2 else 4)); pk=("rs",n)
        if pk not in _cache: f=min(1.0,440/pim.height); _cache[pk]=pim.resize((int(pim.width*f),int(pim.height*f)),Image.LANCZOS)
        place(fr,_cache[pk],1010,670,lt,0.15,4,gt)
        scribble_circle(d,380+(n-1)*300,330,150,110,ease((lt-0.2)/0.5))
    elif kind=="comment":
        put(fr,scl("host",0.9),560,cy+60,8,gt)
        for j,(s,col) in enumerate((("ชอบตลาดน้ำ ดำเนินสะดวก!",YEL),("อัมพวาตอนเย็นสุดๆ",PINK),("อยากฟังเรื่อง…ต่อ",MINT))):
            if lt>0.2+j*0.5:
                y=260+j*190; d.rounded_rectangle((900,y,1720,y+140),radius=24,fill=col,outline=INK,width=4)
                d.ellipse((925,y+30,1005,y+110),fill=(200,200,210),outline=INK,width=3)
                text_c(d,1340,y+40,s,54,fill=INK,o=True,maxw=660)
    elif kind=="subscribe":
        put(fr,scl("host",0.95),560,cy+40,8,gt)
        p=min(1,lt/0.4); s=1+0.06*math.sin(gt*5)
        bw,bh=int(640*s*p),int(150*s*p)
        if bw>10:
            d.rounded_rectangle((1240-bw/2,330-bh/2,1240+bw/2,330+bh/2),radius=30,fill=STAMP,outline=WHITE,width=6)
            if p>0.9: text_c(d,1240,285,"กดติดตาม",86,fill=WHITE)
        if lt>0.5:
            st=stamp_img("บ่าวอ้น","อินดี้",STAMP,8); fr.alpha_composite(st,(1240-st.width//2,440))
    else:
        raise ValueError(kind)

def find_block(gt):
    for b in blocks:
        if b[1]<=gt<b[1]+b[2]: return b
    return blocks[-1]

PALETTES=[None,MINT,PINK,YEL,MINT,PINK,SKY]
def title_card(i,lt,gt):
    fr=DESK.copy(); p=ease(lt/0.8)
    off=int((1-p)*1900)
    pg=PAGEBG.crop((0,0,W,H)); fr.paste(pg,(off,0))
    d=ImageDraw.Draw(fr,"RGBA")
    if off>0: d.rectangle((off-30,100,off,906),fill=(60,40,20,120))  # page edge shadow while turning
    if p>0.9:
        name=TIMING[i]["name"]
        lab=("หน้า "+str(i)) if i<NCH-1 else "ปิดสมุด"
        rest=name.split(" ",2)[2] if i<NCH-1 and len(name.split(" ",2))>2 else "ทวนบันทึก"
        q=ease((lt-0.7)/0.5)
        st=sticky_img([lab],PALETTES[i] or YEL,520,-4,130)
        fr.alpha_composite(st,(960-st.width//2,int(250-(1-q)*40)))
        if lt>1.0:
            text_c(d,960,540,rest,110,fill=INK,o=True,maxw=1300)
            d.line((560,725,560+800*ease((lt-1.0)/0.6),725),fill=STAMP,width=10)
        if lt>1.4:
            icon={1:"stilt",2:"vendorp",3:"tram",4:"boat",5:"boatn",6:"host"}.get(i,"boat")
            im=scl(icon,0.5); put(fr,im,1660,800,5,gt)
            put(fr,scl("boate",0.45),330,760,5,gt+1)
    header(ImageDraw.Draw(fr,"RGBA"),i)
    return fr.convert("RGB")

def render(gt):
    kind,bs,bd,i=find_block(gt)
    lt_block=gt-bs
    if kind=="title": return title_card(i,lt_block,gt)
    if kind=="pad":
        fr=PAGEBG.copy(); visual(fr,ImageDraw.Draw(fr,"RGBA"),PLAN[0][0][0],0,gt); header(ImageDraw.Draw(fr,"RGBA"),0); return fr.convert("RGB")
    if kind=="end":
        fr=PAGEBG.copy(); visual(fr,ImageDraw.Draw(fr,"RGBA"),("subscribe",),lt_block+3,gt); header(ImageDraw.Draw(fr,"RGBA"),NCH-1); return fr.convert("RGB")
    segs=TIMING[i]["segs"]; at=lt_block
    k=0
    for j,(a,b,_) in enumerate(segs):
        if at>=a-0.25: k=j
    a=segs[k][0]-0.25 if k>0 else 0
    lt=at-a
    sc,cap=PLAN[i][k]
    fr=PAGEBG.copy(); d=ImageDraw.Draw(fr,"RGBA")
    visual(fr,d,sc,lt,gt)
    d=ImageDraw.Draw(fr,"RGBA")
    header(d,i); caption(d,cap,lt)
    sub=None
    for (sa,sb,s) in segs:
        if sa-0.15<=at<sb+0.1: sub=s
    if sub is None:
        prv=[s for (sa,sb,s) in segs if sb<=at]
        sub=prv[-1] if prv and at<segs[-1][1]+0.3 else None
    subtitle(d,sub)
    return fr.convert("RGB")

def build_audio():
    # soft "page flip" swish on each chapter card (filtered noise burst)
    subprocess.run(["ffmpeg","-y","-loglevel","error","-f","lavfi","-i","anoisesrc=d=0.45:c=pink:a=0.5",
        "-af","highpass=f=900,lowpass=f=5000,afade=t=in:d=0.12,afade=t=out:st=0.15:d=0.3,volume=0.22","-ar","44100","-ac","1",f"{B}/flip.wav"],check=True)
    ins=[]; fl=[]
    for i in range(NCH): ins+=["-i",f"{B}/audio/st{i}.wav"]
    ins+=["-i",f"{B}/flip.wav"]; n=NCH
    for i in range(n): fl.append(f"[{i}]aresample=44100,aformat=channel_layouts=mono,adelay={int(audio_offsets[i]*1000)}[v{i}]")
    titles=[b for b in blocks if b[0]=="title"]
    fl.append(f"[{n}]asplit={len(titles)}"+"".join(f"[c{k}]" for k in range(len(titles))))
    for k,b in enumerate(titles): fl.append(f"[c{k}]adelay={int((b[1]+GAP)*1000)}[d{k}]")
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
    # scrapbook layout: big tilted polaroid of a busy klong left, stacked handwritten title on a sticky note right, red stamp
    im=DESK.copy(); d=ImageDraw.Draw(im,"RGBA")
    k=klong_scene(980,700,3.0,{"boats":["boat","boatn","boatv","boatc"],"speed":30,"bf":0.75,"houses":True})
    p=Image.new("RGBA",(1040,830),(255,255,255,255)); p.alpha_composite(k,(30,30)); pd=ImageDraw.Draw(p)
    text_c(pd,520,745,"บันทึกของบ่าวอ้น",54,fill=BLUEINK,o=True)
    pr=shadowed(rot(p,-5),14,14,110); im.alpha_composite(pr,(-10,90)); tape(d,140,150,-38,240,70); tape(d,900,120,30,240,70)
    st=Image.new("RGBA",(860,700),YEL+(255,)); sd=ImageDraw.Draw(st); sd.rectangle((0,0,860,46),fill=(235,212,100))
    text_c(sd,430,60,"ตลาดน้ำ",190,fill=INK,stroke=0,maxw=800)
    text_c(sd,430,300,"เกือบหายไป",120,fill=STAMP,maxw=800)
    text_c(sd,430,450,"แล้วดังไปทั่วโลก!",92,fill=INK,o=True,maxw=800)
    im.alpha_composite(shadowed(rot(st,4),12,12,110),(1000,170))
    s2=stamp_img("ประวัติ","สมุดบันทึก",STAMP,-14); s2=s2.resize((int(s2.width*0.6),int(s2.height*0.6))); im.alpha_composite(s2,(1610,800))
    tg="บ่าวอ้น อินดี้"; f=font(64); w=tw(d,tg,f)
    d.rounded_rectangle((1080,20,1080+w+80,120),radius=16,fill=(255,250,240),outline=STAMP,width=7); d.text((1120,32),tg,font=f,fill=STAMP)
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
                render(off+min(b-0.1,a+2.2)).resize((640,360)).save(f"{B}/keys/{i}_{k:02d}.jpg",quality=70)
    elif mode=="titles":
        os.makedirs(f"{B}/keys",exist_ok=True)
        for b in blocks:
            if b[0]=="title": render(b[1]+2.5).resize((640,360)).save(f"{B}/keys/t{b[3]}.jpg",quality=70)
    elif mode=="audio": build_audio()
    elif mode=="thumb": thumb(sys.argv[2])
    elif mode=="part":
        idx=int(sys.argv[2]); n=int(sys.argv[3]); N=int(round(TOTAL*FPS))
        chunk=math.ceil(N/n); render_range(idx,idx*chunk,min(N,(idx+1)*chunk))
