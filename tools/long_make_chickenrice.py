import math, subprocess, sys, os, json, random
from PIL import Image, ImageDraw, ImageFont
# Long landscape video: history of khao man kai (Hainanese chicken rice). 1920x1080.
W,H,FPS=1920,1080,25
F="/usr/share/fonts/opentype/tlwg/Loma-Bold.otf"
_fc={}
def font(s):
    s=int(s)
    if s not in _fc: _fc[s]=ImageFont.truetype(F,s,layout_engine=ImageFont.Layout.RAQM)
    return _fc[s]
B="/home/claude/build"
YEL=(255,204,0); NAVY=(18,24,48); RED=(225,45,45); WHITE=(255,255,255); GRN=(60,170,70)
DGRN=(30,110,50); ORG=(245,140,40); BRN=(150,90,50); BLK=(20,20,20); SKIN=(250,225,160); CREAM=(250,246,230)
TOPIC="ประวัติข้าวมันไก่"

TIMING=json.load(open(f"{B}/timing.json"))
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
[("plate","ข้าวมันไก่"),("plate_parts","ข้าวมัน • ไก่ • น้ำจิ้ม"),("plate_q","ต้นตำรับไม่ใช่ไทย?!"),("boiled_q","บ้านเกิด หน้าตาไม่เหมือนกัน"),("map_hainan","เกาะทางใต้ของจีน"),("ship","ข้ามทะเลไปต่างแดน"),("plates3","แต่ละประเทศ ปรับสูตร"),("journey","ย้อนประวัติข้าวมันไก่")],
[("map_hainan","ไหหนาน = ไหหลำ"),("map_china","ใต้สุดของประเทศจีน"),("island_pin","เมืองเหวินชาง"),("hen_star","ไก่เหวินชาง"),("hen_size","ตัวไม่ใหญ่ แต่เนื้อแน่น"),("hen_walk","เลี้ยงแบบปล่อย"),("palm","เลี้ยงด้วยมะพร้าว (หลายแหล่งเล่า)"),("boiled_shine","หนังสีเหลือง มีมันในตัว"),("pot","ไก่ต้มขาว (ไป๋เชียจี)"),("pot_thermo","ต้มในน้ำเกือบเดือด"),("chop_dip","ขิง • กระเทียม • เกลือ"),("ricepot","น้ำต้มไก่ » หุงข้าว"),("plate","ต้นเค้าข้าวมันไก่")],
[("map_q","มาถึงจานเราได้ยังไง?"),("people","การเดินทางของผู้คน"),("calendar","ค.ศ. 1880 – 1940"),("map_route","ล่องเรือลงใต้"),("ship_sea","หนานหยาง = ทะเลใต้"),("mine_rubber","เหมืองดีบุก • สวนยาง"),("map_spread","สิงคโปร์ • ไทย • เวียดนาม • กัมพูชา"),("homesick","คิดถึงบ้าน"),("memory","รสชาติบ้านเกิด"),("hen_search","หาไก่เหวินชางแท้ๆ ยาก"),("market","ใช้ไก่ท้องถิ่น ปรับสูตร")],
[("map_sg","สิงคโปร์ & มาลายา"),("ricepot","ไม่ใช่แค่น้ำซุปไก่"),("ingredients","มันไก่ • ขิง • กระเทียม • ใบเตย"),("rice_shine","\"ข้าวมัน\""),("calendar1920","ทศวรรษ 1920"),("hawker","หาบเร่ข้าวมันไก่"),("riceball","ข้าวปั้นห่อใบตอง"),("shop","ร้านข้าวมันไก่ ปลายทศวรรษ 1940"),("shop_crowd","ดังไปทั่วเมือง"),("plates2","ยอดนิยมในสิงคโปร์ & มาเลเซีย"),("hearts","หลายประเทศรักเมนูนี้"),("map_hainan","ต้นกำเนิด: เกาะไหหนาน")],
[("plate_q","ข้าวมันไก่ไทย ต่างยังไง?"),("ship","มากับชาวจีนอพยพ"),("plate_tongue","ปรับให้ถูกลิ้นคนไทย"),("sauce_big","หัวใจคือ \"น้ำจิ้ม\""),("sauce_sg","สิงคโปร์: ซอสพริก ขิง ซีอิ๊วดำ"),("sauce_th","ไทย: เต้าเจี้ยวเป็นหลัก"),("sauce_mix","ส่วนผสมน้ำจิ้มไทย"),("taste","เปรี้ยว • เค็ม • หวาน • เผ็ด"),("teochew","อิทธิพลจีนแต้จิ๋ว (ข้อสันนิษฐาน)"),("plate_cuc","แตงกวา • ผักชี"),("plate_blood","เลือดไก่ • เครื่องใน"),("soup","น้ำซุปใส + หัวไชเท้า"),("fried","ข้าวมันไก่ทอด"),("cart_shop","รถเข็นริมทาง ถึง ร้านติดแอร์")],
[("plate_secret","เทคนิคที่ซ่อนอยู่"),("pot_thermo","1. ไฟอ่อน น้ำเกือบเดือด"),("boiled_soft","ไม่แห้ง ไม่เหนียว"),("icebowl","2. จุ่มน้ำเย็นจัด"),("jelly","หนังเด้ง มีเจลลี่ใต้หนัง"),("ricepot","3. หุงกับมันไก่ + น้ำซุป"),("rice_shine","หอม ร่วน มันกำลังดี"),("shops3","แต่ละร้าน อร่อยไม่เหมือนกัน"),("globe_star","ดังระดับโลก"),("ranking","50 อาหารที่ดีที่สุดในโลก"),("medal","ปี 2018 รางวัลบิบกูร์มองด์"),("rank15","ปี 2017 อันดับ 15"),("world_plate","เมนูที่ทั้งโลกรู้จัก")],
[("journey","สรุปเส้นทางข้าวมันไก่"),("hen_star","ไก่เหวินชาง เกาะไหหนาน"),("pot","ต้มขาว + ข้าวน้ำซุปไก่"),("ship","ข้ามทะเล กับชาวไหหลำ"),("rice_shine","ข้าวมัน สิงคโปร์ & มาเลเซีย"),("sauce_th","ไทย: น้ำจิ้มเต้าเจี้ยว"),("map_route","การเดินทางนับพันกิโลเมตร"),("vs","ไก่ต้ม VS ไก่ทอด"),("subscribe","กดติดตาม บ่าวอ้น อินดี้")],
]
for i,c in enumerate(TIMING): assert len(PLAN[i])==len(c["segs"]),(i,len(PLAN[i]),len(c["segs"]))

BGS=[((255,190,90),(225,110,40)),((40,140,170),(15,50,90)),((40,110,190),(15,35,90)),((90,160,70),(25,80,40)),((235,120,60),(160,40,40)),((120,70,170),(40,20,80)),((30,140,150),(15,60,80))]
def grad(c1,c2):
    im=Image.new("RGB",(W,H)); d=ImageDraw.Draw(im)
    for y in range(H):
        u=y/H; d.line([(0,y),(W,y)],fill=tuple(int(c1[k]*(1-u)+c2[k]*u) for k in range(3)))
    return im.convert("RGBA")
BGIM=[grad(*c) for c in BGS]

def tw(d,s,f): return d.textlength(s,font=f)
def text_c(d,cx,y,s,size,fill=WHITE,stroke=6,sc=(0,0,0),maxw=1700):
    f=font(size)
    while tw(d,s,f)>maxw and size>20: size-=2; f=font(size)
    w=tw(d,s,f); d.text((cx-w/2,y),s,font=f,fill=fill,stroke_width=stroke,stroke_fill=sc)

def spr(w,h,fn):
    S=2; im=Image.new("RGBA",(w*S,h*S)); d=ImageDraw.Draw(im)
    fn(d,lambda *v:[x*S for x in v],S); return im.resize((w,h),Image.LANCZOS)

# ---------- sprites
def _plate(d,s,S):  # khao man kai plate 520x320
    d.ellipse(s(10,60,510,310),fill=(245,245,250),outline=(120,120,135),width=5*S)
    d.ellipse(s(60,90,460,285),fill=WHITE)
    d.chord(s(90,70,330,270),180,360,fill=CREAM,outline=(200,190,160),width=3*S); d.rectangle(s(90,168,330,232),fill=CREAM)
    d.ellipse(s(90,200,330,262),fill=CREAM)
    rnd=random.Random(7)
    for k in range(45):
        x=rnd.randint(110,310); y=rnd.randint(95,240); d.ellipse(s(x,y,x+12,y+7),fill=(238,232,205))
    for k in range(6):   # chicken slices
        x=230+k*36; y=120+k*12
        d.rounded_rectangle(s(x,y,x+44,y+120),radius=14*S,fill=(252,240,215),outline=(225,190,90),width=6*S)
    for k in range(4):   # cucumber
        x=150+k*45; y=240
        d.ellipse(s(x,y,x+48,y+34),fill=(120,190,80),outline=(50,110,40),width=3*S); d.ellipse(s(x+10,y+7,x+38,y+27),fill=(220,245,190))
    for k in range(5):
        x=330+k*22; y=100+(k%2)*14; d.line(s(x,y,x+14,y-20),fill=(40,140,40),width=5*S); d.ellipse(s(x+8,y-30,x+26,y-14),fill=(60,170,60))
def _sauce(d,s,S):  # 220x150
    d.ellipse(s(10,30,210,140),fill=(240,240,245),outline=(110,110,120),width=4*S)
    d.ellipse(s(30,40,190,105),fill=(140,95,45))
    rnd=random.Random(2)
    for k in range(14):
        x=rnd.randint(45,170); y=rnd.randint(50,92); c=rnd.choice([(220,40,30),(250,230,150),(60,150,60)])
        d.ellipse(s(x,y,x+9,y+7),fill=c)
def _soup(d,s,S):   # 260x170
    d.chord(s(10,10,250,230),0,180,fill=(230,235,245),outline=(110,110,120),width=4*S)
    d.ellipse(s(10,60,250,120),fill=(245,225,170),outline=(110,110,120),width=4*S)
    for k,(x,y) in enumerate([(60,78),(120,88),(170,75),(95,95)]): d.rectangle(s(x,y,x+22,y+16),fill=WHITE,outline=(200,200,190))
    d.ellipse(s(190,80,206,92),fill=(60,160,60))
def _hen(d,s,S):    # 360x380
    d.polygon(s(40,170,10,110,60,140,30,80,90,130),fill=(150,80,40))
    d.ellipse(s(40,110,300,320),fill=(240,215,150),outline=BLK,width=5*S)
    d.ellipse(s(200,30,320,150),fill=(240,215,150),outline=BLK,width=5*S)
    d.polygon(s(230,40,240,5,255,35,270,0,280,38,300,15,298,55),fill=RED,outline=BLK)
    d.polygon(s(315,85,355,100,315,112),fill=ORG,outline=BLK)
    d.ellipse(s(300,108,322,140),fill=RED)
    d.ellipse(s(268,70,288,90),fill=BLK); d.ellipse(s(273,73,280,80),fill=WHITE)
    d.chord(s(90,170,230,280),200,340,fill=(220,185,110),outline=BLK,width=4*S)
    for x in (140,200):
        d.line(s(x,310,x,365),fill=ORG,width=9*S); d.line(s(x,365,x-20,375),fill=ORG,width=7*S); d.line(s(x,365,x+22,375),fill=ORG,width=7*S)
def _boiled(d,s,S): # 380x260 whole boiled chicken
    d.ellipse(s(40,60,340,240),fill=(250,230,160),outline=(200,160,70),width=6*S)
    d.ellipse(s(10,150,110,230),fill=(250,230,160),outline=(200,160,70),width=5*S)
    d.ellipse(s(270,150,370,230),fill=(250,230,160),outline=(200,160,70),width=5*S)
    d.ellipse(s(110,90,220,150),fill=(255,245,200))
def _pot(d,s,S):    # 420x340
    d.rectangle(s(40,90,380,300),fill=(170,175,185),outline=BLK,width=5*S)
    d.ellipse(s(40,260,380,330),fill=(150,155,165),outline=BLK,width=5*S)
    d.ellipse(s(40,60,380,125),fill=(120,170,210),outline=BLK,width=5*S)
    d.rectangle(s(0,110,45,135),fill=(90,90,100)); d.rectangle(s(375,110,420,135),fill=(90,90,100))
def _palm(d,s,S):   # 360x520
    d.line(s(190,510,170,380,185,250,200,140),fill=(140,95,50),width=26*S,joint="curve")
    for a in (-160,-120,-60,-20,-90,200):
        r=math.radians(a); x=200+170*math.cos(r); y=140+110*math.sin(r)+60
        d.line(s(200,140,(200+x)/2,min(140,(140+y)/2)-30,x,y),fill=(40,150,60),width=22*S,joint="curve")
    for x,y in ((175,160),(215,165),(195,185)): d.ellipse(s(x-24,y-24,x+24,y+24),fill=(110,70,30),outline=BLK,width=3*S)
def _ginger(d,s,S): # 220x160
    for x,y,w,h in ((20,60,120,70),(100,30,90,60),(120,80,90,60),(40,20,70,55)):
        d.ellipse(s(x,y,x+w,y+h),fill=(225,190,120),outline=(140,100,50),width=4*S)
def _garlic(d,s,S): # 180x190
    d.ellipse(s(20,50,160,180),fill=(248,244,235),outline=(150,140,130),width=4*S)
    d.polygon(s(80,10,100,10,105,60,75,60),fill=(248,244,235),outline=(150,140,130))
    for x in (60,90,120): d.arc(s(x-40,60,x+40,180),250,290,fill=(200,190,180),width=3*S)
def _pandan(d,s,S): # 240x260
    for k,a in enumerate((-30,-12,5,22,38)):
        r=math.radians(a-90); x=120+230*math.cos(r); y=250+230*math.sin(r)
        d.line(s(120,250,x,y),fill=(30,140+k*10,50),width=24*S)
def _ricepot(d,s,S): # 420x320
    d.rounded_rectangle(s(40,80,380,300),radius=40*S,fill=(235,235,240),outline=BLK,width=5*S)
    d.ellipse(s(40,50,380,130),fill=(250,248,235),outline=BLK,width=5*S)
    rnd=random.Random(4)
    for k in range(40):
        x=rnd.randint(80,330); y=rnd.randint(70,112); d.ellipse(s(x,y,x+12,y+7),fill=(240,225,170))
    d.rectangle(s(150,170,270,210),fill=(255,190,60),outline=BLK,width=3*S)
def _riceball(d,s,S): # 300x240
    d.polygon(s(10,200,150,40,290,200,150,235),fill=(60,150,60),outline=(20,80,20))
    d.line(s(150,40,150,235),fill=(30,110,40),width=4*S)
    d.ellipse(s(80,70,220,190),fill=CREAM,outline=(200,190,160),width=4*S)
def _hawker(d,s,S): # 520x420
    d.line(s(20,140,500,140),fill=(150,100,50),width=12*S)
    for x in (70,450):
        d.line(s(x,140,x-40,260),fill=BLK,width=3*S); d.line(s(x,140,x+40,260),fill=BLK,width=3*S)
        d.rounded_rectangle(s(x-60,255,x+60,340),radius=18*S,fill=(200,160,90),outline=BLK,width=4*S)
        for y in (275,300,320): d.line(s(x-55,y,x+55,y),fill=(160,120,60),width=3*S)
    d.ellipse(s(225,10,295,80),fill=(230,190,150),outline=BLK,width=3*S)
    d.polygon(s(200,30,320,30,260,-10),fill=(220,200,120),outline=BLK)
    d.rounded_rectangle(s(215,85,305,250),radius=25*S,fill=(240,240,240),outline=BLK,width=3*S)
    d.rectangle(s(225,245,252,400),fill=(50,60,110)); d.rectangle(s(268,245,295,400),fill=(50,60,110))
def _shop(d,s,S):   # 640x460
    d.rectangle(s(30,120,610,440),fill=(250,240,220),outline=BLK,width=5*S)
    d.rectangle(s(20,20,620,110),fill=RED,outline=BLK,width=5*S)
    for k in range(8): d.polygon(s(30+k*73,110,103+k*73,110,103+k*73,160,30+k*73,160),fill=[WHITE,(60,140,80)][k%2],outline=BLK)
    d.rectangle(s(80,200,300,440),fill=(150,210,240),outline=BLK,width=4*S)
    d.rectangle(s(360,200,560,320),fill=(150,210,240),outline=BLK,width=4*S)
    for x in (400,460,520):
        d.line(s(x,210,x,240),fill=BLK,width=2*S); d.ellipse(s(x-22,238,x+22,295),fill=(250,230,160),outline=(200,160,70),width=3*S)
def _cart(d,s,S):   # 520x420
    d.rectangle(s(40,170,480,330),fill=(240,150,40),outline=BLK,width=5*S)
    d.rectangle(s(70,40,450,170),fill=(200,230,250),outline=BLK,width=5*S)
    for x in (130,210,290,370):
        d.line(s(x,45,x,75),fill=BLK,width=3*S); d.ellipse(s(x-26,72,x+26,140),fill=(250,230,160),outline=(200,160,70),width=3*S)
    for x in (120,400): d.ellipse(s(x-50,300,x+50,400),fill=BLK); d.ellipse(s(x-20,330,x+20,370),fill=(190,190,190))
    d.line(s(480,200,515,140),fill=BLK,width=8*S)
def _fried(d,s,S):  # 360x220
    rnd=random.Random(9)
    for k in range(6):
        x=30+k*50; y=40+(k%2)*30
        d.rounded_rectangle(s(x,y,x+90,y+130),radius=30*S,fill=(200,120,40),outline=(120,60,20),width=4*S)
        for j in range(8):
            xx=x+rnd.randint(10,75); yy=y+rnd.randint(10,115); d.ellipse(s(xx,yy,xx+12,yy+9),fill=(230,160,70))
def _person(d,s,S,col=(60,90,180)):
    d.ellipse(s(40,0,110,70),fill=(230,190,150),outline=BLK,width=3*S)
    d.rounded_rectangle(s(25,75,125,230),radius=30*S,fill=col,outline=BLK,width=3*S)
    d.rectangle(s(40,225,65,330),fill=(50,50,60)); d.rectangle(s(85,225,110,330),fill=(50,50,60))
def _ship(d,s,S):
    d.polygon(s(20,260,420,260,370,330,70,330),fill=(120,70,40),outline=BLK)
    d.rectangle(s(205,40,220,262),fill=(90,50,30))
    d.polygon(s(225,50,380,230,225,230),fill=(250,245,230),outline=BLK)
    d.polygon(s(200,70,60,230,200,230),fill=(240,235,215),outline=BLK)
    d.polygon(s(220,40,280,55,220,70),fill=RED)
def _trophy(d,s,S):
    d.chord(s(60,20,340,300),0,180,fill=(250,200,40),outline=BLK,width=5*S)
    d.rectangle(s(60,20,340,160),fill=(250,200,40),outline=BLK,width=5*S)
    d.arc(s(10,40,110,180),90,270,fill=(250,200,40),width=18*S); d.arc(s(290,40,390,180),270,90,fill=(250,200,40),width=18*S)
    d.rectangle(s(180,290,220,350),fill=(220,170,30)); d.rounded_rectangle(s(110,350,290,400),radius=10*S,fill=(120,70,30),outline=BLK,width=4*S)
def _rubber(d,s,S): # 260x420
    d.rectangle(s(110,150,150,410),fill=(130,90,55),outline=BLK,width=3*S)
    d.ellipse(s(20,10,240,200),fill=(50,140,60),outline=BLK,width=4*S)
    d.line(s(112,260,148,280),fill=WHITE,width=4*S); d.rounded_rectangle(s(140,285,180,330),radius=6*S,fill=(240,240,235),outline=BLK,width=2*S)
def _mine(d,s,S):   # 320x300
    d.polygon(s(10,290,160,60,310,290),fill=(140,130,120),outline=BLK)
    for x,y in ((120,200),(180,230),(150,150)): d.ellipse(s(x-15,y-10,x+15,y+10),fill=(200,205,215))
    d.line(s(200,120,300,30),fill=(140,95,50),width=10*S); d.arc(s(240,0,340,80),180,300,fill=(90,90,100),width=12*S)

SP={}
SP["plate"]=spr(520,320,_plate); SP["sauce"]=spr(220,150,_sauce); SP["soup"]=spr(260,170,_soup); SP["hen"]=spr(360,380,_hen)
SP["boiled"]=spr(380,260,_boiled); SP["pot"]=spr(420,340,_pot); SP["palm"]=spr(360,520,_palm); SP["ginger"]=spr(220,160,_ginger)
SP["garlic"]=spr(180,190,_garlic); SP["pandan"]=spr(240,260,_pandan); SP["ricepot"]=spr(420,320,_ricepot); SP["riceball"]=spr(300,240,_riceball)
SP["hawker"]=spr(520,420,_hawker); SP["shop"]=spr(640,460,_shop); SP["cart"]=spr(520,420,_cart); SP["fried"]=spr(360,220,_fried)
SP["ship"]=spr(440,340,_ship); SP["trophy"]=spr(400,410,_trophy); SP["rubber"]=spr(260,420,_rubber); SP["mine"]=spr(320,300,_mine)
SP["person"]=[spr(150,335,lambda d,s,S,c=c:_person(d,s,S,c)) for c in [(60,90,180),(200,60,60),(60,150,80),(220,160,40)]]
def scl(n,f=0.6): im=SP[n]; return im.resize((int(im.width*f),int(im.height*f)),Image.LANCZOS)
SM={k:scl(k) for k in ["plate","hen","boiled","pot","sauce","ricepot","ship","fried","soup"]}

def put(fr,im,cx,cy,bob=0.0,t=0):
    y=cy+bob*math.sin(t*2.2)
    fr.alpha_composite(im,(int(cx-im.width/2),int(y-im.height/2)))
def pop(t,start=0.0,dur=0.35):
    u=(t-start)/dur
    if u<=0: return 0
    if u>=1: return 1
    return u+0.3*math.sin(u*math.pi)
def bubble(fr,cx,cy,r,txt,size,col,scale=1):
    if scale<=0: return
    rr=int(r*scale); d=ImageDraw.Draw(fr)
    d.ellipse((cx-rr,cy-rr,cx+rr,cy+rr),fill=col,outline=BLK,width=6)
    f=font(max(10,size*scale)); w=tw(d,txt,f)
    d.text((cx-w/2,cy-size*scale*0.72),txt,font=f,fill=WHITE,stroke_width=4,stroke_fill=BLK)
def label(fr,cx,cy,txt,size=44,bg=NAVY,fg=WHITE):
    d=ImageDraw.Draw(fr); f=font(size); w=tw(d,txt,f)
    d.rounded_rectangle((cx-w/2-22,cy-size*0.55-10,cx+w/2+22,cy+size*0.75+6),radius=18,fill=bg)
    d.text((cx-w/2,cy-size*0.62),txt,font=f,fill=fg)
def waves(d,t,y=700):
    d.rectangle((0,y,W,880),fill=(30,90,170))
    for k in range(3):
        yy=y+20+k*45; off=(t*60*(k+1))%160
        for x in range(-160,W+160,160):
            d.arc((x-off,yy-20,x-off+160,yy+20),200,340,fill=(140,200,240),width=5)
def steam(d,x,y,t,n=3,sp=80):
    for k in range(n):
        xx=x-sp*(n-1)/2+k*sp
        pts=[(xx+15*math.sin(t*2+j*0.6+k),y-j*12) for j in range(10)]
        d.line(pts,fill=(255,255,255),width=5)
def heart(d,x,y,r,col):
    d.ellipse((x-r,y-r,x,y),fill=col); d.ellipse((x,y-r,x+r,y),fill=col); d.polygon([(x-r,y-r/2),(x+r,y-r/2),(x,y+r)],fill=col)
def sparkle(d,cx,cy,rx,ry,t,n=10):
    for k in range(n):
        a=t*0.6+k*2*math.pi/n; x=cx+rx*math.cos(a); y=cy+ry*math.sin(a)
        d.regular_polygon((x,y,22),4,rotation=45+t*60,fill=YEL)
def thought(fr,d,cx,cy,t):
    for k,(dx,dy,r) in enumerate([(-170,180,14),(-130,140,22)]): d.ellipse((cx+dx-r,cy+dy-r,cx+dx+r,cy+dy+r),fill=WHITE,outline=BLK,width=3)
    d.ellipse((cx-200,cy-130,cx+200,cy+120),fill=WHITE,outline=BLK,width=5)

# ---------- map of the region (y 230-880)
SEA=(60,140,210); LAND=(110,180,90); LAND2=(90,160,80)
CHINA=[(250,230),(1750,230),(1750,330),(1500,360),(1330,390),(1150,400),(1000,380),(860,350),(700,360),(560,330),(250,340)]
INDO=[(560,330),(700,360),(860,350),(1000,380),(1060,440),(1090,520),(1050,620),(980,690),(930,720),(900,680),(860,620),(820,600),(790,640),(760,720),(770,800),(800,850),(830,880),(790,880),(740,830),(720,760),(740,660),(720,560),(640,480),(560,430)]
HAINAN=(1210,500,75,50)
PTS={"ไหหนาน":(1210,500),"ไทย":(770,520),"เวียดนาม":(1010,560),"กัมพูชา":(900,610),"มลายู":(770,770),"สิงคโปร์":(815,870),"จีน":(1050,280)}
def mapbase(d,t,hl=None):
    d.rectangle((0,220,W,890),fill=SEA)
    for k in range(6):
        y=600+k*45; off=(t*30*(k%3+1))%200
        for x in range(-200,W+200,200): d.arc((x-off+1000,y-12,x-off+1100,y+12),200,340,fill=(130,190,240),width=3)
    d.polygon(CHINA,fill=LAND2 if hl!="china" else (YEL if int(t*3)%2 else LAND2),outline=BLK)
    d.polygon(INDO,fill=LAND,outline=BLK)
    x,y,rx,ry=HAINAN
    d.ellipse((x-rx,y-ry,x+rx,y+ry),fill=(YEL if (hl=="hainan" and int(t*3)%2==0) else LAND),outline=BLK,width=3)
def mlabel(d,name,dx=20,dy=-18,size=34):
    x,y=PTS[name]; d.text((x+dx,y+dy),name,font=font(size),fill=WHITE,stroke_width=4,stroke_fill=BLK)
def dot(d,x,y,r,col=RED):
    d.ellipse((x-r,y-r,x+r,y+r),fill=col,outline=WHITE,width=3)
def route(d,a,b,p,bend=-120,col=YEL):
    (x1,y1),(x2,y2)=a,b; N=40; pts=[]
    for k in range(int(N*p)+1):
        u=k/N; pts.append((x1+(x2-x1)*u+bend*math.sin(u*math.pi)*0.4, y1+(y2-y1)*u+bend*math.sin(u*math.pi)*0.3))
    for k in range(0,len(pts)-1,2): d.line(pts[k]+pts[k+1],fill=col,width=8)
    return pts[-1]

def visual(fr,d,key,lt,gt):
    cx=960
    if key=="plate": put(fr,SP["plate"],cx,560,10,gt); steam(d,cx,390,gt)
    elif key=="plate_parts":
        put(fr,SP["plate"],cx-120,560,8,gt); put(fr,SP["sauce"],cx+330,640,6,gt+1)
        for k,(x,y,n) in enumerate([(cx-260,330,"ข้าวมัน"),(cx+60,330,"ไก่"),(cx+330,480,"น้ำจิ้ม")]):
            if pop(lt,0.3+k*0.5): label(fr,x,y,n,44,bg=RED)
    elif key=="plate_q": put(fr,SP["plate"],cx-160,560,10,gt); bubble(fr,cx+340,420,110,"?",150,RED,pop(lt,0.5))
    elif key=="boiled_q":
        put(fr,SP["boiled"],cx-250,540,8,gt); put(fr,SM["ricepot"],cx+250,560,8,gt+1)
        bubble(fr,cx,330,70,"?",100,RED,pop(lt,0.6)); label(fr,cx-250,760,"ไก่ต้ม",40); label(fr,cx+250,760,"ข้าว",40)
    elif key=="map_hainan":
        mapbase(d,gt,"hainan"); mlabel(d,"ไหหนาน",115,-30,44); mlabel(d,"จีน",0,0,48)
        r=60+10*math.sin(gt*4); x,y=PTS["ไหหนาน"]; d.ellipse((x-r-40,y-r,x+r+40,y+r),outline=RED,width=6)
    elif key=="map_china":
        mapbase(d,gt,"china"); mlabel(d,"จีน",0,0,54); mlabel(d,"ไหหนาน",80,-30,40)
        x,y=PTS["ไหหนาน"]; a=pop(lt,0.3)
        if a: d.line((x,300,x,y-60),fill=RED,width=8); d.polygon([(x-20,y-70),(x+20,y-70),(x,y-50)],fill=RED)
    elif key=="island_pin":
        d.ellipse((cx-520,300,cx+520,840),fill=LAND,outline=BLK,width=5)
        for k in range(6):
            a=k*1.05; x=cx+380*math.cos(a); y=570+220*math.sin(a); put(fr,scl("palm",0.25),x,y)
        b=pop(lt,0.3); py=420-30*abs(math.sin(gt*3))
        if b:
            d.ellipse((cx+120-30,py-30,cx+120+30,py+30),fill=RED,outline=WHITE,width=5); d.polygon([(cx+95,py+15),(cx+145,py+15),(cx+120,py+70)],fill=RED)
            label(fr,cx+120,py-80,"เหวินชาง",48,bg=RED)
        text_c(d,cx-200,620,"เกาะไหหนาน",60,fill=WHITE)
    elif key=="hen_star":
        put(fr,SP["hen"],cx,540,10,gt); sparkle(d,cx,540,360,250,gt)
        if pop(lt,0.3): label(fr,cx,800,"ไก่เหวินชาง",52,bg=RED)
    elif key=="hen_size":
        put(fr,SP["hen"],cx-250,560,8,gt)
        d.rounded_rectangle((cx+120,420,cx+520,520),radius=20,fill=WHITE,outline=BLK,width=4)
        d.text((cx+150,430),"ตัวเล็ก",font=font(56),fill=NAVY)
        w=int(min(1,lt/1.5)*340); d.rounded_rectangle((cx+140,560,cx+140+max(20,w),620),radius=20,fill=ORG,outline=BLK,width=3)
        d.text((cx+150,640),"เนื้อแน่น",font=font(56),fill=WHITE,stroke_width=4,stroke_fill=BLK)
    elif key=="hen_walk":
        d.rectangle((0,700,W,890),fill=(120,180,80))
        for k in range(8): d.line((k*260+((gt*30)%260),720,k*260+((gt*30)%260)+30,690),fill=(60,130,50),width=6)
        x=200+((lt*160)%1500); put(fr,SM["hen"],x,620,abs(15*math.sin(gt*6)),0)
        put(fr,scl("hen",0.4),(x+700)%1900,660,abs(10*math.sin(gt*6+1)),0)
        put(fr,scl("palm",0.6),1700,520)
    elif key=="palm":
        put(fr,SP["palm"],cx-350,520,0,gt); put(fr,SM["hen"],cx+250,600,abs(12*math.sin(gt*5)),0)
        y=300+min(1,lt/1.2)*360; d.ellipse((cx-60-24,y-24,cx-60+24,y+24),fill=(110,70,30),outline=BLK,width=3)
        if lt>1.2: d.ellipse((cx+60,620,cx+130,660),fill=WHITE,outline=BLK,width=3)
    elif key=="boiled_shine": put(fr,SP["boiled"],cx,540,8,gt); sparkle(d,cx,540,330,200,gt)
    elif key=="pot":
        put(fr,SP["pot"],cx,600,0,gt); put(fr,SM["boiled"],cx,440+8*math.sin(gt*2),0,0); steam(d,cx,370,gt,4,90)
        for k in range(8):
            x=cx-150+((k*41+int(gt*60))%300); y=470-((gt*40+k*20)%40); d.ellipse((x,y,x+16,y+16),outline=WHITE,width=3)
    elif key=="pot_thermo":
        put(fr,SP["pot"],cx-200,600,0,gt); steam(d,cx-200,410,gt,3,70)
        tx=cx+300; d.rounded_rectangle((tx-30,300,tx+30,700),radius=30,fill=WHITE,outline=BLK,width=5)
        lvl=min(1,lt/1.5)*0.85; d.rectangle((tx-14,680-int(360*lvl),tx+14,690),fill=RED); d.ellipse((tx-45,660,tx+45,750),fill=RED,outline=BLK,width=5)
        d.line((tx+40,370,tx+90,370),fill=BLK,width=5); d.text((tx+100,340),"เดือด",font=font(40),fill=WHITE,stroke_width=4,stroke_fill=BLK)
        if lt>1.0: d.text((tx+100,400),"« เกือบเดือด",font=font(40),fill=YEL,stroke_width=4,stroke_fill=BLK)
    elif key=="chop_dip":
        put(fr,SM["plate"],cx-350,560,6,gt); put(fr,SP["ginger"],cx+40,520,8,gt+1); put(fr,SP["garlic"],cx+300,520,8,gt+2)
        d.ellipse((cx+470,470,cx+620,600),fill=WHITE,outline=BLK,width=4)
        for k in range(20): x=cx+500+(k*37)%90; y=500+(k*23)%70; d.rectangle((x,y,x+6,y+6),fill=(200,200,210))
        for k,(x,n) in enumerate([(cx+40,"ขิง"),(cx+300,"กระเทียม"),(cx+545,"เกลือ")]):
            if pop(lt,0.3+k*0.5): label(fr,x,720,n,40,bg=RED)
    elif key=="ricepot":
        put(fr,SP["ricepot"],cx+220,580,0,gt); steam(d,cx+220,420,gt)
        put(fr,SM["pot"],cx-380,600,0,gt)
        p=min(1,lt/1.5); x=cx-230+p*250
        d.line((cx-230,520,x,520),fill=YEL,width=10); d.polygon([(x,500),(x+30,520),(x,540)],fill=YEL)
    elif key=="journey":
        icons=[scl("hen",0.45),SM["ship"].resize((200,155)),scl("ricepot",0.45),scl("plate",0.45)]
        names=["ไหหนาน","ข้ามทะเล","ข้าวมัน","ไทย"]
        for k,im in enumerate(icons):
            x=360+k*400
            if pop(lt,0.3+k*0.5): put(fr,im,x,520,6,gt+k); text_c(d,x,680,names[k],44)
            if k<3 and lt>0.6+k*0.5:
                d.line((x+120,520,x+280,520),fill=YEL,width=10); d.polygon([(x+280,500),(x+310,520),(x+280,540)],fill=YEL)
    elif key=="plates3":
        for k,(x,n) in enumerate([(cx-560,"ไหหนาน"),(cx,"สิงคโปร์"),(cx+560,"ไทย")]):
            if pop(lt,0.2+k*0.45):
                put(fr,SM["plate"] if k else SM["boiled"],x,560,8,gt+k)
                if k==2: put(fr,scl("sauce",0.6),x+170,620)
                label(fr,x,760,n,44,bg=[NAVY,RED,DGRN][k])
    elif key in("ship","ship_sea"):
        waves(d,gt); x=250+((lt*140)%1400); put(fr,SP["ship"],x,560,8,gt)
        if key=="ship_sea": pass
        else:
            for k in range(3): put(fr,scl("person",0.0) if False else SP["person"][k].resize((60,134)),x-60+k*60,470)
    elif key=="map_q":
        mapbase(d,gt); mlabel(d,"ไหหนาน",80,-30); mlabel(d,"ไทย",-40,-20,44)
        put(fr,scl("hen",0.3),PTS["ไหหนาน"][0],PTS["ไหหนาน"][1]-90,6,gt); bubble(fr,1000,450,60,"?",90,RED,pop(lt,0.4))
    elif key=="people":
        d.rectangle((0,780,W,880),fill=(70,70,80))
        for k in range(4):
            x=(150+k*260+lt*110)%1900; put(fr,SP["person"][k],x,630,6*abs(math.sin(gt*4+k)),0)
        label(fr,1550,380,"ทะเลใต้ »",48)
    elif key in("calendar","calendar1920"):
        d.rounded_rectangle((cx-300,280,cx+300,820),radius=30,fill=WHITE,outline=BLK,width=6)
        d.rounded_rectangle((cx-300,280,cx+300,400),radius=30,fill=RED); d.rectangle((cx-300,360,cx+300,400),fill=RED)
        for x in (cx-180,cx+180): d.rounded_rectangle((x-15,250,x+15,320),radius=10,fill=(90,90,100))
        if key=="calendar":
            y0=int(1880+min(1,lt/2.0)*60); text_c(d,cx,300,"ค.ศ.",60,stroke=0)
            text_c(d,cx,470,f"1880",110,fill=NAVY,stroke=0); text_c(d,cx,620,f"– {y0}",110,fill=RED,stroke=0)
        else:
            text_c(d,cx,300,"ทศวรรษ",60,stroke=0); text_c(d,cx,500,"1920s",150,fill=NAVY,stroke=0)
    elif key in("map_route","map_spread","map_sg"):
        mapbase(d,gt); mlabel(d,"ไหหนาน",80,-30)
        a=PTS["ไหหนาน"]; tg=PTS["สิงคโปร์"]
        if key=="map_route":
            p=min(1,lt/2.5); e=route(d,a,tg,p,-200); put(fr,scl("ship",0.3),e[0],e[1]-20,4,gt)
            mlabel(d,"สิงคโปร์",30,-20)
        elif key=="map_spread":
            for k,n in enumerate(["สิงคโปร์","ไทย","เวียดนาม","กัมพูชา"]):
                p=min(1,max(0,(lt-k*0.5)/1.2))
                if p>0:
                    route(d,a,PTS[n],p,[-200,-120,40,-60][k])
                    if p>=1: dot(d,*PTS[n],12,YEL); mlabel(d,n,-60 if n=="ไทย" else 20,-60 if n=="ไทย" else -20)
        else:
            dot(d,*tg,14+4*math.sin(gt*5)); mlabel(d,"สิงคโปร์",30,-20); mlabel(d,"มลายู",-170,-20,40)
            r=110+10*math.sin(gt*3); d.ellipse((790-r,780-r*1.2,790+r,780+r*0.8),outline=RED,width=6)
    elif key=="mine_rubber":
        d.rectangle((0,720,W,890),fill=(140,110,70))
        put(fr,SP["mine"],cx-420,580,0,gt)
        for k in range(3): put(fr,SP["rubber"],cx+200+k*230,520,0,gt)
        put(fr,SP["person"][1],cx-150+40*math.sin(gt),640,4*abs(math.sin(gt*4)),0)
        label(fr,cx-420,350,"เหมืองดีบุก",44,bg=NAVY); label(fr,cx+430,280,"สวนยาง",44,bg=DGRN)
    elif key=="homesick":
        put(fr,SP["person"][0],cx-300,620,4,gt); thought(fr,d,cx+150,420,gt)
        put(fr,scl("palm",0.35),cx+80,400); put(fr,scl("hen",0.3),cx+230,440,6,gt)
        for k in range(3): heart(d,cx-300+40*math.sin(gt+k*2),380-((gt*60+k*60)%180),22,RED)
    elif key=="memory":
        put(fr,SP["person"][2],cx-300,620,4,gt); thought(fr,d,cx+150,420,gt)
        put(fr,scl("boiled",0.6),cx+150,420,6,gt); steam(d,cx+150,330,gt,3,50)
    elif key=="hen_search":
        put(fr,SM["hen"],cx+300+60*math.sin(gt*0.8),560,6,gt)
        x,y=cx-150+140*math.sin(gt*1.3),520+60*math.cos(gt*1.7)
        d.ellipse((x-110,y-110,x+110,y+110),outline=BLK,width=16); d.ellipse((x-110,y-110,x+110,y+110),outline=WHITE,width=8)
        d.line((x+75,y+75,x+190,y+190),fill=BLK,width=26)
        bubble(fr,cx+500,330,60,"?",90,RED,pop(lt,0.5))
    elif key=="market":
        d.rectangle((cx-560,640,cx+560,780),fill=(150,90,40),outline=BLK,width=5)
        for k in range(8): d.polygon([(cx-600+k*150,300),(cx-450+k*150,300),(cx-450+k*150,380),(cx-600+k*150,380)],fill=[RED,WHITE][k%2])
        for k in range(3): put(fr,scl("hen",0.4),cx-330+k*330,560,abs(8*math.sin(gt*4+k)),0)
        label(fr,cx,440,"ไก่ท้องถิ่น",48,bg=DGRN)
    elif key=="ingredients":
        items=[(SM["pot"],"มันไก่"),(SP["ginger"],"ขิง"),(SP["garlic"],"กระเทียม"),(SP["pandan"],"ใบเตย")]
        for k,(im,n) in enumerate(items):
            x=330+k*420
            if pop(lt,0.2+k*0.45): put(fr,im,x,520,8,gt+k); label(fr,x,740,n,44,bg=RED)
    elif key=="rice_shine":
        put(fr,SP["ricepot"],cx,560,6,gt); sparkle(d,cx,520,360,230,gt); steam(d,cx,400,gt)
    elif key=="hawker":
        d.rectangle((0,760,W,880),fill=(150,130,110))
        x=200+((lt*120)%1500); put(fr,SP["hawker"],x,560,abs(8*math.sin(gt*5)),0)
        for k in range(4): put(fr,scl("shop",0.35),200+k*500,300)
    elif key=="riceball":
        for k in range(3): put(fr,SP["riceball"],cx-420+k*420,540,10,gt+k)
        if pop(lt,0.5): label(fr,cx,780,"ข้าวปั้น + ใบตอง",44,bg=DGRN)
    elif key=="shop": put(fr,SP["shop"],cx,550,0,gt); text_c(d,cx,315,"ข้าวมันไก่",56,fill=WHITE)
    elif key=="shop_crowd":
        put(fr,SP["shop"],cx,520,0,gt); text_c(d,cx,285,"ข้าวมันไก่",56,fill=WHITE)
        for k in range(6): put(fr,SP["person"][k%4].resize((100,223)),cx-500+k*200+20*math.sin(gt+k),770,6*abs(math.sin(gt*3+k)),0)
    elif key=="plates2":
        for k,(x,n) in enumerate([(cx-330,"สิงคโปร์"),(cx+330,"มาเลเซีย")]):
            if pop(lt,0.2+k*0.5): put(fr,SM["plate"],x,560,8,gt+k); label(fr,x,760,n,44,bg=[RED,NAVY][k])
    elif key=="hearts":
        put(fr,SP["plate"],cx,580,8,gt)
        for k in range(9): heart(d,250+k*180+30*math.sin(gt+k),850-((gt*90+k*110)%560),30,RED)
    elif key=="plate_tongue":
        put(fr,SP["plate"],cx-200,560,8,gt); put(fr,SP["sauce"],cx+260,640,6,gt+1)
        d.ellipse((cx+330,330,cx+530,470),fill=(230,120,120),outline=BLK,width=5); d.line((cx+430,350,cx+430,420),fill=(190,80,80),width=6)
        bubble(fr,cx+430,300,40,"!",60,RED,pop(lt,0.4))
    elif key=="sauce_big":
        im=scl("sauce",2.2); put(fr,im,cx,560,8,gt); sparkle(d,cx,560,440,240,gt)
    elif key=="sauce_sg":
        put(fr,scl("sauce",1.3),cx-300,560,6,gt); label(fr,cx-300,380,"สิงคโปร์",48,bg=RED)
        for k,n in enumerate(["ซอสพริก","ขิง","ซีอิ๊วดำ"]):
            if pop(lt,0.4+k*0.5): label(fr,cx+300,430+k*110,n,46)
        if lt>2: label(fr,cx-300,760,"รสค่อนข้างนุ่ม",40,bg=DGRN)
    elif key=="sauce_th":
        put(fr,scl("sauce",1.5),cx,560,6,gt); label(fr,cx,370,"ไทย",52,bg=DGRN)
        if pop(lt,0.4): label(fr,cx,760,"เต้าเจี้ยว",56,bg=RED)
    elif key=="sauce_mix":
        put(fr,scl("sauce",1.2),cx,600,6,gt)
        names=["เต้าเจี้ยว","ซีอิ๊วดำ","ขิง","กระเทียม","พริก","น้ำส้มสายชู","น้ำตาล"]
        for k,n in enumerate(names):
            a=-math.pi+k*math.pi/6; x=cx+560*math.cos(a); y=600+330*math.sin(a)
            if pop(lt,0.2+k*0.3): label(fr,x,y,n,38,bg=[RED,NAVY,DGRN][k%3])
    elif key=="taste":
        r=260; cy=560; rot=gt*20
        cols=[(250,220,60),(80,140,220),(240,130,180),(230,60,50)]; ns=["เปรี้ยว","เค็ม","หวาน","เผ็ด"]
        for k in range(4): d.pieslice((cx-r,cy-r,cx+r,cy+r),rot+k*90,rot+k*90+90,fill=cols[k],outline=BLK,width=4)
        for k in range(4):
            a=math.radians(rot+k*90+45); x=cx+r*0.6*math.cos(a); y=cy+r*0.6*math.sin(a)
            f=font(44); w=tw(d,ns[k],f); d.text((x-w/2,y-30),ns[k],font=f,fill=WHITE,stroke_width=4,stroke_fill=BLK)
        d.ellipse((cx-60,cy-60,cx+60,cy+60),fill=WHITE,outline=BLK,width=4)
    elif key=="teochew":
        put(fr,SP["person"][3],cx-330,600,4,gt); put(fr,scl("sauce",1.2),cx+250,600,6,gt)
        label(fr,cx-330,370,"จีนแต้จิ๋ว",44,bg=RED)
        if lt>0.5: d.line((cx-200,600,cx+80,600),fill=YEL,width=10); d.polygon([(cx+80,580),(cx+110,600),(cx+80,620)],fill=YEL)
        bubble(fr,cx+420,380,55,"?",80,NAVY,pop(lt,0.8))
    elif key=="plate_cuc":
        put(fr,SP["plate"],cx,560,8,gt)
        for k in range(5):
            x=cx-480+k*240 if k!=2 else None
            if x is None: continue
            y=340+20*math.sin(gt*2+k); d.ellipse((x-45,y-32,x+45,y+32),fill=(120,190,80),outline=(50,110,40),width=4); d.ellipse((x-28,y-18,x+28,y+18),fill=(220,245,190))
    elif key=="plate_blood":
        put(fr,SP["plate"],cx-200,560,8,gt)
        for k in range(4): d.rounded_rectangle((cx+260+(k%2)*90,470+(k//2)*90,cx+340+(k%2)*90,540+(k//2)*90),radius=10,fill=(110,35,40),outline=BLK,width=3)
        label(fr,cx+350,720,"เลือดไก่",40,bg=RED)
    elif key=="soup": put(fr,scl("soup",1.8),cx,600,6,gt); steam(d,cx,420,gt,4,80)
    elif key=="fried":
        put(fr,scl("fried",1.5),cx,520,8,gt); sparkle(d,cx,520,380,220,gt,8)
        if pop(lt,0.4): label(fr,cx,780,"ไก่ทอดกรอบ",48,bg=RED)
    elif key=="cart_shop":
        d.rectangle((0,760,W,880),fill=(90,90,100))
        put(fr,SP["cart"],cx-420,560,0,gt); put(fr,SP["shop"],cx+360,530,0,gt)
        for k in range(3):
            y=380+k*40; x=cx+600+30*math.sin(gt*2+k); d.arc((x-40,y-20,x+40,y+20),200,340,fill=(180,230,255),width=6)
        label(fr,cx+360,800,"ร้านติดแอร์",40,bg=NAVY); label(fr,cx-420,820,"รถเข็น",40,bg=RED)
    elif key=="plate_secret":
        put(fr,SP["plate"],cx,580,8,gt)
        for k in range(3): bubble(fr,cx-450+k*450,330,50,"?",70,[RED,NAVY,DGRN][k],pop(lt,0.3+k*0.4))
    elif key=="boiled_soft":
        s=1+0.06*math.sin(gt*6); im=scl("boiled",1.2*s); put(fr,im,cx,560)
        if pop(lt,0.4): label(fr,cx-330,330,"ไม่แห้ง",44,bg=DGRN)
        if pop(lt,0.9): label(fr,cx+330,330,"ไม่เหนียว",44,bg=DGRN)
    elif key=="icebowl":
        d.chord((cx-360,360,cx+360,860),0,180,fill=(200,220,240),outline=BLK,width=6); d.ellipse((cx-360,560,cx+360,660),fill=(150,200,240),outline=BLK,width=5)
        y=380+min(1,lt/1.2)*190; put(fr,scl("boiled",0.8),cx,y)
        for k in range(6):
            x=cx-280+k*110; yy=595+8*math.sin(gt*3+k); d.rectangle((x,yy-25,x+55,yy+25),fill=(235,248,255),outline=(120,160,200),width=3)
    elif key=="jelly":
        put(fr,SP["boiled"],cx-300,560,4,gt)
        d.rounded_rectangle((cx+60,380,cx+560,720),radius=30,fill=WHITE,outline=BLK,width=5)
        d.rectangle((cx+100,430,cx+520,480),fill=(245,215,120)); d.rectangle((cx+100,480,cx+520,520),fill=(250,240,200,255))
        g=int(6*math.sin(gt*8)); d.rectangle((cx+100,520,cx+520,660),fill=(252,245,230))
        d.text((cx+530-tw(d,"หนัง",font(32)),395),"หนัง",font=font(32),fill=NAVY)
        d.text((cx+110,525+g),"เจลลี่",font=font(36),fill=(200,140,40))
    elif key=="shops3":
        for k in range(3):
            put(fr,scl("shop",0.5),cx-560+k*560,520,0,gt); bubble(fr,cx-560+k*560,760,48,["A","B","C"][k],56,[RED,NAVY,DGRN][k],pop(lt,0.3+k*0.4))
    elif key=="globe_star":
        r=290; cy=550
        d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=(40,110,200),outline=WHITE,width=6)
        for k,(dx,dy,w,h) in enumerate([(-200,-150,180,160),(30,-200,200,120),(60,-30,150,200),(-170,40,120,180)]):
            ox=int(((gt*40)+dx+300)%600)-300
            if abs(ox)<r-60: d.ellipse((cx+ox-w//2,cy+dy,cx+ox+w//2,cy+dy+h),fill=(90,180,90))
        for k in range(8):
            a=gt*0.8+k*math.pi/4; x=cx+(r+60)*math.cos(a); y=cy+(r+60)*math.sin(a)
            d.regular_polygon((x,y,22),5,rotation=gt*90,fill=YEL,outline=BLK)
        put(fr,scl("plate",0.5),cx,cy+20,6,gt)
    elif key=="ranking":
        d.rounded_rectangle((cx-440,260,cx+440,840),radius=24,fill=WHITE,outline=BLK,width=6)
        text_c(d,cx,280,"50 อาหารที่ดีที่สุดในโลก",46,fill=NAVY,stroke=0)
        for k in range(6):
            y=370+k*72; hl=(k==3)
            g=int(4*abs(math.sin(gt*4))) if hl else 0
            d.rounded_rectangle((cx-400-g,y-g,cx+400+g,y+56+g),radius=12,fill=YEL if hl else (230,230,235))
            d.text((cx-370,y+4),f"{k+1}",font=font(40),fill=NAVY)
            d.text((cx-300,y+4),"ข้าวมันไก่ไหหลำ" if hl else "•••••••",font=font(40),fill=NAVY)
    elif key=="medal":
        put(fr,SP["trophy"],cx-300,540,8,gt)
        d.rounded_rectangle((cx+20,380,cx+600,700),radius=30,fill=WHITE,outline=BLK,width=6)
        text_c(d,cx+310,410,"ปี 2018",64,fill=RED,stroke=0); text_c(d,cx+310,510,"บิบกูร์มองด์",64,fill=NAVY,stroke=0)
        text_c(d,cx+310,610,"ย่านประตูน้ำ",44,fill=(90,90,100),stroke=0)
    elif key=="rank15":
        put(fr,SP["plate"],cx-330,580,8,gt)
        s=pop(lt,0.3)
        if s:
            r=int(150*min(s,1.1)); d.ellipse((cx+300-r,520-r,cx+300+r,520+r),fill=RED,outline=WHITE,width=8)
            text_c(d,cx+300,520-int(r*0.55),"#15",int(110*min(s,1.1)),fill=WHITE,stroke=4)
        if lt>0.8: label(fr,cx+300,760,"อาหารไทยที่คนญี่ปุ่นชอบ",40)
    elif key=="world_plate":
        put(fr,SP["plate"],cx,600,8,gt)
        for k in range(12):
            a=gt*0.5+k*math.pi/6; x=cx+520*math.cos(a); y=560+260*math.sin(a)
            heart(d,x,y,24,RED) if k%2 else d.regular_polygon((x,y,24),5,rotation=gt*80,fill=YEL,outline=BLK)
    elif key=="vs":
        put(fr,SM["boiled"],cx-430,560,8,gt); put(fr,SP["fried"],cx+430,560,8,gt+1)
        s=pop(lt,0.3)
        if s: bubble(fr,cx,540,int(110*min(s,1.1)),"VS",90,RED)
        label(fr,cx-430,780,"ไก่ต้ม",48,bg=NAVY); label(fr,cx+430,780,"ไก่ทอด",48,bg=ORG)
    elif key=="subscribe":
        s=pop(lt,0.3)
        if s>0.15:
            bw,bh=int(720*min(s,1.1)),int(180*min(s,1.1))
            d.rounded_rectangle((cx-bw//2,460-bh//2,cx+bw//2,460+bh//2),radius=bh//2,fill=RED,outline=WHITE,width=8)
            f=font(int(96*min(s,1.1))); w=tw(d,"กดติดตาม",f); d.text((cx-w/2,460-int(66*min(s,1.1))),"กดติดตาม",font=f,fill=WHITE)
        text_c(d,cx,620,"บ่าวอ้น อินดี้",110,fill=YEL)
        put(fr,SM["plate"],300,560,10,gt); put(fr,SM["hen"],1620,560,10,gt+1)
    else:
        raise ValueError(key)

def bgdeco(fr,d,i,gt):
    rnd=random.Random(i)
    for k in range(10):
        x=(rnd.randint(0,W)+gt*rnd.randint(8,25))%(W+200)-100; y=rnd.randint(140,880)+20*math.sin(gt*0.5+k)
        r=rnd.randint(20,60); d.ellipse((x-r,y-r,x+r,y+r),outline=(255,255,255,60),width=4)

def header(d,chap):
    f=font(40); s=TOPIC
    t2=TIMING[chap]["name"] if chap>0 else ""
    full=s+("  |  "+t2 if t2 else "")
    w=tw(d,full,f)
    d.rounded_rectangle((36,28,36+w+60,100),radius=34,fill=NAVY)
    d.text((66,38),s,font=f,fill=YEL)
    if t2: d.text((66+tw(d,s+"  ",f),38),"|  "+t2,font=f,fill=WHITE)
    f2=font(38); tag="บ่าวอ้น อินดี้"; w2=tw(d,tag,f2)
    d.rounded_rectangle((W-w2-90,28,W-36,100),radius=34,fill=RED)
    d.text((W-w2-63,40),tag,font=f2,fill=WHITE)

def caption(d,txt,lt):
    s=min(1,lt/0.25)
    size=66; f=font(size)
    while tw(d,txt,f)>1600: size-=2; f=font(size)
    w=tw(d,txt,f); y=128-(1-s)*30
    d.text(((W-w)/2,y),txt,font=f,fill=YEL,stroke_width=7,stroke_fill=BLK)

def subtitle(d,s):
    if not s: return
    size=50; f=font(size)
    while tw(d,s,f)>1700: size-=2; f=font(size)
    w=tw(d,s,f)
    d.rounded_rectangle(((W-w)/2-34,928,(W+w)/2+34,928+size+46),radius=22,fill=(0,0,0,185))
    d.text(((W-w)/2,940),s,font=f,fill=WHITE,stroke_width=3,stroke_fill=BLK)

def find_block(gt):
    for b in blocks:
        if b[1]<=gt<b[1]+b[2]: return b
    return blocks[-1]

def render(gt):
    kind,bs,bd,i=find_block(gt)
    lt_block=gt-bs
    fr=BGIM[i].copy(); ov=Image.new("RGBA",(W,H)); od=ImageDraw.Draw(ov)
    bgdeco(ov,od,i,gt); fr.alpha_composite(ov)
    d=ImageDraw.Draw(fr)
    if kind in("title","pad"):
        if kind=="pad":
            caption(d,"ข้าวมันไก่",1); put(fr,SP["plate"],960,560,10,gt)
        else:
            p=pop(lt_block,0.2,0.5)
            if p:
                text_c(d,960,290,f"บทที่ {i}",int(80*min(p,1.1)),fill=WHITE)
                text_c(d,960,410,TIMING[i]["name"],int(110*min(p,1.1)),fill=YEL,stroke=8)
            put(fr,SM["hen"],380,740,10,gt); put(fr,SM["sauce"],1540,760,10,gt+1); put(fr,SM["plate"],960,760,6,gt+2)
        header(d,i if kind=="title" else 0)
        return fr.convert("RGB")
    if kind=="end":
        visual(fr,d,"subscribe",lt_block+3,gt); header(d,6)
        return fr.convert("RGB")
    segs=TIMING[i]["segs"]; at=lt_block
    k=0
    for j,(a,b,_) in enumerate(segs):
        if at>=a-0.25: k=j
    a=segs[k][0]-0.25 if k>0 else 0
    lt=at-a
    key,cap=PLAN[i][k]
    ov2=Image.new("RGBA",(W,H)); d2=ImageDraw.Draw(ov2)
    visual(ov2,d2,key,lt,gt)
    fr.alpha_composite(ov2)
    d=ImageDraw.Draw(fr)
    caption(d,cap,lt); header(d,i)
    sub=None
    for (sa,sb,s) in segs:
        if sa-0.15<=at<sb+0.1: sub=s
    if sub is None:
        prev=[s for (sa,sb,s) in segs if sb<=at]
        sub=prev[-1] if prev and at<segs[-1][1]+0.3 else None
    subtitle(d,sub)
    return fr.convert("RGB")

def build_audio():
    subprocess.run(["ffmpeg","-y","-loglevel","error","-f","lavfi","-i","sine=frequency=880:duration=0.6","-f","lavfi","-i","sine=frequency=1320:duration=0.6",
        "-filter_complex","[0]afade=t=out:st=0.05:d=0.55,volume=0.18[a];[1]adelay=180,afade=t=out:st=0.2:d=0.6,volume=0.12[b];[a][b]amix=2:normalize=0","-ar","44100","-ac","1",f"{B}/chime.wav"],check=True)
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
    fl.append("".join(f"[v{i}]" for i in range(n))+"".join(f"[d{k}]" for k in range(len(titles)))+f"amix={n+len(titles)}:normalize=0,apad,atrim=0:{TOTAL:.3f}[out]")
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
    im=grad((255,190,60),(220,60,40)).copy(); d=ImageDraw.Draw(im)
    put(im,scl("plate",1.6),1380,640); steam(d,1380,330,1.0,4,110)
    put(im,scl("hen",0.6),980,900)
    text_c(d,620,130,"ข้าวมันไก่",200,fill=YEL,stroke=9,maxw=1150)
    text_c(d,620,420,"มาจากไหน?",150,fill=WHITE,stroke=8,maxw=1150)
    d.rounded_rectangle((180,640,1060,760),radius=40,fill=RED,outline=WHITE,width=6)
    text_c(d,620,655,"จากเกาะไหหลำ ถึงไทย",72,stroke=0,maxw=840)
    f2=font(54); tag="บ่าวอ้น อินดี้"; w2=tw(d,tag,f2)
    d.rounded_rectangle((W-w2-110,40,W-40,130),radius=40,fill=NAVY); d.text((W-w2-75,52),tag,font=f2,fill=WHITE)
    im.convert("RGB").resize((1280,720),Image.LANCZOS).save(path,quality=90)

if __name__=="__main__":
    mode=sys.argv[1]
    if mode=="info": print("TOTAL",TOTAL,audio_offsets)
    elif mode=="stills":
        for x in sys.argv[2:]: render(float(x)).save(f"{B}/still_{x}.jpg",quality=85)
    elif mode=="keys":   # render one still per visual key (mid of each line)
        os.makedirs(f"{B}/keys",exist_ok=True)
        for i,c in enumerate(TIMING):
            off=[b for b in blocks if b[0]=="chap" and b[3]==i][0][1]
            for k,(a,b,_) in enumerate(c["segs"]):
                if sys.argv[2:] and str(i) not in sys.argv[2:]: continue
                render(off+(a+b)/2).resize((960,540)).save(f"{B}/keys/{i}_{k:02d}.jpg",quality=70)
    elif mode=="audio": build_audio()
    elif mode=="thumb": thumb(sys.argv[2])
    elif mode=="part":
        idx=int(sys.argv[2]); n=int(sys.argv[3]); N=int(round(TOTAL*FPS))
        chunk=math.ceil(N/n); render_range(idx,idx*chunk,min(N,(idx+1)*chunk))
