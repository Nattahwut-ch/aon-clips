import math, subprocess, sys, os, json, random
from PIL import Image, ImageDraw, ImageFont
# Long landscape video: "ประวัติรถไฟไทย" — MAP + TIMELINE documentary, flat illustration.
# Look: vintage railway-poster — deep forest green, cream paper panels, signal-red/orange/mustard lines.
# Left: flat map of Thailand where railway lines grow chapter by chapter. Right: flat illustrated scene.
# Bottom: a rail timeline (พ.ศ.) with a tiny train moving to the current era. Title cards = Thai station signboards.
W,H,FPS=1920,1080,25
FB="/usr/share/fonts/opentype/tlwg/Loma-Bold.otf"
_fc={}
def font(s):
    s=max(8,int(s))
    if s not in _fc: _fc[s]=ImageFont.truetype(FB,s,layout_engine=ImageFont.Layout.RAQM)
    return _fc[s]
B="/home/claude/build_train"
WHITE=(255,255,255); BLK=(24,22,20); CREAM=(246,236,210); PAPER=(236,222,188)
GRN=(20,64,54); GRN2=(12,42,36); SAGE=(150,180,130); SAGE2=(120,155,105); SEA=(70,140,165)
RED=(206,52,40); ORANGE=(240,135,40); MUST=(232,184,52); BROWN=(120,80,45); GREY=(120,120,125)
BLUE=(50,90,170); SKIN=(240,200,160); NAVY=(30,40,80); PINK=(230,110,140)
TOPIC="ประวัติรถไฟไทย"

TIMING=json.load(open(f"{B}/timing.json"))
DISP={"ปีพุทธศักราช":"ปี พ.ศ. ","ร้อยสามสิบปี":"130 ปี","ร้อยห้าสิบปี":"150 ปี","ยี่สิบเอ็ดกิโลเมตร":" 21 กิโลเมตร","ห้าวัน":" 5 วัน",
 "หกชั่วโมง":" 6 ชั่วโมง","สองพันสี่ร้อยสามสิบหก":" 2436","สิบเอ็ดเมษายน":" 11 เมษายน","หนึ่งเมตร":" 1 เมตร","สองพันสี่ร้อยหกสิบเก้า":" 2469",
 "หกสิบปี":" 60 ปี","สองพันห้าร้อยสอง":" 2502","ถนนพระรามสี่":"ถนนพระราม 4","สองพันสี่ร้อยสามสิบห้า":" 2435","ยี่สิบหกมีนาคม":" 26 มีนาคม",
 "สองพันสี่ร้อยสี่สิบสาม":" 2443","สองพันสี่ร้อยสี่สิบสี่":" 2444","สองพันสี่ร้อยสี่สิบ":" 2440","ยี่สิบเอ็ดธันวาคม":" 21 ธันวาคม",
 "หนึ่งจุดสามกิโลเมตร":" 1.3 กิโลเมตร","สิบเอ็ดปี":" 11 ปี","หนึ่งมกราคม":" 1 มกราคม","สองพันสี่ร้อยหกสิบห้า":" 2465","สองพันสี่ร้อยหกสิบสี่":" 2464",
 "ยี่สิบห้ามิถุนายน":" 25 มิถุนายน","สองพันสี่ร้อยห้าสิบเก้า":" 2459","ร้อยปี":" 100 ปี","หนึ่งจุดสี่สามห้าเมตร":" 1.435 เมตร",
 "สองพันสี่ร้อยหกสิบสาม":" 2463","สิบปี":" 10 ปี","สองพันสี่ร้อยเจ็ดสิบเอ็ด":" 2471","สองพันสี่ร้อยเจ็ดสิบ":" 2470","สองคันแรก":" 2 คันแรก",
 "หนึ่งกรกฎาคม":" 1 กรกฎาคม","สองพันสี่ร้อยเก้าสิบสี่":" 2494","สองพันห้าร้อยสาม":" 2503","สามร้อยหกคัน":" 306 คัน","สองพันห้าร้อยยี่สิบแปด":" 2528",
 "เจ็ดคัน":" 7 คัน","สองสิงหาคม":" 2 สิงหาคม","สองพันห้าร้อยหกสิบสี่":" 2564","ยี่สิบหกชานชาลา":" 26 ชานชาลา","หกร้อยเมตร":" 600 เมตร",
 "สิบเก้ามกราคม":" 19 มกราคม","สองพันห้าร้อยหกสิบหก":" 2566","ห้าสิบสองขบวน":" 52 ขบวน","แปดเที่ยว":" 8 เที่ยว"}
def disp(s):
    for a in sorted(DISP,key=len,reverse=True): s=s.replace(a," "+DISP[a].strip()+" " if a!="ปีพุทธศักราช" else "ปี พ.ศ. ")
    s=s.replace(" ,",",")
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
def text_c(d,cx,y,s,size,fill=BLK,stroke=0,sc=WHITE,maxw=1700):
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
def put(fr,im,cx,cy):
    fr.paste(im,(int(cx-im.width/2),int(cy-im.height/2)),im)
def wrap(d,txt,f,maxw):
    words=txt.split(" "); lines=[""]
    for w_ in words:
        t_=(lines[-1]+" "+w_).strip()
        if tw(d,t_,f)<=maxw: lines[-1]=t_
        else: lines.append(w_)
    return lines

# ---------------- host บ่าวอ้น as a train conductor
def _host(d,s,S,mouth=0,arm=0,blink=False):  # 340x560
    o=40
    d.rounded_rectangle(s(70,280+o,270,510+o),radius=60*S,fill=NAVY,outline=BLK,width=6*S)
    for k in range(3): d.ellipse(s(162,320+o+k*45,178,336+o+k*45),fill=MUST)
    d.text(s(100,300+o),"อ้น",font=font(44*S),fill=MUST,stroke_width=3*S,stroke_fill=BLK)
    d.ellipse(s(50,40+o,290,280+o),fill=SKIN,outline=BLK,width=6*S)
    # conductor cap
    d.rounded_rectangle(s(70,10+o,270,90+o),radius=18*S,fill=NAVY,outline=BLK,width=6*S)
    d.chord(s(55,70+o,285,120+o),180,360,fill=BLK)
    d.rectangle(s(120,30+o,220,60+o),fill=MUST,outline=BLK,width=3*S)
    d.text(s(135,28+o),"รฟ",font=font(28*S),fill=NAVY)
    for x in (125,215):
        if blink: d.line(s(x-18,150+o,x+18,150+o),fill=BLK,width=6*S)
        else: d.ellipse(s(x-18,128+o,x+18,172+o),fill=BLK); d.ellipse(s(x-8,134+o,x+3,147+o),fill=WHITE)
    d.ellipse(s(70,180+o,105,205+o),fill=(250,150,140)); d.ellipse(s(235,180+o,270,205+o),fill=(250,150,140))
    if mouth==0: d.arc(s(130,180+o,210,235+o),20,160,fill=BLK,width=7*S)
    elif mouth==1: d.chord(s(135,190+o,205,250+o),0,180,fill=(150,40,50),outline=BLK,width=5*S)
    else: d.ellipse(s(148,195+o,192,250+o),fill=(150,40,50),outline=BLK,width=5*S)
    d.line(s(85,330+o,45,430+o),fill=NAVY,width=34*S); d.ellipse(s(24,410+o,66,452+o),fill=SKIN,outline=BLK,width=4*S)
    ex,ey=[(310,420+o),(330,240+o),(320,330+o)][arm]
    d.line(s(250,330+o,ex,ey),fill=NAVY,width=34*S); d.ellipse(s(ex-22,ey-22,ex+22,ey+22),fill=SKIN,outline=BLK,width=4*S)
    if arm==1:  # raised hand holds a flag
        d.line(s(ex,ey,ex,ey-120),fill=BROWN,width=6*S); d.polygon(s(ex,ey-120,ex+70,ey-95,ex,ey-70),fill=RED,outline=BLK)
HOST={}
for m in range(3):
    for a in range(3):
        for bl in (False,True): HOST[(m,a,bl)]=spr(340,560,lambda d,s,S,m=m,a=a,bl=bl:_host(d,s,S,m,a,bl))
_hs={}
def host(fr,gt,talking,arm=0,x=1790,y=690,scale=0.42):
    m=[1,2,1,0][int(gt*9)%4] if talking else 0
    bl=(gt%3.7)<0.12
    key=(m,arm,bl,scale)
    if key not in _hs:
        im=HOST[(m,arm,bl)]; _hs[key]=im.resize((int(im.width*scale),int(im.height*scale)),Image.BILINEAR) if scale!=1 else im
    put(fr,_hs[key],x,y+3*math.sin(gt*2.0))

# ---------------- background
def make_bg():
    im=Image.new("RGB",(W,H)); d=ImageDraw.Draw(im,"RGBA")
    for y in range(H):
        u=y/H; d.line((0,y,W,y),fill=tuple(int(GRN[k]*(1-u)+GRN2[k]*u) for k in range(3)))
    # faint diagonal sleepers pattern
    for x in range(-400,W,60): d.line((x,H,x+400,0),fill=(255,255,255,8),width=14)
    return im.convert("RGB")
BG=make_bg()

# ---------------- map of Thailand
OUT=[(99.9,20.4),(100.5,20.2),(100.6,19.5),(101.2,19.4),(101.1,18.4),(101.6,17.8),(102.1,18.2),(102.7,17.9),(103.3,18.4),(104.0,18.0),(104.7,17.4),
 (104.8,16.4),(105.6,15.7),(105.5,14.9),(105.0,14.3),(104.3,14.4),(103.0,14.3),(102.5,13.6),(102.3,13.0),(102.6,12.2),(102.9,11.7),(102.4,12.0),
 (101.8,12.6),(100.9,12.7),(100.9,13.5),(100.5,13.5),(100.0,13.4),(100.1,12.6),(99.9,11.8),(99.4,10.9),(99.2,10.3),(99.3,9.3),(99.9,9.3),(100.4,8.5),
 (100.4,7.5),(101.0,6.9),(101.6,6.8),(102.1,6.2),(101.8,5.8),(101.1,6.2),(100.8,6.4),(100.3,6.6),(100.1,6.5),(99.7,6.9),(99.5,7.3),(98.7,8.0),(98.3,8.3),
 (98.3,9.2),(98.6,10.0),(98.8,10.7),(99.2,11.1),(99.6,11.9),(99.2,12.3),(99.1,13.2),(98.5,13.6),(98.2,14.9),(98.6,15.4),(98.6,16.2),(97.9,16.9),
 (97.4,18.5),(97.8,18.6),(98.0,19.7),(98.9,19.8),(99.5,20.2)]
MX0,MY0,MX1,MY1=40,110,590,845   # map panel
SC=47.0
def P(lon,lat):
    cx=(MX0+MX1)/2; return (cx+(lon-101.5)*SC, MY0+22+(20.6-lat)*SC)
CITY={"กรุงเทพ":(100.52,13.75),"ปากน้ำ":(100.60,13.56),"อยุธยา":(100.57,14.36),"โคราช":(102.10,14.97),"ลพบุรี":(100.65,14.80),
 "พิษณุโลก":(100.26,16.82),"อุตรดิตถ์":(100.10,17.62),"ลำปาง":(99.50,18.29),"ขุนตาน":(99.27,18.45),"เชียงใหม่":(98.99,18.79),
 "ธนบุรี":(100.40,13.72),"เพชรบุรี":(99.95,13.10),"หัวหิน":(99.95,12.57),"สุราษฎร์":(99.30,9.10),"หาดใหญ่":(100.47,7.00),
 "ปาดังเบซาร์":(100.32,6.72),"สุไหงโก-ลก":(101.97,6.05),"อุบล":(104.85,15.24),"ขอนแก่น":(102.83,16.43),"หนองคาย":(102.75,17.87),
 "อรัญ":(102.50,13.69),"ฉะเชิงเทรา":(101.07,13.69),"แม่กลอง":(100.00,13.41),"มหาชัย":(100.27,13.55)}
LINES={"paknam":(["กรุงเทพ","ปากน้ำ"],RED),
 "ayut":(["กรุงเทพ","อยุธยา"],ORANGE),"korat":(["อยุธยา","โคราช"],ORANGE),
 "north1":(["อยุธยา","ลพบุรี"],MUST),"north2":(["ลพบุรี","พิษณุโลก","อุตรดิตถ์","ลำปาง","ขุนตาน"],MUST),"north3":(["ขุนตาน","เชียงใหม่"],MUST),
 "south":(["ธนบุรี","เพชรบุรี","หัวหิน","สุราษฎร์","หาดใหญ่","ปาดังเบซาร์"],(230,90,120)),"south2":(["หาดใหญ่","สุไหงโก-ลก"],(230,90,120)),
 "bridge":(["ธนบุรี","กรุงเทพ"],WHITE),
 "ne":(["โคราช","อุบล"],ORANGE),"ne2":(["โคราช","ขอนแก่น","หนองคาย"],ORANGE),"east":(["กรุงเทพ","ฉะเชิงเทรา","อรัญ"],(90,170,230)),
 "mk":(["ธนบุรี","มหาชัย","แม่กลอง"],(90,170,230))}
ALL=list(LINES)
def polyline_part(pts,u):
    if u>=1: return pts
    L=[math.dist(pts[k],pts[k+1]) for k in range(len(pts)-1)]; tot=sum(L); goal=tot*max(0,u); out=[pts[0]]
    for k,l in enumerate(L):
        if goal>=l: out.append(pts[k+1]); goal-=l
        else:
            a,b=pts[k],pts[k+1]; f=goal/l if l else 0; out.append((a[0]+(b[0]-a[0])*f,a[1]+(b[1]-a[1])*f)); break
    return out
_mapbase=None
def map_base():
    global _mapbase
    if _mapbase: return _mapbase
    im=Image.new("RGBA",(W,H)); d=ImageDraw.Draw(im,"RGBA")
    d.rounded_rectangle((MX0+8,MY0+8,MX1+8,MY1+8),radius=24,fill=(0,0,0,70))
    d.rounded_rectangle((MX0,MY0,MX1,MY1),radius=24,fill=SEA,outline=CREAM,width=6)
    for k in range(6): d.arc((MX0+300+k*8,MY0+560+k*10,MX0+520,MY0+720),200,300,fill=(255,255,255,40),width=3)
    pts=[P(*p) for p in OUT]
    d.polygon([(x+6,y+6) for x,y in pts],fill=(0,0,0,60))
    d.polygon(pts,fill=SAGE,outline=CREAM); d.line(pts+[pts[0]],fill=CREAM,width=4)
    # chao phraya river
    rv=[P(100.1,17.6),P(100.2,16.0),P(100.1,15.2),P(100.55,14.35),P(100.5,13.9),P(100.55,13.5)]
    d.line(rv,fill=(90,160,190),width=5,joint="curve")
    d.text((MX0+24,MY1-52),"แผนที่เส้นทาง",font=font(30),fill=CREAM)
    _mapbase=im; return im
def draw_map(fr,d,st,gt,lt):
    fr.paste(map_base(),(0,0),map_base())
    have=st.get("lines",[]); grow=st.get("grow"); gu=ease(lt/2.2) if grow else 1
    for key in ALL:
        if key not in have and key!=grow: continue
        names,col=LINES[key]; pts=[P(*CITY[n]) for n in names]
        if key==grow: pts=polyline_part(pts,gu)
        if len(pts)<2: continue
        d.line(pts,fill=BLK,width=11,joint="curve"); d.line(pts,fill=col,width=7,joint="curve")
        # cross ties
        for k in range(len(pts)-1):
            a,b=pts[k],pts[k+1]; L=math.dist(a,b); n=int(L/14)
            for j in range(1,n):
                f=j/n; x=a[0]+(b[0]-a[0])*f; y=a[1]+(b[1]-a[1])*f; dx=(b[1]-a[1])/L*5; dy=-(b[0]-a[0])/L*5
                d.line((x-dx,y-dy,x+dx,y+dy),fill=BLK,width=2)
        if key==grow and gu<1:
            x,y=pts[-1]; d.ellipse((x-11,y-11,x+11,y+11),fill=WHITE,outline=BLK,width=3)
    for n in st.get("cities",[]):
        x,y=P(*CITY[n]); d.ellipse((x-7,y-7,x+7,y+7),fill=WHITE,outline=BLK,width=3)
        f=font(26); w=tw(d,n,f)
        lx=x+12 if x<MX1-w-30 else x-12-w
        d.text((lx,y-16),n,font=f,fill=WHITE,stroke_width=3,stroke_fill=BLK)
    pin=st.get("pin")
    if pin:
        x,y=P(*CITY[pin]); b=8*abs(math.sin(gt*3))
        d.ellipse((x-20,y-20,x+20,y+20),outline=RED,width=4)
        d.polygon((x,y-6-b,x-20,y-40-b,x+20,y-40-b),fill=RED,outline=BLK); d.ellipse((x-22,y-66-b,x+22,y-22-b),fill=RED,outline=BLK,width=3)
        d.ellipse((x-8,y-52-b,x+8,y-36-b),fill=WHITE)

# ---------------- timeline at the bottom
TY=884; TX0,TX1=70,1850
YEARS=[2436,2440,2443,2459,2465,2471,2494,2528,2564,2566]
def ty_x(y): return TX0+(TX1-TX0)*(y-2430)/(2570-2430)
CH_YEAR=[2436,2436,2443,2459,2471,2566,2566]
def timeline(d,i,gt,lt):
    d.line((TX0,TY-6,TX1,TY-6),fill=CREAM,width=4); d.line((TX0,TY+6,TX1,TY+6),fill=CREAM,width=4)
    for x in range(TX0,TX1,26): d.line((x,TY-10,x,TY+10),fill=(200,190,160),width=3)
    f=font(22)
    for y in YEARS:
        x=ty_x(y); d.ellipse((x-6,TY-6,x+6,TY+6),fill=MUST,outline=BLK)
        s=str(y); w=tw(d,s,f)
        if y in (2440,2564): continue
        d.text((x-w/2,TY-42),s,font=f,fill=CREAM)
    prev=CH_YEAR[i-1] if i>0 else 2430
    yy=prev+(CH_YEAR[i]-prev)*ease(lt/3.0) if i is not None else 2430
    x=ty_x(yy)
    d.rounded_rectangle((x-34,TY-22,x+20,TY+4),radius=6,fill=RED,outline=BLK,width=2)
    d.rectangle((x+4,TY-34,x+14,TY-22),fill=BLK); d.rectangle((x-30,TY-18,x-12,TY-8),fill=CREAM)
    for wx in (-24,-4,14): d.ellipse((x+wx-6,TY-2,x+wx+6,TY+10),fill=BLK)
    for k in range(3):
        u=(gt*0.8+k/3)%1; d.ellipse((x+9-20*u-8-6*u,TY-44-30*u-8-6*u,x+9-20*u+8+6*u,TY-44-30*u+8+6*u),fill=(255,255,255,int(150*(1-u))))

def header(d,i,gt):
    lab="บทนำ" if i==0 else ("ปลายทาง" if i==NCH-1 else f"สถานีที่ {i}")
    f=font(42); w=tw(d,lab,f)
    d.rectangle((28,20,28+w+56,88),fill=WHITE,outline=BLK,width=5); d.rectangle((36,28,20+w+56,80),outline=BLK,width=2)
    d.text((56,26),lab,font=f,fill=BLK)
    f2=font(40); w2=tw(d,TOPIC,f2); x0=28+w+56+20
    d.rounded_rectangle((x0,24,x0+w2+40,84),radius=12,fill=GRN2,outline=MUST,width=3); d.text((x0+20,30),TOPIC,font=f2,fill=MUST)
    tg="บ่าวอ้น อินดี้"; f4=font(42); w4=tw(d,tg,f4); xr=W-30
    d.rounded_rectangle((xr-w4-66,18,xr,88),radius=35,fill=RED,outline=CREAM,width=4); d.text((xr-w4-33,26),tg,font=f4,fill=WHITE,stroke_width=2,stroke_fill=BLK)
def subtitle(d,s):
    if not s: return
    size=48; f=font(size)
    if tw(d,s,f)<=1720:
        w=tw(d,s,f)
        d.rounded_rectangle(((W-w)/2-34,940,(W+w)/2+34,940+size+38),radius=14,fill=(250,244,226,245),outline=BLK,width=4)
        d.text(((W-w)/2,948),s,font=f,fill=BLK); return
    sp=[k for k,c in enumerate(s) if c==" "]; mid=len(s)/2
    k=min(sp,key=lambda k:abs(k-mid)) if sp else len(s)//2
    L=[s[:k].strip(),s[k:].strip()]; size=44; f=font(size)
    while max(tw(d,x,f) for x in L)>1720 and size>30: size-=2; f=font(size)
    w=max(tw(d,x,f) for x in L)
    d.rounded_rectangle(((W-w)/2-30,920,(W+w)/2+30,920+2*size+52),radius=14,fill=(250,244,226,245),outline=BLK,width=4)
    for j,x in enumerate(L):
        ww=tw(d,x,f); d.text(((W-ww)/2,928+j*(size+12)),x,font=f,fill=BLK)

# ---------------- right scene panel (cream paper)
SX0,SY0,SX1,SY1=620,110,1880,845
CX=(SX0+SX1)//2-50
def panel(d):
    d.rounded_rectangle((SX0+8,SY0+8,SX1+8,SY1+8),radius=24,fill=(0,0,0,70))
    d.rounded_rectangle((SX0,SY0,SX1,SY1),radius=24,fill=CREAM,outline=BLK,width=5)
    d.rounded_rectangle((SX0+12,SY0+12,SX1-12,SY1-12),radius=18,outline=(200,180,140),width=2)
def cap(d,txt,y=140,size=66,col=RED,lt=9):
    k=pop(lt/0.35); text_c(d,CX,y,txt,int(size*k),fill=col,maxw=SX1-SX0-260)
def card(d,cx,cy,w,h,txt,col=GRN,size=46,tc=WHITE):
    f=font(size); L=wrap(d,txt,f,w-40); h=max(h,len(L)*(size+12)+34)
    d.rounded_rectangle((cx-w/2+6,cy-h/2+6,cx+w/2+6,cy+h/2+6),radius=16,fill=(0,0,0,50))
    d.rounded_rectangle((cx-w/2,cy-h/2,cx+w/2,cy+h/2),radius=16,fill=col,outline=BLK,width=4)
    lh=size+12; y=cy-lh*len(L)/2
    for j,x in enumerate(L): ww=tw(d,x,f); d.text((cx-ww/2,y+j*lh+2),x,font=f,fill=tc)
def ground(d,y=700):
    d.rectangle((SX0+14,y,SX1-14,SY1-14),fill=(205,190,150))
def rails(d,y,x0=SX0+14,x1=SX1-14,off=0.0):
    for x in range(int(x0)-40+int(off)%40,int(x1),40):
        if x>=x0: d.rectangle((x,y-6,x+18,y+14),fill=BROWN)
    d.line((x0,y,x1,y),fill=GREY,width=6); d.line((x0,y+8,x1,y+8),fill=(90,90,95),width=3)
def smoke(d,x,y,gt,n=6,col=(230,230,230)):
    for k in range(n):
        u=(gt*0.7+k/n)%1; r=16+40*u
        d.ellipse((x-60*u-r,y-140*u-r,x-60*u+r,y-140*u+r),fill=col+(int(200*(1-u)),))
def steam_loco(d,x,y,s=1.0,col=BLK,gt=0,puff=True):
    # x,y = front-bottom (rail level)
    X=lambda v:x-v*s; Y=lambda v:y-v*s
    d.rectangle((X(230),Y(150),X(120),Y(40)),fill=col,outline=BLK)      # cab
    d.rectangle((X(215),Y(135),X(170),Y(95)),fill=MUST)
    d.rounded_rectangle((X(125),Y(110),X(5),Y(40)),radius=int(30*s),fill=col,outline=BLK)   # boiler
    d.rectangle((X(45),Y(160),X(20),Y(110)),fill=col)                 # chimney
    d.rectangle((X(55),Y(170),X(10),Y(155)),fill=col)
    d.polygon((X(0),Y(40),X(-30),Y(0),X(0),Y(0)),fill=RED)             # cow catcher
    d.rectangle((X(230),Y(42),X(5),Y(30)),fill=RED)
    for k,wx in enumerate((200,145,85,35)):
        r=(30 if k<3 else 20)*s; cx_=X(wx); cy_=Y(0)-r+2
        d.ellipse((cx_-r,cy_-r,cx_+r,cy_+r),fill=(60,60,60),outline=BLK,width=3)
        a=gt*6; d.line((cx_,cy_,cx_+r*0.8*math.cos(a),cy_+r*0.8*math.sin(a)),fill=MUST,width=3)
    if puff: smoke(d,X(32),Y(175),gt)
def carriage(d,x,y,s=1.0,col=(150,60,40),roof=BROWN):
    X=lambda v:x-v*s; Y=lambda v:y-v*s
    d.rounded_rectangle((X(250),Y(140),X(10),Y(30)),radius=int(12*s),fill=col,outline=BLK,width=3)
    d.rectangle((X(255),Y(150),X(5),Y(135)),fill=roof,outline=BLK)
    for k in range(5): d.rectangle((X(235-k*45),Y(120),X(205-k*45),Y(80)),fill=(250,235,180),outline=BLK)
    for wx in (220,40):
        r=18*s; d.ellipse((X(wx)-r,Y(0)-2*r,X(wx)+r,Y(0)),fill=(60,60,60),outline=BLK,width=2)
def diesel(d,x,y,s=1.0,col=ORANGE):
    X=lambda v:x-v*s; Y=lambda v:y-v*s
    d.polygon((X(280),Y(150),X(40),Y(150),X(0),Y(110),X(0),Y(30),X(280),Y(30)),fill=col,outline=BLK)
    d.polygon((X(38),Y(140),X(8),Y(110),X(38),Y(110)),fill=(180,220,240),outline=BLK)
    d.rectangle((X(280),Y(80),X(0),Y(66)),fill=CREAM)
    d.rectangle((X(250),Y(130),X(200),Y(95)),fill=(180,220,240),outline=BLK)
    for wx in (240,200,80,40):
        r=17*s; d.ellipse((X(wx)-r,Y(0)-2*r,X(wx)+r,Y(0)),fill=(60,60,60),outline=BLK,width=2)
def emu(d,x,y,s=1.0,col=RED,body=WHITE):
    X=lambda v:x-v*s; Y=lambda v:y-v*s
    d.polygon((X(320),Y(140),X(50),Y(140),X(0),Y(80),X(0),Y(20),X(320),Y(20)),fill=body,outline=BLK)
    d.polygon((X(48),Y(132),X(8),Y(84),X(48),Y(84)),fill=(60,70,90))
    d.rectangle((X(320),Y(60),X(0),Y(44)),fill=col)
    for k in range(4): d.rounded_rectangle((X(300-k*60),Y(120),X(260-k*60),Y(80)),radius=6,fill=(60,70,90))
    for wx in (280,60): r=14*s; d.ellipse((X(wx)-r,Y(0)-2*r+6,X(wx)+r,Y(0)+6),fill=(60,60,60))
def train_run(d,kind,gt,lt,y=690,speed=260,s=1.0,cars=2):
    span=(SX1-SX0)+900*s; x=SX0-200+((lt*speed)%span)
    if kind=="steam":
        steam_loco(d,x,y,s,gt=gt)
        for k in range(cars): carriage(d,x-250*s-k*262*s,y,s)
    elif kind=="diesel":
        diesel(d,x,y,s)
        for k in range(cars): carriage(d,x-290*s-k*262*s,y,s,col=(60,90,150))
    elif kind=="emu":
        emu(d,x,y,s)
        for k in range(cars): emu(d,x-330*s-k*330*s,y,s)
    elif kind=="paknam":
        steam_loco(d,x,y,s*0.8,col=(40,70,60),gt=gt)
        for k in range(cars): carriage(d,x-200*s-k*210*s,y,s*0.8,col=(90,120,80))
def clip_panel(fr,draw_fn):
    # draw into a layer then mask to the panel interior
    lay=Image.new("RGBA",(W,H)); ld=ImageDraw.Draw(lay,"RGBA"); draw_fn(ld)
    m=Image.new("L",(W,H),0); ImageDraw.Draw(m).rounded_rectangle((SX0+6,SY0+6,SX1-6,SY1-6),radius=20,fill=255)
    fr.paste(lay,(0,0),Image.composite(lay.getchannel("A"),Image.new("L",(W,H),0),m))

def hills(d,y=700,col=SAGE2):
    d.polygon((SX0+14,y,SX0+200,y-160,SX0+420,y-40,SX0+620,y-220,SX0+900,y-60,SX0+1100,y-180,SX1-14,y-70,SX1-14,y),fill=col)
def sun(d,x,y,gt):
    d.ellipse((x-60,y-60,x+60,y+60),fill=MUST)
    for k in range(12):
        a=k*math.pi/6+gt*0.2; d.line((x+75*math.cos(a),y+75*math.sin(a),x+95*math.cos(a),y+95*math.sin(a)),fill=MUST,width=6)
def boat(d,x,y,gt):
    b=6*math.sin(gt*2)
    d.polygon((x-160,y+b,x+160,y+b,x+120,y+50+b,x-120,y+50+b),fill=BROWN,outline=BLK)
    d.rectangle((x-60,y-70+b,x+60,y+b),fill=(200,160,90),outline=BLK)
    d.arc((x-70,y-110+b,x+70,y-30+b),180,360,fill=BLK,width=4)
def water(d,y,gt):
    d.rectangle((SX0+14,y,SX1-14,SY1-14),fill=SEA)
    for k in range(8):
        for j in range(5):
            x=SX0+60+k*150+30*math.sin(gt+j); yy=y+30+j*30; d.arc((x,yy,x+60,yy+20),200,340,fill=(220,240,250),width=3)
def oxcart(d,x,y,gt):
    d.ellipse((x-150,y-110,x-30,y-30),fill=(140,110,90),outline=BLK,width=3)   # ox body
    d.ellipse((x-190,y-130,x-130,y-80),fill=(140,110,90),outline=BLK,width=3)
    for lx in (-140,-50): d.line((x+lx,y-40,x+lx+6*math.sin(gt*4),y),fill=BLK,width=8)
    d.rectangle((x-20,y-150,x+200,y-60),fill=(190,140,80),outline=BLK,width=3)
    d.arc((x-20,y-230,x+200,y-90),180,360,fill=BROWN,width=14)
    r=55; d.ellipse((x+90-r,y-r-10,x+90+r,y+r-10),outline=BROWN,width=10)
    a=gt*1.5
    for k in range(6): d.line((x+90,y-10,x+90+r*math.cos(a+k*1.05),y-10+r*math.sin(a+k*1.05)),fill=BROWN,width=4)
def elephant(d,x,y):
    d.ellipse((x-120,y-160,x+80,y-40),fill=(150,150,160),outline=BLK,width=3)
    d.ellipse((x+40,y-190,x+150,y-90),fill=(150,150,160),outline=BLK,width=3)
    d.line((x+140,y-120,x+170,y-30),fill=(150,150,160),width=22)
    for lx in (-90,-40,20,60): d.rectangle((x+lx,y-60,x+lx+30,y),fill=(150,150,160),outline=BLK)
    d.ellipse((x+95,y-160,x+110,y-145),fill=BLK)
def walker(d,x,y,gt,col=BLUE):
    sw=20*math.sin(gt*5)
    d.ellipse((x-22,y-170,x+22,y-126),fill=SKIN,outline=BLK,width=3)
    d.line((x,y-126,x,y-60),fill=col,width=18)
    d.line((x,y-60,x-sw,y),fill=BLK,width=10); d.line((x,y-60,x+sw,y),fill=BLK,width=10)
    d.line((x,y-110,x+sw,y-70),fill=col,width=10)
def person(d,x,y,col,hat=None,s=1.0,label=None):
    d.ellipse((x-40*s,y-200*s,x+40*s,y-120*s),fill=SKIN,outline=BLK,width=3)
    d.rounded_rectangle((x-55*s,y-120*s,x+55*s,y),radius=int(20*s),fill=col,outline=BLK,width=3)
    if hat=="captain": d.rectangle((x-45*s,y-225*s,x+45*s,y-195*s),fill=WHITE,outline=BLK,width=3); d.rectangle((x-55*s,y-200*s,x+55*s,y-192*s),fill=BLK)
    if hat=="helmet": d.chord((x-48*s,y-230*s,x+48*s,y-150*s),180,360,fill=MUST,outline=BLK,width=3)
    d.ellipse((x-18*s,y-170*s,x-8*s,y-160*s),fill=BLK); d.ellipse((x+8*s,y-170*s,x+18*s,y-160*s),fill=BLK)
    d.arc((x-15*s,y-160*s,x+15*s,y-138*s),20,160,fill=BLK,width=3)
    if label: card(d,x,y+50,300,70,label,col=GRN,size=36)
def ticket(d,cx,cy,lines,col=MUST,w=720,h=320):
    d.rounded_rectangle((cx-w/2+8,cy-h/2+8,cx+w/2+8,cy+h/2+8),radius=20,fill=(0,0,0,60))
    d.rounded_rectangle((cx-w/2,cy-h/2,cx+w/2,cy+h/2),radius=20,fill=col,outline=BLK,width=5)
    for k in range(9): d.ellipse((cx+w/2-150-8,cy-h/2+20+k*32,cx+w/2-150+8,cy-h/2+36+k*32),fill=CREAM)
    for j,(s,sz) in enumerate(lines): text_c(d,cx-70,cy-h/2+30+sum(l[1]+20 for l in lines[:j]),s,sz,fill=BLK,maxw=w-220)
    d.text((cx+w/2-120,cy-30),"No.",font=font(30),fill=BLK); d.text((cx+w/2-125,cy+5),"2436",font=font(34),fill=RED)
def stamp(d,cx,cy,txt,lt,col=RED,r=150,sub=None):
    k=pop(lt/0.3); a=-0.15
    d.ellipse((cx-r*k,cy-r*k,cx+r*k,cy+r*k),outline=col,width=int(10*k)+1)
    d.ellipse((cx-(r-18)*k,cy-(r-18)*k,cx+(r-18)*k,cy+(r-18)*k),outline=col,width=int(4*k)+1)
    text_c(d,cx,cy-int(70*k),txt,int(110*k),fill=col)
    if sub: text_c(d,cx,cy+int(50*k),sub,int(54*k),fill=col,maxw=int(2*r*k)-30)
def calendar(d,cx,cy,day,month,year,lt):
    k=pop(lt/0.35); w=340*k; h=380*k
    d.rectangle((cx-w/2+8,cy-h/2+8,cx+w/2+8,cy+h/2+8),fill=(0,0,0,60))
    d.rectangle((cx-w/2,cy-h/2,cx+w/2,cy+h/2),fill=WHITE,outline=BLK,width=5)
    d.rectangle((cx-w/2,cy-h/2,cx+w/2,cy-h/2+90*k),fill=RED,outline=BLK,width=5)
    text_c(d,cx,cy-h/2+14*k,month,int(52*k),fill=WHITE)
    text_c(d,cx,cy-h/2+100*k,day,int(170*k),fill=BLK)
    text_c(d,cx,cy+h/2-70*k,year,int(46*k),fill=GRN)
def bars(d,items,lt,x0=SX0+140,y0=260,maxv=None,unit=""):
    maxv=maxv or max(v for _,v,_ in items)
    for j,(lab,v,col) in enumerate(items):
        y=y0+j*170; u=ease((lt-0.3*j)/0.9)
        d.text((x0,y),lab,font=font(48),fill=BLK)
        L=(SX1-x0-380)*v/maxv*u
        d.rounded_rectangle((x0,y+64,x0+max(12,L),y+134),radius=12,fill=col,outline=BLK,width=3)
        if u>0.2: d.text((x0+max(12,L)+20,y+66),f"{int(v*u)}{unit}",font=font(56),fill=col)
def check(d,x,y,txt,lt,start,col=GRN):
    u=ease((lt-start)/0.35)
    if u<=0: return
    d.rounded_rectangle((x,y,x+60,y+60),radius=10,fill=WHITE,outline=BLK,width=4)
    d.line((x+12,y+30,x+26,y+46,x+50,y+12),fill=col,width=8)
    d.text((x+80+(1-u)*60,y+2),txt,font=font(44),fill=BLK)
def mountain(d,cx,y,gt,lt,tunnel=True):
    d.polygon((cx-520,y,cx-120,y-420,cx+60,y-300,cx+200,y-440,cx+560,y),fill=(110,140,95),outline=BLK)
    d.polygon((cx-120,y-420,cx-60,y-360,cx-170,y-360),fill=WHITE)
    if tunnel:
        d.chord((cx-80,y-150,cx+80,y+10),180,360,fill=BLK); d.rectangle((cx-80,y-70,cx+80,y),fill=BLK)
        d.arc((cx-96,y-166,cx+96,y+26),180,360,fill=(150,140,120),width=16)
def huaLamphong(d,cx,y,gt):
    # flat drawing of an arched Neo-Renaissance station front
    d.rectangle((cx-520,y-300,cx+520,y),fill=(236,214,170),outline=BLK,width=4)
    d.rectangle((cx-520,y-330,cx+520,y-300),fill=(210,180,130),outline=BLK,width=4)
    d.chord((cx-300,y-560,cx+300,y-80),180,360,fill=(220,195,150),outline=BLK,width=5)
    d.chord((cx-220,y-480,cx+220,y-160),180,360,fill=(130,170,200),outline=BLK,width=4)
    for k in range(9):
        a=math.pi+math.pi*(k+0.5)/9; d.line((cx,y-320,cx+220*math.cos(a),y-320+160*math.sin(a)),fill=BLK,width=3)
    cols=[(230,90,80),(240,190,70),(90,160,110),(90,130,200)]
    for k in range(8):
        a0=180+k*22.5; d.pieslice((cx-200,y-460,cx+200,y-180),a0,a0+22.5,fill=cols[k%4]+(150,))
    d.ellipse((cx-45,y-470,cx+45,y-380),fill=WHITE,outline=BLK,width=4)
    tt=gt*0.3; d.line((cx,y-425,cx+30*math.sin(tt),y-425-30*math.cos(tt)),fill=BLK,width=4); d.line((cx,y-425,cx+20,y-425),fill=BLK,width=5)
    for x in range(-480,520,80):
        if abs(x)<250: continue
        d.rectangle((cx+x,y-240,cx+x+40,y-60),fill=(130,170,200),outline=BLK,width=3)
        d.chord((cx+x,y-260,cx+x+40,y-220),180,360,fill=(130,170,200),outline=BLK)
    for x in (-250,-180,180,250): d.rectangle((cx+x-14,y-300,cx+x+14,y),fill=(250,240,220),outline=BLK,width=3)
    d.rectangle((cx-130,y-140,cx+130,y),fill=(90,60,40),outline=BLK,width=3)
def kta(d,cx,y,gt):
    d.rectangle((cx-560,y-260,cx+560,y),fill=(200,205,210),outline=BLK,width=4)
    d.polygon((cx-600,y-260,cx+600,y-260,cx+540,y-320,cx-540,y-320),fill=(120,130,140),outline=BLK)
    for k in range(-13,14):
        x=cx+k*40; d.rectangle((x-10,y-240,x+10,y-40),fill=(150,190,215))
    d.rectangle((cx-560,y-40,cx+560,y),fill=(140,140,150))
    d.rounded_rectangle((cx-330,y-300,cx+330,y-270),radius=8,fill=WHITE,outline=BLK,width=2)
    text_c(d,cx,y-301,"สถานีกลางกรุงเทพอภิวัฒน์",26,fill=BLK)
def umbrellas(d,lt,gt,trainx):
    for k in range(7):
        x=SX0+120+k*165
        for side in (-1,1):
            yy=610+side*60; near=abs(x-trainx)<420
            open_=not near
            d.line((x,yy+10,x,yy+80),fill=BLK,width=4)
            if open_: d.pieslice((x-80,yy-40,x+80,yy+60),180,360,fill=[RED,MUST,GRN,BLUE][(k+side)%4],outline=BLK,width=3)
            else: d.polygon((x-10,yy+20,x+10,yy+20,x,yy-50),fill=[RED,MUST,GRN,BLUE][(k+side)%4],outline=BLK)
            if open_:
                for j in range(3): d.ellipse((x-50+j*35,yy+70,x-24+j*35,yy+92),fill=[ORANGE,(120,180,60),RED][j],outline=BLK)
def speech(d,x,y,txt,lt,size=44,w=520):
    k=pop(lt/0.3); f=font(int(size*k)); L=wrap(d,txt,f,w*k-40); lh=int(size*k)+10; h=len(L)*lh+30
    d.rounded_rectangle((x-w*k/2,y-h/2,x+w*k/2,y+h/2),radius=22,fill=WHITE,outline=BLK,width=4)
    d.polygon((x+w*k/2-80,y+h/2-2,x+w*k/2-30,y+h/2-2,x+w*k/2+10,y+h/2+50),fill=WHITE,outline=BLK)
    d.line((x+w*k/2-78,y+h/2-3,x+w*k/2-32,y+h/2-3),fill=WHITE,width=6)
    for j,s in enumerate(L): ww=tw(d,s,f); d.text((x-ww/2,y-h/2+15+j*lh),s,font=f,fill=BLK)
def gauge(d,lt,which="both"):
    y=560; u=ease(lt/1.0)
    items=[("รางมาตรฐาน 1.435 ม.",1.435,ORANGE),("รางกว้าง 1 ม.",1.0,RED)]
    for j,(lab,g,col) in enumerate(items):
        if which=="meter" and j==0: continue
        cx=SX0+330+j*560 if which=="both" else CX; half=g*150*u
        for k in range(6): d.rectangle((cx-half-60,y-220+k*70,cx+half+60,y-200+k*70),fill=BROWN,outline=BLK)
        d.rectangle((cx-half-12,y-250,cx-half+12,y+160),fill=GREY,outline=BLK); d.rectangle((cx+half-12,y-250,cx+half+12,y+160),fill=GREY,outline=BLK)
        d.line((cx-half,y+190,cx+half,y+190),fill=col,width=6)
        d.polygon((cx-half,y+190,cx-half+20,y+178,cx-half+20,y+202),fill=col); d.polygon((cx+half,y+190,cx+half-20,y+178,cx+half-20,y+202),fill=col)
        text_c(d,cx,y+200,lab,40,fill=col,maxw=520)
def hello(d,lt,gt):
    ticket(d,CX,420,[("ตั๋วรถไฟย้อนเวลา",64),("บ่าวอ้น อินดี้",54),("กรุงเทพ  >  ทั่วไทย",44)])
def subscribe(d,lt,gt):
    k=pop(lt/0.4); card(d,CX,330,int(760*k)+10,140,"กดติดตาม บ่าวอ้น อินดี้",col=RED,size=int(64*k)+8)
    d.rounded_rectangle((CX-150,470,CX+150,560),radius=45,fill=RED,outline=BLK,width=4); text_c(d,CX,482,"ติดตาม",54,fill=WHITE)
    u=(gt*0.9)%1; hx=CX+120-u*20; hy=600-u*10
    d.polygon((hx,hy,hx+30,hy+70,hx+44,hy+44,hx+70,hy+30),fill=WHITE,outline=BLK)

# ---------------- scene plan: each entry = (map_state, scene)
def M(lines=(),grow=None,cities=(),pin=None): return {"lines":list(lines),"grow":grow,"cities":list(cities),"pin":pin}
L1=["paknam"]; L2=L1+["ayut","korat"]; L3=L2+["north1","north2","north3","south","south2"]; L4=L3+["bridge"]; L5=L4+["ne","ne2","east","mk"]
PLAN=[
 [ (M(L5,cities=["กรุงเทพ"]),("q","ปู๊น ปู๊น!","steam")),
   (M(L5),("run","steam","130+ ปี บนรางเหล็ก")),
   (M(cities=["กรุงเทพ","ปากน้ำ"],grow="paknam"),("stamp","21","กิโลเมตร","สายแรกของไทย")),
   (M(cities=["กรุงเทพ","โคราช"]),("q","กรุงเทพ > โคราช = 5 วัน?","cart")),
   (M(cities=["กรุงเทพ","โคราช"]),("race",)),
   (M(L5),("gauge","both")),
   (M(L5,pin="กรุงเทพ"),("hl",)),
   (M(L5),("host","สวัสดีครับ บ่าวอ้นเองครับ")),
   (M(L5),("hello",)),
   (M(grow="paknam",cities=["กรุงเทพ"]),("host","กางแผนที่ แล้วไปกันเลย!")),
   (M(L5,cities=["กรุงเทพ","เชียงใหม่","หาดใหญ่","อุบล"]),("big","ทั่วประเทศ","จากเส้นสั้นๆ สู่เครือข่าย")),
   (M(L5),("stations",)),
   (M(L5),("run","steam","รถไฟกำลังจะออก!")),
 ],
 [ (M(cities=["กรุงเทพ"]),("year","~150 ปีก่อน","สยามยังไม่มีรถไฟ")),
   (M(cities=["กรุงเทพ"]),("boat",)),
   (M(cities=["กรุงเทพ"]),("cartwalk",)),
   (M(),("run","steam","ยุโรป: ยุครถไฟไอน้ำ")),
   (M(cities=["กรุงเทพ"]),("year","พ.ศ. 2436","รถไฟสายแรกของไทย")),
   (M(cities=["กรุงเทพ","ปากน้ำ"]),("calendar","11","เมษายน","พ.ศ. 2436")),
   (M(cities=["กรุงเทพ","ปากน้ำ"],grow="paknam",pin="ปากน้ำ"),("route","หัวลำโพง","ปากน้ำ")),
   (M(L1,cities=["กรุงเทพ","ปากน้ำ"]),("stamp","21","กิโลเมตร","สายปากน้ำ")),
   (M(L1),("big","บริษัทเอกชน","ไม่ใช่ของรัฐ")),
   (M(L1),("founders",)),
   (M(L1),("gauge","meter")),
   (M(L1),("run","electric","พ.ศ. 2469 ใช้ไฟฟ้า")),
   (M(L1,cities=["ปากน้ำ"]),("bars",[("พ.ศ. 2436 เปิด",2436,GRN),("ปลายปี 2502 ปิด",2502,RED)],"years")),
   (M(cities=["กรุงเทพ"]),("road",)),
 ],
 [ (M(L1,cities=["กรุงเทพ"]),("big","ทางรถไฟของรัฐ","สยามเริ่มสร้างเอง")),
   (M(L1,cities=["กรุงเทพ","โคราช"],pin="โคราช"),("q","เป้าหมาย: โคราช","gate")),
   (M(L1,cities=["กรุงเทพ"]),("year","พ.ศ. 2435","เริ่มก่อสร้าง")),
   (M(L1,cities=["กรุงเทพ","โคราช"]),("jungle",)),
   (M(L1,cities=["กรุงเทพ","อยุธยา"],grow="ayut"),("calendar","26","มีนาคม","พ.ศ. 2440")),
   (M(L1+["ayut"],cities=["กรุงเทพ","อยุธยา"],pin="อยุธยา"),("route","กรุงเทพ","อยุธยา")),
   (M(L1+["ayut"],cities=["กรุงเทพ","อยุธยา"]),("cake",)),
   (M(L1+["ayut"],cities=["อยุธยา","โคราช"],grow="korat"),("run","steam","มุ่งหน้าอีสาน")),
   (M(L2,cities=["กรุงเทพ","โคราช"],pin="โคราช"),("calendar","21","ธันวาคม","พ.ศ. 2443")),
   (M(L2,cities=["กรุงเทพ","โคราช"]),("big","ตัวเลขที่ว้าว!","")),
   (M(L2,cities=["กรุงเทพ","โคราช"]),("stamp","5 วัน","ก่อนมีรถไฟ",None,BROWN)),
   (M(L2,cities=["กรุงเทพ","โคราช"]),("stamp","6 ชม.","ด้วยรถไฟ",None,RED)),
   (M(L2,cities=["กรุงเทพ","โคราช"]),("race",)),
   (M(L2,cities=["โคราช"]),("goods",)),
 ],
 [ (M(L2,cities=["กรุงเทพ"]),("big","แตกสายทุกทิศ","เหนือ / ใต้")),
   (M(L2,cities=["ลพบุรี"],grow="north1"),("year","พ.ศ. 2444","สายเหนือถึงลพบุรี")),
   (M(L2+["north1"],cities=["อุตรดิตถ์","ลำปาง"],grow="north2"),("run","steam","ไต่ขึ้นเหนือ")),
   (M(L2+["north1","north2"],cities=["ลำปาง","เชียงใหม่"],pin="ขุนตาน"),("mountain",False)),
   (M(L2+["north1","north2"],cities=["ขุนตาน"]),("engineer",)),
   (M(L2+["north1","north2"],cities=["ขุนตาน"]),("tunnel","~1.3 กม.")),
   (M(L2+["north1","north2"],cities=["ขุนตาน"]),("stamp","11 ปี","สร้างอุโมงค์")),
   (M(L2+["north1","north2"],cities=["เชียงใหม่"],grow="north3"),("calendar","1","มกราคม","พ.ศ. 2465")),
   (M(L2+["north1","north2","north3"],cities=["เชียงใหม่"],pin="เชียงใหม่"),("host","ปีใหม่ ตรงกับวันนี้เลย!")),
   (M(L2+["north1","north2","north3"],cities=["ธนบุรี"]),("route","ธนบุรี","ใต้สุดแดนสยาม")),
   (M(L2+["north1","north2","north3"],cities=["ปาดังเบซาร์","สุไหงโก-ลก"],grow="south"),("year","พ.ศ. 2464","สายใต้เปิดครบ")),
   (M(L3,cities=["ปาดังเบซาร์","สุไหงโก-ลก"]),("big","ระหว่างประเทศ","สายแรกของสยาม")),
   (M(L3,cities=["กรุงเทพ"]),("q","สถานีใหม่ของกรุงเทพ","station")),
   (M(L3,cities=["กรุงเทพ"],pin="กรุงเทพ"),("calendar","25","มิถุนายน","พ.ศ. 2459")),
   (M(L3,cities=["กรุงเทพ"]),("architect",)),
   (M(L3,cities=["กรุงเทพ"]),("hl",)),
   (M(L3,cities=["กรุงเทพ"]),("stamp","100+","ปี","ประตูกรุงเทพ")),
 ],
 [ (M(L3),("host","จำรางกว้าง 1 เมตรได้ไหม?")),
   (M(L3),("gauge","std")),
   (M(L3,cities=["ปาดังเบซาร์"]),("gauge","both")),
   (M(L3),("nogo",)),
   (M(L3),("gauge","meter")),
   (M(L3),("year","พ.ศ. 2463","เปลี่ยนราง ~10 ปี")),
   (M(L3,cities=["ธนบุรี","กรุงเทพ"],grow="bridge"),("bridge",)),
   (M(L4,cities=["เชียงใหม่","โคราช","หาดใหญ่"]),("big","วิ่งถึงกันแล้ว!","เหนือ อีสาน ใต้")),
   (M(L4),("run","steam","ยุครถจักรไอน้ำ")),
   (M(L4),("run","diesel","พ.ศ. 2471 ดีเซล 2 คันแรก")),
   (M(L4),("calendar","1","กรกฎาคม","พ.ศ. 2494")),
   (M(L4),("big","ดีเซลทั้งหมด","ตัดสินใจ 10 ปีต่อมา")),
   (M(L4),("bars",[("พ.ศ. 2503",306,BLK),("พ.ศ. 2528",7,RED)],"คัน")),
   (M(L4),("bars",[("พ.ศ. 2503",306,BLK),("พ.ศ. 2528",7,RED)],"คัน")),
   (M(L4),("run","steam","วิ่งเฉพาะโอกาสพิเศษ")),
 ],
 [ (M(L5),("big","ยุคของเรา","")),
   (M(L5,cities=["กรุงเทพ"]),("run","emu","พ.ศ. 2564 สายสีแดง")),
   (M(L5,cities=["กรุงเทพ"],pin="กรุงเทพ"),("kta",)),
   (M(L5,cities=["กรุงเทพ"]),("stamp","26","ชานชาลา","บางอันยาว ~600 ม.")),
   (M(L5,cities=["กรุงเทพ"]),("big","ใหญ่ที่สุด","ในเอเชียตะวันออกเฉียงใต้")),
   (M(L5,cities=["กรุงเทพ"]),("move",)),
   (M(L5,cities=["กรุงเทพ"]),("hl",)),
   (M(L5,cities=["กรุงเทพ","อรัญ"]),("run","diesel","รถธรรมดา & สายตะวันออก")),
   (M(L5,cities=["แม่กลอง"],pin="แม่กลอง"),("q","ไปแม่กลองกัน!","camera")),
   (M(L5,cities=["แม่กลอง"]),("market",)),
   (M(L5,cities=["แม่กลอง"]),("market",)),
   (M(L5,cities=["แม่กลอง"]),("market",)),
   (M(L5,cities=["แม่กลอง"]),("big","ร่ม + หุบ","= ตลาดร่มหุบ")),
   (M(L5),("future",)),
   (M(L5,cities=["เชียงใหม่","หนองคาย","อุบล","สุไหงโก-ลก","กรุงเทพ"]),("big","ทุกภาค","จาก 21 กม. สู่ทั่วไทย")),
 ],
 [ (M(L5),("host","มาทวนกันอีกที!")),
   (M(L1,cities=["ปากน้ำ"]),("recap",1)),
   (M(L1+["ayut"],cities=["อยุธยา"]),("recap",2)),
   (M(L2,cities=["โคราช"]),("recap",3)),
   (M(L3,cities=["เชียงใหม่"]),("recap",4)),
   (M(L4),("recap",5)),
   (M(L5),("recap",6)),
   (M(L5),("run","steam","130+ ปี บนรางเหล็ก")),
   (M(L5),("q","คุณเคยนั่งรถไฟไปไหน?","steam")),
   (M(L5),("host","เล่าในคอมเมนต์ได้เลย!")),
   (M(L5),("subscribe",)),
 ]]
RECAP=["2436 สายปากน้ำ 21 กม.","2440 กรุงเทพ-อยุธยา","2443 ถึงโคราช 5 วัน > 6 ชม.","2459 หัวลำโพง / 2465 เชียงใหม่","รางเหลือขนาดเดียว 1 ม.","ดีเซล / 2566 กรุงเทพอภิวัฒน์"]

def scene(fr,d,sc,lt,gt,talking):
    kind=sc[0]; showhost=kind not in ("host",)
    panel(d)
    if kind=="run":
        def fn(ld):
            hills(ld,690); ground(ld,700); rails(ld,700,off=-lt*200); sun(ld,SX0+170,330,gt)
            train_run(ld,{"electric":"paknam"}.get(sc[1],sc[1]),gt,lt,y=700,speed=300,s=1.0,cars=2)
        clip_panel(fr,fn); d=ImageDraw.Draw(fr,"RGBA"); card(d,CX,200,760,100,sc[2],col=GRN,size=54)
        if sc[1]=="electric":
            for k in range(8): x=SX0+80+k*160; d.line((x,300,x,520),fill=BLK,width=5); d.line((x-30,320,x+30,320),fill=BLK,width=4)
            d.line((SX0+20,330,SX1-20,330),fill=BLK,width=3)
    elif kind=="q":
        cap(d,sc[1],y=150,size=80,lt=lt)
        ic=sc[2]
        if ic=="steam":
            def fn(ld): ground(ld,700); rails(ld,700); steam_loco(ld,CX+240,700,1.5,gt=gt)
            clip_panel(fr,fn)
        elif ic=="cart":
            def fn(ld): ground(ld,700); oxcart(ld,CX-60+20*math.sin(gt),700,gt)
            clip_panel(fr,fn)
        elif ic=="gate":
            d.rectangle((CX-300,330,CX+300,700),fill=(200,150,90),outline=BLK,width=5); d.rectangle((CX-160,420,CX+160,700),fill=BROWN,outline=BLK,width=4)
            card(d,CX,370,440,80,"ประตูสู่อีสาน",col=RED,size=44)
        elif ic=="station": huaLamphong(d,CX,835,gt)
        elif ic=="camera":
            k=pop(lt/0.4); d.rounded_rectangle((CX-220*k,360,CX+220*k,360+280*k),radius=30,fill=BLK)
            d.ellipse((CX-100*k,400+20*k,CX+100*k,400+220*k),fill=(80,90,110),outline=WHITE,width=8)
            if int(gt*2)%2: d.rectangle((CX+120*k,370,CX+190*k,410),fill=WHITE)
    elif kind=="stamp":
        col=sc[4] if len(sc)>4 else RED
        stamp(d,CX,430,sc[1],lt,col=col,r=230,sub=sc[2])
        if len(sc)>3 and sc[3]: card(d,CX,760,560,80,sc[3],col=GRN,size=44)
    elif kind=="year":
        k=pop(lt/0.35)
        d.rounded_rectangle((CX-420*k,240,CX+420*k,240+260*k),radius=20,fill=GRN,outline=BLK,width=5)
        text_c(d,CX,262,sc[1],int(150*k),fill=MUST,maxw=800)
        if lt>0.5: card(d,CX,640,700,100,sc[2],col=RED,size=54)
    elif kind=="calendar":
        calendar(d,CX-200,470,sc[1],sc[2],sc[3],lt)
        def fn(ld):
            ld.rectangle((CX+60,300,CX+420,660),fill=(0,0,0,0))
        rails(d,650,CX+180,CX+560); steam_loco(d,CX+470,650,0.9,gt=gt)
    elif kind=="race":
        cap(d,"5 วัน  vs  6 ชั่วโมง",y=140,size=72,col=BLK,lt=lt)
        for j,(lab,dur,col) in enumerate((("เกวียน",12.0,BROWN),("รถไฟ",2.2,RED))):
            y=330+j*220; d.text((SX0+60,y-20),lab,font=font(50),fill=col)
            x0,x1=SX0+260,SX1-420; d.line((x0,y+40,x1,y+40),fill=GREY,width=6)
            u=min(1,(lt%6)/dur) if j else min(1,lt/dur)
            x=x0+(x1-x0)*u
            if j==0:
                d.ellipse((x-40,y-10,x+20,y+40),fill=(140,110,90),outline=BLK); d.rectangle((x-100,y-20,x-40,y+30),fill=(190,140,80),outline=BLK)
            else: steam_loco(d,x+40,y+40,0.55,gt=gt,puff=False)
            d.text((x1+20,y),"โคราช",font=font(36),fill=BLK)
        card(d,CX,760,660,80,"เร็วขึ้นราว 20 เท่า!",col=GRN,size=44) if lt>2.5 else None
    elif kind=="gauge":
        gauge(d,lt,{"both":"both","meter":"meter","std":"both"}[sc[1]])
        if sc[1]=="std": cap(d,"สายเหนือ/อีสาน = รางมาตรฐาน",y=150,size=52,col=ORANGE,lt=lt)
        elif sc[1]=="both": cap(d,"รางสองขนาด",y=150,size=60,col=BLK,lt=lt)
        else: cap(d,"1 เมตร",y=150,size=70,col=RED,lt=lt)
    elif kind=="hl":
        huaLamphong(d,CX,790,gt); card(d,CX,180,560,80,"สถานีหัวลำโพง",col=RED,size=46)
    elif kind=="host":
        host(fr,gt,talking,arm=1,x=CX-150,y=560,scale=0.95); d=ImageDraw.Draw(fr,"RGBA")
        speech(d,CX+300,300,sc[1],lt,size=50,w=560)
    elif kind=="hello": hello(d,lt,gt)
    elif kind=="big":
        k=pop(lt/0.4); text_c(d,CX,280,sc[1],int(130*k),fill=RED,maxw=1000)
        if sc[2]: card(d,CX,600,820,110,sc[2],col=GRN,size=56)
    elif kind=="stations":
        y=460; d.line((SX0+80,y,SX1-200,y),fill=BLK,width=10)
        names=["บทนำ","1","2","3","4","5","ปลายทาง"]
        for j,n in enumerate(names):
            x=SX0+100+j*(SX1-SX0-320)/6; u=ease((lt-0.2*j)/0.3)
            if u<=0: continue
            d.ellipse((x-34*u,y-34*u,x+34*u,y+34*u),fill=WHITE,outline=RED,width=8)
            text_c(d,x,y+60,n,40,fill=BLK)
        cap(d,"1 บท = 1 สถานี",y=190,size=70,col=GRN,lt=lt)
        tx=SX0+100+((lt*0.6)%1)*(SX1-SX0-320); steam_loco(d,tx+60,y-12,0.45,gt=gt,puff=True)
    elif kind=="boat":
        def fn(ld): water(ld,560,gt); boat(ld,CX-200+60*math.sin(gt*0.5),560,gt); boat(ld,CX+300-40*math.sin(gt*0.4),620,gt+1)
        clip_panel(fr,fn); d=ImageDraw.Draw(fr,"RGBA"); card(d,CX,200,640,90,"เดินทางด้วยเรือ",col=BLUE,size=50)
    elif kind=="cartwalk":
        def fn(ld): hills(ld,700); ground(ld,700); oxcart(ld,SX0+300+lt*30,700,gt); elephant(ld,CX+250-lt*20,700); walker(ld,SX1-260,700,gt)
        clip_panel(fr,fn); d=ImageDraw.Draw(fr,"RGBA"); card(d,CX,200,760,90,"เกวียน  ช้าง  เดินเท้า",col=BROWN,size=50)
    elif kind=="route":
        a,b=sc[1],sc[2]; y=460; u=ease(lt/2.0)
        d.line((SX0+160,y,SX1-380,y),fill=GREY,width=14)
        d.line((SX0+160,y,SX0+160+(SX1-SX0-540)*u,y),fill=RED,width=14)
        for x,n in ((SX0+160,a),(SX1-380,b)):
            d.ellipse((x-30,y-30,x+30,y+30),fill=WHITE,outline=BLK,width=6); card(d,x,y+110,max(260,len(n)*30),80,n,col=GRN,size=42)
        steam_loco(d,SX0+200+(SX1-SX0-580)*u,y-10,0.6,gt=gt)
    elif kind=="founders":
        person(d,CX-260,650,BLUE,"captain",1.3,"นักเดินเรืออังกฤษ"); person(d,CX+260,650,(180,40,50),"captain",1.3,"ทหารเรือเดนมาร์ก")
        cap(d,"ผู้ก่อตั้งสายปากน้ำ",y=150,size=60,col=GRN,lt=lt)
    elif kind=="bars":
        if sc[2]=="years":
            cap(d,"วิ่งอยู่กว่า 60 ปี",y=150,size=70,col=RED,lt=lt)
            x0,x1=SX0+160,SX1-380; y=480; u=ease(lt/1.5)
            d.line((x0,y,x1,y),fill=GREY,width=10); d.line((x0,y,x0+(x1-x0)*u,y),fill=GRN,width=10)
            for x,lab,col in ((x0,"2436 เปิด",GRN),(x1,"2502 ปิด",RED)):
                d.ellipse((x-24,y-24,x+24,y+24),fill=col,outline=BLK,width=4); card(d,x,y+110,260,80,lab,col=col,size=40)
        else:
            cap(d,"รถจักรไอน้ำ",y=140,size=66,col=BLK,lt=lt); bars(d,sc[1],lt,y0=260,unit=" "+sc[2])
    elif kind=="road":
        def fn(ld):
            ground(ld,600); ld.rectangle((SX0+14,560,SX1-14,760),fill=(80,80,85))
            for x in range(SX0,SX1,120): ld.rectangle((x+((lt*120)%120),655,x+60+((lt*120)%120),665),fill=WHITE)
            for k in range(3):
                x=SX1-((lt*220+k*420)%(SX1-SX0+300)); ld.rounded_rectangle((x,600+k%2*80,x+160,660+k%2*80),radius=16,fill=[RED,BLUE,MUST][k],outline=BLK,width=3)
        clip_panel(fr,fn); d=ImageDraw.Draw(fr,"RGBA"); card(d,CX,240,640,100,"ถนนพระราม 4",col=GRN,size=56)
    elif kind=="jungle":
        def fn(ld):
            mountain(ld,CX,760,gt,lt,tunnel=False)
            for k in range(9):
                x=SX0+80+k*140; ld.rectangle((x-8,640,x+8,760),fill=BROWN); ld.ellipse((x-60,540,x+60,660),fill=(60,120,60),outline=BLK,width=3)
        clip_panel(fr,fn); d=ImageDraw.Draw(fr,"RGBA"); card(d,CX,200,640,90,"ฝ่าป่า ฝ่าเขา",col=GRN,size=50)
    elif kind=="cake":
        k=pop(lt/0.4); cx,cy=CX,560
        d.rectangle((cx-260*k,cy-120*k,cx+260*k,cy+120*k),fill=(250,200,210),outline=BLK,width=5)
        d.rectangle((cx-260*k,cy-120*k,cx+260*k,cy-80*k),fill=WHITE,outline=BLK,width=3)
        for j in range(5):
            x=cx-200*k+j*100*k; d.rectangle((x-8,cy-200*k,x+8,cy-120*k),fill=MUST,outline=BLK)
            fl=6*math.sin(gt*10+j); d.ellipse((x-12,cy-200*k-46+fl,x+12,cy-200*k),fill=ORANGE)
        cap(d,"วันเกิดรถไฟไทย 26 มี.ค.",y=150,size=64,col=RED,lt=lt)
    elif kind=="goods":
        def fn(ld): ground(ld,700); rails(ld,700,off=-lt*200); train_run(ld,"steam",gt,lt,y=700,speed=260,cars=3)
        clip_panel(fr,fn); d=ImageDraw.Draw(fr,"RGBA"); card(d,CX,200,760,100,"คนและสินค้าเข้าเมืองเร็วขึ้น",col=GRN,size=50)
    elif kind=="mountain":
        def fn(ld): mountain(ld,CX,780,gt,lt,tunnel=False)
        clip_panel(fr,fn); d=ImageDraw.Draw(fr,"RGBA"); card(d,CX,190,520,90,"ดอยขุนตาน",col=BROWN,size=54)
    elif kind=="engineer":
        person(d,CX-160,700,(90,100,110),"helmet",1.6,"เอมิล ไอเซนโฮเฟอร์")
        d.line((CX+20,520,CX+260,460),fill=GREY,width=18); d.polygon((CX+260,440,CX+320,460,CX+260,480),fill=GREY)
        for k in range(6): a=gt*8+k; d.line((CX+330,460,CX+330+40*math.cos(a),460+40*math.sin(a)),fill=MUST,width=4)
        cap(d,"วิศวกรชาวเยอรมัน",y=150,size=64,col=GRN,lt=lt)
    elif kind=="tunnel":
        def fn(ld):
            mountain(ld,CX,780,gt,lt,tunnel=True); rails(ld,780,off=0)
            x=SX0+200+lt*140
            if x<CX+40: steam_loco(ld,x,780,0.8,gt=gt)
        clip_panel(fr,fn); d=ImageDraw.Draw(fr,"RGBA"); card(d,CX,190,760,90,"อุโมงค์ขุนตาน "+sc[1],col=BLK,size=48)
    elif kind=="architect":
        person(d,CX-250,700,(60,70,90),None,1.5,"มาริโอ ตามาญโญ")
        d.rectangle((CX+20,320,CX+460,640),fill=WHITE,outline=BLK,width=4)
        u=ease(lt/2)
        for j in range(int(8*u)+1):
            d.line((CX+60,600-j*30,CX+420,600-j*30),fill=(120,150,200),width=2)
        d.arc((CX+110,380,CX+370,620),180,360,fill=BLK,width=6)
        cap(d,"สถาปนิกชาวอิตาลี",y=150,size=64,col=GRN,lt=lt)
    elif kind=="nogo":
        cap(d,"ข้ามสายไม่ได้!",y=150,size=80,col=RED,lt=lt)
        d.line((SX0+80,520,CX,520),fill=ORANGE,width=16); d.line((CX+80,520,SX1-180,520),fill=RED,width=16)
        k=pop((lt-0.4)/0.3); d.line((CX-60*k,460,CX+140*k,580),fill=RED,width=22); d.line((CX+140*k,460,CX-60*k,580),fill=RED,width=22)
        diesel(d,CX-100,510,0.5)
    elif kind=="bridge":
        def fn(ld):
            water(ld,600,gt)
            ld.rectangle((SX0+14,520,SX1-14,540),fill=(110,110,120),outline=BLK)
            for k in range(5):
                x=SX0+120+k*260; ld.rectangle((x,540,x+30,SY1),fill=(130,130,140),outline=BLK); ld.arc((x-100,440,x+160,720),200,340,fill=(110,110,120),width=10)
            x=SX0+((lt*240)%(SX1-SX0+700)); diesel(ld,x,520,0.8); carriage(ld,x-240,520,0.8)
        clip_panel(fr,fn); d=ImageDraw.Draw(fr,"RGBA"); card(d,CX,200,780,100,"พ.ศ. 2470 สะพานข้ามเจ้าพระยา",col=GRN,size=48)
    elif kind=="kta":
        kta(d,CX,760,gt); card(d,CX,200,640,90,"เดิมชื่อ สถานีกลางบางซื่อ",col=GRN,size=46)
    elif kind=="move":
        cap(d,"19 ม.ค. 2566 ย้าย 52 ขบวน",y=150,size=60,col=RED,lt=lt)
        card(d,SX0+240,520,300,90,"หัวลำโพง",col=BROWN,size=46); card(d,SX1-330,520,320,90,"กรุงเทพอภิวัฒน์",col=GRN,size=40)
        for j in range(4):
            u=((lt*0.5)+j/4)%1; x=SX0+400+(SX1-SX0-900)*u
            diesel(d,x+120,600+j%2*60,0.35)
    elif kind=="market":
        span=(SX1-SX0)+700; tx=SX1-100-((lt*230)%span)
        def fn(ld):
            ground(ld,520); rails(ld,610); umbrellas(ld,lt,gt,tx)
            ld.rectangle((0,0,0,0));
            # train heading left
            X=tx
            ld.polygon((X,600,X+40,520,X+300,520,X+300,610,X,610),fill=(230,230,230),outline=BLK); ld.rectangle((X+20,570,X+300,585),fill=RED)
            ld.rectangle((X+60,535,X+110,565),fill=(60,70,90)); ld.rectangle((X+300,520,X+600,610),fill=(230,230,230),outline=BLK); ld.rectangle((X+300,570,X+600,585),fill=RED)
        clip_panel(fr,fn); d=ImageDraw.Draw(fr,"RGBA"); card(d,CX,190,640,90,"ตลาดร่มหุบ แม่กลอง",col=RED,size=50)
    elif kind=="future":
        def fn(ld):
            ground(ld,650); rails(ld,650); rails(ld,760)
            x=SX0+((lt*420)%(SX1-SX0+800))
            ld.polygon((x,640,x-120,570,x-520,570,x-520,640),fill=WHITE,outline=BLK); ld.line((x-30,610,x-520,610),fill=BLUE,width=8)
            emu(ld,SX1-((lt*200)%(SX1-SX0+700))+300,760,0.8)
        clip_panel(fr,fn); d=ImageDraw.Draw(fr,"RGBA"); card(d,CX,200,760,100,"ทางคู่ & รถไฟความเร็วสูง",col=GRN,size=50)
    elif kind=="recap":
        n=sc[1]; cap(d,"ทวนกันอีกที",y=140,size=64,col=GRN,lt=9)
        for j in range(n): check(d,SX0+100,250+j*88,RECAP[j],lt if j==n-1 else 9,0.1)
    elif kind=="subscribe": subscribe(d,lt,gt)
    if showhost: host(fr,gt,talking,arm=0)

def find_block(gt):
    for b in blocks:
        if b[1]<=gt<b[1]+b[2]: return b
    return blocks[-1]
TCOL=[None,RED,ORANGE,MUST,(230,90,120),(90,170,230),GRN]
def title_card(i,lt,gt):
    fr=BG.copy(); d=ImageDraw.Draw(fr,"RGBA")
    # perspective rails to horizon
    hx,hy=960,560
    d.polygon((hx-6,hy,hx+6,hy,1500,H,420,H),fill=(60,70,60))
    for k in range(14):
        u=((k/14)+lt*0.35)%1; y=hy+(H-hy)*u*u; hw=6+(540-6)*u*u
        d.line((hx-hw*1.2,y,hx+hw*1.2,y),fill=BROWN,width=max(2,int(18*u*u)))
    d.line((hx-3,hy,560,H),fill=GREY,width=10); d.line((hx+3,hy,1360,H),fill=GREY,width=10)
    name=TIMING[i]["name"]; col=TCOL[i]
    if i<NCH-1: top=f"สถานีที่ {i}"; rest=name.split(" ",2)[2]
    else: top="ปลายทาง"; rest="ทวนกันอีกที"
    k=max(0.25,pop(lt/0.45))
    # station signboard with two posts
    bw=1300*k; bh=330*k; cy=330
    for px in (960-bw*0.36,960+bw*0.36): d.rectangle((px-14,cy,px+14,cy+300),fill=(80,80,85),outline=BLK)
    d.rectangle((960-bw/2+10,cy-bh/2+10,960+bw/2+10,cy+bh/2+10),fill=(0,0,0,90))
    d.rectangle((960-bw/2,cy-bh/2,960+bw/2,cy+bh/2),fill=WHITE,outline=BLK,width=10)
    d.rectangle((960-bw/2+18,cy-bh/2+18,960+bw/2-18,cy+bh/2-18),outline=BLK,width=3)
    d.rectangle((960-bw/2+18,cy-bh/2+18,960+bw/2-18,cy-bh/2+100*k),fill=col)
    text_c(d,960,cy-bh/2+24*k,top,int(54*k),fill=WHITE,maxw=bw-80)
    text_c(d,960,cy-bh/2+115*k,rest,int(84*k),fill=BLK,maxw=bw-120)
    if lt>0.5:
        prv="ต้นทาง" if i==1 else ("บทนำ" if i==1 else f"สถานีที่ {i-1}"); nxt="ปลายทาง" if i>=NCH-2 else f"สถานีที่ {i+1}"
        if i==NCH-1: prv=f"สถานีที่ {i-1}"; nxt="จบ"
        d.text((960-bw/2+40,cy+bh/2-70),"< "+prv,font=font(38),fill=GREY); f=font(38); s=nxt+" >"; d.text((960+bw/2-40-tw(d,s,f),cy+bh/2-70),s,font=f,fill=GREY)
    # train passing in front
    x=-400+lt*700
    steam_loco(d,x,1000,1.1,gt=gt); carriage(d,x-270,1000,1.1)
    host(fr,gt,False,arm=1,x=1700,y=760,scale=0.7)
    header(ImageDraw.Draw(fr,"RGBA"),i,gt)
    return fr.convert("RGB")

def render(gt):
    kind,bs,bd,i=find_block(gt)
    lt_block=gt-bs
    if kind=="title": return title_card(i,lt_block,gt)
    if kind in ("pad","end"):
        fr=BG.copy(); d=ImageDraw.Draw(fr,"RGBA"); ms,sc=PLAN[0][0] if kind=="pad" else (M(L5),("subscribe",))
        draw_map(fr,d,ms,gt,9); scene(fr,d,sc,0 if kind=="pad" else lt_block+3,gt,False)
        d=ImageDraw.Draw(fr,"RGBA"); header(d,i,gt); timeline(d,i,gt,9); return fr.convert("RGB")
    segs=TIMING[i]["segs"]; at=lt_block
    k=0
    for j,(a,b,_) in enumerate(segs):
        if at>=a-0.25: k=j
    a=segs[k][0]-0.25 if k>0 else 0
    lt=at-a
    talking=any(sa<=at<sb for sa,sb,_ in segs)
    fr=BG.copy(); d=ImageDraw.Draw(fr,"RGBA")
    ms,sc=PLAN[i][k]
    draw_map(fr,d,ms,gt,lt)
    scene(fr,d,sc,lt,gt,talking)
    d=ImageDraw.Draw(fr,"RGBA")
    header(d,i,gt); timeline(d,i,gt,at)
    sub=None
    for (sa,sb,s) in segs:
        if sa-0.15<=at<sb+0.1: sub=s
    if sub is None:
        prv=[s for (sa,sb,s) in segs if sb<=at]
        sub=prv[-1] if prv and at<segs[-1][1]+0.3 else None
    subtitle(d,sub)
    return fr.convert("RGB")

def build_audio():
    # soft two-tone train whistle on each station card
    subprocess.run(["ffmpeg","-y","-loglevel","error","-f","lavfi","-i","sine=frequency=587:duration=0.7","-f","lavfi","-i","sine=frequency=740:duration=0.7",
        "-filter_complex","[0][1]amix=2,afade=t=in:d=0.08,afade=t=out:st=0.45:d=0.25,volume=0.18","-ar","44100","-ac","1",f"{B}/whistle.wav"],check=True)
    ins=[]; fl=[]
    for i in range(NCH): ins+=["-i",f"{B}/audio/stp{i}.wav"]
    ins+=["-i",f"{B}/whistle.wav"]; n=NCH
    for i in range(n): fl.append(f"[{i}]aresample=44100,aformat=channel_layouts=mono,adelay={int(audio_offsets[i]*1000)}[v{i}]")
    titles=[b for b in blocks if b[0]=="title"]
    fl.append(f"[{n}]asplit={len(titles)}"+"".join(f"[c{k}]" for k in range(len(titles))))
    for k,b in enumerate(titles): fl.append(f"[c{k}]adelay={int((b[1]+GAP+0.2)*1000)}[d{k}]")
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
    # vintage railway-poster layout: cream background, huge stacked title left, big map with red lines right, steam train along the bottom
    im=Image.new("RGB",(W,H),CREAM); d=ImageDraw.Draw(im,"RGBA")
    for k in range(0,W,80): d.line((k,0,k-300,H),fill=(0,0,0,10),width=30)
    # map on right, enlarged
    global MX0,MY0,MX1,MY1,SC,_mapbase
    MX0,MY0,MX1,MY1,SC=1200,40,1880,1040,62.0; _mapbase=None
    def P2(lon,lat): return (1540+(lon-101.5)*SC, 60+(20.6-lat)*SC)
    pts=[P2(*p) for p in OUT]; d.polygon([(x+10,y+10) for x,y in pts],fill=(0,0,0,60)); d.polygon(pts,fill=SAGE,outline=BLK); d.line(pts+[pts[0]],fill=BLK,width=5)
    for key in ALL:
        names,col=LINES[key]; p=[P2(*CITY[n]) for n in names]
        d.line(p,fill=BLK,width=16,joint="curve"); d.line(p,fill=RED if key!="bridge" else RED,width=10,joint="curve")
    for n in ("กรุงเทพ","เชียงใหม่","โคราช","หาดใหญ่"):
        x,y=P2(*CITY[n]); d.ellipse((x-12,y-12,x+12,y+12),fill=WHITE,outline=BLK,width=4)
    d.text((60,60),"ประวัติ",font=font(150),fill=GRN,stroke_width=6,stroke_fill=WHITE)
    d.text((50,220),"รถไฟไทย",font=font(230),fill=RED,stroke_width=10,stroke_fill=BLK)
    d.rounded_rectangle((70,560,760,680),radius=20,fill=GRN,outline=BLK,width=6); text_c(d,415,572,"130 ปี บนรางเหล็ก",80,fill=MUST,maxw=660)
    d.rectangle((0,900,W,H),fill=(205,190,150)); rails(d,930,0,W)
    steam_loco(d,900,930,1.6,gt=0.3); carriage(d,900-400,930,1.6)
    tg="บ่าวอ้น อินดี้"; f=font(58); w=tw(d,tg,f)
    d.rounded_rectangle((60,760,60+w+90,860),radius=50,fill=RED,outline=BLK,width=6); d.text((105,772),tg,font=f,fill=WHITE)
    hm=HOST[(2,1,False)].resize((260,428),Image.LANCZOS); put(im,hm,1130,640)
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
