import math, subprocess, sys, os, json, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
# Long landscape video: "7 เรื่องลับของพลุ" — Top-7 COUNTDOWN style, New-Year's-Eve night-sky look:
# deep navy/violet sky, neon gold/pink/cyan accents, city skyline, live firework particles,
# digital countdown clock in the header that ticks from 23:52 to 00:00 over the video. Host บ่าวอ้น in a party hat.
W,H,FPS=1920,1080,25
FB="/usr/share/fonts/opentype/tlwg/Loma-Bold.otf"
_fc={}
def font(s):
    s=max(8,int(s))
    if s not in _fc: _fc[s]=ImageFont.truetype(FB,s,layout_engine=ImageFont.Layout.RAQM)
    return _fc[s]
B="/home/claude/build_fw"
WHITE=(255,255,255); BLK=(14,12,30); INK=(20,18,40)
NAVY=(12,16,48); VIO=(48,20,90); GOLD=(255,200,60); PINK=(255,70,160); CYAN=(60,230,255); RED=(240,60,70)
GREEN=(70,230,120); BLUE=(60,110,255); ORANGE=(255,140,40); YEL=(255,235,80); SKIN=(240,200,160); BAMBOO=(130,190,70)
TOPIC="7 เรื่องลับของพลุ"
RANK=[None,"#7 #6","#5 #4","#3","#2","#1",None]

TIMING=json.load(open(f"{B}/timing.json"))
DISP=[("คริสต์ศตวรรษที่เก้า","คริสต์ศตวรรษที่ 9"),("คริสต์ศตวรรษที่สิบสี่","คริสต์ศตวรรษที่ 14"),("คริสต์ศตวรรษที่สิบเจ็ด","คริสต์ศตวรรษที่ 17"),
 ("คริสต์ศตวรรษที่สิบเก้า","คริสต์ศตวรรษที่ 19"),("ศตวรรษที่เก้า","ศตวรรษที่ 9"),("ศตวรรษที่สิบเก้า","ศตวรรษที่ 19"),
 ("ปีเก้าร้อยหกสิบ ถึงหนึ่งพันสองร้อยเจ็ดสิบเก้า","ปี 960 ถึง 1279"),("ปีหนึ่งพันหนึ่งร้อยสิบ","ปี 1110"),("ปีหนึ่งพันสองร้อยแปดสิบ","ปี 1280"),
 ("ปีหนึ่งพันสองร้อยเก้าสิบสอง","ปี 1292"),("ทศวรรษหนึ่งพันแปดร้อยสามสิบ","ทศวรรษ 1830"),("ทศวรรษหนึ่งพันเจ็ดร้อยสามสิบ","ทศวรรษ 1730"),
 ("ปีหนึ่งพันแปดร้อยสี่สิบสาม","ปี 1843"),("ปีสองพันสี่","ปี 2004"),("หนึ่งพันหนึ่งร้อยดอก","1,100 ดอก"),("หนึ่งล้านห้าแสนคน","1.5 ล้านคน"),
 ("เกือบหนึ่งล้านคน","เกือบ 1 ล้านคน"),("เจ็ดสิบเปอร์เซ็นต์","70%"),("กว่าสองพันปี","กว่า 2,000 ปี"),("สองพันปีก่อน","2,000 ปีก่อน"),
 ("ไม่ถึงสองร้อยปี","ไม่ถึง 200 ปี"),("เกือบพันปีก่อน","เกือบ 1,000 ปีก่อน"),("สองทุ่ม","สองทุ่ม (20:00)"),
 ("สิบ เก้า แปด","10... 9... 8..."),("เจ็ดเรื่อง","7 เรื่อง"),("อันดับเจ็ด","อันดับ 7"),("อันดับหก","อันดับ 6"),("อันดับห้า","อันดับ 5"),
 ("อันดับสี่","อันดับ 4"),("อันดับสาม","อันดับ 3"),("อันดับสอง","อันดับ 2"),("อันดับหนึ่ง","อันดับ 1"),
 ("อันดับที่เจ็ด","อันดับที่ 7"),("อันดับที่หก","อันดับที่ 6"),("อันดับที่ห้า","อันดับที่ 5"),("อันดับที่สี่","อันดับที่ 4"),
 ("อันดับที่สาม","อันดับที่ 3"),("อันดับที่สอง","อันดับที่ 2"),("อันดับที่หนึ่ง","อันดับที่ 1")]
def disp(s):
    for a,b in DISP: s=s.replace(a,b)
    return " ".join(s.split())
for c in TIMING:
    for s in c["segs"]: s[2]=disp(s[2])
NCH=len(TIMING)
LEAD=0.4; GAP=0.5; TITLE=3.6; ENDPAD=3.5
blocks=[]; t=0.0; audio_offsets=[]
blocks.append(("pad",t,LEAD,0)); t+=LEAD
for i,c in enumerate(TIMING):
    if i>0: blocks.append(("title",t,GAP+TITLE,i)); t+=GAP+TITLE
    audio_offsets.append(t); blocks.append(("chap",t,c["dur"],i)); t+=c["dur"]
blocks.append(("end",t,ENDPAD,NCH-1)); t+=ENDPAD
TOTAL=t

def tw(d,s,f): return d.textlength(s,font=f)
def text_c(d,cx,y,s,size,fill=WHITE,stroke=0,sc=BLK,maxw=1700):
    f=font(size)
    while tw(d,s,f)>maxw and size>20: size-=2; f=font(size)
    w=tw(d,s,f); d.text((cx-w/2,y),s,font=f,fill=fill,stroke_width=stroke,stroke_fill=sc)
    return size
def ease(u): u=max(0,min(1,u)); return u*u*(3-2*u)
def pop(u):
    u=max(0,min(1,u)); return max(0.06,1+2.2*(u-1)**3+1.2*(u-1)**2) if u<1 else 1.0
def spr(w,h,fn):
    S=2; im=Image.new("RGBA",(w*S,h*S)); d=ImageDraw.Draw(im)
    fn(d,lambda *v:[x*S for x in v],S); return im.resize((w,h),Image.LANCZOS)
def put(fr,im,cx,cy,bob=0.0,t=0):
    y=cy+bob*math.sin(t*2.2); fr.paste(im,(int(cx-im.width/2),int(y-im.height/2)),im)
def wrap(d,txt,f,maxw):
    words=txt.split(" "); lines=[""]
    for w_ in words:
        t=(lines[-1]+" "+w_).strip()
        if tw(d,t,f)<=maxw: lines[-1]=t
        else: lines.append(w_)
    return lines

# ---------------- host บ่าวอ้น with party hat
def _host(d,s,S,mouth=0,arm=0,blink=False):  # 340x560
    o=40
    d.rounded_rectangle(s(70,280+o,270,510+o),radius=60*S,fill=(40,60,160),outline=BLK,width=6*S)
    for k in range(5): d.ellipse(s(95+k*35,330+o,107+k*35,342+o),fill=GOLD)
    d.text(s(128,380+o),"อ้น",font=font(50*S),fill=GOLD,stroke_width=3*S,stroke_fill=BLK)
    d.ellipse(s(50,40+o,290,280+o),fill=SKIN,outline=BLK,width=6*S)
    d.chord(s(46,20+o,294,180+o),180,360,fill=(40,40,55),outline=BLK,width=6*S)
    d.polygon(s(60,100+o,90,60+o,120,95+o,150,55+o,185,95+o,215,58+o,250,95+o,282,100+o,280,80+o,60,80+o),fill=(40,40,55))
    # party hat
    d.polygon(s(110,40+o,230,40+o,175,-38+o),fill=PINK,outline=BLK); d.line(s(130,15+o,215,15+o),fill=YEL,width=8*S)
    d.ellipse(s(160,-52+o,190,-22+o),fill=YEL,outline=BLK,width=3*S)
    for x in (125,215):
        if blink: d.line(s(x-18,150+o,x+18,150+o),fill=BLK,width=6*S)
        else: d.ellipse(s(x-18,128+o,x+18,172+o),fill=BLK); d.ellipse(s(x-8,134+o,x+3,147+o),fill=WHITE)
    d.ellipse(s(70,180+o,105,205+o),fill=(250,140,140)); d.ellipse(s(235,180+o,270,205+o),fill=(250,140,140))
    if mouth==0: d.arc(s(130,180+o,210,235+o),20,160,fill=BLK,width=7*S)
    elif mouth==1: d.chord(s(135,190+o,205,250+o),0,180,fill=(150,40,50),outline=BLK,width=5*S)
    else: d.ellipse(s(148,195+o,192,250+o),fill=(150,40,50),outline=BLK,width=5*S)
    d.line(s(85,330+o,40,420+o),fill=(40,60,160),width=34*S); d.ellipse(s(20,400+o,62,442+o),fill=SKIN,outline=BLK,width=4*S)
    # sparkler in left hand
    d.line(s(40,410+o,10,330+o),fill=(150,150,160),width=5*S)
    ex,ey=[(320,300+o),(330,240+o),(310,380+o)][arm]
    d.line(s(250,330+o,ex,ey),fill=(40,60,160),width=34*S); d.ellipse(s(ex-22,ey-22,ex+22,ey+22),fill=SKIN,outline=BLK,width=4*S)
HOST={}
for m in range(3):
    for a in range(3):
        for bl in (False,True): HOST[(m,a,bl)]=spr(340,560,lambda d,s,S,m=m,a=a,bl=bl:_host(d,s,S,m,a,bl))
def host(fr,d,gt,talking,arm=0,x=290,y=600,scale=1.0):
    m=[1,2,1,0][int(gt*9)%4] if talking else 0
    bl=(gt%3.7)<0.12
    im=HOST[(m,arm,bl)]
    if scale!=1.0: im=im.resize((int(im.width*scale),int(im.height*scale)),Image.BILINEAR)
    yy=y+4*math.sin(gt*2.0); put(fr,im,x,yy)
    # sparkler sparks (tip at sprite (10,370) -> frame)
    sx=x-im.width/2+10*scale; sy=yy-im.height/2+370*scale
    rr=random.Random(int(gt*25))
    for k in range(14):
        a=rr.uniform(0,2*math.pi); r=rr.uniform(4,40)*scale
        d.line((sx,sy,sx+r*math.cos(a),sy+r*math.sin(a)),fill=(255,230,150,220),width=2)
    d.ellipse((sx-6,sy-6,sx+6,sy+6),fill=(255,255,220))

# ---------------- fireworks particles
PALS=[(GOLD,YEL),(PINK,(255,170,220)),(CYAN,(200,250,255)),(GREEN,(190,255,200)),(RED,(255,170,150)),(BLUE,(170,190,255)),((200,120,255),(230,200,255))]
def firework(d,cx,cy,age,seed,size=1.0,col=None,alpha=1.0,trail=True):
    rr=random.Random(seed); c1,c2=col if col else PALS[seed%len(PALS)]
    if age<0: return
    rise=0.55
    if age<rise:
        if trail:
            u=age/rise; y=cy+(1-u)*320*size
            d.line((cx,y,cx,y+60*size),fill=(255,220,160,int(200*alpha)),width=4); d.ellipse((cx-5,y-5,cx+5,y+5),fill=(255,250,220,int(255*alpha)))
        return
    a2=age-rise; life=1.9
    if a2>life: return
    fade=(1-a2/life); n=int(36*min(1.4,size)+6)
    R=(1-math.exp(-a2*3.2))*230*size; g=60*a2*a2*size
    for k in range(n):
        ang=2*math.pi*k/n+rr.uniform(-0.05,0.05); sp=rr.uniform(0.75,1.0)
        x=cx+R*sp*math.cos(ang); y=cy+R*sp*math.sin(ang)+g
        x0=cx+R*sp*0.82*math.cos(ang); y0=cy+R*sp*0.82*math.sin(ang)+g*0.8
        al=int(255*fade*alpha); cc=c1 if k%2 else c2
        d.line((x0,y0,x,y),fill=cc+(al,),width=max(2,int(4*size)))
        rr2=max(2,4*size*fade+1); d.ellipse((x-rr2,y-rr2,x+rr2,y+rr2),fill=cc+(al,))
    if a2<0.18: rr3=60*size*(1-a2/0.18); d.ellipse((cx-rr3,cy-rr3,cx+rr3,cy+rr3),fill=(255,255,240,int(200*alpha)))
def sky_show(d,gt,x0,x1,y0,y1,rate=1.1,alpha=0.55,size=0.7,seed0=0):
    # deterministic schedule: one launch every 1/rate s
    k0=int((gt-2.6)*rate)
    for k in range(k0,int(gt*rate)+1):
        if k<0: continue
        rr=random.Random(k*7919+seed0); st=k/rate+rr.uniform(0,0.4)
        firework(d,rr.uniform(x0,x1),rr.uniform(y0,y1),gt-st,k+seed0,size*rr.uniform(0.7,1.2),alpha=alpha)

# ---------------- background
def make_bg():
    im=Image.new("RGB",(W,H)); d=ImageDraw.Draw(im,"RGBA")
    for y in range(H):
        u=y/H; d.line((0,y,W,y),fill=tuple(int(NAVY[k]*(1-u)+VIO[k]*u) for k in range(3)))
    rr=random.Random(3)
    for k in range(220):
        x=rr.randint(0,W); y=rr.randint(0,760); r=rr.choice((1,1,1,2,2,3)); d.ellipse((x-r,y-r,x+r,y+r),fill=(255,255,255,rr.randint(90,220)))
    # skyline
    x=0
    while x<W:
        w=rr.randint(60,150); h=rr.randint(90,300); d.rectangle((x,900-h,x+w,H),fill=(22,18,50))
        for wy in range(900-h+20,890,34):
            for wx in range(x+12,x+w-16,28):
                if rr.random()<0.35: d.rectangle((wx,wy,wx+12,wy+16),fill=(255,210,110,150))
        x+=w+rr.randint(0,20)
    d.rectangle((0,900,W,H),fill=(15,12,35))
    return im.convert("RGB")
BG=make_bg()

def clock_str(gt):
    # 23:52:00 -> 00:00:00 over the whole video
    secs=480*(1-min(1,gt/(TOTAL-ENDPAD)))
    if secs<=0: return "00:00:00"
    s=int(round(24*3600-secs)); return f"{s//3600:02d}:{(s//60)%60:02d}:{s%60:02d}"
def header(d,i,gt):
    rk=RANK[i] if i is not None else None
    lab="บทนำ" if i==0 else ("ทวนกันอีกที" if i==NCH-1 else f"อันดับ {rk}")
    f=font(44); w=tw(d,lab,f)
    d.rounded_rectangle((28,18,28+w+52,88),radius=35,fill=PINK,outline=WHITE,width=4); d.text((54,24),lab,font=f,fill=WHITE,stroke_width=2,stroke_fill=BLK)
    f2=font(40); w2=tw(d,TOPIC,f2); x0=28+w+52+22
    d.rounded_rectangle((x0,22,x0+w2+40,84),radius=30,fill=(10,10,30,200),outline=GOLD,width=3); d.text((x0+20,28),TOPIC,font=f2,fill=GOLD)
    # countdown clock
    cs=clock_str(gt); f3=font(44); w3=tw(d,cs,f3); tg="บ่าวอ้น อินดี้"; f4=font(42); w4=tw(d,tg,f4)
    xr=W-30; d.rounded_rectangle((xr-w4-66,16,xr,86),radius=35,fill=RED,outline=WHITE,width=4); d.text((xr-w4-33,24),tg,font=f4,fill=WHITE,stroke_width=2,stroke_fill=BLK)
    xc=xr-w4-66-24
    d.rounded_rectangle((xc-w3-40,20,xc,84),radius=12,fill=(0,0,0,220),outline=CYAN,width=3); d.text((xc-w3-20,26),cs,font=f3,fill=CYAN)
def subtitle(d,s):
    if not s: return
    size=48; f=font(size)
    if tw(d,s,f)<=1720:
        w=tw(d,s,f)
        d.rounded_rectangle(((W-w)/2-34,942,(W+w)/2+34,942+size+38),radius=18,fill=(8,6,24,235),outline=GOLD,width=3)
        d.text(((W-w)/2,950),s,font=f,fill=WHITE,stroke_width=3,stroke_fill=BLK); return
    sp=[k for k,c in enumerate(s) if c==" "]; mid=len(s)/2
    k=min(sp,key=lambda k:abs(k-mid)) if sp else len(s)//2
    L=[s[:k].strip(),s[k:].strip()]; size=44; f=font(size)
    while max(tw(d,x,f) for x in L)>1720 and size>30: size-=2; f=font(size)
    w=max(tw(d,x,f) for x in L)
    d.rounded_rectangle(((W-w)/2-30,922,(W+w)/2+30,922+2*size+56),radius=18,fill=(8,6,24,235),outline=GOLD,width=3)
    for j,x in enumerate(L):
        ww=tw(d,x,f); d.text(((W-ww)/2,930+j*(size+14)),x,font=f,fill=WHITE,stroke_width=3,stroke_fill=BLK)

# ---------------- content screen (neon frame)
SX0,SY0,SX1,SY1=560,118,1880,900
def screen(d,col=CYAN):
    d.rounded_rectangle((SX0+10,SY0+10,SX1+10,SY1+10),radius=30,fill=(0,0,0,90))
    d.rounded_rectangle((SX0,SY0,SX1,SY1),radius=30,fill=(10,10,34,200),outline=col,width=5)
CX=(SX0+SX1)//2
def cap(d,txt,y=150,size=70,col=GOLD,lt=9):
    k=pop(lt/0.35); text_c(d,CX,y,txt,int(size*k),fill=col,stroke=4,sc=BLK,maxw=SX1-SX0-80)
def card(d,cx,cy,w,h,txt,col=PINK,size=48,tc=WHITE):
    f=font(size); L=wrap(d,txt,f,w-40); h=max(h,len(L)*(size+12)+34)
    d.rounded_rectangle((cx-w/2,cy-h/2,cx+w/2,cy+h/2),radius=22,fill=col,outline=WHITE,width=4)
    f=font(size); L=wrap(d,txt,f,w-40); lh=size+12; y=cy-lh*len(L)/2
    for j,x in enumerate(L): ww=tw(d,x,f); d.text((cx-ww/2,y+j*lh),x,font=f,fill=tc,stroke_width=2,stroke_fill=BLK)

# ---------------- drawn objects (direct on frame draw)
def bamboo(d,cx,cy,h=300,ang=0.0,crack=0.0):
    ca,sa=math.cos(ang),math.sin(ang)
    def P(x,y): return (cx+x*ca-y*sa, cy+x*sa+y*ca)
    w=46
    d.polygon([P(-w/2,-h/2),P(w/2,-h/2),P(w/2,h/2),P(-w/2,h/2)],fill=BAMBOO,outline=BLK)
    for yy in range(int(-h/2)+60,int(h/2),90): d.line([P(-w/2,yy),P(w/2,yy)],fill=(70,120,40),width=6)
    if crack>0:
        for k in range(10):
            a=2*math.pi*k/10; r=crack*140
            d.line([P(0,0),(P(0,0)[0]+r*math.cos(a),P(0,0)[1]+r*math.sin(a))],fill=(255,220,120,int(255*(1-crack*0.6))),width=6)
def campfire(d,cx,cy,gt,s=1.0):
    for k in range(-2,3): d.line((cx+k*40*s-50*s,cy+20*s,cx+k*40*s+50*s,cy-10*s),fill=(110,70,40),width=int(18*s))
    for k in range(5):
        fl=40+30*math.sin(gt*8+k*1.7); x=cx+(k-2)*34*s
        d.polygon((x-30*s,cy,x+30*s,cy,x,cy-(110+fl)*s),fill=(255,120+20*k,40,230))
    d.polygon((cx-40*s,cy,cx+40*s,cy,cx,cy-120*s),fill=(255,230,120,240))
def arrow(d,cx,cy,s=1.0,col=GOLD):
    d.polygon((cx-60*s,cy-18*s,cx+10*s,cy-18*s,cx+10*s,cy-45*s,cx+65*s,cy,cx+10*s,cy+45*s,cx+10*s,cy+18*s,cx-60*s,cy+18*s),fill=col,outline=BLK)
def bang(d,cx,cy,txt,lt,col=YEL,r=150):
    k=pop(lt/0.3); pts=[]
    for j in range(28):
        a=math.pi*j/14+lt*0.3; rr=(r if j%2==0 else r*0.62)*k; pts.append((cx+rr*math.cos(a),cy+rr*math.sin(a)))
    d.polygon(pts,fill=col,outline=BLK); d.line(pts+[pts[0]],fill=BLK,width=5)
    text_c(d,cx,cy-int(56*k),txt,int(80*k),fill=RED,stroke=4,sc=WHITE)
def cracker(d,cx,cy,s=1.0,col=RED):
    d.rounded_rectangle((cx-22*s,cy-55*s,cx+22*s,cy+55*s),radius=8*s,fill=col,outline=BLK,width=3)
    d.rectangle((cx-22*s,cy-12*s,cx+22*s,cy+12*s),fill=GOLD); d.line((cx,cy-55*s,cx+8*s,cy-85*s),fill=(220,220,200),width=3)
def cracker_string(d,cx,y0,n,gt,popped=0):
    d.line((cx,y0-40,cx,y0+n*52),fill=(220,40,40),width=6)
    for k in range(n):
        y=y0+k*52; side=-1 if k%2 else 1
        if k>=n-popped:
            firework(d,cx+side*40,y,0.6+ (gt*3+k)%1.0,k,0.25,col=(GOLD,YEL),trail=False)
        else:
            d.rounded_rectangle((cx+side*12-14 if side>0 else cx-62,y-14,cx+62 if side>0 else cx-side*0-12,y+14),radius=6,fill=RED,outline=BLK,width=2)
def monster(d,cx,cy,gt,scared=False):  # "เหนียน" — friendly cartoon beast
    b=6*math.sin(gt*4)
    d.ellipse((cx-150,cy-110+b,cx+150,cy+150+b),fill=(80,170,150),outline=BLK,width=6)
    for k in range(5): d.polygon((cx-110+k*55,cy-90+b,cx-85+k*55,cy-170+b,cx-60+k*55,cy-90+b),fill=GOLD,outline=BLK)
    for x in (-55,55):
        d.ellipse((cx+x-34,cy-50+b,cx+x+34,cy+18+b),fill=WHITE,outline=BLK,width=4)
        d.ellipse((cx+x-12+(8 if scared else 0),cy-30+b,cx+x+12+(8 if scared else 0),cy+(-6)+b),fill=BLK)
    if scared: d.ellipse((cx-35,cy+50+b,cx+35,cy+110+b),fill=(120,30,40),outline=BLK,width=4)
    else:
        d.chord((cx-70,cy+30+b,cx+70,cy+110+b),0,180,fill=(120,30,40),outline=BLK,width=4)
        for x in (-40,30): d.polygon((cx+x,cy+70+b,cx+x+12,cy+92+b,cx+x+24,cy+70+b),fill=WHITE)
def flask(d,cx,cy,gt,col=GREEN):
    d.polygon((cx-30,cy-140,cx+30,cy-140,cx+30,cy-60,cx+110,cy+90,cx-110,cy+90,cx-30,cy-60),fill=(200,230,255,90),outline=WHITE)
    d.line((cx-30,cy-140,cx-30,cy-60,cx-110,cy+90,cx+110,cy+90,cx+30,cy-60,cx+30,cy-140),fill=WHITE,width=5)
    d.polygon((cx-70,cy+20,cx+70,cy+20,cx+105,cy+86,cx-105,cy+86),fill=col+(220,))
    for k in range(4):
        u=(gt*0.6+k/4)%1; d.ellipse((cx-20+20*math.sin(gt*2+k),cy-150-u*160-18,cx+20+20*math.sin(gt*2+k),cy-150-u*160+18),fill=(200,200,220,int(160*(1-u))))
def powder(d,cx,cy):
    d.polygon((cx-180,cy+60,cx+180,cy+60,cx+60,cy-60,cx-60,cy-60),fill=(40,40,45),outline=WHITE)
    rr=random.Random(5)
    for k in range(60): x=rr.uniform(cx-160,cx+160); y=rr.uniform(cy-40,cy+55); d.ellipse((x-3,y-3,x+3,y+3),fill=(90,90,95))
def scroll(d,cx,cy,w=420,h=300,lines=5,txt=None):
    d.rectangle((cx-w/2,cy-h/2,cx+w/2,cy+h/2),fill=(245,230,190),outline=BLK,width=5)
    for x in (cx-w/2,cx+w/2): d.ellipse((x-24,cy-h/2-20,x+24,cy+h/2+20),fill=(210,180,130),outline=BLK,width=4)
    if txt:
        f=font(52); L=wrap(d,txt,f,w-60)
        for j,x in enumerate(L): ww=tw(d,x,f); d.text((cx-ww/2,cy-len(L)*34+j*68),x,font=f,fill=(110,60,30))
    else:
        for k in range(lines): d.line((cx-w/2+40,cy-h/2+50+k*45,cx+w/2-40,cy-h/2+50+k*45),fill=(150,120,80),width=6)
def stall(d,cx,cy,gt):
    d.rectangle((cx-260,cy-40,cx+260,cy+160),fill=(150,95,50),outline=BLK,width=5)
    for k in range(8): d.polygon((cx-280+k*70,cy-130,cx-210+k*70,cy-130,cx-210+k*70,cy-40,cx-280+k*70,cy-40),fill=RED if k%2 else GOLD,outline=BLK)
    for k in range(4): cracker_string(d,cx-180+k*120,cy-20,3,gt)
def globe(d,cx,cy,r,gt):
    d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=(30,90,200),outline=WHITE,width=5)
    for k in range(-3,4):
        x=cx+r*math.sin(k*0.4+gt*0.3)
        if abs(k*0.4+gt*0.3)%(2*math.pi)<10: d.line((x,cy-r*math.cos(min(1.4,abs(k*0.4)))*0.98,x,cy+r*0.98*math.cos(min(1.4,abs(k*0.4)))),fill=(120,170,255),width=2)
    for k in (-0.5,0,0.5): y=cy+r*k; hw=math.sqrt(max(0,r*r-(r*k)**2)); d.line((cx-hw,y,cx+hw,y),fill=(120,170,255),width=2)
    rr=random.Random(1)
    for k in range(6):
        a=rr.uniform(0,6.28); rad=rr.uniform(0.2,0.8)*r; x=cx+rad*math.cos(a); y=cy+rad*math.sin(a)
        d.ellipse((x-60,y-30,x+60,y+30),fill=(80,190,110))
def clockface(d,cx,cy,r,hh,mm,label=None,col=GOLD):
    d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=WHITE,outline=col,width=10)
    for k in range(12):
        a=k*math.pi/6; d.line((cx+0.8*r*math.sin(a),cy-0.8*r*math.cos(a),cx+0.92*r*math.sin(a),cy-0.92*r*math.cos(a)),fill=BLK,width=6)
    am=mm/60*2*math.pi; ah=((hh%12)+mm/60)/12*2*math.pi
    d.line((cx,cy,cx+0.5*r*math.sin(ah),cy-0.5*r*math.cos(ah)),fill=BLK,width=12)
    d.line((cx,cy,cx+0.78*r*math.sin(am),cy-0.78*r*math.cos(am)),fill=RED,width=7); d.ellipse((cx-12,cy-12,cx+12,cy+12),fill=BLK)
    if label: card(d,cx,cy+r+60,max(260,len(label)*30),80,label,col=PINK,size=44)
def bridge(d,cx,cy,gt,fall=True):
    d.arc((cx-420,cy-200,cx+420,cy+260),190,350,fill=(160,170,190),width=22)
    d.line((cx-520,cy+40,cx+520,cy+40),fill=(160,170,190),width=18)
    for k in range(-6,7):
        x=cx+k*60; yt=cy+30-math.sqrt(max(0,1-(k*60/420)**2))*200+60
        if abs(k*60)<400: d.line((x,max(cy-140,yt),x,cy+40),fill=(140,150,170),width=4)
    for x in (cx-470,cx+470): d.rectangle((x-40,cy-60,x+40,cy+60),fill=(200,190,170),outline=BLK,width=3)
    if fall:
        rr=random.Random(int(gt*12))
        for k in range(70):
            x=cx-480+k*14; L=rr.uniform(80,200)
            d.line((x,cy+50,x+rr.uniform(-3,3),cy+50+L),fill=(255,220,120,rr.randint(140,255)),width=3)
    d.rectangle((cx-600,cy+250,cx+600,cy+300),fill=(20,40,90))
def pie(d,cx,cy,r,pct,col=RED,lab=""):
    d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=(60,60,90),outline=WHITE,width=4)
    d.pieslice((cx-r,cy-r,cx+r,cy+r),-90,-90+360*pct,fill=col,outline=WHITE,width=4)
    text_c(d,cx,cy-40,lab,80,fill=WHITE,stroke=4)
def thermo(d,cx,cy,lev,gt):
    d.rounded_rectangle((cx-28,cy-200,cx+28,cy+120),radius=28,fill=WHITE,outline=BLK,width=4); d.ellipse((cx-50,cy+90,cx+50,cy+190),fill=RED,outline=BLK,width=4)
    top=cy+110-lev*290; d.rectangle((cx-14,top,cx+14,cy+120),fill=RED)
def river(d,cx,cy,gt):
    d.rectangle((SX0+20,cy+80,SX1-20,SY1-20),fill=(25,40,100))
    for k in range(12):
        y=cy+110+k*14; x=SX0+40+((gt*60+k*97)%(SX1-SX0-120)); d.line((x,y,x+60,y),fill=(90,130,220),width=3)
    d.arc((cx-380,cy-20,cx+380,cy+220),200,340,fill=(170,90,60),width=26)
    for k in range(-4,5): d.line((cx+k*70,cy+40,cx+k*70,cy+110),fill=(140,70,40),width=10)
    d.line((cx-380,cy+62,cx+380,cy+62),fill=(170,90,60),width=14)
def duck_fw(d,cx,cy,gt,lt):
    d.rectangle((cx-320,cy+60,cx+320,cy+200),fill=(30,70,150))
    u=(lt%2.4)/2.4; x=cx-200+u*400; y=cy+60-math.sin(min(1,u*1.6)*math.pi)*220
    if u<0.62: d.ellipse((x-14,y-14,x+14,y+14),fill=GOLD,outline=WHITE); d.line((x,y,x-30,y+20),fill=(255,200,120),width=3)
    else:
        v=(u-0.62)/0.38
        for k in range(10):
            a=math.pi+math.pi*k/9; r=v*120; d.line((cx+50,cy+60,cx+50+r*math.cos(a),cy+60+r*math.sin(a)*0.8),fill=(200,230,255),width=4)
        text_c(d,cx+170,cy-110,"ก๊าบ ก๊าบ!",64,fill=YEL,stroke=4)
def person(d,cx,cy,col,cheer=0.0,s=1.0):
    d.rounded_rectangle((cx-40*s,cy-20*s,cx+40*s,cy+120*s),radius=26*s,fill=col,outline=BLK,width=3)
    d.ellipse((cx-38*s,cy-100*s,cx+38*s,cy-24*s),fill=SKIN,outline=BLK,width=3)
    ay=cy-40*s-cheer*50*s
    d.line((cx-34*s,cy,cx-70*s,ay),fill=col,width=int(18*s)); d.line((cx+34*s,cy,cx+70*s,ay),fill=col,width=int(18*s))
    d.ellipse((cx-14*s,cy-66*s,cx-4*s,cy-54*s),fill=BLK); d.ellipse((cx+4*s,cy-66*s,cx+14*s,cy-54*s),fill=BLK)
    d.chord((cx-16*s,cy-50*s,cx+16*s,cy-30*s),0,180,fill=(150,40,50))
def check(d,x,y,txt,lt,start):
    if lt<start: return
    k=pop((lt-start)/0.3)
    d.rounded_rectangle((x,y,x+840,y+100),radius=24,fill=(20,30,70),outline=GREEN,width=4)
    d.ellipse((x+20,y+18,x+84,y+82),fill=GREEN); d.line((x+34,y+50,x+48,y+66,x+72,y+34),fill=WHITE,width=8)
    f=font(int(46*k)); d.text((x+110,y+24),txt,font=f,fill=WHITE)

# ---------------- scenes
def visual(fr,d,sc,lt,gt,talking):
    kind=sc[0]
    showhost=kind not in ("big","titlefw")
    sky_show(d,gt,100,1820,160,560,rate=0.8,alpha=0.35,size=0.55)
    if kind=="big":   # full-width headline with fireworks
        sky_show(d,gt,300,1620,220,560,rate=1.6,alpha=0.9,size=0.9,seed0=99)
        y=260 if len(sc)<3 else 220
        k=pop(lt/0.4); text_c(d,960,y,sc[1],int(130*k),fill=GOLD,stroke=8)
        if len(sc)>2: text_c(d,960,y+190,sc[2],int(70*k),fill=WHITE,stroke=5)
        host(fr,d,gt,talking,1,960,680,0.62); return
    screen(d,sc[-1] if isinstance(sc[-1],tuple) else CYAN)
    if kind=="sky":
        sky_show(d,gt,SX0+150,SX1-150,SY0+200,SY0+480,rate=1.8,alpha=1.0,size=0.8,seed0=7); cap(d,sc[1],y=SY1-140,lt=lt)
    elif kind=="count":   # 10 9 8 ... boom
        n=10-int(lt/0.45)
        if n>=8: text_c(d,CX,300,str(n),int(300*pop((lt%0.45)/0.25)),fill=CYAN,stroke=8)
        else:
            sky_show(d,gt,SX0+150,SX1-150,SY0+200,SY0+460,rate=3,alpha=1,size=0.9,seed0=3); bang(d,CX,450,"ตูม!",lt-1.35,col=GOLD,r=170)
    elif kind=="q":   # question card + icon
        cap(d,sc[1],y=170,lt=lt); icon(d,sc[2],CX,580,lt,gt,1.7)
    elif kind=="hello":
        cap(d,"สวัสดีครับ!",y=200,size=110,lt=lt); sky_show(d,gt,SX0+200,SX1-200,SY0+300,SY0+520,rate=1.5,alpha=1,size=0.7,seed0=11)
        card(d,CX,700,700,110,"บ่าวอ้น อินดี้",col=RED,size=64)
    elif kind=="list7":   # the 7 ranks as stacked bars
        hi=sc[1]
        for j in range(7):
            n=7-j; y=SY0+60+j*104; u=ease((lt-0.12*j)/0.4)
            if u<=0: continue
            x0=SX0+80; x1=SX0+80+(SX1-SX0-160)*u
            on=(n==hi)
            d.rounded_rectangle((x0,y,x1,y+86),radius=20,fill=(PINK if on else (30,30,80)),outline=GOLD if on else (90,90,160),width=4)
            if u>0.5:
                d.text((x0+30,y+10),f"#{n}",font=font(60),fill=GOLD)
                d.text((x0+170,y+18),RECAP[n] if sc[2] else "? ? ? ? ?",font=font(48),fill=WHITE)
    elif kind=="clock":
        hh,mm=sc[1],sc[2]; mm2=mm+min(1,lt/3)*sc[3] if len(sc)>4 else mm
        clockface(d,CX,450,230,hh,mm2,sc[4] if len(sc)>4 else None)
    elif kind=="bamboo":
        campfire(d,CX,720,gt)
        if lt<1.2: bamboo(d,CX-300+lt*250,560-120*math.sin(lt/1.2*math.pi),240,lt*3)
        else:
            bamboo(d,CX,600,240,1.57,crack=min(1,(lt-1.2)*2) if sc[1] else 0)
            if sc[1]: bang(d,CX,380,"ปัง!",lt-1.4)
        cap(d,sc[2],y=SY1-130,size=60,lt=lt)
    elif kind=="heat":
        bamboo(d,CX,520,520,1.57)
        for k in range(8):
            u=(gt*0.8+k/8)%1; x=CX-200+k*55; d.ellipse((x-10,520-u*50-10,x+10,520-u*50+10),fill=(255,int(200-150*u),80))
        campfire(d,CX,760,gt,1.2); cap(d,"ร้อน > ขยายตัว > แตก!",y=SY0+40,size=64,lt=lt)
    elif kind=="word":   # big word + meaning
        k=pop(lt/0.35); text_c(d,CX,250,sc[1],int(150*k),fill=sc[3] if len(sc)>3 else GOLD,stroke=7)
        if lt>0.6: card(d,CX,620,900,130,sc[2],col=PINK,size=58)
    elif kind=="monster":
        monster(d,CX-180,520,gt,scared=sc[1])
        if sc[1]:
            for k in range(3): cracker(d,CX+260+k*90,560,1.2)
            bang(d,CX+350,330,"ปัง!",lt-0.5,r=120)
        card(d,CX-180,800,420,90,"เหนียน (ตำนาน)",col=(60,140,120),size=46)
    elif kind=="redcracker":
        cracker_string(d,CX-200,250,10,gt,popped=int(lt*3)%10); cracker_string(d,CX+200,250,10,gt,popped=int(lt*3+4)%10)
        cap(d,sc[1],y=SY0+30,size=62,lt=lt)
    elif kind=="flask":
        flask(d,CX-220,560,gt); card(d,CX+250,520,520,120,sc[1],col=(80,60,160),size=50)
    elif kind=="powder":
        powder(d,CX-240,640)
        if sc[2]: bang(d,CX-240,420,"ฟู่!",lt-0.4,col=ORANGE,r=130)
        card(d,CX+280,560,520,140,sc[1],col=(140,40,40),size=56)
    elif kind=="pin":   # map pin w/ place name
        x,y=CX,480; b=10*math.sin(gt*3)
        d.ellipse((x-70,y-190+b,x+70,y-50+b),fill=RED,outline=WHITE,width=5); d.polygon((x-56,y-90+b,x,y+20+b,x+56,y-90+b),fill=RED); d.ellipse((x-28,y-148+b,x+28,y-92+b),fill=WHITE)
        cap(d,sc[1],y=560,size=80,lt=lt); text_c(d,CX,680,sc[2],50,fill=WHITE)
    elif kind=="legend":
        d.rounded_rectangle((CX-420,260,CX+420,700),radius=30,fill=(60,40,20,220),outline=GOLD,width=6)
        text_c(d,CX,320,"ตำนาน",110,fill=GOLD,stroke=5); text_c(d,CX,470,"ไม่ใช่",80,fill=WHITE); text_c(d,CX,600,"ประวัติศาสตร์ที่ยืนยันได้",56,fill=WHITE)
    elif kind=="stall":
        stall(d,CX,560,gt); cap(d,sc[1],y=SY0+30,size=60,lt=lt)
    elif kind=="year":   # big year badge + label
        k=pop(lt/0.35); text_c(d,CX,250,sc[1],int(190*k),fill=CYAN,stroke=8)
        if lt>0.5: card(d,CX,640,1000,130,sc[2],col=(30,60,140),size=54)
    elif kind=="tube":   # bamboo -> paper tube
        bamboo(d,CX-320,520,300,0); arrow(d,CX,520,1.4); cracker(d,CX+320,520,2.6)
        cap(d,"ไม้ไผ่ > หลอดกระดาษ",y=SY0+30,size=64,lt=lt)
    elif kind=="route":  # China -> Syria -> Italy
        P=[(SX1-260,520,"จีน"),(CX,420,"ซีเรีย"),(SX0+260,330,"อิตาลี")]
        p=ease((lt-0.2)/2.5)*2
        for j in range(2):
            a=P[j]; b=P[j+1]; u=max(0,min(1,p-j))
            for q in range(int(u*20)):
                v=q/20; d.ellipse((a[0]+(b[0]-a[0])*v-6,a[1]+(b[1]-a[1])*v-6,a[0]+(b[0]-a[0])*v+6,a[1]+(b[1]-a[1])*v+6),fill=GOLD)
        for x,y,n in P:
            d.ellipse((x-22,y-22,x+22,y+22),fill=RED,outline=WHITE,width=4); card(d,x,y+80,240,76,n,col=(40,60,140),size=44)
        cap(d,sc[1],y=SY0+30,size=58,lt=lt)
    elif kind=="scroll":
        scroll(d,CX,500,560,360,txt=sc[1]);
        if len(sc)>2 and isinstance(sc[2],str): cap(d,sc[2],y=SY0+30,size=60,lt=lt)
    elif kind=="theater":
        d.rectangle((CX-420,380,CX+420,820),fill=(120,30,40),outline=GOLD,width=6)
        for x in (CX-420,CX+380): d.rectangle((x,380,x+40,820),fill=(170,40,60))
        for k in range(3): d.polygon((CX-250+k*250,820,CX-200+k*250,640,CX-150+k*250,820),fill=(90,90,110),outline=BLK)
        for k in range(3): firework(d,CX-200+k*250,560,(lt*0.9+k*0.4)%2.6,k+20,0.55)
        cap(d,"ฉากละคร + ดอกไม้ไฟ",y=SY0+30,size=62,lt=lt)
    elif kind=="mono":   # fireworks in orange/gold only
        for k in range(4): firework(d,SX0+250+k*300,420+(k%2)*60,(lt*0.9+k*0.6)%2.6,k,0.8,col=(ORANGE,GOLD) if sc[2] else PALS[k+1])
        cap(d,sc[1],y=SY1-140,size=64,lt=lt)
    elif kind=="elements":
        E=[("Sr","สตรอนเทียม",RED),("Ba","แบเรียม",GREEN),("Na","โซเดียม",YEL),("Cu","ทองแดง",BLUE)]
        show=sc[1]
        for j,(sym,nm,col) in enumerate(E):
            if j not in show: continue
            x=SX0+180+j*320; y=520; k=pop((lt-0.15*show.index(j))/0.35)
            firework(d,x,330,0.7+(lt*0.7+j*0.3)%1.6,j+40,0.5,col=(col,col),trail=False)
            d.rounded_rectangle((x-120*k,y-110*k,x+120*k,y+110*k),radius=20,fill=(20,20,50),outline=col,width=6)
            text_c(d,x,y-90*k,sym,int(110*k),fill=col,stroke=3); text_c(d,x,y+40*k,nm,int(40*k),fill=WHITE)
            card(d,x,y+180,280,70,["สีแดง","สีเขียว","สีเหลืองทอง","สีน้ำเงิน"][j],col=col,size=38,tc=BLK)
    elif kind=="blue":
        firework(d,CX+200,420,0.9+(lt*0.6)%1.5,7,1.1,col=(BLUE,(170,200,255)),trail=False)
        lev=0.5+0.45*math.sin(lt*1.6); thermo(d,CX-380,520,lev,gt)
        cap(d,sc[1],y=SY1-150,size=58,lt=lt)
    elif kind=="pro":
        firework(d,CX,400,0.8+(lt*0.6)%1.6,5,1.0,col=(BLUE,CYAN),trail=False); card(d,CX,740,700,110,"ฝีมือระดับเซียน!",col=(40,80,200),size=60)
    elif kind=="eq":   # word equation
        parts=sc[1]; n=len(parts); xs=[SX0+(SX1-SX0)*(j+0.5)/n for j in range(n)]
        for j,(top,bot,col) in enumerate(parts):
            if lt<0.35*j: continue
            k=pop((lt-0.35*j)/0.3); text_c(d,xs[j],380,top,int(96*k),fill=col,stroke=5,maxw=420)
            if bot: card(d,xs[j],600,360,90,bot,col=(40,40,100),size=42)
    elif kind=="river":
        river(d,CX,560,gt)
        for k in range(3): firework(d,CX-350+k*350,330,(lt*0.8+k*0.7)%2.6,k+60,0.7)
        if len(sc)>2 and sc[2]:
            for k in range(5): person(d,SX0+170+k*260,790,PALS[k][0],cheer=0.5+0.5*math.sin(gt*6+k),s=0.8)
            bang(d,CX,370,sc[2],lt-0.3,col=GOLD,r=130)
        cap(d,sc[1],y=SY0+30,size=56,lt=lt)
    elif kind=="rival":
        for j,(nm,col) in enumerate((("คางิยะ",CYAN),("ทามายะ",PINK))):
            x=CX-300+j*600; d.rounded_rectangle((x-220,320,x+220,720),radius=24,fill=(30,20,60),outline=col,width=6)
            text_c(d,x,360,nm,80,fill=col,stroke=4); firework(d,x,560,0.7+(lt*0.8+j*0.5)%1.7,j+70,0.6,col=(col,WHITE),trail=False)
        text_c(d,CX,470,"VS",110,fill=GOLD,stroke=6)
    elif kind=="fire":
        d.rectangle((CX-260,420,CX+260,760),fill=(120,80,50),outline=BLK,width=5); d.polygon((CX-300,420,CX,280,CX+300,420),fill=(90,50,30),outline=BLK)
        campfire(d,CX,560,gt,1.6); card(d,CX,820,600,90,sc[1],col=(140,40,40),size=48)
    elif kind=="crowd":
        for r_ in range(3):
            for k in range(8):
                x=SX0+120+k*150+(r_%2)*70; person(d,x,560+r_*110,PALS[(k+r_)%7][0],cheer=0.5+0.5*math.sin(gt*5+k+r_),s=0.7)
        sky_show(d,gt,SX0+200,SX1-200,SY0+80,SY0+260,rate=2,alpha=1,size=0.5,seed0=5); cap(d,sc[1],y=SY0+300,size=64,lt=lt)
    elif kind=="thaiword":
        k=pop(lt/0.35); text_c(d,CX,240,"ดอกไม้ไฟ",int(140*k),fill=GOLD,stroke=7); text_c(d,CX,450,"ดอกไม้เพลิง",int(120*k),fill=PINK,stroke=6)
        for j in range(5):  # little flowers
            x=SX0+180+j*240; y=750
            for p in range(6): a=p*math.pi/3+gt; d.ellipse((x+34*math.cos(a)-22,y+34*math.sin(a)-22,x+34*math.cos(a)+22,y+34*math.sin(a)+22),fill=PALS[j][0])
            d.ellipse((x-18,y-18,x+18,y+18),fill=YEL)
    elif kind=="stone":
        d.rounded_rectangle((CX-200,260,CX+200,820),radius=60,fill=(110,110,120),outline=BLK,width=6)
        for k in range(9): d.line((CX-150,320+k*52,CX+150,320+k*52),fill=(80,80,90),width=6)
        card(d,CX+420,420,300,100,"เล่นไฟ",col=ORANGE,size=60); card(d,CX-440,420,300,90,"สมัยสุโขทัย",col=(60,60,140),size=46)
    elif kind=="rename":
        card(d,CX-330,480,380,140,"เล่นไฟ",col=(90,90,120),size=70); arrow(d,CX,480,1.4); card(d,CX+330,480,440,140,"จุดดอกไม้ไฟ",col=ORANGE,size=62)
        cap(d,"อยุธยา > รัตนโกสินทร์",y=SY0+40,size=60,lt=lt)
    elif kind=="names":
        for j,nm in enumerate(("ไฟเป็ด","ไฟปลา","ไฟปลาช่อน")):
            if lt>0.3*j: card(d,SX0+230+j*430,480,360,140,nm,col=[ORANGE,CYAN,GREEN][j],size=64,tc=BLK)
        sky_show(d,gt,SX0+200,SX1-200,SY0+80,SY0+300,rate=1.4,alpha=1,size=0.5,seed0=21)
    elif kind=="duck":
        duck_fw(d,CX,560,gt,lt); cap(d,"ไฟเป็ด",y=SY0+40,size=80,lt=lt)
    elif kind=="rare":
        card(d,CX,330,780,120,"คนทำน้อยลง",col=(80,80,110),size=60); card(d,CX,520,780,120,"ความเสี่ยงสูง",col=RED,size=60)
        d.polygon((CX-70,760,CX+70,760,CX,640),fill=YEL,outline=BLK); text_c(d,CX,665,"!",80,fill=BLK)
    elif kind=="fests":
        for j,(nm,col) in enumerate((("ปีใหม่",GOLD),("สงกรานต์",CYAN),("ลอยกระทง",PINK))):
            x=SX0+230+j*430; firework(d,x,330,0.7+(lt*0.7+j*0.5)%1.6,j+80,0.55,col=(col,WHITE),trail=False)
            if lt>0.3*j: card(d,x,640,340,120,nm,col=col,size=56,tc=BLK)
    elif kind=="bloom":
        sky_show(d,gt,SX0+150,SX1-150,SY0+150,SY0+450,rate=1.2,alpha=1,size=1.0,seed0=31); cap(d,"ดอกไม้ที่บานแค่ไม่กี่วินาที",y=SY1-140,size=62,lt=lt)
    elif kind=="globe":
        globe(d,CX,500,300,gt); card(d,CX,850-40,700,80,sc[1],col=(40,60,140),size=44)
    elif kind=="zones":
        for j,(c_,h_,col) in enumerate((("ซิดนีย์",0,GOLD),("กรุงเทพฯ",20,CYAN))):
            x=CX-300+j*600; clockface(d,x,430,190,h_,0,None,col)
            card(d,x,700,380,90,c_,col=col,size=56,tc=BLK); text_c(d,x,780,f"{h_:02d}:00",64,fill=WHITE,stroke=3)
    elif kind=="dinner":
        d.ellipse((CX-460,560,CX-120,760),fill=WHITE,outline=BLK,width=5); d.ellipse((CX-400,590,CX-180,730),fill=(250,240,220))
        text_c(d,CX-290,350,"กรุงเทพฯ 20:00",56,fill=CYAN,stroke=3)
        firework(d,CX+330,420,0.8+(lt*0.7)%1.6,90,0.9,trail=False); text_c(d,CX+330,700,"ซิดนีย์ 00:00",56,fill=GOLD,stroke=3)
    elif kind=="harbour":
        sky_show(d,gt,SX0+200,SX1-200,SY0+90,SY0+260,rate=2.2,alpha=1,size=0.6,seed0=41); bridge(d,CX,560,gt,sc[1])
        cap(d,sc[2],y=SY1-120,size=54,lt=lt)
    elif kind=="pie":
        pie(d,CX-260,500,240,ease(lt/1.2)*sc[1],col=RED,lab=sc[2]); card(d,CX+360,500,480,180,sc[3],col=(140,40,40),size=52)
    elif kind=="boxes":
        for r_ in range(3):
            for k in range(5-r_):
                x=CX-300+k*150+r_*75; y=740-r_*120; d.rectangle((x-65,y-55,x+65,y+55),fill=(190,140,80),outline=BLK,width=4); cracker(d,x,y,0.5)
        firework(d,CX,260,0.7+(lt*0.7)%1.6,95,0.8,trail=False); cap(d,sc[1],y=SY0+30,size=60,lt=lt)
    elif kind=="air":
        d.rounded_rectangle((CX-90,620,CX+90,820),radius=20,fill=(150,160,180),outline=BLK,width=5); text_c(d,CX,690,"AIR",60,fill=BLK)
        u=(lt*0.9)%1.6
        if u<0.5: y=620-u*700; d.ellipse((CX-14,y-14,CX+14,y+14),fill=WHITE)
        else: firework(d,CX,270,0.55+(u-0.5)*1.2,97,0.8,trail=False)
        card(d,CX+460,700,360,90,"ปี 2004",col=PINK,size=52)
    elif kind=="safety":
        cap(d,"ดูพลุให้ปลอดภัย",y=SY0+30,size=66,lt=lt,col=GREEN)
        for j,tx in enumerate(sc[1]): check(d,CX-420,300+j*130,tx,lt,0.3+0.5*j)
    elif kind=="home":
        d.polygon((CX-200,560,CX,380,CX+200,560),fill=RED,outline=BLK); d.rectangle((CX-160,560,CX+160,800),fill=(240,220,180),outline=BLK,width=5)
        d.rectangle((CX-40,680,CX+40,800),fill=(140,90,50)); firework(d,CX-380,330,0.7+(lt*0.7)%1.6,99,0.6,trail=False); firework(d,CX+380,300,0.7+(lt*0.7+0.6)%1.6,98,0.6,trail=False)
        card(d,CX,860-30,640,80,"กลับบ้านอย่างปลอดภัย",col=GREEN,size=48,tc=BLK)
    elif kind=="journey":
        icons=["bamboo","powder","cracker","sky"]; xs=[SX0+170+j*330 for j in range(4)]
        for j,ic in enumerate(icons):
            if lt>0.4*j: icon(d,ic,xs[j],470,lt-0.4*j,gt,0.55)
            if j<3 and lt>0.4*j+0.2: arrow(d,xs[j]+165,470,0.8)
        cap(d,"2,000 ปีของดอกไม้ไฟ",y=SY1-150,size=62,lt=lt)
    elif kind=="lookup":
        for k in range(4): person(d,SX0+260+k*280,720,PALS[k][0],cheer=0.2,s=1.0)
        sky_show(d,gt,SX0+200,SX1-200,SY0+80,SY0+330,rate=1.6,alpha=1,size=0.7,seed0=51)
    elif kind=="hny":
        sky_show(d,gt,SX0+150,SX1-150,SY0+120,SY0+420,rate=2.5,alpha=1,size=0.8,seed0=61)
        k=pop(lt/0.4); text_c(d,CX,480,"สวัสดีปีใหม่",int(140*k),fill=GOLD,stroke=7)
    elif kind=="friends":
        for k in range(3): person(d,CX-300+k*300,660,PALS[k+2][0],cheer=0.3+0.3*math.sin(gt*3+k),s=1.1)
        card(d,CX,330,700,110,"เล่าให้เพื่อนฟัง!",col=PINK,size=60)
    elif kind=="subscribe":
        sky_show(d,gt,SX0+150,SX1-150,SY0+100,SY0+300,rate=1.5,alpha=1,size=0.6,seed0=71)
        k=pop(lt/0.4); d.rounded_rectangle((CX-360*k,420-70*k,CX+360*k,420+70*k),radius=30,fill=RED,outline=WHITE,width=6)
        text_c(d,CX,420-int(50*k),"กดติดตาม",int(90*k),fill=WHITE,stroke=4)
        text_c(d,CX,560,"บ่าวอ้น อินดี้",90,fill=GOLD,stroke=5)
    if showhost: host(fr,d,gt,talking,sc_arm(kind),290,620,0.95)
def sc_arm(kind): return 1 if kind in ("q","year","word","pin","eq","hello","subscribe") else (2 if kind in ("legend","rare","safety") else 0)
def icon(d,name,cx,cy,lt,gt,s=1.0):
    if name=="bamboo": bamboo(d,cx,cy,int(320*s),0.3)
    elif name=="blue": firework(d,cx,cy,0.8+(lt*0.6)%1.6,7,0.9*s,col=(BLUE,CYAN),trail=False)
    elif name=="jp": text_c(d,cx,cy-80,"ทามายะ!",int(110*s),fill=PINK,stroke=6)
    elif name=="th": text_c(d,cx,cy-80,"ดอกไม้ไฟ",int(120*s),fill=GOLD,stroke=6)
    elif name=="powder": powder(d,cx,cy+40)
    elif name=="cracker": cracker(d,cx,cy,2.0*s)
    elif name=="sky": firework(d,cx,cy-40,0.9+(lt*0.6)%1.5,3,0.7*s,trail=False)

RECAP={7:"ไม้ไผ่ระเบิด เป้าจู๋",6:"ดินปืน = ยาไฟ",5:"ประทัดหลอดกระดาษ สมัยซ่ง",4:"ดอกไม้ไฟสู่ยุโรป",3:"สีสันมาทีหลัง สีน้ำเงินยากสุด",2:"ฮานาบิ = ดอกไม้ไฟ",1:"พลุข้ามปีรอบโลก"}
PLAN=[
 [("big","ทุกคืนข้ามปี","ท้องฟ้าทั่วโลกสว่างไสว"),("count",),("q","พลุดอกแรกของโลก มาจากไหน?","sky"),("q","เริ่มจาก... ไม้ไผ่!?","bamboo"),
  ("q","ทำไมยุคแรกไม่มีสีน้ำเงิน?","blue"),("q","ทำไมต้องตะโกน ทามายะ?","jp"),("q","ทำไมเรียกว่า ดอกไม้ไฟ?","th"),("hello",),
  ("big","นับถอยหลังส่งท้ายปี","กับบ่าวอ้น"),("list7",0,False),("list7",7,False),("clock",23,55,5,"นับถอยหลังสู่เที่ยงคืน"),("big","เริ่มกันเลย!")],
 [("word","#7","พลุแรกของโลก ไม่ใช้ดินปืน",GOLD),("bamboo",False,"กว่า 2,000 ปีก่อน ในจีน"),("heat",),("bamboo",True,"ปล้องไม้ไผ่แตก!"),
  ("word","เป้าจู๋","= ไม้ไผ่ระเบิด"),("bamboo",True,"ไล่สัตว์ป่า ไล่สิ่งไม่ดี"),("monster",False),("monster",True),
  ("word","#6","ดินปืน เกิดแบบไม่ได้ตั้งใจ",CYAN),("flask","ตามหายาอายุวัฒนะ ศตวรรษที่ 9"),("flask","ผสมสารต่างๆ ..."),("powder","หั่วเย่า = ยาไฟ",True),
  ("powder","หายาอายุยืน แต่ได้ของอันตราย!",False),("tube",),("pin","หลิวหยาง","มณฑลหูหนาน • ตำนานหลี่เถียน"),("legend",)],
 [("word","#5","ประทัดขายที่ตลาด",GOLD),("year","960-1279","ราชวงศ์ซ่ง"),("tube",),("redcracker","พวงประทัด แบบตรุษจีน"),
  ("year","ปี 1110","บันทึกการแสดงดอกไม้ไฟขนาดใหญ่"),("sky","ของคู่งานเฉลิมฉลอง"),
  ("word","#4","ดอกไม้ไฟเดินทางสู่ยุโรป",PINK),("route","ผ่านเส้นทางการค้า"),("scroll","ฮะซัน อัลรัมมาห์ ~1280","ตำราจรวดและดอกไม้ไฟ"),
  ("scroll","มาร์โค โปโล ~1292 ?","เรื่องเล่า"),("legend",),("year","ศตวรรษที่ 14","ยุโรปผลิตดอกไม้ไฟเอง"),("theater",),
  ("year","ศตวรรษที่ 17","ดอกไม้ไฟฮิตทั่วยุโรป"),("mono","ย้อนไปดูพลุยุคนั้น...",True),("mono","ขาดอะไรไป?  สีสัน!",True)],
 [("word","#3","พลุสีสด เพิ่งมีไม่ถึง 200 ปี",CYAN),("mono","ยุคแรก: ส้ม ทอง ขาว",True),("mono","เหลืองและเขียว ยังไม่สด",True),
  ("year","ศตวรรษที่ 19","เคมีก้าวหน้า"),("year","ทศวรรษ 1830","ช่างอิตาลีผสมสีได้หลากหลาย"),("mono","พลุสมัยใหม่ ราคาถูกลง",False),
  ("elements",[]),("elements",[0,1]),("elements",[0,1,2,3]),("blue","สีน้ำเงิน ทำยากที่สุด"),("blue","ร้อนเกินนิดเดียว สีซีด!"),("pro",),
  ("sky","เสียง + แสง + สี ครบแล้ว"),("journey",)],
 [("word","#2","ญี่ปุ่น & ไทย ชื่อความหมายเดียวกัน",PINK),("eq",[("ฮานะ","ดอกไม้",PINK),("+","",WHITE),("บิ","ไฟ",ORANGE)]),
  ("eq",[("ฮานาบิ","ภาษาญี่ปุ่น",PINK),("=","",WHITE),("ดอกไม้ไฟ","ภาษาไทย",GOLD)]),("river","เทศกาลพลุแม่น้ำสุมิดะ โตเกียว",None),
  ("year","ทศวรรษ 1730","หลังทุพภิกขภัยครั้งใหญ่"),("river","งานรำลึกถึงผู้ที่จากไป",None),("rival",),("river","เสียงเชียร์ประจำงาน","ทามายะ!"),
  ("fire","สำนักทามายะ ไฟไหม้ ปี 1843"),("crowd","เกือบ 1 ล้านคน ต่อปี"),("thaiword",),("stone",),("rename",),("names",),("duck",),("rare",),("fests",),("bloom",)],
 [("word","#1","พลุข้ามปี ไล่จุดรอบโลก",GOLD),("globe","ปีใหม่มาถึงไม่พร้อมกัน"),("pin","ซิดนีย์","ออสเตรเลีย • หนึ่งในเมืองใหญ่แรกๆ ที่ข้ามปี"),("zones",),
  ("dinner",),("harbour",False,"ราว 1.5 ล้านคน รอบอ่าวซิดนีย์"),("harbour",True,"น้ำตกพลุ ~1,100 ดอก"),("q","พลุส่วนใหญ่มาจากไหน?","cracker"),
  ("boxes","จีน ผู้ผลิตและส่งออกรายใหญ่ที่สุด"),("pie",0.7,"70%","หลิวหยาง: ส่งออกราว 70% ของจีน"),("boxes","เมืองเดียวกับตำนานหลี่เถียน"),("air",),
  ("big","ดูพลุคืนข้ามปี","บ่าวอ้นขอฝาก"),("safety",["ดูจากจุดที่ผู้จัดเตรียมไว้","ยืนห่างจากจุดจุดพลุ","ดูแลเด็กๆ ให้ดี"]),
  ("safety",["ทำตามคำแนะนำบนกล่อง","ทำตามกฎหมายของพื้นที่"]),("home",)],
 [("big","ทวนกันอีกที!"),("list7",7,True),("list7",6,True),("list7",5,True),("list7",4,True),("list7",3,True),("list7",2,True),("list7",1,True),
  ("journey",),("lookup",),("hny",),("friends",),("subscribe",)],
]
for i,c in enumerate(TIMING): assert len(PLAN[i])==len(c["segs"]),(i,len(PLAN[i]),len(c["segs"]))

def find_block(gt):
    for b in blocks:
        if b[1]<=gt<b[1]+b[2]: return b
    return blocks[-1]
TCOL=[None,GOLD,PINK,CYAN,ORANGE,GREEN,GOLD]
def title_card(i,lt,gt):
    fr=BG.copy(); d=ImageDraw.Draw(fr,"RGBA")
    sky_show(d,gt,200,1720,180,600,rate=3.0,alpha=1.0,size=0.9,seed0=500+i)
    d.rectangle((0,0,W,H),fill=(0,0,0,60))
    name=TIMING[i]["name"]; col=TCOL[i]
    if i<NCH-1:
        rk=RANK[i]; rest=name.split(" ",4)[-1] if " และ " in name else name.split(" ",2)[-1]
        k=pop(lt/0.45)
        # digital rank display
        d.rounded_rectangle((960-380*k,160,960+380*k,160+370*k),radius=30,fill=(0,0,0,200),outline=col,width=8)
        text_c(d,960,180,"อันดับ",int(70*k),fill=WHITE)
        text_c(d,960,250,rk,int(190*k),fill=col,stroke=8,sc=BLK)
    else:
        rest="ทวนกันอีกที"; k=pop(lt/0.45); text_c(d,960,220,"สรุป",int(200*k),fill=col,stroke=8)
    if lt>0.5:
        u=ease((lt-0.5)/0.4); f=font(92); w=tw(d,rest,f)
        while w>1500: f=font(f.size-4); w=tw(d,rest,f)
        y=560+(1-u)*120
        d.rounded_rectangle((960-w/2-50,y,960+w/2+50,y+150),radius=40,fill=(10,10,40,230),outline=col,width=6); d.text((960-w/2,y+22),rest,font=f,fill=WHITE)
    u=ease((lt-0.2)/0.5)
    host(fr,d,gt,False,1,240,700+(1-u)*500,0.85)
    header(ImageDraw.Draw(fr,"RGBA"),i,gt)
    return fr.convert("RGB")

def render(gt):
    kind,bs,bd,i=find_block(gt)
    lt_block=gt-bs
    if kind=="title": return title_card(i,lt_block,gt)
    if kind=="pad":
        fr=BG.copy(); d=ImageDraw.Draw(fr,"RGBA"); visual(fr,d,PLAN[0][0],0,gt,False); header(ImageDraw.Draw(fr,"RGBA"),0,gt); return fr.convert("RGB")
    if kind=="end":
        fr=BG.copy(); d=ImageDraw.Draw(fr,"RGBA"); visual(fr,d,("subscribe",),lt_block+3,gt,False); header(ImageDraw.Draw(fr,"RGBA"),NCH-1,gt); return fr.convert("RGB")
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
    header(d,i,gt)
    sub=None
    for (sa,sb,s) in segs:
        if sa-0.15<=at<sb+0.1: sub=s
    if sub is None:
        prv=[s for (sa,sb,s) in segs if sb<=at]
        sub=prv[-1] if prv and at<segs[-1][1]+0.3 else None
    subtitle(d,sub)
    return fr.convert("RGB")

def build_audio():
    # soft "whoosh-pop" on each rank card
    subprocess.run(["ffmpeg","-y","-loglevel","error","-f","lavfi","-i","anoisesrc=d=0.5:c=pink:a=0.5","-af","highpass=f=800,afade=t=in:d=0.3,afade=t=out:st=0.3:d=0.2,volume=0.25","-ar","44100","-ac","1",f"{B}/pop.wav"],check=True)
    ins=[]; fl=[]
    for i in range(NCH): ins+=["-i",f"{B}/audio/st{i}.wav"]
    ins+=["-i",f"{B}/pop.wav"]; n=NCH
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
    # countdown-poster layout: giant neon "7" left inside a clock ring, stacked title right, fireworks top, host bottom-right
    im=BG.copy(); d=ImageDraw.Draw(im,"RGBA")
    for k,(x,y,s) in enumerate(((1250,250,1.2),(1700,180,0.9),(980,140,0.8),(1550,420,0.7))):
        firework(d,x,y,1.0,k+3,s,trail=False)
    d.ellipse((60,120,760,820),fill=(0,0,0,200),outline=CYAN,width=18)
    for k in range(12):
        a=k*math.pi/6; d.line((410+300*math.sin(a),470-300*math.cos(a),410+335*math.sin(a),470-335*math.cos(a)),fill=GOLD,width=12)
    text_c(d,410,150,"7",470,fill=GOLD,stroke=16,sc=PINK)
    text_c(d,1180,540,"เรื่องลับ",150,fill=WHITE,stroke=10,maxw=1000)
    text_c(d,1180,720,"ของพลุ!",190,fill=PINK,stroke=12,sc=WHITE,maxw=1000)
    d.rounded_rectangle((820,40,1460,150),radius=30,fill=RED,outline=WHITE,width=6); text_c(d,1140,52,"นับถอยหลังปีใหม่",68,fill=WHITE,stroke=3)
    tg="บ่าวอ้น อินดี้"; f=font(60); w=tw(d,tg,f)
    d.rounded_rectangle((60,940,60+w+90,1040),radius=50,fill=RED,outline=WHITE,width=6); d.text((105,952),tg,font=f,fill=WHITE,stroke_width=3,stroke_fill=BLK)
    hm=HOST[(2,1,False)].resize((300,494),Image.LANCZOS); put(im,hm,1770,820)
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
