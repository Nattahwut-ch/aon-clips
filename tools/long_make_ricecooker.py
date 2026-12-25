import math, subprocess, sys, os, json, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
# Long landscape video: "ย้อนเวลา ประวัติหม้อหุงข้าว" — time-travel era-by-era style (distinct palette per era). 1920x1080.
W,H,FPS=1920,1080,25
F="/usr/share/fonts/opentype/tlwg/Loma-Bold.otf"
_fc={}
def font(s):
    s=int(s)
    if s not in _fc: _fc[s]=ImageFont.truetype(F,s,layout_engine=ImageFont.Layout.RAQM)
    return _fc[s]
B="/home/claude/build"
WHITE=(255,255,255); BLK=(18,18,28); INK=(25,22,45); RED=(225,55,50); GOLD=(255,200,40); CYAN=(60,230,240)
SKIN=(240,200,160); CLAY=(190,95,55); CLAYD=(140,65,35); ALU=(200,205,212); ALUD=(140,146,156); BAMBOO=(120,170,70)
RICE=(252,250,240); GREEN=(80,200,90); LCD=(150,255,150)
TOPIC="ย้อนเวลา ประวัติหม้อหุงข้าว"
ERA_NAMES=[None,"ยุคที่ 1","ยุคที่ 2","ยุคที่ 3","ยุคที่ 4","ยุคที่ 5","ยุคที่ 6",None]
ERA_SHORT=["โบราณ","เตาถ่าน","ค.ศ. 1920s","ค.ศ. 1955","1960–88","วันนี้"]
ERA_YEAR=[None,"ยุคโบราณ","ยุคเตาถ่าน","ค.ศ. 1920–1954","ค.ศ. 1955","ค.ศ. 1956–1988","วันนี้",None]

TIMING=json.load(open(f"{B}/timing.json"))
DISP={"สามพันสองร้อยเยน":"3,200 เยน","สองแสนเครื่อง":"200,000 เครื่อง","วันที่สิบ ธันวาคม ปีหนึ่งพันเก้าร้อยห้าสิบห้า":"วันที่ 10 ธันวาคม ค.ศ. 1955",
      "หนึ่งร้อยองศา":"100 องศา","ยี่สิบนาที":"20 นาที","ไอเอช":"IH","ปี 1955":"ปี ค.ศ. 1955","ปี 1965":"ปี ค.ศ. 1965","ปี 1983":"ปี ค.ศ. 1983","ปี 1988":"ปี ค.ศ. 1988"}
def disp(s):
    for a,b in DISP.items(): s=s.replace(a," "+b+" ")
    s=" ".join(s.split()); return s.replace("ปี ค.ศ.","ปี ค.ศ.")
for c in TIMING:
    c["name"]=c["name"].replace("ไอเอช","IH")
    for s in c["segs"]: s[2]=disp(s[2])
NCH=len(TIMING)
LEAD=0.4; GAP=0.5; TITLE=4.0; ENDPAD=3.0
blocks=[]; t=0.0; audio_offsets=[]
blocks.append(("pad",t,LEAD,0)); t+=LEAD
for i,c in enumerate(TIMING):
    if i>0:
        blocks.append(("title",t,GAP+TITLE,i)); t+=GAP+TITLE
    audio_offsets.append(t)
    blocks.append(("chap",t,c["dur"],i)); t+=c["dur"]
blocks.append(("end",t,ENDPAD,NCH-1)); t+=ENDPAD
TOTAL=t

PLAN=[
[("kitchen_cooker","กดปุ่มเดียว"),("rice_bowl","ข้าวสวยร้อนๆ"),("button_zoom","ปุ่มนี้ มีเรื่องเล่า"),("stove_watch","เฝ้าหม้อ เฝ้าไฟ"),("burnt","ไหม้ติดก้นหม้อ!"),("q_cooker","หุงเอง ปิดไฟเอง?"),("woman_lab","แม่บ้านที่ญี่ปุ่น"),("thermo100","น้ำเดือด 100°C"),("host_machine","บ่าวอ้น + เครื่องย้อนเวลา"),("timeline_all","เดินทางข้าม 6 ยุค"),("warp","ออกเดินทาง!")],
[("ancient_land","ยังไม่มีแก๊ส ไม่มีไฟฟ้า"),("claypot_q","หุงในหม้อดิน?"),("scholar","นักวิชาการตั้งข้อสังเกต"),("banchiang","หม้อลายเขียนสีบ้านเชียง"),("ritual","ใช้ในพิธีฝังศพ"),("claypot_leak","จุดอ่อน: น้ำซึม"),("shards","เทคโนโลยีขั้นสูง"),("villager_q","ชาวบ้านหุงด้วยอะไร?"),("bamboo_fire","หลามในกระบอกไม้ไผ่"),("khaolam","ข้าวหลาม ทุกวันนี้"),("steam_later","การนึ่ง มาทีหลัง"),("steam_diagram","น้ำ » ไอน้ำ » ข้าว"),("huad","หวด นึ่งข้าวเหนียว"),("note_era1","ยุค 1: ไม้ไผ่ + นึ่ง")],
[("charcoal_kitchen","ครัวยุคเตาถ่าน"),("claypot_fragile","บาง • เปราะ"),("stir_careful","ค่อยๆ ริน"),("alupot","หม้ออะลูมิเนียม"),("title_chetnam","ข้าวเช็ดน้ำ"),("wash_rice","ซาวข้าว เติมน้ำเยอะๆ"),("boil_over","เดือดจนฟองล้น"),("skim","ตักมอดทิ้ง"),("ash","ขี้เถ้า ช่วยลดไฟ"),("grains_swell","เม็ดข้าวบาน"),("tilt_pour","เอียงหม้อ รินน้ำข้าว"),("dong","หมุนหม้อ บนไฟอ่อน"),("dong_word","การดงข้าว"),("cups_steam","นึ่งในถ้วยเล็ก"),("restaurant_cups","ร้านอาหารไทยวันนี้"),("tired_cook","ต้องเฝ้าเตาตลอด")],
[("sea_jp","ข้ามทะเล สู่ญี่ปุ่น"),("kamado","เตาคามาโดะ"),("tired_cook","เหนื่อยเหมือนกัน"),("year1920","ทศวรรษ 1920"),("three_firms","3 บริษัททดลอง"),("coil_tub","ขดลวด ในถังไม้"),("problem","ปัญหาใหญ่!"),("no_off","ปิดไฟเองไม่เป็น"),("raw_burnt","ดิบ หรือ ไหม้"),("sales_down","ขายไม่ออก"),("toshiba_goal","หุงเสร็จ ตัดไฟเอง"),("yamada","โชโงะ ยามาดะ"),("factory","โรงงานครอบครัวมินามิ"),("yoshitada","โยชิทาดะ มินามิ"),("wife","ภรรยาของเขา")],
[("fumiko_home","บ้านคุณฟูมิโกะ"),("tv_doc","สารคดีโทรทัศน์ญี่ปุ่น"),("calendar5","ทดลองราว 5 ปี"),("notebook","น้ำ • อุณหภูมิ • เวลา"),("eureka","สูตรสำคัญ!"),("formula20","เดือด + 20 นาที"),("tests","ทดสอบสุดขั้ว"),("roof_sun","หลังคา • ห้องอาบน้ำ"),("kotatsu","โคทัตสึ"),("how_q","รู้ได้ยังไงว่าสุก?"),("double_pot","หม้อ 2 ชั้น"),("hold100","ค้างที่ 100°C"),("rise","น้ำหมด » เกิน 100°C"),("bimetal","ไบเมทัล ตัดไฟ!"),("timer20","น้ำ 1 ถ้วย ~ 20 นาที"),("date1955","10 ธ.ค. 1955"),("price","3,200 เยน ~ 1/3 เงินเดือน"),("sales_up",">200,000 เครื่อง/เดือน"),("revolution","ปฏิวัติครัว")],
[("speed","ทศวรรษ 1960"),("matsushita56","1956 มัตสึชิตะ"),("boom60","ขายดีขึ้นมาก"),("timer_warm","ตั้งเวลา + อุ่นข้าว"),("zoji65","1965 อุ่นได้หลายชั่วโมง"),("morning_evening","เช้า » เย็น ยังอุ่น"),("chip70","ปลายทศวรรษ 1970"),("fine_control","คุมไฟละเอียดขึ้น"),("micom83","1983 ฟัซซีลอจิก"),("first_fuzzy","เครื่องใช้รุ่นแรกๆ"),("fuzzy_dial","ไม่ใช่แค่ เปิด/ปิด"),("ih88","1988 ระบบ IH"),("ih_waves","ไฟฟ้าเหนี่ยวนำ"),("heater_old","ไม่ใช่แค่แผ่นความร้อน")],
[("home_arrive","กลับบ้านเรา"),("replace","ไฟฟ้า แทน อะลูมิเนียม"),("every_home","แทบทุกบ้าน"),("before","ก่อน: เฝ้าเตา"),("after","ตอนนี้: กดปุ่ม"),("one_step","ขั้นตอนเดียว"),("wisdom","ภูมิปัญญาเก่ายังอยู่"),("khaolam_huad","ข้าวหลาม • หวด"),("chetnam_home","ข้าวเช็ดน้ำ ร่วนสวย"),("restaurant_cups","นึ่งในถ้วยดิน"),("old_new","เก่า + ใหม่")],
[("recap0","สรุปการเดินทาง"),("recap1","ยุค 1"),("recap2","ยุค 2"),("recap3","ยุค 3"),("recap4","ยุค 4"),("recap5","ยุค 5"),("recap6","ยุค 6"),("remember","ขอบคุณคุณฟูมิโกะ"),("comment","คอมเมนต์บอกบ่าวอ้น"),("subscribe","กดติดตาม บ่าวอ้น อินดี้")],
]
for i,c in enumerate(TIMING): assert len(PLAN[i])==len(c["segs"]),(i,len(PLAN[i]),len(c["segs"]))

# era palettes (top,bottom) + accent
BGS=[((25,15,70),(70,30,120)),((120,70,35),(210,150,90)),((45,38,40),(120,70,45)),((95,75,55),(190,165,120)),((150,215,200),(250,240,215)),((200,110,40),(240,190,90)),((120,190,240),(235,245,250)),((25,15,70),(70,30,120))]
ACC=[CYAN,(255,190,90),(255,120,40),(240,215,160),(225,60,70),(120,240,140),(30,120,220),CYAN]
PANEL=[(20,20,50),(90,45,20),(30,25,25),(70,55,40),(30,90,90),(90,45,20),(20,60,120),(20,20,50)]
def grad(c1,c2,w=W,h=H):
    im=Image.new("RGB",(w,h)); d=ImageDraw.Draw(im)
    for y in range(h):
        u=y/h; d.line([(0,y),(w,y)],fill=tuple(int(c1[k]*(1-u)+c2[k]*u) for k in range(3)))
    return im.convert("RGBA")
BGIM=[grad(*c) for c in BGS]
# static era textures
def _tex(i):
    im=Image.new("RGBA",(W,H)); d=ImageDraw.Draw(im); rnd=random.Random(i)
    if i==1:
        for k in range(500): x,y=rnd.randint(0,W),rnd.randint(0,H); r=rnd.randint(2,6); d.ellipse((x-r,y-r,x+r,y+r),fill=(90,50,20,40))
        d.polygon([(0,900),(300,700),(600,820),(900,640),(1300,800),(1600,690),(1920,780),(1920,1080),(0,1080)],fill=(110,70,35,90))
    elif i==3:
        for k in range(2500): x,y=rnd.randint(0,W),rnd.randint(0,H); d.point((x,y),fill=(40,30,20,70))
    elif i==4:
        for y in range(240,900,90):
            for x in range(40+(y//90)%2*45,W,90): d.ellipse((x-10,y-10,x+10,y+10),fill=(255,255,255,90))
    elif i==5:
        for k,c in enumerate([(230,120,40,60),(250,170,60,60),(160,80,30,60)]): d.rectangle((0,780+k*40,W,820+k*40),fill=c)
    elif i==6:
        for x in range(0,W,120):
            for y in range(220,900,120): d.rectangle((x+2,y+2,x+118,y+118),outline=(255,255,255,70),width=3)
    return im
TEX=[_tex(i) for i in range(8)]

def tw(d,s,f): return d.textlength(s,font=f)
def text_c(d,cx,y,s,size,fill=WHITE,stroke=6,sc=BLK,maxw=1700):
    f=font(size)
    while tw(d,s,f)>maxw and size>20: size-=2; f=font(size)
    w=tw(d,s,f); d.text((cx-w/2,y),s,font=f,fill=fill,stroke_width=stroke,stroke_fill=sc)
def spr(w,h,fn):
    S=2; im=Image.new("RGBA",(w*S,h*S)); d=ImageDraw.Draw(im)
    fn(d,lambda *v:[x*S for x in v],S); return im.resize((w,h),Image.LANCZOS)

# ---------- sprites
def _cooker(d,s,S,body=(250,250,252),trim=(220,60,60)):  # 360x330 modern rice cooker
    d.rounded_rectangle(s(30,110,330,310),radius=70*S,fill=body,outline=BLK,width=5*S)
    d.chord(s(40,30,320,200),180,360,fill=body,outline=BLK,width=5*S)
    d.rectangle(s(40,105,320,122),fill=trim,outline=BLK,width=3*S)
    d.rounded_rectangle(s(130,170,230,250),radius=14*S,fill=(60,70,90),outline=BLK,width=3*S)
    d.ellipse(s(150,190,170,210),fill=(255,90,60)); d.ellipse(s(190,190,210,210),fill=(90,230,110))
    d.rounded_rectangle(s(155,40,205,62),radius=10*S,fill=(200,200,210),outline=BLK,width=3*S)
def _retro(d,s,S):  # 320x330 1955 cooker: aluminium drum, dial
    d.rounded_rectangle(s(40,90,280,300),radius=20*S,fill=(215,220,225),outline=BLK,width=5*S)
    d.ellipse(s(30,60,290,120),fill=(230,233,238),outline=BLK,width=5*S); d.ellipse(s(140,40,180,75),fill=(60,60,70),outline=BLK,width=3*S)
    for x in (60,260): d.rectangle(s(x-10,295,x+10,325),fill=(80,80,90))
    d.ellipse(s(120,170,200,250),fill=(250,240,210),outline=BLK,width=4*S); d.line(s(160,210,185,185),fill=RED,width=5*S)
    d.rectangle(s(40,140,280,150),fill=(225,60,70))
def _claypot(d,s,S,col=CLAY,paint=False):  # 320x300
    d.ellipse(s(20,60,300,290),fill=col,outline=BLK,width=5*S)
    d.rounded_rectangle(s(90,30,230,80),radius=10*S,fill=col,outline=BLK,width=5*S); d.ellipse(s(80,20,240,50),fill=CLAYD,outline=BLK,width=4*S)
    if paint:
        for k in range(5):
            x=60+k*50; d.arc(s(x-25,130,x+25,180),180,360,fill=(170,40,30),width=7*S); d.arc(s(x,170,x+50,220),0,180,fill=(170,40,30),width=7*S)
def _alupot(d,s,S):  # 360x260
    d.rounded_rectangle(s(50,70,310,240),radius=30*S,fill=ALU,outline=BLK,width=5*S)
    d.ellipse(s(40,40,320,100),fill=(225,228,235),outline=BLK,width=5*S); d.ellipse(s(160,25,200,55),fill=ALUD,outline=BLK,width=3*S)
    for x in (10,300): d.rounded_rectangle(s(x,95,x+50,125),radius=12*S,fill=ALUD,outline=BLK,width=4*S)
    d.line(s(70,150,290,150),fill=(170,175,185),width=3*S)
def _bamboo(d,s,S):  # 150x440
    d.rounded_rectangle(s(30,10,120,430),radius=20*S,fill=BAMBOO,outline=BLK,width=5*S)
    for y in (120,260,400): d.line(s(30,y,120,y),fill=(70,110,40),width=7*S)
    d.ellipse(s(35,0,115,30),fill=(240,230,190),outline=BLK,width=3*S)
def _stove(d,s,S):  # 300x260 charcoal stove (ang-lo)
    d.polygon(s(30,60,270,60,240,250,60,250),fill=(160,85,50),outline=BLK)
    d.rectangle(s(30,50,270,70),fill=(120,60,35),outline=BLK,width=3*S)
    d.rounded_rectangle(s(110,150,190,220),radius=10*S,fill=(40,20,10),outline=BLK,width=3*S)
    for k in range(5): x=125+k*14; d.ellipse(s(x-9,175,x+9,195),fill=(255,120,40))
def _huad(d,s,S):  # 280x380 cone basket on pot
    d.ellipse(s(40,230,240,370),fill=(170,170,180),outline=BLK,width=5*S)
    d.polygon(s(40,30,240,30,160,260,120,260),fill=(215,175,100),outline=BLK)
    for k in range(8): d.line(s(45+k*25,35,125+k*5,255),fill=(160,120,60),width=3*S)
    for y in range(60,250,30): d.line(s(40+(y-30)*0.35,y,240-(y-30)*0.35,y),fill=(170,130,70),width=3*S)
def _cup(d,s,S):  # 140x100
    d.chord(s(10,-40,130,90),0,180,fill=(170,90,55),outline=BLK,width=4*S); d.ellipse(s(10,15,130,40),fill=RICE,outline=BLK,width=3*S)
def _kamado(d,s,S):  # 460x320
    d.rounded_rectangle(s(20,100,440,310),radius=30*S,fill=(200,190,170),outline=BLK,width=5*S)
    for x in (130,330):
        d.ellipse(s(x-80,80,x+80,130),fill=(60,50,45),outline=BLK,width=4*S)
        d.chord(s(x-90,20,x+90,140),180,360,fill=(60,60,65),outline=BLK,width=4*S); d.rectangle(s(x-60,0,x+60,30),fill=(150,110,70),outline=BLK,width=3*S)
        d.chord(s(x-45,210,x+45,320),180,360,fill=(30,20,15));
        for k in range(3): d.ellipse(s(x-30+k*20,270,x-15+k*20,290),fill=(255,130,40))
def _tub(d,s,S):  # 300x280 wooden tub with coil
    d.polygon(s(30,40,270,40,245,270,55,270),fill=(190,140,80),outline=BLK)
    for x in range(60,260,40): d.line(s(x,42,x-5+(x-150)*-0.1,268),fill=(150,100,50),width=3*S)
    for y in (90,220): d.line(s(35+(y-40)*0.1,y,265-(y-40)*0.1,y),fill=(90,90,100),width=8*S)
    pts=[]
    for k in range(40): pts+=[80+k*3.5,180+18*math.sin(k*0.9)]
    d.line(s(*pts),fill=(255,110,40),width=6*S)
    d.line(s(150,40,150,-5),fill=BLK,width=4*S)
def _factory(d,s,S):  # 480x330
    d.rectangle(s(20,140,460,320),fill=(150,110,90),outline=BLK,width=5*S)
    for k in range(3): d.polygon(s(20+k*147,140,20+k*147,70,167+k*147,140),fill=(120,85,70),outline=BLK)
    d.rectangle(s(380,20,420,140),fill=(110,80,70),outline=BLK,width=4*S)
    for x in (60,170,280): d.rectangle(s(x,190,x+70,250),fill=(250,220,140),outline=BLK,width=3*S)
    d.rectangle(s(380,240,430,320),fill=(80,60,50),outline=BLK,width=3*S)
def _woman(d,s,S,col=(70,110,170),apron=(250,245,235)):  # 170x350
    d.ellipse(s(50,0,120,70),fill=SKIN,outline=BLK,width=3*S); d.chord(s(44,-8,126,52),180,360,fill=BLK); d.ellipse(s(72,-22,100,6),fill=BLK)
    d.polygon(s(40,80,130,80,155,335,15,335),fill=col,outline=BLK)
    d.rectangle(s(55,150,115,320),fill=apron,outline=BLK,width=3*S)
def _person(d,s,S,col=(60,90,180),hair=BLK):  # 150x335
    d.ellipse(s(40,0,110,70),fill=SKIN,outline=BLK,width=3*S); d.chord(s(38,-4,112,50),180,360,fill=hair)
    d.rounded_rectangle(s(25,75,125,230),radius=30*S,fill=col,outline=BLK,width=3*S)
    d.rectangle(s(40,225,65,330),fill=(50,50,60)); d.rectangle(s(85,225,110,330),fill=(50,50,60))
def _suit(d,s,S):  # 150x335 man in suit+glasses
    _person(d,s,S,(60,60,75))
    d.polygon(s(60,78,90,78,75,140),fill=WHITE); d.line(s(75,85,75,135),fill=RED,width=5*S)
    for x in (58,92): d.ellipse(s(x-12,28,x+12,48),outline=BLK,width=3*S)
def _book(d,s,S,col=(150,40,50)):  # 300x220
    d.rounded_rectangle(s(10,30,290,210),radius=10*S,fill=col,outline=BLK,width=4*S)
    d.rectangle(s(30,40,280,195),fill=(245,235,210)); d.line(s(150,40,150,195),fill=(150,140,120),width=3*S)
    for y in range(60,190,22): d.line(s(45,y,135,y),fill=(170,160,140),width=3*S); d.line(s(165,y,265,y),fill=(170,160,140),width=3*S)
def _thermo(d,s,S):  # 130x430
    d.rounded_rectangle(s(40,10,90,360),radius=25*S,fill=WHITE,outline=BLK,width=5*S); d.ellipse(s(15,330,115,430),fill=RED,outline=BLK,width=5*S)
    for y in range(60,330,30): d.line(s(90,y,110,y),fill=BLK,width=3*S)
def _chip(d,s,S):  # 280x280
    d.rounded_rectangle(s(50,50,230,230),radius=14*S,fill=(40,45,55),outline=BLK,width=5*S)
    for k in range(6):
        p=70+k*28
        for a,b,c,e in ((p,20,p,50),(p,230,p,260),(20,p,50,p),(230,p,260,p)): d.line(s(a,b,c,e),fill=(220,190,90),width=6*S)
    d.rectangle(s(95,95,185,185),fill=(70,80,95)); d.text(s(103,112),"CPU",font=font(34*S),fill=LCD)
def _house(d,s,S):  # 440x380
    d.polygon(s(20,170,220,20,420,170),fill=(200,70,60),outline=BLK)
    d.rectangle(s(60,165,380,370),fill=(250,235,200),outline=BLK,width=5*S)
    d.rectangle(s(180,250,260,370),fill=(140,90,50),outline=BLK,width=4*S)
    for x in (85,290): d.rectangle(s(x,200,x+70,260),fill=(170,220,250),outline=BLK,width=4*S)
def _host(d,s,S):  # บ่าวอ้น host 300x470
    d.rounded_rectangle(s(55,250,245,460),radius=50*S,fill=(240,120,40),outline=BLK,width=5*S)
    d.text(s(108,300),"อ้น",font=font(48*S),fill=WHITE)
    d.ellipse(s(40,30,260,250),fill=SKIN,outline=BLK,width=5*S)
    d.chord(s(36,10,264,170),180,360,fill=(30,110,200),outline=BLK,width=5*S); d.rectangle(s(150,80,290,105),fill=(30,110,200),outline=BLK,width=4*S)
    for x in (110,190): d.ellipse(s(x-16,135,x+16,170),fill=BLK); d.ellipse(s(x-6,140,x+4,152),fill=WHITE)
    d.arc(s(100,165,200,225),20,160,fill=BLK,width=6*S)
    d.ellipse(s(60,175,95,200),fill=(250,150,150)); d.ellipse(s(205,175,240,200),fill=(250,150,150))
    # goggles for time travel
    d.rounded_rectangle(s(60,60,240,100),radius=18*S,fill=(90,60,40),outline=BLK,width=3*S)
    for x in (110,190): d.ellipse(s(x-24,58,x+24,102),fill=(140,230,250),outline=BLK,width=4*S)
def _machine(d,s,S):  # 480x380 time-machine pod
    d.ellipse(s(20,40,460,360),fill=(90,100,130),outline=BLK,width=6*S)
    d.ellipse(s(70,80,410,320),fill=(150,220,250),outline=BLK,width=5*S)
    d.rounded_rectangle(s(150,300,330,370),radius=14*S,fill=(30,30,40),outline=BLK,width=4*S)
    d.text(s(175,312),"1955",font=font(40*S),fill=(255,120,60))
    for x in (40,440): d.rectangle(s(x-14,190,x+14,260),fill=GOLD,outline=BLK,width=3*S)
def _yen(d,s,S):  # 220x220
    d.ellipse(s(10,10,210,210),fill=(235,200,90),outline=BLK,width=6*S); d.ellipse(s(40,40,180,180),outline=(190,150,50),width=5*S)
    d.text(s(78,52),"¥",font=font(100*S),fill=(150,110,30))
def _tv(d,s,S):  # 380x320
    d.rounded_rectangle(s(20,20,360,270),radius=26*S,fill=(140,90,50),outline=BLK,width=6*S)
    d.rounded_rectangle(s(50,45,270,245),radius=30*S,fill=(170,200,190),outline=BLK,width=4*S)
    for y in (90,150): d.ellipse(s(295,y,335,y+40),fill=(220,200,150),outline=BLK,width=3*S)
    d.line(s(120,20,70,-30),fill=BLK,width=4*S); d.line(s(230,20,290,-30),fill=BLK,width=4*S)
    d.rectangle(s(70,270,100,310),fill=BLK); d.rectangle(s(280,270,310,310),fill=BLK)
def _sun(d,s,S):
    for k in range(12):
        a=math.radians(k*30); d.line(s(150+100*math.cos(a),150+100*math.sin(a),150+145*math.cos(a),150+145*math.sin(a)),fill=GOLD,width=12*S)
    d.ellipse(s(65,65,235,235),fill=(255,215,60),outline=(240,150,30),width=6*S)
def _clock(d,s,S):
    d.ellipse(s(10,10,290,290),fill=WHITE,outline=BLK,width=8*S)
    for k in range(12):
        a=math.radians(k*30); d.line(s(150+110*math.cos(a),150+110*math.sin(a),150+125*math.cos(a),150+125*math.sin(a)),fill=BLK,width=5*S)
def _moon(d,s,S):
    d.ellipse(s(10,10,210,210),fill=(250,240,190)); d.ellipse(s(70,0,250,190),fill=(0,0,0,0))
def _bowl(d,s,S):  # 320x220 bowl of rice
    for k in range(40):
        rnd=random.Random(k); x=60+rnd.random()*200; y=40+rnd.random()*60; d.ellipse(s(x-14,y-8,x+14,y+8),fill=RICE,outline=(220,215,200))
    d.ellipse(s(50,30,270,110),fill=RICE)
    d.chord(s(20,-60,300,210),0,180,fill=(60,120,200),outline=BLK,width=5*S); d.line(s(20,75,300,75),fill=BLK,width=5*S)
    for x in range(60,280,50): d.ellipse(s(x,120,x+22,142),fill=WHITE)
def _kotatsu(d,s,S):  # 460x260
    d.polygon(s(20,120,440,120,460,250,0,250),fill=(200,80,70),outline=BLK)
    for x in range(30,440,40): d.line(s(x,125,x-8,245),fill=(170,60,55),width=4*S)
    d.rectangle(s(30,90,430,125),fill=(170,120,70),outline=BLK,width=4*S)
SP={}
for k,f,sz in [("cooker",_cooker,(360,330)),("retro",_retro,(320,330)),("claypot",_claypot,(320,300)),("alupot",_alupot,(360,260)),("bamboo",_bamboo,(150,440)),
    ("stove",_stove,(300,260)),("huad",_huad,(280,380)),("cup",_cup,(140,100)),("kamado",_kamado,(460,320)),("tub",_tub,(300,280)),("factory",_factory,(480,330)),
    ("woman",_woman,(170,350)),("suit",_suit,(150,335)),("book",_book,(300,220)),("thermo",_thermo,(130,430)),("chip",_chip,(280,280)),("house",_house,(440,380)),
    ("host",_host,(300,470)),("machine",_machine,(480,380)),("yen",_yen,(220,220)),("tv",_tv,(380,320)),("sun",_sun,(300,300)),("clock",_clock,(300,300)),("bowl",_bowl,(320,220)),("kotatsu",_kotatsu,(460,260))]:
    SP[k]=spr(*sz,f)
SP["painted"]=spr(320,300,lambda d,s,S:_claypot(d,s,S,(235,210,170),True))
SP["cooker_b"]=spr(360,330,lambda d,s,S:_cooker(d,s,S,(240,245,250),(40,120,220)))
SP["person"]=[spr(150,335,lambda d,s,S,c=c:_person(d,s,S,c)) for c in [(60,90,180),(220,60,60),(60,150,80),(230,160,40),(150,70,170)]]
SP["villager"]=spr(150,335,lambda d,s,S:_person(d,s,S,(150,100,60)))
def scl(n,f=0.6):
    im=SP[n]; return im.resize((max(1,int(im.width*f)),max(1,int(im.height*f))),Image.LANCZOS)
def rot(im,a): return im.rotate(a,resample=Image.BICUBIC,expand=True)
def put(fr,im,cx,cy,bob=0.0,t=0):
    y=cy+bob*math.sin(t*2.2); fr.alpha_composite(im,(int(cx-im.width/2),int(y-im.height/2)))
def pop(t,start=0.0,dur=0.35):
    u=(t-start)/dur
    if u<=0: return 0
    if u>=1: return 1
    return u+0.3*math.sin(u*math.pi)
def popin(fr,n,cx,cy,lt,start=0.0,f=1.0,bob=6,gt=0):
    p=pop(lt,start)
    if p>0.05: put(fr,scl(n,f*min(1.1,p)),cx,cy,bob,gt)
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
def speech(fr,x,y,txt,size=48,col=WHITE,tail=(-1,1)):
    d=ImageDraw.Draw(fr); f=font(size); w=tw(d,txt,f)
    d.rounded_rectangle((x-w/2-30,y-20,x+w/2+30,y+size+30),radius=30,fill=col,outline=BLK,width=5)
    d.polygon([(x+tail[0]*40,y+size+26),(x+tail[0]*90,y+size+80),(x+tail[0]*5,y+size+26)],fill=col,outline=BLK)
    d.text((x-w/2,y),txt,font=f,fill=INK)
def card(d,x0,y0,x1,y1,col=WHITE,ol=INK):
    d.rounded_rectangle((x0+10,y0+10,x1+10,y1+10),radius=26,fill=(0,0,0,90)); d.rounded_rectangle((x0,y0,x1,y1),radius=26,fill=col,outline=ol,width=6)
def bignum(d,cx,cy,s,size,col,t=0):
    f=font(size); w=tw(d,s,f)
    d.text((cx-w/2+10,cy-size*0.62+10),s,font=f,fill=(0,0,0))
    d.text((cx-w/2,cy-size*0.62),s,font=f,fill=col,stroke_width=8,stroke_fill=WHITE)
def arrow(d,x1,y1,x2,y2,col=GOLD,w=12):
    d.line((x1,y1,x2,y2),fill=col,width=w); a=math.atan2(y2-y1,x2-x1)
    p=[(x2+28*math.cos(a),y2+28*math.sin(a)),(x2+22*math.cos(a+2.3),y2+22*math.sin(a+2.3)),(x2+22*math.cos(a-2.3),y2+22*math.sin(a-2.3))]
    d.polygon(p,fill=col)
def steam(d,x,y,t,n=3,h=160,col=(255,255,255,200),spread=50):
    for k in range(n):
        pts=[]
        ph=(t*1.2+k*0.37)%1.0
        for j in range(12):
            u=j/11; pts.append((x+(k-(n-1)/2)*spread+14*math.sin(u*7+t*3+k),y-u*h-ph*30))
        d.line(pts,fill=col,width=7)
def flame(d,x,y,t,w=120,h=110,n=5):
    for k in range(n):
        xx=x-w/2+k*w/(n-1); hh=h*(0.6+0.4*abs(math.sin(t*6+k*1.7)))
        d.polygon([(xx-18,y),(xx,y-hh),(xx+18,y)],fill=(255,150,40)); d.polygon([(xx-9,y),(xx,y-hh*0.55),(xx+9,y)],fill=(255,230,90))
def grains(d,cx,cy,t,n=20,R=120,big=1.0,seed=1):
    rnd=random.Random(seed)
    for k in range(n):
        a=rnd.random()*6.28; r=rnd.random()*R; x=cx+r*math.cos(a)+4*math.sin(t*3+k); y=cy+r*0.5*math.sin(a)
        d.ellipse((x-12*big,y-6*big,x+12*big,y+6*big),fill=RICE,outline=(200,195,180))
def ground(d,col=(120,90,60),y=800):
    d.rectangle((0,y,W,900),fill=col)
def counter(d,y=740,col=(170,120,80)):
    d.rectangle((0,y,W,900),fill=col); d.rectangle((0,y,W,y+18),fill=tuple(max(0,c-40) for c in col))
def cross(d,cx,cy,r=60,col=RED):
    d.line((cx-r,cy-r,cx+r,cy+r),fill=col,width=18); d.line((cx-r,cy+r,cx+r,cy-r),fill=col,width=18)
def check(d,cx,cy,r=60,col=GREEN):
    d.line((cx-r,cy,cx-r*0.3,cy+r*0.7),fill=col,width=18); d.line((cx-r*0.3,cy+r*0.7,cx+r,cy-r*0.6),fill=col,width=18)
def lcd(d,cx,cy,txt,size=90,col=LCD,bg=(20,35,25)):
    f=font(size); w=tw(d,txt,f)
    d.rounded_rectangle((cx-w/2-40,cy-size*0.2-20,cx+w/2+40,cy+size*1.1),radius=18,fill=bg,outline=(90,90,90),width=8)
    d.text((cx-w/2,cy-size*0.15),txt,font=f,fill=col)
def doublepot(fr,d,cx,cy,t,water=1.0,temp=100,switch_on=True):
    # cross-section: outer pot (grey), water cup (blue), inner pot with rice
    d.rounded_rectangle((cx-330,cy-200,cx+330,cy+230),radius=40,fill=(170,175,185),outline=BLK,width=8)
    wl=int(150*water)
    if wl>4: d.rectangle((cx-300,cy+200-wl,cx+300,cy+200),fill=(70,150,230))
    if water>0.05:
        for k in range(8):
            x=cx-260+k*75; y=cy+200-wl*((t*1.5+k*0.3)%1.0); d.ellipse((x-8,y-8,x+8,y+8),outline=WHITE,width=3)
    d.rounded_rectangle((cx-230,cy-160,cx+230,cy+120),radius=30,fill=(225,228,235),outline=BLK,width=7)
    grains(d,cx,cy-20,t,40,170,1.2,4)
    # bimetal switch under
    bx,by=cx+420,cy+120
    d.rectangle((bx-90,by-10,bx+90,by+10),fill=(200,120,60) if switch_on else (150,160,170))
    bend=0 if switch_on else 40
    d.line((bx-90,by-15,bx,by-15-bend,bx+90,by-15),fill=(230,190,90),width=14)
    d.ellipse((bx-28,by+30,bx+28,by+86),fill=(90,230,110) if switch_on else (255,80,60),outline=BLK,width=4)
    text_c(d,bx,by-130,"ไบเมทัล",40,fill=WHITE)
    lcd(d,cx-560,cy-120,f"{temp}°C",70,(255,120,60),(30,15,10))

def visual(fr,d,key,lt,gt,ch):
    cx=960; acc=ACC[ch]
    # ---------------- ch0 hook (modern + warp)
    if key=="kitchen_cooker":
        counter(d,720,(200,170,140)); put(fr,scl("cooker",1.3),cx,520,0,gt)
        if lt>1.0:
            r=40+10*abs(math.sin(gt*6)); d.ellipse((cx-r,560-r+0,cx+r,560+r),outline=GOLD,width=8)
        label(fr,cx+430,420,"กด!",64,bg=RED)
    elif key=="rice_bowl":
        put(fr,scl("bowl",1.5),cx,600,4,gt); steam(d,cx,470,gt,3,220)
        label(fr,cx+450,420,"< 1 ชม.",56,bg=INK)
    elif key=="button_zoom":
        s=min(1.6,1+lt*0.25); put(fr,scl("cooker",1.3*s),cx,520+(s-1)*100)
        bubble(fr,cx+520,350,90,"?",120,(150,60,200),pop(lt,0.8))
    elif key=="stove_watch":
        counter(d,760,(90,70,60)); put(fr,scl("stove",1.0),cx+150,680); put(fr,scl("claypot",0.8),cx+150,520,0,gt)
        flame(d,cx+150,600,gt,120,60); put(fr,scl("woman",0.95),cx-300,600,3,gt)
        for k in range(2):
            x=cx-240+k*0; d.ellipse((cx-330,450,cx-310,470),fill=BLK)
        label(fr,cx-300,860,"เฝ้า...",44,bg=INK)
    elif key=="burnt":
        put(fr,scl("alupot",1.4),cx,560,0,gt)
        for k in range(4):
            x=cx-150+k*100; y=420-((gt*60+k*40)%200); d.ellipse((x-40,y-40,x+40,y+40),fill=(60,60,60,160))
        d.rectangle((cx-180,680,cx+180,700),fill=(40,25,15)); label(fr,cx,820,"ไหม้!",56,bg=RED)
    elif key=="q_cooker":
        put(fr,scl("retro",1.2),cx-300,540,6,gt)
        bubble(fr,cx+250,450,120,"?",160,(150,60,200),pop(lt,0.3)); label(fr,cx+250,700,"ปิดไฟเอง?",50,bg=INK)
    elif key=="woman_lab":
        put(fr,scl("woman",1.2),cx-350,580,4,gt); put(fr,scl("book",1.0),cx+200,520,4,gt+1)
        put(fr,scl("retro",0.6),cx+520,600,4,gt+2); label(fr,cx-350,860,"ญี่ปุ่น",44,bg=RED)
    elif key=="thermo100":
        put(fr,scl("thermo",1.2),cx-350,540)
        lv=min(1,lt/1.5); d.rectangle((cx-350-14,540+170-int(330*lv),cx-350+14,540+190),fill=RED)
        bignum(d,cx+250,560,"100°C",200,(255,120,60)); steam(d,cx+250,420,gt,4,140)
    elif key=="host_machine":
        put(fr,SP["machine"],cx+250,520,8,gt); put(fr,SP["host"],cx-420,600,8,gt)
        speech(fr,cx-380,250,"ไปกันเลย!",50)
    elif key=="timeline_all":
        y=560; d.line((180,y,1740,y),fill=WHITE,width=10)
        for k,n in enumerate(ERA_SHORT):
            x=220+k*296; on=lt>0.2+k*0.3; g=int(6*abs(math.sin(gt*4))) if on else 0
            d.ellipse((x-34-g,y-34-g,x+34+g,y+34+g),fill=(ACC[k+1] if on else (90,90,120)),outline=WHITE,width=5)
            text_c(d,x,y-20,str(k+1),40,fill=INK,stroke=0)
            if on: text_c(d,x,y+60,n,40,fill=WHITE,stroke=5)
        p=min(1,lt/2.4); put(fr,scl("machine",0.35),220+p*1480,y-140,6,gt)
    elif key=="warp":
        for k in range(14):
            r=((gt*400+k*90)%1300); a=max(0,255-int(r/5))
            d.ellipse((cx-r,540-r*0.6,cx+r,540+r*0.6),outline=(80,230,255,a),width=8)
        put(fr,rot(scl("machine",0.8),8*math.sin(gt*5)),cx,540)
    # ---------------- ch1 ancient
    elif key=="ancient_land":
        put(fr,scl("sun",0.7),1650,330)
        for k in range(5):
            x=200+k*380; d.polygon([(x-100,780),(x,560),(x+100,780)],fill=(90,130,60),outline=BLK); d.rectangle((x-12,700,x+12,790),fill=(110,70,40))
        ground(d,(140,100,60),780)
        cross(d,cx-250,420,50); cross(d,cx+250,420,50); label(fr,cx-250,520,"แก๊ส",44,bg=INK); label(fr,cx+250,520,"ไฟฟ้า",44,bg=INK)
    elif key=="claypot_q":
        put(fr,scl("claypot",1.4),cx-200,560,4,gt); grains(d,cx-200,420,gt,10,60)
        bubble(fr,cx+380,440,120,"?",160,acc and (170,90,40),pop(lt,0.4))
    elif key=="scholar":
        put(fr,scl("book",1.4),cx-250,560,4,gt)
        x=cx+250+60*math.sin(gt); d.ellipse((x-110,430,x+110,650),outline=(60,40,20),width=16); d.line((x+70,630,x+170,760),fill=(60,40,20),width=24)
        d.ellipse((x-90,450,x+90,630),fill=(255,255,255,70))
    elif key=="banchiang":
        put(fr,scl("painted",1.5),cx,560,6,gt)
        label(fr,cx,830,"ลายเขียนสี",50,bg=(150,40,30))
    elif key=="ritual":
        d.rounded_rectangle((cx-260,700,cx+260,760),radius=10,fill=(110,70,40),outline=BLK,width=4)
        put(fr,scl("painted",1.1),cx,560,0,gt)
        for x in (cx-420,cx+420):
            d.rectangle((x-16,520,x+16,720),fill=(250,240,210),outline=BLK,width=3); flame(d,x,520,gt,30,50,2)
        cross(d,cx+560,380,45); text_c(d,cx+560,450,"หุงข้าว",40,fill=WHITE)
    elif key=="claypot_leak":
        put(fr,scl("claypot",1.4),cx,540,0,gt)
        for k in range(5):
            x=cx-140+k*70; y=600+((gt*120+k*50)%220); d.ellipse((x-12,y-18,x+12,y+18),fill=(70,150,230))
        label(fr,cx+430,450,"น้ำซึม!",56,bg=(40,110,200))
    elif key=="shards":
        rnd=random.Random(2)
        for k in range(7):
            x=380+k*190; y=620+rnd.randint(-60,60); a=rnd.randint(0,360)
            d.polygon([(x+70*math.cos(math.radians(a+j*120)),y+50*math.sin(math.radians(a+j*120))) for j in range(3)],fill=CLAY,outline=BLK)
        put(fr,scl("person",1.0) if False else SP["person"][3],cx,430,4,gt)
        d.polygon([(cx-60,265),(cx-40,225),(cx,250),(cx+40,225),(cx+60,265)],fill=GOLD,outline=BLK)
        label(fr,cx+400,360,"หัวหน้า",48,bg=INK)
    elif key=="villager_q":
        for k in range(3): put(fr,SP["villager"],cx-400+k*400,600,4*abs(math.sin(gt*3+k)),0)
        for k in range(3): bubble(fr,cx-330+k*400,350,60,"?",80,(170,90,40),pop(lt,0.3+k*0.3))
    elif key=="bamboo_fire":
        ground(d,(120,85,55),800)
        for k in range(3): put(fr,rot(SP["bamboo"],-12+k*12),cx-260+k*260,560,0,gt)
        flame(d,cx,800,gt,700,140,9)
    elif key=="khaolam":
        put(fr,rot(SP["bamboo"],-30),cx-250,540,4,gt)
        d.rounded_rectangle((cx+60,420,cx+420,560),radius=60,fill=(250,245,230),outline=BLK,width=5)
        for x in range(cx+90,cx+400,40): d.ellipse((x,450,x+30,470),fill=(120,60,90))
        label(fr,cx+240,640,"ข้าวหลาม",56,bg=(70,110,40))
    elif key=="steam_later":
        put(fr,rot(SP["bamboo"],-15),cx-450,560,0,gt); arrow(d,cx-300,560,cx-60,560,GOLD,14)
        put(fr,scl("huad",1.0),cx+250,540,0,gt); steam(d,cx+250,370,gt,3,150)
        label(fr,cx-450,850,"ก่อน",44,bg=INK); label(fr,cx+250,850,"ทีหลัง",44,bg=INK)
    elif key=="steam_diagram":
        put(fr,scl("huad",1.3),cx,560)
        labs=[("น้ำ",cx+400,720,(40,110,200)),("ไอน้ำ",cx+400,560,(120,120,140)),("ข้าว",cx+400,400,(170,120,50))]
        for k,(t_,x,y,c) in enumerate(labs):
            if pop(lt,0.3+k*0.6): label(fr,x,y,t_,50,bg=c); arrow(d,x-90,y+10,cx+150,y+10,WHITE,6)
        steam(d,cx,520,gt,3,100)
    elif key=="huad":
        put(fr,scl("huad",1.3),cx-250,540,0,gt); steam(d,cx-250,330,gt,3,140)
        label(fr,cx+330,420,"ภาคเหนือ",52,bg=(70,110,40)); label(fr,cx+330,560,"ภาคอีสาน",52,bg=(170,90,40))
    elif key=="note_era1":
        card(d,cx-560,280,cx+560,820,(250,240,215))
        text_c(d,cx,320,"บันทึกยุคที่ 1",70,fill=INK,stroke=0)
        put(fr,scl("bamboo",0.6),cx-300,600,4,gt); put(fr,scl("huad",0.6),cx+300,600,4,gt+1)
        text_c(d,cx,560,"+",120,fill=RED,stroke=0)
    # ---------------- ch2 charcoal
    elif key=="charcoal_kitchen":
        counter(d,760,(90,60,40))
        for k,x in enumerate((cx-400,cx+400)):
            put(fr,scl("stove",0.9),x,690); put(fr,scl("claypot" if k==0 else "alupot",0.7),x,550,0,gt); flame(d,x,630,gt,100,50,4)
        rnd=random.Random(1)
        for k in range(20):
            x=rnd.randint(100,1800); y=800-((gt*80+rnd.randint(0,500))%600); d.ellipse((x-4,y-4,x+4,y+4),fill=(255,140,40))
    elif key=="claypot_fragile":
        put(fr,rot(scl("claypot",1.3),4*math.sin(gt*8)),cx,540)
        d.line([(cx-40,420),(cx-10,490),(cx-50,560),(cx-20,640)],fill=BLK,width=6)
        label(fr,cx+450,420,"ไฟแรง = แตก!",48,bg=RED)
    elif key=="stir_careful":
        put(fr,rot(scl("claypot",1.2),-15*min(1,lt/1.5)),cx-150,540)
        for k in range(4):
            x=cx+60; y=600+((gt*150+k*40)%200); d.ellipse((x-10,y-10,x+10,y+10),fill=(230,230,210))
        label(fr,cx+420,420,"ค่อยๆ...",54,bg=INK)
    elif key=="alupot":
        put(fr,scl("alupot",1.5),cx,520,6,gt)
        label(fr,cx-450,780,"เบา",54,bg=(40,110,200)); label(fr,cx+450,780,"ทน",54,bg=(40,110,200))
    elif key=="title_chetnam":
        card(d,cx-600,320,cx+600,780,(250,240,215))
        text_c(d,cx,380,"ข้าวเช็ดน้ำ",170,fill=(140,60,20),stroke=0)
        text_c(d,cx,620,"ยุคทองของหม้อบนเตาถ่าน",56,fill=INK,stroke=0)
    elif key=="wash_rice":
        put(fr,scl("alupot",1.3),cx-200,560,0,gt)
        for k in range(10):
            x=cx+250+10*math.sin(k); y=300+((gt*300+k*40)%260); d.line((x,y,x,y+30),fill=(70,150,230),width=10)
        grains(d,cx-200,500,gt,15,100)
        label(fr,cx+300,760,"น้ำเยอะๆ",50,bg=(40,110,200))
    elif key=="boil_over":
        put(fr,scl("stove",1.0),cx,720); put(fr,scl("alupot",1.2),cx,540); flame(d,cx,620,gt,140,60)
        for k in range(10):
            a=k/9; x=cx-200+a*400; y=440-25*abs(math.sin(gt*5+k)); d.ellipse((x-40,y-30,x+40,y+30),fill=WHITE)
        for x in (cx-210,cx+210): d.ellipse((x-20,480+((gt*80)%100),x+20,520+((gt*80)%100)),fill=WHITE)
    elif key=="skim":
        d.ellipse((cx-360,420,cx+360,700),fill=(230,225,200),outline=BLK,width=6)
        grains(d,cx,560,gt,25,250)
        rnd=random.Random(3)
        for k in range(6):
            if lt<0.5+k*0.4: x=cx-200+k*80; y=520+rnd.randint(-40,40); d.ellipse((x-9,y-6,x+9,y+6),fill=BLK)
        sx=cx-250+min(1,lt/2.8)*500; d.line((sx,560,sx+260,320),fill=(150,100,50),width=14); d.ellipse((sx-60,530,sx+60,590),fill=(170,170,180),outline=BLK,width=4)
    elif key=="ash":
        put(fr,scl("stove",1.4),cx-200,600)
        h=max(30,110-lt*30); flame(d,cx-200,520,gt,160,h)
        for k in range(12):
            x=cx-260+k*10+20*math.sin(k); y=330+((gt*220+k*30)%180); d.ellipse((x-6,y-6,x+6,y+6),fill=(180,180,180))
        label(fr,cx+350,420,"ขี้เถ้า",54,bg=(110,110,110)); label(fr,cx+350,620,"ไฟอ่อนลง",48,bg=INK)
    elif key=="grains_swell":
        for k in range(2):
            x=cx-350+k*700; b=1.0 if k==0 else 1.0+min(1.0,lt/1.5)
            d.ellipse((x-200,400,x+200,700),fill=(240,240,225),outline=BLK,width=5); grains(d,x,550,gt,12,120,b*1.6,k+5)
        arrow(d,cx-110,550,cx+110,550,GOLD,14); label(fr,cx-350,800,"ข้าวสาร",48,bg=INK); label(fr,cx+350,800,"บานได้ที่",48,bg=RED)
    elif key=="tilt_pour":
        a=-min(35,lt*20); im=rot(scl("alupot",1.3),a); put(fr,im,cx-200,500)
        d.line((cx-420,470,cx+40,470+a*4),fill=(150,100,50),width=14)
        if lt>1.0:
            for k in range(6):
                y=560+((gt*250+k*40)%260); d.line((cx+80,y,cx+90,y+30),fill=(250,245,225),width=14)
            d.ellipse((cx-20,790,cx+260,860),fill=(250,245,225),outline=BLK,width=4)
        label(fr,cx+420,380,"น้ำข้าว",50,bg=INK)
    elif key=="dong":
        put(fr,scl("stove",1.0),cx,720); flame(d,cx,620,gt,80,30,3)
        put(fr,rot(scl("alupot",1.2),10*math.sin(gt*2)),cx,530)
        d.arc((cx-320,380,cx+320,700),200,340,fill=GOLD,width=10); arrow(d,cx+260,430,cx+300,470,GOLD,10)
        steam(d,cx,400,gt,3,120)
    elif key=="dong_word":
        card(d,cx-560,330,cx+560,760,(250,240,215))
        text_c(d,cx,390,"ดงข้าว",180,fill=(140,60,20),stroke=0)
        text_c(d,cx,620,"ให้ข้าวระอุ แห้งทั่วหม้อ",56,fill=INK,stroke=0)
    elif key=="cups_steam":
        d.rounded_rectangle((cx-480,640,cx+480,700),radius=10,fill=(170,170,180),outline=BLK,width=4)
        for k in range(5):
            if pop(lt,0.2+k*0.2): put(fr,SP["cup"],cx-400+k*200,600); steam(d,cx-400+k*200,540,gt+k,2,120,(255,255,255,180),25)
    elif key=="restaurant_cups":
        counter(d,720,(150,90,60))
        for k in range(6): put(fr,SP["cup"],300+k*260,680)
        put(fr,SP["person"][1],cx,520,4,gt)
        d.rectangle((cx-140,320,cx+140,345),fill=WHITE,outline=BLK,width=3)
        label(fr,cx+500,400,"ร้านอาหารไทย",48,bg=RED)
    elif key=="tired_cook":
        put(fr,scl("stove",0.9),cx+200,700); flame(d,cx+200,600,gt,100,50,4)
        put(fr,scl("kamado" if ch==3 else "claypot",0.6 if ch==3 else 0.7),cx+200,540)
        put(fr,scl("woman",1.0),cx-300,600,2,gt)
        for k in range(3): d.ellipse((cx-260+k*30,440+((gt*60+k*20)%60),cx-250+k*30,460+((gt*60+k*20)%60)),fill=(100,180,250))
        put(fr,scl("clock",0.5),cx-650,380); a=math.radians(gt*200); d.line((cx-650,380,cx-650+60*math.cos(a),380+60*math.sin(a)),fill=RED,width=6)
    # ---------------- ch3 Japan 1920s (sepia)
    elif key=="sea_jp":
        d.rectangle((0,640,W,880),fill=(90,110,120))
        for k in range(3):
            yy=660+k*60; off=(gt*60*(k+1))%160
            for x in range(-160,W+160,160): d.arc((x-off,yy-20,x-off+160,yy+20),200,340,fill=(200,210,210),width=5)
        d.polygon([(1300,640),(1500,420),(1600,480),(1750,380),(1920,640)],fill=(110,90,70),outline=BLK)
        x=200+min(1,lt/3)*900; put(fr,scl("machine",0.5),x,520,8,gt)
        label(fr,1650,330,"ญี่ปุ่น",56,bg=(180,40,40))
    elif key=="kamado":
        put(fr,scl("kamado",1.4),cx,560); steam(d,cx-230,360,gt,2,120); steam(d,cx+230,360,gt+1,2,120)
        label(fr,cx,820,"คามาโดะ",54,bg=(80,60,40))
    elif key=="year1920":
        card(d,cx-400,300,cx+400,800,(240,225,190))
        text_c(d,cx,340,"ทศวรรษ",70,fill=INK,stroke=0); bignum(d,cx,590,"1920",230,(150,90,40))
    elif key=="three_firms":
        for k,n in enumerate(["มัตสึชิตะ","มิตซูบิชิ","โซนี่"]):
            if pop(lt,0.2+k*0.5):
                x=cx-540+k*540; put(fr,scl("factory",0.6),x,520,4,gt+k); label(fr,x,760,n,48,bg=INK)
    elif key=="coil_tub":
        put(fr,scl("tub",1.6),cx-150,560)
        d.line((cx-150,330,cx+400,300),fill=BLK,width=6); d.rectangle((cx+380,260,cx+460,340),fill=(80,80,80),outline=BLK,width=4)
        label(fr,cx+420,420,"ขดลวด",50,bg=(200,80,30))
    elif key=="problem":
        put(fr,scl("tub",1.1),cx-350,560); bubble(fr,cx+250,520,190,"!",260,RED,pop(lt,0.2,0.5))
    elif key=="no_off":
        put(fr,scl("tub",1.2),cx-350,560)
        d.rounded_rectangle((cx+120,380,cx+520,700),radius=30,fill=(80,80,80),outline=BLK,width=6)
        on=int(gt*2)%2==0; d.ellipse((cx+250,470,cx+390,610),fill=(90,230,110) if on else (60,140,70),outline=BLK,width=5)
        text_c(d,cx+320,710,"ON ตลอด",52,fill=WHITE)
        cross(d,cx+650,420,40)
    elif key=="raw_burnt":
        for k in range(2):
            x=cx-380+k*760; d.ellipse((x-220,420,x+220,700),fill=(240,240,225),outline=BLK,width=5)
            if k==0: grains(d,x,560,gt,14,140,1.0,9)
            else: d.ellipse((x-180,470,x+180,650),fill=(60,35,20));
        label(fr,cx-380,800,"ดิบ",56,bg=INK); label(fr,cx+380,800,"ไหม้",56,bg=RED); text_c(d,cx,500,"หรือ",70,fill=WHITE)
    elif key=="sales_down":
        d.line((420,820,1500,820),fill=WHITE,width=8); d.line((420,300,420,820),fill=WHITE,width=8)
        for k in range(5):
            h=int((420-k*80)*min(1,lt/1.2)); d.rectangle((500+k*200,820-h,640+k*200,820),fill=(170,120,70),outline=BLK,width=4)
        arrow(d,560,380,1400,720,RED,16)
    elif key=="toshiba_goal":
        put(fr,scl("retro",1.2),cx-300,540,0,gt)
        check(d,cx+250,460,70); text_c(d,cx+330,620,"หุงเสร็จ » ตัดไฟ",56,fill=WHITE)
        label(fr,cx-300,840,"โตชิบา",54,bg=(180,40,40))
    elif key=="yamada":
        put(fr,SP["suit"],cx-300,580,4,gt); speech(fr,cx+250,330,"ช่วยหน่อยนะ",52,tail=(-1,1))
        put(fr,scl("factory",0.6),cx+420,660,0,gt)
    elif key=="factory":
        put(fr,scl("factory",1.3),cx,560)
        for k in range(3): d.ellipse((1180+k*40-30,280-k*60-((gt*40)%60),1180+k*40+30,330-k*60-((gt*40)%60)),fill=(220,220,220,180))
        label(fr,cx,840,"ครอบครัวมินามิ",52,bg=INK)
    elif key=="yoshitada":
        put(fr,SP["person"][0],cx-250,580,4,gt); put(fr,scl("tub",0.6),cx+250,620,0,gt)
        label(fr,cx-250,860,"เจ้าของโรงงาน",44,bg=INK)
    elif key=="wife":
        put(fr,SP["person"][0],cx-250,580,3,gt); put(fr,scl("woman",1.0),cx+200,590,3,gt+1)
        r=30+6*math.sin(gt*5); d.ellipse((cx-25-r,330-r,cx-25+r,330+r),fill=(240,80,110))
    # ---------------- ch4 1955 (retro mint)
    elif key=="fumiko_home":
        put(fr,scl("house",1.2),cx-250,540); put(fr,scl("woman",1.0),cx+350,600,4,gt)
        label(fr,cx+350,860,"ฟูมิโกะ มินามิ",48,bg=(225,60,70))
    elif key=="tv_doc":
        put(fr,scl("tv",1.4),cx,540)
        put(fr,scl("woman",0.45),cx-50,520,0,gt)
        for k in range(6): d.line((cx-230,400+k*40+int(gt*30)%40,cx+130,400+k*40+int(gt*30)%40),fill=(255,255,255,40),width=4)
    elif key=="calendar5":
        for k in range(5):
            if pop(lt,0.15+k*0.35):
                x=cx-640+k*320; card(d,x-120,380,x+120,700); d.rounded_rectangle((x-120,380,x+120,450),radius=26,fill=(225,60,70))
                text_c(d,x,395,f"ปีที่ {k+1}",40,fill=WHITE,stroke=3); put(fr,scl("bowl",0.45),x,600)
    elif key=="notebook":
        put(fr,scl("book",1.8),cx,560)
        for k,t_ in enumerate(["น้ำ","อุณหภูมิ","เวลา"]):
            if pop(lt,0.3+k*0.5): text_c(d,cx-140 if k!=1 else cx+130,450+k*90 if k!=1 else 480,t_,48,fill=INK,stroke=0)
    elif key=="eureka":
        put(fr,scl("woman",1.1),cx-250,600,4,gt)
        r=90+10*math.sin(gt*6)
        for k in range(10):
            a=k*36+gt*30; d.line((cx-250+r*math.cos(math.radians(a)),300+r*math.sin(math.radians(a)),cx-250+(r+40)*math.cos(math.radians(a)),300+(r+40)*math.sin(math.radians(a))),fill=GOLD,width=8)
        d.ellipse((cx-300,250,cx-200,350),fill=(255,230,90),outline=BLK,width=4)
        label(fr,cx+350,500,"เจอแล้ว!",70,bg=(225,60,70))
    elif key=="formula20":
        steam(d,cx-500,440,gt,3,120); text_c(d,cx-500,580,"เดือด",64,fill=INK,stroke=0)
        text_c(d,cx-200,500,"+",120,fill=(225,60,70),stroke=0)
        put(fr,SP["clock"],cx+150,560); a=min(1,lt/2)*120; d.pieslice((cx+150-115,560-115,cx+150+115,560+115),-90,-90+a,fill=(225,60,70))
        text_c(d,cx+150,730,"20 นาที",60,fill=INK,stroke=0)
        text_c(d,cx+450,500,"=",120,fill=(225,60,70),stroke=0); put(fr,scl("bowl",0.7),cx+680,580,4,gt)
    elif key=="tests":
        for k,(ic,lab) in enumerate([("sun","แดด"),("bath","ไอน้ำ"),("kotatsu","อุ่น")]):
            if pop(lt,0.2+k*0.4):
                x=cx-560+k*560
                if ic=="bath": d.rounded_rectangle((x-150,520,x+150,660),radius=40,fill=(140,200,240),outline=BLK,width=5); steam(d,x,520,gt,3,150)
                else: put(fr,scl(ic,0.6),x,560,4,gt+k)
                label(fr,x,780,lab,48,bg=INK)
    elif key=="roof_sun":
        put(fr,scl("sun",0.7),1650,330)
        d.polygon([(150,700),(600,450),(1050,700)],fill=(120,90,80),outline=BLK); put(fr,scl("retro",0.5),600,480,0,gt)
        d.rounded_rectangle((1200,560,1700,760),radius=50,fill=(140,200,240),outline=BLK,width=6); steam(d,1450,560,gt,4,180)
        put(fr,scl("retro",0.5),1150,640,0,gt)
    elif key=="kotatsu":
        put(fr,scl("kotatsu",1.5),cx,620); put(fr,scl("retro",0.45),cx+40,430,0,gt)
        for k in range(3): steam(d,cx-300+k*300,620,gt+k,1,100,(255,180,120,160))
        label(fr,cx,860,"โต๊ะอุ่นเท้า",48,bg=(225,60,70))
    elif key=="how_q":
        put(fr,scl("retro",1.3),cx-250,540,4,gt); bubble(fr,cx+330,450,130,"?",170,(225,60,70),pop(lt,0.3))
        label(fr,cx+330,700,"สุกแล้วหรือยัง",48,bg=INK)
    elif key=="double_pot":
        doublepot(fr,d,cx+60,520,gt,1.0,100,True)
        if lt>0.5: label(fr,cx+60,300,"หม้อใน: ข้าว",44,bg=INK)
        if lt>1.2: label(fr,cx+60,810,"หม้อนอก: น้ำ 1 ถ้วย",44,bg=(40,110,200))
    elif key=="hold100":
        doublepot(fr,d,cx+60,520,gt,0.8,100,True)
        label(fr,cx-500,720,"ค้าง!",56,bg=(225,60,70))
    elif key=="rise":
        w_=max(0,1-lt/1.5); tmp=100+int(max(0,lt-1.5)*12)
        doublepot(fr,d,cx+60,520,gt,w_*0.8,min(tmp,130),True)
    elif key=="bimetal":
        doublepot(fr,d,cx+60,520,gt,0.0,130,lt<0.8)
        if lt>0.8: label(fr,cx+480,380,"คลิก! ตัดไฟ",52,bg=(225,60,70))
    elif key=="timer20":
        d.rounded_rectangle((cx-560,420,cx-260,700),radius=20,fill=(70,150,230),outline=BLK,width=6)
        lv=max(0,1-lt/3); d.rectangle((cx-540,min(690,700-int(260*lv)),cx-280,690),fill=(140,200,250))
        arrow(d,cx-200,560,cx+20,560,GOLD,14)
        put(fr,SP["clock"],cx+300,560); a=(gt*90)%360; d.line((cx+300,560,cx+300+100*math.cos(math.radians(a-90)),560+100*math.sin(math.radians(a-90))),fill=RED,width=8)
        text_c(d,cx+300,730,"~ 20 นาที",56,fill=INK,stroke=0)
    elif key=="date1955":
        card(d,cx-650,300,cx-50,800); d.rounded_rectangle((cx-650,300,cx-50,420),radius=26,fill=(225,60,70))
        text_c(d,cx-350,320,"ธันวาคม",70,fill=WHITE,stroke=3); bignum(d,cx-350,600,"10",230,(225,60,70))
        text_c(d,cx-350,700,"ค.ศ. 1955",60,fill=INK,stroke=0)
        put(fr,scl("retro",1.2),cx+380,560,6,gt)
    elif key=="price":
        put(fr,scl("yen",1.2),cx-450,540,6,gt); text_c(d,cx-450,720,"3,200 เยน",64,fill=INK,stroke=0)
        card(d,cx-50,360,cx+650,760)
        d.pieslice((cx+300-170,560-170,cx+300+170,560+170),0,360,fill=(220,225,230),outline=BLK,width=5)
        d.pieslice((cx+300-170,560-170,cx+300+170,560+170),-90,-90+120*min(1,lt/1.2),fill=(225,60,70),outline=BLK,width=5)
        text_c(d,cx+300,690,"1/3 เงินเดือน",48,fill=INK,stroke=0)
    elif key=="sales_up":
        d.line((420,820,1500,820),fill=INK,width=8); d.line((420,300,420,820),fill=INK,width=8)
        for k in range(6):
            h=int((60+k*80)*min(1,max(0,(lt-k*0.15)/0.6))); d.rectangle((480+k*170,820-h,600+k*170,820),fill=(225,60,70),outline=BLK,width=4)
        if lt>1.5: label(fr,1450,320,"200,000+ / เดือน",50,bg=INK)
    elif key=="revolution":
        put(fr,scl("stove",0.6),cx-500,600); flame(d,cx-500,550,gt,70,40,3); cross(d,cx-500,600,90)
        arrow(d,cx-280,580,cx+60,580,GOLD,16)
        put(fr,scl("retro",1.1),cx+380,560,8,gt)
        for k in range(8):
            a=math.radians(k*45+gt*40); d.line((cx+380+220*math.cos(a),560+220*math.sin(a),cx+380+270*math.cos(a),560+270*math.sin(a)),fill=GOLD,width=10)
    # ---------------- ch5 1960-88 (70s → digital)
    elif key=="speed":
        for k in range(12):
            y=300+k*50; x=(gt*1600+k*230)%2200-200; d.line((x,y,x+300,y),fill=(255,255,255,150),width=6)
        put(fr,rot(scl("machine",0.8),-8),cx,540,6,gt); lcd(d,cx,760,"1960",70)
    elif key=="matsushita56":
        put(fr,scl("retro",1.0),cx-400,560,4,gt); put(fr,scl("retro",1.0),cx+400,560,4,gt+1)
        label(fr,cx-400,820,"1955 โตชิบา",46,bg=INK); label(fr,cx+400,820,"1956 มัตสึชิตะ",46,bg=INK)
        if lt>1.2: label(fr,cx+400,330,"= พานาโซนิค",44,bg=(30,90,200))
    elif key=="boom60":
        for r in range(2):
            for q in range(6):
                k=r*6+q
                if lt>k*0.12: put(fr,scl("retro",0.38),360+q*240,440+r*240,4,gt+k)
        arrow(d,1700,780,1700,360,(30,160,60),20)
    elif key=="timer_warm":
        put(fr,scl("clock",0.9),cx-400,540); a=math.radians(gt*120); d.line((cx-400,540,cx-400+90*math.cos(a),540+90*math.sin(a)),fill=RED,width=8)
        put(fr,scl("bowl",1.1),cx+380,600,4,gt); steam(d,cx+380,500,gt,3,140,(255,190,140,200))
        label(fr,cx-400,800,"ตั้งเวลา",48,bg=INK); label(fr,cx+380,800,"อุ่นข้าว",48,bg=(200,80,30))
    elif key=="zoji65":
        put(fr,scl("cooker",1.1),cx+300,560,4,gt); steam(d,cx+300,420,gt,3,120,(255,190,140,200))
        lcd(d,cx-400,420,"1965",90); label(fr,cx-400,680,"โซจิรูชิ",52,bg=INK)
    elif key=="morning_evening":
        for k in range(2):
            x=cx-450+k*900; d.rounded_rectangle((x-300,320,x+300,780),radius=30,fill=((255,230,150) if k==0 else (80,60,130)),outline=BLK,width=6)
            put(fr,scl("sun" if k==0 else "clock",0.4),x+180,410)
            put(fr,scl("cooker",0.7),x,600,4,gt+k); steam(d,x,500,gt+k,2,80,(255,190,140,220))
        label(fr,cx-450,830,"เช้า",48,bg=INK); label(fr,cx+450,830,"เย็น",48,bg=INK); arrow(d,cx-130,550,cx+130,550,WHITE,12)
    elif key=="chip70":
        put(fr,rot(SP["chip"],5*math.sin(gt)),cx-300,540); lcd(d,cx+350,440,"1970s",90)
        label(fr,cx+350,700,"ไมโครคอมพิวเตอร์",48,bg=INK)
    elif key=="fine_control":
        d.rounded_rectangle((300,330,1620,760),radius=20,fill=(20,35,25),outline=(90,90,90),width=8)
        pts=[(340+k*6,620-120*math.sin(k*0.05)*math.exp(-k*0.004)-20*math.sin(k*0.3+gt*4)*max(0,1-k/150)) for k in range(212)]
        d.line(pts,fill=LCD,width=6); text_c(d,cx,380,"อุณหภูมิ",48,fill=LCD,stroke=0)
    elif key=="micom83":
        put(fr,scl("cooker_b",1.1),cx-350,560,4,gt); lcd(d,cx+350,420,"1983",90)
        label(fr,cx+350,680,"ไมคอม • ฟัซซีลอจิก",48,bg=INK)
    elif key=="first_fuzzy":
        for k in range(4):
            if pop(lt,0.2+k*0.3):
                x=cx-600+k*400; put(fr,scl(["cooker_b","tv","clock","chip"][k],0.55 if k!=2 else 0.6),x,540,4,gt+k)
        if lt>1.4: d.rounded_rectangle((cx-800,340,cx-400,740),radius=30,outline=GOLD,width=10)
    elif key=="fuzzy_dial":
        for k,(t_,c) in enumerate([("เปิด",(90,230,110)),("ปิด",(255,80,60))]):
            d.rounded_rectangle((cx-650,380+k*200,cx-350,540+k*200),radius=20,fill=c,outline=BLK,width=5); text_c(d,cx-500,410+k*200,t_,60,fill=INK,stroke=0)
        text_c(d,cx-150,520,"vs",80,fill=WHITE)
        d.arc((cx+100,320,cx+600,820),180,360,fill=WHITE,width=30)
        for k in range(20):
            a=math.radians(180+k*9.47); c=(int(90+165*k/19),int(230-150*k/19),80); d.line((cx+350+250*math.cos(a),570+250*math.sin(a),cx+350+215*math.cos(a),570+215*math.sin(a)),fill=c,width=14)
        a=math.radians(180+90+80*math.sin(gt*1.5)); d.line((cx+350,570,cx+350+200*math.cos(a),570+200*math.sin(a)),fill=INK,width=12)
        d.ellipse((cx+325,545,cx+375,595),fill=INK)
    elif key=="ih88":
        put(fr,scl("cooker_b",1.1),cx-350,560,4,gt); lcd(d,cx+350,420,"1988",90)
        label(fr,cx+350,680,"IH เจ้าแรก • มัตสึชิตะ",46,bg=INK)
    elif key in("ih_waves","heater_old"):
        x=cx-380 if key=="heater_old" else cx
        d.rounded_rectangle((x-260,380,x+260,700),radius=30,fill=(200,205,212),outline=BLK,width=7)
        grains(d,x,520,gt,25,180,1.2,7)
        if key=="ih_waves":
            for k in range(5):
                r=((gt*120+k*50)%250); d.arc((x-260-r*0.3,330-r*0.2,x+260+r*0.3,750+r*0.2),0,360,fill=(255,140,60,max(0,200-int(r))),width=6)
            for k in range(6): d.ellipse((x-240+k*90,720,x-180+k*90,770),outline=(255,140,60),width=8)
            label(fr,x,850,"ร้อนทั้งใบ",48,bg=(200,80,30))
        else:
            d.rectangle((x-200,710,x+200,740),fill=(255,110,40)); steam(d,x,700,gt,2,60,(255,140,60,160))
            label(fr,x,850,"รุ่นเก่า: ร้อนจากด้านล่าง",44,bg=INK)
            x2=cx+420; d.rounded_rectangle((x2-220,420,x2+220,700),radius=30,fill=(200,205,212),outline=(255,140,60),width=16)
            label(fr,x2,850,"IH: ร้อนทั้งใบ",44,bg=(200,80,30))
    # ---------------- ch6 today
    elif key=="home_arrive":
        put(fr,scl("house",1.3),cx+250,560); x=-200+min(1,lt/2.5)*800; put(fr,scl("machine",0.5),x,520,8,gt)
        label(fr,cx+250,860,"บ้านเรา",50,bg=(30,120,220))
    elif key=="replace":
        put(fr,scl("alupot",1.0),cx-450,560,0,gt); put(fr,scl("stove",0.6),cx-450,720)
        if lt>1.0: cross(d,cx-450,560,90)
        arrow(d,cx-200,560,cx+120,560,GOLD,16); put(fr,scl("cooker",1.0),cx+420,560,6,gt)
    elif key=="every_home":
        for k in range(4):
            x=330+k*420; put(fr,scl("house",0.6),x,560);
            if pop(lt,0.2+k*0.3): put(fr,scl("cooker",0.3),x,610,3,gt+k)
    elif key=="before":
        d.rounded_rectangle((200,300,1720,800),radius=30,fill=(90,70,60),outline=BLK,width=6)
        put(fr,scl("stove",0.9),cx+200,690); put(fr,scl("alupot",0.8),cx+200,560,0,gt); flame(d,cx+200,630,gt,100,40,4)
        put(fr,scl("woman",1.0),cx-300,580,2,gt); label(fr,cx,300,"ก่อน",56,bg=INK)
    elif key=="after":
        counter(d,720,(230,230,235)); put(fr,scl("cooker",1.1),cx-250,560)
        x=cx+350+((lt*220)%500); put(fr,SP["person"][2],x,580,4,gt)
        label(fr,cx-250,320,"กด!",56,bg=RED); label(fr,cx,860,"ไปทำอย่างอื่นได้เลย",44,bg=INK)
    elif key=="one_step":
        card(d,cx-450,330,cx+450,760); bignum(d,cx-200,560,"1",300,(30,120,220)); text_c(d,cx+170,500,"ขั้นตอน",80,fill=INK,stroke=0)
    elif key=="wisdom":
        put(fr,scl("bamboo",0.8),cx-450,560,6,gt); put(fr,scl("huad",0.9),cx,560,6,gt+1); put(fr,scl("alupot",0.8),cx+450,580,6,gt+2)
        for k in range(3): r=20+6*math.sin(gt*4+k); d.ellipse((cx-450+k*450-r,330-r,cx-450+k*450+r,330+r),fill=GOLD)
    elif key=="khaolam_huad":
        d.rounded_rectangle((300,650,900,720),radius=10,fill=(150,100,60),outline=BLK,width=4)
        for k in range(5): put(fr,rot(SP["bamboo"],-8+k*4).resize((70,220)),380+k*110,560)
        put(fr,scl("huad",1.0),cx+400,540,0,gt); steam(d,cx+400,390,gt,3,120)
        label(fr,600,800,"ข้าวหลามริมทาง",44,bg=(70,110,40)); label(fr,cx+400,820,"หวด",48,bg=(170,90,40))
    elif key=="chetnam_home":
        put(fr,scl("alupot",1.1),cx-350,540,0,gt); put(fr,scl("bowl",1.0),cx+350,600,4,gt)
        grains(d,cx+350,520,gt,10,90,1.4,11); label(fr,cx+350,800,"ร่วนสวย",50,bg=(30,120,220))
    elif key=="old_new":
        put(fr,scl("claypot",0.9),cx-420,560,6,gt); put(fr,scl("cooker",0.95),cx+420,560,6,gt+1)
        text_c(d,cx,480,"+",160,fill=(30,120,220),stroke=6)
        label(fr,cx-420,800,"ของเก่า",48,bg=(170,90,40)); label(fr,cx+420,800,"ของใหม่",48,bg=(30,120,220))
    # ---------------- ch7 recap
    elif key.startswith("recap"):
        y=560; d.line((140,y,1780,y),fill=WHITE,width=10)
        on=99 if key=="recap0" else int(key[-1])-1
        icons=["bamboo","alupot","tub","retro","chip","cooker"]; fs=[0.35,0.4,0.45,0.45,0.5,0.4]
        for k,n in enumerate(ERA_SHORT):
            x=230+k*292; hl=(k==on); vis=(key!="recap0") or lt>0.2+k*0.25
            if not vis: continue
            g=int(8*abs(math.sin(gt*4))) if hl else 0
            d.ellipse((x-40-g,y-40-g,x+40+g,y+40+g),fill=(ACC[k+1] if (hl or key=="recap0" or k<on) else (90,90,120)),outline=WHITE,width=5)
            text_c(d,x,y-24,str(k+1),44,fill=INK,stroke=0)
            text_c(d,x,y+70,n,38,fill=WHITE,stroke=5)
            put(fr,scl(icons[k],fs[k]*(1.4 if hl else 1.0)),x,y-190,6 if hl else 0,gt+k)
        if key!="recap0":
            put(fr,scl("machine",0.25),230+on*292,y+190,4,gt)
    elif key=="remember":
        put(fr,scl("cooker",1.0),cx+350,560,0,gt); put(fr,scl("woman",1.0),cx-350,590,4,gt)
        for k in range(5): r=16+5*math.sin(gt*3+k); d.ellipse((cx-150+k*60-r,340-r+10*math.sin(gt*2+k),cx-150+k*60+r,340+r+10*math.sin(gt*2+k)),fill=(240,80,110))
        label(fr,cx,840,"ทดลอง 5 ปี",48,bg=INK)
    elif key=="comment":
        put(fr,SP["host"],cx-450,590,8,gt)
        card(d,cx-120,330,cx+700,760)
        for k,(ic,t_) in enumerate([("cooker","หม้อไฟฟ้า"),("alupot","เช็ดน้ำ"),("huad","นึ่ง")]):
            y=380+k*100; put(fr,scl(ic,0.2 if ic!="huad" else 0.22),cx-40,y+40); text_c(d,cx+250,y+5,t_,52,fill=INK,stroke=0)
        text_c(d,cx+290,680,"บ้านคุณแบบไหน?",46,fill=(30,120,220),stroke=0)
    elif key=="subscribe":
        s=pop(lt,0.3)
        if s>0.15:
            bw,bh=int(720*min(s,1.1)),int(180*min(s,1.1))
            d.rounded_rectangle((cx-bw//2,460-bh//2,cx+bw//2,460+bh//2),radius=bh//2,fill=RED,outline=WHITE,width=8)
            f=font(int(96*min(s,1.1))); w=tw(d,"กดติดตาม",f); d.text((cx-w/2,460-int(66*min(s,1.1))),"กดติดตาม",font=f,fill=WHITE)
        text_c(d,cx,620,"บ่าวอ้น อินดี้",110,fill=GOLD)
        put(fr,scl("host",0.7),280,600,10,gt); put(fr,scl("machine",0.5),1640,560,10,gt+1)
    else:
        raise ValueError(key)

def bgdeco(fr,d,i,gt):
    if i in (0,7):  # time-portal swirl
        for k in range(10):
            r=((gt*90+k*110)%1100)
            d.ellipse((960-r,560-r*0.55,960+r,560+r*0.55),outline=(120,200,255,max(0,60-int(r/20))),width=5)
    elif i==2:
        rnd=random.Random(7)
        for k in range(25):
            x=(rnd.randint(0,W)+gt*15)%W; y=H-((gt*50+rnd.randint(0,H))%H); d.ellipse((x-3,y-3,x+3,y+3),fill=(255,140,50,150))
    elif i==3:
        if int(gt*8)%9==0: d.line((int(gt*997)%W,220,int(gt*997)%W,900),fill=(40,30,20,60),width=2)

def header(d,chap):
    f=font(40); s=TOPIC; w=tw(d,s,f)
    d.rounded_rectangle((36,28,36+w+60,100),radius=14,fill=PANEL[chap],outline=ACC[chap],width=4)
    d.text((66,38),s,font=f,fill=WHITE)
    if ERA_NAMES[chap]:
        x=36+w+80; t2=f"{ERA_NAMES[chap]} • {ERA_YEAR[chap]}"; w3=tw(d,t2,f)
        d.rounded_rectangle((x,28,x+w3+60,100),radius=14,fill=ACC[chap],outline=WHITE,width=4); d.text((x+30,38),t2,font=f,fill=INK)
    f2=font(38); tag="บ่าวอ้น อินดี้"; w2=tw(d,tag,f2)
    d.rounded_rectangle((W-w2-90,28,W-36,100),radius=14,fill=(240,120,40),outline=WHITE,width=4)
    d.text((W-w2-63,40),tag,font=f2,fill=WHITE)
    # era progress rail (top-right)
    x0=W-430; y=150; d.line((x0,y,x0+390,y),fill=(255,255,255,160),width=5)
    for k in range(6):
        x=x0+k*78; on=(chap==k+1); done=(1<=chap and k+1<chap) or chap==7
        d.ellipse((x-18,y-18,x+18,y+18),fill=(ACC[k+1] if (on or done) else (255,255,255,70)),outline=WHITE,width=3)
        if on: d.ellipse((x-28,y-28,x+28,y+28),outline=WHITE,width=4)

def caption(d,txt,lt,chap):
    # left "ticket" caption
    s=min(1,lt/0.25); size=56; f=font(size)
    while tw(d,txt,f)>1100: size-=2; f=font(size)
    w=tw(d,txt,f); x=60-(1-s)*120; y=128
    d.rounded_rectangle((x,y,x+w+90,y+size+34),radius=10,fill=WHITE,outline=PANEL[chap],width=5)
    d.rectangle((x,y,x+30,y+size+34),fill=ACC[chap])
    for k in range(3): d.ellipse((x+8,y+12+k*24,x+22,y+26+k*24),fill=WHITE)
    d.text((x+55,y+4),txt,font=f,fill=INK)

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
    # time-warp tunnel + "time circuit" readout
    for k in range(16):
        r=((lt*500+k*80)%1300); a=max(0,230-int(r/6))
        d.ellipse((960-r,540-r*0.6,960+r,540+r*0.6),outline=(*ACC[i],a),width=10)
    p=pop(lt,0.2,0.5)
    if p>0.05:
        sc=min(1.1,p)
        bw,bh=int(1100*sc),int(300*sc)
        d.rounded_rectangle((960-bw//2,470-bh//2,960+bw//2,470+bh//2),radius=30,fill=(15,15,25),outline=ACC[i],width=10)
        if i<7:
            text_c(d,960,470-int(110*sc),ERA_NAMES[i] or "",int(80*sc),fill=ACC[i],stroke=0)
            text_c(d,960,470+int(5*sc),ERA_YEAR[i] or "",int(90*sc),fill=(255,120,60),stroke=0,maxw=1000)
        else:
            text_c(d,960,470-int(70*sc),"ปลายทาง",int(110*sc),fill=ACC[i],stroke=0)
    if lt>0.7:
        name=TIMING[i]["name"]; name=name.split(" ",2)[-1] if name.startswith("ยุค") else name
        text_c(d,960,720,name,96,fill=WHITE,stroke=8)
    put(fr,rot(scl("machine",0.4),6*math.sin(gt*4)),960+700*math.cos(lt*1.2),250+40*math.sin(lt*2))

def render(gt):
    kind,bs,bd,i=find_block(gt)
    lt_block=gt-bs
    fr=BGIM[i].copy(); fr.alpha_composite(TEX[i]); ov=Image.new("RGBA",(W,H)); od=ImageDraw.Draw(ov)
    bgdeco(ov,od,i,gt); fr.alpha_composite(ov)
    d=ImageDraw.Draw(fr)
    if kind in("title","pad"):
        if kind=="pad":
            ov2=Image.new("RGBA",(W,H)); d2=ImageDraw.Draw(ov2); visual(ov2,d2,"kitchen_cooker",0,gt,0); fr.alpha_composite(ov2); header(ImageDraw.Draw(fr),0)
        else:
            ov2=Image.new("RGBA",(W,H)); d2=ImageDraw.Draw(ov2); title_card(ov2,d2,i,lt_block,gt); fr.alpha_composite(ov2)
            header(ImageDraw.Draw(fr),i)
        return fr.convert("RGB")
    if kind=="end":
        ov2=Image.new("RGBA",(W,H)); d2=ImageDraw.Draw(ov2); visual(ov2,d2,"subscribe",lt_block+3,gt,7); fr.alpha_composite(ov2); header(ImageDraw.Draw(fr),7)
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
    # whoosh-like rising chime for era jumps
    subprocess.run(["ffmpeg","-y","-loglevel","error","-f","lavfi","-i","sine=frequency=440:duration=0.9","-f","lavfi","-i","sine=frequency=880:duration=0.9",
        "-filter_complex","[0]vibrato=f=12:d=0.6,afade=t=in:d=0.3,afade=t=out:st=0.4:d=0.5,volume=0.14[a];[1]adelay=300,afade=t=out:st=0.1:d=0.8,volume=0.10[b];[a][b]amix=2:normalize=0","-ar","44100","-ac","1",f"{B}/chime.wav"],check=True)
    ins=[]; fl=[]
    for i in range(NCH): ins+=["-i",f"{B}/audio/st{i}.wav"]
    ins+=["-i",f"{B}/chime.wav"]
    n=NCH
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
    # split timeline layout: left = old clay pot on charcoal (sepia), right = modern cooker (bright), time portal in middle
    im=Image.new("RGBA",(W,H)); im.alpha_composite(grad((110,60,30),(200,140,80),W//2,H),(0,0)); im.alpha_composite(grad((60,170,240),(200,235,250),W-W//2,H),(W//2,0))
    d=ImageDraw.Draw(im)
    for k in range(10):
        r=60+k*60; d.ellipse((960-r,600-r*0.7,960+r,600+r*0.7),outline=(255,255,255,max(20,180-k*16)),width=8)
    put(im,scl("stove",1.1),380,820); d=ImageDraw.Draw(im); flame(d,380,770,1.0,200,90,6); put(im,scl("claypot",1.2),380,600)
    put(im,scl("cooker",1.6),1540,640)
    put(im,rot(scl("machine",0.7),-8),960,560)
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((90,40,1830,300),radius=30,fill=(15,15,25),outline=GOLD,width=10)
    text_c(d,960,50,"ย้อนเวลา หม้อหุงข้าว",150,fill=GOLD,stroke=0,maxw=1680)
    d.rounded_rectangle((300,900,1620,1040),radius=26,fill=RED,outline=WHITE,width=8)
    text_c(d,960,912,"จากเตาถ่าน สู่กดปุ่มเดียว!",88,fill=WHITE,stroke=5,maxw=1260)
    lcd(d,380,330,"โบราณ",60,(255,190,90),(40,20,10)); lcd(d,1540,330,"วันนี้",60,LCD)
    f2=font(46); tag="บ่าวอ้น อินดี้"; w2=tw(d,tag,f2)
    d.rounded_rectangle((960-w2/2-35,320,960+w2/2+35,400),radius=18,fill=(240,120,40),outline=WHITE,width=5); d.text((960-w2/2,330),tag,font=f2,fill=WHITE)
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
    elif mode=="titles":
        for b in blocks:
            if b[0]=="title": render(b[1]+2.5).resize((960,540)).save(f"{B}/keys/t{b[3]}.jpg",quality=70)
    elif mode=="audio": build_audio()
    elif mode=="thumb": thumb(sys.argv[2])
    elif mode=="part":
        idx=int(sys.argv[2]); n=int(sys.argv[3]); N=int(round(TOTAL*FPS))
        chunk=math.ceil(N/n); render_range(idx,idx*chunk,min(N,(idx+1)*chunk))
