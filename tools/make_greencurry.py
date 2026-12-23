# Cartoon-story clip: ทำไมแกงเขียวหวานไม่ได้หวาน (น้องอ้น + คุณยาย + น้องพริกเขียว)
# palette: banana-leaf emerald / coconut cream / chili coral, kitchen of a wooden stilt house, color-swatch + icon cards
# usage: make_greencurry.py OUT.mp4 voice.mp3 [stills|video]
import sys, os, math, subprocess, random
from multiprocessing import Pool
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from make_mama import *   # helpers: grad,fit,popfit,pop,eyes,mouth,brows,aon,bubble,zoom,rays,dots,sticker,qmarks,hearts,tag,paste_c,lw,sc01
GREEN=(34,150,90); GD=(14,92,60); LEAF=(130,215,100); COCO=(255,248,230); CHL=(235,70,60); WOOD=(196,134,84); WOODD=(150,96,56); SKYB=(150,215,240)
CHG=(70,185,80); CHGL=(150,235,120)
GK=(10,50,34)

# ---------------- timeline ----------------
scenes=[(0,4.2),(4.2,6.1),(6.1,10.2),(10.2,12.2),(12.2,14.26),(14.26,16.5),(16.5,18.7),(18.7,21.0),(21.0,23.5),(23.5,25.0),(25.0,28.0),(28.0,32.3),(32.3,36.2),(36.2,39.5),(39.5,43.3),(43.3,46.21)]
SUBS=[(0.08,0.9,"น้องอ้นครับ!"),(1.0,2.5,"รู้ไหม ทำไมแกงเขียวหวาน"),(2.5,4.2,"ถึงไม่ได้หวานเลย?!"),
(4.26,6.05,"วันนี้น้องอ้นไปบ้านคุณยาย"),(6.1,8.17,"แล้วเห็นหม้อแกงสีเขียวสวยๆ"),(8.2,10.0,"กลิ่นหอมฟุ้งไปทั้งครัว"),
(10.2,10.95,"ยายครับ"),(10.95,12.0,"นี่แกงเขียวหวานใช่ไหม?"),(12.26,14.2,"ผมชอบหวานๆ ที่สุดเลย!"),
(14.26,16.3,"น้องอ้นตักเข้าปากคำแรก..."),(16.55,17.45,"เผ็ดจี๊ด!"),(17.45,18.6,"น้ำตาจะไหล!"),
(18.7,20.8,"เอ๊ะ ทำไมไม่หวานเลยล่ะครับยาย?"),(21.84,23.2,"คุณยายยิ้มแล้วบอกว่า"),(23.5,24.9,"ถามถูกคนแล้วหลาน"),
(25.2,26.55,'คำว่า "หวาน" ในชื่อนี้'),(26.56,27.9,"ไม่ได้หมายถึงรสชาตินะ"),(28.1,29.05,"เขาเชื่อกันว่า"),(29.05,31.05,"หมายถึงสีเขียวสวยนุ่มนวล"),(31.1,32.3,"จากพริกเขียวสดๆ"),
(32.38,33.3,"ส่วนรสจริงๆ"),(33.3,34.25,"ก็คือ เผ็ด"),(34.36,35.45,"มัน หอมกะทิ"),
(36.26,38.1,"น้องอ้นเลยต้องรีบตักข้าวตาม"),(38.1,39.4,"น้ำตาไหลพราก!"),(39.5,39.9,"สรุปนะ!"),(40.1,42.0,"เขียวหวาน คือเรื่องของสี"),(42.0,43.3,"ไม่ใช่รสหวาน"),
(43.3,44.2,"ชอบคลิปแบบนี้"),(44.25,46.21,"กดติดตาม บ่าวอ้น อินดี้ ไว้เลยครับ!")]
def subtitle(d,t):
    for a,b,s in SUBS:
        if a<=t<b:
            size=66; f=font(size)
            while d.textlength(s,font=f)>960: size-=2; f=font(size)
            w=d.textlength(s,font=f)
            d.rounded_rectangle(((W-w)/2-30,1630,(W+w)/2+30,1630+size+50),radius=24,fill=(0,0,0))
            d.text(((W-w)/2,1645),s,font=f,fill=WHITE,stroke_width=4,stroke_fill=(0,0,0)); return

# ---------------- characters ----------------
def granny(d,cx,gy,s,t,mood="smile"):
    """คุณยาย: white bun, glasses, teal blouse, sarong"""
    bob=math.sin(t*2.5)*2*s; gy+=bob; sk=(236,196,160); k=K; up=(mood=="laugh")
    for sx in (-1,1):
        d.rounded_rectangle((cx+sx*26*s-17*s,gy-80*s,cx+sx*26*s+17*s,gy-8*s),radius=int(8*s),fill=(205,170,120),outline=k,width=lw(4*s))
        d.ellipse((cx+sx*26*s-26*s,gy-24*s,cx+sx*26*s+30*s,gy+4*s),fill=(90,60,45),outline=k,width=lw(4*s))
    d.rounded_rectangle((cx-70*s,gy-130*s,cx+70*s,gy-40*s),radius=int(20*s),fill=(40,120,150),outline=k,width=lw(4*s))   # sarong
    for sx in (-1,1):
        sh=(cx+sx*64*s,gy-190*s)
        a=math.radians((-70 if sx>0 else -110)+math.sin(t*12)*12) if up else math.radians(78 if sx>0 else 102)
        e=(sh[0]+math.cos(a)*105*s,sh[1]+math.sin(a)*105*s)
        d.line((*sh,*e),fill=(70,170,160),width=int(30*s)); d.ellipse((e[0]-18*s,e[1]-18*s,e[0]+18*s,e[1]+18*s),fill=sk,outline=k,width=lw(3*s))
    d.rounded_rectangle((cx-70*s,gy-218*s,cx+70*s,gy-120*s),radius=int(32*s),fill=(70,170,160),outline=k,width=lw(4*s))
    hy=gy-305*s; hair=(240,240,246)
    d.ellipse((cx-56*s,hy-150*s,cx+56*s,hy-62*s),fill=hair,outline=k,width=lw(4*s))
    d.ellipse((cx-86*s,hy-88*s,cx+86*s,hy+82*s),fill=sk,outline=k,width=lw(4*s))
    d.pieslice((cx-90*s,hy-96*s,cx+90*s,hy+10*s),180,360,fill=hair,outline=k,width=lw(3*s))
    eyes(d,cx,hy-8*s,s,t,gap=32,off=0.6,r=15); brows(d,cx,hy-44*s,s,"laugh" if up else "smile")
    for sx in (-1,1): d.ellipse((cx+sx*32*s-30*s,hy-40*s,cx+sx*32*s+30*s,hy+22*s),outline=(120,70,40),width=lw(5*s,3))
    d.line((cx-4*s,hy-10*s,cx+4*s,hy-10*s),fill=(120,70,40),width=lw(4*s,3))
    for sx in (-1,1): d.ellipse((cx+sx*60*s-15*s,hy+14*s,cx+sx*60*s+15*s,hy+34*s),fill=(250,150,140))
    mouth(d,cx,hy+32*s,s,"laugh" if up else "smile",t)
def chili_ch(fr,cx,cy,s,t,mood="smile",rot=0,col=CHG,hi=CHGL,run=0.0):
    """น้องพริกเขียว: chili pepper with face, arms, legs"""
    S=int(800*s); im=Image.new("RGBA",(S,S),(0,0,0,0)); g=ImageDraw.Draw(im); c=S/2
    for sx in (-1,1):
        sw=math.sin(t*10+(0 if sx>0 else math.pi))*16*s*run
        g.line((c+sx*50*s,c+150*s,c+sx*60*s+sw,c+250*s),fill=K,width=lw(10*s)); g.ellipse((c+sx*60*s+sw-26*s,c+240*s,c+sx*60*s+sw+30*s,c+268*s),fill=(70,50,40),outline=K,width=lw(4*s))
        sw2=math.sin(t*6+sx)*18*s
        g.line((c+sx*92*s,c-20*s,c+sx*160*s,c+(10 if mood!="laugh" else -70)*s+sw2),fill=K,width=lw(9*s))
        g.ellipse((c+sx*160*s-15*s,c+(10 if mood!="laugh" else -70)*s+sw2-15*s,c+sx*160*s+15*s,c+(10 if mood!="laugh" else -70)*s+sw2+15*s),fill=WHITE,outline=K,width=lw(3*s))
    g.polygon([(c-92*s,c+60*s),(c+92*s,c+60*s),(c+30*s,c+210*s),(c-20*s,c+250*s),(c-70*s,c+200*s)],fill=col,outline=K)
    g.ellipse((c-96*s,c-190*s,c+96*s,c+110*s),fill=col,outline=K,width=lw(6*s))
    g.line((c-96*s,c+60*s,c-70*s,c+200*s),fill=K,width=lw(6*s)); g.line((c+96*s,c+60*s,c+30*s,c+210*s),fill=K,width=lw(6*s)); g.line((c-70*s,c+200*s,c-20*s,c+250*s,c+30*s,c+210*s),fill=K,width=lw(6*s))
    g.ellipse((c-70*s,c-150*s,c-40*s,c+40*s),fill=hi)
    g.rounded_rectangle((c-30*s,c-250*s,c+36*s,c-170*s),radius=int(20*s),fill=GD,outline=K,width=lw(5*s)); g.line((c+4*s,c-250*s,c+34*s,c-290*s),fill=GD,width=lw(14*s))
    eyes(g,c,c-80*s,s*1.0,t,gap=40,off=0.9,r=17,shock=(mood=="shock")); mouth(g,c,c-30*s,s*1.0,mood,t)
    for sx in (-1,1): g.ellipse((c+sx*70*s-14*s,c-60*s,c+sx*70*s+14*s,c-38*s),fill=(255,150,150))
    im=im.rotate(rot,resample=Image.BICUBIC); paste_c(fr,im,cx,cy)

# ---------------- props ----------------
def pot(fr,cx,cy,s,t,steamn=4):
    d=ImageDraw.Draw(fr)
    d.rounded_rectangle((cx-210*s,cy-30*s,cx+210*s,cy+210*s),radius=int(60*s),fill=(60,60,70),outline=K,width=lw(6*s))
    d.rectangle((cx-250*s,cy-40*s,cx+250*s,cy-10*s),fill=(90,90,100),outline=K,width=lw(4*s))
    d.ellipse((cx-205*s,cy-80*s,cx+205*s,cy+10*s),fill=(70,170,90),outline=K,width=lw(5*s))
    d.ellipse((cx-150*s,cy-66*s,cx+30*s,cy-24*s),fill=(130,215,120))
    for k in range(4):
        ph=(t*1.3+k*0.27)%1; bx=cx-110*s+k*70*s; by=cy-45*s; r=(6+ph*14)*s
        if ph<0.8: d.ellipse((bx-r,by-r*0.6,bx+r,by+r*0.6),outline=(210,255,200),width=lw(3*s))
    d.ellipse((cx+90*s-10*s,cy-60*s,cx+90*s+30*s,cy-38*s),fill=COCO,outline=K,width=2)   # coconut milk swirl
    steam(d,cx,cy-70*s,t,steamn,1.1*s)
def aroma(d,cx,cy,t,n=3):
    for k in range(n):
        ph=(t*0.8+k/n)%1; x=cx+(k-1)*70; y=cy-ph*260
        pts=[(x+math.sin(ph*9+k)*18+math.sin(j*0.9)*12,y-j*14) for j in range(10)]
        d.line(pts,fill=(255,255,255),width=10)
def candy(fr,cx,cy,s,rot=0,col=(255,110,160)):
    S=int(300*s); im=Image.new("RGBA",(S,S),(0,0,0,0)); g=ImageDraw.Draw(im); c=S/2
    g.polygon([(c-130*s,c-60*s),(c-60*s,c),(c-130*s,c+60*s)],fill=(255,240,150),outline=K); g.polygon([(c+130*s,c-60*s),(c+60*s,c),(c+130*s,c+60*s)],fill=(255,240,150),outline=K)
    g.ellipse((c-75*s,c-75*s,c+75*s,c+75*s),fill=col,outline=K,width=lw(5*s)); g.arc((c-45*s,c-45*s,c+45*s,c+45*s),200,330,fill=WHITE,width=lw(8*s))
    im=im.rotate(rot,resample=Image.BICUBIC); paste_c(fr,im,cx,cy)
def spoon(d,x0,y0,x1,y1,s=1.0):
    d.line((x0,y0,x1,y1),fill=(190,190,200),width=int(22*s)); d.line((x0,y0,x1,y1),fill=K,width=int(4*s))
    d.ellipse((x1-46*s,y1-34*s,x1+46*s,y1+34*s),fill=(205,205,215),outline=K,width=lw(5*s)); d.ellipse((x1-30*s,y1-20*s,x1+30*s,y1+20*s),fill=(90,185,100))
def ricebowl(fr,cx,cy,s,t):
    d=ImageDraw.Draw(fr)
    d.chord((cx-170*s,cy-120*s,cx+170*s,cy+120*s),0,180,fill=(250,250,250),outline=K,width=lw(5*s))
    d.ellipse((cx-170*s,cy-40*s,cx+170*s,cy+40*s),fill=(255,255,255),outline=K,width=lw(5*s))
    d.pieslice((cx-150*s,cy-120*s,cx+150*s,cy+40*s),180,360,fill=(255,255,255),outline=K,width=lw(4*s))
    steam(d,cx,cy-100*s,t,3,0.7*s)
def fire(d,cx,cy,s,t):
    for k,(l,col) in enumerate(((260,(255,120,30)),(200,(255,190,40)),(130,(255,245,150)))):
        L=l*s*(1+0.12*math.sin(t*22+k)); a=0.3*math.sin(t*17+k*2)
        d.polygon([(cx,cy-40*s*(1-k*0.2)),(cx+L*0.5,cy-70*s*(1-k*0.2)+a*40),(cx+L,cy+a*60),(cx+L*0.55,cy+60*s*(1-k*0.2)),(cx,cy+40*s*(1-k*0.2))],fill=col)
def tears(d,cx,gy,s,t):
    hy=gy-300*s
    for sx in (-1,1):
        for k in range(5):
            ph=(t*2.2+k/5+(0.1 if sx>0 else 0))%1; x=cx+sx*(34*s+ph*40*s); y=hy+8*s+ph*190*s; r=(10+4*(1-ph))*s
            d.ellipse((x-r,y-r*1.3,x+r,y+r*1.3),fill=(120,200,255),outline=K,width=2)
def card(fr,cx,cy,w,h,lt,start,bg,fn,rot=0):
    p=pop(lt,start,0.35)
    if p<=0: return
    q=sc01(p); im=Image.new("RGBA",(w+60,h+60),(0,0,0,0)); g=ImageDraw.Draw(im)
    g.rounded_rectangle((30,30,w+30,h+30),radius=60,fill=bg,outline=K,width=10); fn(g,w/2+30,h/2+30,w,h)
    im=im.rotate(rot+math.sin(lt*3)*1.5,resample=Image.BICUBIC,expand=True); im=im.resize((max(2,int(im.width*q)),max(2,int(im.height*q)))); paste_c(fr,im,cx,cy)
def chili_icon(g,cx,cy,s,col=CHL):
    g.polygon([(cx-60*s,cy-90*s),(cx+60*s,cy-90*s),(cx+70*s,cy+30*s),(cx-10*s,cy+170*s),(cx-70*s,cy+30*s)],fill=col,outline=K)
    g.ellipse((cx-62*s,cy-130*s,cx+62*s,cy-60*s),fill=col,outline=K,width=lw(5*s)); g.rounded_rectangle((cx-18*s,cy-190*s,cx+22*s,cy-110*s),radius=int(12*s),fill=GD,outline=K,width=lw(4*s))
    g.ellipse((cx-45*s,cy-100*s,cx-25*s,cy+10*s),fill=(255,150,130))
def coco_icon(g,cx,cy,s):
    g.ellipse((cx-120*s,cy-120*s,cx+120*s,cy+120*s),fill=(120,80,50),outline=K,width=lw(6*s)); g.chord((cx-95*s,cy-95*s,cx+95*s,cy+95*s),180,360,fill=(250,250,250),outline=K,width=lw(4*s)); g.pieslice((cx-95*s,cy-95*s,cx+95*s,cy+95*s),0,180,fill=(250,250,250),outline=K,width=lw(4*s))
    g.ellipse((cx-95*s,cy-95*s,cx+95*s,cy+95*s),fill=(250,250,250),outline=K,width=lw(4*s))
    for ox,oy in ((-30,-20),(30,-20),(0,25)): g.ellipse((cx+(ox-12)*s,cy+(oy-12)*s,cx+(ox+12)*s,cy+(oy+12)*s),fill=(120,80,50))
def aroma_icon(g,cx,cy,s,t=0):
    for k in range(3):
        x=cx+(k-1)*70*s; pts=[(x+math.sin(j*0.9+k)*18*s,cy+120*s-j*28*s) for j in range(9)]; g.line(pts,fill=(90,170,120),width=lw(16*s)); g.line(pts,fill=K,width=lw(3*s))
def swatch(fr,cx,cy,r,lt,start,t):
    p=pop(lt,start,0.4)
    if p<=0: return
    d=ImageDraw.Draw(fr); r=int(r*sc01(p))
    d.ellipse((cx-r-14,cy-r-14,cx+r+14,cy+r+14),fill=COCO,outline=K,width=10)
    for k in range(r,0,-6):
        u=k/r; col=tuple(int(GREEN[i]*(1-u)+CHGL[i]*u) for i in range(3)); d.ellipse((cx-k,cy-k,cx+k,cy+k),fill=col)
    for k in range(4):
        a=t*2+k*1.57; x=cx+math.cos(a)*(r+50); y=cy+math.sin(a)*(r+50); q=10+6*math.sin(t*6+k)
        d.polygon([(x,y-q*2),(x+q,y),(x,y+q*2),(x-q,y)],fill=YEL,outline=K)
def mark(fr,cx,cy,r,ok,lt,start):
    p=pop(lt,start,0.3)
    if p<=0: return
    d=ImageDraw.Draw(fr); r=int(r*sc01(p))
    if ok: d.line((cx-r,cy,cx-r*0.3,cy+r*0.7,cx+r,cy-r*0.8),fill=(40,200,90),width=int(r*0.4)); 
    else:
        d.line((cx-r,cy-r,cx+r,cy+r),fill=CHL,width=int(r*0.4)); d.line((cx+r,cy-r,cx-r,cy+r),fill=CHL,width=int(r*0.4))

# ---------------- backgrounds ----------------
def bg_leaf(fr,t):
    fr.paste(grad((12,84,60),(46,160,100)),(0,0)); d=ImageDraw.Draw(fr)
    for k in range(7):
        x=-100+k*200; sw=math.sin(t*1.2+k)*30
        d.polygon([(x,H),(x+60+sw,H*0.55),(x+220,H)],fill=(24,120,78)); d.line((x+110,H,x+60+sw+40,H*0.55),fill=(60,170,110),width=6)
    dots(d,0,0,W,H,90,8,(60,170,110),off=int(t*10)%90)
def bg_cream(fr,t):
    fr.paste(grad((255,250,232),(255,236,196)),(0,0)); d=ImageDraw.Draw(fr)
    dots(d,0,0,W,H,100,10,(200,235,190),off=int(t*12)%100)
    d.rectangle((0,1450,W,H),fill=(214,170,110)); d.line((0,1450,W,1450),fill=K,width=6)
def bg_fire(fr,t):
    rays(fr,540,900,t*2,(255,120,60),(255,70,60),22)
def bg_house(fr,t):
    fr.paste(grad((140,210,245),(255,238,200)),(0,0)); d=ImageDraw.Draw(fr)
    d.ellipse((120,180,320,380),fill=(255,226,90),outline=K,width=6)
    for k in range(12):
        a=math.radians(k*30+t*10); d.line((220+math.cos(a)*120,280+math.sin(a)*120,220+math.cos(a)*170,280+math.sin(a)*170),fill=(255,226,90),width=8)
    for k,(cy,sp) in enumerate(((330,26),(500,18))):
        x=(k*480+t*sp)%1500-250; d.ellipse((x,cy,x+300,cy+90),fill=WHITE,outline=K,width=4); d.ellipse((x+60,cy-40,x+220,cy+60),fill=WHITE)
    d.rectangle((0,1380,W,H),fill=(110,190,90)); d.line((0,1380,W,1380),fill=K,width=6)
    for k in range(0,W,60): d.line((k,1380,k+8+math.sin(t*3+k)*6,1350),fill=(70,150,60),width=6)
    # coconut palm
    d.line((120,1380,150,800),fill=(130,90,60),width=34)
    for k in range(6):
        a=math.radians(200+k*28+math.sin(t*1.5+k)*4); d.line((150,800,150+math.cos(a)*230,800+math.sin(a)*150),fill=(40,150,70),width=28)
    # stilt house
    d.rectangle((560,1000,1010,1250),fill=(210,150,95),outline=K,width=8)
    d.polygon([(520,1010),(785,830),(1050,1010)],fill=(160,70,50),outline=K)
    d.rectangle((640,1060,760,1170),fill=(160,225,245),outline=K,width=6); d.rectangle((830,1090,930,1250),fill=(120,80,50),outline=K,width=6)
    for x in (590,780,980): d.rectangle((x-14,1250,x+14,1390),fill=(130,90,60),outline=K,width=4)
    d.rectangle((540,1235,1030,1262),fill=(150,100,60),outline=K,width=5)
def bg_kitchen(fr,t):
    fr.paste(grad((205,145,92),(180,120,76)),(0,0)); d=ImageDraw.Draw(fr)
    for k in range(0,W,120): d.line((k,0,k,1450),fill=(160,104,62),width=5)
    d.rounded_rectangle((90,300,470,700),radius=30,fill=(160,225,245),outline=K,width=8)
    d.line((280,300,280,700),fill=K,width=6); d.line((90,500,470,500),fill=K,width=6)
    d.ellipse((330,560,430,660),fill=(80,170,80)); d.ellipse((170,590,260,650),fill=(90,185,90))
    d.rectangle((560,520,1040,540),fill=WOODD,outline=K,width=4); d.rectangle((560,760,1040,780),fill=WOODD,outline=K,width=4)
    for k,(cx,c) in enumerate(((610,(235,90,70)),(720,(250,200,60)),(830,(120,200,110)),(940,(250,250,240)))):
        d.rounded_rectangle((cx-40,420,cx+40,520),radius=16,fill=c,outline=K,width=4)
        d.rounded_rectangle((cx-40,660,cx+40,760),radius=16,fill=tuple(255-int((255-v)*0.7) for v in c),outline=K,width=4)
    for k in range(5): d.line((600+k*90,160,600+k*90,260),fill=K,width=3); d.ellipse((580+k*90,250,620+k*90,330),fill=[CHL,CHG,YEL,CHL,CHG][k],outline=K,width=3)
    d.rectangle((0,1450,W,H),fill=(120,76,44)); d.line((0,1450,W,1450),fill=K,width=6)
    d.rounded_rectangle((120,1180,960,1460),radius=24,fill=(150,98,58),outline=K,width=8)
    d.rectangle((120,1180,960,1230),fill=(215,165,110),outline=K,width=6)

# ---------------- scenes ----------------
def render(i,t,lt):
    fr=Image.new("RGB",(W,H)); z=1.0; fx=.5; fy=.5; a,b=scenes[i]; dur=b-a; ox=0
    if i==0:
        bg_leaf(fr,t); d=ImageDraw.Draw(fr)
        sticker(fr,540,430,"เขียวหวาน",160,lt,0.1,rot=-4,fill=WHITE,bg=GD); d=ImageDraw.Draw(fr)
        if lt>1.3: sticker(fr,540,700,"ไม่หวาน?!",170,lt,1.3,rot=3,fill=YEL,bg=CHL); d=ImageDraw.Draw(fr)
        sl=min(1,lt/0.6); x=-220+(300+220)*(1-(1-sl)**3)
        aon(d,x,1560,1.45,t,"think" if 2.0<lt<3.6 else ("shock" if lt>=3.6 else "smile"),arm=(-55 if lt<2.0 else None),look=1); d=ImageDraw.Draw(fr)
        chili_ch(fr,800,1160-abs(math.sin(lt*3.2))*50,1.15*sc01(pop(lt,0.5,0.4)),t,"laugh",rot=math.sin(t*4)*8)
        z=1+0.05*lt/dur
    elif i==1:
        bg_house(fr,t); d=ImageDraw.Draw(fr)
        sl=min(1,lt/1.7); x=-200+(300+200)*sl
        granny(d,820,1235,0.95,t,"smile" if lt<1.0 else "laugh"); aon(d,x,1560,1.4,t,"smile",look=1); d=ImageDraw.Draw(fr)
        popfit(d,200,"บ้านคุณยาย",150,0.1,lt,fill=WHITE,stroke=14,sc=GD)
        z=1+0.05*lt/dur; fx=0.7
    elif i==2:
        bg_kitchen(fr,t); d=ImageDraw.Draw(fr)
        pot(fr,540,1130,1.0,t); d=ImageDraw.Draw(fr)
        granny(d,830,1580,1.25,t,"smile"); aon(d,230+min(1,lt/1.2)*40,1580,1.35,t,"smile",look=1); d=ImageDraw.Draw(fr)
        if lt>1.6: aroma(d,540,900,t)
        popfit(d,200,"สีเขียวสวย!",140,0.5,lt,fill=LEAF,stroke=14,sc=GD)
        if lt>2.6: popfit(d,360,"หอมฟุ้ง~",140,2.6,lt,fill=WHITE,stroke=14,sc=GD)
        z=1+0.07*lt/dur; fy=0.62
    elif i==3:
        bg_kitchen(fr,t); d=ImageDraw.Draw(fr)
        pot(fr,540,1130,1.0,t); d=ImageDraw.Draw(fr)
        granny(d,830,1580,1.25,t,"smile"); aon(d,240,1580,1.35,t,"smile",arm=-15 if lt>0.2 else None,look=1); d=ImageDraw.Draw(fr)
        bubble(fr,460,520,700,200,"นี่แกงเขียวหวานใช่ไหม?",72,scale=sc01(pop(lt,0.8,0.3)),tail=(-1,1))
        z=1+0.04*lt/dur
    elif i==4:
        bg_cream(fr,t); d=ImageDraw.Draw(fr)
        for k,(cx,cy,r,col) in enumerate(((220,520,0,(255,110,160)),(850,480,15,(120,200,255)),(540,380,-10,(255,200,60)))):
            candy(fr,cx,cy+math.sin(t*4+k)*24,1.2*sc01(pop(lt,0.2+k*0.2,0.3)),rot=r+math.sin(t*3+k)*12,col=col)
        d=ImageDraw.Draw(fr)
        aon(d,540,1560,1.6,t,"laugh"); d=ImageDraw.Draw(fr); hearts(d,540,1000,t)
        popfit(d,640,"ชอบหวานๆ!",160,0.1,lt,fill=(255,90,150),stroke=14,sc=WHITE)
        z=1+0.05*lt/dur
    elif i==5:
        bg_kitchen(fr,t); d=ImageDraw.Draw(fr)
        cp=min(1,max(0,(lt-0.2)/0.6)); chili_ch(fr,540,1060-cp*140+0*t,0.8,t,"laugh" if lt>1.4 else "smile",rot=math.sin(t*6)*6)
        pot(fr,540,1190,1.0,t,2); d=ImageDraw.Draw(fr)
        aon(d,250,1580,1.5,t,"think" if lt<1.5 else "shock",look=1); d=ImageDraw.Draw(fr)
        sp=min(1,lt/1.2); spoon(d,330+sp*80,1180-sp*60,500+sp*40,1030-sp*40,1.2)
        popfit(d,200,"คำแรก...",170,0.1,lt,fill=WHITE,stroke=14,sc=GD)
        z=1+0.1*lt/dur; fy=0.66
    elif i==6:
        bg_fire(fr,t); d=ImageDraw.Draw(fr)
        chili_ch(fr,830,1230-abs(math.sin(lt*5))*40,1.3,t,"laugh",rot=math.sin(t*8)*10,col=CHL,hi=(255,150,130)); d=ImageDraw.Draw(fr)
        aon(d,380,1580,1.75,t,"shock"); d=ImageDraw.Draw(fr)
        fire(d,420,1150,1.2,t); tears(d,380,1580,1.75,t)
        popfit(d,260,"เผ็ดจี๊ด!!",200,0.0,lt,fill=YEL,stroke=16,sc=K)
        if lt>0.9: popfit(d,500,"น้ำตาจะไหล!",120,0.9,lt,fill=WHITE,stroke=14,sc=K)
        z=1.06+0.02*math.sin(lt*25); fx=0.5+0.03*math.sin(lt*31)
    elif i==7:
        bg_kitchen(fr,t); d=ImageDraw.Draw(fr)
        pot(fr,540,1130,1.0,t,2); d=ImageDraw.Draw(fr)
        granny(d,830,1580,1.25,t,"smile"); aon(d,240,1580,1.4,t,"think",look=1); d=ImageDraw.Draw(fr)
        qmarks(d,260,820,t,lt,0.3,size=140)
        bubble(fr,540,420,760,190,"ทำไมไม่หวานเลย?",74,scale=sc01(pop(lt,1.2,0.3)),tail=(-1,1))
        z=1+0.04*lt/dur
    elif i==8:
        bg_cream(fr,t); d=ImageDraw.Draw(fr)
        granny(d,540,1580,1.75,t,"smile"); d=ImageDraw.Draw(fr); hearts(d,540,900,t,4,(255,130,160))
        popfit(d,260,"คุณยายยิ้ม",160,0.2,lt,fill=GD,stroke=0,sc=WHITE)
        if lt>1.0: popfit(d,430,"แล้วบอกว่า...",120,1.0,lt,fill=CHL,stroke=0,sc=WHITE)
        z=1+0.06*lt/dur
    elif i==9:
        burst(fr,540,800,t,(255,236,150),(255,206,70)); d=ImageDraw.Draw(fr)
        granny(d,540,1580,1.75,t,"laugh"); d=ImageDraw.Draw(fr)
        sticker(fr,540,420,"ถามถูกคนแล้ว!",120,lt,0.1,rot=-4,fill=WHITE,bg=GD); d=ImageDraw.Draw(fr)
        z=1+0.04*lt/dur
    elif i==10:
        bg_cream(fr,t); d=ImageDraw.Draw(fr)
        popfit(d,200,'ชื่อ "หวาน"',130,0.1,lt,fill=GD,stroke=0,sc=WHITE)
        def f1(g,cx,cy,w,h):
            g.ellipse((cx-100,cy-170,cx+100,cy+30),fill=(255,110,160),outline=K,width=6); g.arc((cx-60,cy-130,cx+60,cy-10),200,330,fill=WHITE,width=12)
            f=font(120); s="หวาน"; tw=g.textlength(s,font=f); g.text((cx-tw/2,cy+60),s,font=f,fill=(255,90,150),stroke_width=8,stroke_fill=WHITE)
        card(fr,540,720,640,560,lt,0.4,COCO,f1,rot=-3); d=ImageDraw.Draw(fr)
        mark(fr,700,620,120,False,lt,1.7); d=ImageDraw.Draw(fr)
        if lt>1.7: popfit(d,1030,"ไม่ใช่รสชาติ!",120,1.7,lt,fill=CHL,stroke=14,sc=WHITE)
        granny(d,830,1590,0.95,t,"smile"); aon(d,230,1590,1.05,t,"think",look=1); d=ImageDraw.Draw(fr)
        z=1+0.04*lt/dur
    elif i==11:
        bg_leaf(fr,t); d=ImageDraw.Draw(fr)
        popfit(d,200,"แต่หมายถึง...",120,0.0,lt,fill=WHITE,stroke=14,sc=GD)
        swatch(fr,540,680,230,lt,0.3,t); d=ImageDraw.Draw(fr)
        if lt>1.2: sticker(fr,540,1050,"สีเขียวสวย",120,lt,1.2,rot=-3,fill=WHITE,bg=GD); d=ImageDraw.Draw(fr)
        chili_ch(fr,190,1440,0.8*sc01(pop(lt,2.3,0.3)),t,"laugh",rot=-8); chili_ch(fr,890,1440,0.8*sc01(pop(lt,2.6,0.3)),t,"smile",rot=8)
        aon(d,540,1580,1.0,t,"smile"); d=ImageDraw.Draw(fr)
        z=1+0.04*lt/dur
    elif i==12:
        bg_cream(fr,t); d=ImageDraw.Draw(fr)
        popfit(d,200,"ส่วนรสจริงๆ",140,0.1,lt,fill=GD,stroke=0,sc=WHITE)
        card(fr,200,760,290,500,lt,1.1,(255,200,190),lambda g,cx,cy,w,h:(chili_icon(g,cx,cy-30,1.3),g.text((cx-g.textlength("เผ็ด",font=font(90))/2,cy+110),"เผ็ด",font=font(90),fill=CHL,stroke_width=6,stroke_fill=WHITE)),rot=-5)
        card(fr,540,760,290,500,lt,2.05,(255,238,200),lambda g,cx,cy,w,h:(coco_icon(g,cx,cy-30,0.9),g.text((cx-g.textlength("มัน",font=font(90))/2,cy+110),"มัน",font=font(90),fill=(120,80,50),stroke_width=6,stroke_fill=WHITE)),rot=2)
        card(fr,880,760,290,500,lt,2.5,(200,240,210),lambda g,cx,cy,w,h:(aroma_icon(g,cx,cy-60,1.0),g.text((cx-g.textlength("หอม",font=font(90))/2,cy+110),"หอม",font=font(90),fill=GD,stroke_width=6,stroke_fill=WHITE)),rot=5)
        d=ImageDraw.Draw(fr)
        aon(d,300,1580,1.3,t,"smile",look=1); granny(d,780,1580,1.3,t,"smile"); d=ImageDraw.Draw(fr)
        z=1+0.03*lt/dur
    elif i==13:
        bg_kitchen(fr,t); d=ImageDraw.Draw(fr)
        chili_ch(fr,840,1240-abs(math.sin(lt*4))*40,1.2,t,"laugh",rot=math.sin(t*7)*9); d=ImageDraw.Draw(fr)
        aon(d,330,1580,1.7,t,"shock"); d=ImageDraw.Draw(fr)
        tears(d,330,1580,1.7,t); ricebowl(fr,540,1330,1.0,t); d=ImageDraw.Draw(fr)
        sp=math.sin(t*8)*0.5+0.5; spoon(d,480,1330-sp*30,420+sp*40,1090-sp*60,1.1)
        popfit(d,220,"ตักข้าวตามด่วน!",120,0.1,lt,fill=WHITE,stroke=14,sc=GD,maxw=1000)
        if lt>1.5: popfit(d,400,"น้ำตาไหลพราก!",110,1.5,lt,fill=YEL,stroke=14,sc=K)
        z=1+0.04*lt/dur
    elif i==14:
        bg_leaf(fr,t); d=ImageDraw.Draw(fr)
        popfit(d,200,"สรุปนะ!",170,0.0,lt,fill=YEL,stroke=14,sc=GD)
        def fg(g,cx,cy,w,h):
            for k in range(150,0,-8):
                u=k/150; g.ellipse((cx-k,cy-k-40,cx+k,cy+k-40),fill=tuple(int(GREEN[j]*(1-u)+CHGL[j]*u) for j in range(3)))
            f=font(84); s="เขียวหวาน"; tw=g.textlength(s,font=f); g.text((cx-tw/2,cy+150),s,font=f,fill=GD,stroke_width=6,stroke_fill=WHITE)
        def fx2(g,cx,cy,w,h):
            g.ellipse((cx-100,cy-190,cx+100,cy+10),fill=(255,110,160),outline=K,width=6); g.arc((cx-60,cy-150,cx+60,cy-30),200,330,fill=WHITE,width=12)
            f=font(84); s="รสหวาน"; tw=g.textlength(s,font=f); g.text((cx-tw/2,cy+60),s,font=f,fill=(255,90,150),stroke_width=6,stroke_fill=WHITE)
        card(fr,290,860,440,560,lt,0.6,COCO,fg,rot=-4); card(fr,790,860,440,560,lt,1.5,COCO,fx2,rot=4); d=ImageDraw.Draw(fr)
        mark(fr,290,1210,90,True,lt,0.9); mark(fr,790,1210,90,False,lt,2.0); d=ImageDraw.Draw(fr)
        if lt>0.8: popfit(d,1280,"= เรื่องของสี",110,0.8,lt,fill=WHITE,stroke=14,sc=GD,cx=290,maxw=480)
        if lt>2.0: popfit(d,1280,"ไม่ใช่รส!",110,2.0,lt,fill=YEL,stroke=14,sc=GD,cx=790,maxw=480)
        z=1+0.03*lt/dur
    else:
        bg_leaf(fr,t); d=ImageDraw.Draw(fr)
        aon(d,300,1560,1.45,t,"laugh"); chili_ch(fr,800,1150,1.1,t,"laugh",rot=math.sin(t*6)*8); d=ImageDraw.Draw(fr)
        if lt<0.95: popfit(d,360,"ชอบคลิปแบบนี้?",120,0.0,lt,fill=WHITE,stroke=14,sc=GD)
        else:
            p=pop(lt,0.95); s=max(0.05,min(p,1.1)); bw,bh=int(760*s),int(190*s)
            d.rounded_rectangle((540-bw//2,520-bh//2,540+bw//2,520+bh//2),radius=bh//2,fill=YEL,outline=K,width=6)
            f=font(int(92*s)); w=d.textlength("กดติดตาม",font=f); d.text((540-w/2,520-int(66*s)),"กดติดตาม",font=f,fill=GD)
            fit(d,680,"บ่าวอ้น อินดี้",110,fill=WHITE,stroke=12,sc=GD)
        z=1+0.04*lt/dur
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
        pts=[(0,0.6),(0,3.8),(1,1.6),(2,2.4),(3,1.5),(4,1.2),(5,1.6),(6,1.2),(7,1.8),(8,1.5),(9,1.0),(10,2.2),(11,2.8),(12,3.0),(13,2.0),(14,2.6),(15,2.0)]
        for n,(i,lt) in enumerate(pts):
            a,b=scenes[i]; render(i,a+lt,lt).save(f"{B}/gs{n:02d}.jpg",quality=70)
        sys.exit()
    with Pool(min(os.cpu_count(),len(scenes))) as pl: parts=pl.map(do_scene,range(len(scenes)))
    with open(f"{B}/glist.txt","w") as f:
        for x in parts: f.write(f"file '{x}'\n")
    subprocess.run(["ffmpeg","-y","-loglevel","error","-f","concat","-safe","0","-i",f"{B}/glist.txt","-i",AUDIO,
        "-map","0:v","-map","1:a","-c:v","copy","-c:a","aac","-b:a","160k","-shortest","-movflags","+faststart",OUT],check=True)
