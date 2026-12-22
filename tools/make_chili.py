# Cartoon-story clip: พริกไม่ใช่ของไทยดั้งเดิม (น้องอ้น + ป้าแม่ค้า + น้องพริก) - dusk market palette
import sys, os, math, subprocess
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_patongko import *   # helpers: grad,text_c,fit,pop,popfit,bubble,aon,eyes,mouth,brows,burst,steam,zoom,font
import make_patongko as P
PINK=(255,90,150); PURP=(70,40,110); CH=(225,35,45); CHD=(130,15,25); GRN=(60,170,80)
def bez(p0,p1,p2,u): return ((1-u)**2*p0[0]+2*(1-u)*u*p1[0]+u*u*p2[0],(1-u)**2*p0[1]+2*(1-u)*u*p1[1]+u*u*p2[1])
def pod(t,s,mood,rot,col=CH,coln=CHD,length=190,thick=46,stem=True):
    S=int(460*s); im=Image.new("RGBA",(S,S),(0,0,0,0)); g=ImageDraw.Draw(im); c=S/2
    p0=(c-10*s,c-length*s); p1=(c+90*s,c-10*s); p2=(c-30*s,c+length*s)
    pts=[bez(p0,p1,p2,u/40) for u in range(41)]
    for k,(x,y) in enumerate(pts):
        r=thick*s*(1-0.78*(k/40)**1.6)+4*s; g.ellipse((x-r-4*s,y-r-4*s,x+r+4*s,y+r+4*s),fill=(40,10,10))
    for k,(x,y) in enumerate(pts):
        r=thick*s*(1-0.78*(k/40)**1.6)+4*s; g.ellipse((x-r,y-r,x+r,y+r),fill=col)
    hx,hy=pts[8]; g.ellipse((hx-30*s,hy-28*s,hx-6*s,hy+10*s),fill=(255,255,255,70))
    if stem:
        g.polygon([(p0[0]-34*s,p0[1]+4*s),(p0[0]+34*s,p0[1]+4*s),(p0[0]+16*s,p0[1]-46*s),(p0[0]-6*s,p0[1]-60*s)],fill=GRN,outline=(20,80,30))
    fx,fy=pts[12]; eyes(g,fx,fy-6*s,s*0.85,t,gap=26,off=0.4,r=14); mouth(g,fx,fy+30*s,s*0.8,mood,t)
    for sx in (-1,1): g.ellipse((fx+sx*44*s-9*s,fy+14*s,fx+sx*44*s+9*s,fy+28*s),fill=(255,150,150))
    return im.rotate(rot,resample=Image.BICUBIC)
def paste_c(fr,im,cx,cy): fr.paste(im,(int(cx-im.width/2),int(cy-im.height/2)),im)
def ball(fr,cx,cy,s,t,kind,mood="smile",rot=0):
    S=int(380*s); im=Image.new("RGBA",(S,S),(0,0,0,0)); g=ImageDraw.Draw(im); c=S//2
    if kind=="pepper":
        g.ellipse((c-100*s,c-100*s,c+100*s,c+100*s),fill=(55,55,62),outline=(15,15,18),width=max(2,int(5*s)))
        for a in range(0,360,60): g.arc((c-80*s,c-80*s,c+80*s,c+80*s),a,a+25,fill=(95,95,105),width=max(2,int(4*s)))
        g.ellipse((c-70*s,c-80*s,c-40*s,c-50*s),fill=(130,130,140))
    elif kind=="ginger":
        for dx,dy,r in((0,20,85),(-90,-10,55),(85,-25,60),(-30,-80,50),(35,-95,45)):
            g.ellipse((c+(dx-r)*s,c+(dy-r)*s,c+(dx+r)*s,c+(dy+r)*s),fill=(222,178,110),outline=(120,80,30),width=max(2,int(5*s)))
        g.ellipse((c-80*s,c-60*s,c+80*s,c+100*s),fill=(222,178,110))
    elif kind=="dilpli":
        for k in range(30):
            y=c-150*s+k*10*s; r=(58-abs(k-15)*1.2)*s
            g.ellipse((c-r,y-18*s,c+r,y+18*s),fill=(120,70,40),outline=(60,30,15),width=max(1,int(3*s)))
    eyes(g,c,c-16*s,s*0.95,t,gap=34,off=0.7,r=15); mouth(g,c,c+26*s,s*0.9,mood,t)
    for sx in (-1,1): g.ellipse((c+sx*60*s-10*s,c+2*s,c+sx*60*s+10*s,c+18*s),fill=(250,150,150))
    im=im.rotate(rot,resample=Image.BICUBIC); paste_c(fr,im,cx,cy)
def aunt(d,cx,gy,s,t,mood="smile",pound=False):
    bob=math.sin(t*2.5)*2*s; gy+=bob; sk=(240,195,155); k=P.K
    for sx in (-1,1):
        d.rounded_rectangle((cx+sx*28*s-18*s,gy-80*s,cx+sx*28*s+18*s,gy-8*s),radius=int(8*s),fill=(120,60,120),outline=k,width=max(2,int(4*s)))
        d.ellipse((cx+sx*28*s-27*s,gy-24*s,cx+sx*28*s+31*s,gy+4*s),fill=(60,45,40),outline=k,width=max(2,int(4*s)))
    up=(mood=="shock")
    for sx in (-1,1):
        sh=(cx+sx*66*s,gy-190*s)
        if up: a=math.radians((-75 if sx>0 else -105)+math.sin(t*14)*8)
        elif pound and sx>0: a=math.radians(-55+math.sin(t*9)*35)
        else: a=math.radians(80 if sx>0 else 100)
        e=(sh[0]+math.cos(a)*100*s,sh[1]+math.sin(a)*100*s)
        d.line((*sh,*e),fill=(255,120,170),width=int(32*s)); d.ellipse((e[0]-18*s,e[1]-18*s,e[0]+18*s,e[1]+18*s),fill=sk,outline=k,width=max(2,int(3*s)))
        if pound and sx>0: d.line((e[0],e[1],e[0]+10*s,e[1]+120*s),fill=(150,100,60),width=int(20*s))
    d.rounded_rectangle((cx-72*s,gy-218*s,cx+72*s,gy-68*s),radius=int(30*s),fill=(255,120,170),outline=k,width=max(2,int(4*s)))
    d.polygon([(cx-60*s,gy-150*s),(cx+60*s,gy-150*s),(cx+68*s,gy-68*s),(cx-68*s,gy-68*s)],fill=(255,255,255),outline=k)
    hy=gy-305*s
    d.ellipse((cx-30*s,hy-150*s,cx+30*s,hy-90*s),fill=(30,25,30),outline=k,width=max(2,int(3*s)))
    d.ellipse((cx-90*s,hy-90*s,cx+90*s,hy+84*s),fill=sk,outline=k,width=max(2,int(4*s)))
    d.pieslice((cx-92*s,hy-96*s,cx+92*s,hy+20*s),180,360,fill=(30,25,30))
    eyes(d,cx,hy-8*s,s,t,gap=36,shock=(mood=="shock"),off=1.3,r=15); brows(d,cx,hy-48*s,s,"shock" if mood=="shock" else "smile")
    for sx in (-1,1): d.ellipse((cx+sx*60*s-16*s,hy+12*s,cx+sx*60*s+16*s,hy+34*s),fill=(250,150,140))
    d.ellipse((cx-8*s,hy+4*s,cx+8*s,hy+20*s),fill=(225,170,130))
    if mood=="shock": d.ellipse((cx-17*s,hy+40*s,cx+17*s,hy+76*s),fill=(90,20,30),outline=k,width=max(2,int(4*s)))
    elif mood=="laugh":
        o=int(abs(math.sin(t*14))*10*s); d.chord((cx-38*s,hy+34*s,cx+38*s,hy+76*s+o),0,180,fill=(120,20,35),outline=k,width=max(2,int(4*s)))
    else: d.arc((cx-32*s,hy+30*s,cx+32*s,hy+66*s),15,165,fill=k,width=max(3,int(6*s)))
    if mood=="shock":
        for sx in (-1,1): d.ellipse((cx+sx*104*s-6*s,hy-60*s+math.sin(t*9)*5*s,cx+sx*104*s+8*s,hy-30*s+math.sin(t*9)*5*s),fill=(120,200,255))
def mortar(fr,cx,cy,s,t):
    d=ImageDraw.Draw(fr); k=P.K
    d.chord((cx-150*s,cy-120*s,cx+150*s,cy+120*s),0,180,fill=(170,170,178),outline=k,width=5)
    d.ellipse((cx-150*s,cy-150*s,cx+150*s,cy-90*s),fill=(120,120,130),outline=k,width=5)
    d.rectangle((cx-70*s,cy+110*s,cx+70*s,cy+150*s),fill=(130,130,138),outline=k,width=5)
    for i in range(5): d.ellipse((cx-80*s+i*38*s,cy-135*s,cx-50*s+i*38*s,cy-105*s),fill=CH)
def market(fr,t):
    fr.paste(grad((60,35,105),(255,140,90)),(0,0)); d=ImageDraw.Draw(fr)
    d.ellipse((780,330,980,530),fill=(255,225,150))
    for k,(x,w,h) in enumerate(((0,240,520),(240,200,430),(440,260,560),(700,180,470),(880,220,520))):
        d.rectangle((x,1180-h,x+w,1180),fill=(50,28,85) if k%2 else (65,38,100))
        for r in range(3):
            for c in range(2): d.rectangle((x+30+c*80,1180-h+60+r*110,x+70+c*80,1180-h+110+r*110),fill=(255,220,120) if (r+c+k)%3 else (90,60,130))
    d.line((0,330,W,380),fill=(20,10,30),width=4)
    for i in range(10):
        x=i*120+30; y=330+i*5.5+math.sin(t*3+i)*3; d.ellipse((x-16,y,x+16,y+34),fill=(255,230,130) if i%2 else (255,150,200))
    d.rectangle((0,1180,W,H),fill=(80,50,60)); d.line((0,1180,W,1180),fill=(20,10,20),width=6)
    for x in range(0,W,160): d.line((x,1180,x-80,H),fill=(100,66,76),width=4)
def table(fr,y=1380):
    d=ImageDraw.Draw(fr); d.rounded_rectangle((40,y,W-40,y+90),radius=18,fill=(200,120,60),outline=P.K,width=6)
    d.rectangle((60,y+90,W-60,y+240),fill=(150,85,45),outline=P.K,width=6)
def ocean(fr,t):
    fr.paste(grad((120,210,240),(255,225,170)),(0,0)); d=ImageDraw.Draw(fr)
    d.ellipse((120,260,320,460),fill=(255,245,200))
    for i in range(4):
        x=(i*330+t*25)%1500-250; y=330+i*60; d.ellipse((x,y,x+260,y+70),fill=(255,255,255)); d.ellipse((x+60,y-40,x+220,y+50),fill=(255,255,255))
    for k in range(5):
        y=900+k*140; col=(30+k*14,120+k*10,190+k*8); d.rectangle((0,y,W,H),fill=col)
        pts=[(x,y+math.sin(x/70+t*2+k)*14) for x in range(0,W+40,40)]
        d.polygon(pts+[(W,H),(0,H)],fill=col)
def ship(fr,cx,cy,s,t):
    d=ImageDraw.Draw(fr); k=P.K; r=math.sin(t*2.2)*4
    d.polygon([(cx-210*s,cy),(cx+210*s,cy),(cx+150*s,cy+110*s),(cx-150*s,cy+110*s)],fill=(150,80,40),outline=k)
    d.line((cx,cy,cx,cy-340*s),fill=k,width=int(10*s))
    d.polygon([(cx+10*s,cy-330*s),(cx+190*s,cy-60*s),(cx+10*s,cy-60*s)],fill=(255,250,240),outline=k)
    d.polygon([(cx-10*s,cy-280*s),(cx-150*s,cy-60*s),(cx-10*s,cy-60*s)],fill=(255,240,200),outline=k)
def pin_label(d,cx,y,txt,size,col,fill=WHITE):
    f=font(size); w=d.textlength(txt,font=f)+60
    d.rounded_rectangle((cx-w/2,y,cx+w/2,y+size+40),radius=30,fill=col,outline=P.K,width=6)
    d.text((cx-w/2+30,y+12),txt,font=f,fill=fill)
scenes=[(0,6.0),(6.0,9.75),(9.75,14.2),(14.2,16.85),(16.85,21.35),(21.35,25.4),(25.4,29.25),(29.25,33.85),(33.85,36.9)]
SUBS=[(0.0,0.8,"น้องอ้นครับ!"),(1.0,3.15,"รู้ไหม พริกในส้มตำที่เรากินทุกวัน"),(3.15,5.95,"ไม่ใช่ของไทยดั้งเดิมนะ!"),
(6.1,7.55,"วันนี้น้องอ้นไปตลาดเย็น"),(7.65,9.75,"เห็นป้าแม่ค้าตำพริกอยู่ในครก"),(9.75,10.5,"เลยถามว่า"),(10.6,11.25,"ป้าครับ"),
(11.35,12.55,"สมัยก่อนไม่มีพริก"),(12.6,14.15,"คนไทยกินเผ็ดด้วยอะไรเหรอ?"),(14.3,15.75,"ป้าถึงกับอึ้งไปเลย!"),(15.9,16.8,"ความจริงคือ"),
(16.9,19.0,"พริกเดินทางมาจากทวีปอเมริกา"),(19.0,21.3,"แล้วถึงมาเมืองไทยสมัยอยุธยาโน่น!"),(21.4,22.2,"ก่อนหน้านั้น"),
(22.25,25.35,"ความเผ็ดมาจาก พริกไทย ดีปลี แล้วก็ขิง"),(25.4,26.3,"แล้วรู้ไหม"),(26.3,29.2,"ชื่อพริกไทยน่ะ ก็ไม่ได้แปลว่าพริกของคนไทยด้วยนะ"),
(30.15,33.6,"สรุปคือ พริกที่เรารักกันนักหนา มาทีหลังเพื่อนเลย!"),(33.9,34.9,"ชอบคลิปแบบนี้"),(34.9,36.9,"กดติดตาม บ่าวอ้น อินดี้ ไว้เลยครับ!")]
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
    d.rounded_rectangle((30,H-130,w+90,H-62),radius=30,fill=(0,0,0)); d.text((60,H-122),s,font=f,fill=YEL)
def render(i,t,lt):
    fr=Image.new("RGB",(W,H)); z=1.0; fx=.5; fy=.5
    if i==0:
        market(fr,t); d=ImageDraw.Draw(fr)
        sl=min(1,lt/0.5); x=-220+(300+220)*(1-(1-sl)**3)
        aon(d,x,1500,1.5,t,"smile" if lt<3.1 else "shock",arm=(-50 if 1.0<lt<3.1 else None),look=1)
        table(fr)
        for kx,rot in ((820,-12),(930,18)):
            q=pop(lt,1.1+(kx-820)/400)
            if q>0: paste_c(fr,pod(t,0.8*q,"smile",rot+math.sin(t*4)*6),kx,1260)
        d=ImageDraw.Draw(fr)
        # title sticker (pink tilted)
        if lt>0.7:
            p=pop(lt,0.7); st=Image.new("RGBA",(900,300),(0,0,0,0)); g=ImageDraw.Draw(st)
            g.rounded_rectangle((10,10,890,290),radius=60,fill=PINK,outline=(255,255,255),width=12)
            fit(g,50,"พริกมาจากไหน?!",150,fill=WHITE,stroke=10,sc=(120,20,70),cx=450,maxw=800)
            st=st.rotate(-6+math.sin(t*3)*2,resample=Image.BICUBIC).resize((int(900*p),int(300*p)))
            paste_c(fr,st,540,520)
        if lt>3.2:
            sh=math.sin(lt*30)*5 if lt<4.4 else 0
            popfit(d,740+sh,"ไม่ใช่ของไทย?!",130,3.2,lt,fill=YEL,stroke=12,sc=(70,20,90))
        z=1+0.05*lt/6
    elif i==1:
        market(fr,t); d=ImageDraw.Draw(fr)
        aunt(d,820,1500,1.35,t,"smile",pound=True)
        sl=min(1,lt/0.6); x=-200+(330+200)*(1-(1-sl)**3); aon(d,x,1500,1.35,t,"smile",look=1); table(fr); mortar(fr,760,1400,1.1,t); d=ImageDraw.Draw(fr)
        popfit(d,300,"ตลาดเย็น",150,0.2,lt,fill=YEL,stroke=12,sc=(70,20,90))
        if lt>1.6: popfit(d,500,"ป้าตำพริก!",120,1.7,lt,fill=WHITE,stroke=10,sc=(70,20,90))
        z=1+0.06*lt/3.75; fx=0.6
    elif i==2:
        market(fr,t); d=ImageDraw.Draw(fr)
        aunt(d,820,1500,1.35,t,"smile"); aon(d,330,1500,1.35,t,"think" if lt>0.8 else "smile",arm=(-60 if lt>0.8 else None),look=1); table(fr); mortar(fr,760,1400,1.1,t); d=ImageDraw.Draw(fr)
        if lt>0.2: bubble(fr,330,640,520,170,"ป้าครับ!",90,scale=pop(lt,0.2),tail=(0,1)); 
        if lt>1.5: bubble(fr,540,840,860,170,"ไม่มีพริก? กินเผ็ดด้วยอะไร",70,fill=(255,245,200),scale=pop(lt,1.5),tail=(-1,1))
        if lt>2.0: popfit(ImageDraw.Draw(fr),170,"???",230,2.0,lt,fill=YEL,stroke=14,sc=(70,20,90))
        z=1+0.04*lt/4.45
    elif i==3:
        burst(fr,540,900,t,(255,160,200),(255,100,160)); d=ImageDraw.Draw(fr)
        s=pop(lt,0.0,0.3) or 0.01
        aunt(d,540,1520,2.0*min(s,1.05),t,"shock"); d=ImageDraw.Draw(fr)
        popfit(d,230,"!!",220,0.3,lt,fill=WHITE,stroke=14,sc=(150,20,80))
        popfit(d,520,"ป้าอึ้ง",130,0.7,lt,fill=YEL,stroke=12,sc=(150,20,80))
        z=1+0.10*lt/2.65
    elif i==4:
        ocean(fr,t); d=ImageDraw.Draw(fr)
        pin_label(d,300,260,"อเมริกา",80,(40,130,90)); pin_label(d,790,260,"อยุธยา",80,(200,80,50))
        sl=min(1,lt/4.4); cx=250+(830-250)*(sl**1.1); cy=1050+math.sin(t*2.2)*10
        ship(fr,cx,cy,1.4,t); paste_c(fr,pod(t,0.55,"smile",math.sin(t*3)*8+20),cx-110,cy-150); d=ImageDraw.Draw(fr)
        if lt>0.2: popfit(d,400,"พริกขึ้นเรือ!",130,0.3,lt,fill=WHITE,stroke=12,sc=(20,90,130))
        if lt>2.1: popfit(d,590,"สมัยอยุธยา",120,2.1,lt,fill=YEL,stroke=12,sc=(20,90,130))
        z=1+0.03*lt/4.5
    elif i==5:
        fr.paste(grad((20,90,70),(130,200,110)),(0,0)); d=ImageDraw.Draw(fr)
        for k in range(12):
            x=(k*97+t*10)%W; d.ellipse((x-30,150+(k*131)%900-14,x+30,150+(k*131)%900+14),fill=(160,230,140))
        d.rectangle((0,1250,W,H),fill=(110,70,40)); d.line((0,1250,W,1250),fill=P.K,width=6)
        popfit(d,230,"ก่อนหน้านั้น...",120,0.0,lt,fill=WHITE,stroke=10,sc=(10,60,40))
        for n,(kind,x,lab,st) in enumerate((("pepper",230,"พริกไทย",0.9),("dilpli",540,"ดีปลี",1.9),("ginger",850,"ขิง",3.0))):
            q=pop(lt,st)
            if q>0:
                bounce=abs(math.sin((lt-st)*5))*30 if lt-st<1.0 else 0
                ball(fr,x,950-bounce,1.0*q,t,kind,"smile",rot=math.sin(t*4+n)*5)
                d=ImageDraw.Draw(fr); pin_label(d,x,1180,lab,70,(255,255,255),fill=(20,80,50))
        d=ImageDraw.Draw(fr)
        if lt>3.4: popfit(d,380,"เผ็ดได้เหมือนกัน!",110,3.4,lt,fill=YEL,stroke=10,sc=(10,60,40))
        aon(d,540,1590,0.55,t,"smile"); z=1+0.03*lt/4
    elif i==6:
        fr.paste(grad((255,230,120),(255,150,90)),(0,0)); d=ImageDraw.Draw(fr)
        popfit(d,230,"แล้วรู้ไหม?",130,0.0,lt,fill=WHITE,stroke=12,sc=(150,50,20))
        ball(fr,360,1000,1.5,t,"pepper","shock" if lt>1.2 else "smile",rot=math.sin(t*4)*5); d=ImageDraw.Draw(fr)
        if lt>0.9: bubble(fr,640,640,620,200,"ชื่อฉันมีคำว่า ไทย!",66,scale=pop(lt,0.9),tail=(-1,1))
        if lt>1.0: popfit(d,1320,"พริกไทย",170,1.0,lt,fill=(60,40,40),stroke=0,cx=400,maxw=700)
        if lt>2.0: popfit(d,1480,"แต่ไม่ได้แปลว่า พริกของคนไทย?",56,2.1,lt,fill=(150,30,40),stroke=0,maxw=980)
        aon(d,900,1250,0.7,t,"think",look=-1); z=1+0.04*lt/3.85
    elif i==7:
        market(fr,t); d=ImageDraw.Draw(fr)
        aunt(d,820,1500,1.35,t,"laugh"); aon(d,300,1500,1.35,t,"laugh"); table(fr); mortar(fr,760,1400,1.1,t); d=ImageDraw.Draw(fr)
        c=pod(t,0.7,"smile",-8+math.sin(t*5)*6); paste_c(fr,c,545,1090)
        if lt>0.9: popfit(d,320,"สรุปคือ",110,0.9,lt,fill=WHITE,stroke=10,sc=(70,20,90))
        if lt>1.9: popfit(d,470,"พริกมาทีหลัง",150,2.0,lt,fill=YEL,stroke=12,sc=(70,20,90))
        if lt>3.0: popfit(d,650,"เพื่อนเลย!",150,3.0,lt,fill=PINK,stroke=12,sc=WHITE)
        z=1+0.04*lt/4.6
    else:
        burst(fr,540,800,t,(120,70,190),(170,100,230),n=20); d=ImageDraw.Draw(fr)
        aon(d,300,1520,1.45,t,"laugh"); paste_c(fr,pod(t,1.0,"laugh",10+math.sin(t*6)*8),800,1230); d=ImageDraw.Draw(fr)
        if lt<1.0: popfit(d,330,"ชอบคลิปแบบนี้?",120,0.0,lt,fill=YEL,stroke=12,sc=(60,20,100))
        else:
            p=pop(lt,1.0); sc=max(0.05,min(p,1.1)); bw,bh=int(760*sc),int(190*sc)
            d.rounded_rectangle((540-bw//2,520-bh//2,540+bw//2,520+bh//2),radius=bh//2,fill=WHITE,outline=P.K,width=6)
            f=font(int(92*sc)); w=d.textlength("กดติดตาม",font=f); d.text((540-w/2,520-int(66*sc)),"กดติดตาม",font=f,fill=RED)
            fit(d,660,"บ่าวอ้น อินดี้",100,fill=YEL,stroke=10,sc=(60,20,100))
    fr=zoom(fr,z,fx,fy); d=ImageDraw.Draw(fr); tag(d); subtitle(d,t)
    return fr
def do_scene(i):
    a,b=scenes[i]; n=round((b-a)*FPS); tmp=f"{B}/d{i}.tmp.mp4"; fin=f"{B}/d{i}.mp4"
    p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
        "-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p",tmp],stdin=subprocess.PIPE)
    for k in range(n):
        lt=k/FPS; p.stdin.write(render(i,a+lt,lt).convert("RGB").tobytes())
    p.stdin.close(); assert p.wait()==0; os.rename(tmp,fin); return fin
if __name__=="__main__":
    mode=sys.argv[3] if len(sys.argv)>3 else "video"
    if mode=="stills":
        pts=[(0,1.0),(0,4.4),(1,2.0),(2,2.2),(3,1.5),(4,1.5),(4,3.8),(5,2.0),(5,3.8),(6,1.5),(7,3.5),(8,2.0)]
        for n,(i,lt) in enumerate(pts):
            a,b=scenes[i]; render(i,a+lt,lt).save(f"{B}/cs{n}.jpg",quality=80)
        sys.exit()
    with Pool(min(os.cpu_count(),len(scenes))) as pl: parts=pl.map(do_scene,range(len(scenes)))
    with open(f"{B}/dlist.txt","w") as f:
        for x in parts: f.write(f"file '{x}'\n")
    subprocess.run(["ffmpeg","-y","-loglevel","error","-f","concat","-safe","0","-i",f"{B}/dlist.txt","-i",AUDIO,
        "-map","0:v","-map","1:a","-c:v","copy","-c:a","aac","-b:a","160k","-shortest","-movflags","+faststart",OUT],check=True)
