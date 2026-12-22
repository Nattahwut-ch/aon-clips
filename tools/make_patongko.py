# Cartoon-story style clip: ปาท่องโก๋ (characters: น้องอ้น + ลุงขายปาท่องโก๋)
import math, subprocess, sys, os, random
from PIL import Image, ImageDraw, ImageFont
W,H,FPS=1080,1920,30
F="/usr/share/fonts/opentype/tlwg/Loma-Bold.otf"
def font(s): return ImageFont.truetype(F,s,layout_engine=ImageFont.Layout.RAQM)
OUT=sys.argv[1]; AUDIO=sys.argv[2]; B=os.environ.get("BUILD","/home/claude/build")
YEL=(255,214,10); NAVY=(18,24,48); RED=(230,50,60); WHITE=(255,255,255); K=(30,20,20)
SKIN=(246,208,168); GOLD=(236,170,50)
def grad(c1,c2):
    im=Image.new("RGB",(W,H)); d=ImageDraw.Draw(im)
    for y in range(H):
        t=y/H; d.line([(0,y),(W,y)],fill=tuple(int(c1[i]*(1-t)+c2[i]*t) for i in range(3)))
    return im
def text_c(d,y,s,size,fill=WHITE,stroke=8,sc=(0,0,0),cx=W/2):
    f=font(size); w=d.textlength(s,font=f)
    d.text((cx-w/2,y),s,font=f,fill=fill,stroke_width=stroke,stroke_fill=sc)
def fit(d,y,s,size,fill=WHITE,stroke=8,sc=(0,0,0),cx=W/2,maxw=980):
    while d.textlength(s,font=font(size))>maxw: size-=4
    text_c(d,y,s,size,fill,stroke,sc,cx)
def pop(t,start,dur=0.28):
    u=(t-start)/dur
    if u<=0: return 0
    if u>=1: return 1
    return 1+0.28*math.sin(u*math.pi)
def popfit(d,y,s,size,start,lt,fill=WHITE,stroke=8,sc=(0,0,0),maxw=980,cx=W/2):
    p=pop(lt,start)
    if p<=0: return
    fit(d,y,s,max(20,int(size*p)),fill,stroke,sc,cx=cx,maxw=maxw)
# ---------- characters ----------
def blink(t,off=0): return ((t+off)%3.2)<0.12
def eyes(d,cx,cy,s,t,gap=34,look=0,shock=False,off=0,r=17):
    for sx in (-1,1):
        x=cx+sx*gap*s
        if blink(t,off): d.line((x-r*s,cy,x+r*s,cy),fill=K,width=max(3,int(5*s))); continue
        rr=r*s*(1.25 if shock else 1)
        d.ellipse((x-rr,cy-rr,x+rr,cy+rr),fill=WHITE,outline=K,width=max(2,int(3*s)))
        pr=rr*(0.35 if shock else 0.55)
        d.ellipse((x+look*rr*0.3-pr,cy-pr,x+look*rr*0.3+pr,cy+pr),fill=K)
def mouth(d,cx,cy,s,mood,t):
    if mood=="smile":
        d.arc((cx-28*s,cy-22*s,cx+28*s,cy+22*s),15,165,fill=K,width=max(3,int(6*s)))
    elif mood=="shock":
        d.ellipse((cx-17*s,cy-6*s,cx+17*s,cy+34*s),fill=(90,20,30),outline=K,width=max(2,int(4*s)))
    elif mood=="laugh":
        o=int(abs(math.sin(t*14))*10*s)
        d.chord((cx-40*s,cy-22*s,cx+40*s,cy+30*s+o),0,180,fill=(120,20,35),outline=K,width=max(2,int(4*s)))
        d.chord((cx-24*s,cy+8*s,cx+24*s,cy+26*s+o),0,180,fill=(240,110,120))
    elif mood=="think":
        d.line((cx-16*s,cy+8*s,cx+16*s,cy+2*s),fill=K,width=max(3,int(6*s)))
    elif mood=="proud":
        d.arc((cx-34*s,cy-26*s,cx+34*s,cy+26*s),10,170,fill=K,width=max(3,int(6*s)))
def brows(d,cx,cy,s,mood):
    up=-16*s if mood=="shock" else (-6*s if mood in("laugh","proud") else 0)
    tilt=8*s if mood=="think" else 0
    for sx in (-1,1):
        x=cx+sx*34*s
        d.line((x-18*s,cy+up+tilt*sx,x+18*s,cy+up-tilt*sx),fill=K,width=max(3,int(6*s)))
def aon(d,cx,gy,s,t,mood="smile",arm=None,look=0):
    """น้องอ้น: cheerful village guy. gy = ground (feet) y"""
    bob=math.sin(t*5)*4*s if mood in("laugh","proud") else math.sin(t*2.5)*2*s
    gy=gy+bob
    for sx in (-1,1):   # legs + shoes
        d.rounded_rectangle((cx+sx*26*s-17*s,gy-80*s,cx+sx*26*s+17*s,gy-8*s),radius=int(8*s),fill=(50,70,130),outline=K,width=max(2,int(4*s)))
        d.ellipse((cx+sx*26*s-26*s,gy-24*s,cx+sx*26*s+30*s,gy+4*s),fill=(70,50,40),outline=K,width=max(2,int(4*s)))
    sw=math.sin(t*5)*14
    # left arm (swinging)
    sh=(cx-58*s,gy-190*s); a=math.radians(100+sw); e=(sh[0]+math.cos(a)*95*s,sh[1]+math.sin(a)*95*s)
    d.line((*sh,*e),fill=(255,205,40),width=int(30*s)); d.ellipse((e[0]-17*s,e[1]-17*s,e[0]+17*s,e[1]+17*s),fill=SKIN,outline=K,width=max(2,int(3*s)))
    d.rounded_rectangle((cx-62*s,gy-215*s,cx+62*s,gy-70*s),radius=int(30*s),fill=(255,205,40),outline=K,width=max(2,int(4*s)))
    d.line((cx-20*s,gy-215*s,cx,gy-190*s),fill=K,width=max(2,int(4*s))); d.line((cx+20*s,gy-215*s,cx,gy-190*s),fill=K,width=max(2,int(4*s)))
    # right arm (pointing / up)
    ang=100 if arm is None else arm
    if mood=="laugh" and arm is None: ang=-70+math.sin(t*10)*15
    sh=(cx+58*s,gy-190*s); a=math.radians(ang); e=(sh[0]+math.cos(a)*105*s,sh[1]+math.sin(a)*105*s)
    d.line((*sh,*e),fill=(255,205,40),width=int(30*s)); d.ellipse((e[0]-18*s,e[1]-18*s,e[0]+18*s,e[1]+18*s),fill=SKIN,outline=K,width=max(2,int(3*s)))
    # head
    hy=gy-300*s
    d.ellipse((cx-92*s,hy-60*s,cx-68*s,hy-8*s),fill=SKIN,outline=K,width=max(2,int(3*s)))
    d.ellipse((cx+68*s,hy-60*s,cx+92*s,hy-8*s),fill=SKIN,outline=K,width=max(2,int(3*s)))
    d.ellipse((cx-86*s,hy-92*s,cx+86*s,hy+80*s),fill=SKIN,outline=K,width=max(2,int(4*s)))
    d.pieslice((cx-90*s,hy-98*s,cx+90*s,hy+30*s),180,360,fill=(35,28,30))
    d.polygon([(cx-18*s,hy-95*s),(cx+4*s,hy-135*s),(cx+26*s,hy-95*s)],fill=(35,28,30))
    eyes(d,cx,hy-8*s,s,t,look=look,shock=(mood=="shock"))
    brows(d,cx,hy-48*s,s,mood)
    for sx in (-1,1): d.ellipse((cx+sx*58*s-15*s,hy+12*s,cx+sx*58*s+15*s,hy+32*s),fill=(250,150,140))
    mouth(d,cx,hy+30*s,s,mood,t)
    if mood=="shock":
        for sx in (-1,1): d.ellipse((cx+sx*100*s-6*s,hy-70*s+math.sin(t*9)*5*s,cx+sx*100*s+8*s,hy-40*s+math.sin(t*9)*5*s),fill=(120,200,255))
def uncle(d,cx,gy,s,t,mood="smile"):
    """ลุงขายปาท่องโก๋: white hair, big mustache, red apron"""
    bob=math.sin(t*2.5)*2*s; gy+=bob
    for sx in (-1,1):
        d.rounded_rectangle((cx+sx*28*s-18*s,gy-80*s,cx+sx*28*s+18*s,gy-8*s),radius=int(8*s),fill=(90,90,100),outline=K,width=max(2,int(4*s)))
        d.ellipse((cx+sx*28*s-27*s,gy-24*s,cx+sx*28*s+31*s,gy+4*s),fill=(60,45,40),outline=K,width=max(2,int(4*s)))
    for sx in (-1,1):
        sh=(cx+sx*66*s,gy-190*s); up=(mood=="shock")
        a=math.radians((-75 if sx>0 else -105) if up else (80 if sx>0 else 100)); 
        if up: a+=math.sin(t*14)*0.12
        e=(sh[0]+math.cos(a)*100*s,sh[1]+math.sin(a)*100*s)
        d.line((*sh,*e),fill=(245,245,240),width=int(32*s)); d.ellipse((e[0]-18*s,e[1]-18*s,e[0]+18*s,e[1]+18*s),fill=(235,190,150),outline=K,width=max(2,int(3*s)))
    d.rounded_rectangle((cx-72*s,gy-218*s,cx+72*s,gy-68*s),radius=int(30*s),fill=(245,245,240),outline=K,width=max(2,int(4*s)))
    d.rounded_rectangle((cx-58*s,gy-190*s,cx+58*s,gy-68*s),radius=int(22*s),fill=(215,50,50),outline=K,width=max(2,int(4*s)))
    d.rectangle((cx-30*s,gy-215*s,cx+30*s,gy-185*s),fill=(215,50,50))
    hy=gy-305*s; sk=(235,190,150)
    d.ellipse((cx-90*s,hy-90*s,cx+90*s,hy+84*s),fill=sk,outline=K,width=max(2,int(4*s)))
    for sx in (-1,1):
        d.ellipse((cx+sx*78*s-26*s,hy-70*s,cx+sx*78*s+26*s,hy-5*s),fill=(240,240,240),outline=K,width=max(2,int(3*s)))
    eyes(d,cx,hy-8*s,s,t,gap=36,shock=(mood=="shock"),off=1.1,r=15)
    brows(d,cx,hy-48*s,s,"shock" if mood=="shock" else "smile")
    d.ellipse((cx-24*s,hy+2*s,cx+24*s,hy+26*s),fill=(220,160,125))
    d.chord((cx-70*s,hy+14*s,cx,hy+56*s),180,360,fill=(235,235,235),outline=K,width=max(2,int(3*s)))
    d.chord((cx,hy+14*s,cx+70*s,hy+56*s),180,360,fill=(235,235,235),outline=K,width=max(2,int(3*s)))
    if mood=="shock": d.ellipse((cx-14*s,hy+48*s,cx+14*s,hy+78*s),fill=(90,20,30),outline=K,width=max(2,int(3*s)))
    elif mood=="laugh":
        o=int(abs(math.sin(t*14))*8*s); d.chord((cx-34*s,hy+44*s,cx+34*s,hy+78*s+o),0,180,fill=(120,20,35),outline=K,width=max(2,int(3*s)))
    else: d.arc((cx-30*s,hy+40*s,cx+30*s,hy+70*s),20,160,fill=K,width=max(3,int(5*s)))
    if mood=="shock":
        for sx in (-1,1): d.ellipse((cx+sx*104*s-6*s,hy-60*s+math.sin(t*9)*5*s,cx+sx*104*s+8*s,hy-30*s+math.sin(t*9)*5*s),fill=(120,200,255))
def sticks(d,cx,cy,s,t,mood="smile",rot=0):
    """fried dough pair (อิ้วจาก๊วย) with face"""
    im=Image.new("RGBA",(int(420*s),int(420*s)),(0,0,0,0)); g=ImageDraw.Draw(im); c=int(210*s)
    for sx in (-1,1):
        g.rounded_rectangle((c+sx*34*s-30*s,c-190*s,c+sx*34*s+30*s,c+190*s),radius=int(30*s),fill=GOLD,outline=(120,70,20),width=max(2,int(5*s)))
        g.rounded_rectangle((c+sx*34*s-12*s,c-160*s,c+sx*34*s-2*s,c+100*s),radius=int(6*s),fill=(250,205,110))
    g.rectangle((c-30*s,c-20*s,c+30*s,c+10*s),fill=(215,150,40))
    eyes(g,c,c-90*s,s*0.9,t,gap=22,off=0.5,r=13); mouth(g,c,c-62*s,s*0.8,mood,t)
    im=im.rotate(rot,resample=Image.BICUBIC,expand=False)
    return im,(int(cx-210*s),int(cy-210*s))
def cake(d,cx,cy,s,t,mood="smile"):
    """steamed white sugar cake (ไป๋ถังกาว) with face"""
    sq=130*s
    d.rounded_rectangle((cx-sq,cy-sq*0.85,cx+sq,cy+sq*0.85),radius=int(46*s),fill=(252,248,238),outline=(150,130,100),width=max(2,int(6*s)))
    d.rounded_rectangle((cx-sq+14*s,cy-sq*0.85+14*s,cx+sq-14*s,cy-sq*0.85+60*s),radius=int(24*s),fill=(255,255,250))
    eyes(d,cx,cy-14*s,s*1.1,t,gap=42,off=0.9,r=15)
    for sx in (-1,1): d.ellipse((cx+sx*78*s-14*s,cy+10*s,cx+sx*78*s+14*s,cy+30*s),fill=(250,170,170))
    mouth(d,cx,cy+22*s,s*1.0,mood,t)
    for k in range(4):   # sparkles
        a=t*2+k*1.57; x=cx+math.cos(a)*(sq+30*s); y=cy+math.sin(a)*(sq*0.7+30*s)
        d.polygon([(x,y-14*s),(x+5*s,y-4*s),(x+15*s,y),(x+5*s,y+4*s),(x,y+14*s),(x-5*s,y+4*s),(x-15*s,y),(x-5*s,y-4*s)],fill=YEL)
def bubble(fr,cx,cy,w,h,txt,size,fill=WHITE,tc=K,scale=1,tail=(0,1)):
    if scale<=0: return
    d=ImageDraw.Draw(fr); w=int(w*scale); h=int(h*scale)
    tx,ty=cx+tail[0]*w*0.25,cy+h//2+60*scale
    d.polygon([(cx-30*scale+tail[0]*40,cy+h//2-10),(cx+30*scale+tail[0]*40,cy+h//2-10),(tx,ty)],fill=fill,outline=K)
    d.rounded_rectangle((cx-w//2,cy-h//2,cx+w//2,cy+h//2),radius=int(h*0.4),fill=fill,outline=K,width=6)
    d.polygon([(cx-26*scale+tail[0]*40,cy+h//2-8),(cx+26*scale+tail[0]*40,cy+h//2-8),(tx,ty-6)],fill=fill)
    f=font(max(10,int(size*scale)))
    while d.textlength(txt,font=f)>w-40 and size>20: size-=4; f=font(int(size*scale))
    tw=d.textlength(txt,font=f); d.text((cx-tw/2,cy-size*scale*0.62),txt,font=f,fill=tc)
def steam(d,cx,cy,t,n=4,s=1.0):
    for k in range(n):
        ph=(t*0.7+k*0.25)%1; x=cx+(k-1.5)*46*s+math.sin(ph*6+k)*14*s; y=cy-ph*220*s; r=(20+ph*26)*s
        a=int(200*(1-ph)); 
        d.ellipse((x-r,y-r,x+r,y+r),fill=(255,255,255))
def burst(fr,cx,cy,t,col1,col2,n=18):
    d=ImageDraw.Draw(fr)
    for k in range(n):
        a0=math.radians(k*360/n+t*8); a1=math.radians((k+0.5)*360/n+t*8)
        d.polygon([(cx,cy),(cx+math.cos(a0)*2400,cy+math.sin(a0)*2400),(cx+math.cos(a1)*2400,cy+math.sin(a1)*2400)],fill=col1 if k%2 else col2)
# ---------- stall background ----------
def stall(fr,t,wall=(255,236,200),awn=((230,70,60),(255,250,240))):
    d=ImageDraw.Draw(fr); d.rectangle((0,0,W,H),fill=wall)
    for k in range(0,W+120,120):
        d.rectangle((k,0,k+60,0+0),fill=(0,0,0))
    # window + lanterns
    d.rounded_rectangle((690,520,990,820),radius=30,fill=(170,225,245),outline=K,width=6)
    d.line((840,520,840,820),fill=K,width=5); d.line((690,670,990,670),fill=K,width=5)
    for i,x in enumerate((120,960)):
        sw=math.sin(t*2+i)*10
        d.line((x,0,x+sw,230),fill=K,width=4); d.ellipse((x+sw-52,230,x+sw+52,360),fill=(225,50,50),outline=K,width=5)
        d.rectangle((x+sw-20,224,x+sw+20,238),fill=YEL)
    # awning
    for k in range(9):
        d.polygon([(k*135,0),(k*135+135,0),(k*135+135,170+(k%2)*0),(k*135+67,230),(k*135,170)],fill=awn[k%2],outline=K)
    # ground + counter
    d.rectangle((0,1300,W,H),fill=(190,140,90)); d.line((0,1300,W,1300),fill=K,width=6)
    for k in range(0,W,180): d.line((k,1300,k-60,H),fill=(160,115,70),width=4)
def counter(fr,t,y=1230):
    d=ImageDraw.Draw(fr)
    d.rounded_rectangle((60,y,W-60,y+110),radius=18,fill=(160,95,55),outline=K,width=6)
    d.rectangle((60,y+110,W-60,y+330),fill=(120,70,40),outline=K,width=6)
    for k in range(5): d.line((60+k*180,y+110,60+k*180,y+330),fill=(95,55,30),width=4)
def plate_food(fr,cx,cy,s,t):
    d=ImageDraw.Draw(fr)
    d.ellipse((cx-170*s,cy-28*s,cx+170*s,cy+26*s),fill=(255,255,255),outline=K,width=4)
    for k,sx in enumerate((-60,10)):
        d.rounded_rectangle((cx+(sx-26)*s,cy-170*s,cx+(sx+26)*s,cy+10*s),radius=int(24*s),fill=GOLD,outline=(120,70,20),width=4)
    d.ellipse((cx+90*s,cy-86*s,cx+250*s,cy+10*s),fill=(250,235,190),outline=K,width=4)
    d.chord((cx+90*s,cy-120*s,cx+250*s,cy-36*s),180,360,fill=(250,235,190),outline=K,width=4)
    steam(d,cx+170*s,cy-90*s,t,3,0.45*s)
def zoom(fr,z,fx=0.5,fy=0.5):
    if z<=1.001: return fr
    w=int(W/z); h=int(H/z); x=int((W-w)*fx); y=int((H-h)*fy)
    return fr.crop((x,y,x+w,y+h)).resize((W,H),Image.BILINEAR)
# ---------- timeline ----------
scenes=[(0,5.56),(5.56,7.85),(7.85,12.2),(12.2,18.3),(18.3,24.2),(24.2,29.3)]
SUBS=[(0.0,1.06,"น้องอ้นครับ!"),(1.06,3.26,"ปาท่องโก๋ที่เรากินกับโจ๊กทุกเช้า"),(3.26,5.56,"รู้ไหมว่าเรียกชื่อผิดมาตลอด?!"),
(5.56,7.85,"ลุงขายปาท่องโก๋ ถึงกับอึ้งเลย"),(7.85,8.99,"ปาท่องโก๋ตัวจริง"),(8.99,10.57,"เพี้ยนมาจากภาษาจีนว่า ไป๋ถังกาว"),
(10.57,12.2,"แปลว่า ขนมน้ำตาลขาว"),(12.2,13.54,"ทำจากแป้งข้าวเจ้ากับน้ำตาล"),(13.54,15.5,"แล้วเอาไปนึ่ง"),
(15.5,18.3,"หน้าตาเหมือนขนมถ้วยฟูสี่เหลี่ยม"),(18.3,20.05,"ส่วนแท่งทอดๆ ที่เรากินกัน"),(20.05,22.34,"ภาษาแต้จิ๋วเรียกว่า อิ้วจาก๊วย"),
(22.34,24.2,"แปลว่าขนมทอดน้ำมัน"),(24.2,26.17,"เรียกสลับกันมาตั้งนานแล้วนะ"),(26.17,27.2,"ชอบคลิปแบบนี้?"),(27.2,29.3,"กดติดตาม บ่าวอ้น อินดี้ ไว้เลยครับ!")]
def subtitle(d,t):
    for a,b,s in SUBS:
        if a<=t<b:
            size=66; f=font(size)
            while d.textlength(s,font=f)>960: size-=2; f=font(size)
            w=d.textlength(s,font=f)
            d.rounded_rectangle(((W-w)/2-30,1630,(W+w)/2+30,1630+size+50),radius=24,fill=(0,0,0))
            d.text(((W-w)/2,1645),s,font=f,fill=WHITE,stroke_width=4,stroke_fill=(0,0,0)); return
def tag(d):
    f=font(40); s="บ่าวอ้น อินดี้"; w=d.textlength(s,font=f)
    d.rounded_rectangle((W-w-90,H-130,W-30,H-62),radius=30,fill=(0,0,0))
    d.text((W-w-60,H-122),s,font=f,fill=YEL)
def render(i,t,lt):
    fr=Image.new("RGB",(W,H)); z=1.0; fx=0.5; fy=0.5
    if i==0:
        stall(fr,t); counter(fr,t); d=ImageDraw.Draw(fr)
        plate_food(fr,760,1230,1.5,t)
        sl=min(1,lt/0.45); x=-200+ (330+200)*(1-(1-sl)**3)
        aon(d,x,1500,1.45,t,"smile" if lt<3.2 else "shock",arm=(-50 if 1.06<lt<3.2 else None),look=1)
        d=ImageDraw.Draw(fr)
        popfit(d,300,"ปาท่องโก๋",190,1.06,lt,fill=YEL,stroke=12)
        if lt>3.26:
            sh=math.sin(lt*30)*5 if lt<4.4 else 0
            popfit(d,520+sh,"ชื่อผิด?!",170,3.26,lt,fill=RED,stroke=12)
        z=1+0.05*lt/5.56
    elif i==1:
        burst(fr,540,900,t,(255,225,120),(255,190,60)); d=ImageDraw.Draw(fr)
        s=pop(lt,0.0,0.3) or 0.01
        uncle(d,540,1500,2.0*min(s,1.05),t,"shock"); d=ImageDraw.Draw(fr)
        popfit(d,230,"!!",200,0.35,lt,fill=RED,stroke=12)
        popfit(d,520,"ลุงอึ้ง",120,0.6,lt,fill=WHITE,stroke=10)
        z=1+0.10*lt/2.29
    elif i==2:
        fr=grad((40,60,110),(20,120,140)); d=ImageDraw.Draw(fr)
        for k in range(14):
            x=(k*173+t*20)%W; y=(k*271)%900+300; d.ellipse((x-4,y-4,x+4,y+4),fill=(255,255,255))
        popfit(d,260,"ปาท่องโก๋ตัวจริง",110,0.0,lt,fill=WHITE,stroke=9)
        sl=min(1,lt/0.5); cx=1300-(1300-620)*(1-(1-sl)**3)
        cake(d,cx,740+math.sin(t*4)*10,1.45,t,"smile" if lt<3 else "proud"); 
        aon(d,200,1590,0.85,t,"think" if lt<2 else "shock",look=1); d=ImageDraw.Draw(fr)
        if lt>1.1: popfit(d,960,"ไป๋ถังกาว",150,1.13,lt,fill=YEL,stroke=10)
        if lt>3.6: popfit(d,1140,"= ขนมน้ำตาลขาว",86,3.6,lt,fill=WHITE,stroke=8)
        z=1+0.04*lt/4.35
    elif i==3:
        fr=grad((255,226,170),(255,180,120)); d=ImageDraw.Draw(fr)
        # sack
        if lt>0.0:
            p=pop(lt,0.0); cx,cy=300,640; s=p
            d.polygon([(cx-120*s,cy+150*s),(cx+120*s,cy+150*s),(cx+105*s,cy-110*s),(cx-105*s,cy-110*s)],fill=(235,215,170),outline=K)
            d.rectangle((cx-105*s,cy-130*s,cx+105*s,cy-100*s),fill=(200,170,120),outline=K)
            if s>0.6: text_c(d,cy-40*s,"แป้ง",int(70*s),fill=(120,70,30),stroke=0,cx=cx); text_c(d,cy+30*s,"ข้าวเจ้า",int(60*s),fill=(120,70,30),stroke=0,cx=cx)
        if lt>0.55:
            text_c(d,640,"+",120,fill=K,stroke=0,cx=540)
        if lt>0.9:
            p=pop(lt,0.9); cx,cy=790,680; s=p
            d.rounded_rectangle((cx-130*s,cy-20*s,cx+130*s,cy+110*s),radius=int(30*s),fill=(255,255,255),outline=K,width=5)
            for k in range(6): d.rectangle((cx-90*s+k*34*s,cy-60*s+(k%2)*22*s,cx-60*s+k*34*s,cy-20*s),fill=(245,245,250),outline=(150,150,160))
            text_c(d,cy+110*s,"น้ำตาล",int(60*s),fill=(120,70,30),stroke=0,cx=cx)
        # arrow
        if lt>1.5:
            q=min(1,(lt-1.5)/0.4); d.polygon([(540-50,880),(540+50,880),(540+50,880+60*q),(540+90,880+60*q),(540,880+150*q),(540-90,880+60*q),(540-50,880+60*q)],fill=RED,outline=K)
        # steamer
        if lt>1.6:
            p=pop(lt,1.6); cx,cy=540,1330; s=p
            lift=0 if lt<3.9 else -min(1,(lt-3.9)/0.4)*60
            d.rounded_rectangle((cx-230*s,cy-70*s,cx+230*s,cy+160*s),radius=int(24*s),fill=(205,150,80),outline=K,width=6)
            for k in range(1,6): d.line((cx-230*s+k*76*s,cy-70*s,cx-230*s+k*76*s,cy+160*s),fill=(150,100,50),width=4)
            if lt>3.0 and lt<4.0: pass
            d.rounded_rectangle((cx-250*s,cy-150*s+lift,cx+250*s,cy-60*s+lift),radius=int(40*s),fill=(225,175,100),outline=K,width=6)
            steam(d,cx,cy-150*s,t,4,1.0)
            if lt>3.9:
                q=min(1,(lt-3.9)/0.5); cake(d,cx,cy-260-q*60,1.0*q,t,"proud")
            if lt>1.9: popfit(d,890,"นึ่ง!",100,1.9,lt,fill=RED,stroke=8,cx=800)
        z=1+0.03*lt/6.1
    elif i==4:
        fr=grad((255,170,60),(225,70,50)); d=ImageDraw.Draw(fr)
        # wok on stove
        cx,cy=540,1250
        d.polygon([(cx-290,cy+250),(cx+290,cy+250),(cx+230,cy+60),(cx-230,cy+60)],fill=(60,60,70),outline=K)
        for k in range(7):
            fl=int(math.sin(t*12+k)*18); x=cx-190+k*63
            d.polygon([(x-26,cy+250),(x+26,cy+250),(x,cy+170-fl)],fill=(255,150,30) if k%2 else YEL)
        d.chord((cx-300,cy-190,cx+300,cy+110),0,180,fill=(35,35,40),outline=K,width=6)
        d.ellipse((cx-300,cy-190,cx+300,cy-30),fill=(60,60,70),outline=K,width=6)
        d.ellipse((cx-270,cy-175,cx+270,cy-50),fill=(235,160,40))
        for k in range(8):
            ph=(t*1.3+k*0.37)%1; d.ellipse((cx-200+k*55-10,cy-130-ph*40,cx-200+k*55+10,cy-110-ph*40),fill=(255,230,150),outline=(200,130,30))
        im,pos=sticks(d,0,0,1.3,t,"proud" if lt<3 else "laugh",rot=math.sin(t*3)*6)
        fr.paste(im,(540-int(210*1.3),cy-220-int(210*1.3)+int(math.sin(t*4)*10)),im); d=ImageDraw.Draw(fr)
        popfit(d,300,"แท่งทอดที่เรากิน",100,0.0,lt,fill=WHITE,stroke=9)
        if lt>3.0: popfit(d,470,"อิ้วจาก๊วย",150,3.1,lt,fill=YEL,stroke=11)
        if lt>3.95: popfit(d,660,"= ขนมทอดน้ำมัน",88,4.0,lt,fill=WHITE,stroke=8)
        z=1+0.04*lt/5.9
    else:
        stall(fr,t,wall=(200,240,235),awn=((40,150,150),(255,250,240))); counter(fr,t); d=ImageDraw.Draw(fr)
        aon(d,300,1520,1.5,t,"laugh"); uncle(d,780,1520,1.5,t,"laugh"); d=ImageDraw.Draw(fr)
        if 0.3<lt<1.95: popfit(d,330,"เรียกสลับกัน",130,0.3,lt,fill=YEL,stroke=10)
        if 0.5<lt<1.95: popfit(d,520,"มาตั้งนาน!",120,0.5,lt,fill=WHITE,stroke=10)
        if lt>=1.95: popfit(d,330,"ชอบคลิปแบบนี้?",120,1.97,lt,fill=YEL,stroke=10)
        if lt>=2.9:
            p=pop(lt,2.9); sc=max(0.05,min(p,1.1)); bw,bh=int(760*sc),int(190*sc)
            d.rounded_rectangle((540-bw//2,620-bh//2,540+bw//2,620+bh//2),radius=bh//2,fill=WHITE,outline=K,width=6)
            f=font(int(92*sc)); w=d.textlength("กดติดตาม",font=f); d.text((540-w/2,620-int(66*sc)),"กดติดตาม",font=f,fill=RED)
            fit(d,760,"บ่าวอ้น อินดี้",100,fill=YEL,stroke=10)
        z=1.0
    fr=zoom(fr,z,fx,fy); d=ImageDraw.Draw(fr); tag(d); subtitle(d,t)
    return fr
if __name__=="__main__":
    mode=sys.argv[3] if len(sys.argv)>3 else "video"
    if mode=="stills":
        pts=[(0,0.5),(0,2.2),(0,4.4),(1,1.5),(2,1.5),(2,4.0),(3,1.5),(3,5.0),(4,1.0),(4,5.0),(5,1.0),(5,4.0)]
        for n,(i,lt) in enumerate(pts):
            a,b=scenes[i]; render(i,a+lt,lt).save(f"{B}/cs{n}.jpg",quality=85)
        sys.exit()
    parts=[]
    for i,(a,b) in enumerate(scenes):
        n=round((b-a)*FPS); tmp=f"{B}/c{i}.tmp.mp4"; fin=f"{B}/c{i}.mp4"
        p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
            "-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p",tmp],stdin=subprocess.PIPE)
        for k in range(n):
            lt=k/FPS; p.stdin.write(render(i,a+lt,lt).convert("RGB").tobytes())
        p.stdin.close(); assert p.wait()==0; os.rename(tmp,fin); parts.append(fin)
    with open(f"{B}/clist.txt","w") as f:
        for x in parts: f.write(f"file '{x}'\n")
    subprocess.run(["ffmpeg","-y","-loglevel","error","-f","concat","-safe","0","-i",f"{B}/clist.txt","-i",AUDIO,
        "-map","0:v","-map","1:a","-c:v","copy","-c:a","aac","-b:a","160k","-shortest","-movflags","+faststart",OUT],check=True)
