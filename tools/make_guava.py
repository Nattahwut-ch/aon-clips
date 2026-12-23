# Cartoon-story clip: ทำไมผลไม้ชื่อ "ฝรั่ง" (น้องอ้น + ลุงใจดีเจ้าของสวน + น้องฝรั่ง + กะลาสีโปรตุเกส) - sunny lime-green orchard / blue sea palette
import sys, os, math, subprocess
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_patongko import *
GUA=(170,214,80); GUAD=(138,186,56); LEAF=(70,160,70); WOOD=(150,100,55); WOODD=(100,62,30); SEA=(40,150,200)
def paste_c(fr,im,cx,cy): fr.paste(im,(int(cx-im.width/2),int(cy-im.height/2)),im)
def lerp(a,b,u): u=max(0,min(1,u)); return tuple(int(a[i]*(1-u)+b[i]*u) for i in range(3))
def lw(s,m=2): return max(m,int(s))
# ---------- backgrounds ----------
def tree(d,x,base,s,seed=0,fruit=True):
    d.rectangle((x-18*s,base-190*s,x+18*s,base),fill=WOOD,outline=K,width=lw(4*s))
    for ox,oy,r in ((-80,-250,95),(80,-250,95),(0,-320,115),(-30,-210,90),(40,-200,85)):
        d.ellipse((x+(ox-r)*s,base+(oy-r)*s,x+(ox+r)*s,base+(oy+r)*s),fill=(70,170,80),outline=K,width=lw(4*s))
    if fruit:
        for k in range(7):
            fx=x+(((k*53+seed*17)%180)-90)*s; fy=base+(-190-((k*37+seed*11)%170))*s
            d.ellipse((fx-17*s,fy-20*s,fx+17*s,fy+20*s),fill=GUA,outline=K,width=lw(3*s))
def orchard(fr,t):
    fr.paste(grad((140,215,255),(255,250,200)),(0,0)); d=ImageDraw.Draw(fr)
    # sun with rotating rays
    for k in range(14):
        a=math.radians(k*360/14+t*6); d.polygon([(190,300),(190+math.cos(a-0.07)*700,300+math.sin(a-0.07)*700),(190+math.cos(a+0.07)*700,300+math.sin(a+0.07)*700)],fill=(255,248,190))
    d.ellipse((90,200,290,400),fill=(255,225,70),outline=(255,170,30),width=6)
    for i in range(4):  # clouds
        x=(i*380+t*16)%1700-300; y=190+i*110
        d.ellipse((x,y,x+280,y+70),fill=WHITE); d.ellipse((x+60,y-36,x+210,y+44),fill=WHITE)
    # far hills
    off=(t*8)%1080
    for k in range(-1,2):
        bx=k*1080-off
        d.polygon([(bx,1150)]+[(bx+x,1000-math.sin(x/1080*math.pi*3)*70) for x in range(0,1100,60)]+[(bx+1080,1150)],fill=(150,215,120))
    # mid tree row (parallax)
    off2=(t*30)%360
    for k in range(-1,5):
        tree(d,k*360+80-off2,1330,0.75,seed=k%5,fruit=False)
    # ground
    d.rectangle((0,1330,W,H),fill=(110,195,75)); d.line((0,1330,W,1330),fill=K,width=6)
    for k in range(0,W+200,150):
        x=(k-t*60)%(W+200)-100; d.ellipse((x,1500,x+90,1535),fill=(90,170,60))
    for k in range(9):
        x=(k*137+40)%W; y=1400+(k*61)%380
        d.ellipse((x-10,y-10,x+10,y+10),fill=(255,250,120 if k%2 else 255)); d.ellipse((x-4,y-4,x+4,y+4),fill=(255,140,60))
def sea(fr,t,top=(255,215,160),mid=(120,205,235)):
    fr.paste(grad(top,mid),(0,0)); d=ImageDraw.Draw(fr)
    d.ellipse((760,250,980,470),fill=(255,235,120),outline=(255,170,40),width=6)
    for i in range(4):
        x=(i*400-t*20)%1700-300; y=220+i*130
        d.ellipse((x,y,x+300,y+70),fill=(255,245,235)); d.ellipse((x+70,y-34,x+220,y+44),fill=(255,245,235))
    d.rectangle((0,1050,W,H),fill=SEA)
    for r,(c,yy,amp) in enumerate(((  (70,170,215),1090,14),((50,150,205),1250,18),((30,125,185),1450,22))):
        pts=[(x,yy+math.sin((x+t*(120+r*60))/90)*amp) for x in range(0,W+60,40)]
        d.polygon(pts+[(W,H),(0,H)],fill=c)
        d.line(pts,fill=(210,240,250),width=5)
# ---------- characters ----------
def farmer(d,cx,gy,s,t,mood="smile"):
    bob=math.sin(t*2.5)*2*s; gy+=bob; sk=(235,190,150); k=K
    for sx in (-1,1):
        d.rounded_rectangle((cx+sx*28*s-18*s,gy-80*s,cx+sx*28*s+18*s,gy-8*s),radius=int(8*s),fill=(110,90,60),outline=k,width=lw(4*s))
        d.ellipse((cx+sx*28*s-27*s,gy-24*s,cx+sx*28*s+31*s,gy+4*s),fill=(60,45,40),outline=k,width=lw(4*s))
    up=mood in("laugh","shock")
    for sx in (-1,1):
        sh=(cx+sx*66*s,gy-190*s)
        a=math.radians((-75 if sx>0 else -105)+(math.sin(t*12)*10 if mood=="laugh" else 0)) if up else math.radians(80 if sx>0 else 100)
        e=(sh[0]+math.cos(a)*100*s,sh[1]+math.sin(a)*100*s)
        d.line((*sh,*e),fill=(120,175,85),width=int(32*s)); d.ellipse((e[0]-18*s,e[1]-18*s,e[0]+18*s,e[1]+18*s),fill=sk,outline=k,width=lw(3*s))
    d.rounded_rectangle((cx-72*s,gy-218*s,cx+72*s,gy-68*s),radius=int(30*s),fill=(120,175,85),outline=k,width=lw(4*s))
    d.polygon([(cx-60*s,gy-150*s),(cx-20*s,gy-150*s),(cx-20*s,gy-100*s),(cx-60*s,gy-100*s)],fill=(95,150,65),outline=k)  # pocket
    hy=gy-305*s
    for sx in (-1,1): d.ellipse((cx+sx*78*s-22*s,hy-52*s,cx+sx*78*s+22*s,hy+6*s),fill=sk,outline=k,width=lw(3*s))
    d.ellipse((cx-86*s,hy-84*s,cx+86*s,hy+84*s),fill=sk,outline=k,width=lw(4*s))
    eyes(d,cx,hy-8*s,s,t,gap=34,shock=(mood=="shock"),off=1.1,r=15)
    brows(d,cx,hy-46*s,s,"shock" if mood=="shock" else "smile")
    d.ellipse((cx-22*s,hy+2*s,cx+22*s,hy+24*s),fill=(220,160,125))
    d.chord((cx-66*s,hy+12*s,cx,hy+52*s),180,360,fill=(235,235,235),outline=k,width=lw(3*s))
    d.chord((cx,hy+12*s,cx+66*s,hy+52*s),180,360,fill=(235,235,235),outline=k,width=lw(3*s))
    if mood=="shock": d.ellipse((cx-14*s,hy+46*s,cx+14*s,hy+76*s),fill=(90,20,30),outline=k,width=lw(3*s))
    elif mood=="laugh":
        o=int(abs(math.sin(t*14))*8*s); d.chord((cx-34*s,hy+42*s,cx+34*s,hy+76*s+o),0,180,fill=(120,20,35),outline=k,width=lw(3*s))
    else: d.arc((cx-30*s,hy+38*s,cx+30*s,hy+68*s),20,160,fill=k,width=lw(5*s,3))
    # straw hat
    d.ellipse((cx-135*s,hy-92*s,cx+135*s,hy-40*s),fill=(240,205,110),outline=k,width=lw(4*s))
    d.pieslice((cx-80*s,hy-170*s,cx+80*s,hy-40*s),180,360,fill=(240,205,110),outline=k,width=lw(4*s))
    d.rectangle((cx-78*s,hy-90*s,cx+78*s,hy-68*s),fill=(200,60,60))
def sailor(d,cx,gy,s,t,mood="smile"):
    bob=math.sin(t*3)*2*s; gy+=bob; sk=(250,214,182); k=K; NV=(40,70,140)
    for sx in (-1,1):
        d.rounded_rectangle((cx+sx*26*s-17*s,gy-80*s,cx+sx*26*s+17*s,gy-8*s),radius=int(8*s),fill=NV,outline=k,width=lw(4*s))
        d.ellipse((cx+sx*26*s-26*s,gy-24*s,cx+sx*26*s+30*s,gy+4*s),fill=(40,30,30),outline=k,width=lw(4*s))
    for sx in (-1,1):
        sh=(cx+sx*62*s,gy-190*s)
        a=math.radians((-60+math.sin(t*8)*22) if (sx>0 and mood=="wave") else (80 if sx>0 else 100))
        e=(sh[0]+math.cos(a)*100*s,sh[1]+math.sin(a)*100*s)
        d.line((*sh,*e),fill=(245,245,250),width=int(30*s)); d.ellipse((e[0]-17*s,e[1]-17*s,e[0]+17*s,e[1]+17*s),fill=sk,outline=k,width=lw(3*s))
    d.rounded_rectangle((cx-66*s,gy-215*s,cx+66*s,gy-68*s),radius=int(28*s),fill=(250,250,255),outline=k,width=lw(4*s))
    for yy in range(-190,-80,28): d.line((cx-60*s,gy+yy*s,cx+60*s,gy+yy*s),fill=NV,width=lw(9*s))
    d.polygon([(cx-26*s,gy-216*s),(cx+26*s,gy-216*s),(cx,gy-178*s)],fill=(220,50,50),outline=k)
    hy=gy-300*s
    d.ellipse((cx-84*s,hy-82*s,cx+84*s,hy+80*s),fill=sk,outline=k,width=lw(4*s))
    eyes(d,cx,hy-6*s,s,t,gap=32,off=0.5,r=15); brows(d,cx,hy-44*s,s,"smile")
    for sx in (-1,1): d.ellipse((cx+sx*56*s-14*s,hy+14*s,cx+sx*56*s+14*s,hy+34*s),fill=(250,160,150))
    d.chord((cx-50*s,hy+6*s,cx,hy+40*s),180,360,fill=(170,110,55),outline=k,width=lw(3*s))
    d.chord((cx,hy+6*s,cx+50*s,hy+40*s),180,360,fill=(170,110,55),outline=k,width=lw(3*s))
    d.arc((cx-26*s,hy+30*s,cx+26*s,hy+62*s),20,160,fill=k,width=lw(5*s,3))
    d.pieslice((cx-90*s,hy-150*s,cx+90*s,hy-20*s),180,360,fill=WHITE,outline=k,width=lw(4*s))
    d.rounded_rectangle((cx-92*s,hy-78*s,cx+92*s,hy-50*s),radius=int(12*s),fill=NV,outline=k,width=lw(4*s))
def guava(fr,cx,cy,s,t,mood="smile",rot=0):
    S=int(700*s); im=Image.new("RGBA",(S,S),(0,0,0,0)); g=ImageDraw.Draw(im); c=S/2
    bb=(c-150*s,c-150*s,c+150*s,c+160*s)
    g.ellipse(bb,fill=GUA); g.chord(bb,20,160,fill=GUAD); g.ellipse(bb,outline=K,width=lw(6*s))
    g.ellipse((c-105*s,c-115*s,c-50*s,c-62*s),fill=(215,238,150))
    g.rectangle((c-9*s,c-190*s,c+9*s,c-145*s),fill=WOODD,outline=K,width=lw(3*s))
    g.polygon([(c+9*s,c-170*s),(c+95*s,c-215*s),(c+125*s,c-150*s),(c+45*s,c-148*s)],fill=LEAF,outline=K)
    eyes(g,c,c-18*s,s*1.2,t,gap=50,off=0.7,r=17); mouth(g,c,c+42*s,s*1.25,mood,t)
    for sx in (-1,1): g.ellipse((c+sx*98*s-18*s,c+10*s,c+sx*98*s+18*s,c+34*s),fill=(255,150,150))
    im=im.rotate(rot,resample=Image.BICUBIC); paste_c(fr,im,cx,cy)
def ship(fr,cx,cy,s,t):
    S=int(1100*s); im=Image.new("RGBA",(S,S),(0,0,0,0)); g=ImageDraw.Draw(im); c=S/2
    for mx,h,sw in ((-130,430,230),(120,380,200)):
        g.rectangle((c+(mx-8)*s,c-h*s,c+(mx+8)*s,c+40*s),fill=WOODD,outline=K,width=lw(3*s))
        g.polygon([(c+(mx+10)*s,c-(h-20)*s),(c+(mx+10+sw)*s,c-(h-120)*s),(c+(mx+10+sw*0.9)*s,c-(h-300)*s),(c+(mx+10)*s,c-(h-320)*s)],fill=(255,248,225),outline=K)
        g.line((c+(mx+10)*s,c-(h-170)*s,c+(mx+10+sw*0.95)*s,c-(h-210)*s),fill=(220,60,60),width=lw(14*s))
    g.polygon([(c-350*s,c+10*s),(c+350*s,c+10*s),(c+270*s,c+170*s),(c-260*s,c+170*s)],fill=WOOD,outline=K)
    g.line((c-340*s,c+50*s,c+320*s,c+50*s),fill=WOODD,width=lw(8*s))
    for k in range(6): g.ellipse((c+(-220+k*85)*s-16*s,c+90*s-16*s,c+(-220+k*85)*s+16*s,c+90*s+16*s),fill=(250,235,160),outline=K,width=lw(3*s))
    im=im.rotate(math.sin(t*1.6)*3,resample=Image.BICUBIC); paste_c(fr,im,cx,cy)
def crate(d,x,y,s,t):
    d.rectangle((x-70*s,y-60*s,x+70*s,y+40*s),fill=(200,150,80),outline=K,width=lw(4*s))
    d.line((x-70*s,y-10*s,x+70*s,y-10*s),fill=WOODD,width=lw(4*s))
    for ox in (-45,0,45): d.ellipse((x+ox*s-26*s,y-100*s,x+ox*s+26*s,y-48*s),fill=GUA,outline=K,width=lw(3*s))
def sign(fr,cx,y,txt,size,t,lt):
    p=pop(lt,0.0,0.45)
    if p<=0: return
    w=860; h=size+120; st=Image.new("RGBA",(w,h+260),(0,0,0,0)); g=ImageDraw.Draw(st)
    g.line((140,0,260,150),fill=WOODD,width=10); g.line((w-140,0,w-260,150),fill=WOODD,width=10)
    g.rounded_rectangle((40,150,w-40,150+h),radius=36,fill=(170,115,60),outline=K,width=8)
    for yy in (150+h//3,150+2*h//3): g.line((46,yy,w-46,yy),fill=(130,85,40),width=4)
    ff=font(size); tw=g.textlength(txt,font=ff)
    g.text(((w-tw)/2,150+(h-size)//2-6),txt,font=ff,fill=(255,245,200),stroke_width=10,stroke_fill=K)
    st=st.rotate(math.sin(t*2.2)*4,center=(w/2,0),resample=Image.BICUBIC)
    st=st.resize((int(st.width*min(p,1.05)),int(st.height*min(p,1.05)))); fr.paste(st,(int(cx-st.width/2),int(y)),st)
def burst(fr,cx,cy,t,col1,col2,n=18):
    d=ImageDraw.Draw(fr); d.rectangle((0,0,W,H),fill=col2)
    for k in range(n):
        a0=math.radians(k*360/n+t*8); a1=math.radians((k+0.5)*360/n+t*8)
        d.polygon([(cx,cy),(cx+math.cos(a0)*2400,cy+math.sin(a0)*2400),(cx+math.cos(a1)*2400,cy+math.sin(a1)*2400)],fill=col1)
def tag(d):
    f=font(40); s="บ่าวอ้น อินดี้"; w=d.textlength(s,font=f)
    d.rounded_rectangle((W-w-90,40,W-30,108),radius=30,fill=(0,0,0)); d.text((W-w-60,48),s,font=f,fill=YEL)
# ---------- timeline ----------
scenes=[(0,4.8),(4.8,7.61),(7.61,12.42),(12.42,15.5),(15.5,19.0),(19.0,23.05),(23.05,28.49),(28.49,32.3),(32.3,35.21),(35.21,39.27),(39.27,42.37)]
SUBS=[(0,0.63,'น้องอ้นครับ!'),(1.02,1.43,'รู้ไหม'),(1.75,4.61,'ผลไม้ที่เรากินจิ้มพริกเกลือ ชื่อว่า ฝรั่ง'),
(5.02,6.93,'แต่ทำไมชื่อเดียวกับคนต่างชาติล่ะ?'),(7.61,8.13,'เช้านี้'),(8.37,9.97,'น้องอ้นเดินเข้าสวนลุงใจดี'),(10.33,12.0,'เห็นฝรั่งลูกโตเต็มต้นเลย'),
(12.42,13.26,'น้องอ้นเลยถามว่า'),(13.59,13.92,'ลุงครับ'),(14.26,15.2,'ทำไมเรียกฝรั่ง?'),(16.13,17.17,'ลุงยิ้มแล้วบอกว่า'),(17.49,18.8,'ถามถูกคนแล้วหลาน!'),
(19.22,20.89,'ต้นฝรั่งไม่ได้เกิดที่เมืองไทยนะ'),(21.22,22.48,'มันมาจากอเมริกาโน่น!'),(23.05,26.37,'เชื่อกันว่า พ่อค้าโปรตุเกสล่องเรือข้ามทะเลมา'),
(26.61,27.94,'แล้วเอาผลไม้นี้ติดมาด้วย'),(28.49,30.16,'คนไทยสมัยก่อนไม่เคยเห็นมาก่อน'),(30.39,31.77,'ก็เลยเรียกว่า ของฝรั่ง'),(32.3,34.82,'เรียกไปเรียกมา เหลือแค่คำว่า ฝรั่ง!'),
(35.21,38.86,'ที่แท้ ชื่อผลไม้นี้ แปลว่า ของคนต่างชาตินี่เอง!'),(39.27,40.5,'ชอบคลิปแบบนี้'),(40.5,42.37,'กดติดตาม บ่าวอ้น อินดี้ ไว้เลยครับ!')]
def subtitle(d,t):
    for a,b,s in SUBS:
        if a<=t<b:
            size=66; f=font(size)
            while d.textlength(s,font=f)>960: size-=2; f=font(size)
            w=d.textlength(s,font=f)
            d.rounded_rectangle(((W-w)/2-30,1630,(W+w)/2+30,1630+size+50),radius=24,fill=(0,0,0))
            d.text(((W-w)/2,1645),s,font=f,fill=WHITE,stroke_width=4,stroke_fill=(0,0,0)); return
GS=(20,90,40)   # dark green stroke
def render(i,t,lt):
    fr=Image.new("RGB",(W,H)); z=1.0; fx=.5; fy=.5; dur=scenes[i][1]-scenes[i][0]
    if i==0:
        orchard(fr,t)
        guava(fr,720,1110-abs(math.sin(lt*3.2))*40,1.5*min(1.05,pop(lt,0.0,0.4) or 0.01),t,"smile" if lt<3.6 else "think",rot=math.sin(t*3)*5)
        d=ImageDraw.Draw(fr); sl=min(1,lt/0.6); x=-200+(300+200)*(1-(1-sl)**3)
        aon(d,x,1560,1.45,t,"smile",arm=(-50 if lt>1.0 else None),look=1)
        sign(fr,540,40,"ฝรั่ง?!",150,t,lt)
        z=1+0.05*lt/dur
    elif i==1:
        burst(fr,540,900,t,(255,240,150),(255,212,90)); d=ImageDraw.Draw(fr)
        guava(fr,290,980,1.05*min(1.05,pop(lt,0.0,0.3) or 0.01),t,"think",rot=math.sin(t*4)*6)
        d=ImageDraw.Draw(fr); sailor(d,830,1420,1.35*min(1.05,pop(lt,0.3,0.3) or 0.01),t,"wave"); d=ImageDraw.Draw(fr)
        popfit(d,300,"ชื่อเดียวกัน",120,0.1,lt,fill=WHITE,stroke=12,sc=GS)
        if lt>0.8: popfit(d,650,"=?",230,0.8,lt,fill=RED,stroke=14,sc=WHITE,cx=540)
        z=1+0.05*lt/dur
    elif i==2:
        orchard(fr,t); d=ImageDraw.Draw(fr); tree(d,790,1560,2.2,seed=1)
        farmer(d,880,1560,1.25,t,"smile")
        sl=min(1,lt/3.4); x=-160+(320+160)*sl
        aon(d,x,1580+math.sin(lt*9)*6*(1-sl),1.4,t,"smile",look=1); d=ImageDraw.Draw(fr)
        popfit(d,200,"เช้านี้ ที่สวนลุงใจดี",90,0.3,lt,fill=WHITE,stroke=10,sc=GS,maxw=1000)
        if lt>2.7: popfit(d,330,"ฝรั่งเต็มต้น!",110,2.7,lt,fill=YEL,stroke=12,sc=GS)
        z=1+0.04*lt/dur; fx=0.6
    elif i==3:
        orchard(fr,t); d=ImageDraw.Draw(fr); tree(d,880,1560,1.8,seed=2)
        farmer(d,820,1560,1.3,t,"smile")
        aon(d,280,1580,1.5,t,"think",arm=-60,look=1); d=ImageDraw.Draw(fr)
        if lt>1.15: bubble(fr,300,640,470,180,"ลุงครับ!",84,scale=pop(lt,1.15),tail=(-1,1))
        if lt>1.85: bubble(fr,540,880,860,190,"ทำไมเรียกฝรั่ง?",80,fill=(255,245,200),scale=pop(lt,1.85),tail=(-1,1))
        z=1+0.04*lt/dur
    elif i==4:
        burst(fr,540,900,t,(200,235,140),(150,210,100)); d=ImageDraw.Draw(fr)
        s=pop(lt,0.0,0.3) or 0.01
        farmer(d,540,1560,2.0*min(s,1.05),t,"laugh"); d=ImageDraw.Draw(fr)
        popfit(d,200,"ฮ่าๆๆ",180,0.4,lt,fill=WHITE,stroke=14,sc=GS)
        if lt>1.95: popfit(d,430,"ถามถูกคนแล้วหลาน!",100,1.95,lt,fill=YEL,stroke=12,sc=GS,maxw=1000)
        z=1+0.09*lt/dur
    elif i==5:
        fr.paste(grad((120,200,245),(60,150,215)),(0,0)); d=ImageDraw.Draw(fr)
        for k in range(8):   # waves
            x=(k*190+t*30)%1300-100; d.arc((x,1480+(k%3)*70,x+130,1540+(k%3)*70),200,340,fill=(190,230,250),width=6)
        d.ellipse((60,1000,680,1280),fill=(240,215,140),outline=K,width=6); d.ellipse((110,980,630,1180),fill=(110,195,75),outline=K,width=5)
        tree(d,370,1110,1.5,seed=3)
        d.ellipse((690,1330,1040,1460),fill=(240,215,140),outline=K,width=6); d.ellipse((730,1310,1000,1400),fill=(110,195,75),outline=K,width=5)
        for k in range(10):   # marching dotted route
            ph=(k/10+t*0.2)%1; x=620+ph*160; y=1130+ph*190-math.sin(ph*math.pi)*90
            d.ellipse((x-8,y-8,x+8,y+8),fill=WHITE)
        aon(d,860,1390,0.85,t,"think",look=-1); d=ImageDraw.Draw(fr)
        popfit(d,200,"ต้นฝรั่ง ไม่ได้เกิดที่ไทย",90,0.1,lt,fill=WHITE,stroke=10,sc=(10,70,120),maxw=1020)
        if lt>2.2: popfit(d,470,"มาจากอเมริกา!",140,2.2,lt,fill=YEL,stroke=12,sc=(10,70,120))
        if lt>0.8:
            p=pop(lt,0.8); f=font(int(60*(p or 0.01))); s2="อเมริกา"; w=d.textlength(s2,font=f)
            d.text((370-w/2,1215),s2,font=f,fill=WHITE,stroke_width=6,stroke_fill=(10,70,120))
        z=1+0.04*lt/dur
    elif i==6:
        sea(fr,t); d=ImageDraw.Draw(fr)
        sh=math.sin(t*1.6)*10
        ship(fr,540,1130+sh,0.95,t); d=ImageDraw.Draw(fr)
        sailor(d,430,1230+sh,1.15,t,"wave"); crate(d,700,1290+sh,1.0,t); crate(d,830,1290+sh,0.9,t); d=ImageDraw.Draw(fr)
        # foreground wave hides hull bottom
        pts=[(x,1470+math.sin((x+t*200)/80)*16) for x in range(0,W+60,40)]
        d.polygon(pts+[(W,H),(0,H)],fill=(30,125,185)); d.line(pts,fill=(210,240,250),width=5)
        popfit(d,200,"พ่อค้าโปรตุเกส",110,0.1,lt,fill=WHITE,stroke=12,sc=(10,70,120))
        if lt>0.7: popfit(d,350,"(เชื่อกันว่า)",64,0.7,lt,fill=(255,245,200),stroke=8,sc=(10,70,120))
        if lt>3.5: popfit(d,500,"ขนฝรั่งมาด้วย!",120,3.55,lt,fill=YEL,stroke=12,sc=(10,70,120))
        z=1+0.05*lt/dur
    elif i==7:
        orchard(fr,t); d=ImageDraw.Draw(fr)
        d.rectangle((400,1360,680,1500),fill=(200,150,80),outline=K,width=6); d.line((400,1400,680,1400),fill=WOODD,width=5)
        guava(fr,540,1190,0.8,t,"smile",rot=math.sin(t*3)*4); d=ImageDraw.Draw(fr)
        aon(d,200,1590,1.35,t,"shock",look=1); farmer(d,880,1590,1.25,t,"shock"); d=ImageDraw.Draw(fr)
        if lt>0.2: bubble(fr,780,760,520,170,"อะไรน่ะ?",84,scale=pop(lt,0.2),tail=(0.4,1))
        if lt>1.9: popfit(d,330,"ของฝรั่ง",150,1.9,lt,fill=YEL,stroke=14,sc=GS)
        if lt<1.9: popfit(d,240,"คนไทยสมัยก่อน",90,0.0,lt,fill=WHITE,stroke=10,sc=GS)
        z=1+0.04*lt/dur
    elif i==8:
        burst(fr,540,860,t,(215,240,150),(170,222,100)); d=ImageDraw.Draw(fr)
        f=font(210); w1=d.textlength("ของ",font=f); w2=d.textlength("ฝรั่ง",font=f); tot=w1+w2
        p=pop(lt,0.0,0.3) or 0.01
        u=max(0,min(1,(lt-1.2)/0.5)); ease=1-(1-u)**3
        x2=(W-tot)/2+w1-ease*(w1/2+0)   # ฝรั่ง drifts to centre
        x2=(W-tot)/2+w1+ease*(tot/2-w1-w2/2+ (W-tot)/2 - (W-tot)/2)*0
        cx2=lerp((0,0,0),(0,0,0),0)
        xs=(W-tot)/2; x_far=xs+w1; x_far_end=(W-w2)/2; xf=x_far+(x_far_end-x_far)*ease
        d.text((xf,520),"ฝรั่ง",font=f,fill=RED,stroke_width=14,stroke_fill=WHITE)
        if u<1:
            yy=520-ease*180;
            tmp=Image.new("RGBA",(int(w1)+60,300),(0,0,0,0)); g=ImageDraw.Draw(tmp); g.text((30,10),"ของ",font=f,fill=WHITE,stroke_width=14,stroke_fill=GS)
            if lt>0.9: g.line((20,170,w1+40,130),fill=RED,width=18)
            tmp=tmp.rotate(ease*25,resample=Image.BICUBIC); tmp.putalpha(tmp.getchannel("A").point(lambda v:int(v*(1-ease))))
            fr.paste(tmp,(int(xs-30),int(yy)),tmp)
        d=ImageDraw.Draw(fr)
        guava(fr,300,1190,0.95,t,"laugh",rot=math.sin(t*5)*8); aon(d,800,1580,1.45,t,"laugh"); d=ImageDraw.Draw(fr)
        z=1+0.05*lt/dur
    elif i==9:
        burst(fr,540,860,t,(130,215,215),(90,180,190)); d=ImageDraw.Draw(fr)
        s=pop(lt,0.0,0.3) or 0.01
        aon(d,270,1580,1.45*min(s,1.05),t,"laugh"); guava(fr,800,1240,1.0*min(s,1.05),t,"laugh",rot=math.sin(t*6)*7); d=ImageDraw.Draw(fr)
        popfit(d,260,"ฝรั่ง",250,0.2,lt,fill=RED,stroke=16,sc=WHITE)
        if lt>1.4: popfit(d,590,"= ของคนต่างชาติ!",110,1.4,lt,fill=YEL,stroke=12,sc=(10,80,90),maxw=1020)
        z=1+0.05*lt/dur
    else:
        burst(fr,540,800,t,(200,235,140),(150,210,100),n=20); d=ImageDraw.Draw(fr)
        aon(d,280,1560,1.45,t,"laugh"); guava(fr,800,1230,0.95,t,"laugh",rot=math.sin(t*6)*7); d=ImageDraw.Draw(fr)
        if lt<1.23: popfit(d,330,"ชอบคลิปแบบนี้?",120,0.0,lt,fill=WHITE,stroke=12,sc=GS)
        else:
            p=pop(lt,1.23); sc=max(0.05,min(p,1.1)); bw,bh=int(760*sc),int(190*sc)
            d.rounded_rectangle((540-bw//2,520-bh//2,540+bw//2,520+bh//2),radius=bh//2,fill=WHITE,outline=K,width=6)
            f=font(int(92*sc)); w=d.textlength("กดติดตาม",font=f); d.text((540-w/2,520-int(66*sc)),"กดติดตาม",font=f,fill=RED)
            fit(d,660,"บ่าวอ้น อินดี้",100,fill=YEL,stroke=10,sc=GS)
    fr=zoom(fr,z,fx,fy); d=ImageDraw.Draw(fr); tag(d); subtitle(d,t)
    return fr
def do_scene(i):
    a,b=scenes[i]; n=round((b-a)*FPS); tmp=f"{B}/g{i}.tmp.mp4"; fin=f"{B}/g{i}.mp4"
    p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
        "-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p",tmp],stdin=subprocess.PIPE)
    for k in range(n):
        lt=k/FPS; p.stdin.write(render(i,a+lt,lt).convert("RGB").tobytes())
    p.stdin.close(); assert p.wait()==0; os.rename(tmp,fin); return fin
if __name__=="__main__":
    os.makedirs(B,exist_ok=True)
    mode=sys.argv[3] if len(sys.argv)>3 else "video"
    if mode=="stills":
        pts=[(0,0.5),(0,3.0),(1,1.8),(2,3.5),(3,2.6),(4,2.5),(5,3.2),(6,1.2),(6,4.0),(7,2.6),(8,0.7),(8,2.2),(9,2.4),(10,2.0)]
        for n,(i,lt) in enumerate(pts):
            a,b=scenes[i]; render(i,a+lt,lt).save(f"{B}/gs{n}.jpg",quality=80)
        sys.exit()
    with Pool(min(os.cpu_count(),len(scenes))) as pl: parts=pl.map(do_scene,range(len(scenes)))
    with open(f"{B}/glist.txt","w") as f:
        for x in parts: f.write(f"file '{x}'\n")
    subprocess.run(["ffmpeg","-y","-loglevel","error","-f","concat","-safe","0","-i",f"{B}/glist.txt","-i",AUDIO,
        "-map","0:v","-map","1:a","-c:v","copy","-c:a","aac","-b:a","160k","-shortest","-movflags","+faststart",OUT],check=True)
