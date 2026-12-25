import math, subprocess, sys, os, json, random
from PIL import Image, ImageDraw, ImageFont
# Short: zipper started on rubber boots (name from Goodrich). Look: neon night-market glow. Mascot = บ่าวอ้น
W,H,FPS=1080,1920,30
F="/usr/share/fonts/opentype/tlwg/Loma-Bold.otf"
_fc={}
def font(s):
    s=max(8,int(s))
    if s not in _fc: _fc[s]=ImageFont.truetype(F,s,layout_engine=ImageFont.Layout.RAQM)
    return _fc[s]
B="/home/claude/build_s"
BLK=(15,15,20); WHITE=(255,255,255); YEL=(255,214,0); RED=(232,40,50); BLUE=(30,110,230); SKY=(80,190,255)
ORG=(255,130,20); PINK=(255,90,150); GRN=(40,190,90); CREAM=(255,246,220); SKIN=(255,214,170); NAVY=(20,30,70)

T=[[0.83,4.20,"[excited] รู้ไหม ซิป เมื่อก่อน ใช้กับ รองเท้าบู๊ต ไม่ใช่ กางเกง!"],[4.65,5.32,"ย้อนกลับไปก่อน…"],
[5.83,8.65,"[excited] ซิป คือ แถบฟัน สองข้าง ที่เลื่อนปิดเปิดได้"],[9.00,12.70,"ดึงหัวซิป ฟันสองข้าง ก็ขบกัน ดึงกลับ ก็แยกออก"],
[13.09,16.48,"บ่าวอ้น ก็รูดซิป ทุกวัน ไม่เคยสงสัย ว่าเริ่มจากอะไร"],[16.98,20.64,"ร้อยกว่าปีก่อน ในอเมริกา มีคนจดสิทธิบัตร ตัวล็อกแบบนี้"],[20.91,22.30,"แต่ใช้ยาก และยังไม่ดัง"],
[22.72,25.86,"ต่อมา วิศวกร ชื่อ ซันด์เบค ปรับให้ แข็งแรงขึ้น"],[26.20,30.65,"แล้ว บริษัทผลิตยาง กู๊ดริช เอาไปใช้ กับ รองเท้าบู๊ตยาง แล้วเรียกมันว่า ซิป!"],[30.89,34.76,"[laughs softly] บ่าวอ้น เคยคิดว่า ซิป เป็นชื่อ คนประดิษฐ์"],
[35.27,37.99,"สรุป ซิป เป็นชื่อ ที่เริ่มจาก รองเท้าบู๊ต!"],[38.45,41.20,"ชอบคลิปแบบนี้ กดติดตาม บ่าวอ้น อินดี้ ไว้เลยครับ!"]]
DUR=T[-1][1]+1.6
# scene per line
SC=["hook","rewind","what","how","daily","patent","hard","engineer","boot","funny","payoff","cta"]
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
# halftone overlay
HT=Image.new("RGBA",(W,H)); _d=ImageDraw.Draw(HT)
for y in range(0,H,22):
    for x in range((y//22)%2*11,W,22): _d.ellipse((x-4,y-4,x+4,y+4),fill=(0,0,0,38))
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

def bus(fr,cx,cy,s,t,col=BLUE,face=True,label="รถเมล์"):
    L=Image.new("RGBA",(int(760*s),int(460*s))); d=ImageDraw.Draw(L)
    def S(*v): return [x*s for x in v]
    d.rounded_rectangle(S(10,40,750,360),radius=50*s,fill=col,outline=BLK,width=int(12*s))
    for x in range(60,520,120): d.rounded_rectangle(S(x,80,x+95,180),radius=14*s,fill=(200,240,255),outline=BLK,width=int(6*s))
    d.rounded_rectangle(S(560,70,720,230),radius=20*s,fill=(200,240,255),outline=BLK,width=int(6*s))
    d.rectangle(S(10,250,750,280),fill=WHITE)
    if label: d.text((60*s,190*s),label,font=font(52*s),fill=WHITE,stroke_width=int(5*s),stroke_fill=BLK)
    wy=360
    for x in (160,600):
        d.ellipse(S(x-70,wy-70,x+70,wy+70),fill=BLK); d.ellipse(S(x-30,wy-30,x+30,wy+30),fill=(190,190,200))
        a=t*8; d.line(S(x,wy,x+28*math.cos(a),wy+28*math.sin(a)),fill=BLK,width=int(6*s))
    if face:
        d.ellipse(S(590,110,630,150),fill=BLK); d.ellipse(S(660,110,700,150),fill=BLK); d.arc(S(600,150,690,210),20,160,fill=BLK,width=int(8*s))
    fr.alpha_composite(L,(int(cx-L.width/2),int(cy-L.height/2)))
def envelope(fr,cx,cy,s,rot=0,txt="MAIL"):
    L=Image.new("RGBA",(int(420*s),int(300*s))); d=ImageDraw.Draw(L)
    def S(*v): return [x*s for x in v]
    d.rectangle(S(10,10,410,290),fill=CREAM,outline=BLK,width=int(10*s))
    d.line(S(10,10,210,170,410,10),fill=BLK,width=int(8*s))
    d.rectangle(S(320,30,390,100),fill=RED,outline=BLK,width=int(5*s))
    if txt: f=font(60*s); w=tw(d,txt,f); d.text((210*s-w/2,190*s),txt,font=f,fill=RED)
    L=L.rotate(rot,expand=True,resample=Image.BICUBIC); fr.alpha_composite(L,(int(cx-L.width/2),int(cy-L.height/2)))
def mailbag(fr,cx,cy,s):
    L=Image.new("RGBA",(int(260*s),int(300*s))); d=ImageDraw.Draw(L)
    def S(*v): return [x*s for x in v]
    d.ellipse(S(10,60,250,290),fill=(190,140,80),outline=BLK,width=int(8*s)); d.polygon(S(80,70,130,10,180,70),fill=(190,140,80),outline=BLK)
    d.line(S(90,70,170,70),fill=BLK,width=int(10*s)); d.text((70*s,140*s),"เมล์",font=font(56*s),fill=WHITE,stroke_width=int(4*s),stroke_fill=BLK)
    fr.alpha_composite(L,(int(cx-L.width/2),int(cy-L.height/2)))
def boat(fr,cx,cy,s,t):
    L=Image.new("RGBA",(int(700*s),int(360*s))); d=ImageDraw.Draw(L)
    def S(*v): return [x*s for x in v]
    d.polygon(S(10,200,690,200,600,330,100,330),fill=(160,90,40),outline=BLK)
    d.rectangle(S(180,90,520,200),fill=WHITE,outline=BLK,width=int(8*s))
    for x in range(210,500,90): d.rectangle(S(x,115,x+60,165),fill=(200,240,255),outline=BLK,width=int(4*s))
    d.rectangle(S(320,20,360,90),fill=RED,outline=BLK,width=int(4*s))
    fr.alpha_composite(L,(int(cx-L.width/2),int(cy-L.height/2+6*math.sin(t*3))))
def city(d,t,y=1250,col=(60,90,170)):
    for k,(x,h) in enumerate([(-40,520),(150,700),(330,460),(500,780),(700,560),(880,690)]):
        x=x-(t*30)%60
        d.rectangle((x,y-h,x+170,y),fill=col,outline=BLK,width=6)
        for wy in range(y-h+40,y-40,90):
            for wx in (x+30,x+100): d.rectangle((wx,wy,wx+40,wy+50),fill=YEL if (wx+wy)%3 else (255,255,200),outline=BLK,width=3)
    d.rectangle((0,y,W,y+260),fill=(70,70,80));
    for k in range(-1,8): xx=k*200-int(t*500)%200; d.rectangle((xx,y+120,xx+110,y+140),fill=WHITE)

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

def sparkle(d,x,y,r,col=WHITE):
    d.polygon([(x,y-r),(x+r*0.25,y-r*0.25),(x+r,y),(x+r*0.25,y+r*0.25),(x,y+r),(x-r*0.25,y+r*0.25),(x-r,y),(x-r*0.25,y-r*0.25)],fill=col,outline=BLK)
def inventor(fr,cx,cy,h,t,mood="smile"):
    L=Image.new("RGBA",(700,900)); d=ImageDraw.Draw(L)
    d.rounded_rectangle((150,520,550,880),radius=100,fill=(70,90,150),outline=BLK,width=14); d.polygon((300,520,350,600,400,520),fill=WHITE,outline=BLK)
    d.ellipse((130,100,570,520),fill=SKIN,outline=BLK,width=14)
    d.rounded_rectangle((170,60,530,150),radius=30,fill=(60,40,30),outline=BLK,width=12); d.rectangle((120,130,580,170),fill=(60,40,30),outline=BLK,width=10)
    for x in (260,440): d.ellipse((x-40,260,x+40,350),fill=WHITE,outline=BLK,width=10); d.ellipse((x-14,290,x+16,326),fill=BLK)
    d.polygon((230,400,350,370,470,400,440,440,350,420,260,440),fill=(70,45,30),outline=BLK)
    if mood=="smile": d.chord((290,430,410,500),0,180,fill=(120,20,30),outline=BLK,width=8)
    else: d.line((310,470,390,470),fill=BLK,width=10)
    im=L.resize((int(700*h/900),h),Image.LANCZOS); fr.alpha_composite(im,(int(cx-im.width/2),int(cy-h)))


from PIL import ImageFilter
NAVY2=(14,12,40); NPK=(255,60,170); NCY=(40,230,255); NYL=(255,235,70); NGR=(80,255,150)
def neon_text(fr,cx,y,txt,size,col=NPK,maxw=980):
    f=font(size)
    while font(size).getlength(txt)>maxw and size>24: size-=3
    f=font(size); w=f.getlength(txt)
    L=Image.new("RGBA",(W,int(size*1.9)),(0,0,0,0)); d=ImageDraw.Draw(L)
    d.text((cx-w/2,size*0.25),txt,font=f,fill=col+(255,),stroke_width=10,stroke_fill=col+(255,))
    g=L.filter(ImageFilter.GaussianBlur(14)); fr.alpha_composite(g,(0,int(y))); fr.alpha_composite(g,(0,int(y)))
    d2=ImageDraw.Draw(fr); d2.text((cx-w/2,y+size*0.25),txt,font=f,fill=(255,255,255),stroke_width=4,stroke_fill=col)
def neon_line(fr,pts,col,width=10):
    L=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(L); d.line(pts,fill=col+(255,),width=width+8)
    g=L.filter(ImageFilter.GaussianBlur(12)); fr.alpha_composite(g)
    d2=ImageDraw.Draw(fr); d2.line(pts,fill=(255,255,255),width=width//2+2); 
def nbg(fr,t):
    d=ImageDraw.Draw(fr); d.rectangle((0,0,W,H),fill=NAVY2)
    for k in range(8):
        x=(k*170+60); d.polygon([(x,H),(x+60,H-300-40*(k%3)),(x+170,H-300-40*(k%3)),(x+230,H)],fill=(28,22,70))
    for i in range(14):
        x=i*80; y=60+22*math.sin(i*0.9)
        c=[NPK,NCY,NYL,NGR][i%4]; r=12+3*math.sin(t*4+i); d.ellipse((x-r,y-r,x+r,y+r),fill=c)
    d.line([(i*80,60+22*math.sin(i*0.9)) for i in range(14)],fill=(80,70,120),width=3)
    return d
def zipper(fr,cx,cy,hgt,pos,s=1.0):
    d=ImageDraw.Draw(fr); w=int(110*s); top=cy-hgt//2
    d.rectangle((cx-w-60,top-30,cx-w+10,top+hgt+30),fill=(60,70,150),outline=BLK,width=8); d.rectangle((cx+w-10,top-30,cx+w+60,top+hgt+30),fill=(60,70,150),outline=BLK,width=8)
    sy=top+int(hgt*pos)
    for i,y in enumerate(range(top,top+hgt,46)):
        open_=y>sy; off=(36 if open_ else 0)+ (0 if open_ else 0)
        xl=cx-(w-10)-off*0.9; xr=cx+(w-10)+off*0.9
        yo=0 if open_ else (23 if i%2 else 0)
        d.rounded_rectangle((xl-14,y+yo,xl+60,y+yo+30),radius=8,fill=(230,230,240),outline=BLK,width=4)
        d.rounded_rectangle((xr-60,y+(0 if open_ else (23 if i%2==0 else 0)),xr+14,y+(0 if open_ else (23 if i%2==0 else 0))+30),radius=8,fill=(200,205,220),outline=BLK,width=4)
    d.polygon([(cx-60,sy-70),(cx+60,sy-70),(cx+40,sy+60),(cx-40,sy+60)],fill=YEL,outline=BLK); d.line((cx-60,sy-70,cx+60,sy-70,cx+40,sy+60,cx-40,sy+60,cx-60,sy-70),fill=BLK,width=8)
    d.ellipse((cx-22,sy+60,cx+22,sy+130),fill=(255,150,40),outline=BLK,width=6)
def rboot(fr,cx,cy,s,zip_=True):
    L=Image.new("RGBA",(int(600*s),int(700*s))); d=ImageDraw.Draw(L)
    def S(*v): return [x*s for x in v]
    d.polygon(S(150,40,380,40,400,480,560,540,570,660,100,660,110,480),fill=(250,200,40),outline=BLK); d.line(S(150,40,380,40,400,480,560,540,570,660,100,660,110,480,150,40),fill=BLK,width=int(12*s))
    d.rectangle(S(110,610,570,670),fill=(40,40,50),outline=BLK,width=int(8*s))
    if zip_:
        d.line(S(265,70,265,520),fill=BLK,width=int(10*s))
        for y in range(80,510,34): d.line(S(245,y,285,y),fill=(220,220,230),width=int(8*s))
        d.ellipse(S(250,60,280,100),fill=(255,120,40),outline=BLK,width=int(4*s))
    d.line(S(190,100,200,400),fill=(255,245,170),width=int(14*s))
    fr.alpha_composite(L,(int(cx-L.width/2),int(cy-L.height/2)))
def patent(fr,cx,cy,s):
    L=Image.new("RGBA",(int(560*s),int(720*s))); d=ImageDraw.Draw(L)
    d.rounded_rectangle((10*s,10*s,550*s,710*s),radius=16*s,fill=(250,240,210),outline=BLK,width=int(10*s))
    d.text((280*s-font(70*s).getlength("สิทธิบัตร")/2,40*s),"สิทธิบัตร",font=font(70*s),fill=BLK)
    for y in range(160,420,50): d.line((60*s,y*s,500*s,y*s),fill=(160,150,120),width=int(5*s))
    for x in range(120,460,50): d.rounded_rectangle((x*s,460*s,(x+34)*s,500*s),radius=6*s,fill=(180,180,195),outline=BLK,width=int(4*s)); d.rounded_rectangle(((x+8)*s,520*s,(x+42)*s,560*s),radius=6*s,fill=(150,150,170),outline=BLK,width=int(4*s))
    d.ellipse((380*s,580*s,520*s,700*s),fill=RED,outline=BLK,width=int(6*s))
    fr.alpha_composite(L,(int(cx-L.width/2),int(cy-L.height/2)))
def tire_sign(fr,cx,cy,s):
    L=Image.new("RGBA",(int(560*s),int(300*s))); d=ImageDraw.Draw(L)
    d.rounded_rectangle((10*s,10*s,550*s,290*s),radius=30*s,fill=(30,30,40),outline=NYL,width=int(12*s)); d.ellipse((40*s,60*s,230*s,250*s),fill=(60,60,70),outline=WHITE,width=int(8*s)); d.ellipse((90*s,110*s,180*s,200*s),fill=(190,195,210))
    d.text((260*s,100*s),"กู๊ดริช",font=font(80*s),fill=NYL,stroke_width=3,stroke_fill=RED)
    fr.alpha_composite(L,(int(cx-L.width/2),int(cy-L.height/2)))
def nlab(d,fr,x,y,txt,size=64,col=NCY):
    f=font(size); w=tw(d,txt,f); L=Image.new("RGBA",(int(w+60),int(size+50)),(0,0,0,0)); dd=ImageDraw.Draw(L)
    dd.rounded_rectangle((0,0,w+59,size+49),radius=20,fill=(10,8,30,230),outline=col+(255,),width=8); dd.text((30,14),txt,font=f,fill=WHITE)
    g=L.filter(ImageFilter.GaussianBlur(10)); fr.alpha_composite(g,(int(x),int(y))); fr.alpha_composite(L,(int(x),int(y))); return ImageDraw.Draw(fr)

def render(t):
    k=scene_at(t); a=T[k][0]-0.12; lt=t-a; sc=SC[k]
    fr=Image.new("RGBA",(W,H),WHITE); d=ImageDraw.Draw(fr)
    zoom=1.0; shake=(0,0); bob=0.04*abs(math.sin(t*6))
    if sc=="hook":
        d=nbg(fr,t); speedlines(d,540,900,t,col=(70,60,150),n=30)
        rboot(fr,790,1020,0.95,True)
        aon(fr,280,1550,1150,t,"shock",arm="cheek",squash=0.04*math.sin(t*18) if lt<0.6 else 0)
        sweat(d,110,740,t,1.5); sparkle(d,930,560,50,NYL)
        s=pop(lt,0.12,0.35)
        if s:
            d=ImageDraw.Draw(fr); d.rectangle((0,110,W,470),fill=(8,6,25))
            neon_text(fr,540,125,"ซิป เริ่มที่",int(130*min(s,1.1)),NPK); neon_text(fr,540,300,"รองเท้าบู๊ต?!",int(125*min(s,1.1)),NCY)
        zoom=1.0+0.12*max(0,1-lt/0.4); shake=(int(14*math.sin(t*70)) if lt<0.5 else 0, int(10*math.cos(t*60)) if lt<0.5 else 0)
    elif sc=="rewind":
        d.rectangle((0,0,W,H),fill=(40,40,60))
        for y in range(0,H,8): d.line((0,y,W,y),fill=(60,60,90),width=2)
        off=int((lt*2400)%H)
        for k2 in range(6): d.rectangle((0,(off+k2*330)%H,W,(off+k2*330)%H+18),fill=(255,255,255,90))
        cx,cy=540,760; d.ellipse((cx-230,cy-230,cx+230,cy+230),fill=WHITE,outline=BLK,width=14)
        for h in range(12): a2=h*math.pi/6; d.line((cx+190*math.cos(a2),cy+190*math.sin(a2),cx+215*math.cos(a2),cy+215*math.sin(a2)),fill=BLK,width=8)
        a2=-t*14; d.line((cx,cy,cx+170*math.cos(a2),cy+170*math.sin(a2)),fill=RED,width=14); a3=-t*3; d.line((cx,cy,cx+110*math.cos(a3),cy+110*math.sin(a3)),fill=BLK,width=18)
        for i in range(2): x=380+i*110; d.polygon([(x,1130),(x+110,1060),(x+110,1200)],fill=YEL,outline=BLK)
        text_c(d,540,1250,"ย้อนกลับไปก่อน…",90,fill=WHITE,stroke=8); shake=(int(8*math.sin(t*50)),0)
    elif sc=="what":
        d=nbg(fr,t); pos=0.5+0.4*math.sin(lt*2.2)
        zipper(fr,540,860,780,pos,1.0)
        d=nlab(d,fr,60,150,"แถบฟันสองข้าง",70,NPK)
        if pop(lt,1.0): d=nlab(d,fr,60,290,"เลื่อนปิดเปิดได้",70,NCY)
        aon(fr,220,1540,420,t,"happy",squash=bob)
    elif sc=="how":
        d=nbg(fr,t); pos=0.5+0.45*math.sin(lt*1.8)
        zipper(fr,540,860,780,pos,1.0)
        d=nlab(d,fr,60,150,"ดึงหัวซิป = ขบกัน" if math.cos(lt*1.8)>0 else "ดึงกลับ = แยกออก",64,NYL)
        aon(fr,220,1540,420,t,"smile",arm="point",squash=bob)
        if pop(lt,2.4): boom(fr,860,1250,"แน่น!",70,pop(lt,2.4),col=YEL,rot=8)
    elif sc=="daily":
        d=nbg(fr,t)
        aon(fr,380,1550,950,t,"happy",squash=bob)
        zipper(fr,840,1020,500,0.5+0.4*math.sin(t*3),0.55)
        for i,(x,y) in enumerate([(850,430),(960,640),(700,520)]):
            s=pop(lt,1.4+i*0.4)
            if s: neon_text(fr,x,y-80,"?",int(190*min(s,1.1)),NYL,maxw=200)
        d=nlab(d,fr,60,150,"รูดซิปทุกวัน",72,NGR)
    elif sc=="patent":
        d=nbg(fr,t); s=pop(lt,0.1,0.4); patent(fr,540,820,1.2*min(s,1.1) if s else 0.01)
        d=nlab(d,fr,60,150,"ร้อยกว่าปีก่อน",70,NPK)
        if pop(lt,1.0): d=nlab(d,fr,60,1300,"ในอเมริกา",70,NCY)
        aon(fr,880,1540,420,t,"smile",squash=bob)
    elif sc=="hard":
        d=nbg(fr,t); zipper(fr,540,860,700,0.45,1.0)
        for i,(x,y) in enumerate([(220,500),(860,640)]): sweat(d,x,y,t+i*0.3,1.4)
        if pop(lt,0.3): boom(fr,840,420,"ติด!",90,pop(lt,0.3),col=YEL,rot=8)
        d=nlab(d,fr,60,150,"ใช้ยาก",80,NPK)
        if pop(lt,0.8): d=nlab(d,fr,60,290,"ยังไม่ดัง",80,NCY)
        aon(fr,200,1540,400,t,"shock",squash=bob)
    elif sc=="engineer":
        d=nbg(fr,t); inventor(fr,340,1540,900,t)
        zipper(fr,820,1000,520,0.6+0.35*math.sin(t*2),0.7); sparkle(d,900,520,50,NYL); sparkle(d,700,680,36,WHITE)
        d=nlab(d,fr,60,150,"วิศวกร ซันด์เบค",66,NYL)
        if pop(lt,1.4): d=nlab(d,fr,60,290,"แข็งแรงขึ้น",70,NGR)
    elif sc=="boot":
        d=nbg(fr,t); burst_c=(60,40,120); speedlines(d,540,800,t,col=(80,70,160),n=30)
        tire_sign(fr,540,380,1.3); rboot(fr,300,1180,0.95,True); rboot(fr,780,1180,0.95,True)
        if pop(lt,1.6): boom(fr,540,820,"ซิป!",110,pop(lt,1.6),col=YEL,rot=-6)
        d=nlab(d,fr,60,150,"รองเท้าบู๊ตยาง",64,NPK) if False else d
    elif sc=="funny":
        d=nbg(fr,t); aon(fr,330,1560,1000,t,"think",arm="chin"); sweat(d,150,800,t,1.3)
        s=pop(lt,0.3,0.4)
        if s: d.rounded_rectangle((470,170,1040,700),radius=70,fill=WHITE,outline=BLK,width=10); d.polygon([(560,700),(600,820),(660,700)],fill=WHITE,outline=BLK)
        inventor(fr,755,700,360,t); 
        d=ImageDraw.Draw(fr); text_c(d,755,190,"คุณซิป?",72,fill=RED,stroke=0,maxw=480)
        if pop(lt,1.6): boom(fr,800,1050,"ผิด!",96,pop(lt,1.6),col=YEL,rot=-8)
    elif sc=="payoff":
        d=nbg(fr,t)
        rboot(fr,300,780,0.95,True); neon_text(fr,700,640,"รองเท้าบู๊ต",90,NPK,maxw=480)
        s=pop(lt,1.0)
        if s: neon_text(fr,700,820,"= ต้นกำเนิด",90,NCY,maxw=480); neon_text(fr,540,1000,"ชื่อ ซิป",150,NYL)
        boom(fr,880,330,"ปัง!",70,pop(lt,0.4),col=YEL,rot=-8)
        aon(fr,540,1560,420,t,"happy",squash=bob) if False else None
    elif sc=="cta":
        d=nbg(fr,t); burst(d,540,800,RED,(255,90,90),t)
        aon(fr,540,1450,900,t,"happy",arm="wave",squash=0.04*abs(math.sin(t*6)))
        s=pop(lt,0.2)
        if s:
            bw,bh=int(760*min(s,1.1)),int(170*min(s,1.1))
            d.rounded_rectangle((540-bw//2,330-bh//2,540+bw//2,330+bh//2),radius=bh//2,fill=WHITE,outline=BLK,width=10)
            text_c(d,540,330-int(62*min(s,1.1)),"กดติดตาม",int(96*min(s,1.1)),fill=RED,stroke=0)
        text_c(d,540,150,"บ่าวอ้น อินดี้",90,fill=YEL,stroke=10)
    fr.alpha_composite(HT)
    if zoom!=1.0 or shake!=(0,0):
        z=fr.resize((int(W*zoom),int(H*zoom))); ox=(z.width-W)//2+shake[0]; oy=(z.height-H)//2+shake[1]
        fr=Image.new("RGBA",(W,H),BLK); fr.alpha_composite(z,(-ox,-oy))
    d=ImageDraw.Draw(fr); subtitle(d,t); chrome(d,t)
    return fr.convert("RGB")

def sfx():
    ev=[]
    for i,(a,b,_) in enumerate(T):
        kind={"hook":"boom","rewind":"rewind","what":"pop","how":"pop","boot":"boom","payoff":"ding","cta":"ding","funny":"boom","engineer":"ding"}.get(SC[i],"whoosh")
        ev.append((max(0,a-0.1),kind))
    gens={"pop":"sine=f=900:d=0.12,afade=t=out:st=0.02:d=0.1,asetrate=44100*1.5,aresample=44100,volume=0.5",
          "whoosh":"anoisesrc=d=0.35:c=pink:a=0.5,highpass=f=800,afade=t=in:d=0.15,afade=t=out:st=0.15:d=0.2,volume=0.35",
          "ding":"sine=f=1568:d=0.7,afade=t=out:st=0.05:d=0.65,volume=0.35",
          "boom":"sine=f=70:d=0.5,afade=t=out:st=0.05:d=0.45,volume=0.9",
          "rewind":"anoisesrc=d=0.7:c=white:a=0.4,bandpass=f=2500,tremolo=f=18:d=0.9,afade=t=out:st=0.4:d=0.3,volume=0.4"}
    ins=["-i",f"{B}/voice7.mp3"]; fl=["[0]aresample=44100,aformat=channel_layouts=mono,volume=1.0[v]"]
    for j,(st,kind) in enumerate(ev):
        ins+=["-f","lavfi","-i",gens[kind]]; fl.append(f"[{j+1}]aformat=channel_layouts=mono,adelay={int(st*1000)}[s{j}]")
    fl.append("[v]"+"".join(f"[s{j}]" for j in range(len(ev)))+f"amix={len(ev)+1}:normalize=0,apad,atrim=0:{DUR:.2f},loudnorm=I=-14:TP=-1.5[out]")
    subprocess.run(["ffmpeg","-y","-loglevel","error"]+ins+["-filter_complex",";".join(fl),"-map","[out]","-ar","44100","-ac","2",f"{B}/mix7.wav"],check=True)

if __name__=="__main__":
    m=sys.argv[1]
    if m=="stills":
        ims=[render(float(x)).resize((270,480)) for x in sys.argv[2:]]
        sh=Image.new("RGB",(270*6,480*((len(ims)+5)//6)))
        for i,im in enumerate(ims): sh.paste(im,((i%6)*270,(i//6)*480))
        sh.save(f"{B}/sheet.jpg",quality=85)
    elif m=="video":
        N=int(DUR*FPS)
        p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i",f"{B}/mix7.wav",
            "-c:v","libx264","-preset","veryfast","-crf","21","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","-shortest","-movflags","+faststart",sys.argv[2]],stdin=subprocess.PIPE)
        for f in range(N): p.stdin.write(render(f/FPS).tobytes())
        p.stdin.close(); p.wait()
    elif m=="sfx": sfx()
