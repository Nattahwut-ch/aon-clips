import math, subprocess, sys, os, json, random
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont, ImageChops
# Short clip: why "sandwich" is called sandwich. Look: papercut / layered paper with drop shadows. Mascot: บ่าวอ้น
W,H,FPS=1080,1920,30
F="/usr/share/fonts/opentype/tlwg/Loma-Bold.otf"
_fc={}
def font(s):
    s=max(8,int(s))
    if s not in _fc: _fc[s]=ImageFont.truetype(F,s,layout_engine=ImageFont.Layout.RAQM)
    return _fc[s]
B=os.environ.get("BUILD","/home/claude/build_s2")
BLK=(15,15,20); WHITE=(255,255,255); YEL=(255,214,0); RED=(232,40,50); BLUE=(30,110,230); SKY=(80,190,255)
ORG=(255,130,20); PINK=(255,90,150); GRN=(40,190,90); CREAM=(255,246,220); SKIN=(255,214,170); NAVY=(20,30,70)
SHD=(25,15,40)
T=[[0.15,3.55,"[excited] แซนด์วิชมีชื่อมาจาก คนจริงๆ ที่เล่นพนัน จนลืมกินข้าว!"],
[4.10,4.80,"ย้อนกลับไปก่อน…"],
[5.40,8.80,"แซนด์วิช ก็คือไส้ต่างๆ คั่นอยู่ ระหว่างขนมปังสองแผ่น"],
[9.32,11.46,"กินง่าย ถือกินได้ ไม่เลอะมือ บ่าวอ้นชอบมากเลย"],
[11.83,15.40,"ชื่อนี้มาจาก เอิร์ลแห่งแซนด์วิช ขุนนางอังกฤษ ชื่อ จอห์น มอนตากู"],
[15.65,18.02,"แซนด์วิช เป็นชื่อเมืองเล็กๆ ในอังกฤษ ที่เขาถือตำแหน่งอยู่"],
[18.60,21.81,"เรื่องเล่ากันว่า เขาเล่นไพ่เพลินมาก ไม่อยากลุกไปกินข้าว"],
[22.39,25.95,"เลยสั่งเอาเนื้อ ใส่ระหว่างขนมปัง"],
[26.38,30.60,"จะได้กินไปเล่นไป มือไม่เลอะไพ่"],
[31.17,33.97,"คนอื่นเห็นก็สั่งตาม เอาแบบ เอิร์ลแห่งแซนด์วิช"],
[34.32,35.60,"จนกลายเป็นชื่อเมนู"],
[35.98,39.28,"[laughs softly] ชื่อเมืองเล็กๆ กลายเป็นชื่ออาหาร ไปทั่วโลก"],
[39.79,43.26,"แต่นักประวัติศาสตร์บอกว่า เรื่องเล่านี้ อาจแต่งเติมนะครับ"],
[43.77,47.0,"ชอบคลิปแบบนี้ กดติดตาม บ่าวอ้น อินดี้ ไว้เลยครับ!"]]
DUR=T[-1][1]+1.0
SC=["hook","rewind","what","how","earl","town","cards","build","both","copy","menu","payoff","doubt","cta"]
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


# ---------- papercut helpers
n=Image.effect_noise((W//3,H//3),60).resize((W,H)).point(lambda v:max(0,v-120)//2)
TEX=Image.new("RGBA",(W,H),(40,20,10,0)); TEX.putalpha(n)
def pc_poly(d,pts,col,off=(8,12),ol=6):
    if not isinstance(pts[0],(tuple,list)): pts=list(zip(pts[0::2],pts[1::2]))
    d.polygon([(x+off[0],y+off[1]) for x,y in pts],fill=SHD); d.polygon(pts,fill=col)
    if ol: d.line(list(pts)+[pts[0]],fill=BLK,width=ol,joint="curve")
def pc_ell(d,box,col,off=(8,12),ol=6):
    x0,y0,x1,y1=box; d.ellipse((x0+off[0],y0+off[1],x1+off[0],y1+off[1]),fill=SHD); d.ellipse(box,fill=col,outline=BLK,width=ol)
def pc_rect(d,box,col,off=(8,12),ol=6,r=0):
    x0,y0,x1,y1=box
    if r: d.rounded_rectangle((x0+off[0],y0+off[1],x1+off[0],y1+off[1]),radius=r,fill=SHD); d.rounded_rectangle(box,radius=r,fill=col,outline=BLK,width=ol)
    else: d.rectangle((x0+off[0],y0+off[1],x1+off[0],y1+off[1]),fill=SHD); d.rectangle(box,fill=col,outline=BLK,width=ol)
def waves(d,t,cols,y0=700,gap=190,amp=60,spd=1.0):
    d.rectangle((0,0,W,H),fill=cols[0])
    for i,c in enumerate(cols[1:]):
        base=y0+i*gap; ph=t*spd*(0.6+0.3*i)+i*1.7
        pts=[(x,base+amp*math.sin(x/170+ph)) for x in range(-20,W+60,40)]+[(W+60,H),(-20,H)]
        sh=[(x,y-18) for x,y in pts[:-2]]+[(W+60,H),(-20,H)]
        d.polygon([(x,y-16) for x,y in pts[:-2]]+[(W+60,H),(-20,H)],fill=SHD); d.polygon(pts,fill=c)
        d.line(pts[:-2],fill=BLK,width=5)
def rings(d,cx,cy,cols,t):
    d.rectangle((0,0,W,H),fill=cols[0])
    for i in range(7,0,-1):
        r=i*210+(t*60)%210*0; c=cols[i%len(cols)]
        n_=14+i; pts=[]
        for k in range(n_*2):
            a=k*math.pi/n_+t*0.25*(1 if i%2 else -1); rr=r*(1.0 if k%2==0 else 0.86)
            pts.append((cx+rr*math.cos(a),cy+rr*math.sin(a)))
        d.polygon(pts,fill=c)
def sparkle(d,x,y,r,col=YEL):
    d.polygon([(x,y-r),(x+r*0.28,y-r*0.28),(x+r,y),(x+r*0.28,y+r*0.28),(x,y+r),(x-r*0.28,y+r*0.28),(x-r,y),(x-r*0.28,y-r*0.28)],fill=col,outline=BLK)
def bubble(d,x0,y0,x1,y1,txt,size,tail=(0,0)):
    d.rounded_rectangle((x0+8,y0+10,x1+8,y1+10),radius=40,fill=SHD); d.rounded_rectangle((x0,y0,x1,y1),radius=40,fill=WHITE,outline=BLK,width=8)
    tx,ty=tail; d.polygon([(x0+120,y1-4),(x0+210,y1-4),(tx,ty)],fill=WHITE,outline=BLK)
    d.rectangle((x0+126,y1-10,x0+204,y1+2),fill=WHITE)
    f=font(size); w=tw(d,txt,f)
    while w>x1-x0-40 and size>24: size-=3; f=font(size); w=tw(d,txt,f)
    d.text(((x0+x1)/2-w/2,(y0+y1)/2-size*0.62),txt,font=f,fill=BLK)
def heart(d,x,y,s,col=RED):
    d.ellipse((x-s,y-s,x,y+s*0.1),fill=col); d.ellipse((x,y-s,x+s,y+s*0.1),fill=col); d.polygon([(x-s,y-s*0.3),(x+s,y-s*0.3),(x,y+s*1.1)],fill=col)

def sandwich(fr,cx,cy,s,t,face=True,mood="happy",rot=0,layers=4):
    L=Image.new("RGBA",(int(640*s),int(520*s)),(0,0,0,0)); d=ImageDraw.Draw(L)
    def S(*v): return [x*s for x in v]
    ol=max(4,int(8*s)); off=(int(8*s),int(12*s))
    # bottom bread
    if layers>=1: pc_rect(d,S(60,380,580,470),(222,160,80),off,ol,r=int(30*s))
    if layers>=2: pc_poly(d,S(40,330,110,300,180,335,250,300,320,335,390,300,460,335,530,300,600,330,590,385,50,385),(90,200,70),off,ol)
    if layers>=3: pc_rect(d,S(70,265,570,335),(250,120,130),off,ol,r=int(24*s))
    if layers>=3:
        for x in (150,300,450): pc_ell(d,S(x-40,232,x+40,282),(235,50,50),(4,6),max(3,ol-2))
    if layers>=4:
        pc_poly(d,S(50,255,60,160,140,95,320,70,500,95,580,160,590,255),(238,176,96),off,ol)
        for x,y in ((210,150),(320,115),(430,160),(280,200),(390,215)): d.ellipse(S(x-9,y-5,x+9,y+5),fill=(255,230,170))
    if face and layers>=4:
        for x in (230,410):
            d.ellipse(S(x-34,185,x+34,265),fill=WHITE,outline=BLK,width=int(6*s))
            d.ellipse(S(x-12,215,x+14,247),fill=BLK)
        if mood=="shock": d.ellipse(S(285,275,355,335),fill=(120,20,30),outline=BLK,width=int(6*s))
        else: d.chord(S(270,255,370,330),0,180,fill=(120,20,30),outline=BLK,width=int(6*s))
    if rot: L=L.rotate(rot,resample=Image.BICUBIC,expand=True)
    fr.alpha_composite(L,(int(cx-L.width/2),int(cy-L.height/2)))
def card(fr,cx,cy,s,rot=0,suit="h"):
    L=Image.new("RGBA",(int(260*s),int(370*s)),(0,0,0,0)); d=ImageDraw.Draw(L)
    d.rounded_rectangle((16*s,18*s,250*s,360*s),radius=26*s,fill=SHD)
    d.rounded_rectangle((6*s,6*s,240*s,348*s),radius=26*s,fill=WHITE,outline=BLK,width=int(8*s))
    if suit=="h": heart(d,130*s,160*s,60*s)
    else:
        d.ellipse((70*s,170*s,130*s,230*s),fill=BLK); d.ellipse((130*s,170*s,190*s,230*s),fill=BLK); d.polygon([(130*s,90*s),(60*s,200*s),(200*s,200*s)],fill=BLK); d.polygon([(130*s,200*s),(105*s,270*s),(155*s,270*s)],fill=BLK)
    L=L.rotate(rot,resample=Image.BICUBIC,expand=True); fr.alpha_composite(L,(int(cx-L.width/2),int(cy-L.height/2)))
def globe(fr,cx,cy,r,t):
    L=Image.new("RGBA",(int(2*r+30),int(2*r+30)),(0,0,0,0)); d=ImageDraw.Draw(L)
    d.ellipse((20,24,2*r+20,2*r+24),fill=SHD); d.ellipse((6,6,2*r+6,2*r+6),fill=(60,150,240),outline=BLK,width=10)
    m=Image.new("L",L.size,0); ImageDraw.Draw(m).ellipse((6,6,2*r+6,2*r+6),fill=255)
    G=Image.new("RGBA",L.size,(0,0,0,0)); g=ImageDraw.Draw(G)
    for k,(x,y,w,h) in enumerate([(0.1,0.2,0.35,0.3),(0.5,0.15,0.3,0.25),(0.3,0.55,0.3,0.3),(0.7,0.55,0.25,0.25),(0.9,0.3,0.3,0.3)]):
        xx=(x*2*r-(t*70)%(2*r+r*0.6)+2*r)%(2*r+r*0.6)-r*0.3
        g.ellipse((xx,y*2*r,xx+w*2*r,y*2*r+h*2*r),fill=(70,190,90),outline=BLK,width=6)
    L.paste(G,(0,0),ImageChops.multiply(m,G.split()[3])); d.ellipse((6,6,2*r+6,2*r+6),outline=BLK,width=10)
    fr.alpha_composite(L,(int(cx-L.width/2),int(cy-L.height/2)))

# ---------- เอิร์ลแห่งแซนด์วิช (original cartoon nobleman)
def _earl(d,s,mood,blink):
    WIG=(246,244,250)
    d.rounded_rectangle(s(140,570,560,920),radius=110,fill=(190,30,60),outline=BLK,width=14)
    d.polygon(s(310,570,350,700,390,570),fill=WHITE,outline=BLK)
    for y in (720,790,860): d.ellipse(s(340,y,362,y+22),fill=YEL,outline=BLK,width=4)
    for (a,b,c,e) in [(60,230,230,430),(470,230,640,430),(40,90,200,290),(500,90,660,290),(200,20,400,200),(330,20,520,200)]:
        d.ellipse(s(a,b,c,e),fill=WIG,outline=BLK,width=10)
    d.ellipse(s(110,100,590,560),fill=SKIN,outline=BLK,width=14)
    for (a,b,c,e) in [(130,60,300,190),(250,30,450,170),(400,60,570,190)]: d.ellipse(s(a,b,c,e),fill=WIG,outline=BLK,width=10)
    d.ellipse(s(150,200,560,260),fill=SKIN)
    d.ellipse(s(150,370,230,420),fill=(255,150,150)); d.ellipse(s(470,370,550,420),fill=(255,150,150))
    ey=300
    if blink:
        for x in (250,450): d.line(s(x-45,ey,x+45,ey),fill=BLK,width=14)
    elif mood=="shock":
        for x in (250,450): d.ellipse(s(x-60,ey-65,x+60,ey+65),fill=WHITE,outline=BLK,width=12); d.ellipse(s(x-16,ey-18,x+16,ey+18),fill=BLK)
    elif mood=="happy":
        for x in (250,450): d.arc(s(x-50,ey-40,x+50,ey+40),200,340,fill=BLK,width=16)
    else:
        for x in (250,450):
            d.ellipse(s(x-42,ey-50,x+42,ey+50),fill=WHITE,outline=BLK,width=10); d.ellipse(s(x-20,ey-24,x+20,ey+24),fill=BLK); d.ellipse(s(x-8,ey-16,x+4,ey-4),fill=WHITE)
    by=ey-95 if mood!="shock" else ey-120
    d.line(s(190,by+10,310,by-8),fill=(170,170,180),width=22); d.line(s(390,by-8,510,by+10),fill=(170,170,180),width=22)
    d.ellipse(s(318,340,382,400),fill=(240,180,140),outline=BLK,width=8)
    if mood=="shock":
        d.ellipse(s(300,450,400,540),fill=(120,20,30),outline=BLK,width=12)
    elif mood in ("happy","smile"):
        d.chord(s(290,430,410,520),0,180,fill=(120,20,30),outline=BLK,width=10)
    for sx in (-1,1):
        d.ellipse(s(350+sx*95-70,395,350+sx*95+70,450),fill=(215,215,222),outline=BLK,width=8)
def earl(fr,cx,cy,h,t,mood="smile",squash=0.0):
    blink=(t%3.7)<0.12 and mood!="shock"
    key=("earl",mood,blink,h)
    if key not in _AC:
        S=2; im=Image.new("RGBA",(780*S,980*S)); d=ImageDraw.Draw(im); _earl(d,lambda *v:[(x+30)*S for x in v],mood,blink)
        im=im.resize((int(780*h/980),h),Image.LANCZOS); _AC[key]=(im,_shadow(im))
    im,sh=_AC[key]
    if squash: im=im.resize((int(im.width*(1+squash)),int(im.height*(1-squash)))); sh=sh.resize(im.size)
    fr.alpha_composite(sh,(int(cx-im.width/2)+10,int(cy-im.height)+14)); fr.alpha_composite(im,(int(cx-im.width/2),int(cy-im.height)))
def _shadow(im):
    sh=Image.new("RGBA",im.size,(0,0,0,0)); sh.paste((25,15,40,120),mask=im.split()[3]); return sh
def aon(fr,cx,cy,h,t,mood="smile",arm=None,squash=0.0):
    blink=(t%3.1)<0.12 and mood!="shock"
    key=(mood,blink,arm,h)
    if key not in _AC:
        im=aon_sprite(mood,blink,arm,h); _AC[key]=(im,_shadow(im))
    im,sh=_AC[key]
    if squash: im=im.resize((int(im.width*(1+squash)),int(im.height*(1-squash)))); sh=sh.resize(im.size)
    fr.alpha_composite(sh,(int(cx-im.width/2)+10,int(cy-im.height)+14)); fr.alpha_composite(im,(int(cx-im.width/2),int(cy-im.height)))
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

def render(t):
    k=scene_at(t); a=T[k][0]-0.12; lt=t-a; sc=SC[k]
    fr=Image.new("RGBA",(W,H),WHITE); d=ImageDraw.Draw(fr)
    zoom=1.0; shake=(0,0); bob=0.04*abs(math.sin(t*7))
    if sc=="hook":
        rings(d,540,820,[(255,200,0),(255,140,0),(255,90,40),(255,170,20)],t)
        for i in range(7):
            p=(lt*0.8+i*0.17)%1; ang=i*0.9+1
            card(fr,540+math.cos(ang)*(150+p*620),760+math.sin(ang)*(150+p*520),0.5+p*0.4,rot=i*50+lt*200,suit="h" if i%2 else "s")
        earl(fr,300,1530,820,t,"happy",squash=0.04*math.sin(t*14) if lt<0.7 else 0)
        sandwich(fr,330,1190,0.95,t,mood="happy",rot=-8)
        aon(fr,770,1540,1180,t,"shock",arm="cheek",squash=0.04*math.sin(t*18) if lt<0.6 else 0)
        sweat(d,985,640,t,1.5); sweat(d,560,760,t+0.3,1.2); sparkle(d,160,560,50); sparkle(d,930,420,40)
        s=pop(lt,0.15,0.35)
        if s:
            d=ImageDraw.Draw(fr); d.rectangle((0,110,W,360),fill=BLK)
            text_c(d,540,125,"ชื่อมาจากคน",int(120*min(s,1.1)),fill=YEL,stroke=10,sc=RED)
            text_c(d,540,235,"ติดไพ่?!",int(120*min(s,1.1)),fill=WHITE,stroke=10,sc=RED)
        zoom=1.0+0.12*max(0,1-lt/0.4); shake=(int(14*math.sin(t*70)) if lt<0.5 else 0, int(10*math.cos(t*60)) if lt<0.5 else 0)
    elif sc=="rewind":
        d.rectangle((0,0,W,H),fill=(45,35,80))
        for y in range(0,H,10): d.line((0,y,W,y),fill=(70,55,120),width=3)
        off=int((lt*2400)%H)
        for k2 in range(6): d.rectangle((0,(off+k2*330)%H,W,(off+k2*330)%H+18),fill=(255,255,255))
        cx,cy=540,760; pc_ell(d,(cx-230,cy-230,cx+230,cy+230),WHITE,ol=14)
        for h in range(12): a2=h*math.pi/6; d.line((cx+190*math.cos(a2),cy+190*math.sin(a2),cx+215*math.cos(a2),cy+215*math.sin(a2)),fill=BLK,width=8)
        a2=-t*14; d.line((cx,cy,cx+170*math.cos(a2),cy+170*math.sin(a2)),fill=RED,width=14); a3=-t*3; d.line((cx,cy,cx+110*math.cos(a3),cy+110*math.sin(a3)),fill=BLK,width=18)
        for i in range(2): x=380+i*110; pc_poly(d,[(x,1130),(x+110,1060),(x+110,1200)],YEL)
        text_c(d,540,1250,"ย้อนกลับไปก่อน…",90,fill=WHITE,stroke=8)
        text_c(d,540,1370,"เรื่องมันเป็นแบบนี้…",60,fill=YEL,stroke=6)
        shake=(int(8*math.sin(t*50)),0)
    elif sc=="what":
        waves(d,t,[(255,215,90),(255,160,60),(240,110,70)],y0=1000,gap=170)
        sandwich(fr,540,820,1.55*(1+0.03*math.sin(t*6)),t,mood="happy")
        capbox(d,60,160,"แซนด์วิช คืออะไร?",66)
        s1=pop(lt,0.5); s2=pop(lt,1.1)
        if s1: capbox(d,40,420,"ขนมปัง",58,bg=WHITE); d.line((330,470,420,640),fill=BLK,width=8)
        if s2: capbox(d,720,540,"ไส้อร่อย",58,bg=PINK); d.line((780,600,640,720),fill=BLK,width=8)
        aon(fr,200,1500,520,t,"smile",arm="point",squash=bob)
        if pop(lt,1.6): boom(fr,860,1330,"2 แผ่น!",70,pop(lt,1.6),rot=-8)
    elif sc=="how":
        waves(d,t,[(120,215,255),(70,170,230),(40,130,210)],y0=1150,gap=150)
        aon(fr,360,1530,1100,t,"happy",arm="wave",squash=bob)
        sandwich(fr,790,1250,0.85,t,mood="happy",rot=10+8*math.sin(t*5))
        for i,(n_,st) in enumerate([("หยิบ",0.2),("งั่ม!",0.8),("มือสะอาด",1.4)]):
            if pop(lt,st): capbox(d,60+i*30,170+i*120,f"{i+1}. {n_}",58,bg=[YEL,WHITE,PINK][i])
        for i in range(3): sparkle(d,640+i*120,860+40*math.sin(t*5+i),24+8*math.sin(t*6+i))
        if pop(lt,1.8): boom(fr,860,560,"อร่อย!",80,pop(lt,1.8),rot=8)
    elif sc=="earl":
        rings(d,540,900,[(110,60,190),(140,90,220),(95,45,170)],t*0.6)
        earl(fr,540,1560,1250,t,"smile",squash=0.02*math.sin(t*6))
        capbox(d,70,150,"ขุนนางอังกฤษ",64,bg=WHITE)
        s=pop(lt,0.7)
        if s: capbox(d,70,290,"จอห์น มอนตากู",64,bg=YEL)
        s=pop(lt,1.6)
        if s: boom(fr,880,430,"Earl!",84,s,col=WHITE,rot=8)
        sparkle(d,130,820,40); sparkle(d,960,780,34)
    elif sc=="town":
        waves(d,t,[(150,225,255),(110,200,100),(70,170,80),(50,140,70)],y0=1000,gap=170,amp=45)
        for i,(x,c) in enumerate([(130,RED),(330,YEL),(780,PINK)]):
            y=1010+30*i; pc_rect(d,(x,y-150,x+170,y),c,ol=6); pc_poly(d,[(x-15,y-150),(x+85,y-250),(x+185,y-150)],(190,70,50))
        pc_rect(d,(500,520,540,1120),(150,100,50)); pc_rect(d,(250,440,830,620),(250,235,200),r=24,ol=8)
        text_c(d,540,470,"Sandwich",96,fill=BLK,stroke=0)
        s=pop(lt,0.3); 
        if s: boom(fr,880,330,"เมือง!",76,s,rot=8)
        capbox(d,60,150,"ชื่อเมืองเล็กๆ ในอังกฤษ",54,bg=WHITE)
        aon(fr,250,1560,820,t,"smile",arm="point",squash=bob)
        earl(fr,860,1560,640,t,"smile")
    elif sc=="cards":
        d.rectangle((0,0,W,H),fill=(20,110,70)); 
        for i in range(0,H,60): d.line((0,i,W,i+300),fill=(25,125,80),width=6)
        earl(fr,330,1550,1050,t,"think",squash=0.02*math.sin(t*5))
        for i in range(4): card(fr,720+i*70,1020+10*math.sin(t*3+i)-i*8,0.8,rot=-24+i*16,suit="h" if i%2==0 else "s")
        text_c(d,540,150,"เล่นไพ่เพลินจัด…",100,fill=YEL,stroke=10)
        s=pop(lt,1.0)
        if s: boom(fr,800,520,"โครก~",80,s,rot=-8)
        sweat(d,520,860,t,1.3)
    elif sc=="build":
        waves(d,t,[(255,130,60),(255,180,80),(250,120,90)],y0=1100,gap=170)
        n_=1+int(min(3.99,lt/0.6))
        yo=[0,0,0,0]
        for i in range(1,5):
            pass
        sandwich(fr,540,760+(1-pop(lt%0.6,0,0.25))*-60 if lt<2.4 else 760,1.6,t,face=(lt>2.4),mood="happy",layers=n_ if lt<2.4 else 4)
        text_c(d,540,150,"ขนมปัง + เนื้อ",100,fill=WHITE,stroke=10,sc=BLK)
        earl(fr,860,1560,700,t,"happy",squash=bob); 
        if lt>2.4: boom(fr,230,1130,"ได้แล้ว!",70,pop(lt,2.4),rot=-8)
    elif sc=="both":
        d.rectangle((0,0,W,H),fill=(255,230,120)); speedlines(d,540,800,t,col=(255,255,200),n=30)
        earl(fr,540,1560,1120,t,"happy",squash=0.03*abs(math.sin(t*6)))
        sandwich(fr,200,1100+12*math.sin(t*5),0.8,t,mood="happy",rot=-12)
        card(fr,880,1050+12*math.sin(t*5+1),0.8,rot=14)
        text_c(d,540,150,"กินไป เล่นไป",110,fill=RED,stroke=10,sc=WHITE)
        if pop(lt,1.0):
            capbox(d,100,320,"มือไม่เลอะไพ่ ✓" if False else "มือไม่เลอะไพ่",62,bg=WHITE); boom(fr,880,430,"เจ๋ง!",76,pop(lt,1.0),rot=8)
    elif sc=="copy":
        waves(d,t,[(255,150,200),(255,110,170),(230,70,140)],y0=1150,gap=160)
        aon(fr,330,1540,1000,t,"happy",arm="point",squash=bob)
        earl(fr,860,1540,560,t,"smile")
        for i in range(3):
            p=min(1,max(0,(lt-0.15*i)/0.7)); sandwich(fr,160+i*190+(1-p)*600,420+i*40,0.38,t,mood="happy",rot=-10+i*10)
        s=pop(lt,0.3)
        if s: bubble(d,60,170,1020,330,"เอาแบบเดียวกับเอิร์ล!",70,tail=(420,560))
    elif sc=="menu":
        d.rectangle((0,0,W,H),fill=(35,45,60)); 
        pc_rect(d,(90,340,990,1260),(60,40,30),ol=12,r=30); pc_rect(d,(130,380,950,1220),(40,70,60),ol=6,r=18)
        text_c(d,540,420,"เมนู",110,fill=YEL,stroke=0); 
        s=pop(lt,0.2,0.4)
        text_c(d,540,640,"แซนด์วิช",int(130*min(1.1,max(0.1,s))),fill=WHITE,stroke=0)
        sandwich(fr,540,1000,0.9,t,mood="happy")
        for i in range(5): sparkle(d,160+i*190,330+30*math.sin(t*6+i),24)
    elif sc=="payoff":
        rings(d,540,820,[(80,170,255),(60,140,230),(120,200,255),(40,110,210)],t)
        globe(fr,540,800,330,t)
        sandwich(fr,540,820,0.85*(1+0.04*math.sin(t*7)),t,mood="happy")
        earl(fr,200,1560,720,t,"happy",squash=bob); aon(fr,880,1560,720,t,"happy",arm="wave",squash=bob)
        text_c(d,540,150,"เมือง = ชื่ออาหาร",90,fill=YEL,stroke=10)
        s=pop(lt,0.9)
        if s: boom(fr,880,1100,"ทั่วโลก!",76,s,rot=8)
    elif sc=="doubt":
        rings(d,540,900,[(130,80,200),(110,60,180),(150,100,220)],t*0.5)
        aon(fr,540,1560,1150,t,"think",arm="chin")
        for i in range(3):
            s=pop(lt,0.2+i*0.25); x=[190,880,800][i]; y=[420,360,700][i]
            if s: text_c(d,x,y-60,"?",int(170*min(s,1.1)),fill=YEL,stroke=10)
        text_c(d,540,150,"แต่... อาจแต่งเติม?",92,fill=WHITE,stroke=10)
        capbox(d,100,1000 if False else 300,"นักประวัติศาสตร์บอกว่า",52,bg=YEL)
    elif sc=="cta":
        rings(d,540,800,[(232,40,50),(255,90,90),(210,30,60)],t)
        aon(fr,540,1450,900,t,"happy",arm="wave",squash=0.04*abs(math.sin(t*6)))
        s=pop(lt,0.2)
        if s:
            bw,bh=int(760*min(s,1.1)),int(170*min(s,1.1))
            pc_rect(d,(540-bw//2,420-bh//2,540+bw//2,420+bh//2),WHITE,ol=10,r=bh//2)
            text_c(d,540,420-int(62*min(s,1.1)),"กดติดตาม",int(96*min(s,1.1)),fill=RED,stroke=0)
        text_c(d,540,150,"บ่าวอ้น อินดี้",90,fill=YEL,stroke=10)
    fr.alpha_composite(TEX)
    if zoom!=1.0 or shake!=(0,0):
        z=fr.resize((int(W*zoom),int(H*zoom))); ox=(z.width-W)//2+shake[0]; oy=(z.height-H)//2+shake[1]
        fr=Image.new("RGBA",(W,H),BLK); fr.alpha_composite(z,(-ox,-oy))
    d=ImageDraw.Draw(fr); subtitle(d,t); chrome(d,t)
    return fr.convert("RGB")

def sfx():
    ev=[]
    for i,(a,b,_) in enumerate(T):
        kind={"hook":"boom","rewind":"rewind","earl":"ding","cta":"ding","payoff":"ding","copy":"pop","what":"pop","how":"pop","build":"pop","both":"pop"}.get(SC[i],"whoosh")
        ev.append((max(0,a-0.1),kind))
    gens={"pop":"sine=f=900:d=0.12,afade=t=out:st=0.02:d=0.1,asetrate=44100*1.5,aresample=44100,volume=0.5",
          "whoosh":"anoisesrc=d=0.35:c=pink:a=0.5,highpass=f=800,afade=t=in:d=0.15,afade=t=out:st=0.15:d=0.2,volume=0.35",
          "ding":"sine=f=1568:d=0.7,afade=t=out:st=0.05:d=0.65,volume=0.35",
          "boom":"sine=f=70:d=0.5,afade=t=out:st=0.05:d=0.45,volume=0.9",
          "rewind":"anoisesrc=d=0.7:c=white:a=0.4,bandpass=f=2500,tremolo=f=18:d=0.9,afade=t=out:st=0.4:d=0.3,volume=0.4"}
    ins=["-i",f"{B}/voice.mp3"]; fl=["[0]aresample=44100,aformat=channel_layouts=mono,volume=1.0[v]"]
    for j,(st,kind) in enumerate(ev):
        ins+=["-f","lavfi","-i",gens[kind]]; fl.append(f"[{j+1}]aformat=channel_layouts=mono,adelay={int(st*1000)}[s{j}]")
    fl.append("[v]"+"".join(f"[s{j}]" for j in range(len(ev)))+f"amix={len(ev)+1}:normalize=0,apad,atrim=0:{DUR:.2f},loudnorm=I=-14:TP=-1.5[out]")
    subprocess.run(["ffmpeg","-y","-loglevel","error"]+ins+["-filter_complex",";".join(fl),"-map","[out]","-ar","44100","-ac","2",f"{B}/mix.wav"],check=True)

def _rb(f): return render(f/FPS).tobytes()
if __name__=="__main__":
    m=sys.argv[1]
    if m=="stills":
        ims=[render(float(x)).resize((360,640)) for x in sys.argv[2:]]
        sh=Image.new("RGB",(360*len(ims),640))
        for i,im in enumerate(ims): sh.paste(im,(i*360,0))
        sh.save(f"{B}/sheet.jpg",quality=85)
    elif m=="video":
        N=int(DUR*FPS); out=sys.argv[2]
        p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i",f"{B}/mix.wav",
            "-c:v","libx264","-preset","veryfast","-crf","21","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","-shortest","-movflags","+faststart",out],stdin=subprocess.PIPE)
        with Pool(2) as pool:
            for b in pool.imap(_rb,range(N),chunksize=6): p.stdin.write(b)
        p.stdin.close(); p.wait()
    elif m=="sfx": sfx()
