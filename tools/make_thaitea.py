# Cartoon-story clip: ชาไทยสีส้ม (น้องอ้น + ป้าชา + น้องแก้วชาเย็น) - dusk purple/orange street palette
import sys, os, math, subprocess
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_patongko import *
PUR=(110,60,150); ORG=(255,130,30); BRN=(120,55,30); TEALD=(30,120,130); PINK=(255,120,170)
def paste_c(fr,im,cx,cy): fr.paste(im,(int(cx-im.width/2),int(cy-im.height/2)),im)
def lerp(a,b,u): u=max(0,min(1,u)); return tuple(int(a[i]*(1-u)+b[i]*u) for i in range(3))
def street(fr,t):
    fr.paste(grad((85,50,140),(255,160,110)),(0,0)); d=ImageDraw.Draw(fr)
    d.ellipse((120,820,520,1220),fill=(255,215,130))
    for i in range(5):  # clouds
        x=(i*330+t*14)%1500-300; y=250+i*80
        d.ellipse((x,y,x+260,y+60),fill=(250,190,200)); d.ellipse((x+50,y-30,x+190,y+40),fill=(250,190,200))
    # far skyline (slow parallax)
    off=(t*10)%240
    for k in range(-1,6):
        bx=k*240-off; h=380+((k*7)%3)*90
        d.rectangle((bx,1260-h,bx+210,1260),fill=(70,40,110))
        for wy in range(1260-h+40,1230,90):
            for wx in (bx+30,bx+120):
                lit=((int(wy/90)+k)%3!=0); d.rectangle((wx,wy,wx+44,wy+50),fill=(255,220,120) if lit else (100,70,140))
    # lamp posts
    off2=(t*40)%540
    for k in range(-1,3):
        x=k*540+300-off2
        d.rectangle((x-8,900,x+8,1300),fill=(40,30,60)); d.ellipse((x-40,860,x+40,930),fill=(255,235,150),outline=(40,30,60),width=4)
    d.rectangle((0,1260,W,H),fill=(70,60,95)); d.line((0,1260,W,1260),fill=K,width=6)
    d.rectangle((0,1330,W,1345),fill=(95,85,125))
    for x in range(-100,W+100,220):
        xx=(x-t*60)%(W+220)-110; d.rectangle((xx,1560,xx+120,1572),fill=(210,200,230))
def cart(fr,cx,y,t,s=1.0):
    d=ImageDraw.Draw(fr); sx=lambda v:cx+v*s; sy=lambda v:y+v*s
    for wx in (-190,190): d.ellipse((sx(wx)-60*s,sy(110)-60*s,sx(wx)+60*s,sy(110)+60*s),fill=(50,40,50),outline=K,width=6); d.ellipse((sx(wx)-20*s,sy(110)-20*s,sx(wx)+20*s,sy(110)+20*s),fill=(200,200,210))
    d.rounded_rectangle((sx(-280),sy(-130),sx(280),sy(90)),radius=int(24*s),fill=(40,170,170),outline=K,width=6)
    d.rectangle((sx(-250),sy(-100),sx(250),sy(-20)),fill=(250,240,200),outline=K,width=4)
    f=font(int(64*s)); w=d.textlength("ชาไทย",font=f); d.text((sx(0)-w/2,sy(-112)),"ชาไทย",font=f,fill=(210,80,20),stroke_width=3,stroke_fill=K)
    d.rounded_rectangle((sx(-300),sy(-160),sx(300),sy(-120)),radius=int(14*s),fill=(190,130,70),outline=K,width=6)
    # urn
    d.rounded_rectangle((sx(-200),sy(-300),sx(-90),sy(-160)),radius=int(30*s),fill=(190,190,200),outline=K,width=6)
    d.rectangle((sx(-170),sy(-330),sx(-120),sy(-300)),fill=(150,150,160),outline=K,width=4)
    steam(d,sx(-145),sy(-330),t,3,0.7*s)
    # awning poles + awning
    for px in (-270,270): d.rectangle((sx(px)-6,sy(-560),sx(px)+6,sy(-160)),fill=K)
    for k in range(8):
        x0=sx(-300+k*75); col=(255,110,160) if k%2 else (255,255,255)
        d.polygon([(x0,sy(-560)),(x0+75*s,sy(-560)),(x0+75*s,sy(-500)),(x0+37*s,sy(-470)),(x0,sy(-500))],fill=col,outline=K)
def auntie(d,cx,gy,s,t,mood="smile",lift=None):
    bob=math.sin(t*2.5)*2*s; gy+=bob; sk=(236,190,150); k=K
    for sx in (-1,1):
        d.rounded_rectangle((cx+sx*28*s-18*s,gy-80*s,cx+sx*28*s+18*s,gy-8*s),radius=int(8*s),fill=(70,60,120),outline=k,width=max(2,int(4*s)))
        d.ellipse((cx+sx*28*s-27*s,gy-24*s,cx+sx*28*s+31*s,gy+4*s),fill=(220,90,90),outline=k,width=max(2,int(4*s)))
    for sx in (-1,1):
        sh=(cx+sx*66*s,gy-190*s)
        if mood=="laugh": a=math.radians((-70 if sx>0 else -110)+math.sin(t*12)*10)
        elif lift and sx>0: a=math.radians(lift)
        else: a=math.radians(80 if sx>0 else 100)
        e=(sh[0]+math.cos(a)*100*s,sh[1]+math.sin(a)*100*s)
        d.line((*sh,*e),fill=(255,160,190),width=int(32*s)); d.ellipse((e[0]-18*s,e[1]-18*s,e[0]+18*s,e[1]+18*s),fill=sk,outline=k,width=max(2,int(3*s)))
    d.rounded_rectangle((cx-72*s,gy-218*s,cx+72*s,gy-68*s),radius=int(30*s),fill=(255,160,190),outline=k,width=max(2,int(4*s)))
    d.rounded_rectangle((cx-52*s,gy-170*s,cx+52*s,gy-68*s),radius=int(18*s),fill=(250,245,235),outline=k,width=max(2,int(3*s)))
    hy=gy-305*s
    d.ellipse((cx-44*s,hy-168*s,cx+44*s,hy-96*s),fill=(90,45,100),outline=k,width=max(2,int(4*s)))  # bun
    d.ellipse((cx-90*s,hy-90*s,cx+90*s,hy+84*s),fill=sk,outline=k,width=max(2,int(4*s)))
    d.pieslice((cx-94*s,hy-98*s,cx+94*s,hy+16*s),180,360,fill=(90,45,100),outline=k)
    d.polygon([(cx-94*s,hy-40*s),(cx+94*s,hy-40*s),(cx+80*s,hy-70*s),(cx-80*s,hy-70*s)],fill=(255,210,60),outline=k)  # headband
    eyes(d,cx,hy-2*s,s,t,gap=38,shock=(mood=="shock"),off=1.7,r=14)
    for sx in (-1,1):
        d.ellipse((cx+sx*38*s-26*s,hy-28*s,cx+sx*38*s+26*s,hy+24*s),outline=(60,40,90),width=max(2,int(4*s)))
        d.ellipse((cx+sx*62*s-14*s,hy+18*s,cx+sx*62*s+14*s,hy+38*s),fill=(250,150,150))
    d.line((cx-12*s,hy-2*s,cx+12*s,hy-2*s),fill=(60,40,90),width=max(2,int(3*s)))
    brows(d,cx,hy-46*s,s,"shock" if mood=="shock" else "smile")
    if mood=="laugh":
        o=int(abs(math.sin(t*14))*10*s); d.chord((cx-38*s,hy+34*s,cx+38*s,hy+76*s+o),0,180,fill=(120,20,35),outline=k,width=max(2,int(4*s)))
    elif mood=="shock": d.ellipse((cx-14*s,hy+34*s,cx+14*s,hy+66*s),fill=(90,20,30),outline=k,width=max(2,int(3*s)))
    else: d.arc((cx-32*s,hy+28*s,cx+32*s,hy+64*s),15,165,fill=k,width=max(3,int(6*s)))
def glass(fr,cx,cy,s,t,col,mood="smile",rot=0):
    S=int(760*s); im=Image.new("RGBA",(S,S),(0,0,0,0)); g=ImageDraw.Draw(im); c=S//2
    top=c-165*s; bot=c+165*s
    g.polygon([(c-150*s,top),(c+150*s,top),(c+110*s,bot),(c-110*s,bot)],fill=(235,245,250),outline=K)
    ly=top+34*s; fx=lambda y,sg:c+sg*(150-40*(y-top)/(330*s))*s
    g.polygon([(fx(ly,-1)+6*s,ly),(fx(ly,1)-6*s,ly),(c+104*s,bot-8*s),(c-104*s,bot-8*s)],fill=col)
    g.polygon([(fx(ly,-1)+6*s,ly),(fx(ly,1)-6*s,ly),(fx(ly+34*s,1)-6*s,ly+34*s),(fx(ly+34*s,-1)+6*s,ly+34*s)],fill=lerp(col,(255,245,225),0.6))
    for ix,iy in ((-70,-110),(20,-135),(80,-90)):
        g.rounded_rectangle((c+ix*s-34*s,c+iy*s-34*s,c+ix*s+34*s,c+iy*s+34*s),radius=int(10*s),fill=(250,252,255),outline=(170,200,215),width=max(2,int(3*s)))
    g.line((c+30*s,c-120*s,c+105*s,c-330*s),fill=K,width=int(30*s)); g.line((c+30*s,c-120*s,c+105*s,c-330*s),fill=PINK,width=int(20*s))
    g.polygon([(c-150*s,top),(c+150*s,top),(c+110*s,bot),(c-110*s,bot)],outline=K,width=max(3,int(7*s)))
    eyes(g,c,c+10*s,s*1.1,t,gap=48,off=0.4,r=17); mouth(g,c,c+60*s,s*1.1,mood,t)
    for sx in (-1,1): g.ellipse((c+sx*92*s-16*s,c+30*s,c+sx*92*s+16*s,c+52*s),fill=(255,160,160))
    im=im.rotate(rot,resample=Image.BICUBIC); paste_c(fr,im,cx,cy)
def leaf(d,x,y,r,ang,col=(75,48,28)):
    a=math.radians(ang); dx,dy=math.cos(a),math.sin(a); px,py=-dy,dx
    d.polygon([(x-dx*r,y-dy*r),(x+px*r*0.38,y+py*r*0.38),(x+dx*r,y+dy*r),(x-px*r*0.38,y-py*r*0.38)],fill=col,outline=(40,25,15))
    d.line((x-dx*r,y-dy*r,x+dx*r,y+dy*r),fill=(120,85,50),width=3)
def leafpile(fr,cx,cy,s,t):
    d=ImageDraw.Draw(fr)
    d.ellipse((cx-230*s,cy+40*s,cx+230*s,cy+150*s),fill=(190,160,120),outline=K,width=5)
    for k in range(34):
        a=k*2.4; r=(k*13%150)*s; x=cx+math.cos(a)*r*1.5; y=cy+math.sin(a)*r*0.4-k*3*s+30*s
        leaf(d,x,y,60*s,(k*47)%180-90)
def bottle(fr,cx,cy,s,t,rot=-35):
    S=int(500*s); im=Image.new("RGBA",(S,S),(0,0,0,0)); g=ImageDraw.Draw(im); c=S//2
    g.rounded_rectangle((c-70*s,c-40*s,c+70*s,c+200*s),radius=int(24*s),fill=(255,250,240),outline=K,width=5)
    g.rounded_rectangle((c-70*s,c+30*s,c+70*s,c+140*s),radius=0,fill=(255,130,30),outline=K,width=4)
    g.rectangle((c-26*s,c-110*s,c+26*s,c-40*s),fill=(255,250,240),outline=K,width=5); g.rectangle((c-34*s,c-136*s,c+34*s,c-110*s),fill=(220,40,40),outline=K,width=4)
    f=ImageFont.truetype(F,int(30*s),layout_engine=ImageFont.Layout.RAQM); g.text((c-52*s,c+52*s),"สีผสม",font=f,fill=WHITE,stroke_width=2,stroke_fill=K)
    im=im.rotate(rot,resample=Image.BICUBIC); paste_c(fr,im,cx,cy)
def tag(d):
    f=font(40); s="บ่าวอ้น อินดี้"; w=d.textlength(s,font=f)
    d.rounded_rectangle((W-w-90,40,W-30,108),radius=30,fill=(0,0,0)); d.text((W-w-60,48),s,font=f,fill=YEL)
scenes=[(0,6.07),(6.07,11.76),(11.76,15.9),(15.9,20.0),(20.0,26.94),(26.94,31.3),(31.3,32.7),(32.7,36.04),(36.04,39.08)]
SUBS=[(0,0.63,'น้องอ้นครับ!'),(1.01,1.43,'รู้ไหม'),(1.75,3.8,'ชาไทยสีส้มสวยๆ แก้วนี้'),(4.08,5.5,'ใบชามันไม่ได้สีส้มนะ!'),
(6.07,8.7,'เย็นวันนี้ น้องอ้นเดินผ่านรถเข็นป้าชา'),(8.98,11.75,'เห็นชาเย็นสีส้มสดใส ตาโตเลย'),
(12.04,12.9,'น้องอ้นเลยถามว่า'),(13.25,13.6,'ป้าครับ'),(13.86,15.5,'ใบชาของป้า สีส้มเหรอ?'),
(15.9,18.45,'ป้าหัวเราะใหญ่เลย แล้วบอกว่า'),(18.75,20.0,'ไม่ใช่จ้ะหลาน!'),(20.1,22.6,'ใบชาแห้งๆ สีน้ำตาลเข้มเกือบดำ'),
(22.93,24.9,'พอชงออกมา น้ำชาเป็นสีน้ำตาลแดง'),(24.9,26.9,'ไม่ได้ส้มสดแบบนี้เลย'),
(27.2,29.0,'ที่ส้มสดใสขนาดนี้'),(29.0,31.1,'เพราะหลายร้านใส่สีผสมอาหารลงไปด้วย'),
(31.49,32.55,'น้องอ้นอึ้งไปเลย!'),(32.81,35.7,'สีส้มที่เรารู้จัก ที่แท้ก็แต่งสีเองนี่เอง!'),
(36.04,37.3,'ชอบคลิปแบบนี้'),(37.3,38.8,'กดติดตาม บ่าวอ้น อินดี้ ไว้เลยครับ!')]
def subtitle(d,t):
    for a,b,s in SUBS:
        if a<=t<b:
            size=66; f=font(size)
            while d.textlength(s,font=f)>960: size-=2; f=font(size)
            w=d.textlength(s,font=f)
            d.rounded_rectangle(((W-w)/2-30,1630,(W+w)/2+30,1630+size+50),radius=24,fill=(0,0,0))
            d.text(((W-w)/2,1645),s,font=f,fill=WHITE,stroke_width=4,stroke_fill=(0,0,0)); return
def badge(fr,cx,cy,txt,sz,t,lt,start,col=(25,20,70),tc=(255,170,40),rot=-6):
    p=pop(lt,start)
    if p<=0: return
    w=860; h=sz+110; st=Image.new("RGBA",(w,h),(0,0,0,0)); g=ImageDraw.Draw(st)
    g.rounded_rectangle((8,8,w-8,h-8),radius=40,fill=col,outline=(255,255,255),width=10)
    g.rounded_rectangle((26,26,w-26,h-26),radius=30,outline=tc,width=4)
    fit(g,40,txt,sz,fill=tc,stroke=0,cx=w/2,maxw=w-100)
    st=st.rotate(rot+math.sin(t*3)*2,resample=Image.BICUBIC).resize((int(w*p),int(h*p))); paste_c(fr,st,cx,cy)
def render(i,t,lt):
    fr=Image.new("RGB",(W,H)); z=1.0; fx=.5; fy=.5; dur=scenes[i][1]-scenes[i][0]
    if i==0:
        street(fr,t)
        gy=1000-abs(math.sin(lt*3.5))*50
        glass(fr,700,gy,1.45*min(1.05,pop(lt,0.0,0.4) or 0.01),t,lerp((255,130,30),(255,150,40),0.5),"smile" if lt<4 else "shock",rot=math.sin(t*3)*6)
        d=ImageDraw.Draw(fr)
        sl=min(1,lt/0.6); x=-220+(300+220)*(1-(1-sl)**3)
        aon(d,x,1520,1.45,t,"smile" if lt<3.8 else "shock",arm=(-55 if lt>1.0 else None),look=1)
        badge(fr,540,420,"ชาไทย สีส้ม",160,t,lt,1.0)
        if lt>3.9:
            sh=math.sin(lt*30)*5 if lt<4.9 else 0
            badge(fr,540+sh,690,"ใบชา = สีส้ม?!",120,t,lt,4.0,col=(200,50,90),tc=WHITE,rot=4)
        z=1+0.05*lt/dur
    elif i==1:
        street(fr,t); cart(fr,800,1380,t,1.0); d=ImageDraw.Draw(fr)
        auntie(d,820,1470,1.15,t,"smile")
        sl=min(1,lt/3.2); x=-150+(330+150)*sl
        aon(d,x,1540+math.sin(lt*9)*6*(1-sl),1.4,t,"smile",look=1)
        if lt>0.3: popfit(d,230,"เย็นวันนี้ ที่รถเข็นป้าชา",90,0.3,lt,fill=WHITE,stroke=10,sc=(60,20,90),maxw=1000)
        if lt>3.3:
            p=pop(lt,3.3); glass(fr,430,820,0.75*p if p else 0.01,t,(255,130,30),"smile")
            d=ImageDraw.Draw(fr);
            for k,(bx,by,br) in enumerate(((330,1090,22),(290,1170,14))): d.ellipse((bx-br*p,by-br*p,bx+br*p,by+br*p),fill=WHITE,outline=K,width=4)
        z=1+0.05*lt/dur; fx=0.7
    elif i==2:
        street(fr,t); cart(fr,800,1380,t,1.0); d=ImageDraw.Draw(fr)
        auntie(d,820,1470,1.25,t,"smile",lift=-50 if lt>1.5 else None)
        aon(d,300,1540,1.5,t,"think" if lt>0.6 else "smile",arm=(-60 if lt>0.6 else None),look=1); d=ImageDraw.Draw(fr)
        if lt>1.3: bubble(fr,330,650,520,190,"ป้าครับ!",86,scale=pop(lt,1.3),tail=(-1,1))
        if lt>2.1: bubble(fr,540,900,900,200,"ใบชาป้า สีส้มเหรอ?",74,fill=(255,245,200),scale=pop(lt,2.1),tail=(-1,1))
        z=1+0.04*lt/dur
    elif i==3:
        burst(fr,540,900,t,(255,170,200),(255,120,160)); d=ImageDraw.Draw(fr)
        s=pop(lt,0.0,0.3) or 0.01
        auntie(d,540,1520,2.0*min(s,1.05),t,"laugh"); d=ImageDraw.Draw(fr)
        popfit(d,230,"ฮ่าๆๆ",200,0.2,lt,fill=WHITE,stroke=14,sc=(130,30,80))
        if lt>2.7: popfit(d,500,"ไม่ใช่จ้ะหลาน!",120,2.75,lt,fill=YEL,stroke=12,sc=(130,30,80))
        z=1+0.10*lt/dur
    elif i==4:
        fr.paste(grad((205,160,110),(150,100,60)),(0,0)); d=ImageDraw.Draw(fr)
        for k in range(0,W,180): d.line((k,0,k,H),fill=(190,145,95),width=4)
        d.rectangle((0,1240,W,1272),fill=(110,70,40),outline=K,width=4)
        popfit(d,200,"ใบชาแห้ง = น้ำตาลเข้ม",86,0.0,lt,fill=WHITE,stroke=10,sc=(70,35,15),maxw=1020)
        leafpile(fr,300,860,1.15,t); d=ImageDraw.Draw(fr)
        if lt>2.7:
            p=pop(lt,2.7)
            d.line((520,890,640,890),fill=K,width=10); d.polygon([(640,860),(700,890),(640,920)],fill=K)
            glass(fr,820,880,0.8*p if p else 0.01,t,BRN,"smile"); d=ImageDraw.Draw(fr)
            popfit(d,1060,"น้ำชา = น้ำตาลแดง",80,3.0,lt,fill=(255,235,200),stroke=10,sc=(70,35,15),maxw=1020)
        aon(d,180,1600,0.9,t,"think",look=1); auntie(d,900,1600,0.9,t,"smile"); d=ImageDraw.Draw(fr)
        z=1+0.04*lt/dur
    elif i==5:
        fr.paste(grad((255,225,110),(255,150,60)),(0,0)); d=ImageDraw.Draw(fr)
        for k in range(14):
            a=t*0.7+k; r=420+(k%3)*30; d.ellipse((540+math.cos(a)*r-9,900+math.sin(a)*r*0.9-9,540+math.cos(a)*r+9,900+math.sin(a)*r*0.9+9),fill=WHITE)
        u=(lt-1.2)/2.2; col=lerp(BRN,(255,125,25),u)
        glass(fr,540,1000+math.sin(t*4)*8,1.55,t,col,"smile" if u<0.2 else ("shock" if u<0.9 else "laugh")); d=ImageDraw.Draw(fr)
        if lt>0.3:
            p=pop(lt,0.3); bottle(fr,890,360,0.85*p if p else 0.01,t,rot=-35+math.sin(t*5)*4)
        if 1.2<lt<3.6:
            for k in range(5):
                ph=((lt-1.2)*1.3+k*0.2)%1; x=700-ph*160+0; y=420+ph*430
                d=ImageDraw.Draw(fr); d.ellipse((x-14,y-18,x+14,y+18),fill=(255,125,25),outline=K,width=3)
        popfit(d,200,"หลายร้านใส่",110,0.0,lt,fill=WHITE,stroke=12,sc=(150,60,10))
        if lt>0.9: popfit(d,330,"สีผสมอาหาร",130,0.9,lt,fill=(200,40,40),stroke=12,sc=WHITE,maxw=640,cx=370)
        z=1+0.04*lt/dur
    elif i==6:
        burst(fr,540,900,t,(130,200,210),(80,160,175)); d=ImageDraw.Draw(fr)
        s=pop(lt,0.0,0.3) or 0.01
        aon(d,540,1520,2.0*min(s,1.05),t,"shock",look=0); d=ImageDraw.Draw(fr)
        popfit(d,230,"!!",220,0.2,lt,fill=WHITE,stroke=14,sc=(10,80,90))
        popfit(d,520,"น้องอ้นอึ้ง",130,0.5,lt,fill=YEL,stroke=12,sc=(10,80,90))
        z=1+0.10*lt/dur
    elif i==7:
        street(fr,t); cart(fr,800,1380,t,1.0); d=ImageDraw.Draw(fr)
        auntie(d,820,1470,1.15,t,"laugh"); aon(d,280,1540,1.45,t,"laugh"); d=ImageDraw.Draw(fr)
        glass(fr,540,1060,0.62,t,(255,130,30),"laugh",rot=math.sin(t*6)*8); d=ImageDraw.Draw(fr)
        if lt>0.2: popfit(d,230,"สีส้มที่เรารู้จัก",110,0.2,lt,fill=WHITE,stroke=12,sc=(60,20,90))
        if lt>1.5: popfit(d,390,"ที่แท้ก็แต่งสี!",130,1.55,lt,fill=YEL,stroke=12,sc=(60,20,90))
        z=1+0.04*lt/dur
    else:
        burst(fr,540,800,t,(255,170,210),(255,120,170),n=20); d=ImageDraw.Draw(fr)
        aon(d,300,1520,1.45,t,"laugh"); glass(fr,790,1180,0.95,t,(255,130,30),"laugh",rot=math.sin(t*6)*7); d=ImageDraw.Draw(fr)
        if lt<1.3: popfit(d,330,"ชอบคลิปแบบนี้?",120,0.0,lt,fill=WHITE,stroke=12,sc=(130,30,80))
        else:
            p=pop(lt,1.3); sc=max(0.05,min(p,1.1)); bw,bh=int(760*sc),int(190*sc)
            d.rounded_rectangle((540-bw//2,520-bh//2,540+bw//2,520+bh//2),radius=bh//2,fill=WHITE,outline=K,width=6)
            f=font(int(92*sc)); w=d.textlength("กดติดตาม",font=f); d.text((540-w/2,520-int(66*sc)),"กดติดตาม",font=f,fill=RED)
            fit(d,660,"บ่าวอ้น อินดี้",100,fill=YEL,stroke=10,sc=(130,30,80))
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
    os.makedirs(B,exist_ok=True)
    mode=sys.argv[3] if len(sys.argv)>3 else "video"
    if mode=="stills":
        pts=[(0,2.0),(0,5.0),(1,4.5),(2,3.0),(3,3.2),(4,4.0),(5,2.2),(5,3.5),(7,2.0),(8,2.0)]
        for n,(i,lt) in enumerate(pts):
            a,b=scenes[i]; render(i,a+lt,lt).save(f"{B}/cs{n}.jpg",quality=80)
        sys.exit()
    with Pool(min(os.cpu_count(),len(scenes))) as pl: parts=pl.map(do_scene,range(len(scenes)))
    with open(f"{B}/dlist.txt","w") as f:
        for x in parts: f.write(f"file '{x}'\n")
    subprocess.run(["ffmpeg","-y","-loglevel","error","-f","concat","-safe","0","-i",f"{B}/dlist.txt","-i",AUDIO,
        "-map","0:v","-map","1:a","-c:v","copy","-c:a","aac","-b:a","160k","-shortest","-movflags","+faststart",OUT],check=True)
