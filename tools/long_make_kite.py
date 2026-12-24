import math, subprocess, sys, os, json, random
from PIL import Image, ImageDraw, ImageFont
# Long landscape video: "5 เรื่องที่คุณไม่รู้เกี่ยวกับว่าวไทย" — Top-5 countdown style. 1920x1080.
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
TOPIC="5 เรื่องลับ ว่าวไทย"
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
[("sky","ฟ้าเต็มไปด้วยว่าว"),("kid_run","วิ่ง ลากสายป่าน"),("toy_q","แค่ของเล่น?"),("franklin","เครื่องมือนักวิทยาศาสตร์"),("rice_wind","ดูลม ทายฤดูทำนา"),("battle","กีฬาต่อสู้กลางอากาศ"),("sound","ว่าวส่งเสียงได้!"),("host","บ่าวอ้นพานับถอยหลัง"),("count5","TOP 5 เรื่องว่าวไทย"),("count_go","เริ่มที่อันดับ 5")],
[("rankcard","อันดับ 5"),("map_china","ว่าวเกิดที่จีน"),("scroll450","ราว 450 ปีก่อน ค.ศ."),("woodbird","นกไม้ของม่อจื๊อ"),("debate","นับเป็นว่าวไหม?"),("scroll200","บันทึกเก่าสุด ~200 ปีก่อน ค.ศ."),("leafkite","ใบไม้ • ต้นอ้อ"),("century13","ศตวรรษที่ 13"),("map_spread","จีน » เกาหลี • อินเดีย • ตะวันออกกลาง"),("marco","ค.ศ. 1295 มาร์โค โปโล"),("lab","ว่าว = เครื่องมือวิทยาศาสตร์"),("weather","ค.ศ. 1749 วัดสภาพอากาศ"),("franklin","ค.ศ. 1752 แฟรงคลิน"),("plane","จากว่าว สู่เครื่องบิน")],
[("rankcard","อันดับ 4"),("books","วรรณคดี • เอกสารเก่า"),("scroll_old","โคลงยุคอยุธยาตอนต้น"),("ship","บันทึกชาวต่างชาติ"),("ship1687","ลาลูแบร์ ค.ศ. 1687"),("night","ว่าวลอยทุกคืน 2 เดือน"),("relay","ผลัดเวรถือสายป่าน"),("rice_field","ว่าวกับการเกษตร"),("rice_wind","วัดแรงลม หลังฤดูฝน"),("water","น้ำลดเร็ว หรือ ช้า?"),("harvest","เมื่อไหร่จะเก็บเกี่ยว"),("word_mon","\"ว่าว\" มาจากภาษามอญ?"),("word_cold","คำคล้ายกัน = หนาว"),("winter_kite","เล่นว่าวหน้าหนาว")],
[("rankcard","อันดับ 3"),("winter_kite","อดีต: หน้าหนาว"),("months_old","พ.ย. – ก.พ."),("wind_north","ลมหนาวจากทางเหนือ"),("city","ทุกวันนี้ ในกรุงเทพฯ"),("months_new","มี.ค. – มิ.ย."),("wind_south","ลมใต้ = \"ลมว่าว\""),("summer_sun","หน้าร้อน ลมใต้ดีที่สุด"),("float","ลอยค้างบนฟ้า"),("calendar2","แข่งต่อเนื่อง ~2 เดือน"),("afternoon","ทุกบ่าย มี.ค. – เม.ย."),("field","ท้องสนามหลวง"),("sky","ฟ้าเต็มไปด้วยว่าว"),("summer_sun","หน้าร้อนมาแล้ว!")],
[("rankcard","อันดับ 2"),("two_types","ว่าวไทย 2 แบบ"),("flat","ว่าวแผง"),("figures","ว่าวภาพ: นก • งู • เต่า"),("bow","แอก = ไม้ไผ่ดัดโค้ง"),("bow_strip","แผ่นหวาย / ใบลาน"),("vibrate","ลมพัด » สั่น » เสียง"),("duiduy","ว่าวดุ๊ยดุ่ย"),("evening","นิยมชักยามเย็น"),("buffalo","ว่าวควาย ภาคใต้"),("buffalo_race","สตูล • สงขลา ~300 ตัว/ปี"),("matchbox","จุฬาจิ๋ว ในกล่องไม้ขีด"),("tuktuk","ว่าวตุ๊กตุ๊ก พ.ศ. 2526"),("creative","ความคิดสร้างสรรค์")],
[("rankcard","อันดับ 1"),("chula","ว่าวจุฬา ดาว 5 แฉก"),("chula_frame","ไม้ไผ่สีสุก 5 ซี่ + กระดาษสา"),("chula_size","สูง ~2.5 ม. กว้าง ~1.9 ม."),("team20","ทีมจุฬา 20 คน"),("pakpao","ว่าวปักเป้า ข้าวหลามตัด"),("pakpao_size","ยาว ~88 ซม."),("team4","ทีมปักเป้า 4 คน ว่องไว"),("vs2","จุฬา VS ปักเป้า 2 ทีม"),("couple","จุฬา=ชาย ปักเป้า=หญิง"),("field_rope","สนามแบ่ง 2 แดน"),("champa","อาวุธลับ \"จำปา\""),("lasso","ปักเป้าคล้องจุฬา"),("drag_win","ลากลงแดนตัวเอง = ชนะ"),("timer90","~90 นาที • 2 ยก")],
[("recap0","สรุป TOP 5"),("recap5","5 • เกิดที่จีน"),("recap4","4 • บันทึกสยามโบราณ"),("recap3","3 • ลมว่าว"),("recap2","2 • ว่าวมีเสียง"),("recap1","1 • ศึกจุฬา-ปักเป้า"),("trio","ประวัติศาสตร์ • วิทยาศาสตร์ • วัฒนธรรม"),("kid_run","ลองไปชักว่าวกัน!"),("comment","คอมเมนต์บอกบ่าวอ้น"),("subscribe","กดติดตาม บ่าวอ้น อินดี้")],
]
for i,c in enumerate(TIMING): assert len(PLAN[i])==len(c["segs"]),(i,len(PLAN[i]),len(c["segs"]))

# sky palettes per chapter (top,bottom) — countdown show look
BGS=[((70,150,235),(170,220,250)),((20,120,130),(90,200,190)),((110,70,40),(215,165,100)),((235,110,60),(250,200,110)),((70,40,130),(190,110,190)),((150,20,50),(240,90,80)),((15,25,70),(50,80,160))]
ACC=[MAG,LIME,GOLD,CYAN,LIME,GOLD,MAG]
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
def star_pts(cx,cy,R,r,rot=-90):
    p=[]
    for k in range(10):
        a=math.radians(rot+k*36); rr=R if k%2==0 else r; p+= [cx+rr*math.cos(a),cy+rr*math.sin(a)]
    return p
def _chula(d,s,S,col=(230,60,60),col2=(250,220,80)):  # 400x420 five-point star kite
    P=star_pts(200,215,195,95)
    d.polygon(s(*P),fill=col,outline=BLK)
    P2=star_pts(200,215,110,55); d.polygon(s(*P2),fill=col2)
    for k in range(5):
        a=math.radians(-90+k*72); d.line(s(200,215,200+190*math.cos(a),215+190*math.sin(a)),fill=(120,80,30),width=4*S)
    d.line(s(200,20,200,410),fill=(120,80,30),width=6*S)
def _diamond(d,s,S,col=(60,120,230),tail=True,col2=WHITE):  # 260x420 pakpao/e-lum
    d.polygon(s(130,10,250,150,130,290,10,150),fill=col,outline=BLK)
    d.polygon(s(130,60,200,150,130,240,60,150),fill=col2)
    d.line(s(130,10,130,290),fill=(110,70,30),width=4*S); d.arc(s(10,90,250,230),200,340,fill=(110,70,30),width=4*S)
    if tail:
        pts=[]
        for k in range(14): pts+= [130+18*math.sin(k*0.9),290+k*9]
        d.line(s(*pts),fill=col,width=10*S)
def _elum(d,s,S,col=(250,180,40)):  # 260x300 with tassels
    d.polygon(s(130,10,250,140,130,290,10,140),fill=col,outline=BLK); d.line(s(130,10,130,290),fill=(110,70,30),width=4*S)
    d.line(s(10,140,250,140),fill=(110,70,30),width=4*S)
    for x,dx in ((10,-1),(250,1)):
        for k in range(4): d.line(s(x,140,x+dx*(10+k*6),190+k*8),fill=(230,60,60),width=3*S)
def _person(d,s,S,col=(60,90,180),hair=BLK):  # 150x335
    d.ellipse(s(40,0,110,70),fill=SKIN,outline=BLK,width=3*S); d.chord(s(38,-4,112,50),180,360,fill=hair)
    d.rounded_rectangle(s(25,75,125,230),radius=30*S,fill=col,outline=BLK,width=3*S)
    d.rectangle(s(40,225,65,330),fill=(50,50,60)); d.rectangle(s(85,225,110,330),fill=(50,50,60))
def _bird(d,s,S,col=(170,120,70)):  # 360x220 wooden bird
    d.polygon(s(20,120,180,60,340,110,190,150),fill=col,outline=BLK)
    d.polygon(s(150,95,90,10,230,90),fill=(200,150,90),outline=BLK); d.polygon(s(150,120,110,200,240,125),fill=(150,100,60),outline=BLK)
    d.ellipse(s(300,95,316,111),fill=BLK); d.polygon(s(338,105,360,112,338,118),fill=GOLD,outline=BLK)
    for x in (80,140,200,260): d.line(s(x,115,x+10,135),fill=(110,70,40),width=2*S)
def _snake(d,s,S):  # 520x220 snake kite
    pts=[]
    for k in range(30): pts+= [40+k*15, 120+50*math.sin(k*0.45)]
    d.line(s(*pts),fill=(60,170,80),width=36*S,joint="curve"); d.line(s(*pts),fill=(250,220,80),width=10*S)
    d.ellipse(s(10,70,90,160),fill=(60,170,80),outline=BLK,width=3*S); d.ellipse(s(30,95,44,109),fill=WHITE); d.ellipse(s(34,99,42,107),fill=BLK)
def _turtle(d,s,S):  # 320x300
    for x,y in ((40,60),(250,60),(40,220),(250,220)): d.ellipse(s(x,y,x+60,y+45),fill=(110,170,90),outline=BLK,width=3*S)
    d.ellipse(s(130,10,190,70),fill=(110,170,90),outline=BLK,width=3*S)
    d.ellipse(s(50,50,270,270),fill=(60,130,70),outline=BLK,width=5*S)
    d.regular_polygon(s(160,160,50),6,fill=(120,180,90),outline=BLK)
    for a in range(6):
        r=math.radians(a*60); d.line(s(160+50*math.cos(r),160+50*math.sin(r),160+105*math.cos(r),160+105*math.sin(r)),fill=BLK,width=3*S)
def _buffalo(d,s,S):  # 380x300 buffalo-head kite (crescent)
    d.chord(s(20,40,360,300),200,340,fill=(80,70,70),outline=BLK,width=5*S)
    d.pieslice(s(60,0,320,280),20,160,fill=(90,80,80),outline=BLK,width=5*S)
    d.arc(s(30,50,350,240),200,340,fill=BAMBOO,width=10*S)
    d.ellipse(s(150,140,230,220),fill=(230,60,60),outline=BLK,width=3*S)
def _bow(d,s,S):  # 400x200 aek
    d.arc(s(10,20,390,340),200,340,fill=BAMBOO,width=16*S); d.line(s(30,120,370,120),fill=(240,230,190),width=10*S)
    d.line(s(30,120,370,120),fill=(140,110,60),width=2*S)
def _ship(d,s,S):
    d.polygon(s(20,260,420,260,370,330,70,330),fill=(120,70,40),outline=BLK)
    d.rectangle(s(205,40,220,262),fill=(90,50,30)); d.rectangle(s(120,90,135,262),fill=(90,50,30))
    d.polygon(s(225,50,370,230,225,230),fill=(250,245,230),outline=BLK); d.polygon(s(137,90,60,230,137,230),fill=(240,235,215),outline=BLK)
    d.rectangle(s(222,30,270,55),fill=(40,60,170)); d.rectangle(s(238,30,254,55),fill=WHITE)
def _scroll(d,s,S):  # 520x320
    d.rectangle(s(50,40,470,280),fill=(240,220,170),outline=(120,80,40),width=4*S)
    for x in (30,470): d.rounded_rectangle(s(x,20,x+22,300),radius=10*S,fill=(150,90,40),outline=BLK,width=3*S)
    for y in range(80,260,36): d.line(s(90,y,430,y),fill=(170,130,80),width=4*S)
def _book(d,s,S,col=(150,40,50)):  # 300x220
    d.rounded_rectangle(s(10,30,290,210),radius=10*S,fill=col,outline=BLK,width=4*S)
    d.rectangle(s(30,40,280,195),fill=(245,235,210)); d.line(s(150,40,150,195),fill=(150,140,120),width=3*S)
    for y in range(60,190,22): d.line(s(45,y,135,y),fill=(170,160,140),width=3*S); d.line(s(165,y,265,y),fill=(170,160,140),width=3*S)
def _rice(d,s,S):  # 180x300 rice plant
    for k,a in enumerate((-25,-10,5,20)):
        r=math.radians(a-90); d.line(s(90,300,90+220*math.cos(r),300+220*math.sin(r)),fill=(80,170,60),width=8*S)
    for k in range(7):
        d.ellipse(s(110+k*6,80+k*18,128+k*6,98+k*18),fill=GOLD,outline=(160,120,30))
def _sun(d,s,S):
    for k in range(12):
        a=math.radians(k*30); d.line(s(150+100*math.cos(a),150+100*math.sin(a),150+145*math.cos(a),150+145*math.sin(a)),fill=GOLD,width=12*S)
    d.ellipse(s(65,65,235,235),fill=(255,215,60),outline=(240,150,30),width=6*S)
def _cloud(d,s,S):
    for x,y,r in ((70,70,50),(130,50,60),(190,75,45),(110,90,50)): d.ellipse(s(x-r,y-r,x+r,y+r),fill=(255,255,255,235))
def _tuktuk(d,s,S):  # 420x300
    d.rounded_rectangle(s(30,60,360,230),radius=30*S,fill=(40,120,220),outline=BLK,width=5*S)
    d.rectangle(s(20,40,370,80),fill=(240,200,40),outline=BLK,width=4*S)
    d.rectangle(s(70,95,200,170),fill=(190,230,250),outline=BLK,width=3*S); d.polygon(s(360,120,410,170,410,230,360,230),fill=(40,120,220),outline=BLK)
    for x in (90,320): d.ellipse(s(x-40,200,x+40,280),fill=BLK); d.ellipse(s(x-16,224,x+16,256),fill=(190,190,190))
def _plane(d,s,S):  # 460x260 biplane
    d.rounded_rectangle(s(20,60,440,90),radius=10*S,fill=(230,220,190),outline=BLK,width=4*S)
    d.rounded_rectangle(s(20,170,440,200),radius=10*S,fill=(230,220,190),outline=BLK,width=4*S)
    for x in (80,200,260,380): d.line(s(x,90,x,170),fill=(110,80,50),width=5*S)
    d.rounded_rectangle(s(180,110,300,150),radius=14*S,fill=(200,80,60),outline=BLK,width=4*S)
    d.polygon(s(300,120,440,130,440,140,300,140),fill=(200,80,60),outline=BLK)
def _matchbox(d,s,S):  # 300x200
    d.rectangle(s(10,40,290,190),fill=(220,80,50),outline=BLK,width=5*S); d.rectangle(s(30,10,270,60),fill=(240,220,180),outline=BLK,width=4*S)
    d.rectangle(s(10,90,290,110),fill=(120,70,50))
def _bulb(d,s,S):
    d.ellipse(s(30,10,210,190),fill=(255,230,90),outline=BLK,width=5*S); d.rectangle(s(85,180,155,240),fill=(160,160,170),outline=BLK,width=4*S)
    for y in (195,212,228): d.line(s(85,y,155,y),fill=BLK,width=2*S)
def _champa(d,s,S):  # bamboo hook bundle 200x200
    for a in (-40,-15,15,40):
        r=math.radians(a+90); d.line(s(100,40,100+140*math.cos(r),40+140*math.sin(r)),fill=BAMBOO,width=8*S)
    d.ellipse(s(80,20,120,60),fill=(150,100,50),outline=BLK,width=3*S)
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

SP={}
SP["chula"]=spr(400,420,_chula); SP["chula_b"]=spr(400,420,lambda d,s,S:_chula(d,s,S,(40,90,200),(120,220,250)))
SP["pakpao"]=spr(260,420,_diamond); SP["pakpao_g"]=spr(260,420,lambda d,s,S:_diamond(d,s,S,(60,170,80),True,(250,240,120)))
SP["pakpao_p"]=spr(260,420,lambda d,s,S:_diamond(d,s,S,(220,70,160),True,WHITE))
SP["elum"]=spr(260,300,_elum); SP["elum_c"]=spr(260,300,lambda d,s,S:_elum(d,s,S,(60,200,230)))
SP["person"]=[spr(150,335,lambda d,s,S,c=c:_person(d,s,S,c)) for c in [(60,90,180),(220,60,60),(60,150,80),(230,160,40),(150,70,170)]]
for k,f in [("bird",_bird),("snake",_snake),("turtle",_turtle),("buffalo",_buffalo),("bow",_bow),("ship",_ship),("scroll",_scroll),("book",_book),("rice",_rice),("sun",_sun),("cloud",_cloud),("tuktuk",_tuktuk),("plane",_plane),("matchbox",_matchbox),("bulb",_bulb),("champa",_champa),("clock",_clock),("trophy",_trophy),("host",_host)]:
    sz={"bird":(360,220),"snake":(520,220),"turtle":(320,300),"buffalo":(380,300),"bow":(400,200),"ship":(440,340),"scroll":(520,320),"book":(300,220),"rice":(180,300),"sun":(300,300),"cloud":(260,150),"tuktuk":(420,300),"plane":(460,260),"matchbox":(300,200),"bulb":(240,250),"champa":(200,200),"clock":(300,300),"trophy":(400,410),"host":(300,470)}[k]
    SP[k]=spr(*sz,f)
def scl(n,f=0.6):
    im=SP[n]; return im.resize((max(1,int(im.width*f)),max(1,int(im.height*f))),Image.LANCZOS)
def rot(im,a): return im.rotate(a,resample=Image.BICUBIC,expand=True)
KITES=[scl("chula",0.35),scl("pakpao",0.4),scl("elum",0.45),scl("chula_b",0.3),scl("pakpao_g",0.38),scl("elum_c",0.4),scl("pakpao_p",0.36)]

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
def string(d,x1,y1,x2,y2,t,col=(250,250,250)):
    pts=[]
    for k in range(21):
        u=k/20; pts.append((x1+(x2-x1)*u, y1+(y2-y1)*u+40*math.sin(u*math.pi)+4*math.sin(t*3+u*6)))
    d.line(pts,fill=col,width=3)
def kite_fly(fr,d,im,cx,cy,t,ph=0,amp=30,hand=None,tilt=10):
    x=cx+amp*math.sin(t*0.9+ph); y=cy+amp*0.6*math.sin(t*1.3+ph)
    if hand: string(d,x,y+im.height*0.25,hand[0],hand[1],t+ph)
    put(fr,rot(im,tilt*math.sin(t*1.1+ph)),x,y)
def clouds(fr,t,n=4,y0=250):
    for k in range(n):
        x=((k*520+t*25)%(W+400))-200; put(fr,SP["cloud"],x,y0+k%2*120)
def ground(d,col=(110,190,80),y=800):
    d.rectangle((0,y,W,900),fill=col)
def wind(d,t,y,dirx=1,col=(255,255,255),n=5,x0=200,x1=1700):
    for k in range(n):
        yy=y+k*55; off=((t*300+k*170)%(x1-x0))
        x=x0+off if dirx>0 else x1-off
        d.line((x,yy,x+dirx*140,yy),fill=col,width=6); d.arc((x+dirx*120-20,yy-30,x+dirx*120+20,yy),0,270,fill=col,width=5)
def arrow(d,x1,y1,x2,y2,col=GOLD,w=12):
    d.line((x1,y1,x2,y2),fill=col,width=w); a=math.atan2(y2-y1,x2-x1)
    p=[(x2+28*math.cos(a),y2+28*math.sin(a)),(x2+22*math.cos(a+2.3),y2+22*math.sin(a+2.3)),(x2+22*math.cos(a-2.3),y2+22*math.sin(a-2.3))]
    d.polygon(p,fill=col)
def bignum(d,cx,cy,s,size,col,t=0):
    f=font(size); w=tw(d,s,f)
    d.text((cx-w/2+10,cy-size*0.62+10),s,font=f,fill=(0,0,0))
    d.text((cx-w/2,cy-size*0.62),s,font=f,fill=col,stroke_width=8,stroke_fill=WHITE)
def soundwaves(d,x,y,t,col=WHITE,n=4):
    for k in range(n):
        r=40+((t*120+k*40)%160); a=int(255*(1-(r-40)/160))
        d.arc((x-r,y-r,x+r,y+r),-40,40,fill=col,width=6)
def people_row(fr,n,x0,x1,y,scale,t):
    for k in range(n):
        x=x0+(x1-x0)*k/max(1,n-1); im=SP["person"][k%5].resize((int(150*scale),int(335*scale)))
        put(fr,im,x,y,3*abs(math.sin(t*4+k)),0)
def card(d,x0,y0,x1,y1,col=WHITE,ol=INK):
    d.rounded_rectangle((x0+10,y0+10,x1+10,y1+10),radius=26,fill=(0,0,0,90)); d.rounded_rectangle((x0,y0,x1,y1),radius=26,fill=col,outline=ol,width=6)

def visual(fr,d,key,lt,gt,ch):
    cx=960; acc=ACC[ch]
    if key=="sky":
        clouds(fr,gt)
        for k,im in enumerate(KITES): kite_fly(fr,d,im,200+k*260,330+(k%3)*150,gt,k*1.3,40,(200+k*260+60,900))
    elif key=="kid_run":
        clouds(fr,gt,3); ground(d)
        x=250+((lt*170)%1300); put(fr,SP["person"][1],x,680,abs(14*math.sin(gt*8)),0)
        kite_fly(fr,d,scl("pakpao_p",0.6),x-260,360-min(120,lt*40),gt,0,25,(x-40,620))
    elif key=="toy_q":
        put(fr,scl("elum",1.1),cx-250,520,10,gt); bubble(fr,cx+300,450,130,"?",170,MAG,pop(lt,0.4))
        if pop(lt,0.9): label(fr,cx-250,800,"ของเล่นเด็ก?",44,bg=MAG)
    elif key=="franklin":
        d.rectangle((0,220,W,880),fill=(40,40,70,170));
        for k in range(3):
            x=cx-400+k*220+40*math.sin(gt+k); d.ellipse((x-140,250,x+140,370),fill=(90,90,110))
        im=scl("elum_c",0.8); kx,ky=cx+200+20*math.sin(gt),470; put(fr,im,kx,ky)
        string(d,kx,ky+120,cx-300,820,gt)
        if int(gt*2.5)%3==0:
            d.line([(cx+120,330),(cx+170,400),(cx+140,410),(cx+200,480)],fill=GOLD,width=10)
        d.rectangle((cx-90,690,cx-50,720),fill=GOLD,outline=BLK); d.ellipse((cx-110,670,cx-60,710),outline=GOLD,width=8)
        label(fr,cx-500,760,"ไฟฟ้า ⚡".replace(" ⚡",""),46,bg=INK)
    elif key=="rice_wind":
        ground(d,(120,190,70),720)
        for k in range(9): put(fr,scl("rice",0.6),150+k*200,690,0,gt)
        wind(d,gt,330,1,WHITE,4)
        kite_fly(fr,d,scl("elum",0.6),cx+300,380,gt,0,40,(cx+400,860),22)
    elif key=="battle":
        clouds(fr,gt,3)
        a=gt*1.2; put(fr,rot(scl("chula",0.9),10*math.sin(a)),cx-300+60*math.sin(a),480)
        put(fr,rot(scl("pakpao",0.9),-15*math.sin(a*1.3)),cx+320-80*math.sin(a*1.3),470)
        string(d,cx-300,650,200,900,gt); string(d,cx+320,600,1700,900,gt)
        bubble(fr,cx,470,80,"VS",70,RED,pop(lt,0.3))
    elif key=="sound":
        put(fr,rot(scl("buffalo",1.2),6*math.sin(gt*2)),cx,520)
        for k in (-1,1): soundwaves(d,cx+k*330,520,gt)
        text_c(d,cx,760,"หึ่ง~ หึ่ง~",70,fill=GOLD)
    elif key=="host":
        put(fr,SP["host"],cx-380,580,8,gt)
        card(d,cx-80,330,cx+640,700)
        for k in range(5):
            if lt>0.3+k*0.25: bignum(d,cx+20+k*140,520,str(5-k),140,[LIME,GOLD,CYAN,MAG,RED][k])
    elif key=="count5":
        s=pop(lt,0.2,0.5); bignum(d,cx-420,560,"5",int(420*min(1.1,max(0.01,s))),acc)
        card(d,cx-120,380,cx+700,720)
        text_c(d,cx+290,420,"TOP 5",110,fill=INK,stroke=0); text_c(d,cx+290,560,"เรื่องว่าวไทย",80,fill=MAG,stroke=0)
    elif key=="count_go":
        n=max(1,5-int(lt/0.35));
        r=230; d.ellipse((cx-r,560-r,cx+r,560+r),fill=INK,outline=WHITE,width=10)
        d.arc((cx-r-20,560-r-20,cx+r+20,560+r+20),-90,-90+360*min(1,lt/1.2),fill=MAG,width=22)
        bignum(d,cx,560,"5",300,GOLD)
    elif key=="rankcard":
        n=RANK[ch]; s=pop(lt,0.1,0.5)
        r=int(250*min(1.1,max(0.01,s))); d.ellipse((cx-500-r,560-r,cx-500+r,560+r),fill=INK,outline=acc,width=14)
        bignum(d,cx-500,560,str(n),int(330*min(1.1,max(0.01,s))),acc)
        if lt>0.4:
            card(d,cx-140,400,cx+760,720,WHITE)
            text_c(d,cx+310,430,f"อันดับ {n}",90,fill=INK,stroke=0)
            text_c(d,cx+310,570,TIMING[ch]["name"].split(" ",2)[-1],70,fill=MAG,stroke=0,maxw=860)
    elif key=="map_china":
        d.rounded_rectangle((260,240,1660,860),radius=30,fill=(70,150,210),outline=WHITE,width=4)
        d.polygon([(520,320),(1350,300),(1460,420),(1400,600),(1200,700),(900,690),(650,600),(480,460)],fill=(200,180,110),outline=BLK)
        text_c(d,960,430,"จีน",110,fill=RED)
        kite_fly(fr,d,scl("chula",0.5),1200,560,gt,0,20,None)
        r=100+12*math.sin(gt*4); d.ellipse((960-r*2,500-r,960+r*2,500+r*1.2),outline=GOLD,width=8)
    elif key in("scroll450","scroll200"):
        put(fr,scl("scroll",1.6),cx,540,4,gt)
        yr="450" if key=="scroll450" else "200"
        text_c(d,cx,380,"ราว",60,fill=(120,80,40),stroke=0); text_c(d,cx,460,yr,150,fill=RED,stroke=0); text_c(d,cx,620,"ปีก่อนคริสตกาล",60,fill=(120,80,40),stroke=0)
    elif key=="woodbird":
        put(fr,SP["person"][4],cx-500,640,4,gt)
        bx,by=cx+150+30*math.sin(gt),420+20*math.sin(gt*1.4)
        string(d,bx,by+40,cx-460,560,gt,(220,200,160)); put(fr,rot(SP["bird"],5*math.sin(gt*2)),bx,by)
        label(fr,cx-500,840,"ม่อจื๊อ",42,bg=RED)
    elif key=="debate":
        put(fr,SP["bird"],cx,620,8,gt)
        bubble(fr,cx-420,380,110,"ใช่!",70,LIME and (60,160,60),pop(lt,0.3)); bubble(fr,cx+420,380,110,"ไม่ใช่",60,RED,pop(lt,0.8))
        bubble(fr,cx,330,60,"?",90,INK,pop(lt,1.3))
    elif key=="leafkite":
        for k in range(3):
            x=cx-450+k*450; y=480+20*math.sin(gt*1.5+k)
            d.ellipse((x-90,y-150,x+90,y+150),fill=(70,160+k*20,60),outline=BLK,width=4); d.line((x,y-150,x,y+150),fill=(40,100,30),width=5)
            for j in range(4): d.line((x,y-100+j*60,x+70,y-130+j*60),fill=(40,100,30),width=3); d.line((x,y-100+j*60,x-70,y-130+j*60),fill=(40,100,30),width=3)
        label(fr,cx-450,780,"ใบไม้",44,bg=(60,140,60)); label(fr,cx+450,780,"ต้นอ้อ",44,bg=(60,140,60))
    elif key=="century13":
        card(d,cx-330,280,cx+330,820)
        text_c(d,cx,320,"ศตวรรษที่",70,fill=INK,stroke=0)
        bignum(d,cx,560,"13",260,MAG)
        text_c(d,cx,700,"(ค.ศ. 1201–1300)",44,fill=(90,90,110),stroke=0)
    elif key=="map_spread":
        d.rounded_rectangle((160,240,1760,860),radius=30,fill=(70,150,210),outline=WHITE,width=4)
        P={"จีน":(1250,470),"เกาหลี":(1520,380),"อินเดีย":(820,640),"ตะวันออกกลาง":(420,450)}
        for n,(x,y) in P.items():
            d.ellipse((x-22,y-22,x+22,y+22),fill=RED if n=="จีน" else GOLD,outline=WHITE,width=4)
        for k,n in enumerate(["เกาหลี","อินเดีย","ตะวันออกกลาง"]):
            p=min(1,max(0,(lt-k*0.6)/0.9))
            if p>0:
                (x1,y1),(x2,y2)=P["จีน"],P[n]; arrow(d,x1,y1,x1+(x2-x1)*p,y1+(y2-y1)*p,GOLD,10)
        for n,(x,y) in P.items(): text_c(d,x,y+30,n,46,fill=WHITE)
        kite_fly(fr,d,scl("chula",0.25),1250,370,gt,0,10)
    elif key=="marco":
        put(fr,SP["book"],cx-380,580,4,gt); text_c(d,cx-380,420,"1295",90,fill=GOLD)
        kx,ky=cx+300,380+15*math.sin(gt); put(fr,scl("elum",0.9),kx,ky)
        put(fr,SP["person"][3].resize((90,200)),kx,ky+260+10*math.sin(gt*2))
        d.line((kx,ky+130,kx,ky+170),fill=WHITE,width=3); string(d,kx,ky+360,cx+600,880,gt)
    elif key=="lab":
        put(fr,scl("elum_c",0.9),cx-330,500,10,gt)
        d.polygon([(cx+170,360),(cx+250,360),(cx+250,500),(cx+360,720),(cx+60,720),(cx+170,500)],fill=(190,240,250),outline=BLK)
        d.polygon([(cx+140,580),(cx+280,580),(cx+340,700),(cx+80,700)],fill=LIME)
        for k in range(4): r=12+k*4; y=560-((gt*80+k*40)%160); d.ellipse((cx+200-r+20*math.sin(gt+k),y-r,cx+200+r+20*math.sin(gt+k),y+r),outline=WHITE,width=4)
    elif key=="weather":
        kite_fly(fr,d,scl("elum",0.8),cx-200,420,gt,0,30,(cx-500,860))
        tx=cx+400; d.rounded_rectangle((tx-30,300,tx+30,700),radius=30,fill=WHITE,outline=BLK,width=5)
        lvl=0.4+0.3*math.sin(gt); d.rectangle((tx-14,680-int(360*lvl),tx+14,690),fill=RED); d.ellipse((tx-45,660,tx+45,750),fill=RED,outline=BLK,width=5)
        label(fr,tx,800,"ค.ศ. 1749",48,bg=INK)
    elif key=="plane":
        put(fr,scl("elum",0.7),cx-500,480,12,gt); arrow(d,cx-300,500,cx-60,500,GOLD,14)
        x=cx+300+60*math.sin(gt*0.8); put(fr,rot(SP["plane"],4*math.sin(gt*1.5)),x,500)
        label(fr,cx+300,760,"ว่าว 2 ชั้น 1899 » เครื่องบิน",42,bg=INK)
    elif key=="books":
        for k in range(3): put(fr,rot(SP["book"],(k-1)*8).resize((360,290)),cx-450+k*450,560,6,gt+k)
    elif key=="scroll_old":
        put(fr,scl("scroll",1.6),cx,540,4,gt)
        put(fr,scl("chula",0.4),cx,540,6,gt)
        label(fr,cx-380,800,"โคลง",50,bg=(120,60,30)); label(fr,cx+380,800,"ตำราพิธี",50,bg=(120,60,30))
    elif key in("ship","ship1687"):
        d.rectangle((0,700,W,880),fill=(30,90,170))
        for k in range(3):
            yy=720+k*45; off=(gt*60*(k+1))%160
            for x in range(-160,W+160,160): d.arc((x-off,yy-20,x-off+160,yy+20),200,340,fill=(140,200,240),width=5)
        x=300+((lt*130)%1300); put(fr,SP["ship"],x,560,8,gt)
        if key=="ship1687": label(fr,cx+480,330,"ค.ศ. 1687",60,bg=(40,60,170)); label(fr,cx-500,330,"ฝรั่งเศส » สยาม",48,bg=INK)
    elif key=="night":
        d.rectangle((0,220,W,880),fill=(15,20,55))
        rnd=random.Random(3)
        for k in range(60):
            x=rnd.randint(0,W); y=rnd.randint(230,700); r=2+int(2*abs(math.sin(gt*2+k))); d.ellipse((x-r,y-r,x+r,y+r),fill=WHITE)
        d.ellipse((1500,260,1640,400),fill=(250,240,200)); d.ellipse((1540,250,1680,390),fill=(15,20,55))
        kite_fly(fr,d,scl("chula",0.6),cx,450,gt,0,25,(cx-200,880))
        card(d,200,560,560,800); text_c(d,380,590,"2 เดือน",70,fill=INK,stroke=0); text_c(d,380,690,"ทุกคืน",60,fill=MAG,stroke=0)
    elif key=="relay":
        ground(d,(120,170,90),760)
        for k in range(3):
            put(fr,SP["person"][k],cx-450+k*450,640,4*abs(math.sin(gt*3+k)),0)
        hx=cx-450+min(2,int(lt/1.0))*450; string(d,hx+40,560,cx+700,250,gt); put(fr,scl("chula",0.3),cx+700,250,6,gt)
        arrow(d,cx-360,450,cx-110,450,GOLD,8); arrow(d,cx+90,450,cx+340,450,GOLD,8)
    elif key=="rice_field":
        ground(d,(110,180,70),640)
        for k in range(10): put(fr,scl("rice",0.55),100+k*190,640,0,gt)
        kite_fly(fr,d,scl("elum",0.6),cx,370,gt,0,40,(cx+200,880))
        put(fr,scl("sun",0.6),1650,330)
    elif key=="water":
        d.rectangle((300,300,1620,860),fill=(170,130,80))
        lvl=0.7-0.35*min(1,lt/2.0); y=860-int(560*lvl)
        d.rectangle((300,y,1620,860),fill=(60,130,210))
        for x in range(320,1600,120): d.arc((x+int(gt*40)%120,y-15,x+int(gt*40)%120+100,y+15),200,340,fill=(170,210,250),width=4)
        arrow(d,1700,400,1700,700,GOLD,14); label(fr,1700,330,"เร็ว?",44,bg=RED); label(fr,1700,780,"ช้า?",44,bg=INK)
    elif key=="harvest":
        ground(d,(220,180,70),660)
        for k in range(8): put(fr,scl("rice",0.75),200+k*220,600,4,gt+k)
        put(fr,SP["person"][2],cx,650,4,gt); bubble(fr,cx+420,330,70,"?",100,MAG,pop(lt,0.4))
    elif key=="word_mon":
        card(d,cx-520,330,cx+520,780)
        text_c(d,cx,380,"ว่าว",190,fill=MAG,stroke=0); text_c(d,cx,640,"ภาษามอญ ?",70,fill=INK,stroke=0)
    elif key=="word_cold":
        card(d,cx-700,340,cx-120,760); card(d,cx+120,340,cx+700,760)
        text_c(d,cx-410,400,"ว่าว",150,fill=MAG,stroke=0); text_c(d,cx+410,400,"หนาว",150,fill=(40,120,220),stroke=0)
        text_c(d,cx,500,"~",120,fill=WHITE)
        for k in range(8):
            x=cx+200+k*60; y=640+10*math.sin(gt*2+k); d.regular_polygon((x,y,18),6,rotation=gt*40,fill=(150,210,255))
    elif key=="winter_kite":
        d.rectangle((0,220,W,880),fill=(170,200,235,200))
        rnd=random.Random(5)
        for k in range(50):
            x=(rnd.randint(0,W)+gt*20)%W; y=(rnd.randint(220,880)+gt*60)%660+220; d.ellipse((x-5,y-5,x+5,y+5),fill=WHITE)
        put(fr,SP["person"][0],cx-350,660,4,gt)
        d.rectangle((cx-400,540,cx-300,580),fill=(220,60,60))
        kite_fly(fr,d,scl("chula_b",0.55),cx+250,400,gt,0,30,(cx-320,560))
        label(fr,cx+250,780,"หน้าหนาว",48,bg=(40,120,220))
    elif key in("months_old","months_new"):
        ms=["ม.ค.","ก.พ.","มี.ค.","เม.ย.","พ.ค.","มิ.ย.","ก.ค.","ส.ค.","ก.ย.","ต.ค.","พ.ย.","ธ.ค."]
        hl=[10,11,0,1] if key=="months_old" else [2,3,4,5]
        for k,m in enumerate(ms):
            x=210+(k%6)*300; y=380+(k//6)*230; on=k in hl and lt>0.2+hl.index(k)*0.25
            g=int(6*abs(math.sin(gt*4))) if on else 0
            d.rounded_rectangle((x-120-g,y-80-g,x+120+g,y+80+g),radius=20,fill=(acc if on else (240,240,245)),outline=BLK,width=4)
            text_c(d,x,y-40,m,60,fill=INK,stroke=0)
    elif key in("wind_north","wind_south"):
        d.ellipse((cx-260,300,cx+260,820),fill=WHITE,outline=BLK,width=6)
        for n,(dx,dy) in {"เหนือ":(0,-200),"ใต้":(0,200),"ตะวันออก":(200,0),"ตะวันตก":(-200,0)}.items():
            text_c(d,cx+int(dx*0.82),560+dy-30,n,34 if len(n)>4 else 44,fill=INK,stroke=0)
        n=key=="wind_north"; col=(60,140,230) if n else (240,110,40)
        p=min(1,lt/1.0); y1=380 if n else 740; y2=y1+(1 if n else -1)*300*p
        arrow(d,cx,y1,cx,y2,col,22)
        for k in range(3):
            xx=cx-700 if n else cx+520; yy=420+k*90
            off=(gt*120+k*60)%140
            d.line((xx,yy+((off) if n else -off),xx+160,yy+((off) if n else -off)),fill=col,width=8)
        label(fr,cx+(500 if n else -520),340,"ลมหนาว" if n else "ลมว่าว",56,bg=col)
    elif key=="city":
        ground(d,(90,90,100),780)
        rnd=random.Random(8)
        for k in range(12):
            x=60+k*160; h=rnd.randint(200,420); d.rectangle((x,780-h,x+130,780),fill=(rnd.randint(70,120),rnd.randint(80,130),rnd.randint(120,170)),outline=BLK,width=3)
            for yy in range(780-h+20,770,50):
                for xx in (x+20,x+75): d.rectangle((xx,yy,xx+30,yy+25),fill=(250,230,140))
        for k in range(4): kite_fly(fr,d,KITES[k],300+k*430,300,gt,k,30,None)
        label(fr,cx,860,"กรุงเทพฯ",48,bg=INK)
    elif key=="summer_sun":
        put(fr,rot(SP["sun"],gt*20),cx-450,450)
        for k in range(4): kite_fly(fr,d,KITES[(k+2)%7],cx+k*230-80,380+(k%2)*170,gt,k,30,(cx+k*230,900))
    elif key=="float":
        clouds(fr,gt,4)
        im=scl("chula",0.8); put(fr,im,cx,420+6*math.sin(gt*1.5)); string(d,cx,600,cx-400,900,gt)
        for k in range(3): d.line((cx-500+k*40,700-k*80,cx-200+k*40,700-k*80),fill=(255,255,255,180),width=4)
        label(fr,cx+420,700,"ลอยค้าง",50,bg=INK)
    elif key=="calendar2":
        for k,(m,c) in enumerate([("มีนาคม",GOLD),("เมษายน",MAG)]):
            x=cx-300+k*600; card(d,x-240,330,x+240,800)
            d.rounded_rectangle((x-240,330,x+240,440),radius=26,fill=c)
            text_c(d,x,350,m,60,fill=WHITE,stroke=4)
            for r in range(4):
                for q in range(5):
                    xx=x-190+q*85; yy=480+r*75; d.rectangle((xx,yy,xx+60,yy+55),fill=(230,230,240),outline=(180,180,190))
            if pop(lt,0.3+k*0.5): d.line((x-180,560,x+180,700),fill=RED,width=14)
    elif key=="afternoon":
        put(fr,SP["clock"],cx-400,560)
        a=math.radians(-90+(gt*40)%360); d.line((cx-400,560,cx-400+100*math.cos(a),560+100*math.sin(a)),fill=RED,width=8)
        d.line((cx-400,560,cx-400+60*math.cos(math.radians(-90+120)),560+60*math.sin(math.radians(30))),fill=BLK,width=12)
        put(fr,scl("sun",0.7),cx+150,450)
        label(fr,cx+400,720,"ทุกบ่าย",56,bg=MAG)
    elif key=="field":
        ground(d,(120,200,90),660)
        d.rectangle((0,640,W,670),fill=(200,170,110))
        people_row(fr,8,150,1770,770,0.55,gt)
        for k in range(6): kite_fly(fr,d,KITES[k],230+k*290,330+(k%2)*110,gt,k,25,(230+k*290+20,740))
    elif key=="two_types":
        put(fr,scl("elum",1.2),cx-400,520,8,gt); put(fr,scl("bird",1.0),cx+400,520,8,gt+1)
        bubble(fr,cx,520,70,"2",90,MAG,pop(lt,0.3))
        label(fr,cx-400,820,"ว่าวแผง",48,bg=INK); label(fr,cx+400,820,"ว่าวภาพ",48,bg=INK)
    elif key=="flat":
        put(fr,rot(scl("elum",1.4),5*math.sin(gt)),cx-200,540)
        x=cx+300; d.line((x,360,x,720),fill=WHITE,width=6); d.line((x-30,360,x+30,360),fill=WHITE,width=6); d.line((x-30,720,x+30,720),fill=WHITE,width=6)
        text_c(d,x+150,500,"แบน!",70,fill=GOLD)
    elif key=="figures":
        for k,(n,sc,lb) in enumerate([("bird",0.8,"นก"),("snake",0.7,"งู"),("turtle",0.8,"เต่า")]):
            if pop(lt,0.2+k*0.5):
                x=cx-560+k*560; put(fr,scl(n,sc),x,520,10,gt+k); label(fr,x,780,lb,48,bg=INK)
    elif key=="bow":
        put(fr,scl("bow",1.8),cx,520,6,gt)
        label(fr,cx,800,"แอก",60,bg=MAG)
    elif key=="bow_strip":
        put(fr,scl("bow",1.8),cx,500,0,gt)
        d.rectangle((cx-320,530,cx+320,545),fill=(240,225,170));
        label(fr,cx-360,780,"แผ่นหวาย",46,bg=INK); label(fr,cx+360,780,"ใบลาน",46,bg=INK)
    elif key=="vibrate":
        put(fr,scl("bow",1.8),cx,500,0,gt)
        for k in range(30):
            x=cx-320+k*22; y=537+12*math.sin(gt*40+k*0.8); d.ellipse((x-6,y-6,x+6,y+6),fill=(240,225,170))
        wind(d,gt,300,1,WHITE,2,100,700)
        soundwaves(d,cx+420,520,gt,GOLD)
    elif key in("duiduy","evening"):
        d.rectangle((0,220,W,880),fill=(240,130,70,140)); put(fr,scl("sun",0.8),cx+500,700)
        ground(d,(70,60,90),780)
        kx=cx-150+30*math.sin(gt); put(fr,rot(scl("elum",0.8),6*math.sin(gt)),kx,520); put(fr,scl("bow",0.6),kx,410)
        string(d,kx,640,cx-600,800,gt); soundwaves(d,kx+170,430,gt,WHITE)
        if key=="duiduy": text_c(d,cx+330,420,"ดุ๊ย~ ดุ่ย~",90,fill=GOLD)
        else: label(fr,cx+400,450,"ยามเย็น",56,bg=MAG)
    elif key=="buffalo":
        kite_fly(fr,d,SP["buffalo"],cx-150,480,gt,0,30,(cx+500,880),6); soundwaves(d,cx+120,380,gt,WHITE)
        label(fr,cx-150,800,"ว่าวควาย",54,bg=INK)
    elif key=="buffalo_race":
        clouds(fr,gt,3)
        for k in range(5): kite_fly(fr,d,scl("buffalo",0.45),250+k*350,400+(k%2)*130,gt,k,20,(250+k*350,880),6)
        label(fr,cx-450,780,"สตูล",50,bg=MAG); label(fr,cx+450,780,"สงขลา",50,bg=MAG); label(fr,cx,860,"~300 ตัว / ปี",44,bg=INK)
    elif key=="matchbox":
        put(fr,scl("matchbox",1.6),cx,620,0,gt)
        s=pop(lt,0.3);
        if s: put(fr,scl("chula",0.32*min(1.1,s)),cx,450-20*abs(math.sin(gt*3)))
        label(fr,cx+520,400,"จิ๋ว!",60,bg=RED)
    elif key=="tuktuk":
        kite_fly(fr,d,SP["tuktuk"],cx-200,480,gt,0,30,(cx-500,880),8)
        put(fr,scl("trophy",0.6),cx+480,560,6,gt); label(fr,cx+480,800,"พ.ศ. 2526",48,bg=INK)
    elif key=="creative":
        put(fr,SP["bulb"],cx,470,8,gt)
        for k in range(5):
            a=gt*0.7+k*2*math.pi/5; put(fr,KITES[k],cx+450*math.cos(a),520+250*math.sin(a))
    elif key=="chula":
        put(fr,rot(SP["chula"],5*math.sin(gt)),cx,520)
        s=pop(lt,0.6)
        if s: label(fr,cx+430,360,"ดาว 5 แฉก",52,bg=RED)
    elif key=="chula_frame":
        x0,y0=cx-200,320
        p=min(1,lt/1.2)
        for k in range(5):
            a=math.radians(-90+k*72); d.line((cx,520,cx+int(210*p*math.cos(a)),520+int(210*p*math.sin(a))),fill=BAMBOO,width=14)
        d.line((cx,300,cx,740),fill=BAMBOO,width=16)
        if lt>1.2:
            P=star_pts(cx,520,210,100); d.polygon(P,outline=WHITE,width=6)
        label(fr,cx-560,420,"ไม้ไผ่สีสุก ×5",46,bg=INK); label(fr,cx+560,620,"กระดาษสา",46,bg=MAG)
    elif key=="chula_size":
        put(fr,SP["person"][0].resize((90,200)),cx-480,700); put(fr,scl("chula",1.0),cx,520)
        d.line((cx+300,310,cx+300,730),fill=WHITE,width=6); text_c(d,cx+420,480,"~2.5 ม.",56,fill=GOLD)
        d.line((cx-200,780,cx+200,780),fill=WHITE,width=6); text_c(d,cx,790,"~1.9 ม.",50,fill=GOLD)
    elif key=="team20":
        put(fr,scl("chula",0.5),cx,330,8,gt)
        for r in range(2):
            for q in range(10):
                k=r*10+q
                if lt>k*0.07: put(fr,SP["person"][k%5].resize((60,134)),420+q*120,600+r*170,3*abs(math.sin(gt*4+k)),0)
        bignum(d,cx+700,360,"20",160,GOLD)
    elif key=="pakpao":
        put(fr,rot(SP["pakpao"],8*math.sin(gt*1.3)),cx,520)
        if pop(lt,0.6): label(fr,cx+420,380,"ข้าวหลามตัด",50,bg=(60,120,230))
        if pop(lt,1.1): label(fr,cx-380,740,"หางยาว",50,bg=INK)
    elif key=="pakpao_size":
        put(fr,scl("chula",0.9),cx-300,520); put(fr,scl("pakpao",0.6),cx+300,560,8,gt)
        text_c(d,cx+300,780,"~88 ซม.",56,fill=GOLD); text_c(d,cx-300,780,"~2.5 ม.",56,fill=WHITE)
    elif key=="team4":
        x=cx+300+80*math.sin(gt*2); put(fr,rot(scl("pakpao",0.6),15*math.sin(gt*3)),x,360)
        for k in range(4): put(fr,SP["person"][k].resize((90,200)),cx-500+k*150,700,4*abs(math.sin(gt*4+k)),0)
        string(d,x,450,cx-500,640,gt); bignum(d,cx+500,700,"4",160,LIME)
    elif key=="vs2":
        put(fr,scl("chula",0.9),cx-450,520,8,gt)
        for k in range(2): put(fr,scl(["pakpao","pakpao_g"][k],0.55),cx+330+k*260,500+k*40,10,gt+k)
        bubble(fr,cx-40,520,80,"VS",70,RED,pop(lt,0.3)); label(fr,cx+460,820,"อย่างน้อย 2 ทีม",46,bg=INK)
    elif key=="couple":
        put(fr,scl("chula",0.8),cx-400,500,8,gt); put(fr,scl("pakpao_p",0.7),cx+400,520,8,gt+1)
        label(fr,cx-400,800,"ฝ่ายชาย",54,bg=(40,90,200)); label(fr,cx+400,800,"ฝ่ายหญิง",54,bg=MAG)
    elif key=="field_rope":
        ground(d,(120,200,90),560)
        d.line((cx,560,cx,880),fill=WHITE,width=10)
        for y in range(580,880,40): d.line((cx-20,y,cx+20,y+20),fill=(200,170,110),width=6)
        label(fr,cx-480,640,"แดนจุฬา",48,bg=RED); label(fr,cx+480,640,"แดนปักเป้า",48,bg=(60,120,230))
        kite_fly(fr,d,scl("chula",0.45),cx-450,330,gt,0,30,(cx-450,780)); kite_fly(fr,d,scl("pakpao",0.45),cx+450,330,gt,1,40,(cx+450,780))
    elif key=="champa":
        string(d,cx-700,300,cx+700,820,gt)
        put(fr,rot(scl("champa",1.4),20*math.sin(gt*2)),cx,560)
        label(fr,cx+420,380,"จำปา",64,bg=RED)
        put(fr,scl("chula",0.35),cx-640,300)
    elif key=="lasso":
        a=gt*1.5; px=cx+200+150*math.cos(a); py=450+90*math.sin(a)
        put(fr,rot(scl("chula",0.7),8*math.sin(gt)),cx-250,450)
        d.ellipse((cx-250-200,450-200,cx-250+200,450+200),outline=WHITE,width=4)
        put(fr,rot(scl("pakpao",0.5),30*math.sin(a)),px,py)
    elif key=="drag_win":
        ground(d,(120,200,90),600); d.line((cx,600,cx,880),fill=WHITE,width=10)
        p=min(1,lt/2.0); put(fr,rot(scl("pakpao",0.5),40*p),cx+250-600*p,300+330*p)
        put(fr,scl("chula",0.45),cx-450,300,6,gt)
        if lt>2.0: put(fr,scl("trophy",0.5),cx-450,700,6,gt); label(fr,cx-450,860,"ชนะ!",48,bg=RED)
    elif key=="timer90":
        put(fr,SP["clock"],cx-350,560)
        a=min(1,lt/2.5)*360; d.pieslice((cx-350-115,560-115,cx-350+115,560+115),-90,-90+a,fill=MAG)
        label(fr,cx-350,780,"~90 นาที",54,bg=INK)
        for k in range(2):
            if pop(lt,0.4+k*0.5): bubble(fr,cx+250+k*300,560,110,f"ยก {k+1}",56,[RED,(60,120,230)][k])
    elif key.startswith("recap"):
        rows=[(5,"เกิดที่จีน",LIME),(4,"บันทึกสยามโบราณ",GOLD),(3,"ลมว่าว",CYAN),(2,"ว่าวมีเสียง",LIME),(1,"ศึกจุฬา-ปักเป้า",GOLD)]
        on=99 if key=="recap0" else 5-int(key[-1])
        for k,(n,txt,c) in enumerate(rows):
            y=290+k*112; hl=(k==on)
            g=int(6*abs(math.sin(gt*4))) if hl else 0
            if key=="recap0" and lt<0.2+k*0.2: continue
            d.rounded_rectangle((cx-560-g,y-g,cx+560+g,y+94+g),radius=20,fill=(c if hl else (240,240,245)),outline=BLK,width=4)
            d.ellipse((cx-540,y+7,cx-460,y+87),fill=INK); text_c(d,cx-500,y+12,str(n),56,fill=WHITE,stroke=0)
            text_c(d,cx+40,y+14,txt,58,fill=INK,stroke=0)
        if key!="recap0":
            ic={"recap5":"bird","recap4":"scroll","recap3":"sun","recap2":"bow","recap1":"chula"}[key]
            put(fr,scl(ic,0.45),cx+760,560,8,gt)
    elif key=="trio":
        for k,(ic,sc,n) in enumerate([("scroll",0.6,"ประวัติศาสตร์"),("bulb",0.9,"วิทยาศาสตร์"),("chula",0.5,"วัฒนธรรม")]):
            if pop(lt,0.2+k*0.5):
                x=cx-560+k*560; put(fr,scl(ic,sc),x,520,8,gt+k); label(fr,x,780,n,46,bg=[INK,MAG,RED][k])
    elif key=="comment":
        put(fr,SP["host"],cx-450,590,8,gt)
        card(d,cx-120,340,cx+700,700)
        for k in range(3):
            y=400+k*95; d.ellipse((cx-80,y,cx-20,y+60),fill=[MAG,CYAN,GOLD][k]); d.rounded_rectangle((cx,y+10,cx+(560 if k!=1 else 420),y+50),radius=20,fill=(225,225,235))
        text_c(d,cx+290,620,"เคยเล่นว่าวแบบไหน?",48,fill=INK,stroke=0)
    elif key=="subscribe":
        s=pop(lt,0.3)
        if s>0.15:
            bw,bh=int(720*min(s,1.1)),int(180*min(s,1.1))
            d.rounded_rectangle((cx-bw//2,460-bh//2,cx+bw//2,460+bh//2),radius=bh//2,fill=RED,outline=WHITE,width=8)
            f=font(int(96*min(s,1.1))); w=tw(d,"กดติดตาม",f); d.text((cx-w/2,460-int(66*min(s,1.1))),"กดติดตาม",font=f,fill=WHITE)
        text_c(d,cx,620,"บ่าวอ้น อินดี้",110,fill=GOLD)
        put(fr,scl("host",0.7),280,600,10,gt); kite_fly(fr,d,KITES[0],1640,450,gt,0,30,None)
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
        bignum(d,960,600,"TOP 5",int(130*min(1.1,max(0.01,p))),ACC[i]); name="สรุป 5 เรื่องว่าวไทย"
    if lt>0.6: text_c(d,960,880,name,90,fill=GOLD,stroke=8)
    for k in range(2): kite_fly(fr,d,KITES[k*3],300+k*1320,420,gt,k,30,None)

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
    im=grad((40,140,230),(150,210,250)); ovl=Image.new("RGBA",(W,H)); d=ImageDraw.Draw(ovl)
    for k in range(9):
        a=math.radians(-60+k*15); d.polygon([(420,1150),(420+1800*math.cos(a-0.05),1150-1800*abs(math.sin(a-0.05))),(420+1800*math.cos(a+0.05),1150-1800*abs(math.sin(a+0.05)))],fill=(255,255,255,40))
    im.alpha_composite(ovl)
    put(im,rot(scl("chula",1.25),-10),1560,330); put(im,rot(scl("pakpao",0.85),12),1150,250)
    d=ImageDraw.Draw(im)
    d.ellipse((60,250,700,890),fill=INK,outline=GOLD,width=18)
    bignum(d,380,600,"5",470,GOLD)
    d.rounded_rectangle((760,500,1880,700),radius=26,fill=WHITE,outline=INK,width=8)
    text_c(d,1320,520,"เรื่องลับ ว่าวไทย",130,fill=INK,stroke=0,maxw=1060)
    d.rounded_rectangle((820,740,1820,900),radius=26,fill=MAG,outline=WHITE,width=8)
    text_c(d,1320,760,"ที่คุณไม่เคยรู้!",100,fill=WHITE,stroke=6,maxw=940)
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
