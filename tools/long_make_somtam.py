import math, subprocess, sys, os, json, random
from PIL import Image, ImageDraw, ImageFont
W,H,FPS=1920,1080,25
F="/usr/share/fonts/opentype/tlwg/Loma-Bold.otf"
_fc={}
def font(s):
    s=int(s)
    if s not in _fc: _fc[s]=ImageFont.truetype(F,s,layout_engine=ImageFont.Layout.RAQM)
    return _fc[s]
B="/home/claude/build"
YEL=(255,204,0); NAVY=(18,24,48); RED=(225,45,45); WHITE=(255,255,255); GRN=(60,170,70)
DGRN=(30,110,50); ORG=(245,140,40); BRN=(150,90,50); CLAY=(190,105,60); BLK=(20,20,20)

TIMING=json.load(open(f"{B}/timing.json"))
# manual timing fixes
TIMING[4]["segs"][0][1]=8.69 if False else TIMING[4]["segs"][0][1]
s4=TIMING[4]["segs"]; s4[1][1]=8.69; s4[2][0]=8.69

LEAD=0.4; GAP=0.5; TITLE=3.0; ENDPAD=2.5
# build global timeline: list of blocks (kind, start, dur, chapter)
blocks=[]; t=0.0; audio_offsets=[]
blocks.append(("pad",t,LEAD,0)); t+=LEAD
for i,c in enumerate(TIMING):
    if i>0:
        blocks.append(("title",t,GAP+TITLE,i)); t+=GAP+TITLE
    audio_offsets.append(t)
    blocks.append(("chap",t,c["dur"],i)); t+=c["dur"]
blocks.append(("end",t,ENDPAD,6)); t+=ENDPAD
TOTAL=t

# ---------- visual plan: per chapter, per line: (visual, caption)
PLAN=[
[("plate","ส้มตำ"),("plate_q","วัตถุดิบไม่ได้เกิดที่ไทย?!"),("ship_pc","ข้ามมหาสมุทรมาไกล"),("mortar","ครกดินเผา"),("papaya_q","ทำไมเรียก \"บักหุ่ง\""),("city_plate","ขวัญใจคนกรุง"),("journey","ย้อนเส้นทางส้มตำ")],
[("papaya","มะละกอ"),("globe_am","ถิ่นกำเนิด: ทวีปอเมริกา"),("globe_am","อเมริกากลาง และ อเมริกาใต้"),("ship","พ่อค้าสเปน & โปรตุเกส"),("globe_mal","เมืองมะละกา"),("globe_spread","แพร่สู่ อินเดีย อินโดนีเซีย มาเลเซีย ไทย"),("two_ships","สเปน หรือ โปรตุเกส?"),("calendar_q","เข้าไทยปีไหน?"),("era","ปลายอยุธยา » ต้นรัตนโกสินทร์"),("chili","พริก ก็มาจากอเมริกา"),("ship_chili","มาทางเรือ"),("globe_route","การค้าข้ามโลก"),("plate","ส้มตำรสแซ่บ")],
[("mortar","ชื่อนี้มาจากไหน?"),("mortar","ตำ = โขลกในครก"),("house_mortar","วิถีลาว - อีสาน"),("papaya_mortar","ตำบักหุ่ง = มะละกอตำ"),("lime_mortar","ตำส้ม = ของตำรสเปรี้ยว"),("swap","ตำส้ม » ส้มตำ"),("papaya_q","ทำไมชื่อ \"บักหุ่ง\"?"),("scroll","นิทานอีสาน"),("banana_papaya","\"กล้วยกรุงเทพ\""),("papaya_shine","บักหุ่ง = ความรุ่งเรือง"),("papaya_shred","มะละกอดิบ"),("mortar","ตำส้ม ของคนอีสาน")],
[("book","หลักฐานในตำรา"),("book_2451","แม่ครัวหัวป่าก์ พ.ศ. 2451"),("book_x","ยังไม่มีสูตรส้มตำ"),("crab_tamarind","\"ปูตำ\" ใส่มะขาม"),("book_glow","สูตรส้มตำมะละกอ ที่เก่าที่สุด"),("book_2472","ตำราอาหาร พ.ศ. 2472"),("rice_plate","ข้าวมันส้มตำ"),("rice_plate","ข้าวมันกะทิ + ส้มตำ"),("shrimp_peanut","กุ้งแห้ง • ถั่วลิสง • รสหวาน"),("plate","ต้นเค้าส้มตำไทย"),("house_jar","อีสาน: ส้มตำปลาร้า"),("road_city","รอวันเข้าเมืองหลวง")],
[("city","ส้มตำเข้ากรุง"),("people","พี่น้องชาวอีสาน"),("bus","หลังปี 2490"),("ring","สนามมวยราชดำเนิน (ราว 2488)"),("grill","ไก่ย่าง • ส้มตำ • ข้าวเหนียว"),("stall","แหล่งอาหารอีสาน"),("count_papaya","มะละกอ ~100 ลูก / วัน"),("count_chicken","ไก่ย่าง 100+ ตัว / วัน"),("search","ยังหากินไม่ง่าย"),("three_icons","สนามมวย • ไซต์ก่อสร้าง • ปั๊มน้ำมัน"),("road_sign","ถนนมิตรภาพ พ.ศ. 2500"),("road_car","เดินทางสะดวกขึ้น"),("city_heart","ฮิตในหมู่หนุ่มสาว ทศวรรษ 1970")],
[("grid","สารพัดตำ"),("plate_peanut","ตำไทย"),("crab_jar","ตำปู • ตำปลาร้า"),("noodle_plate","ตำซั่ว"),("fruits","ตำแตง • ตำมะม่วง • ตำกล้วย"),("mortar","ครกดินเผา + สากไม้"),("mortar_mix","โขลก + คลุก"),("taste","รสชาติครบเครื่อง"),("taste","เปรี้ยว • เผ็ด • เค็ม • หวาน"),("chicken_rice","ไก่ย่าง + ข้าวเหนียว"),("globe_star","ดังระดับโลก"),("ranking","CNN Go ปี 2011"),("trophy","อันดับ 46 ของโลก"),("bowl_star","CNN Travel ปี 2025")],
[("journey","สรุปเส้นทางส้มตำ"),("ship_pc","จากทวีปอเมริกา"),("papaya_mortar","ตำบักหุ่ง"),("book_2472","ตำรา พ.ศ. 2472"),("ring","สนามมวยราชดำเนิน"),("globe_star","ทั่วโลกรู้จัก"),("mortar_pok","ป๊อก ป๊อก!"),("plate","การเดินทางหลายร้อยปี"),("subscribe","กดติดตาม บ่าวอ้น อินดี้")],
]
for i,c in enumerate(TIMING): assert len(PLAN[i])==len(c["segs"]),(i,len(PLAN[i]),len(c["segs"]))

BGS=[((255,170,60),(220,70,40)),((40,120,190),(15,40,90)),((90,160,70),(25,80,40)),((200,150,90),(110,70,40)),((120,60,160),(40,20,80)),((240,110,40),(170,30,50)),((30,140,150),(15,60,80))]
def grad(c1,c2):
    im=Image.new("RGB",(W,H)); d=ImageDraw.Draw(im)
    for y in range(H):
        t=y/H; d.line([(0,y),(W,y)],fill=tuple(int(c1[k]*(1-t)+c2[k]*t) for k in range(3)))
    return im.convert("RGBA")
BGIM=[grad(*c) for c in BGS]

def tw(d,s,f): return d.textlength(s,font=f)
def text_c(d,cx,y,s,size,fill=WHITE,stroke=6,sc=(0,0,0),maxw=1700):
    f=font(size)
    while tw(d,s,f)>maxw and size>20: size-=2; f=font(size)
    w=tw(d,s,f); d.text((cx-w/2,y),s,font=f,fill=fill,stroke_width=stroke,stroke_fill=sc)

# ---------- sprites (drawn at 2x, downscaled)
def spr(w,h,fn):
    S=2; im=Image.new("RGBA",(w*S,h*S)); d=ImageDraw.Draw(im)
    fn(d,lambda *v:[x*S for x in v],S); return im.resize((w,h),Image.LANCZOS)
def _papaya(d,s,S):
    d.ellipse(s(20,40,300,420),fill=(70,150,50),outline=BLK,width=5*S)
    d.ellipse(s(60,80,140,200),fill=(120,200,90))
    d.rectangle(s(150,10,170,50),fill=BRN)
def _papaya_half(d,s,S):
    d.ellipse(s(20,40,300,420),fill=(255,140,40),outline=(60,130,40),width=12*S)
    d.ellipse(s(100,140,220,330),fill=(255,190,120))
    for k in range(14):
        a=k*0.45; x=160+40*math.cos(a)*1.0; y=235+70*math.sin(a)
        d.ellipse(s(x-9,y-9,x+9,y+9),fill=BLK)
def _chili(d,s,S):
    pts=[(40,60),(120,90),(200,150),(260,240),(280,320),(250,300),(190,220),(110,150),(40,110)]
    d.polygon(s(*sum(pts,())),fill=RED,outline=BLK)
    d.line(s(40,85,10,40),fill=GRN,width=14*S); d.ellipse(s(25,55,70,110),fill=GRN)
def _mortar(d,s,S):
    d.polygon(s(30,120,370,120,320,330,80,330),fill=CLAY,outline=BLK)
    d.ellipse(s(20,90,380,160),fill=(150,80,45),outline=BLK,width=4*S)
    d.ellipse(s(50,105,350,150),fill=(110,170,80))
    d.rectangle(s(110,330,290,360),fill=(160,85,50),outline=BLK,width=3*S)
    for x in range(60,340,25): d.line(s(x+10,125,x,135),fill=(240,240,190),width=4*S)
def _pestle(d,s,S):
    d.rounded_rectangle(s(30,0,80,300),radius=25*S,fill=(200,150,90),outline=BLK,width=4*S)
def _plate(d,s,S):
    d.ellipse(s(10,40,490,290),fill=(240,240,245),outline=(120,120,130),width=5*S)
    d.ellipse(s(60,70,440,260),fill=(250,250,255))
    rnd=random.Random(3)
    for k in range(70):
        x=rnd.randint(110,380); y=rnd.randint(100,220); L=rnd.randint(30,70); a=rnd.random()*3
        d.line(s(x,y,x+L*math.cos(a),y+L*math.sin(a)*0.5),fill=rnd.choice([(170,220,120),(200,235,150),(150,205,100)]),width=6*S)
    for k in range(6):
        x=rnd.randint(130,360); y=rnd.randint(110,210); d.ellipse(s(x,y,x+34,y+34),fill=(230,60,50),outline=(150,20,20),width=2*S)
    for k in range(8):
        x=rnd.randint(130,370); y=rnd.randint(110,220); d.line(s(x,y,x+40,y+6),fill=(60,150,60),width=9*S)
    for k in range(10):
        x=rnd.randint(130,370); y=rnd.randint(110,220); d.line(s(x,y,x+12,y-8),fill=(230,30,30),width=5*S)
def _ship(d,s,S):
    d.polygon(s(20,260,420,260,370,330,70,330),fill=(120,70,40),outline=BLK)
    d.rectangle(s(205,40,220,262),fill=(90,50,30))
    d.polygon(s(225,50,380,230,225,230),fill=(250,245,230),outline=BLK)
    d.polygon(s(200,70,60,230,200,230),fill=(240,235,215),outline=BLK)
    d.polygon(s(220,40,280,55,220,70),fill=RED)
def _book(d,s,S):
    d.rounded_rectangle(s(20,20,380,300),radius=12*S,fill=(140,40,40),outline=BLK,width=5*S)
    d.rectangle(s(40,40,360,280),fill=(160,55,50))
    d.rectangle(s(20,20,60,300),fill=(110,25,25))
    d.rounded_rectangle(s(110,90,330,150),radius=8*S,fill=(240,210,140))
def _crab(d,s,S):
    d.ellipse(s(80,90,320,250),fill=(200,80,40),outline=BLK,width=4*S)
    for k in range(3):
        d.line(s(90,170+k*25,20,140+k*45),fill=(180,70,35),width=12*S); d.line(s(310,170+k*25,380,140+k*45),fill=(180,70,35),width=12*S)
    d.ellipse(s(30,40,110,110),fill=(210,90,45),outline=BLK,width=3*S); d.ellipse(s(290,40,370,110),fill=(210,90,45),outline=BLK,width=3*S)
    d.ellipse(s(160,110,185,135),fill=WHITE); d.ellipse(s(215,110,240,135),fill=WHITE)
    d.ellipse(s(167,117,180,130),fill=BLK); d.ellipse(s(222,117,235,130),fill=BLK)
def _jar(d,s,S):
    d.ellipse(s(40,60,300,340),fill=(120,80,50),outline=BLK,width=5*S)
    d.rectangle(s(110,20,230,80),fill=(100,65,40),outline=BLK,width=4*S)
    d.text((95*S,170*S),"ปลาร้า",font=font(52*S),fill=(250,230,180))
def _house(d,s,S):
    d.polygon(s(20,170,220,30,420,170),fill=(120,60,30),outline=BLK)
    d.rectangle(s(60,170,380,300),fill=(180,120,70),outline=BLK,width=4*S)
    d.rectangle(s(180,200,250,300),fill=(100,55,30))
    for x in (70,160,280,360): d.rectangle(s(x,300,x+16,400),fill=(100,60,30))
    d.rectangle(s(80,200,150,250),fill=(255,230,150))
def _rice(d,s,S):
    d.chord(s(30,60,330,330),0,180,fill=(90,140,200),outline=BLK,width=5*S)
    d.ellipse(s(30,130,330,260),fill=(250,250,245),outline=BLK,width=3*S)
    rnd=random.Random(5)
    for k in range(40):
        x=rnd.randint(70,290); y=rnd.randint(150,230); d.ellipse(s(x,y,x+14,y+8),fill=(235,235,225))
def _chicken(d,s,S):
    for k,dx in enumerate((0,110,220)):
        d.line(s(60+dx,20,60+dx,360),fill=(170,130,80),width=10*S)
        d.ellipse(s(10+dx,90,110+dx,300),fill=(190,110,40),outline=(110,60,20),width=4*S)
        d.line(s(20+dx,150,100+dx,170),fill=(120,60,20),width=5*S); d.line(s(20+dx,220,100+dx,240),fill=(120,60,20),width=5*S)
def _basket(d,s,S):
    d.rounded_rectangle(s(50,80,250,330),radius=40*S,fill=(200,160,90),outline=BLK,width=5*S)
    for y in range(110,320,24): d.line(s(55,y,245,y),fill=(160,120,60),width=4*S)
    d.ellipse(s(60,40,240,120),fill=(210,170,100),outline=BLK,width=4*S)
    d.line(s(150,40,150,0),fill=BLK,width=6*S)
def _lime(d,s,S):
    d.ellipse(s(10,10,190,190),fill=(130,200,60),outline=(60,120,30),width=6*S)
    for a in range(0,360,45):
        d.line(s(100,100,100+75*math.cos(math.radians(a)),100+75*math.sin(math.radians(a))),fill=(210,240,170),width=5*S)
def _banana(d,s,S):
    d.arc(s(20,-100,340,260),20,160,fill=(250,215,60),width=60*S)
    d.ellipse(s(40,90,80,130),fill=(110,80,30))
def _bus(d,s,S):
    d.rounded_rectangle(s(10,40,590,260),radius=30*S,fill=(40,120,200),outline=BLK,width=5*S)
    for x in range(50,520,90): d.rounded_rectangle(s(x,70,x+70,140),radius=8*S,fill=(200,230,250))
    d.rectangle(s(10,180,590,200),fill=WHITE)
    for x in (100,460): d.ellipse(s(x-45,215,x+45,305),fill=BLK); d.ellipse(s(x-18,242,x+18,278),fill=(180,180,180))
def _car(d,s,S):
    d.rounded_rectangle(s(20,90,380,190),radius=30*S,fill=(230,60,60),outline=BLK,width=4*S)
    d.polygon(s(90,90,140,30,270,30,320,90),fill=(230,60,60),outline=BLK)
    d.polygon(s(110,88,150,42,200,42,200,88),fill=(200,230,250)); d.polygon(s(215,88,215,42,262,42,300,88),fill=(200,230,250))
    for x in (100,300): d.ellipse(s(x-40,160,x+40,240),fill=BLK); d.ellipse(s(x-15,185,x+15,215),fill=(190,190,190))
def _trophy(d,s,S):
    d.chord(s(60,20,340,300),0,180,fill=(250,200,40),outline=BLK,width=5*S)
    d.rectangle(s(60,20,340,160),fill=(250,200,40),outline=BLK,width=5*S)
    d.arc(s(10,40,110,180),90,270,fill=(250,200,40),width=18*S); d.arc(s(290,40,390,180),270,90,fill=(250,200,40),width=18*S)
    d.rectangle(s(180,290,220,350),fill=(220,170,30)); d.rounded_rectangle(s(110,350,290,400),radius=10*S,fill=(120,70,30),outline=BLK,width=4*S)
def _person(d,s,S,col=(60,90,180)):
    d.ellipse(s(40,0,110,70),fill=(230,190,150),outline=BLK,width=3*S)
    d.rounded_rectangle(s(25,75,125,230),radius=30*S,fill=col,outline=BLK,width=3*S)
    d.rectangle(s(40,225,65,330),fill=(50,50,60)); d.rectangle(s(85,225,110,330),fill=(50,50,60))

SP={}
SP["papaya"]=spr(320,440,_papaya); SP["papaya_half"]=spr(320,440,_papaya_half); SP["chili"]=spr(300,340,_chili)
SP["mortar"]=spr(400,370,_mortar); SP["pestle"]=spr(110,310,_pestle); SP["plate"]=spr(500,300,_plate)
SP["ship"]=spr(440,340,_ship); SP["book"]=spr(400,320,_book); SP["crab"]=spr(400,270,_crab); SP["jar"]=spr(340,350,_jar)
SP["house"]=spr(440,400,_house); SP["rice"]=spr(360,340,_rice); SP["chicken"]=spr(340,370,_chicken); SP["basket"]=spr(300,340,_basket)
SP["lime"]=spr(200,200,_lime); SP["banana"]=spr(360,200,_banana); SP["bus"]=spr(600,310,_bus); SP["car"]=spr(400,250,_car)
SP["trophy"]=spr(400,410,_trophy)
SP["person"]=[spr(150,335,lambda d,s,S,c=c:_person(d,s,S,c)) for c in [(60,90,180),(200,60,60),(60,150,80),(220,160,40)]]
def half(n,f=0.6): im=SP[n]; return im.resize((int(im.width*f),int(im.height*f)),Image.LANCZOS)
SM={k:half(k) for k in ["papaya","chili","plate","crab","lime","chicken","basket","rice","jar","mortar"]}

def put(fr,im,cx,cy,bob=0.0,t=0):
    y=cy+bob*math.sin(t*2.2)
    fr.alpha_composite(im,(int(cx-im.width/2),int(y-im.height/2)))

def bubble(fr,cx,cy,r,txt,size,col,scale=1):
    if scale<=0: return
    rr=int(r*scale); d=ImageDraw.Draw(fr)
    d.ellipse((cx-rr,cy-rr,cx+rr,cy+rr),fill=col,outline=BLK,width=6)
    f=font(max(10,size*scale)); w=tw(d,txt,f)
    d.text((cx-w/2,cy-size*scale*0.72),txt,font=f,fill=WHITE,stroke_width=4,stroke_fill=BLK)

def pop(t,start=0.0,dur=0.35):
    u=(t-start)/dur
    if u<=0: return 0
    if u>=1: return 1
    return u+0.3*math.sin(u*math.pi)

def label(fr,cx,cy,txt,size=44,bg=NAVY,fg=WHITE):
    d=ImageDraw.Draw(fr); f=font(size); w=tw(d,txt,f)
    d.rounded_rectangle((cx-w/2-22,cy-size*0.55-10,cx+w/2+22,cy+size*0.75+6),radius=18,fill=bg)
    d.text((cx-w/2,cy-size*0.62),txt,font=f,fill=fg)

def waves(d,t,y=700):
    d.rectangle((0,y,W,860),fill=(30,90,170))
    for k in range(3):
        yy=y+20+k*45; off=(t*60*(k+1))%160
        for x in range(-160,W+160,160):
            d.arc((x-off,yy-20,x-off+160,yy+20),200,340,fill=(140,200,240),width=5)

def mortar_anim(fr,cx,cy,t,speed=2.2,mix=False):
    put(fr,SP["mortar"],cx,cy+40)
    if mix:
        a=t*3; px=cx+70*math.cos(a); py=cy-150+10*math.sin(a)
    else:
        ph=(t*speed)%1.0; px=cx+20; py=cy-210+ (110*abs(math.sin(ph*math.pi)) * -1) + 60
    fr.alpha_composite(SP["pestle"],(int(px-55),int(py-150)))

def globe(fr,d,t,mode):
    cx,cy,r=960,500,300
    d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=(40,110,200),outline=(255,255,255),width=6)
    am=[(cx-250,cy-170),(cx-160,cy-200),(cx-120,cy-120),(cx-150,cy-40),(cx-110,cy+40),(cx-140,cy+170),(cx-190,cy+220),(cx-210,cy+90),(cx-250,cy)]
    asia=[(cx+60,cy-200),(cx+230,cy-170),(cx+260,cy-60),(cx+200,cy+20),(cx+150,cy+90),(cx+90,cy+30),(cx+50,cy-80)]
    hl=mode in("am",)
    d.polygon(am,fill=(255,210,60) if hl and int(t*3)%2==0 else (90,180,90),outline=BLK)
    d.polygon(asia,fill=(90,180,90),outline=BLK)
    lf=font(34)
    d.text((cx-260,cy-260),"อเมริกา",font=lf,fill=WHITE,stroke_width=4,stroke_fill=BLK)
    d.text((cx+110,cy-250),"เอเชีย",font=lf,fill=WHITE,stroke_width=4,stroke_fill=BLK)
    if mode in("mal","spread","route","star"):
        p=min(1,t/2.0); N=30
        pts=[]
        for k in range(int(N*p)+1):
            u=k/N; x=(cx-160)+(cx+170-(cx-160))*u; y=cy+60-math.sin(u*math.pi)*260
            pts.append((x,y))
        for k in range(0,len(pts)-1,2): d.line(pts[k]+pts[k+1],fill=YEL,width=8)
        if p>=1: d.polygon([(cx+170,cy+60),(cx+140,cy+30),(cx+150,cy+70)],fill=YEL)
    if mode=="mal" or mode=="spread":
        mx,my=cx+170,cy+75; rr=12+4*math.sin(t*6)
        d.ellipse((mx-rr,my-rr,mx+rr,my+rr),fill=RED,outline=WHITE,width=3)
        d.text((mx+20,my-5),"มะละกา",font=font(30),fill=WHITE,stroke_width=3,stroke_fill=BLK)
    if mode=="spread":
        for k,(dx,dy,n) in enumerate([(-130,-120,"อินเดีย"),(60,140,"อินโดนีเซีย"),(-60,-45,"ไทย")]):
            s=pop(t,1.0+k*0.5)
            if s:
                x,y=cx+170+dx,cy+75+dy; d.line((cx+170,cy+75,x,y),fill=WHITE,width=4)
                rr=10*s; d.ellipse((x-rr,y-rr,x+rr,y+rr),fill=YEL,outline=BLK,width=2)
                tx=x+14 if n!="ไทย" else x-14-tw(d,n,font(28)); d.text((tx,y-14),n,font=font(28),fill=WHITE,stroke_width=3,stroke_fill=BLK)
    if mode=="star":
        for k in range(8):
            a=t*0.8+k*math.pi/4; x=cx+(r+60)*math.cos(a); y=cy+(r+60)*math.sin(a)
            d.regular_polygon((x,y,22),5,rotation=t*90,fill=YEL,outline=BLK)

def city(d,t,col=(20,40,90),y=860):
    for k,(x,hh) in enumerate([(100,300),(260,420),(430,250),(560,480),(760,330),(1000,520),(1200,280),(1340,440),(1540,350),(1700,460)]):
        d.rectangle((x,y-hh,x+150,y),fill=col)
        for wy in range(y-hh+30,y-20,60):
            for wx in (x+25,x+85):
                if (wx+wy+int(t*2))%7: d.rectangle((wx,wy,wx+30,wy+30),fill=(255,225,120))

def road(d,t,y=760,moving=True):
    d.rectangle((0,y,W,y+100),fill=(60,60,70))
    off=int(t*400)%240 if moving else 0
    for i in range(-1,10): d.rectangle((i*240-off+40,y+45,i*240-off+160,y+57),fill=WHITE)

def visual(fr,d,key,lt,gt):
    cx=960
    if key=="plate": put(fr,SP["plate"],cx,520,10,gt); steam(d,cx,360,gt)
    elif key=="plate_q": put(fr,SP["plate"],cx-150,540,10,gt); bubble(fr,cx+330,420,110,"?",150,RED,pop(lt,0.5))
    elif key=="plate_peanut":
        put(fr,SP["plate"],cx,540,8,gt)
        for k in range(12):
            x=cx-160+(k*53)%330; y=470+(k*37)%120; d.ellipse((x,y,x+26,y+18),fill=(200,150,90),outline=(120,80,40))
        label(fr,cx,760,"รสหวานนำ + กุ้งแห้ง + ถั่วลิสง",40)
    elif key=="noodle_plate":
        put(fr,SP["plate"],cx,540,8,gt)
        for k in range(9): d.arc((cx-150+k*25,440,cx-30+k*25,560),200,340,fill=(250,250,250),width=6)
        label(fr,cx,760,"+ ขนมจีน",44)
    elif key=="ship_pc":
        waves(d,gt); x=200+((lt*120)%1300); put(fr,SP["ship"],x,560,8,gt)
        put(fr,SM["papaya"],x-40,380+10*math.sin(gt*3)); put(fr,SM["chili"],x+120,380+10*math.cos(gt*3))
    elif key in("ship","ship_chili"):
        waves(d,gt); x=250+((lt*140)%1300); put(fr,SP["ship"],x,560,8,gt)
        if key=="ship_chili": put(fr,SM["chili"],x+40,360,12,gt)
        else: label(fr,x,330,"ศตวรรษที่ 16 - 17",36)
    elif key=="two_ships":
        waves(d,gt); put(fr,SP["ship"],560+20*math.sin(gt),560,8,gt); put(fr,SP["ship"],1360-20*math.sin(gt),560,8,gt+1)
        label(fr,560,330,"โปรตุเกส",44); label(fr,1360,330,"สเปน",44); bubble(fr,960,420,80,"?",110,RED,pop(lt,0.4))
    elif key=="mortar": mortar_anim(fr,cx,520,gt)
    elif key=="mortar_mix": mortar_anim(fr,cx,520,gt,mix=True)
    elif key=="mortar_pok":
        mortar_anim(fr,cx,520,gt,speed=2.5)
        for k,(bx,by) in enumerate([(560,380),(1360,380)]): bubble(fr,bx,by,110,"ป๊อก!",60,RED,pop(lt,0.3+k*0.5))
    elif key=="papaya": put(fr,SP["papaya"],cx-220,500,12,gt); put(fr,SP["papaya_half"],cx+220,500,12,gt+1.5)
    elif key=="papaya_q": put(fr,SP["papaya"],cx-120,500,12,gt); bubble(fr,cx+260,380,120,"?",150,RED,pop(lt,0.4)); label(fr,cx-120,780,"บักหุ่ง",48,bg=DGRN)
    elif key=="papaya_shine":
        put(fr,SP["papaya_half"],cx,500,8,gt)
        for k in range(10):
            a=gt*0.6+k*math.pi/5; x=cx+300*math.cos(a); y=500+230*math.sin(a)
            d.regular_polygon((x,y,24),4,rotation=45+gt*60,fill=YEL)
    elif key=="papaya_shred":
        put(fr,SP["papaya"],cx-300,500,10,gt)
        rnd=random.Random(int(lt*6))
        for k in range(30):
            x=cx+60+rnd.randint(0,400); y=380+rnd.randint(0,300); d.line((x,y,x+60,y+12),fill=(180,225,130),width=8)
    elif key=="papaya_mortar": mortar_anim(fr,cx+180,520,gt); put(fr,SP["papaya"],cx-330,500,12,gt)
    elif key=="lime_mortar":
        mortar_anim(fr,cx+180,520,gt); put(fr,SP["lime"],cx-330,470,14,gt); put(fr,SP["lime"],cx-450,620,14,gt+1)
        label(fr,cx-380,780,"เปรี้ยว",48,bg=GRN)
    elif key=="house_mortar": put(fr,SP["house"],cx-300,500,0,gt); mortar_anim(fr,cx+300,540,gt)
    elif key=="house_jar": put(fr,SP["house"],cx-300,500,0,gt); put(fr,SP["jar"],cx+300,530,8,gt)
    elif key=="swap":
        p=min(1,max(0,(lt-0.6)/1.2)); e=0.5-0.5*math.cos(p*math.pi)
        f=font(150); w1=tw(d,"ตำ",f); w2=tw(d,"ส้ม",f)
        y=380-100*math.sin(p*math.pi)
        x_tam=cx-w1-20+(w2+40)*e; x_som=cx+20-(w1+40)*e
        d.text((x_tam,y),"ตำ",font=f,fill=YEL,stroke_width=8,stroke_fill=BLK)
        d.text((x_som,760-y),"ส้ม",font=f,fill=WHITE,stroke_width=8,stroke_fill=BLK)
        label(fr,cx,780,"ลาว/อีสาน: ตำส้ม   »   ภาคกลาง: ส้มตำ",40)
    elif key=="scroll":
        d.rounded_rectangle((cx-380,330,cx+380,720),radius=20,fill=(245,225,180),outline=BLK,width=5)
        d.ellipse((cx-420,300,cx-340,750),fill=(200,160,100),outline=BLK,width=4); d.ellipse((cx+340,300,cx+420,750),fill=(200,160,100),outline=BLK,width=4)
        text_c(d,cx,380,"กาลครั้งหนึ่ง...",70,fill=BRN,stroke=0)
        put(fr,SM["papaya"],cx,600,8,gt)
    elif key=="banana_papaya":
        put(fr,SP["banana"],cx-330,520,10,gt); put(fr,SP["papaya"],cx+300,500,10,gt+1)
        d.text((cx-60,450),"?",font=font(160),fill=WHITE,stroke_width=8,stroke_fill=BLK)
        label(fr,cx+300,780,"กล้วยกรุงเทพ",44)
    elif key=="calendar_q":
        d.rounded_rectangle((cx-230,300,cx+230,760),radius=30,fill=WHITE,outline=BLK,width=6)
        d.rounded_rectangle((cx-230,300,cx+230,410),radius=30,fill=RED); d.rectangle((cx-230,370,cx+230,410),fill=RED)
        text_c(d,cx,300+8,"พ.ศ. ?",72,stroke=0)
        n=["2200","2250","2300","2350","2400"][int(lt*3)%5]
        text_c(d,cx,500,n,150,fill=NAVY,stroke=0)
    elif key=="era":
        d.rounded_rectangle((260,500,1660,540),radius=20,fill=WHITE)
        p=min(1,lt/2.5); d.rounded_rectangle((260,500,260+1400*p,540),radius=20,fill=YEL)
        for x,n in [(460,"อยุธยา"),(1000,"ปลายอยุธยา"),(1460,"รัตนโกสินทร์")]:
            d.ellipse((x-22,498,x+22,542),fill=NAVY,outline=WHITE,width=4); text_c(d,x,570,n,46)
        put(fr,SM["papaya"],260+1400*p,420,6,gt)
    elif key=="chili":
        for k,(x,y) in enumerate([(cx-300,520),(cx,480),(cx+300,530)]): put(fr,SP["chili"],x,y,14,gt+k)
    elif key=="globe_am": globe(fr,d,lt,"am")
    elif key=="globe_mal": globe(fr,d,lt,"mal")
    elif key=="globe_spread": globe(fr,d,lt,"spread")
    elif key=="globe_route":
        globe(fr,d,lt,"route"); put(fr,SM["chili"],960+170+40,500+60-80,6,gt)
    elif key=="globe_star": globe(fr,d,lt,"star")
    elif key=="journey":
        icons=[SM["papaya"],SM["mortar"],SP["book"].resize((200,160)),SM["plate"]]
        names=["อเมริกา","อีสาน","ตำรา","ทั่วโลก"]
        for k,im in enumerate(icons):
            x=360+k*400; s=pop(lt,0.3+k*0.5)
            if s:
                put(fr,im,x,520,6,gt+k); text_c(d,x,700,names[k],44)
            if k<3 and lt>0.6+k*0.5:
                d.line((x+110,520,x+290,520),fill=YEL,width=10); d.polygon([(x+290,500),(x+320,520),(x+290,540)],fill=YEL)
    elif key=="city_plate": city(d,gt); put(fr,SP["plate"],cx,640,10,gt)
    elif key=="city": city(d,gt)
    elif key=="city_heart":
        city(d,gt)
        for k in range(7):
            y=(800-((gt*80+k*130)%600)); x=300+k*220+30*math.sin(gt+k)
            heart(d,x,y,30,RED)
        put(fr,SM["plate"],cx,700,6,gt)
    elif key=="people":
        road(d,gt,780,moving=False)
        for k in range(4):
            x=(300+k*230+lt*90)%1900; put(fr,SP["person"][k],x,620,6*abs(math.sin(gt*4+k)),0)
        city(d,gt,col=(40,60,110),y=560) if False else None
        label(fr,1500,380,"» กรุงเทพฯ",48)
    elif key=="bus":
        road(d,gt); x=-300+((lt*260)%2400); put(fr,SP["bus"],x,640,4,gt*6)
        label(fr,cx,350,"หลัง พ.ศ. 2490",56,bg=RED)
    elif key=="ring":
        d.rectangle((cx-450,560,cx+450,760),fill=(40,70,160),outline=BLK,width=5)
        for k in range(3):
            y=420+k*45; d.line((cx-450,y,cx+450,y),fill=[RED,WHITE,(40,80,220)][k],width=10)
        for x in (cx-450,cx+450): d.rectangle((x-15,380,x+15,580),fill=(200,200,200),outline=BLK,width=3)
        text_c(d,cx,620,"สนามมวย",70,fill=YEL)
        for k in range(5):
            put(fr,SM["chicken"],200+k*380 if False else 0,0) if False else None
        label(fr,cx,320,"ราว พ.ศ. 2488",44)
    elif key=="grill":
        put(fr,SP["chicken"],cx-420,500,6,gt); put(fr,SP["plate"],cx+40,560,6,gt+1); put(fr,SP["basket"],cx+450,500,6,gt+2)
        for k in range(5):
            x=cx-480+k*30; y=330-((gt*90+k*40)%140); d.ellipse((x,y,x+40,y+40),fill=(230,230,230,120))
    elif key=="stall":
        d.rectangle((cx-500,620,cx+500,780),fill=(150,90,40),outline=BLK,width=5)
        for k in range(8): d.polygon([(cx-560+k*140,300),(cx-420+k*140,300),(cx-420+k*140+0,380),(cx-560+k*140,380)],fill=[RED,WHITE][k%2])
        d.rectangle((cx-480,380,cx-460,620),fill=BRN); d.rectangle((cx+460,380,cx+480,620),fill=BRN)
        put(fr,SM["plate"],cx-200,580,0,gt); put(fr,SM["chicken"],cx+150,540,0,gt); put(fr,SM["basket"],cx+360,560,0,gt)
        for k in range(3): put(fr,SP["person"][k],cx-350+k*350,850,4*abs(math.sin(gt*3+k)),0)
    elif key in("count_papaya","count_chicken"):
        im=SM["papaya"] if key=="count_papaya" else SM["chicken"]
        im2=im.resize((im.width//2,im.height//2))
        n=min(40,int(lt*14))
        for k in range(n):
            x=380+(k%10)*120; y=360+(k//10)*120; put(fr,im2,x,y)
        num=int(min(1,lt/2.2)*(100 if key=="count_papaya" else 120))
        label(fr,1640,520,f"{num}" + ("" if key=="count_papaya" else "+"),90,bg=RED)
    elif key=="search":
        put(fr,SM["plate"],cx+250+40*math.sin(gt),560,0,gt)
        x,y=cx-150+120*math.sin(gt*1.3),500+60*math.cos(gt*1.7)
        d.ellipse((x-130,y-130,x+130,y+130),outline=WHITE,width=24); d.line((x+90,y+90,x+220,y+220),fill=WHITE,width=36)
    elif key=="three_icons":
        s=[pop(lt,0.2),pop(lt,0.8),pop(lt,1.4)]
        if s[0]:
            d.rectangle((300,520,620,680),fill=(40,70,160),outline=BLK,width=4)
            for k in range(3): d.line((300,430+k*30,620,430+k*30),fill=[RED,WHITE,(40,80,220)][k],width=8)
            text_c(d,460,720,"สนามมวย",44)
        if s[1]:
            d.line((860,700,860,330),fill=YEL,width=24); d.line((860,340,1100,340),fill=YEL,width=20)
            d.line((1080,340,1080,480),fill=BLK,width=5); d.rectangle((1050,480,1110,530),fill=ORG)
            text_c(d,960,720,"ไซต์ก่อสร้าง",44)
        if s[2]:
            d.rounded_rectangle((1380,380,1540,690),radius=20,fill=RED,outline=BLK,width=5)
            d.rectangle((1410,420,1510,500),fill=WHITE); d.arc((1520,450,1620,650),270,90,fill=BLK,width=10)
            text_c(d,1460,720,"ปั๊มน้ำมัน",44)
    elif key=="road_sign":
        road(d,gt,760,moving=True)
        d.rectangle((cx-10,420,cx+10,760),fill=(150,150,150))
        d.rounded_rectangle((cx-420,280,cx+420,470),radius=16,fill=(20,120,60),outline=WHITE,width=6)
        text_c(d,cx,292,"ถนนมิตรภาพ",62,stroke=0)
        text_c(d,cx,380,"กรุงเทพฯ  -  อีสาน",44,fill=YEL,stroke=0)
        x=-300+((lt*300)%2400); put(fr,SP["car"],x,720,3,gt*5)
    elif key=="road_car":
        road(d,gt,760)
        put(fr,SP["car"],cx-200,700,4,gt*6); put(fr,SP["bus"],cx+400,680,3,gt*6)
        for k in range(6):
            x=(1900-((gt*500+k*330)%2200)); d.line((x,600+k*20,x+120,600+k*20),fill=(255,255,255),width=5)
    elif key=="book" or key=="book_glow":
        if key=="book_glow":
            r=280+20*math.sin(gt*3); d.ellipse((cx-r,520-r,cx+r,520+r),fill=(255,240,150))
        put(fr,SP["book"],cx,520,8,gt); text_c(d,cx+20,456,"ตำราอาหาร",30,fill=BRN,stroke=0)
    elif key in("book_2451","book_2472"):
        put(fr,SP["book"],cx-250,520,8,gt); text_c(d,cx-230,456,"ตำราอาหาร",30,fill=BRN,stroke=0)
        yr=key[-4:]; s=pop(lt,0.4)
        if s: label(fr,cx+330,520,"พ.ศ. "+yr,int(90*min(s,1.15)),bg=RED)
        if key=="book_2451": label(fr,cx-250,760,"แม่ครัวหัวป่าก์",40)
    elif key=="book_x":
        put(fr,SP["book"],cx-300,520,8,gt); put(fr,SP["papaya"],cx+300,500,8,gt)
        s=pop(lt,0.5)
        if s:
            L=int(200*s); d.line((cx+300-L,500-L,cx+300+L,500+L),fill=RED,width=36); d.line((cx+300-L,500+L,cx+300+L,500-L),fill=RED,width=36)
    elif key=="crab_tamarind":
        put(fr,SP["crab"],cx-250,520,8,gt)
        for k in range(3):
            x=cx+200+k*60; y=420+k*50
            d.rounded_rectangle((x,y,x+260,y+60),radius=30,fill=(140,90,50),outline=BLK,width=4)
        label(fr,cx+330,720,"มะขาม",44)
    elif key=="rice_plate": put(fr,SP["rice"],cx-280,520,8,gt); put(fr,SP["plate"],cx+260,540,8,gt+1); text_c(d,cx-10,470,"+",120)
    elif key=="shrimp_peanut":
        for k in range(6):
            x=cx-500+k*80; y=500+30*math.sin(gt*2+k)
            d.arc((x,y,x+90,y+90),30,300,fill=(240,120,90),width=24)
        for k in range(10):
            x=cx+150+(k%5)*80; y=440+(k//5)*90+10*math.sin(gt*2+k); d.ellipse((x,y,x+60,y+40),fill=(210,160,100),outline=(120,80,40),width=3)
        label(fr,cx-300,720,"กุ้งแห้ง",44); label(fr,cx+330,720,"ถั่วลิสง",44)
    elif key=="road_city":
        city(d,gt,col=(30,50,100),y=700); road(d,gt,760)
        put(fr,SM["plate"],200+((lt*150)%1500),660,8,gt)
    elif key=="grid":
        names=["ตำไทย","ตำปู","ตำปลาร้า","ตำซั่ว","ตำแตง","ตำผลไม้"]
        for k,n in enumerate(names):
            x=440+(k%3)*520; y=430+(k//3)*250; s=pop(lt,0.2+k*0.25)
            if s:
                put(fr,SM["plate"],x,y,5,gt+k); label(fr,x,y+105,n,36)
    elif key=="crab_jar": put(fr,SP["crab"],cx-300,540,8,gt); put(fr,SP["jar"],cx+300,520,8,gt+1)
    elif key=="fruits":
        # cucumber
        d.rounded_rectangle((cx-620,440,cx-320,560),radius=60,fill=(60,140,60),outline=BLK,width=5)
        for k in range(5): d.line((cx-590+k*60,470,cx-570+k*60,530),fill=(120,190,110),width=6)
        # mango
        d.ellipse((cx-150,400,cx+150,620),fill=(250,190,40),outline=BLK,width=5)
        put(fr,SP["banana"],cx+460,520,8,gt)
        for x,n in [(cx-470,"แตง"),(cx,"มะม่วง"),(cx+460,"กล้วย")]: label(fr,x,720,n,44)
    elif key=="taste":
        r=260; cy=520; cols=[GRN,RED,(60,120,220),(240,150,40)]; ns=["เปรี้ยว","เผ็ด","เค็ม","หวาน"]
        rot=gt*15
        for k in range(4):
            d.pieslice((cx-r,cy-r,cx+r,cy+r),rot+k*90,rot+(k+1)*90,fill=cols[k],outline=WHITE,width=6)
        for k in range(4):
            a=math.radians(rot+k*90+45); x=cx+r*0.6*math.cos(a); y=cy+r*0.6*math.sin(a)
            f=font(44); w=tw(d,ns[k],f); d.text((x-w/2,y-30),ns[k],font=f,fill=WHITE,stroke_width=4,stroke_fill=BLK)
        d.ellipse((cx-60,cy-60,cx+60,cy+60),fill=WHITE,outline=BLK,width=4)
    elif key=="chicken_rice": put(fr,SP["chicken"],cx-260,520,8,gt); put(fr,SP["basket"],cx+260,520,8,gt+1); text_c(d,cx-20,440,"+",120)
    elif key=="ranking":
        d.rounded_rectangle((cx-420,300,cx+420,800),radius=24,fill=WHITE,outline=BLK,width=6)
        text_c(d,cx,315,"50 อาหารอร่อยที่สุดในโลก",44,fill=NAVY,stroke=0)
        for k in range(6):
            y=400+k*62; n=43+k; hl=(n==46)
            if True:
                g=int(4*abs(math.sin(gt*4))) if hl else 0
                d.rounded_rectangle((cx-380-g,y-g,cx+380+g,y+50+g),radius=12,fill=YEL if hl else (230,230,235))
                d.text((cx-360,y+2),f"#{n}",font=font(38),fill=NAVY)
                d.text((cx-220,y+2),"ส้มตำ (ไทย)" if hl else "•••••••",font=font(38),fill=NAVY)
    elif key=="trophy":
        put(fr,SP["trophy"],cx,520,8,gt); s=pop(lt,0.3)
        if s: text_c(d,cx,390,"#46",int(110*min(s,1.15)),fill=RED,stroke=6,sc=WHITE)
    elif key=="bowl_star":
        put(fr,SP["plate"],cx,540,8,gt)
        for k in range(5):
            s=pop(lt,0.3+k*0.2); x=cx-320+k*160
            if s: d.regular_polygon((x,330,40*s),5,rotation=-90/5,fill=YEL,outline=BLK)
        label(fr,cx,760,"สลัดที่ดีที่สุดในโลก",44)
    elif key=="subscribe":
        s=pop(lt,0.3)
        if s:
            bw,bh=int(720*min(s,1.1)),int(180*min(s,1.1))
            d.rounded_rectangle((cx-bw//2,460-bh//2,cx+bw//2,460+bh//2),radius=bh//2,fill=RED,outline=WHITE,width=8)
            f=font(int(96*min(s,1.1))); w=tw(d,"กดติดตาม",f); d.text((cx-w/2,460-int(66*min(s,1.1))),"กดติดตาม",font=f,fill=WHITE)
        text_c(d,cx,620,"บ่าวอ้น อินดี้",110,fill=YEL)
        put(fr,SM["plate"],330,560,10,gt); put(fr,SM["mortar"],1600,560,10,gt+1)
    else:
        raise ValueError(key)

def heart(d,x,y,r,col):
    d.ellipse((x-r,y-r,x,y),fill=col); d.ellipse((x,y-r,x+r,y),fill=col); d.polygon([(x-r,y-r/2),(x+r,y-r/2),(x,y+r)],fill=col)
def steam(d,x,y,t):
    for k in range(3):
        xx=x-80+k*80
        pts=[(xx+15*math.sin(t*2+j*0.6+k),y-j*12) for j in range(10)]
        d.line(pts,fill=(255,255,255),width=5)

def bgdeco(fr,d,i,gt):
    rnd=random.Random(i)
    for k in range(10):
        x=(rnd.randint(0,W)+gt*rnd.randint(8,25))%(W+200)-100; y=rnd.randint(140,880)+20*math.sin(gt*0.5+k)
        r=rnd.randint(20,60); d.ellipse((x-r,y-r,x+r,y+r),outline=(255,255,255,60),width=4)

def header(d,chap):
    f=font(40); s="ประวัติส้มตำ"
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
    size=int(70); f=font(size)
    while tw(d,txt,f)>1600: size-=2; f=font(size)
    w=tw(d,txt,f); y=130-(1-s)*30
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
    if kind=="title" or kind=="pad":
        if kind=="pad":
            caption(d,"ส้มตำ",1); put(fr,SP["plate"],960,520,10,gt)
        else:
            p=pop(lt_block,0.2,0.5)
            if p:
                text_c(d,960,300,f"บทที่ {i}",int(80*min(p,1.1)),fill=WHITE)
                text_c(d,960,420,TIMING[i]["name"],int(110*min(p,1.1)),fill=YEL,stroke=8)
            put(fr,SM["papaya"],420,720,10,gt); put(fr,SM["chili"],1500,720,10,gt+1); put(fr,SM["mortar"],960,760,6,gt+2)
        header(d,i if kind=="title" else 0)
        return fr.convert("RGB")
    if kind=="end":
        visual(fr,d,"subscribe",lt_block+3,gt); header(d,6)
        return fr.convert("RGB")
    segs=TIMING[i]["segs"]; at=lt_block
    k=0
    for j,(a,b,_) in enumerate(segs):
        if at>=a: k=j
    a=segs[k][0] if k>0 else 0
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
        # between lines: keep previous line
        prev=[s for (sa,sb,s) in segs if sb<=at]
        sub=prev[-1] if prev and at<segs[-1][1]+0.3 else None
    subtitle(d,sub)
    return fr.convert("RGB")

def build_audio():
    parts=[]; cmd=["ffmpeg","-y","-loglevel","error"]
    flt=[]; inputs=0
    # chime
    subprocess.run(["ffmpeg","-y","-loglevel","error","-f","lavfi","-i","sine=frequency=880:duration=0.6","-f","lavfi","-i","sine=frequency=1320:duration=0.6",
        "-filter_complex","[0]afade=t=out:st=0.05:d=0.55,volume=0.18[a];[1]adelay=180,afade=t=out:st=0.2:d=0.6,volume=0.12[b];[a][b]amix=2:normalize=0","-ar","44100","-ac","1",f"{B}/chime.wav"],check=True)
    ins=[]; fl=[]
    for i in range(len(TIMING)):
        ins+=["-i",f"{B}/audio/ch{i}.mp3"]
    ins+=["-i",f"{B}/chime.wav"]
    n=len(TIMING)
    for i in range(n):
        ms=int(audio_offsets[i]*1000)
        fl.append(f"[{i}]aresample=44100,aformat=channel_layouts=mono,adelay={ms}[v{i}]")
    titles=[b for b in blocks if b[0]=="title"]
    fl.append(f"[{n}]asplit={len(titles)}"+"".join(f"[c{k}]" for k in range(len(titles))))
    for k,b in enumerate(titles):
        fl.append(f"[c{k}]adelay={int((b[1]+GAP)*1000)}[d{k}]")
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

if __name__=="__main__":
    mode=sys.argv[1]
    if mode=="info": print("TOTAL",TOTAL,audio_offsets)
    elif mode=="stills":
        for x in sys.argv[2:]:
            render(float(x)).save(f"{B}/still_{x}.jpg",quality=85)
    elif mode=="audio": build_audio()
    elif mode=="part":
        # part idx of nparts
        idx=int(sys.argv[2]); n=int(sys.argv[3]); N=int(round(TOTAL*FPS))
        chunk=math.ceil(N/n); render_range(idx,idx*chunk,min(N,(idx+1)*chunk))
