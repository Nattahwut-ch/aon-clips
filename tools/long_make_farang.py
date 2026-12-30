import math, subprocess, sys, os, json, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
# Long landscape video: "ทำไมเรียกว่า ฝรั่ง?" — cartoon story style with host บ่าวอ้น + sidekick ฝรั่งน้อย (talking guava),
# comic panels, speech bubbles, halftone sky studio. 1920x1080.
W,H,FPS=1920,1080,25
FB="/usr/share/fonts/opentype/tlwg/Loma-Bold.otf"; FO="/usr/share/fonts/opentype/tlwg/Loma-BoldOblique.otf"
_fc={}
def font(s,o=False):
    s=max(8,int(s)); k=(s,o)
    if k not in _fc: _fc[k]=ImageFont.truetype(FO if o else FB,s,layout_engine=ImageFont.Layout.RAQM)
    return _fc[k]
B="/home/claude/build_fr"
WHITE=(255,255,255); BLK=(25,22,35); INK=(30,30,50)
SKY1=(70,200,215); SKY2=(160,235,240); STAGE=(255,200,60); STAGED=(225,160,30)
YEL=(255,225,60); PINK=(255,110,150); RED=(235,70,60); BLUE=(60,110,220); PURP=(150,90,210); ORANGE=(250,140,40)
GUAVA=(150,210,80); GUAVAD=(95,160,50); LEAF=(60,150,70); SKIN=(240,200,160); SAND=(240,210,140); SEA=(60,140,210); SEAD=(40,100,170)
LAND=(150,205,120); LANDD=(90,150,80)
TOPIC="ทำไมเรียกว่า ฝรั่ง?"

TIMING=json.load(open(f"{B}/timing.json"))
DISP=[("คริสต์ศักราช หนึ่งพันห้าร้อยสิบเอ็ด","ค.ศ. 1511"),("ปีหนึ่งพันห้าร้อยสิบเอ็ด","ปี 1511"),("ปีหนึ่งพันห้าร้อยสิบหก","ปี 1516"),
 ("ปีหนึ่งพันหกร้อยแปดสิบ","ปี 1680"),("ปีหนึ่งพันหกร้อยสิบสอง","ปี 1612"),("ปีหนึ่งพันหกร้อยแปด","ปี 1608"),
 ("ทศวรรษหนึ่งพันแปดร้อยสามสิบ","ทศวรรษ 1830"),("คริสต์ศตวรรษที่สิบหก ถึงสิบเจ็ด","คริสต์ศตวรรษที่ 16–17"),("คริสต์ศตวรรษที่สิบ","คริสต์ศตวรรษที่ 10"),
 ("ราวพันห้าร้อยปี","ราว 1,500 ปี"),("ราวพันสองร้อยปี","ราว 1,200 ปี"),("ราวสามร้อยคน","ราว 300 คน"),("เกือบสองร้อยปี","เกือบ 200 ปี"),
 ("ในหกบท","ใน 6 บท"),("อีกห้าปี","อีก 5 ปี"),
 ("ชาวแฟรงก์ ชาวแฟรงก์เป็น","ชาวแฟรงก์ (Franks) ชาวแฟรงก์เป็น"),("ฟรานซ์ ในวันนี้","France ในวันนี้"),("ฟิรังกี ในภาษาฮินดี","ฟิรังกี (Firangi) ในภาษาฮินดี"),
 ("ปะรังกิ","ปะรังกิ (Parangi)"),("ฝอหลางจี","ฝอหลางจี (Folangji)"),("ซิเดียม กวายาวา","ซิเดียม กวายาวา (Psidium guajava)"),
 ("ฟรองเซ แบบไทยๆ","ฟรองเซ (Français) แบบไทยๆ"),("ดูอาร์เต เฟอร์นันเดส","ดูอาร์เต เฟอร์นันเดส (Duarte Fernandes)"),
 ("เอ็ดมันด์ โรเบิร์ตส์","เอ็ดมันด์ โรเบิร์ตส์ (Edmund Roberts)"),("ฟะรังกี จำคำนี้","ฟะรังกี (Farangi) จำคำนี้")]
def disp(s):
    for a,b in DISP: s=s.replace(a,b)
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
    return size
def ease(u): u=max(0,min(1,u)); return u*u*(3-2*u)
def pop(u):  # overshoot pop 0..1
    u=max(0,min(1,u)); return 1+2.2*(u-1)**3+1.2*(u-1)**2 if u<1 else 1.0
def spr(w,h,fn):
    S=2; im=Image.new("RGBA",(w*S,h*S)); d=ImageDraw.Draw(im)
    fn(d,lambda *v:[x*S for x in v],S); return im.resize((w,h),Image.LANCZOS)
def put(fr,im,cx,cy,bob=0.0,t=0):
    y=cy+bob*math.sin(t*2.2); fr.alpha_composite(im,(int(cx-im.width/2),int(y-im.height/2)))

# ---------------- characters
def _host(d,s,S,mouth=0,arm=0,blink=False):  # บ่าวอ้น 340x520, cartoon host with microphone
    d.rounded_rectangle(s(70,280,270,510),radius=60*S,fill=(240,90,70),outline=BLK,width=6*S)
    d.polygon(s(140,280,170,330,200,280),fill=WHITE,outline=BLK)
    d.text(s(128,370),"อ้น",font=font(50*S),fill=WHITE,stroke_width=3*S,stroke_fill=BLK)
    d.ellipse(s(50,40,290,280),fill=SKIN,outline=BLK,width=6*S)
    d.chord(s(46,20,294,180),180,360,fill=(40,40,55),outline=BLK,width=6*S)
    d.polygon(s(60,100,90,60,120,95,150,55,185,95,215,58,250,95,282,100,280,80,60,80),fill=(40,40,55))
    for x in (125,215):
        if blink: d.line(s(x-18,150,x+18,150),fill=BLK,width=6*S)
        else: d.ellipse(s(x-18,128,x+18,172),fill=BLK); d.ellipse(s(x-8,134,x+3,147),fill=WHITE)
    d.ellipse(s(70,180,105,205),fill=(250,140,140)); d.ellipse(s(235,180,270,205),fill=(250,140,140))
    if mouth==0: d.arc(s(130,180,210,235),20,160,fill=BLK,width=7*S)
    elif mouth==1: d.chord(s(135,190,205,250),0,180,fill=(150,40,50),outline=BLK,width=5*S)
    else: d.ellipse(s(148,195,192,250),fill=(150,40,50),outline=BLK,width=5*S)
    # arm with mic (left) and waving/pointing arm (right)
    d.line(s(85,330,40,420),fill=(240,90,70),width=34*S); d.ellipse(s(20,400,62,442),fill=SKIN,outline=BLK,width=4*S)
    d.rounded_rectangle(s(30,355,52,410),radius=6*S,fill=(60,60,70),outline=BLK,width=3*S); d.ellipse(s(22,330,60,368),fill=(120,120,130),outline=BLK,width=4*S)
    ex,ey=[(320,300),(330,240),(310,380)][arm]
    d.line(s(250,330,ex,ey),fill=(240,90,70),width=34*S); d.ellipse(s(ex-22,ey-22,ex+22,ey+22),fill=SKIN,outline=BLK,width=4*S)
def _guava(d,s,S,face=0,mouth=0):  # ฝรั่งน้อย 260x280 talking guava
    d.line(s(130,60,140,15),fill=(110,80,40),width=10*S)
    d.polygon(s(140,30,205,5,230,30,175,55),fill=LEAF,outline=BLK); d.line(s(150,35,215,20),fill=(40,110,50),width=3*S)
    d.ellipse(s(20,50,240,275),fill=GUAVA,outline=BLK,width=6*S)
    d.ellipse(s(55,80,120,130),fill=(190,235,130))
    for k in range(10):
        rr=random.Random(k); x=rr.randint(50,210); y=rr.randint(90,250); d.ellipse(s(x-3,y-3,x+3,y+3),fill=GUAVAD)
    if face==1:  # wow
        for x in (95,165): d.ellipse(s(x-20,130,x+20,178),fill=WHITE,outline=BLK,width=4*S); d.ellipse(s(x-9,145,x+9,168),fill=BLK)
        d.ellipse(s(112,195,148,235),fill=(150,40,50),outline=BLK,width=4*S)
    else:
        for x in (95,165):
            if face==2: d.arc(s(x-18,140,x+18,170),200,340,fill=BLK,width=6*S)
            else: d.ellipse(s(x-14,138,x+14,172),fill=BLK); d.ellipse(s(x-6,143,x+2,153),fill=WHITE)
        if mouth: d.chord(s(105,188,155,228),0,180,fill=(150,40,50),outline=BLK,width=4*S)
        else: d.arc(s(100,180,160,222),20,160,fill=BLK,width=6*S)
    d.ellipse(s(55,180,82,200),fill=(250,150,150)); d.ellipse(s(178,180,205,200),fill=(250,150,150))
def _person(d,s,S,col=(60,90,180),hat=None,skin=SKIN):  # 160x340
    d.rounded_rectangle(s(30,130,130,290),radius=34*S,fill=col,outline=BLK,width=5*S)
    d.rectangle(s(48,280,74,335),fill=(50,50,60)); d.rectangle(s(86,280,112,335),fill=(50,50,60))
    d.ellipse(s(30,30,130,135),fill=skin,outline=BLK,width=5*S)
    d.ellipse(s(58,72,68,84),fill=BLK); d.ellipse(s(92,72,102,84),fill=BLK); d.arc(s(62,90,98,115),20,160,fill=BLK,width=3*S)
    if hat=="wide": d.ellipse(s(5,35,155,65),fill=(70,50,40),outline=BLK,width=4*S); d.rounded_rectangle(s(45,0,115,50),radius=12*S,fill=(70,50,40),outline=BLK,width=4*S)
    elif hat=="turban": d.ellipse(s(28,10,132,70),fill=WHITE,outline=BLK,width=4*S)
    elif hat=="hood": d.chord(s(25,20,135,120),180,360,fill=(120,70,40),outline=BLK,width=4*S)
    elif hat=="top": d.rectangle(s(40,0,120,40),fill=(40,40,50),outline=BLK,width=4*S); d.rectangle(s(25,36,135,48),fill=(40,40,50))
    elif hat=="cap": d.chord(s(30,15,130,90),180,360,fill=(200,60,60),outline=BLK,width=4*S)
def _ship(d,s,S,sail=WHITE,flag=RED):  # 420x360 sailing ship
    d.polygon(s(20,250,400,250,350,330,70,330),fill=(150,95,50),outline=BLK); d.line(s(40,272,385,272),fill=(110,70,35),width=6*S)
    for k in range(5): d.ellipse(s(90+k*55,285,106+k*55,301),fill=(60,40,25))
    d.line(s(150,250,150,40),fill=(110,70,35),width=10*S); d.line(s(280,250,280,70),fill=(110,70,35),width=10*S)
    d.polygon(s(155,60,155,230,250,215,240,75),fill=sail,outline=BLK); d.polygon(s(285,90,285,235,370,225,360,100),fill=sail,outline=BLK)
    d.polygon(s(150,40,150,10,200,25),fill=flag,outline=BLK)
def _camel(d,s,S):  # 320x260
    d.ellipse(s(60,80,240,170),fill=(205,150,80),outline=BLK,width=5*S); d.ellipse(s(100,40,170,110),fill=(205,150,80),outline=BLK,width=5*S)
    d.line(s(230,110,270,40),fill=(205,150,80),width=26*S); d.ellipse(s(250,20,305,60),fill=(205,150,80),outline=BLK,width=4*S)
    for x in (85,120,190,220): d.line(s(x,160,x,250),fill=(180,125,60),width=14*S)
    d.rectangle(s(110,60,170,90),fill=RED,outline=BLK,width=3*S)
def _castle(d,s,S):  # 380x360
    d.rectangle(s(60,140,320,350),fill=(200,200,210),outline=BLK,width=5*S)
    for x in (20,280):
        d.rectangle(s(x,80,x+80,350),fill=(185,185,200),outline=BLK,width=5*S); d.polygon(s(x-10,85,x+40,10,x+90,85),fill=(70,90,180),outline=BLK)
    for k in range(5): d.rectangle(s(70+k*50,120,100+k*50,145),fill=(200,200,210),outline=BLK,width=4*S)
    d.rounded_rectangle(s(150,240,230,350),radius=38*S,fill=(110,70,40),outline=BLK,width=4*S)
def _dome(d,s,S):  # 360x360 Persian/Arab style dome building
    d.rectangle(s(50,170,310,350),fill=(240,225,190),outline=BLK,width=5*S)
    d.chord(s(90,40,270,260),180,360,fill=(60,150,190),outline=BLK,width=5*S); d.line(s(180,40,180,5),fill=BLK,width=5*S)
    for x in (20,315): d.rectangle(s(x,90,x+28,350),fill=(240,225,190),outline=BLK,width=4*S); d.chord(s(x-4,70,x+32,110),180,360,fill=(60,150,190),outline=BLK)
    d.rounded_rectangle(s(145,250,215,350),radius=34*S,fill=(110,70,40),outline=BLK,width=4*S)
def _temple(d,s,S):  # 360x360 Thai-style roof
    d.rectangle(s(60,200,300,350),fill=(250,240,220),outline=BLK,width=5*S)
    for k,(a,b) in enumerate(((30,200),(60,140),(100,85))): d.polygon(s(a,b+20,180,b-50,360-a,b+20),fill=(200,70,40) if k%2==0 else (40,110,60),outline=BLK)
    d.rectangle(s(150,260,210,350),fill=(170,110,40),outline=BLK,width=4*S)
def _potato(d,s,S): d.ellipse(s(20,50,240,200),fill=(200,160,100),outline=BLK,width=5*S); [d.ellipse(s(x,y,x+12,y+10),fill=(150,110,60)) for x,y in ((70,90),(150,120),(110,160),(190,100))]
def _asparagus(d,s,S):
    for k in range(5):
        x=60+k*35; d.line(s(x,250,x+8*(k-2),40),fill=(90,170,70),width=18*S); d.polygon(s(x+8*(k-2)-14,55,x+8*(k-2),10,x+8*(k-2)+14,55),fill=(70,140,60),outline=BLK)
    d.rectangle(s(40,170,240,195),fill=(200,60,60),outline=BLK,width=3*S)
def _culantro(d,s,S):
    for a in (-50,-25,0,25,50):
        r=math.radians(a-90); x2=130+170*math.cos(r); y2=240+170*math.sin(r)
        d.line(s(130,240,x2,y2),fill=(60,140,60),width=40*S); d.line(s(130,240,x2,y2),fill=(110,190,90),width=28*S)
def _sapodilla(d,s,S): d.ellipse(s(30,40,230,230),fill=(160,110,60),outline=BLK,width=5*S); d.line(s(130,40,135,10),fill=(90,60,30),width=8*S); d.ellipse(s(70,80,120,120),fill=(185,135,80))
def _gum(d,s,S):
    d.rounded_rectangle(s(20,70,240,190),radius=14*S,fill=PINK,outline=BLK,width=5*S); d.rectangle(s(20,110,240,150),fill=WHITE)
    d.text(s(70,108),"GUM",font=font(36*S),fill=PINK); d.ellipse(s(170,10,250,80),fill=(255,170,200),outline=BLK,width=4*S)
def _cake(d,s,S):  # khanom farang kudi chin, 300x220
    d.rounded_rectangle(s(10,150,290,200),radius=10*S,fill=(170,120,70),outline=BLK,width=4*S)
    for k,x in enumerate((40,110,180,250)):
        y=60 if k%2 else 75; d.polygon(s(x-34,150,x-26,y+20,x+26,y+20,x+34,150),fill=(225,150,60),outline=BLK); d.ellipse(s(x-30,y,x+30,y+40),fill=(240,180,80),outline=BLK,width=4*S)
        d.ellipse(s(x-8,y+8,x+4,y+20),fill=(90,40,60)); d.ellipse(s(x+6,y+14,x+16,y+24),fill=(120,200,120))
def _egg(d,s,S): d.ellipse(s(40,20,180,200),fill=(240,235,220),outline=BLK,width=5*S); d.ellipse(s(70,60,100,100),fill=WHITE)
def _flour(d,s,S): d.rounded_rectangle(s(40,40,180,210),radius=20*S,fill=(240,235,210),outline=BLK,width=5*S); d.text(s(68,100),"แป้ง",font=font(36*S),fill=(150,120,80))
def _sugar(d,s,S): d.rectangle(s(40,60,180,200),fill=WHITE,outline=BLK,width=5*S); d.text(s(60,105),"น้ำตาล",font=font(28*S),fill=(80,120,200))
def _pepper(d,s,S): d.chord(s(20,80,220,210),0,180,fill=(150,100,60),outline=BLK,width=5*S); [d.ellipse(s(x-10,y-10,x+10,y+10),fill=(50,40,35)) for x,y in ((70,140),(100,130),(130,140),(160,132),(90,155),(140,158))]
def _cloth(d,s,S): d.rounded_rectangle(s(20,60,220,170),radius=30*S,fill=(190,60,120),outline=BLK,width=5*S); [d.line(s(40+k*30,70,40+k*30,160),fill=YEL,width=5*S) for k in range(6)]
def _spice(d,s,S): d.polygon(s(50,60,190,60,215,210,25,210),fill=(220,190,130),outline=BLK); d.ellipse(s(50,40,190,90),fill=(230,120,40),outline=BLK,width=4*S); d.line(s(60,80,180,80),fill=(140,90,50),width=6*S)
def _scroll(d,s,S): d.rectangle(s(40,30,300,250),fill=(245,230,190),outline=BLK,width=5*S); [d.ellipse(s(x-20,10,x+20,270),fill=(210,180,130),outline=BLK,width=4*S) for x in (40,300)]; [d.line(s(80,70+k*35,260,70+k*35),fill=(150,120,80),width=5*S) for k in range(5)]
def _book(d,s,S): d.rectangle(s(30,20,230,280),fill=(160,60,60),outline=BLK,width=6*S); d.rectangle(s(60,60,200,120),fill=(240,220,160),outline=BLK,width=4*S); d.line(s(45,20,45,280),fill=BLK,width=4*S)
def _plane(d,s,S): d.polygon(s(20,110,380,90,400,110,380,130),fill=WHITE,outline=BLK); d.polygon(s(170,100,240,20,270,25,230,105),fill=(200,210,230),outline=BLK); d.polygon(s(170,120,240,190,270,185,230,115),fill=(200,210,230),outline=BLK)
def _wifi(d,s,S):
    for k,r in enumerate((150,105,60)): d.arc(s(200-r,200-r,200+r,200+r),225,315,fill=BLUE,width=22*S)
    d.ellipse(s(185,185,215,215),fill=BLUE)
def _map_pin(d,s,S): d.ellipse(s(10,0,90,80),fill=RED,outline=BLK,width=5*S); d.polygon(s(20,60,50,120,80,60),fill=RED,outline=BLK); d.ellipse(s(35,25,65,55),fill=WHITE)

SP={}
for k,f,sz in [("guava",lambda d,s,S:_guava(d,s,S,0,0),(260,280)),("guava_t",lambda d,s,S:_guava(d,s,S,0,1),(260,280)),("guava_wow",lambda d,s,S:_guava(d,s,S,1),(260,280)),
    ("guava_happy",lambda d,s,S:_guava(d,s,S,2,1),(260,280)),
    ("frank",lambda d,s,S:_person(d,s,S,(70,90,170),"hood"),(160,340)),("frank2",lambda d,s,S:_person(d,s,S,(150,60,60),"hood"),(160,340)),
    ("arab",lambda d,s,S:_person(d,s,S,(240,240,230),"turban",(205,160,120)),(160,340)),("persian",lambda d,s,S:_person(d,s,S,(60,140,150),"turban",(200,155,115)),(160,340)),
    ("eu",lambda d,s,S:_person(d,s,S,(40,50,70),"wide"),(160,340)),("eu2",lambda d,s,S:_person(d,s,S,(120,40,60),"top"),(160,340)),
    ("thai",lambda d,s,S:_person(d,s,S,(230,150,40),None,(215,170,125)),(160,340)),("thai2",lambda d,s,S:_person(d,s,S,(60,150,90),None,(215,170,125)),(160,340)),
    ("kid",lambda d,s,S:_person(d,s,S,(250,180,50),"cap"),(160,340)),
    ("ship",lambda d,s,S:_ship(d,s,S),(420,360)),("ship2",lambda d,s,S:_ship(d,s,S,(250,240,200),BLUE),(420,360)),("ship3",lambda d,s,S:_ship(d,s,S,(230,240,255),ORANGE),(420,360)),
    ("camel",_camel,(320,260)),("castle",_castle,(380,360)),("dome",_dome,(360,360)),("temple",_temple,(360,360)),
    ("potato",_potato,(260,250)),("asparagus",_asparagus,(260,260)),("culantro",_culantro,(260,260)),("sapodilla",_sapodilla,(260,250)),("gum",_gum,(260,220)),
    ("cake",_cake,(300,220)),("egg",_egg,(220,220)),("flour",_flour,(220,230)),("sugar",_sugar,(220,230)),
    ("pepper",_pepper,(240,230)),("cloth",_cloth,(240,230)),("spice",_spice,(240,230)),("scroll",_scroll,(340,280)),("book",_book,(260,300)),
    ("plane",_plane,(420,220)),("wifi",_wifi,(400,240)),("pin",_map_pin,(100,130))]:
    SP[k]=spr(*sz,f)
HOST={}
for m in range(3):
    for a in range(3):
        for bl in (False,True): HOST[(m,a,bl)]=spr(340,520,lambda d,s,S,m=m,a=a,bl=bl:_host(d,s,S,m,a,bl))
_sc={}
def scl(n,f=1.0):
    key=(n,round(f,3))
    if key not in _sc:
        im=SP[n]; _sc[key]=im.resize((max(1,int(im.width*f)),max(1,int(im.height*f))),Image.LANCZOS)
    return _sc[key]
def popin(fr,im,cx,cy,lt,start=0.0,bob=4,gt=0):
    u=(lt-start)/0.35
    if u<=0: return
    k=pop(u)
    if abs(k-1)>0.01:
        im=im.resize((max(1,int(im.width*k)),max(1,int(im.height*k))),Image.BILINEAR)
    put(fr,im,cx,cy,bob,gt)

# ---------------- background studio
def make_bg():
    im=Image.new("RGBA",(W,H)); d=ImageDraw.Draw(im)
    for y in range(H):
        u=y/H; d.line((0,y,W,y),fill=tuple(int(SKY1[k]*(1-u)+SKY2[k]*u) for k in range(3)))
    for y in range(20,780,34):
        for x in range(((y//34)%2)*17,W,34):
            r=2+3*(1-y/780); d.ellipse((x-r,y-r,x+r,y+r),fill=(255,255,255,60))
    for cx,cy,sz in ((300,190,1.0),(1500,120,0.8),(1050,260,0.6)):
        for dx,dy,r in ((0,0,60),(60,-20,70),(130,0,55),(65,25,60)): d.ellipse((cx+dx*sz-r*sz,cy+dy*sz-r*sz,cx+dx*sz+r*sz,cy+dy*sz+r*sz),fill=(255,255,255,200))
    d.rectangle((0,800,W,H),fill=STAGE); d.rectangle((0,800,W,818),fill=STAGED)
    for x in range(-200,W,160): d.polygon((x,818,x+80,818,x+20,H,x-60,H),fill=(255,214,100))
    return im
BG=make_bg()

def header(d,i):
    lab="บทนำ" if i==0 else ("ทวนกันอีกที" if i==NCH-1 else f"บทที่ {i}")
    f=font(46); w=tw(d,lab,f)
    d.polygon((30,22,60+w+40,14,70+w+40,84,40,92),fill=BLK); d.polygon((24,16,54+w+40,8,64+w+40,78,34,86),fill=YEL,outline=BLK)
    d.text((54,20),lab,font=f,fill=BLK)
    f2=font(40); tt=TOPIC; w2=tw(d,tt,f2); x0=130+w+30
    d.rounded_rectangle((x0,22,x0+w2+40,82),radius=30,fill=WHITE,outline=BLK,width=4); d.text((x0+20,28),tt,font=f2,fill=RED)
    tg="บ่าวอ้น อินดี้"; f=font(42); w=tw(d,tg,f)
    d.rounded_rectangle((W-w-96,16,W-30,86),radius=35,fill=RED,outline=BLK,width=5); d.text((W-w-63,24),tg,font=f,fill=WHITE,stroke_width=2,stroke_fill=BLK)
def subtitle(d,s):
    if not s: return
    size=48; f=font(size)
    if tw(d,s,f)<=1720:
        w=tw(d,s,f)
        d.rounded_rectangle(((W-w)/2-34,940,(W+w)/2+34,940+size+40),radius=18,fill=(20,20,35,230),outline=WHITE,width=3)
        d.text(((W-w)/2,950),s,font=f,fill=WHITE,stroke_width=3,stroke_fill=BLK); return
    sp=[k for k,c in enumerate(s) if c==" "]; mid=len(s)/2
    k=min(sp,key=lambda k:abs(k-mid)) if sp else len(s)//2
    L=[s[:k].strip(),s[k:].strip()]; size=44; f=font(size)
    while max(tw(d,x,f) for x in L)>1720 and size>30: size-=2; f=font(size)
    w=max(tw(d,x,f) for x in L)
    d.rounded_rectangle(((W-w)/2-30,922,(W+w)/2+30,922+2*size+56),radius=18,fill=(20,20,35,230),outline=WHITE,width=3)
    for j,x in enumerate(L):
        ww=tw(d,x,f); d.text(((W-ww)/2,930+j*(size+14)),x,font=f,fill=WHITE,stroke_width=3,stroke_fill=BLK)

# ---------------- comic helpers
PX0,PY0,PW,PH=600,130,1260,700   # content panel
def wrap(d,txt,f,maxw):
    words=txt.split(" "); lines=[""]
    for w_ in words:
        t=(lines[-1]+" "+w_).strip()
        if tw(d,t,f)<=maxw: lines[-1]=t
        else: lines.append(w_)
    return lines
def bubble(d,cx,cy,txt,tail,size=56,maxw=760,col=WHITE,tc=INK,p=1.0):
    if p<=0.02: return
    f=font(int(size*min(1,0.6+0.4*p)))
    L=wrap(d,txt,f,maxw); lh=f.size+18
    w=max(tw(d,x,f) for x in L)+80; h=lh*len(L)+50
    x0,y0=cx-w/2,cy-h/2
    if y0<tail[1]<y0+h: q=[(cx,cy-30),(cx,cy+30)]
    else: bx=max(x0+60,min(x0+w-60,tail[0])); q=[(bx-34,cy),(bx+34,cy)]
    d.polygon(q+[tail],fill=col,outline=BLK)
    for pt in q: d.line((pt,tail),fill=BLK,width=5)
    d.rounded_rectangle((x0,y0,x0+w,y0+h),radius=40,fill=col,outline=BLK,width=5)
    for j,x in enumerate(L):
        ww=tw(d,x,f); d.text((cx-ww/2,y0+25+j*lh),x,font=f,fill=tc)
def burst(d,cx,cy,r1,r2,n,col,rot=0.0,outline=BLK):
    pts=[]
    for k in range(2*n):
        a=rot+math.pi*k/n; r=r1 if k%2==0 else r2; pts.append((cx+r*math.cos(a),cy+r*math.sin(a)))
    d.polygon(pts,fill=col,outline=outline); d.line(pts+[pts[0]],fill=outline,width=5)
def panel(fr,draw_fn,lt,gt,cap=None,bg=(255,250,235)):
    pn=Image.new("RGBA",(PW,PH),bg+(255,)); pd=ImageDraw.Draw(pn,"RGBA")
    draw_fn(pn,pd)
    d=ImageDraw.Draw(fr,"RGBA")
    d.rectangle((PX0+14,PY0+16,PX0+PW+14,PY0+PH+16),fill=(0,0,0,110))
    fr.alpha_composite(pn,(PX0,PY0)); d.rectangle((PX0,PY0,PX0+PW,PY0+PH),outline=BLK,width=8)
    if cap:
        f=font(42); w=tw(d,cap,f)
        d.rectangle((PX0+20,PY0+18,PX0+60+w,PY0+82),fill=YEL,outline=BLK,width=4); d.text((PX0+40,PY0+24),cap,font=f,fill=BLK)

def host(fr,gt,talking,arm=0,x=300,y=600,scale=1.0):
    m=0
    if talking: m=[1,2,1,0][int(gt*9)%4]
    bl=(gt%3.7)<0.12
    im=HOST[(m,arm,bl)]
    if scale!=1.0: im=im.resize((int(im.width*scale),int(im.height*scale)),Image.BILINEAR)
    put(fr,im,x,y+4*math.sin(gt*2.0))
def guava(fr,gt,face="guava",x=520,y=730,scale=0.7,talk=False):
    nm=face
    if talk and face=="guava": nm="guava_t" if int(gt*8)%2 else "guava"
    put(fr,scl(nm,scale),x,y,8,gt*1.6)

# ---------------- panel scenes
def world_map(pd,lt,stops,prog_from,anim=True,mover="ship"):
    # stylized blobs (not to scale): europe, arabia, persia, india, sri lanka, malay, siam, china, americas(optional)
    pd.rectangle((0,0,PW,PH),fill=SEA)
    for y in range(40,PH,60):
        for x in range(((y//60)%2)*40,PW,80): pd.arc((x,y,x+40,y+20),200,340,fill=(110,175,230),width=4)
    blobs={"eu":[(140,120),(330,90),(380,180),(300,250),(200,260),(120,200)],"ar":[(330,300),(480,280),(500,400),(420,480),(340,400)],
           "pe":[(470,200),(620,190),(640,290),(520,300)],"in":[(640,260),(800,250),(760,420),(700,500),(660,400)],
           "cn":[(860,110),(1150,100),(1200,260),(1000,320),(880,260)],"se":[(860,330),(960,320),(950,430),(900,560),(870,450)]}
    for k,pts in blobs.items(): pd.polygon(pts,fill=LAND,outline=LANDD); pd.line(pts+[pts[0]],fill=LANDD,width=6)
    pd.ellipse((735,470,775,520),fill=LAND,outline=LANDD,width=5)
    P={"eu":(250,175),"ar":(420,370),"pe":(560,245),"in":(720,330),"lk":(755,495),"cn":(1050,200),"ma":(915,520),"ay":(905,385)}
    N={"eu":"ยุโรป","ar":"อาหรับ","pe":"เปอร์เซีย","in":"อินเดีย","lk":"ศรีลังกา","cn":"จีน","ma":"มะละกา","ay":"อยุธยา"}
    for k in stops:
        x,y=P[k]; pd.ellipse((x-14,y-14,x+14,y+14),fill=RED,outline=BLK,width=4)
        f=font(40); w=tw(pd,N[k],f); pd.rounded_rectangle((x-w/2-14,y+20,x+w/2+14,y+72),radius=14,fill=WHITE,outline=BLK,width=3); pd.text((x-w/2,y+24),N[k],font=f,fill=BLK)
    if len(stops)>1:
        path=[P[k] for k in stops]; segs=list(zip(path[:-1],path[1:]))
        L=[math.dist(a,b) for a,b in segs]; T=sum(L)
        p=ease((lt-0.3)/3.2) if anim else 1.0
        done=sum(L[:prog_from]) ; target=done+(T-done)*p
        acc=0; head=path[0]
        for (a,b),l in zip(segs,L):
            if acc>=target: break
            u=min(1,(target-acc)/l); e=(a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u)
            n=int(l*u/24)
            for q in range(n):
                v=q/ max(1,l*u/24); pd.ellipse((a[0]+(e[0]-a[0])*v-5,a[1]+(e[1]-a[1])*v-5,a[0]+(e[0]-a[0])*v+5,a[1]+(e[1]-a[1])*v+5),fill=YEL,outline=BLK)
            head=e; acc+=l
        return head
    return P[stops[0]]

def visual(fr,d,sc,lt,gt,talking):
    kind=sc[0]; hx=300
    if kind=="talk":   # host big + bubble
        host(fr,gt,talking,1,360,560,1.15); guava(fr,gt,"guava",620,760,0.6)
        bubble(ImageDraw.Draw(fr,"RGBA"),1180,380,sc[1],(560,400),64,820,p=ease(lt/0.3)); return
    if kind=="gtalk":  # guava speaks with bubble, host reacts
        host(fr,gt,talking,0,260,600,0.95)
        put(fr,scl(sc[2] if len(sc)>2 else "guava_t",1.25),1250,640,10,gt*1.8)
        bubble(ImageDraw.Draw(fr,"RGBA"),1150,290,sc[1],(1210,470),60,860,col=(235,255,215),p=ease(lt/0.3)); return
    if kind=="title_list":
        host(fr,gt,talking,1,hx,600); guava(fr,gt)
        def fn(pn,pd):
            items=sc[1]
            for k,s in enumerate(items):
                u=ease((lt-0.35*k)/0.3)
                if u<=0: continue
                y=60+k*104; x=40+(1-u)*300
                pd.rounded_rectangle((x,y,x+1180,y+88),radius=20,fill=[YEL,PINK,(160,220,255),(190,240,160),(255,190,120),(220,190,255)][k%6],outline=BLK,width=4)
                pd.text((x+30,y+14),s,font=font(52),fill=BLK)
        panel(fr,fn,lt,gt); return
    host(fr,gt,talking,2 if kind in ("map","word") else 0,hx,600); guava(fr,gt,sc[-1] if isinstance(sc[-1],str) and sc[-1].startswith("guava") else "guava")
    cap=None
    def fn(pn,pd):
        nonlocal cap
        if kind=="map":
            head=world_map(pd,lt,sc[1],sc[2],True)
            if len(sc[1])>1:
                im=scl(sc[3] if len(sc)>3 and sc[3] in SP else "ship",0.3); pn.alpha_composite(im,(int(head[0]-im.width/2),int(head[1]-im.height/2-20+5*math.sin(gt*3))))
        elif kind=="mapam":   # americas -> asia guava trip
            pd.rectangle((0,0,PW,PH),fill=SEA)
            for y in range(40,PH,60):
                for x in range(((y//60)%2)*40,PW,80): pd.arc((x,y,x+40,y+20),200,340,fill=(110,175,230),width=4)
            am=[(60,100),(260,90),(300,260),(220,330),(300,420),(260,640),(170,640),(150,420),(80,300)]
            pd.polygon(am,fill=LAND,outline=LANDD); pd.line(am+[am[0]],fill=LANDD,width=6)
            eu=[(520,100),(660,90),(680,200),(560,230)]; pd.polygon(eu,fill=LAND,outline=LANDD)
            af=[(540,260),(700,250),(720,420),(640,600),(580,430)]; pd.polygon(af,fill=LAND,outline=LANDD)
            asia=[(760,90),(1220,80),(1230,330),(1040,420),(900,380),(780,250)]; pd.polygon(asia,fill=LAND,outline=LANDD)
            for (x,y,n) in ((230,330,"อเมริกา"),(600,150,"โปรตุเกส"),(1000,330,"สยาม")):
                f=font(42); w=tw(pd,n,f); pd.rounded_rectangle((x-w/2-14,y-26,x+w/2+14,y+30),radius=14,fill=WHITE,outline=BLK,width=3); pd.text((x-w/2,y-22),n,font=f,fill=BLK)
            path=[(260,300),(420,250),(560,170),(600,480),(760,640),(900,520),(1000,400)]
            p=ease((lt-0.2)/3.5); segs=list(zip(path[:-1],path[1:])); L=[math.dist(a,b) for a,b in segs]; T=sum(L); tgt=T*p; acc=0; head=path[0]
            for (a,b),l in zip(segs,L):
                if acc>=tgt: break
                u=min(1,(tgt-acc)/l); e=(a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u); pd.line((a,e),fill=YEL,width=10); head=e; acc+=l
            im=scl("guava",0.35); pn.alpha_composite(im,(int(head[0]-im.width/2),int(head[1]-im.height/2-10+5*math.sin(gt*3))))
        elif kind=="word":   # word chain: [(word, lang)], scale
            ws=sc[1]; n=len(ws); cw=PW/n
            for k,(w_,lang) in enumerate(ws):
                u=(lt-0.45*k)/0.35
                if u<=0: continue
                cx=cw*(k+0.5); cy=PH/2+20
                if k==n-1 and lt>0.45*k+0.3: burst(pd,cx,cy,min(260,cw*0.62),min(200,cw*0.48),14,YEL,gt*0.4)
                kk=pop(u); f=font(int(70*kk)); ww=tw(pd,w_,f)
                while ww>cw-40 and f.size>30: f=font(f.size-4); ww=tw(pd,w_,f)
                pd.text((cx-ww/2,cy-50),w_,font=f,fill=RED if k==n-1 else BLK,stroke_width=4,stroke_fill=WHITE)
                f2=font(36); w2=tw(pd,lang,f2); pd.rounded_rectangle((cx-w2/2-14,cy+50,cx+w2/2+14,cy+100),radius=12,fill=BLUE,outline=BLK,width=3); pd.text((cx-w2/2,cy+54),lang,font=f2,fill=WHITE)
                if k>0: ax=cw*k; pd.polygon((ax-22,cy-18,ax+12,cy,ax-22,cy+18),fill=BLK)
        elif kind=="year":
            burst(pd,PW/2,PH/2-20,330,250,16,YEL,gt*0.3)
            k=pop(lt/0.4); f=font(int(190*k)); w=tw(pd,sc[1],f); pd.text((PW/2-w/2,PH/2-140),sc[1],font=f,fill=RED,stroke_width=8,stroke_fill=BLK)
            if lt>0.4:
                f=font(56); w=tw(pd,sc[2],f); pd.rounded_rectangle((PW/2-w/2-24,PH-130,PW/2+w/2+24,PH-50),radius=20,fill=WHITE,outline=BLK,width=4); pd.text((PW/2-w/2,PH-122),sc[2],font=f,fill=BLK)
            if len(sc)>3 and sc[3] in SP: popin(pn,scl(sc[3],0.6),150,200,lt,0.5,6,gt); popin(pn,scl(sc[3],0.6),PW-150,200,lt,0.7,6,gt+1)
        elif kind=="big":
            burst(pd,PW/2,PH/2-60,360,280,20,sc[3] if len(sc)>3 and isinstance(sc[3],tuple) else PINK,gt*0.25)
            k=pop(lt/0.4); s=text_c(pd,PW/2,PH/2-170,sc[1],int(170*k),fill=YEL,stroke=9,sc=BLK,maxw=1100)
            if lt>0.4 and sc[2]:
                f=font(56); w=tw(pd,sc[2],f); pd.rounded_rectangle((PW/2-w/2-24,PH-150,PW/2+w/2+24,PH-70),radius=20,fill=WHITE,outline=BLK,width=4); pd.text((PW/2-w/2,PH-142),sc[2],font=f,fill=BLK)
        elif kind=="items":
            its=sc[1]; n=len(its); cw=PW/n
            for k,(nm,lab) in enumerate(its):
                cx=cw*(k+0.5); popin(pn,scl(nm,min(1.7,(cw-40)/SP[nm].width,380/SP[nm].height)),cx,PH/2-40,lt,0.4*k,6,gt+k)
                if lt>0.4*k+0.3:
                    f=font(48); w=tw(pd,lab,f)
                    while w>cw-20 and f.size>28: f=font(f.size-4); w=tw(pd,lab,f)
                    pd.rounded_rectangle((cx-w/2-16,PH-170,cx+w/2+16,PH-100),radius=16,fill=YEL,outline=BLK,width=4); pd.text((cx-w/2,PH-164),lab,font=f,fill=BLK)
        elif kind=="crowd":   # people + label sign
            ppl=sc[1]
            for k,nm in enumerate(ppl):
                x=PW/2+(k-(len(ppl)-1)/2)*190; popin(pn,scl(nm,1.0),x,PH-230,lt,0.15*k,5,gt+k*0.7)
            if sc[2]:
                u=ease((lt-0.5)/0.3); f=font(64); w=tw(pd,sc[2],f); y=60+(1-u)*-200
                pd.rectangle((PW/2-w/2-40,y,PW/2+w/2+40,y+100),fill=WHITE,outline=BLK,width=5); pd.text((PW/2-w/2,y+14),sc[2],font=f,fill=RED)
            if len(sc)>3 and sc[3] in SP: popin(pn,scl(sc[3],0.55),120,PH-200,lt,0.3,0,gt)
        elif kind=="whisper":
            ppl=["arab","persian","thai","kid"]; wd=sc[1]
            for k,nm in enumerate(ppl):
                x=170+k*310; put(pn,scl(nm,0.9),x,PH-190,4,gt+k)
                if lt>0.6*k:
                    f=font(46); w=tw(pd,wd[k],f); bx=x+40; by=150+(k%2)*60
                    pd.rounded_rectangle((bx-w/2-22,by-30,bx+w/2+22,by+40),radius=26,fill=WHITE,outline=BLK,width=4); pd.polygon((bx-10,by+38,bx+10,by+38,x+10,by+110),fill=WHITE,outline=BLK)
                    pd.text((bx-w/2,by-24),wd[k],font=f,fill=BLK)
        elif kind=="sea":   # ships sailing to a port
            pd.rectangle((0,0,PW,PH),fill=(170,225,250)); pd.rectangle((0,420,PW,PH),fill=SEA)
            put(pn,scl("temple",0.9),PW-190,262,0,0); put(pn,scl("temple",0.6),PW-370,312,0,0)
            pd.rectangle((PW-460,400,PW,440),fill=(150,95,50),outline=BLK,width=3)
            ships=sc[1]
            for k,nm in enumerate(ships):
                x=((gt*40+k*330)%(PW+300))-300; x=min(x,PW-700-k*300)
                put(pn,scl(nm,0.75),x+150,420-60+k*70,5,gt*1.5+k)
            for y in range(450,PH,50):
                for x in range(int(-((gt*30)%80)),PW,80): pd.arc((x,y,x+40,y+18),200,340,fill=WHITE,width=4)
        elif kind=="caravan":
            pd.rectangle((0,0,PW,PH),fill=(255,220,150)); pd.ellipse((900,60,1040,200),fill=(255,250,180))
            for k in range(3): pd.chord((-200+k*500,380,500+k*500,900),180,360,fill=SAND,outline=(210,170,100))
            pd.rectangle((0,560,PW,PH),fill=SAND)
            for k in range(3): x=((gt*60+k*300)%(PW+400))-200; put(pn,scl("camel",0.9),x,470,3,gt*4+k)
            put(pn,scl("dome",0.7),180,380,0,0)
        elif kind=="scene":  # free composition: list of (sprite, x, y, scale, delay)
            if len(sc)>2 and sc[2]: pd.rectangle((0,0,PW,PH),fill=sc[2])
            for (nm,x,y,s_,dl) in sc[1]: popin(pn,scl(nm,s_),x,y,lt,dl,5,gt+x*0.01)
            if len(sc)>3 and sc[3]:
                f=font(60); w=tw(pd,sc[3],f); pd.rounded_rectangle((PW/2-w/2-26,PH-120,PW/2+w/2+26,PH-40),radius=20,fill=WHITE,outline=BLK,width=4); pd.text((PW/2-w/2,PH-112),sc[3],font=f,fill=BLK)
        elif kind=="nope":   # crossed-out items
            its=sc[1]; n=len(its); cw=PW/n
            for k,nm in enumerate(its):
                lab=None
                if isinstance(nm,tuple): nm,lab=nm
                cx=cw*(k+0.5); popin(pn,scl(nm,0.9),cx,PH/2,lt,0.3*k,4,gt)
                if lab: text_c(pd,cx,PH-150,lab,60,fill=BLK,stroke=4,sc=WHITE)
                if lt>0.3*k+0.5:
                    p=ease((lt-0.3*k-0.5)/0.3); pd.line((cx-150,PH/2-130,cx-150+300*p,PH/2-130+260*p),fill=RED,width=24)
                    if p>0.99: pd.line((cx+150,PH/2-130,cx-150,PH/2+130),fill=RED,width=24)
        elif kind=="scroll":
            pd.rectangle((0,0,PW,PH),fill=(250,240,215))
            pd.rectangle((120,60,PW-120,PH-60),fill=(245,228,185),outline=BLK,width=5)
            for x in (120,PW-120): pd.rounded_rectangle((x-30,40,x+30,PH-40),radius=30,fill=(205,170,115),outline=BLK,width=5)
            y=110
            for j,s in enumerate(sc[1]):
                if lt<0.35*j: break
                sz=72 if j==0 else 54; text_c(pd,PW/2,y,s,sz,fill=(120,50,30) if j==0 else INK,maxw=PW-340,o=(j>0)); y+=sz+40
        elif kind=="vs":   # A -> B naming
            a,b=sc[1],sc[2]
            for k,(t_,x,col) in enumerate(((a,PW*0.27,BLUE),(b,PW*0.73,RED))):
                u=(lt-0.5*k)/0.35
                if u<=0: continue
                kk=pop(u); r=int(230*kk); pd.ellipse((x-r,PH/2-r,x+r,PH/2+r),fill=col,outline=BLK,width=6)
                text_c(pd,x,PH/2-50,t_,int(76*kk),fill=WHITE,stroke=5,sc=BLK,maxw=420)
            if lt>0.45: pd.polygon((PW/2-60,PH/2-40,PW/2+40,PH/2-40,PW/2+40,PH/2-80,PW/2+110,PH/2,PW/2+40,PH/2+80,PW/2+40,PH/2+40,PW/2-60,PH/2+40),fill=YEL,outline=BLK)
            if len(sc)>3: text_c(pd,PW/2,PH-110,sc[3],52,fill=BLK,maxw=1100)
        elif kind=="check":
            items=sc[1]
            for k,s in enumerate(items):
                if lt<0.4*k: break
                y=70+k*150; pd.rounded_rectangle((60,y,PW-60,y+120),radius=24,fill=WHITE,outline=BLK,width=5)
                pd.ellipse((90,y+20,170,y+100),fill=(90,190,90),outline=BLK,width=4); pd.line((108,y+60,125,y+80,155,y+38),fill=WHITE,width=10)
                pd.text((200,y+28),s,font=font(56),fill=BLK)
        elif kind=="subscribe":
            burst(pd,PW/2,PH/2-40,380,300,18,(255,120,120),gt*0.3)
            k=1+0.05*math.sin(gt*6); w=int(620*k); h=int(150*k)
            pd.rounded_rectangle((PW/2-w/2,PH/2-h/2-40,PW/2+w/2,PH/2+h/2-40),radius=30,fill=RED,outline=BLK,width=6)
            text_c(pd,PW/2,PH/2-90,"กดติดตาม",int(84*k),fill=WHITE,stroke=4,sc=BLK)
            text_c(pd,PW/2,PH/2+90,"บ่าวอ้น อินดี้",74,fill=YEL,stroke=6,sc=BLK)
            put(pn,scl("guava_happy",0.8),PW-180,PH-180,8,gt*2)
        else: raise ValueError(kind)
        last=sc[-1]
        cap=last if (isinstance(last,str) and kind not in ("big","year","scroll","vs","scene") and last not in SP and not last.startswith("guava")
                     and (len(sc)>2 or kind in ("caravan","mapam")) and not (kind=="crowd" and last==sc[2])) else None
    panel(fr,fn,lt,gt,None)
    if cap:
        d=ImageDraw.Draw(fr,"RGBA"); f=font(42); w=tw(d,cap,f)
        d.rectangle((PX0+20,PY0+18,PX0+60+w,PY0+82),fill=YEL,outline=BLK,width=4); d.text((PX0+40,PY0+24),cap,font=f,fill=BLK)

# ---------------- scene plan per line
C="cap:"
PLAN=[
[("big","ฝรั่ง?","ทำไมเรียกชาวตะวันตกว่า ฝรั่ง",PINK),
 ("items",[("guava","ผลไม้ ฝรั่ง"),("eu","คน ฝรั่ง")],"ชื่อเดียวกัน?"),
 ("vs","ผลไม้","คน","ใครตั้งชื่อตามใคร?"),
 ("talk","คำเล็กๆ แต่เดินทางไกลมาก!"),
 ("map",["eu","ar","pe","in"],0,"ship","เส้นทางของคำ"),
 ("map",["eu","ar","pe","in","ay"],3,"ship","ถึงอยุธยา"),
 ("talk","สวัสดีครับ บ่าวอ้นเองครับ!"),
 ("gtalk","หวัดดี! ฉันชื่อ ฝรั่งน้อย","guava_t"),
 ("gtalk","ชื่อของฉันมาจากไหนเหรอ?","guava_wow"),
 ("talk","ไปตามหาคำตอบกัน 6 บท!"),
 ("title_list",["1  คนที่ชื่อแฟรงก์","2  เส้นทางการค้าของคำ","3  ฝรั่งมาถึงอยุธยา"]),
 ("title_list",["4  ผลไม้ที่ชื่อตามคน","5  ฝรั่งมังค่า","6  ทวนกันอีกที"]),
 ("talk","ไปกันเลย!")],
[("scene",[("castle",630,330,1.1,0.0)],(200,230,255),"ยุโรปตะวันตก ~1,500 ปีก่อน"),
 ("crowd",["frank","frank2","frank"],"ชาวแฟรงก์","Franks"),
 ("crowd",["frank2","frank","frank2","frank"],None,"castle","ชนเผ่าเจอร์แมนิก"),
 ("word",[("Franks","ชาวแฟรงก์"),("Francia","ดินแดนแฟรงก์")],"ดินแดนของชาวแฟรงก์"),
 ("word",[("Francia","ละติน"),("France","ฝรั่งเศส")],"กลายเป็นชื่อประเทศ"),
 ("gtalk","อ้าว! ชื่อฉันเกี่ยวกับฝรั่งเศสด้วยเหรอ?","guava_wow"),
 ("talk","ใจเย็นๆ ยังไม่จบนะ!"),
 ("big","แฟรงก์","คำนี้ใช้กว้างขึ้นเรื่อยๆ",(120,200,255)),
 ("crowd",["arab","persian"],"มองจากตะวันออก","dome"),
 ("crowd",["frank","eu","eu2","frank2"],"= พวกแฟรงก์ ทั้งหมด!"),
 ("scene",[("book",420,330,1.2,0.0),("arab",830,360,1.2,0.3)],(255,240,210),"อัลญาฮิซ • ~1,200 ปีก่อน"),
 ("word",[("Afranj","อาหรับ"),("Franj","อาหรับ")],"คำในงานเขียน"),
 ("scroll",["ปลายคริสต์ศตวรรษที่ 10","หนังสือภูมิศาสตร์ภาษาเปอร์เซีย","เขียนว่า  \"ฟะรัง\" (Farang)"]),
 ("vs","ฟะรัง","ฝรั่ง","ใกล้กันมากแล้ว!"),
 ("word",[("Farang","ดินแดน"),("Farangi","คนจากดินแดนนั้น")],"ภาษาเปอร์เซีย"),
 ("talk","จำคำนี้ไว้ มันกำลังออกเดินทาง!")],
[("map",["eu","ar","pe","in","cn","ay"],0,"ship","แผนที่โลกเมื่อหลายร้อยปีก่อน"),
 ("nope",["plane","wifi"],"ยังไม่มี!"),
 ("caravan","เรือสินค้า & คาราวานอูฐ"),
 ("crowd",["arab","persian","arab"],"นักเดินทางตัวยง","ship2"),
 ("items",[("pepper","พริกไทย"),("cloth","ผ้า"),("spice","เครื่องเทศ")],"ข้ามมหาสมุทรอินเดีย"),
 ("scene",[("ship",380,330,1.0,0.0),("scroll",900,300,0.9,0.5)],(170,225,250),"ของแถมบนเรือ = คำศัพท์"),
 ("word",[("Farangi","เปอร์เซีย"),("Firangi","ฮินดี")],"ถึงอินเดีย"),
 ("word",[("Firangi","ฮินดี"),("Parangi","สิงหล")],"ถึงศรีลังกา"),
 ("word",[("Parangi","สิงหล"),("Folangji","จีน: เรียกโปรตุเกส")],"ถึงจีน"),
 ("whisper",["ฟะรังกี","ฟิรังกี","ปะรังกิ","ฝรั่ง?"],"เกมกระซิบต่อกัน"),
 ("big","คนจากตะวันตก","ความหมายยังอยู่ครบ",(120,220,160)),
 ("talk","แล้วมาถึงเมืองไทยยังไง?"),
 ("map",["pe","in","ay"],0,"ship2","พ่อค้าเปอร์เซีย สู่ อยุธยา"),
 ("vs","ฟะรัง","ฝรั่ง","ออกเสียงแบบลิ้นไทย"),
 ("gtalk","อ๋อ! ชื่อฉันเดินทางไกลกว่าตัวฉันอีก!","guava_happy"),
 ("talk","ช้าก่อน! มีอีกความเห็นหนึ่ง"),
 ("scroll",["อีกความเห็น","ไทยอาจมีคำ \"ฝรัง\" \"ฝารัง\"","ใช้เรียกคนต่างชาติอยู่ก่อนแล้ว"]),
 ("crowd",["eu","eu2"],"ความหมายแคบลงภายหลัง")],
[("year","1511","ปีสำคัญ!","ship"),
 ("map",["in","ma"],0,"ship3","ชาวโปรตุเกสถึงมะละกา"),
 ("map",["ma","ay"],0,"ship3","ทูต Duarte Fernandes"),
 ("crowd",["eu","thai","thai2"],"ชาวยุโรปกลุ่มแรกๆ ถึงสยาม"),
 ("year","1516","ทูตโปรตุเกสคณะที่ 3","ship3"),
 ("crowd",["eu","eu","eu2","eu"],"~300 คน ตั้งรกรากในอยุธยา","temple"),
 ("items",[("spice","พ่อค้า"),("book","ผู้เชี่ยวชาญ")],"อยู่ในอยุธยา"),
 ("sea",["ship","ship2","ship3"],False,"ชาติอื่นทยอยตามมา"),
 ("year","1608","ฮอลันดา ตั้งสถานีการค้า","ship2"),
 ("year","1612","อังกฤษ ตั้งสถานีการค้า","ship"),
 ("year","1680","เรือบริษัทการค้าฝรั่งเศส","ship3"),
 ("sea",["ship2","ship"],True,"ท่าเรืออยุธยา"),
 ("crowd",["eu","eu2","frank","eu"],"= ฝรั่ง ทั้งหมด!"),
 ("vs","แฟรงก์","ฝรั่ง","เหมือนกันเป๊ะ!"),
 ("talk","ร่องรอยยังอยู่จนวันนี้!"),
 ("scene",[("temple",350,310,0.9,0.0),("eu",760,350,1.1,0.3),("thai",920,350,1.1,0.5)],(255,235,200),"ฝั่งธนบุรี ริมเจ้าพระยา"),
 ("scene",[("cake",620,330,1.9,0.0)],(255,240,220),"ขนมฝรั่งกุฎีจีน"),
 ("items",[("egg","ไข่เป็ด"),("flour","แป้งสาลี"),("sugar","น้ำตาล"),("cake","ลูกเกด+ฟักเชื่อม")],"ส่วนผสม"),
 ("nope",[("flour","ผงฟู"),("spice","ยีสต์")],"ไม่ใส่ผงฟู ไม่ใส่ยีสต์")],
[("gtalk","ถึงคิวฉันแล้ว!","guava_happy"),
 ("scene",[("guava",620,320,1.8,0.0)],(230,250,215),"Psidium guajava"),
 ("mapam","บ้านเกิด: อเมริกากลาง & ใต้"),
 ("mapam","โปรตุเกสพาข้ามมหาสมุทร"),
 ("year","1500–1600s","คริสต์ศตวรรษที่ 16–17","guava"),
 ("crowd",["thai","eu","thai2"],"\"ผลไม้ของฝรั่ง\"","guava"),
 ("vs","ผลไม้ของฝรั่ง","ฝรั่ง","ย่อให้สั้น"),
 ("big","คนมาก่อน!","ผลไม้ตั้งชื่อตามคน!",(255,200,80)),
 ("gtalk","ฉันก็เป็นนักเดินทางข้ามโลกสินะ!","guava_happy"),
 ("talk","ยังมีของฝรั่งอีกเพียบ!"),
 ("items",[("potato","มันฝรั่ง")],"หัวมันจากต่างแดน"),
 ("items",[("asparagus","หน่อไม้ฝรั่ง")],"แอสพารากัส"),
 ("items",[("culantro","ผักชีฝรั่ง")],"ใส่ในต้มยำ"),
 ("items",[("sapodilla","ละมุดฝรั่ง")],"ละมุดก็มี!"),
 ("items",[("gum","หมากฝรั่ง")],"บ่าวอ้นชอบที่สุด"),
 ("vs","หมาก","หมากฝรั่ง","เคี้ยวหนึบๆ แบบฝรั่ง"),
 ("word",[("Français","ภาษาฝรั่งเศส"),("ฝรั่งเศส","ภาษาไทย")],"ชื่อประเทศ"),
 ("word",[("Franks","ชนเผ่า"),("France","ประเทศ"),("ฝรั่งเศส","ไทย")],"วนครบวง!")],
[("big","ฝรั่งมังค่า","เคยได้ยินไหม?",(180,150,255)),
 ("gtalk","มังค่า เป็นผลไม้เหรอ?","guava_wow"),
 ("scroll",["ราชบัณฑิตยสถาน","เริ่มใช้กับชาวอังกฤษ","ที่ปกครองแคว้นเบงกอล (บังกล่า)"]),
 ("word",[("บังกล่า","เบงกอล"),("มังค่า","ภาษาไทย")],"เพี้ยนเสียง"),
 ("crowd",["eu","eu2","frank"],"ภายหลังใช้กับชาติอื่นด้วย"),
 ("scene",[("ship2",380,320,0.9,0.0),("eu2",860,340,1.1,0.4)],(200,230,255),"Edmund Roberts • ทศวรรษ 1830"),
 ("scroll",["บันทึกของทูต","\"ฝรั่ง\" = Frank","หรือชาวยุโรป"]),
 ("talk","รู้กันมาเกือบ 200 ปีแล้ว!"),
 ("gtalk","ฝรั่ง เป็นคำไม่สุภาพไหม?","guava_wow"),
 ("big","รากศัพท์","ไม่มีความหมายดูถูกในตัว",(120,220,160)),
 ("crowd",["thai","eu"],"ขึ้นกับน้ำเสียง & เจตนา"),
 ("items",[("book","ชาวตะวันตก"),("scroll","เรียกตามสัญชาติ")],"งานทางการ"),
 ("talk","พูดด้วยรอยยิ้มและความเคารพ!")],
[("talk","ทวนกันหน่อย!"),
 ("check",["1  ชาวแฟรงก์ ยุโรปตะวันตก"]),
 ("check",["1  ชาวแฟรงก์ ยุโรปตะวันตก","2  ฟรันจ์ • ฟะรัง • ฟะรังกี"]),
 ("check",["1  ชาวแฟรงก์ ยุโรปตะวันตก","2  ฟรันจ์ • ฟะรัง • ฟะรังกี","3  ติดเรือพ่อค้า ถึงอยุธยา"]),
 ("check",["2  ฟรันจ์ • ฟะรัง • ฟะรังกี","3  ติดเรือพ่อค้า ถึงอยุธยา","4  โปรตุเกสมาถึง ปี 1511"]),
 ("check",["3  ติดเรือพ่อค้า ถึงอยุธยา","4  โปรตุเกสมาถึง ปี 1511","5  ผลไม้ตั้งชื่อตามคน"]),
 ("items",[("potato","มันฝรั่ง"),("asparagus","หน่อไม้ฝรั่ง"),("gum","หมากฝรั่ง")],"เพื่อนๆ ฝรั่ง"),
 ("map",["eu","ar","pe","in","ay"],0,"guava","การเดินทางพันกว่าปี"),
 ("gtalk","ขอบคุณที่ช่วยตามหาชื่อฉันนะ!","guava_happy"),
 ("subscribe",)],
]
for i,c in enumerate(TIMING): assert len(PLAN[i])==len(c["segs"]),(i,len(PLAN[i]),len(c["segs"]))

def find_block(gt):
    for b in blocks:
        if b[1]<=gt<b[1]+b[2]: return b
    return blocks[-1]

PAL=[None,((60,110,220),(90,150,250)),((235,70,60),(255,120,90)),((40,160,120),(90,210,160)),((150,90,210),(190,140,250)),((250,140,40),(255,190,90)),((235,80,150),(255,140,190))]
def title_card(i,lt,gt):
    c1,c2=PAL[i]; fr=Image.new("RGBA",(W,H),c1+(255,)); d=ImageDraw.Draw(fr,"RGBA")
    a0=gt*0.15
    for k in range(24):
        a=a0+k*math.pi/12
        d.polygon((960,540,960+2000*math.cos(a),540+2000*math.sin(a),960+2000*math.cos(a+math.pi/24),540+2000*math.sin(a+math.pi/24)),fill=c2)
    for y in range(0,H,40):
        for x in range((y//40%2)*20,W,40): d.ellipse((x-3,y-3,x+3,y+3),fill=(255,255,255,50))
    name=TIMING[i]["name"]
    lab=f"บทที่ {i}" if i<NCH-1 else "สรุป"
    rest=name.split(" ",2)[2] if i<NCH-1 else "ทวนกันอีกที"
    k=pop(lt/0.45)
    burst(d,960,330,int(260*k),int(200*k),16,YEL,gt*0.5)
    text_c(d,960,240,lab,int(120*k),fill=RED,stroke=8,sc=BLK)
    if lt>0.5:
        u=ease((lt-0.5)/0.4); f=font(96); w=tw(d,rest,f)
        while w>1500: f=font(f.size-4); w=tw(d,rest,f)
        y=560+(1-u)*120
        d.rectangle((960-w/2-50+14,y+14,960+w/2+50+14,y+150+14),fill=(0,0,0,120))
        d.rectangle((960-w/2-50,y,960+w/2+50,y+150),fill=WHITE,outline=BLK,width=8); d.text((960-w/2,y+18),rest,font=f,fill=BLK)
    u=ease((lt-0.2)/0.5)
    host(fr,gt,False,1,230,700+(1-u)*500,0.9); put(fr,scl("guava_happy",0.8),1700,820+(1-u)*400,10,gt*2)
    header(ImageDraw.Draw(fr,"RGBA"),i)
    return fr.convert("RGB")

def render(gt):
    kind,bs,bd,i=find_block(gt)
    lt_block=gt-bs
    if kind=="title": return title_card(i,lt_block,gt)
    if kind=="pad":
        fr=BG.copy(); visual(fr,ImageDraw.Draw(fr,"RGBA"),PLAN[0][0],0,gt,False); header(ImageDraw.Draw(fr,"RGBA"),0); return fr.convert("RGB")
    if kind=="end":
        fr=BG.copy(); visual(fr,ImageDraw.Draw(fr,"RGBA"),("subscribe",),lt_block+3,gt,False); header(ImageDraw.Draw(fr,"RGBA"),NCH-1); return fr.convert("RGB")
    segs=TIMING[i]["segs"]; at=lt_block
    k=0
    for j,(a,b,_) in enumerate(segs):
        if at>=a-0.25: k=j
    a=segs[k][0]-0.25 if k>0 else 0
    lt=at-a
    talking=any(sa<=at<sb for sa,sb,_ in segs)
    fr=BG.copy(); d=ImageDraw.Draw(fr,"RGBA")
    visual(fr,d,PLAN[i][k],lt,gt,talking)
    d=ImageDraw.Draw(fr,"RGBA")
    header(d,i)
    sub=None
    for (sa,sb,s) in segs:
        if sa-0.15<=at<sb+0.1: sub=s
    if sub is None:
        prv=[s for (sa,sb,s) in segs if sb<=at]
        sub=prv[-1] if prv and at<segs[-1][1]+0.3 else None
    subtitle(d,sub)
    return fr.convert("RGB")

def build_audio():
    # cartoon "boing/pop" on each chapter card: short sine sweep
    subprocess.run(["ffmpeg","-y","-loglevel","error","-f","lavfi","-i","sine=f=520:d=0.35","-af","vibrato=f=12:d=0.6,afade=t=in:d=0.02,afade=t=out:st=0.12:d=0.23,volume=0.18","-ar","44100","-ac","1",f"{B}/pop.wav"],check=True)
    ins=[]; fl=[]
    for i in range(NCH): ins+=["-i",f"{B}/audio/st{i}.wav"]
    ins+=["-i",f"{B}/pop.wav"]; n=NCH
    for i in range(n): fl.append(f"[{i}]aresample=44100,aformat=channel_layouts=mono,adelay={int(audio_offsets[i]*1000)}[v{i}]")
    titles=[b for b in blocks if b[0]=="title"]
    fl.append(f"[{n}]asplit={len(titles)}"+"".join(f"[c{k}]" for k in range(len(titles))))
    for k,b in enumerate(titles): fl.append(f"[c{k}]adelay={int((b[1]+GAP+0.1)*1000)}[d{k}]")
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
    # comic cover layout: diagonal split (guava side / people side), host centre bottom, giant title with burst, question bubble
    im=Image.new("RGBA",(W,H),(255,220,60,255)); d=ImageDraw.Draw(im,"RGBA")
    d.polygon((0,0,1100,0,700,H,0,H),fill=(120,210,90))
    for y in range(0,H,36):
        for x in range((y//36%2)*18,W,36): d.ellipse((x-4,y-4,x+4,y+4),fill=(255,255,255,70))
    d.line((1100,0,700,H),fill=BLK,width=14)
    put(im,scl("guava_wow",2.0),330,640)
    put(im,scl("eu",1.6),1500,700); put(im,scl("eu2",1.4),1740,740)
    burst(d,1180,290,320,240,18,RED,0.2)
    text_c(d,1180,150,"ฝรั่ง",230,fill=YEL,stroke=12,sc=BLK)
    d.rounded_rectangle((600,520,1360,640),radius=30,fill=WHITE,outline=BLK,width=8)
    text_c(d,980,532,"ผลไม้ หรือ คน?",86,fill=BLK,maxw=640)
    hm=HOST[(2,1,False)]; put(im,hm,1000,900)
    bubble(d,330,190,"ชื่อฉันมาจากไหน?!",(330,420),70,560,col=WHITE)
    tg="บ่าวอ้น อินดี้"; f=font(64); w=tw(d,tg,f)
    d.rounded_rectangle((W-w-120,960,W-30,1060),radius=50,fill=RED,outline=BLK,width=7); d.text((W-w-75,972),tg,font=f,fill=WHITE,stroke_width=3,stroke_fill=BLK)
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
