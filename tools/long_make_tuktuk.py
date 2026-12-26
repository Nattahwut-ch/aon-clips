import math, subprocess, sys, os, json, random
from PIL import Image, ImageDraw, ImageFont
# Long landscape video: "จริงหรือมั่ว? 7 ความเชื่อเรื่องตุ๊กตุ๊กไทย" — game-show / myth-vs-fact quiz style, host บ่าวอ้น. 1920x1080.
W,H,FPS=1920,1080,25
F="/usr/share/fonts/opentype/tlwg/Loma-Bold.otf"
_fc={}
def font(s):
    s=int(s)
    if s not in _fc: _fc[s]=ImageFont.truetype(F,s,layout_engine=ImageFont.Layout.RAQM)
    return _fc[s]
B="/home/claude/build"
WHITE=(255,255,255); BLK=(18,14,30); INK=(30,16,50); GOLD=(255,205,50); TRUE_C=(40,200,110); FALSE_C=(235,55,85)
MAG=(225,40,150); VIO=(70,20,120); CYAN=(70,220,240); SKIN=(240,200,160); ORANGE=(250,130,40)
TOPIC="จริงหรือมั่ว? ตุ๊กตุ๊กไทย"
ANS=[None,False,True,False,True,False,True,False]
MYTH=[None,"ตุ๊กตุ๊ก คนไทยคิดค้นเองตั้งแต่แรก","ตุ๊กตุ๊กมาแทนสามล้อถีบในกรุงเทพ","ชื่อ “ตุ๊กตุ๊ก” มาจากคำว่า “ถูกๆ”","ทางราชการเคยคิดจะเลิกตุ๊กตุ๊ก",
      "ตุ๊กตุ๊กทั่วไทย หน้าตาเหมือนกันหมด","ไทยส่งออกตุ๊กตุ๊กไปต่างประเทศ","ตุ๊กตุ๊กทุกวันนี้ ใช้แต่น้ำมันเบนซิน"]
FACT=[None,"ต้นทาง: สามล้อญี่ปุ่น","จริง ~พ.ศ. 2503","ชื่อมาจากเสียงเครื่องยนต์","จริง แต่รอดมาได้","มีหัวกบ ตรัง • อยุธยา","จริง ส่งออกหลายประเทศ","ส่วนใหญ่ใช้ LPG + มีไฟฟ้า"]

TIMING=json.load(open(f"{B}/timing2.json"))
DISP=[("ปีพุทธศักราช สองพันห้าร้อยสามสิบ","ปี พ.ศ. 2530"),("ปีพุทธศักราช สองพันห้าร้อยสาม","ปี พ.ศ. 2503"),("ปีพุทธศักราช สองพันห้าร้อยแปด","ปี พ.ศ. 2508"),
 ("หนึ่งพันเก้าร้อยห้าสิบเจ็ด","ค.ศ. 1957"),("หนึ่งพันเก้าร้อยสี่สิบแปด","ค.ศ. 1948"),("หนึ่งพันเก้าร้อยห้าสิบเก้า","ค.ศ. 1959"),
 ("หนึ่งพันเก้าร้อยเจ็ดสิบสอง","ค.ศ. 1972"),("หนึ่งพันเก้าร้อยเจ็ดสิบ","1970"),("หนึ่งพันเก้าร้อยหกสิบห้า","ค.ศ. 1965"),("หนึ่งพันเก้าร้อยหกสิบ","1960"),
 ("สองพันสิบเจ็ด","ค.ศ. 2017"),("สองพันสิบแปด","ค.ศ. 2018"),("สองพันหก","ค.ศ. 2006"),("สามแสนสี่หมื่นคัน","340,000 คัน"),("สองหมื่นคัน","20,000 คัน"),
 ("เก้าสิบห้าเปอร์เซ็นต์","95%"),("แอลพีจี","LPG"),("เจ็ดเต็มเจ็ด","7 เต็ม 7"),("สาม สอง หนึ่ง","3… 2… 1…"),("เจ็ดข้อ","7 ข้อ"),("สามวินาที","3 วินาที"),
 ("หนึ่งคะแนน","1 คะแนน"),("ห้าคะแนน","5 คะแนน"),("ปีพุทธศักราช","ปี พ.ศ.")]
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

PLAN=[
[(("drive","bkk"),"ตุ๊ก ตุ๊ก ตุ๊ก!"),(("city",),"หลังคาสีสด"),(("tourists",),"นักท่องเที่ยวต้องลอง"),(("tf_both",),"บางเรื่องจริง บางเรื่องมั่ว"),
 (("host","สวัสดีครับ!"),"พิธีกร บ่าวอ้น"),(("logo",),"เกมวันนี้"),(("seven",),"ความเชื่อ 7 ข้อ"),(("rules",),"ทายในใจ"),(("timer3",),"คิด 3 วินาที"),
 (("reveal_demo",),"แล้วค่อยเฉลย"),(("score",1),"ข้อละ 1 คะแนน"),(("trophy",7),"เซียนตุ๊กตุ๊ก"),(("drive","bkk"),"สตาร์ทเครื่อง!")],
[(("q",1),"ข้อ 1"),(("cd",1),"คิดเลย!"),(("ans",1),"เฉลย"),(("route","ญี่ปุ่น","ไทย","midget"),"มาจากญี่ปุ่น"),(("vehicle","midget","ไดฮัทสุ มิดเจ็ต"),"Daihatsu Midget"),
 (("year","ค.ศ. 1957","midget"),"เริ่มผลิต"),(("cargo",),"สามล้อกระบะ"),(("convert","midget","bkk"),"ดัดแปลงเป็นรถโดยสาร"),(("brands",),"หลายยี่ห้อจากญี่ปุ่น"),
 (("vehicle","ape","อาเป้ • อิตาลี"),"อีกฟากโลก"),(("year","ค.ศ. 1948","ape"),"Piaggio Ape"),(("compare","midget","ape",0),"ต้นทางหลัก: ญี่ปุ่น"),
 (("factory",),"ผลิตเอง ออกแบบเอง"),(("drive","bkk"),"ตุ๊กตุ๊กแบบไทย"),(("score",1),"+1 คะแนน")],
[(("q",2),"ข้อ 2"),(("cd",2),"คิดเลย!"),(("ans",2),"เฉลย"),(("samlor",),"สามล้อถีบ"),(("ban","samlor","พ.ศ. 2503"),"ห้ามวิ่งในกรุงเทพ"),(("swap",),"เข้ามาแทนที่"),
 (("year","ค.ศ. 1959","bkk"),"บางแหล่งว่า"),(("leg_engine",),"แรงขา » เครื่องยนต์"),(("q",3),"ข้อ 3"),(("cd",3),"คิดเลย!"),(("ans",3),"เฉลย"),
 (("sound",),"คำเลียนเสียง"),(("tourists_say",),"เรียกตามเสียงท่อ"),(("names",),"ชื่อไทยเดิม"),(("globe",["แอฟริกา","ตะวันออกกลาง","ยุโรป"]),"ชื่อดังไปทั่วโลก"),(("score",2),"นับคะแนน")],
[(("q",4),"ข้อ 4"),(("cd",4),"คิดเลย!"),(("ans",4),"เฉลย"),(("doc","พ.ศ. 2508","เตรียมยุบเลิกตุ๊กตุ๊ก"),"ทางราชการ"),(("reasons",["แรงม้าน้อย","วิ่งช้า","กีดขวางจราจร"]),"เหตุผล"),
 (("crowd",),"อยากให้อยู่ต่อ"),(("drive","bkk"),"รอดมาได้!"),(("year","ทศวรรษ 1970","bkk"),"ภาพจำของไทย"),(("ban","plate","พ.ศ. 2530"),"ห้ามจดทะเบียนเพิ่ม"),
 (("cities",["กรุงเทพ","นนทบุรี","นครราชสีมา"]),"เมืองใหญ่"),(("chart",),"ไม่เพิ่มง่ายๆ"),(("big","~20,000 คัน","รถรับจ้างทั่วประเทศ (ข้อมูล ค.ศ. 2017)"),"จดทะเบียน"),(("shield",),"เอาตัวรอดเก่ง")],
[(("q",5),"ข้อ 5"),(("cd",5),"คิดเลย!"),(("ans",5),"เฉลย"),(("cities",["ตรัง","อยุธยา"]),"ไปตรัง • อยุธยา"),(("frog_parts",),"ตุ๊กตุ๊กหัวกบ"),
 (("year","ทศวรรษ 1960","frog"),"Midget รุ่นเก่า"),(("seats",),"นั่งได้ 6 คน"),(("vehicle","frog","สร้างใหม่ หน้าตาเดิม"),"อยุธยา"),(("compare","frog","bkk",1),"แล้วแบบกรุงเทพ?"),
 (("license",),"ญี่ปุ่นเลิกใบขับขี่สามล้อ"),(("factory",),"ไทยพัฒนาเอง"),(("vehicle","bkk","หลังคาโค้ง สีสด"),"หน้าตาแบบไทย"),
 (("big",">340,000 คัน","Midget เลิกผลิต ค.ศ. 1972"),"ปิดตำนาน"),(("museum",),"พิพิธภัณฑ์เคลื่อนที่")],
[(("q",6),"ข้อ 6"),(("cd",6),"คิดเลย!"),(("ans",6),"เฉลย"),(("factory",),"ผลิตเอง ส่งออก"),(("ship",["อินเดีย","ศรีลังกา","สิงคโปร์"]),"ส่งออก"),
 (("big","95%","ส่งออก (ผู้ผลิตรายหนึ่ง ข่าว ค.ศ. 2006)"),"เกือบทั้งหมด"),(("globe",["สหรัฐฯ","แคนาดา","ญี่ปุ่น","นิวซีแลนด์","อังกฤษ"]),"ปลายทาง"),
 (("route","ไทย","ญี่ปุ่น","bkk"),"กลับไปญี่ปุ่น!"),(("q",7),"ข้อ 7 ข้อสุดท้าย"),(("cd",7),"คิดเลย!"),(("ans",7),"เฉลย"),(("lpg",),"แก๊ส LPG"),
 (("ev",),"ตุ๊กตุ๊กไฟฟ้า"),(("phone",),"เรียกผ่านแอป ค.ศ. 2018"),(("quiet",),"เงียบกว่าเดิม")],
[(("board",0),"สรุปเฉลย"),(("board",1),"ข้อ 1"),(("board",2),"ข้อ 2"),(("board",3),"ข้อ 3"),(("board",4),"ข้อ 4"),(("board",5),"ข้อ 5"),(("board",6),"ข้อ 6"),(("board",7),"ข้อ 7"),
 (("trophy",5),"5 ขึ้นไป เก่งมาก"),(("trophy",7),"7/7 เซียน!"),(("convert","midget","bkk"),"กระบะญี่ปุ่น » สัญลักษณ์ไทย"),(("sound",),"ตุ๊ก ตุ๊ก ตุ๊ก"),
 (("comment",),"คอมเมนต์บอกบ่าวอ้น"),(("subscribe",),"กดติดตาม")],
]
for i,c in enumerate(TIMING): assert len(PLAN[i])==len(c["segs"]),(i,len(PLAN[i]),len(c["segs"]))
# revealed myths before each (chapter,line)
REV={}; done=set()
for i in range(NCH):
    for k,(sc,_) in enumerate(PLAN[i]):
        if sc[0]=="ans": done.add(sc[1])
        REV[(i,k)]=set(done)

def grad(c1,c2,w=W,h=H):
    im=Image.new("RGB",(w,h)); d=ImageDraw.Draw(im)
    for y in range(h):
        u=y/h; d.line([(0,y),(w,y)],fill=tuple(int(c1[k]*(1-u)+c2[k]*u) for k in range(3)))
    return im.convert("RGBA")
def stage_bg():
    im=grad((30,8,60),(110,20,110)); d=ImageDraw.Draw(im)
    # stage floor with checker
    for k in range(14):
        x0=-400+k*200; d.polygon([(960+(x0-960)*0.35,820),(960+(x0+200-960)*0.35,820),(960+(x0+200-960)*1.3,1080),(960+(x0-960)*1.3,1080)],fill=(60,15,90) if k%2 else (90,25,120))
    d.rectangle((0,812,W,826),fill=(255,200,60))
    for x in range(30,W,60): d.ellipse((x-6,813,x+6,825),fill=(255,250,200))
    return im
BG=stage_bg()
TBG=grad((10,10,30),(60,10,70))

def tw(d,s,f): return d.textlength(s,font=f)
def text_c(d,cx,y,s,size,fill=WHITE,stroke=6,sc=BLK,maxw=1700):
    f=font(size)
    while tw(d,s,f)>maxw and size>20: size-=2; f=font(size)
    w=tw(d,s,f); d.text((cx-w/2,y),s,font=f,fill=fill,stroke_width=stroke,stroke_fill=sc)
def spr(w,h,fn):
    S=2; im=Image.new("RGBA",(w*S,h*S)); d=ImageDraw.Draw(im)
    fn(d,lambda *v:[x*S for x in v],S); return im.resize((w,h),Image.LANCZOS)

# ---------- sprites (all face right)
def _wheel(d,s,S,x,y,r):
    d.ellipse(s(x-r,y-r,x+r,y+r),fill=(30,30,36),outline=BLK,width=3*S); d.ellipse(s(x-r*0.45,y-r*0.45,x+r*0.45,y+r*0.45),fill=(200,200,210),outline=BLK,width=2*S)
def _tuktuk(d,s,S,body=(40,100,210),roof=(230,40,60),trim=GOLD):  # 540x380 Bangkok tuk-tuk
    d.rounded_rectangle(s(20,20,480,70),radius=22*S,fill=roof,outline=BLK,width=5*S)
    for x in range(40,470,40): d.rectangle(s(x,70,x+20,84),fill=trim)
    for x in (40,305,455): d.rectangle(s(x-7,70,x+7,200),fill=(190,190,200),outline=BLK,width=2*S)
    d.rounded_rectangle(s(20,190,330,300),radius=16*S,fill=body,outline=BLK,width=5*S)
    d.rounded_rectangle(s(50,150,290,200),radius=12*S,fill=(250,220,120),outline=BLK,width=4*S)  # seat back
    d.polygon(s(300,300,300,150,440,130,515,255,500,300),fill=body,outline=BLK)
    d.line(s(300,150,440,130,515,255,500,300,300,300,300,150),fill=BLK,width=5*S)
    d.polygon(s(330,155,430,142,470,215,330,215),fill=(170,225,250),outline=BLK)
    d.rectangle(s(20,240,500,252),fill=trim)
    d.ellipse(s(496,228,524,256),fill=(255,250,180),outline=BLK,width=3*S)
    _wheel(d,s,S,110,305,58); _wheel(d,s,S,440,310,52)
def _frog(d,s,S,body=(40,170,165)):  # 540x380 frog-face tuk-tuk
    d.rounded_rectangle(s(30,40,360,80),radius=16*S,fill=(250,250,245),outline=BLK,width=5*S)
    for x in (45,345): d.rectangle(s(x-6,80,x+6,210),fill=(190,190,200),outline=BLK,width=2*S)
    d.rounded_rectangle(s(25,200,370,305),radius=14*S,fill=body,outline=BLK,width=5*S)
    d.rounded_rectangle(s(60,160,320,205),radius=10*S,fill=(240,200,140),outline=BLK,width=4*S)
    d.chord(s(300,90,540,420),190,360,fill=body,outline=BLK,width=5*S)
    d.rectangle(s(330,250,530,305),fill=body); d.line(s(330,305,530,305),fill=BLK,width=5*S)
    d.polygon(s(350,150,440,140,470,200,350,205),fill=(170,225,250),outline=BLK)
    for x in (450,505):
        d.ellipse(s(x-28,170,x+28,226),fill=(250,250,240),outline=BLK,width=5*S); d.ellipse(s(x-12,186,x+12,210),fill=BLK)
    d.arc(s(440,230,530,280),20,160,fill=BLK,width=5*S)
    _wheel(d,s,S,110,310,55); _wheel(d,s,S,450,315,50)
def _midget(d,s,S,body=(110,180,220)):  # 520x340 Daihatsu-Midget-like pickup
    d.rectangle(s(20,190,290,280),fill=(200,170,110),outline=BLK,width=5*S)
    for x in range(40,290,40): d.line(s(x,195,x,275),fill=(160,130,80),width=3*S)
    d.rounded_rectangle(s(270,90,450,290),radius=40*S,fill=body,outline=BLK,width=5*S)
    d.polygon(s(400,110,440,120,470,230,445,290,420,290),fill=body,outline=BLK)
    d.rounded_rectangle(s(330,115,425,185),radius=14*S,fill=(170,225,250),outline=BLK,width=4*S)
    d.ellipse(s(450,210,478,238),fill=(255,250,180),outline=BLK,width=3*S)
    _wheel(d,s,S,100,290,48); _wheel(d,s,S,420,292,46)
def _ape(d,s,S,body=(240,225,170)):  # 520x340 Italian-style little van
    d.rounded_rectangle(s(20,80,300,285),radius=18*S,fill=(220,90,60),outline=BLK,width=5*S)
    d.rounded_rectangle(s(280,80,470,290),radius=50*S,fill=body,outline=BLK,width=5*S)
    d.rounded_rectangle(s(340,105,450,180),radius=16*S,fill=(170,225,250),outline=BLK,width=4*S)
    d.ellipse(s(455,215,480,240),fill=(255,250,180),outline=BLK,width=3*S)
    _wheel(d,s,S,100,292,46); _wheel(d,s,S,420,292,46)
def _samlor(d,s,S):  # 460x380 pedal trishaw with rider
    d.chord(s(20,40,240,280),180,360,fill=(200,40,50),outline=BLK,width=5*S)
    d.rectangle(s(30,150,230,230),fill=(150,30,40),outline=BLK,width=4*S); d.rectangle(s(40,120,220,155),fill=(250,210,120),outline=BLK,width=3*S)
    d.line(s(200,230,360,230,410,300),fill=(60,60,70),width=8*S); d.line(s(330,160,345,230),fill=(60,60,70),width=8*S)
    d.line(s(390,190,420,170),fill=(60,60,70),width=8*S)
    d.ellipse(s(305,40,365,100),fill=SKIN,outline=BLK,width=3*S); d.chord(s(300,30,370,85),180,360,fill=(240,230,200),outline=BLK,width=3*S)
    d.line(s(335,100,330,170),fill=(60,120,190),width=26*S); d.line(s(335,115,395,180),fill=SKIN,width=10*S)
    d.line(s(330,170,355,230,345,280),fill=(60,60,90),width=12*S)
    _wheel(d,s,S,70,300,55); _wheel(d,s,S,410,310,48)
def _host(d,s,S):  # บ่าวอ้น quiz host 300x480
    d.rounded_rectangle(s(55,250,245,470),radius=50*S,fill=(250,130,40),outline=BLK,width=5*S)
    d.polygon(s(120,258,150,280,180,258,180,300,150,280,120,300),fill=(230,40,60),outline=BLK)
    d.text(s(112,320),"อ้น",font=font(48*S),fill=WHITE)
    d.ellipse(s(40,30,260,250),fill=SKIN,outline=BLK,width=5*S)
    d.chord(s(36,10,264,170),180,360,fill=(30,110,200),outline=BLK,width=5*S); d.rectangle(s(150,80,290,105),fill=(30,110,200),outline=BLK,width=4*S)
    for x in (110,190): d.ellipse(s(x-16,125,x+16,160),fill=BLK); d.ellipse(s(x-6,130,x+4,142),fill=WHITE)
    d.arc(s(100,160,200,220),20,160,fill=BLK,width=6*S)
    d.ellipse(s(60,170,95,195),fill=(250,150,150)); d.ellipse(s(205,170,240,195),fill=(250,150,150))
    d.line(s(240,330,285,250),fill=SKIN,width=22*S); d.ellipse(s(268,215,300,250),fill=(60,60,70),outline=BLK,width=3*S)  # mic
def _person(d,s,S,col=(60,90,180),hair=BLK,hat=False):  # 150x335
    d.ellipse(s(40,0,110,70),fill=SKIN,outline=BLK,width=3*S); d.chord(s(38,-4,112,50),180,360,fill=hair)
    if hat: d.ellipse(s(10,0,140,30),fill=(240,220,150),outline=BLK,width=3*S); d.chord(s(40,-25,110,30),180,360,fill=(240,220,150),outline=BLK,width=3*S)
    d.rounded_rectangle(s(25,75,125,230),radius=30*S,fill=col,outline=BLK,width=3*S)
    d.rectangle(s(40,225,65,330),fill=(50,50,60)); d.rectangle(s(85,225,110,330),fill=(50,50,60))
def _factory(d,s,S):  # 480x330
    d.rectangle(s(20,140,460,320),fill=(120,110,160),outline=BLK,width=5*S)
    for k in range(3): d.polygon(s(20+k*147,140,20+k*147,70,167+k*147,140),fill=(90,80,130),outline=BLK)
    d.rectangle(s(380,20,420,140),fill=(80,70,110),outline=BLK,width=4*S)
    for x in (60,170,280): d.rectangle(s(x,190,x+70,250),fill=(250,220,140),outline=BLK,width=3*S)
    d.rectangle(s(380,240,430,320),fill=(60,50,80),outline=BLK,width=3*S)
def _ship(d,s,S):  # 640x300
    d.polygon(s(20,170,620,170,560,280,80,280),fill=(40,60,120),outline=BLK); d.line(s(20,170,620,170,560,280,80,280,20,170),fill=BLK,width=5*S)
    cols=[(230,60,70),(250,190,50),(60,180,110),(70,140,230)]
    for k in range(8):
        x=70+(k%4)*110; y=110 if k<4 else 60
        if k>=4 and k%4==3: continue
        d.rectangle(s(x,y,x+100,y+55),fill=cols[k%4],outline=BLK,width=3*S)
    d.rectangle(s(500,40,580,170),fill=WHITE,outline=BLK,width=4*S); d.rectangle(s(515,60,565,90),fill=(170,225,250))
def _lpg(d,s,S):  # 220x320
    d.rounded_rectangle(s(30,60,190,310),radius=70*S,fill=(70,150,230),outline=BLK,width=5*S)
    d.rectangle(s(80,20,140,65),fill=(180,180,190),outline=BLK,width=4*S); d.text(s(62,150),"LPG",font=font(52*S),fill=WHITE)
def _battery(d,s,S):  # 200x320
    d.rounded_rectangle(s(30,40,170,310),radius=20*S,fill=(40,40,50),outline=BLK,width=5*S); d.rectangle(s(75,15,125,42),fill=(120,120,130),outline=BLK,width=3*S)
    for k in range(4): d.rectangle(s(50,250-k*55,150,290-k*55),fill=TRUE_C)
    d.polygon(s(110,70,70,170,105,170,85,240,135,140,100,140),fill=GOLD,outline=BLK)
def _phone(d,s,S):  # 240x440
    d.rounded_rectangle(s(10,10,230,430),radius=30*S,fill=(30,30,40),outline=BLK,width=4*S); d.rounded_rectangle(s(25,50,215,390),radius=12*S,fill=(240,245,255))
    d.rectangle(s(25,50,215,140),fill=(120,200,240))
    d.rounded_rectangle(s(45,300,195,360),radius=20*S,fill=TRUE_C); d.text(s(90,308),"เรียก",font=font(34*S),fill=WHITE)
    d.ellipse(s(100,170,140,210),fill=FALSE_C); d.polygon(s(105,200,135,200,120,235),fill=FALSE_C)
def _trophy(d,s,S):  # 300x360
    d.chord(s(50,20,250,240),0,180,fill=GOLD,outline=BLK,width=5*S); d.rectangle(s(50,20,250,130),fill=GOLD,outline=BLK,width=5*S)
    d.rectangle(s(54,120,246,132),fill=GOLD)
    for x0,x1 in ((10,60),(240,290)): d.arc(s(x0,40,x1,150),90 if x0>100 else 270,90+180 if x0>100 else 270+180,fill=BLK,width=8*S)
    d.rectangle(s(125,235,175,290),fill=GOLD,outline=BLK,width=4*S); d.rounded_rectangle(s(70,285,230,345),radius=10*S,fill=(120,70,30),outline=BLK,width=4*S)
def _doc(d,s,S):  # 320x400
    d.rectangle(s(20,20,300,380),fill=(250,245,230),outline=BLK,width=5*S)
    for y in range(110,330,36): d.line(s(50,y,270,y),fill=(170,160,150),width=4*S)
    d.ellipse(s(200,290,280,370),outline=FALSE_C,width=6*S)
def _plate(d,s,S):  # 360x200 license plate
    d.rounded_rectangle(s(10,10,350,190),radius=18*S,fill=(250,250,245),outline=BLK,width=6*S)
    d.text(s(60,40),"รับจ้าง",font=font(70*S),fill=BLK)
def _card(d,s,S):  # 360x230 licence card
    d.rounded_rectangle(s(10,10,350,220),radius=18*S,fill=(220,235,250),outline=BLK,width=5*S)
    d.rectangle(s(30,40,130,160),fill=(200,200,210),outline=BLK,width=3*S); d.ellipse(s(55,55,105,105),fill=SKIN)
    for y in (60,100,140): d.line(s(150,y,320,y),fill=(120,130,150),width=6*S)
SP={}
for k,f,sz in [("bkk",_tuktuk,(540,380)),("frog",_frog,(540,380)),("midget",_midget,(520,340)),("ape",_ape,(520,340)),("samlor",_samlor,(460,380)),
    ("host",_host,(300,480)),("factory",_factory,(480,330)),("ship",_ship,(640,300)),("lpg",_lpg,(220,320)),("battery",_battery,(200,320)),
    ("phone",_phone,(240,440)),("trophy",_trophy,(300,360)),("doc",_doc,(320,400)),("plate",_plate,(360,200)),("card",_card,(360,230))]:
    SP[k]=spr(*sz,f)
SP["bkk2"]=spr(540,380,lambda d,s,S:_tuktuk(d,s,S,(240,180,40),(40,160,90),(230,40,60)))
SP["ev"]=spr(540,380,lambda d,s,S:_tuktuk(d,s,S,(60,190,220),(250,250,250),TRUE_C))
SP["people"]=[spr(150,335,lambda d,s,S,c=c,h=h:_person(d,s,S,c,BLK,h)) for c,h in [((60,90,180),False),((230,70,90),True),((60,160,90),False),((240,170,40),True),((150,80,180),False)]]
_sc={}
def scl(n,f=0.6):
    key=(n,round(f,3))
    if key not in _sc:
        im=SP[n]; _sc[key]=im.resize((max(1,int(im.width*f)),max(1,int(im.height*f))),Image.LANCZOS)
        if len(_sc)>400: _sc.clear()
    return _sc[key]
def flip(im): return im.transpose(Image.FLIP_LEFT_RIGHT)
def rot(im,a): return im.rotate(a,resample=Image.BICUBIC,expand=True)
def put(fr,im,cx,cy,bob=0.0,t=0):
    y=cy+bob*math.sin(t*2.2); fr.alpha_composite(im,(int(cx-im.width/2),int(y-im.height/2)))
def pop(t,start=0.0,dur=0.35):
    u=(t-start)/dur
    if u<=0: return 0
    if u>=1: return 1
    return u+0.3*math.sin(u*math.pi)
def popin(fr,n,cx,cy,lt,start=0.0,f=1.0,bob=0,gt=0):
    p=pop(lt,start)
    if p>0.05: put(fr,scl(n,round(f*min(1.1,p),2)),cx,cy,bob,gt)
def pill(d,cx,cy,txt,size=48,bg=VIO,fg=WHITE,ol=GOLD):
    f=font(size); w=tw(d,txt,f)
    d.rounded_rectangle((cx-w/2-28,cy-size*0.6-12,cx+w/2+28,cy+size*0.75+10),radius=int(size*0.8),fill=bg,outline=ol,width=4)
    d.text((cx-w/2,cy-size*0.62),txt,font=f,fill=fg)
def speech(d,x,y,txt,size=52,col=WHITE,tail=-1):
    f=font(size); w=tw(d,txt,f)
    d.rounded_rectangle((x-w/2-34,y-22,x+w/2+34,y+size+34),radius=34,fill=col,outline=BLK,width=5)
    d.polygon([(x+tail*30,y+size+30),(x+tail*100,y+size+90),(x+tail*-10,y+size+30)],fill=col,outline=BLK)
    d.text((x-w/2,y),txt,font=f,fill=INK)
def tfbtn(d,cx,cy,val,r=120,lit=True,press=0.0):
    col=TRUE_C if val else FALSE_C
    if not lit: col=tuple(int(c*0.45) for c in col)
    dy=int(14*press)
    d.ellipse((cx-r,cy-r*0.55+22,cx+r,cy+r*0.55+22),fill=tuple(int(c*0.5) for c in col),outline=BLK,width=5)
    d.ellipse((cx-r,cy-r*0.55+dy,cx+r,cy+r*0.55+dy),fill=col,outline=BLK,width=6)
    text_c(d,cx,cy-int(r*0.32)+dy,"จริง" if val else "มั่ว",int(r*0.55),fill=WHITE,stroke=4)
def bignum(d,cx,cy,s,size,col):
    f=font(size); w=tw(d,s,f)
    d.text((cx-w/2+10,cy-size*0.62+10),s,font=f,fill=(0,0,0))
    d.text((cx-w/2,cy-size*0.62),s,font=f,fill=col,stroke_width=8,stroke_fill=WHITE)
def arrow(d,x1,y1,x2,y2,col=GOLD,w=14):
    d.line((x1,y1,x2,y2),fill=col,width=w); a=math.atan2(y2-y1,x2-x1)
    d.polygon([(x2+30*math.cos(a),y2+30*math.sin(a)),(x2+26*math.cos(a+2.3),y2+26*math.sin(a+2.3)),(x2+26*math.cos(a-2.3),y2+26*math.sin(a-2.3))],fill=col)
def cross(d,cx,cy,r=60,col=FALSE_C):
    d.line((cx-r,cy-r,cx+r,cy+r),fill=col,width=20); d.line((cx-r,cy+r,cx+r,cy-r),fill=col,width=20)
def check(d,cx,cy,r=60,col=TRUE_C):
    d.line((cx-r,cy,cx-r*0.3,cy+r*0.7),fill=col,width=20); d.line((cx-r*0.3,cy+r*0.7,cx+r,cy-r*0.6),fill=col,width=20)
def waves(d,x,y,t,n=3,col=GOLD):
    for k in range(n):
        r=40+((t*120+k*50)%150); a=max(0,255-int(r*1.6))
        d.arc((x-r,y-r,x+r,y+r),-50,50,fill=(*col,a),width=10)
def smoke(d,x,y,t,col=(200,200,210)):
    for k in range(4):
        u=((t*0.8+k*0.25)%1.0); r=20+u*50
        d.ellipse((x-r-u*160,y-r-u*60,x+r-u*160,y+r-u*60),fill=(*col,int(160*(1-u))))
def skyline(d,y=812,col=(80,40,120)):
    rnd=random.Random(3); x=0
    while x<W:
        w=rnd.randint(90,180); h=rnd.randint(150,380)
        d.rectangle((x,y-h,x+w,y),fill=col)
        for yy in range(y-h+20,y-20,40):
            for xx in range(x+15,x+w-20,35): d.rectangle((xx,yy,xx+14,yy+18),fill=(255,220,120,120))
        x+=w+rnd.randint(10,40)
def confetti(d,t,seed=1,n=60):
    rnd=random.Random(seed)
    for k in range(n):
        x=rnd.randint(0,W)+40*math.sin(t*2+k); y=(rnd.randint(-300,0)+t*420+k*13)%900+120
        c=[GOLD,TRUE_C,FALSE_C,CYAN,MAG][k%5]; a=t*5+k
        d.polygon([(x+12*math.cos(a),y+6*math.sin(a)),(x-12*math.cos(a),y-6*math.sin(a)),(x-12*math.cos(a)+4,y-6*math.sin(a)+12)],fill=c)
def spot(d,t,x0,col=(255,255,200,40)):
    a=math.sin(t*0.8+x0)*0.5
    d.polygon([(x0-30,0),(x0+30,0),(960+math.sin(a)*700+260,830),(960+math.sin(a)*700-260,830)],fill=col)
def qcard(d,cx,cy,n,txt,sc=1.0):
    bw,bh=int(1500*sc),int(330*sc)
    d.rounded_rectangle((cx-bw//2+12,cy-bh//2+12,cx+bw//2+12,cy+bh//2+12),radius=40,fill=(0,0,0,120))
    d.rounded_rectangle((cx-bw//2,cy-bh//2,cx+bw//2,cy+bh//2),radius=40,fill=WHITE,outline=GOLD,width=12)
    d.ellipse((cx-bw//2-60,cy-bh//2-60,cx-bw//2+90,cy-bh//2+90),fill=MAG,outline=WHITE,width=6)
    text_c(d,cx-bw//2+15,cy-bh//2-38,str(n),int(90*sc),fill=WHITE,stroke=4)
    text_c(d,cx,cy-bh//2+40,"ความเชื่อ",int(52*sc),fill=MAG,stroke=0)
    text_c(d,cx,cy-int(30*sc),txt,int(84*sc),fill=INK,stroke=0,maxw=int(1380*sc))
def stamp(fr,cx,cy,val,p,ang=-12):
    if p<=0.02: return
    s=max(0.2,2.2-1.2*min(1,p)) if p<1 else 1.0
    col=TRUE_C if val else FALSE_C; txt="จริง!" if val else "มั่ว!"
    im=Image.new("RGBA",(760,360)); d=ImageDraw.Draw(im)
    d.rounded_rectangle((20,20,740,340),radius=40,outline=col,width=22); d.rounded_rectangle((50,50,710,310),radius=30,fill=(*col,235))
    text_c(d,380,70,txt,190,fill=WHITE,stroke=8,sc=BLK)
    im=rot(im.resize((int(760*s),int(360*s))),ang); put(fr,im,cx,cy)
def ring_timer(d,cx,cy,r,frac,num,col=GOLD):
    d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=(20,10,40),outline=WHITE,width=8)
    d.pieslice((cx-r+16,cy-r+16,cx+r-16,cy+r-16),-90,-90+360*frac,fill=col)
    d.ellipse((cx-r+50,cy-r+50,cx+r-50,cy+r-50),fill=(20,10,40))
    text_c(d,cx,cy-int(r*0.55),str(num),int(r*1.0),fill=WHITE,stroke=0)

def visual(fr,d,sc,lt,gt,ch,dur,k):
    cx=960; kind=sc[0]
    if kind=="drive":
        skyline(d); p=(lt*0.35)%1.4-0.2; x=-300+p*2500
        bump=6*abs(math.sin(gt*9))
        put(fr,scl(sc[1],1.1),x,640-bump); smoke(d,x-300,700,gt); waves(d,x+330,560,gt)
        if lt>0.3: text_c(d,cx,300,"ตุ๊ก ตุ๊ก ตุ๊ก!",120,fill=GOLD,stroke=8)
    elif kind=="city":
        skyline(d,812,(60,30,110)); put(fr,scl("bkk",1.25),cx-80+20*math.sin(gt*0.8),610,4,gt)
        r=60+10*math.sin(gt*5); d.ellipse((cx-80-300-r,330-r*0.4,cx-80+300+r,330+r*0.4),outline=GOLD,width=8)
    elif kind=="tourists":
        put(fr,scl("bkk2",1.0),cx+330,620,3,gt)
        for j in range(3): p=pop(lt,0.2+j*0.25); put(fr,SP["people"][j+1].resize((int(150*1.05),int(335*1.05))),cx-640+j*190,640,6*abs(math.sin(gt*3+j)),0) if p>0.1 else None
        if lt>0.8: speech(d,cx-450,250,"ขอนั่งหน่อย!",54)
    elif kind=="tourists_say":
        for j in range(3): put(fr,SP["people"][j],cx-640+j*190,640,6*abs(math.sin(gt*3+j)),0)
        put(fr,scl("bkk",0.9),cx+420,640,3,gt); waves(d,cx+700,560,gt)
        if lt>0.4: speech(d,cx-450,240,"tuk-tuk!",64)
    elif kind=="tf_both":
        tfbtn(d,cx-330,560,True,170,lit=int(gt*3)%2==0,press=0); tfbtn(d,cx+330,560,False,170,lit=int(gt*3)%2==1)
        text_c(d,cx,300,"?",160,fill=GOLD)
    elif kind=="host":
        put(fr,scl("host",1.25),cx-420,560,8,gt)
        if lt>0.2: speech(d,cx+120,330,sc[1],80,tail=-1)
        put(fr,scl("bkk",0.7),cx+420,690,3,gt)
    elif kind=="logo":
        for x0 in (300,960,1620): spot(d,gt,x0)
        s=min(1.0,pop(lt,0.1,0.5))
        if s>0.05:
            text_c(d,cx,330,"จริง",int(170*s),fill=TRUE_C,stroke=10,sc=WHITE)
            text_c(d,cx,520,"หรือ มั่ว?",int(170*s),fill=FALSE_C,stroke=10,sc=WHITE)
        put(fr,scl("bkk",0.45),cx+650,300+30*math.sin(gt*2))
    elif kind=="seven":
        for j in range(7):
            p=pop(lt,0.1+j*0.18)
            if p<0.05: continue
            x=210+j*250; y=540+12*math.sin(gt*3+j)
            d.rounded_rectangle((x-100,y-140,x+100,y+140),radius=24,fill=MAG if j%2 else VIO,outline=GOLD,width=8)
            text_c(d,x,y-90,str(j+1),int(130*min(1,p)),fill=WHITE,stroke=5)
    elif kind=="rules":
        put(fr,scl("host",1.0),cx-600,580,6,gt)
        tfbtn(d,cx-40,560,True,150,press=max(0,math.sin(gt*4))); tfbtn(d,cx+420,560,False,150,press=max(0,math.sin(gt*4+3)))
        text_c(d,cx+190,300,"ทายในใจ!",80,fill=GOLD)
    elif kind=="timer3":
        frac=(lt%3)/3; ring_timer(d,cx,520,250,1-frac,3-int(lt%3))
    elif kind=="reveal_demo":
        o=min(1,max(0,(lt-0.3)/1.0)); stamp(fr,cx,520,True,pop(lt,0.9,0.3),-8)
        d=ImageDraw.Draw(fr)
        for side in (-1,1):
            x=cx+side*(480+o*560)
            d.rectangle((x-480,200,x+480,820),fill=(170,20,50));
            for xx in range(int(x-480),int(x+480),60): d.line((xx,200,xx,820),fill=(120,10,35),width=8)
    elif kind=="score":
        d.rounded_rectangle((cx-420,330,cx+420,750),radius=30,fill=(15,10,30),outline=GOLD,width=10)
        text_c(d,cx,360,"คะแนน",60,fill=GOLD,stroke=0)
        n=sc[1]; bignum(d,cx,600,("+1" if lt%2<1 else str(n)),220,TRUE_C)
    elif kind=="trophy":
        put(fr,scl("trophy",1.3),cx-300,540,6,gt); confetti(d,lt,ch)
        bignum(d,cx+330,560,f"{sc[1]}/7" if sc[1]==7 else "5+",220,GOLD)
    elif kind=="q":
        n=sc[1]; s=min(1.0,pop(lt,0.0,0.45))
        if s>0.05: qcard(d,cx,470,n,MYTH[n],s)
        if lt>0.6: tfbtn(d,cx-300,760,True,110,press=0); tfbtn(d,cx+300,760,False,110)
        put(fr,scl("host",0.7),180,640,5,gt)
    elif kind=="cd":
        n=sc[1]; frac=min(1,lt/max(0.5,dur)); num=max(1,3-int(frac*3))
        qcard(d,cx,330,n,MYTH[n],0.75)
        ring_timer(d,cx,640,170,1-frac,num,FALSE_C if num==1 else GOLD)
        tfbtn(d,cx-450,660,True,110,lit=int(gt*4)%2==0); tfbtn(d,cx+450,660,False,110,lit=int(gt*4)%2==1)
    elif kind=="ans":
        n=sc[1]; v=ANS[n]; qcard(d,cx,330,n,MYTH[n],0.75)
        stamp(fr,cx,630,v,pop(lt,0.05,0.3));
        if lt>0.3 and v: confetti(ImageDraw.Draw(fr),lt,n,40)
    elif kind=="route":
        a,b,v=sc[1],sc[2],sc[3]
        for x,lab,col in ((330,a,(230,60,80)),(1590,b,(40,120,220))):
            d.rounded_rectangle((x-210,320,x+210,520),radius=30,fill=WHITE,outline=col,width=10)
            text_c(d,x,375,lab,84,fill=col,stroke=0)
        for x in range(560,1380,60): d.line((x,600,x+30,600),fill=WHITE,width=8)
        p=min(1,lt/2.5); x=560+p*820; put(fr,scl(v,0.6),x,560-8*abs(math.sin(gt*8)))
        if p>=1: arrow(d,1380,600,1400,600)
    elif kind=="vehicle":
        put(fr,scl(sc[1],1.45),cx,560,4,gt)
        if lt>0.4: pill(d,cx,290,sc[2],56,MAG)
        for j in range(5):
            a=gt*1.5+j*1.25; d.ellipse((cx+520*math.cos(a)-10,520+260*math.sin(a)-10,cx+520*math.cos(a)+10,520+260*math.sin(a)+10),fill=GOLD)
    elif kind=="year":
        put(fr,scl(sc[2],1.1),cx+330,590,4,gt)
        s=min(1,pop(lt,0.1,0.4))
        if s>0.05:
            d.rounded_rectangle((180,360,180+int(600*s),660),radius=30,fill=(15,10,30),outline=GOLD,width=10)
            if s>0.8: text_c(d,480,440,sc[1],92,fill=GOLD,stroke=0,maxw=540)
    elif kind=="cargo":
        put(fr,scl("midget",1.4),cx,580,3,gt)
        for j in range(3):
            y=330-max(0,(1-pop(lt,0.3+j*0.3))*300)
            d.rectangle((cx-330+j*120,y+60,cx-230+j*120,y+150),fill=(200,140,70),outline=BLK,width=5); d.line((cx-330+j*120,y+105,cx-230+j*120,y+105),fill=BLK,width=4)
    elif kind=="convert":
        a,b=sc[1],sc[2]; put(fr,scl(a,0.95),cx-470,580,3,gt); put(fr,scl(b,0.95),cx+470,580,3,gt+1)
        arrow(d,cx-130,580,cx+120,580,GOLD,20)
        for j in range(6):
            ang=gt*4+j; d.line((cx+30*math.cos(ang),420+30*math.sin(ang),cx+60*math.cos(ang),420+60*math.sin(ang)),fill=GOLD,width=6)
    elif kind=="brands":
        names=["Daihatsu","Hino","Mazda","Mitsubishi"]; cols=[MAG,(40,120,220),TRUE_C,(240,150,30)]
        for j,n in enumerate(names):
            if lt>0.2+j*0.35: pill(d,330+j*420,420+16*math.sin(gt*3+j),n,64,cols[j],WHITE,WHITE)
        put(fr,scl("midget",0.8),cx,670,3,gt)
    elif kind=="compare":
        a,b,mode=sc[1],sc[2],sc[3]
        put(fr,scl(a,0.9),cx-440,560,3,gt); put(fr,scl(b,0.9),cx+440,560,3,gt+1)
        if mode==0:
            pill(d,cx-440,790,"ญี่ปุ่น",54,(230,60,80)); pill(d,cx+440,790,"อิตาลี",54,(40,150,90))
            if lt>0.6: check(d,cx-440,300,70)
        else:
            pill(d,cx-440,790,"หัวกบ",54,(40,150,140)); pill(d,cx+440,790,"แบบกรุงเทพ",54,(40,100,210))
            text_c(d,cx,420,"?",200,fill=GOLD)
    elif kind=="factory":
        put(fr,scl("factory",1.2),cx-300,560);
        for j in range(3):
            x=cx+120+((lt*160+j*260)%780); put(fr,scl(["bkk","bkk2","ev"][j],0.45),x,720)
        for j in range(3):
            u=(gt*0.6+j*0.33)%1; d.ellipse((cx-60-u*40-30-u*30,280-u*120-30-u*30,cx-60-u*40+30+u*30,280-u*120+30+u*30),fill=(230,230,240,int(150*(1-u))))
    elif kind=="samlor":
        skyline(d,812,(70,35,110)); x=cx-200+80*math.sin(gt*0.7); put(fr,scl("samlor",1.25),x,600,5*abs(math.sin(gt*6)),0)
        for j in range(3): d.ellipse((x+250+j*24,360+((gt*80+j*20)%60),x+262+j*24,384+((gt*80+j*20)%60)),fill=(120,200,255))
        if lt>0.5: pill(d,cx+520,330,"ออกแรงปั่น!",54,MAG)
    elif kind=="ban":
        item=sc[1]; put(fr,scl(item,1.0 if item!="plate" else 1.2),cx-250,560)
        p=pop(lt,0.3,0.4)
        if p>0.05:
            r=int(270*min(1.1,p)); d.ellipse((cx-250-r,560-r,cx-250+r,560+r),outline=FALSE_C,width=30); d.line((cx-250-r*0.7,560-r*0.7,cx-250+r*0.7,560+r*0.7),fill=FALSE_C,width=30)
        if lt>0.6:
            d.rounded_rectangle((cx+200,420,cx+760,640),radius=30,fill=(15,10,30),outline=GOLD,width=10); text_c(d,cx+480,475,sc[2],90,fill=GOLD,stroke=0,maxw=520)
    elif kind=="swap":
        p=min(1,lt/2.2)
        put(fr,scl("samlor",0.95),cx-300-p*900,620,0,0)
        put(fr,scl("bkk",1.0),cx+1100-p*1000,620,4*abs(math.sin(gt*8)),0)
        if p>0.85: check(d,cx+100,320,60)
    elif kind=="leg_engine":
        d.rounded_rectangle((180,330,820,760),radius=30,fill=(255,255,255,40),outline=WHITE,width=6)
        d.rounded_rectangle((1100,330,1740,760),radius=30,fill=(255,255,255,40),outline=WHITE,width=6)
        put(fr,scl("samlor",0.95),500,560,3,gt); put(fr,scl("bkk",0.9),1420,560,3,gt)
        arrow(d,860,545,1060,545,GOLD,22); text_c(d,500,345,"แรงขา",56,fill=WHITE); text_c(d,1420,345,"เครื่องยนต์",56,fill=WHITE)
        smoke(d,1180,620,gt)
    elif kind=="sound":
        put(fr,scl("bkk",1.0),cx-360,620,4*abs(math.sin(gt*9)),0)
        for j,(x,y) in enumerate(((cx+120,360),(cx+420,470),(cx+680,360))):
            if lt>0.2+j*0.35:
                s=1+0.1*math.sin(gt*8+j); text_c(d,x,y,"ตุ๊ก!",int(110*s),fill=[GOLD,CYAN,MAG][j],stroke=8)
        waves(d,cx-60,560,gt)
    elif kind=="names":
        put(fr,scl("bkk",0.95),cx,690,3,gt)
        if lt>0.3: pill(d,cx-380,380,"สามล้อเครื่อง",70,MAG)
        if lt>1.3: pill(d,cx+420,380,"สามล้อ",70,(40,120,220))
    elif kind=="globe":
        gx,gy,R=cx,560,250
        d.ellipse((gx-R,gy-R,gx+R,gy+R),fill=(40,120,220),outline=WHITE,width=8)
        for j in range(5):
            off=(gt*60+j*110)%(2*R)-R; d.ellipse((gx+off-60,gy-150+j*70,gx+off+60,gy-110+j*70),fill=(70,190,100))
        d.ellipse((gx-R,gy-R,gx+R,gy+R),outline=WHITE,width=8)
        labs=sc[1]; n=len(labs)
        for j,l in enumerate(labs):
            a=-math.pi/2+j*2*math.pi/n+0.3; x=gx+(R+250)*math.cos(a); y=gy+(R+70)*math.sin(a)
            if lt>0.2+j*0.3: pill(d,x,y,l,50,MAG)
        put(fr,scl("bkk",0.35),gx+(R+40)*math.cos(gt*1.2),gy+(R+40)*math.sin(gt*1.2))
    elif kind=="doc":
        put(fr,scl("doc",1.1),cx-350,560,0,gt)
        d.rounded_rectangle((cx+20,350,cx+780,550),radius=30,fill=(15,10,30),outline=GOLD,width=10); text_c(d,cx+400,395,sc[1],90,fill=GOLD,stroke=0)
        if lt>0.5: pill(d,cx+400,650,sc[2],52,FALSE_C)
    elif kind=="reasons":
        put(fr,scl("bkk",0.8),360,600,3,gt)
        for j,r in enumerate(sc[1]):
            if lt>0.2+j*0.6:
                y=360+j*170; d.rounded_rectangle((760,y-60,1680,y+70),radius=26,fill=WHITE,outline=FALSE_C,width=8)
                cross(d,830,y+5,30); text_c(d,1240,y-36,r,66,fill=INK,stroke=0,maxw=760)
    elif kind=="crowd":
        put(fr,scl("bkk",0.9),cx,560,3,gt)
        for j in range(5):
            x=200+j*380 if j<2 else 200+(j+1)*380; x=[230,470,1450,1690,960][j]; y=640 if j<4 else 900
            if j==4: continue
            put(fr,SP["people"][j],x,640,10*abs(math.sin(gt*4+j)),0)
            hy=380-((gt*90+j*40)%140)
            d.polygon([(x-22,hy),(x,hy+26),(x+22,hy),(x+11,hy-12),(x,hy-4),(x-11,hy-12)],fill=FALSE_C)
    elif kind=="cities":
        labs=sc[1]; n=len(labs)
        d.rounded_rectangle((260,280,1660,800),radius=40,fill=(255,255,255,30),outline=WHITE,width=6)
        for j,l in enumerate(labs):
            x=cx+(j-(n-1)/2)*460; y=560
            p=pop(lt,0.2+j*0.4)
            if p<0.05: continue
            yy=y-int(40*(1-min(1,p)))
            d.ellipse((x-50,yy-160,x+50,yy-60),fill=FALSE_C,outline=WHITE,width=6); d.polygon([(x-40,yy-90),(x+40,yy-90),(x,yy)],fill=FALSE_C)
            d.ellipse((x-18,yy-128,x+18,yy-92),fill=WHITE)
            pill(d,x,yy+80,l,56,VIO)
    elif kind=="chart":
        d.line((300,780,300,320),fill=WHITE,width=8); d.line((300,780,1650,780),fill=WHITE,width=8)
        p=min(1,lt/2.5); pts=[(300+u*1300,600-30*math.sin(u*9)*0.3) for u in [i/40*p for i in range(41)]]
        d.line(pts,fill=GOLD,width=14)
        d.line((300,600,1600,600),fill=(255,255,255,90),width=4)
        put(fr,scl("bkk",0.4),pts[-1][0],pts[-1][1]-70)
        text_c(d,1450,330,"จดทะเบียนใหม่ ✗",54,fill=FALSE_C,stroke=4) if False else pill(d,1300,360,"ห้ามจดเพิ่ม",56,FALSE_C)
    elif kind=="big":
        s=min(1,pop(lt,0.1,0.4)); bignum(d,cx,500,sc[1],int(220*max(0.1,s)),GOLD)
        if lt>0.5: pill(d,cx,720,sc[2],50,VIO)
    elif kind=="shield":
        put(fr,scl("bkk",1.0),cx,600,3,gt)
        r=420+12*math.sin(gt*4)
        d.arc((cx-r,600-r*0.75,cx+r,600+r*0.75),190,350,fill=CYAN,width=18)
        for j in range(4):
            a=gt*2+j*1.6; x=cx+600*math.cos(a); y=320+60*math.sin(a*2)
            d.text((x,y),"★",font=font(60),fill=GOLD) if False else d.ellipse((x-14,y-14,x+14,y+14),fill=GOLD)
    elif kind=="frog_parts":
        put(fr,scl("frog",1.45),cx-80,580,3,gt)
        labs=[("หัวมน",cx+340,330),("ไฟหน้ากลมโต",cx+520,470),("จมูกยื่น",cx+500,700)]
        for j,(l,x,y) in enumerate(labs):
            if lt>0.3+j*0.6:
                arrow(d,x-60,y,cx+250,y+40*(j-1)+30,WHITE,8); pill(d,x+80,y,l,48,MAG)
    elif kind=="seats":
        put(fr,scl("frog",1.3),cx,560,0,gt)
        pos=[(cx+260,450),(cx+330,450)]+[(cx-300+j*110,500) for j in range(4)]
        for j,(x,y) in enumerate(pos):
            if lt>0.2+j*0.3:
                d.ellipse((x-34,y-90,x+34,y-22),fill=SKIN,outline=BLK,width=4); d.chord((x-40,y-40,x+40,y+60),180,360,fill=[MAG,CYAN,GOLD,TRUE_C,FALSE_C,ORANGE][j],outline=BLK,width=4)
        if lt>2.2: pill(d,cx,860-60,"2 หน้า + 4 หลัง = 6 คน",54,VIO)
    elif kind=="license":
        put(fr,scl("card",1.3),cx-280,560,4,gt); pill(d,cx-280,780,"ใบขับขี่สามล้อ",48,VIO)
        if lt>0.5: cross(d,cx-280,560,150)
        d.rounded_rectangle((cx+180,420,cx+760,620),radius=30,fill=(15,10,30),outline=GOLD,width=10); text_c(d,cx+470,465,"ค.ศ. 1965",90,fill=GOLD,stroke=0)
    elif kind=="museum":
        for x0 in (700,1220): spot(d,gt,x0,(255,250,200,60))
        d.rounded_rectangle((cx-520,250,cx+520,800),radius=10,outline=GOLD,width=28)
        put(fr,scl("frog",1.25),cx,560,3,gt)
        pill(d,cx,860-40,"ของหายาก",48,MAG)
    elif kind=="ship":
        for j in range(6): d.arc((j*340-100,720+10*math.sin(gt*2+j),j*340+240,800+10*math.sin(gt*2+j)),200,340,fill=(120,190,255),width=8)
        x=cx-200+(lt*60); put(fr,scl("ship",1.25),x,600+6*math.sin(gt*2))
        put(fr,scl("bkk",0.3),x-160,430)
        for j,l in enumerate(sc[1]):
            if lt>0.4+j*0.4: pill(d,1520,330+j*120,l,52,MAG)
    elif kind=="lpg":
        put(fr,scl("bkk",1.05),cx-260,600,3,gt); put(fr,scl("lpg",1.2),cx+460,560,4,gt+1)
        arrow(d,cx+300,560,cx+40,600,GOLD,16)
        if lt>0.5: pill(d,cx+460,300,"ส่วนใหญ่ใช้ LPG",54,(40,120,220))
    elif kind=="ev":
        put(fr,scl("ev",1.05),cx-260,600,3,gt); put(fr,scl("battery",1.2),cx+460,560,4,gt+1)
        d.line((cx+360,620,cx+120,640),fill=BLK,width=14)
        if lt>0.4: pill(d,cx-260,330,"ไม่มีควันจากท่อ",54,TRUE_C)
    elif kind=="phone":
        put(fr,scl("phone",1.25),cx-360,560,6,gt); put(fr,scl("ev",0.9),cx+380,620,3,gt+1)
        if lt>0.6: pill(d,cx+380,330,"ค.ศ. 2018 • กรุงเทพ",54,VIO)
    elif kind=="quiet":
        put(fr,scl("ev",1.1),cx-200,600,2,gt)
        text_c(d,cx+450,380,"ตุ๊ก...?",100,fill=(255,255,255,140),stroke=0)
        if int(gt*2)%2: text_c(d,cx+460,520,"ซู่~",90,fill=CYAN,stroke=6)
    elif kind=="board":
        hl=sc[1]
        d.rounded_rectangle((210,190,1710,890),radius=34,fill=(15,10,30),outline=GOLD,width=10)
        for n in range(1,8):
            y=215+(n-1)*95; on=(hl==0 and lt>0.1*n) or (hl>=n)
            rowc=(60,40,90) if n!=hl else (130,95,30)
            d.rounded_rectangle((240,y,1680,y+80),radius=20,fill=rowc)
            text_c(d,290,y+8,str(n),52,fill=GOLD,stroke=0)
            f=font(42); d.text((340,y+16),MYTH[n],font=f,fill=WHITE)
            if on:
                col=TRUE_C if ANS[n] else FALSE_C
                d.rounded_rectangle((1490,y+8,1660,y+72),radius=18,fill=col,outline=WHITE,width=3)
                text_c(d,1575,y+12,"จริง" if ANS[n] else "มั่ว",44,fill=WHITE,stroke=2)
            if n==hl: f2=font(32); d.text((1475-tw(d,"» "+FACT[n],f2)-20,y+22),"» "+FACT[n],font=f2,fill=GOLD)
    elif kind=="comment":
        put(fr,scl("host",1.15),cx-480,580,6,gt)
        d.rounded_rectangle((cx-100,300,cx+720,720),radius=30,fill=WHITE,outline=BLK,width=6)
        for j,(l,c) in enumerate((("ได้กี่คะแนน?",MAG),("อยากเล่นเรื่องอะไรต่อ?",(40,120,220)))):
            if lt>0.3+j*1.0:
                d.ellipse((cx-60,370+j*170,cx+20,450+j*170),fill=c); text_c(d,cx+340,380+j*170,l,56,fill=INK,stroke=0,maxw=600)
    elif kind=="subscribe":
        put(fr,scl("host",1.15),cx-560,580,6,gt)
        p=pop(lt,0.1,0.4); s=1+0.06*math.sin(gt*6)
        if p>0.05:
            bw,bh=int(760*s*min(1,p)),int(170*s*min(1,p))
            d.rounded_rectangle((cx+260-bw//2,520-bh//2,cx+260+bw//2,520+bh//2),radius=40,fill=(230,30,40),outline=WHITE,width=8)
            if p>0.8: text_c(d,cx+260,470,"กดติดตาม",96,fill=WHITE,stroke=4)
        text_c(d,cx+260,680,"บ่าวอ้น อินดี้",80,fill=GOLD)
        put(fr,scl("bkk",0.4),cx+260+380*math.cos(gt),320)
    else:
        raise ValueError(kind)

def header(d,chap,rev):
    f=font(40); s=TOPIC; w=tw(d,s,f)
    d.rounded_rectangle((36,28,36+w+60,100),radius=36,fill=MAG,outline=GOLD,width=5)
    d.text((66,38),s,font=f,fill=WHITE)
    f2=font(38); tag="บ่าวอ้น อินดี้"; w2=tw(d,tag,f2)
    d.rounded_rectangle((W-w2-90,28,W-36,100),radius=36,fill=ORANGE,outline=WHITE,width=4)
    d.text((W-w2-63,40),tag,font=f2,fill=WHITE)
    # score rail of 7 bulbs
    x0=W-560; y=150
    for n in range(1,8):
        x=x0+(n-1)*76
        if n in rev: col=TRUE_C if ANS[n] else FALSE_C
        else: col=(90,60,120)
        d.ellipse((x-26,y-26,x+26,y+26),fill=col,outline=WHITE,width=3)
        text_c(d,x,y-21,str(n),32,fill=WHITE,stroke=2)

def caption(d,txt,lt):
    s=min(1,lt/0.25); size=52; f=font(size)
    while tw(d,txt,f)>1000: size-=2; f=font(size)
    w=tw(d,txt,f); x=60; y=128-(1-s)*80
    d.rounded_rectangle((x,y,x+w+70,y+size+30),radius=int((size+30)/2),fill=GOLD,outline=WHITE,width=4)
    d.text((x+35,y+4),txt,font=f,fill=INK)

def subtitle(d,s):
    if not s: return
    size=50; f=font(size)
    while tw(d,s,f)>1700: size-=2; f=font(size)
    w=tw(d,s,f)
    d.rounded_rectangle(((W-w)/2-34,928,(W+w)/2+34,928+size+46),radius=22,fill=(10,0,25,200),outline=(*GOLD,180),width=3)
    d.text(((W-w)/2,940),s,font=f,fill=WHITE,stroke_width=3,stroke_fill=BLK)

def find_block(gt):
    for b in blocks:
        if b[1]<=gt<b[1]+b[2]: return b
    return blocks[-1]

def title_card(fr,d,i,lt,gt):
    for x0 in (250,960,1670): spot(d,gt*1.5,x0,(255,240,180,50))
    # marquee board
    p=pop(lt,0.15,0.5)
    if p>0.05:
        sc=min(1.08,p); bw,bh=int(1300*sc),int(560*sc); x0,y0=960-bw//2,520-bh//2
        d.rounded_rectangle((x0,y0,x0+bw,y0+bh),radius=50,fill=(120,15,90),outline=GOLD,width=14)
        n=40
        for k in range(n):
            u=k/n; per=2*(bw+bh)
            pos=u*per
            if pos<bw: x,y=x0+pos,y0
            elif pos<bw+bh: x,y=x0+bw,y0+pos-bw
            elif pos<2*bw+bh: x,y=x0+bw-(pos-bw-bh),y0+bh
            else: x,y=x0,y0+bh-(pos-2*bw-bh)
            on=(k+int(gt*10))%3==0
            d.ellipse((x-12,y-12,x+12,y+12),fill=(255,250,200) if on else (180,120,40))
        name=TIMING[i]["name"]
        if i<NCH-1:
            parts=name.split(" ",2); top=parts[0]+" "+parts[1]; rest=parts[2] if len(parts)>2 else ""
            if sc>0.9:
                text_c(d,960,y0+70,f"รอบที่ {i}",70,fill=GOLD,stroke=0)
                text_c(d,960,y0+170,top,130,fill=WHITE,stroke=8)
                text_c(d,960,y0+350,rest,80,fill=CYAN,stroke=6,maxw=1150)
        else:
            if sc>0.9:
                text_c(d,960,y0+110,"รอบสุดท้าย",80,fill=GOLD,stroke=0); text_c(d,960,y0+250,name,140,fill=WHITE,stroke=8)
    put(fr,scl("bkk",0.4),-200+(lt/(GAP+TITLE))*2300,900,0,0)

def render(gt):
    kind,bs,bd,i=find_block(gt)
    lt_block=gt-bs
    if kind in ("title",):
        fr=TBG.copy(); ov=Image.new("RGBA",(W,H)); d2=ImageDraw.Draw(ov); title_card(ov,d2,i,lt_block,gt); fr.alpha_composite(ov)
        header(ImageDraw.Draw(fr),i,REV[(i-1,len(PLAN[i-1])-1)]); return fr.convert("RGB")
    fr=BG.copy(); ov=Image.new("RGBA",(W,H)); d2=ImageDraw.Draw(ov)
    if kind=="pad":
        visual(ov,d2,("drive","bkk"),0,gt,0,1,0); fr.alpha_composite(ov); header(ImageDraw.Draw(fr),0,set()); return fr.convert("RGB")
    if kind=="end":
        visual(ov,d2,("subscribe",),lt_block+3,gt,NCH-1,1,0); fr.alpha_composite(ov); header(ImageDraw.Draw(fr),NCH-1,REV[(NCH-1,len(PLAN[-1])-1)]); return fr.convert("RGB")
    segs=TIMING[i]["segs"]; at=lt_block
    k=0
    for j,(a,b,_) in enumerate(segs):
        if at>=a-0.25: k=j
    a=segs[k][0]-0.25 if k>0 else 0
    lt=at-a; dur=segs[k][1]-a
    sc,cap=PLAN[i][k]
    visual(ov,d2,sc,lt,gt,i,dur,k)
    fr.alpha_composite(ov)
    d=ImageDraw.Draw(fr)
    caption(d,cap,lt); header(d,i,REV[(i,k)])
    sub=None
    for (sa,sb,s) in segs:
        if sa-0.15<=at<sb+0.1: sub=s
    if sub is None:
        prev=[s for (sa,sb,s) in segs if sb<=at]
        sub=prev[-1] if prev and at<segs[-1][1]+0.3 else None
    subtitle(d,sub)
    return fr.convert("RGB")

def build_audio():
    # game-show ding-dong for round cards + soft ticks during thinking pauses
    subprocess.run(["ffmpeg","-y","-loglevel","error","-f","lavfi","-i","sine=frequency=784:duration=0.5","-f","lavfi","-i","sine=frequency=523:duration=0.8",
        "-filter_complex","[0]afade=t=out:st=0.1:d=0.4,volume=0.16[a];[1]adelay=350,afade=t=out:st=0.4:d=0.75,volume=0.16[b];[a][b]amix=2:normalize=0","-ar","44100","-ac","1",f"{B}/ding.wav"],check=True)
    subprocess.run(["ffmpeg","-y","-loglevel","error","-f","lavfi","-i","sine=frequency=1400:duration=0.06","-af","afade=t=out:d=0.06,volume=0.12","-ar","44100","-ac","1",f"{B}/tick.wav"],check=True)
    ins=[]; fl=[]
    for i in range(NCH): ins+=["-i",f"{B}/audio/stp{i}.wav"]
    ins+=["-i",f"{B}/ding.wav","-i",f"{B}/tick.wav"]
    n=NCH
    for i in range(n): fl.append(f"[{i}]aresample=44100,aformat=channel_layouts=mono,adelay={int(audio_offsets[i]*1000)}[v{i}]")
    titles=[b for b in blocks if b[0]=="title"]
    ticks=[]
    for i,c in enumerate(TIMING):
        for k in c["cd"]:
            e=audio_offsets[i]+c["segs"][k][1]
            ticks+=[e-1.8+0.1+0.55*m for m in range(3)]
    fl.append(f"[{n}]asplit={len(titles)}"+"".join(f"[c{k}]" for k in range(len(titles))))
    for k,b in enumerate(titles): fl.append(f"[c{k}]adelay={int((b[1]+GAP)*1000)}[d{k}]")
    fl.append(f"[{n+1}]asplit={len(ticks)}"+"".join(f"[t{k}]" for k in range(len(ticks))))
    for k,tt in enumerate(ticks): fl.append(f"[t{k}]adelay={int(tt*1000)}[u{k}]")
    fl.append("".join(f"[v{i}]" for i in range(n))+"".join(f"[d{k}]" for k in range(len(titles)))+"".join(f"[u{k}]" for k in range(len(ticks)))
              +f"amix={n+len(titles)+len(ticks)}:normalize=0,apad,atrim=0:{TOTAL:.3f},loudnorm=I=-16:TP=-1.5:LRA=11[out]")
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
    # centered game-show layout: host in middle, giant green/red buttons either side, question title on top
    im=stage_bg(); d=ImageDraw.Draw(im)
    for x0 in (300,960,1620): spot(d,1.0+x0,x0,(255,250,200,55))
    d=ImageDraw.Draw(im)
    tfbtn(d,330,600,True,250); tfbtn(d,1590,600,False,250)
    put(im,scl("host",0.72),960,440)
    put(im,scl("bkk",1.0),960,715)
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((60,30,1860,250),radius=60,fill=MAG,outline=GOLD,width=12)
    text_c(d,960,40,"ตุ๊กตุ๊ก จริงหรือมั่ว?",150,fill=WHITE,stroke=10,maxw=1720)
    d.rounded_rectangle((420,925,1500,1065),radius=40,fill=GOLD,outline=WHITE,width=8)
    text_c(d,960,937,"7 ความเชื่อ ทายถูกกี่ข้อ?",86,fill=INK,stroke=0,maxw=1020)
    f2=font(46); tag="บ่าวอ้น อินดี้"; w2=tw(d,tag,f2)
    d.rounded_rectangle((60,280,60+w2+70,360),radius=36,fill=ORANGE,outline=WHITE,width=5); d.text((95,290),tag,font=f2,fill=WHITE)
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
