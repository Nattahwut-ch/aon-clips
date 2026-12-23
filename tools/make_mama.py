# Cartoon-story clip: ทำไมคนไทยเรียกบะหมี่ซองว่า "มาม่า" (น้องอ้น + ป้าร้านโชห่วย + น้องซองบะหมี่ + น้องชามต้มยำ)
# palette: hot pink / teal / butter yellow, halftone dots, retro peach + night-purple kitchen scenes
import sys, os, math, subprocess, random
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_patongko import *
PINK=(255,110,155); PINKL=(255,190,210); TEAL=(70,190,180); TEALD=(35,130,130); BUT=(255,232,130); CREAM=(255,246,226); PLUM=(60,30,90)
DK=(60,25,60)
def paste_c(fr,im,cx,cy): fr.paste(im,(int(cx-im.width/2),int(cy-im.height/2)),im)
def lw(s,m=2): return max(m,int(s))
def sc01(p): return max(0.08,min(p,1.08))
# ---------- backgrounds ----------
def dots(d,x0,y0,x1,y1,step,r,col,off=0):
    for yy in range(y0,y1,step):
        for xx in range(x0-(step//2 if (yy//step)%2 else 0)+off,x1,step):
            d.ellipse((xx-r,yy-r,xx+r,yy+r),fill=col)
ITEMS=None
def items():
    global ITEMS
    if ITEMS is None:
        rnd=random.Random(7); ITEMS=[]
        for row in range(3):
            x=30
            while x<1040:
                w=rnd.choice((70,90,110)); h=rnd.choice((70,100,130)); ITEMS.append((row,x,w,h,rnd.choice([PINK,BUT,(255,150,80),(150,120,230),(120,220,150),(255,255,255)]),rnd.choice((0,1,2)))); x+=w+rnd.randint(14,34)
    return ITEMS
def shop(fr,t):
    fr.paste(grad((95,210,200),(60,165,165)),(0,0)); d=ImageDraw.Draw(fr)
    dots(d,0,0,W,1330,70,9,(120,225,215))
    for row,sy in enumerate((600,900,1200)):
        for r,x,w,h,col,kind in items():
            if r!=row: continue
            if kind==0: d.rounded_rectangle((x,sy-h,x+w,sy),radius=8,fill=col,outline=K,width=4); d.rectangle((x+8,sy-h//2-12,x+w-8,sy-h//2+14),fill=WHITE)
            elif kind==1: d.rounded_rectangle((x,sy-h*0.8,x+w*0.8,sy),radius=14,fill=col,outline=K,width=4); d.ellipse((x+8,sy-h*0.8-8,x+w*0.8-8,sy-h*0.8+10),fill=(220,220,230),outline=K,width=3)
            else: d.rounded_rectangle((x+10,sy-h,x+w*0.7,sy),radius=14,fill=col,outline=K,width=4); d.rectangle((x+w*0.2,sy-h-30,x+w*0.5,sy-h),fill=col,outline=K,width=4)
        d.rectangle((0,sy,W,sy+26),fill=(165,110,60),outline=K,width=5)
    # garland with sway
    for k in range(0,W+120,120):
        x=k; y=70+math.sin(k/180)*26
        d.line((x,y,x+120,70+math.sin((k+120)/180)*26),fill=K,width=4)
        sw=math.sin(t*2+k/100)*6
        d.polygon([(x+10,y+2),(x+110,y+2),(x+60+sw,y+80)],fill=[PINK,BUT,(255,255,255)][(k//120)%3],outline=K)
    # counter + floor
    d.rectangle((0,1330,W,1380),fill=(190,130,70),outline=K,width=6)
    d.rectangle((0,1380,W,1560),fill=PINKL); d.line((0,1560,W,1560),fill=K,width=5)
    for xx in range(60,W,180): d.rounded_rectangle((xx,1410,xx+130,1520),radius=18,fill=(255,225,235),outline=K,width=4)
    for r in range(8):
        for c in range(14):
            if (r+c)%2==0: d.rectangle((c*90,1560+r*45,c*90+90,1560+r*45+45),fill=(255,250,235))
            else: d.rectangle((c*90,1560+r*45,c*90+90,1560+r*45+45),fill=(255,170,195))
def street(fr,t):
    fr.paste(grad((130,205,250),(255,238,215)),(0,0)); d=ImageDraw.Draw(fr)
    for i in range(4):
        x=(i*400+t*22)%1700-300; y=170+i*120
        d.ellipse((x,y,x+300,y+80),fill=WHITE); d.ellipse((x+70,y-40,x+230,y+50),fill=WHITE)
    off=(t*14)%900
    for k in range(-1,3):
        bx=k*900-off
        for j,(w,h,c) in enumerate(((200,420,(255,200,215)),(160,560,(190,225,250)),(220,360,(255,240,170)),(170,500,(205,240,215)))):
            x=bx+j*225; d.rectangle((x,1200-h,x+w,1200),fill=c,outline=K,width=4)
            for wy in range(1200-h+40,1150,90):
                for wx in (x+30,x+w-70): d.rectangle((wx,wy,wx+36,wy+46),fill=(255,255,255),outline=K,width=3)
    # shop awning
    d.rectangle((0,640,W,1330),fill=TEAL); dots(d,0,640,W,1330,70,9,(120,225,215))
    for xx in range(0,W,120):
        d.rectangle((xx,640,xx+120,780),fill=PINK if (xx//120)%2 else WHITE,outline=K,width=4)
        d.pieslice((xx,740,xx+120,830),0,180,fill=PINK if (xx//120)%2 else WHITE,outline=K,width=4)
    d.rectangle((0,1330,W,1380),fill=(190,130,70),outline=K,width=6); d.rectangle((0,1380,W,1560),fill=PINKL); d.line((0,1560,W,1560),fill=K,width=5)
    d.rectangle((0,1560,W,H),fill=(190,190,205))
    for k in range(-1,12):
        x=k*110+(-t*70)%110; d.rectangle((x,1700,x+60,1716),fill=WHITE)
def retro(fr,t,tone=0):
    fr.paste(grad((255,226,190),(250,185,150)),(0,0)); d=ImageDraw.Draw(fr)
    for k in range(16):
        a0=math.radians(k*360/16+t*3); a1=math.radians((k+0.5)*360/16+t*3)
        d.polygon([(540,760),(540+math.cos(a0)*2000,760+math.sin(a0)*2000),(540+math.cos(a1)*2000,760+math.sin(a1)*2000)],fill=(255,238,205))
    dots(d,0,0,W,1500,60,5,(250,200,165),off=int(t*10)%60)
    d.rectangle((0,1450,W,H),fill=(170,110,70)); d.line((0,1450,W,1450),fill=K,width=6)
    for k in range(0,W,160): d.line((k,1450,k-60,H),fill=(130,80,50),width=4)
def night(fr,t):
    fr.paste(grad((38,22,80),(105,55,130)),(0,0)); d=ImageDraw.Draw(fr)
    d.rounded_rectangle((620,260,980,700),radius=40,fill=(25,20,70),outline=K,width=8)
    for k in range(14):
        x=640+(k*97)%320; y=290+(k*131)%380; r=3+((math.sin(t*3+k)+1)*2.5)
        d.ellipse((x-r,y-r,x+r,y+r),fill=(255,250,200))
    d.ellipse((780,330,900,450),fill=(255,244,190),outline=K,width=5); d.ellipse((815,320,935,430),fill=(25,20,70))
    d.line((800,260,800,700),fill=K,width=8); d.line((620,480,980,480),fill=K,width=8)
    lx=300+math.sin(t*1.6)*26; d.line((300,0,lx,300),fill=K,width=6)
    d.pieslice((lx-110,290,lx+110,470),180,360,fill=(255,200,90),outline=K,width=6); d.ellipse((lx-26,430,lx+26,480),fill=(255,250,200))
    d.rectangle((0,1400,W,H),fill=(75,40,100)); d.line((0,1400,W,1400),fill=K,width=6)
    for r in range(0,6):
        for c in range(0,14):
            if (r+c)%2==0: d.rectangle((c*80,1400+r*70,c*80+80,1400+r*70+70),fill=(95,55,120))
def rays(fr,cx,cy,t,c1,c2,n=18):
    d=ImageDraw.Draw(fr); d.rectangle((0,0,W,H),fill=c2)
    for k in range(n):
        a0=math.radians(k*360/n+t*8); a1=math.radians((k+0.5)*360/n+t*8)
        d.polygon([(cx,cy),(cx+math.cos(a0)*2400,cy+math.sin(a0)*2400),(cx+math.cos(a1)*2400,cy+math.sin(a1)*2400)],fill=c1)
    dots(d,0,0,W,H,80,7,tuple(min(255,v+18) for v in c2),off=int(t*14)%80)
# ---------- characters ----------
def aunt(d,cx,gy,s,t,mood="smile",give=False):
    bob=math.sin(t*2.5)*2*s; gy+=bob; sk=(240,200,165); k=K
    for sx in (-1,1):
        d.rounded_rectangle((cx+sx*26*s-17*s,gy-80*s,cx+sx*26*s+17*s,gy-8*s),radius=int(8*s),fill=(120,100,160),outline=k,width=lw(4*s))
        d.ellipse((cx+sx*26*s-26*s,gy-24*s,cx+sx*26*s+30*s,gy+4*s),fill=(60,45,40),outline=k,width=lw(4*s))
    up=mood=="laugh"
    for sx in (-1,1):
        sh=(cx+sx*64*s,gy-190*s)
        if give and sx<0: a=math.radians(165+math.sin(t*6)*3)
        elif up: a=math.radians((-70 if sx>0 else -110)+math.sin(t*12)*12)
        else: a=math.radians(78 if sx>0 else 102)
        e=(sh[0]+math.cos(a)*105*s,sh[1]+math.sin(a)*105*s)
        d.line((*sh,*e),fill=(255,140,175),width=int(30*s)); d.ellipse((e[0]-18*s,e[1]-18*s,e[0]+18*s,e[1]+18*s),fill=sk,outline=k,width=lw(3*s))
    d.rounded_rectangle((cx-70*s,gy-218*s,cx+70*s,gy-68*s),radius=int(32*s),fill=(255,140,175),outline=k,width=lw(4*s))
    for ox,oy in ((-35,-180),(10,-150),(-15,-110),(40,-190),(38,-120),(-48,-130)):
        d.ellipse((cx+(ox-10)*s,gy+(oy-10)*s,cx+(ox+10)*s,gy+(oy+10)*s),fill=(255,240,170),outline=k,width=lw(2*s,1))
    d.rounded_rectangle((cx-48*s,gy-130*s,cx+48*s,gy-68*s),radius=int(14*s),fill=(250,250,255),outline=k,width=lw(3*s))   # apron
    hy=gy-305*s
    for sx in (-1,1):   # hair puffs
        for oy in (-80,-40): d.ellipse((cx+sx*70*s-34*s,hy+oy*s-34*s,cx+sx*70*s+34*s,hy+oy*s+34*s),fill=(190,175,215),outline=k,width=lw(3*s))
    d.ellipse((cx-60*s,hy-150*s,cx+60*s,hy-60*s),fill=(190,175,215),outline=k,width=lw(4*s))  # bun
    d.ellipse((cx-86*s,hy-88*s,cx+86*s,hy+82*s),fill=sk,outline=k,width=lw(4*s))
    d.pieslice((cx-90*s,hy-96*s,cx+90*s,hy+20*s),180,360,fill=(190,175,215),outline=k,width=lw(3*s))
    eyes(d,cx,hy-8*s,s,t,gap=32,shock=False,off=0.6,r=15); brows(d,cx,hy-44*s,s,"laugh" if up else "smile")
    for sx in (-1,1): d.ellipse((cx+sx*32*s-30*s,hy-40*s,cx+sx*32*s+30*s,hy+22*s),outline=(150,60,110),width=lw(5*s,3))   # glasses
    d.line((cx-4*s,hy-10*s,cx+4*s,hy-10*s),fill=(150,60,110),width=lw(4*s,3))
    for sx in (-1,1): d.ellipse((cx+sx*60*s-15*s,hy+14*s,cx+sx*60*s+15*s,hy+34*s),fill=(250,150,140))
    mouth(d,cx,hy+32*s,s,"laugh" if up else ("smile" if mood!="think" else "smile"),t)
def kid(d,cx,gy,s,t,mood="smile",col=(90,160,240)):
    bob=math.sin(t*3.3)*3*s; gy+=bob; sk=(246,208,168); k=K
    for sx in (-1,1):
        d.rounded_rectangle((cx+sx*22*s-14*s,gy-70*s,cx+sx*22*s+14*s,gy-8*s),radius=int(7*s),fill=(240,240,245),outline=k,width=lw(4*s))
        d.ellipse((cx+sx*22*s-22*s,gy-20*s,cx+sx*22*s+26*s,gy+4*s),fill=(220,60,70),outline=k,width=lw(4*s))
    up=mood=="laugh"
    for sx in (-1,1):
        sh=(cx+sx*52*s,gy-165*s); a=math.radians((-75 if sx>0 else -105)+math.sin(t*10)*10) if up else math.radians(80 if sx>0 else 100)
        e=(sh[0]+math.cos(a)*85*s,sh[1]+math.sin(a)*85*s)
        d.line((*sh,*e),fill=col,width=int(26*s)); d.ellipse((e[0]-15*s,e[1]-15*s,e[0]+15*s,e[1]+15*s),fill=sk,outline=k,width=lw(3*s))
    d.rounded_rectangle((cx-54*s,gy-180*s,cx+54*s,gy-60*s),radius=int(26*s),fill=col,outline=k,width=lw(4*s))
    hy=gy-255*s
    for sx in (-1,1): d.ellipse((cx+sx*88*s-26*s,hy-30*s,cx+sx*88*s+26*s,hy+40*s),fill=(40,30,35),outline=k,width=lw(3*s))
    d.ellipse((cx-76*s,hy-76*s,cx+76*s,hy+72*s),fill=sk,outline=k,width=lw(4*s))
    d.pieslice((cx-80*s,hy-82*s,cx+80*s,hy+14*s),180,360,fill=(40,30,35))
    eyes(d,cx,hy-6*s,s*0.95,t,gap=30,off=1.7,r=15); brows(d,cx,hy-40*s,s*0.9,"smile")
    for sx in (-1,1): d.ellipse((cx+sx*52*s-13*s,hy+12*s,cx+sx*52*s+13*s,hy+30*s),fill=(250,150,140))
    mouth(d,cx,hy+28*s,s*0.9,"laugh" if up else "smile",t)
def packet(fr,cx,cy,s,t,c1,c2,mood="smile",rot=0,label="",legs=False,run=0.0,sweat=False):
    S=int(760*s); im=Image.new("RGBA",(S,S),(0,0,0,0)); g=ImageDraw.Draw(im); c=S/2
    if legs:
        for sx in (-1,1):
            sw=math.sin(t*12+(0 if sx>0 else math.pi))*18*s*run
            g.line((c+sx*60*s,c+225*s,c+sx*60*s+sw,c+310*s),fill=K,width=lw(10*s))
            g.ellipse((c+sx*60*s+sw-26*s,c+296*s,c+sx*60*s+sw+30*s,c+324*s),fill=(70,50,40),outline=K,width=lw(4*s))
    for sx in (-1,1):
        sw=math.sin(t*12+(0 if sx>0 else math.pi))*20*s*run if run else math.sin(t*3+sx)*6*s
        g.line((c+sx*150*s,c+10*s,c+sx*210*s,c+60*s+sw),fill=K,width=lw(9*s)); g.ellipse((c+sx*210*s-15*s,c+60*s+sw-15*s,c+sx*210*s+15*s,c+60*s+sw+15*s),fill=c1,outline=K,width=lw(3*s))
    pts=[(c-150*s+i*25*s,c-230*s-(14*s if i%2 else 0)) for i in range(13)]
    pts+= [(c+150*s-i*25*s,c+230*s+(14*s if i%2 else 0)) for i in range(13)]
    g.polygon(pts,fill=c1,outline=K); g.line(pts+[pts[0]],fill=K,width=lw(5*s))
    g.rectangle((c-146*s,c-10*s,c+146*s,c+120*s),fill=c2); g.line((c-146*s,c-10*s,c+146*s,c-10*s),fill=K,width=lw(4*s)); g.line((c-146*s,c+120*s,c+146*s,c+120*s),fill=K,width=lw(4*s))
    if label:
        f=font(max(8,int(58*s))); sz=58
        while sz>14 and g.textlength(label,font=f)>270*s: sz-=3; f=font(max(8,int(sz*s)))
        tw=g.textlength(label,font=f); g.text((c-tw/2,c+(55-sz*0.6)*s),label,font=f,fill=WHITE,stroke_width=lw(6*s),stroke_fill=K)
    eyes(g,c,c-130*s,s*1.1,t,gap=48,off=0.4,r=17,shock=(mood=="shock")); mouth(g,c,c-72*s,s*1.1,mood,t)
    for sx in (-1,1): g.ellipse((c+sx*98*s-16*s,c-110*s,c+sx*98*s+16*s,c-86*s),fill=(255,150,150))
    if sweat:
        for k in range(2):
            ph=(t*2+k*0.5)%1; x=c+160*s+k*24*s; y=c-200*s+ph*90*s
            g.ellipse((x-9*s,y-12*s,x+9*s,y+12*s),fill=(120,200,255),outline=K,width=2)
    im=im.rotate(rot,resample=Image.BICUBIC); paste_c(fr,im,cx,cy)
def bowl(fr,cx,cy,s,t,mood="smile"):
    S=int(780*s); im=Image.new("RGBA",(S,S),(0,0,0,0)); g=ImageDraw.Draw(im); c=S/2
    g.chord((c-250*s,c-130*s,c+250*s,c+270*s),0,180,fill=CREAM,outline=K,width=lw(6*s))
    g.chord((c-250*s,c-130*s,c+250*s,c+270*s),20,70,fill=PINKL)
    g.rectangle((c-110*s,c+250*s,c+110*s,c+285*s),fill=(240,225,200),outline=K,width=lw(5*s))
    g.ellipse((c-250*s,c-190*s,c+250*s,c-60*s),fill=(255,130,60),outline=K,width=lw(6*s))
    for k in range(7):
        x=c+(-190+k*63)*s; g.arc((x-45*s,c-170*s,x+45*s,c-90*s),180+(k*40)%90,360-(k*30)%60,fill=(255,230,120),width=lw(11*s))
    g.pieslice((c+20*s,c-200*s,c+140*s,c-110*s),180,360,fill=(255,170,170),outline=K,width=lw(4*s))
    g.ellipse((c-150*s,c-160*s,c-95*s,c-130*s),fill=(120,200,100),outline=K,width=lw(3*s))
    eyes(g,c,c+40*s,s*1.2,t,gap=60,off=0.2,r=19); mouth(g,c,c+105*s,s*1.4,mood,t)
    for sx in (-1,1): g.ellipse((c+sx*135*s-20*s,c+70*s,c+sx*135*s+20*s,c+98*s),fill=(255,150,150))
    paste_c(fr,im,cx,cy)
    d=ImageDraw.Draw(fr); steam(d,cx,cy-150*s,t,4,1.3*s)
def hearts(d,cx,cy,t,n=5,col=(255,80,130)):
    for k in range(n):
        ph=(t*0.6+k/n)%1; x=cx+math.sin(ph*5+k*2)*90+(k-2)*55; y=cy-ph*340; r=(14+ph*10)
        d.ellipse((x-r,y-r,x,y),fill=col); d.ellipse((x,y-r,x+r,y),fill=col); d.polygon([(x-r,y-r*0.5),(x+r,y-r*0.5),(x,y+r*1.1)],fill=col)
def tag(d):
    f=font(40); s="บ่าวอ้น อินดี้"; w=d.textlength(s,font=f)
    d.rounded_rectangle((W-w-90,40,W-30,108),radius=30,fill=(0,0,0)); d.text((W-w-60,48),s,font=f,fill=YEL)
def qmarks(d,cx,cy,t,lt,start,size=120):
    p=pop(lt,start)
    if p<=0: return
    for k,(ox,oy,sz) in enumerate(((-90,0,1.0),(10,-70,1.3),(110,10,0.9))):
        f=font(int(size*sz*min(p,1.1))); wob=math.sin(t*9+k)*6
        d.text((cx+ox+wob,cy+oy),"?",font=f,fill=YEL,stroke_width=10,stroke_fill=K)
def sticker(fr,cx,cy,txt,size,lt,start=0.0,rot=-6,fill=WHITE,bg=BUT):
    p=pop(lt,start,0.4)
    if p<=0: return
    f=font(size); tmp=Image.new("RGB",(10,10)); w=int(ImageDraw.Draw(tmp).textlength(txt,font=f))+120; h=int(size*1.7)
    im=Image.new("RGBA",(w+60,h+60),(0,0,0,0)); g=ImageDraw.Draw(im)
    g.rounded_rectangle((30,30,w+30,h+30),radius=60,fill=bg,outline=K,width=10)
    g.text((30+60,30+(h-size)//2-size*0.12),txt,font=f,fill=fill,stroke_width=14,stroke_fill=DK)
    im=im.rotate(rot+math.sin(lt*3)*2,resample=Image.BICUBIC,expand=True)
    im=im.resize((max(2,int(im.width*min(p,1.08))),max(2,int(im.height*min(p,1.08)))))
    fr.paste(im,(int(cx-im.width/2),int(cy-im.height/2)),im)
# ---------- timeline ----------
scenes=[(0,5.0),(5.0,8.5),(8.5,11.3),(11.3,15.4),(15.4,17.1),(17.1,20.5),(20.5,23.2),(23.2,26.7),(26.7,31.7),(31.7,35.3),(35.3,40.0),(40.0,42.1),(42.1,44.7),(44.7,47.6),(47.6,50.76)]
SUBS=[(0.08,0.75,'น้องอ้นครับ!'),(0.98,1.6,'รู้ไหม'),(1.6,3.06,'ทำไมคนไทยเรียกบะหมี่ซอง'),(3.06,4.9,'ว่า "มาม่า" ทุกยี่ห้อเลย?'),
(5.22,5.87,'วันนี้'),(5.87,7.7,'น้องอ้นเดินเข้าร้านโชห่วยป้า'),(7.7,8.5,'แล้วบอกว่า'),(8.68,9.2,'"ป้าครับ'),(9.3,10.4,'เอามาม่าซองนึง!"'),
(11.46,12.6,'ป้ายื่นซองให้'),(12.84,15.3,'แต่ซองนั้น ไม่ใช่ยี่ห้อมาม่าเลยนะ!'),(15.62,16.9,'น้องอ้นงงไปเลย'),
(17.24,18.6,'ป้าหัวเราะแล้วบอกว่า'),(18.84,20.3,'ถามถูกคนแล้วหลาน!'),(20.6,23.0,'จริงๆ มาม่าไม่ใช่เจ้าแรกนะ'),
(23.32,26.6,'บะหมี่ซองมาถึงไทย ราวปี พ.ศ. 2514'),(26.9,29.0,'มีหลายยี่ห้อมาก่อนมาม่าอีก'),(29.22,31.7,'มาม่าเพิ่งตามมาอีกสองสามปีต่อมา'),
(31.9,33.4,'แต่คนกินแล้วติดใจ'),(33.5,35.2,'โดยเฉพาะรสต้มยำกุ้ง'),(35.24,37.3,'ที่เชื่อกันว่าทำให้ดังสุดๆ'),(37.44,39.9,'ใครจะซื้อบะหมี่ซอง ก็พูดติดปากว่า'),(40.0,40.8,'"เอามาม่า!"'),(40.96,42.0,'เรียกกันจนชิน'),
(42.2,44.6,'ที่แท้ มาม่าเป็นชื่อยี่ห้อ'),(44.76,47.5,'แต่กลายเป็นคำเรียกแทนบะหมี่ซองไปแล้ว!'),(47.76,48.6,'ชอบคลิปแบบนี้'),(48.74,50.76,'กดติดตาม บ่าวอ้น อินดี้ ไว้เลยครับ!')]
def subtitle(d,t):
    for a,b,s in SUBS:
        if a<=t<b:
            size=66; f=font(size)
            while d.textlength(s,font=f)>960: size-=2; f=font(size)
            w=d.textlength(s,font=f)
            d.rounded_rectangle(((W-w)/2-30,1630,(W+w)/2+30,1630+size+50),radius=24,fill=(0,0,0))
            d.text(((W-w)/2,1645),s,font=f,fill=WHITE,stroke_width=4,stroke_fill=(0,0,0)); return
# ---------- scenes ----------
def render(i,t,lt):
    fr=Image.new("RGB",(W,H)); z=1.0; fx=.5; fy=.5; dur=scenes[i][1]-scenes[i][0]
    if i==0:
        rays(fr,540,820,t,(255,150,185),PINK); d=ImageDraw.Draw(fr)
        sticker(fr,540,560,"มาม่า?!",230,lt,0.0,rot=-5,bg=BUT)
        sl=min(1,lt/0.6); x=-220+(300+220)*(1-(1-sl)**3)
        aon(d,x,1560,1.45,t,"shock" if lt>2.2 else "smile",arm=(-55 if lt>1.0 else None),look=1); d=ImageDraw.Draw(fr)
        packet(fr,790,1230-abs(math.sin(lt*3.5))*50,1.0*sc01(pop(lt,0.5,0.35)),t,(120,220,205),PINKL,"smile",rot=math.sin(t*3)*7,label="บะหมี่ซอง")
        d=ImageDraw.Draw(fr)
        if lt>2.7: popfit(d,980,"ทุกยี่ห้อ?",130,2.7,lt,fill=WHITE,stroke=14,sc=DK)
        z=1+0.05*lt/dur
    elif i==1:
        shop(fr,t); d=ImageDraw.Draw(fr)
        aunt(d,820,1470,1.3,t,"smile"); d=ImageDraw.Draw(fr)
        d.rectangle((0,1330,W,1380),fill=(190,130,70),outline=K,width=6); d.rectangle((0,1380,W,1560),fill=PINKL); d.line((0,1560,W,1560),fill=K,width=5)
        for xx in range(60,W,180): d.rounded_rectangle((xx,1410,xx+130,1520),radius=18,fill=(255,225,235),outline=K,width=4)
        sl=min(1,lt/2.4); x=-160+(380+160)*sl
        aon(d,x,1580+math.sin(lt*9)*6*(1-sl),1.35,t,"smile",look=1); d=ImageDraw.Draw(fr)
        popfit(d,200,"วันนี้ ที่ร้านโชห่วยป้า",100,0.2,lt,fill=WHITE,stroke=12,sc=TEALD,maxw=1000)
        z=1+0.05*lt/dur; fx=0.4
    elif i==2:
        shop(fr,t); d=ImageDraw.Draw(fr)
        aunt(d,840,1470,1.4,t,"smile"); d=ImageDraw.Draw(fr)
        d.rectangle((0,1330,W,1380),fill=(190,130,70),outline=K,width=6); d.rectangle((0,1380,W,1560),fill=PINKL); d.line((0,1560,W,1560),fill=K,width=5)
        aon(d,280,1590,1.55,t,"smile",arm=-50,look=1); d=ImageDraw.Draw(fr)
        if lt>0.35: bubble(fr,300,560,430,170,"ป้าครับ!",84,scale=pop(lt,0.35),tail=(-0.2,1))
        if lt>1.1: bubble(fr,640,790,800,190,"เอามาม่าซองนึง!",80,fill=(255,245,200),scale=pop(lt,1.1),tail=(-0.8,1))
        z=1+0.06*lt/dur; fx=0.3
    elif i==3:
        shop(fr,t); d=ImageDraw.Draw(fr)
        aunt(d,850,1470,1.4,t,"smile",give=True); d=ImageDraw.Draw(fr)
        d.rectangle((0,1330,W,1380),fill=(190,130,70),outline=K,width=6); d.rectangle((0,1380,W,1560),fill=PINKL); d.line((0,1560,W,1560),fill=K,width=5)
        u=min(1,max(0,(lt-0.3)/1.1)); px=700-(700-400)*(1-(1-u)**3)
        packet(fr,px,1190-math.sin(u*math.pi)*70,0.62,t,(255,170,70),(150,120,230),"smile",rot=math.sin(t*4)*6,label="ยี่ห้ออื่น"); d=ImageDraw.Draw(fr)
        aon(d,200,1590,1.5,t,"think" if lt>1.6 else "smile",look=1); d=ImageDraw.Draw(fr)
        if lt>0.2 and lt<1.9: bubble(fr,800,780,420,160,"นี่จ้ะ",84,scale=pop(lt,0.2),tail=(0.3,1))
        qmarks(d,130,720,t,lt,1.9)
        if lt>2.7: popfit(d,380,"ไม่ใช่มาม่า!",120,2.7,lt,fill=YEL,stroke=14,sc=DK)
        z=1+0.04*lt/dur
    elif i==4:
        rays(fr,540,900,t,(255,236,140),(255,200,90),16); d=ImageDraw.Draw(fr)
        aon(d,400,1590,2.1*sc01(pop(lt,0.0,0.25)),t,"shock",look=1); d=ImageDraw.Draw(fr)
        packet(fr,860,1180,0.55,t,(255,170,70),(150,120,230),"smile",rot=12+math.sin(t*5)*4,label="ยี่ห้ออื่น"); d=ImageDraw.Draw(fr)
        qmarks(d,250,560,t,lt,0.0,size=150)
        z=1+0.12*lt/dur
    elif i==5:
        rays(fr,540,860,t,(150,235,225),TEAL,18); d=ImageDraw.Draw(fr)
        aunt(d,540,1570,2.0*sc01(pop(lt,0.0,0.3)),t,"laugh"); d=ImageDraw.Draw(fr)
        popfit(d,200,"ฮ่าๆๆ",190,0.3,lt,fill=WHITE,stroke=14,sc=TEALD)
        if lt>1.55: popfit(d,470,"ถามถูกคนแล้วหลาน!",100,1.55,lt,fill=YEL,stroke=12,sc=DK,maxw=1020)
        z=1+0.08*lt/dur
    elif i==6:
        rays(fr,540,860,t,(255,150,185),PINK,18); d=ImageDraw.Draw(fr)
        packet(fr,540,1060,1.3*sc01(pop(lt,0.0,0.3)),t,PINKL,(255,235,150),"smile",rot=math.sin(t*4)*4,label="มาม่า"); d=ImageDraw.Draw(fr)
        popfit(d,200,"เจ้าแรก?",190,0.4,lt,fill=WHITE,stroke=14,sc=DK)
        if lt>1.0:
            u=min(1,(lt-1.0)/0.25); d.line((170,360,170+740*u,360-50*u),fill=RED,width=28)
        if lt>1.5: popfit(d,1380,"ไม่ใช่นะ!",150,1.5,lt,fill=YEL,stroke=14,sc=DK)
        z=1+0.05*lt/dur
    elif i==7:
        retro(fr,t); d=ImageDraw.Draw(fr)
        yr=2510+min(4,int(lt/0.3))
        cal=Image.new("RGBA",(700,760),(0,0,0,0)); g=ImageDraw.Draw(cal)
        g.rounded_rectangle((20,40,680,720),radius=40,fill=WHITE,outline=K,width=10); g.rounded_rectangle((20,40,680,230),radius=40,fill=RED,outline=K,width=10); g.rectangle((20,150,680,230),fill=RED)
        g.line((20,230,680,230),fill=K,width=8)
        for rx in (160,540): g.ellipse((rx-24,0,rx+24,80),fill=(200,200,210),outline=K,width=6)
        f=font(110); tw=g.textlength("พ.ศ.",font=f); g.text((350-tw/2,80),"พ.ศ.",font=f,fill=WHITE,stroke_width=8,stroke_fill=K)
        f=font(210); s2=str(yr); tw=g.textlength(s2,font=f); g.text((350-tw/2,330),s2,font=f,fill=DK,stroke_width=0)
        p=sc01(pop(lt,0.0,0.4)); cal=cal.rotate(math.sin(t*2.5)*3,resample=Image.BICUBIC); cal=cal.resize((int(cal.width*p),int(cal.height*p)))
        fr.paste(cal,(int(540-cal.width/2),int(250-cal.height*0.0)),cal); d=ImageDraw.Draw(fr)
        pk=[((255,170,70),(150,120,230)),((110,200,255),(255,235,150)),((140,225,120),(255,150,180))]
        for k in range(3):
            st=1.0+k*0.45; u=min(1,max(0,(lt-st)/0.5))
            if u<=0: continue
            packet(fr,260+k*270,1260-math.sin(u*math.pi)*90,0.5,t+k,pk[k][0],pk[k][1],"smile",rot=math.sin(t*3+k)*8)
        aon(d,130,1590,1.2,t,"think",look=1); d=ImageDraw.Draw(fr)
        if lt>2.3: popfit(d,1060,"บะหมี่ซองมาถึงไทย",96,2.3,lt,fill=WHITE,stroke=12,sc=DK,maxw=1000)
        z=1+0.04*lt/dur
    elif i==8:
        retro(fr,t); d=ImageDraw.Draw(fr)
        d.rectangle((40,1280,1040,1320),fill=(165,110,60),outline=K,width=6)
        cols=[((255,170,70),(150,120,230)),((110,200,255),(255,235,150)),((140,225,120),(255,150,180)),((190,150,255),(255,235,150)),((255,220,90),(110,200,255))]
        for k in range(5):
            u=pop(lt,0.2+k*0.38,0.3)
            if u<=0: continue
            packet(fr,150+k*195,1050-abs(math.sin(lt*3+k))*14,0.5*sc01(u),t+k,cols[k][0],cols[k][1],"smile",rot=math.sin(t*3+k)*5)
        d=ImageDraw.Draw(fr)
        popfit(d,200,"มีหลายยี่ห้อ มาก่อน",100,0.1,lt,fill=WHITE,stroke=12,sc=DK,maxw=1000)
        if lt>2.4:
            u=min(1,(lt-2.4)/0.9); x=1300-(1300-780)*(1-(1-u)**3)
            packet(fr,x,1250,0.65,t,PINKL,(255,235,150),"shock" if u<1 else "smile",rot=-8*(1-u),label="มาม่า",legs=True,run=1.0 if u<1 else 0.0,sweat=u<1); d=ImageDraw.Draw(fr)
            if lt>3.0: bubble(fr,760,610,560,160,"รอด้วยยย!",80,scale=pop(lt,3.0),tail=(0.1,1))
            if lt>3.7: popfit(d,380,"อีกสองสามปีต่อมา",90,3.7,lt,fill=YEL,stroke=12,sc=DK,maxw=1000)
        z=1+0.04*lt/dur
    elif i==9:
        night(fr,t); d=ImageDraw.Draw(fr)
        bowl(fr,640,1160+math.sin(t*3)*8,1.35*sc01(pop(lt,0.0,0.35)),t,"laugh" if lt>1.6 else "smile"); d=ImageDraw.Draw(fr)
        aon(d,210,1590,1.35,t,"laugh" if lt>1.0 else "smile",look=1); d=ImageDraw.Draw(fr)
        hearts(d,300,1050,t)
        popfit(d,230,"รสต้มยำกุ้ง",150,0.2,lt,fill=(255,170,90),stroke=14,sc=DK)
        if lt>1.7: popfit(d,430,"ฮิตสุดๆ!",150,1.7,lt,fill=YEL,stroke=14,sc=DK)
        z=1+0.05*lt/dur
    elif i==10:
        street(fr,t); d=ImageDraw.Draw(fr)
        aunt(d,890,1470,1.25,t,"smile"); d=ImageDraw.Draw(fr)
        d.rectangle((0,1330,W,1380),fill=(190,130,70),outline=K,width=6); d.rectangle((0,1380,W,1560),fill=PINKL); d.line((0,1560,W,1560),fill=K,width=5)
        kid(d,170,1600,1.25,t,"laugh" if lt>1.0 else "smile"); uncle(d,430,1610,1.15,t,"smile"); aon(d,680,1600,1.2,t,"laugh" if lt>2.5 else "smile"); d=ImageDraw.Draw(fr)
        popfit(d,330,"ใครๆ ก็ติดปาก",120,0.1,lt,fill=WHITE,stroke=14,sc=DK)
        if lt>1.0: bubble(fr,190,1010,330,130,"มาม่า!",76,scale=pop(lt,1.0),tail=(0,1))
        if lt>2.0: bubble(fr,520,930,330,130,"มาม่า!",76,fill=(255,245,200),scale=pop(lt,2.0),tail=(0,1))
        if lt>3.0: bubble(fr,800,820,330,130,"มาม่า!",76,scale=pop(lt,3.0),tail=(0,1))
        z=1+0.04*lt/dur
    elif i==11:
        rays(fr,540,860,t,(255,236,140),(255,205,90),20); d=ImageDraw.Draw(fr)
        aon(d,250,1590,1.3,t,"laugh"); kid(d,520,1600,1.15,t,"laugh",col=(255,120,120)); uncle(d,820,1600,1.2,t,"shock"); d=ImageDraw.Draw(fr)
        for k,(bx,by,col) in enumerate(((250,560,WHITE),(790,500,(255,245,200)),(300,860,(255,225,235)),(780,820,WHITE))):
            if lt>0.05+k*0.4: bubble(fr,bx,by,470,150,"เอามาม่า!",74,fill=col,scale=pop(lt,0.05+k*0.4,0.25),tail=(0,1))
        if lt>1.2: popfit(d,1000,"เรียกกันจนชิน",110,1.2,lt,fill=WHITE,stroke=12,sc=DK)
        z=1+0.06*lt/dur
    elif i==12:
        rays(fr,540,860,t,(130,220,215),TEAL,16); d=ImageDraw.Draw(fr)
        packet(fr,340,1130,1.15*sc01(pop(lt,0.0,0.3)),t,PINKL,(255,235,150),"smile",rot=math.sin(t*3)*5,label="มาม่า"); d=ImageDraw.Draw(fr)
        # hanging price-tag sign
        if lt>0.9:
            p=pop(lt,0.9,0.4); tg=Image.new("RGBA",(520,360),(0,0,0,0)); g=ImageDraw.Draw(tg)
            g.line((260,0,260,70),fill=K,width=8); g.rounded_rectangle((20,70,500,320),radius=40,fill=BUT,outline=K,width=10); g.ellipse((236,88,284,136),fill=(200,200,210),outline=K,width=6)
            f=font(86); tw=g.textlength("ชื่อยี่ห้อ",font=f); g.text((260-tw/2,170),"ชื่อยี่ห้อ",font=f,fill=DK)
            tg=tg.rotate(math.sin(t*3)*5,center=(260,0),resample=Image.BICUBIC); tg=tg.resize((int(tg.width*min(p,1.05)),int(tg.height*min(p,1.05))))
            fr.paste(tg,(int(790-tg.width/2),int(560)),tg)
        d=ImageDraw.Draw(fr)
        popfit(d,200,"ที่แท้…",170,0.0,lt,fill=WHITE,stroke=14,sc=TEALD)
        z=1+0.05*lt/dur
    elif i==13:
        rays(fr,540,860,t,(255,150,185),PINK,18); d=ImageDraw.Draw(fr)
        popfit(d,230,"บะหมี่ซอง",200,0.0,lt,fill=WHITE,stroke=14,sc=DK)
        cols=[((255,170,70),(150,120,230)),((110,200,255),(255,235,150)),((140,225,120),(255,150,180)),((190,150,255),(255,235,150))]
        for k in range(4):
            u=pop(lt,0.5+k*0.2,0.3)
            if u<=0: continue
            packet(fr,170+k*245,1240-abs(math.sin(lt*4+k))*20,0.52*sc01(u),t+k,cols[k][0],cols[k][1],"smile",rot=math.sin(t*3+k)*5,label="")
        d=ImageDraw.Draw(fr)
        if lt>1.1:   # stamp slams onto the word
            u=min(1,(lt-1.1)/0.18); sz=sc01(1.7-0.7*u); sh=math.sin(lt*40)*6*(1-u) if u<1 else 0
            st=Image.new("RGBA",(760,260),(0,0,0,0)); g=ImageDraw.Draw(st)
            g.rounded_rectangle((10,10,750,250),radius=40,outline=RED,width=18); f=font(170); tw=g.textlength("มาม่า",font=f); g.text((380-tw/2,10),"มาม่า",font=f,fill=RED)
            st=st.rotate(-9,resample=Image.BICUBIC,expand=True); st=st.resize((int(st.width*sz),int(st.height*sz)))
            fr.paste(st,(int(540-st.width/2+sh),int(640-st.height/2+0)),st)
        if lt>1.7: popfit(d,830,"= คำเรียกแทน!",120,1.7,lt,fill=YEL,stroke=14,sc=DK)
        aon(d,880,1590,1.1,t,"laugh" if lt>1.7 else "smile")
        z=1+0.05*lt/dur
    else:
        rays(fr,540,800,t,(255,150,185),PINK,20); d=ImageDraw.Draw(fr)
        aon(d,270,1560,1.45,t,"laugh"); packet(fr,800,1260,0.95,t,(120,220,205),PINKL,"laugh",rot=math.sin(t*6)*7,label="บะหมี่ซอง"); d=ImageDraw.Draw(fr)
        if lt<1.1: popfit(d,330,"ชอบคลิปแบบนี้?",120,0.0,lt,fill=WHITE,stroke=12,sc=DK)
        else:
            p=pop(lt,1.1); sc=max(0.05,min(p,1.1)); bw,bh=int(760*sc),int(190*sc)
            d.rounded_rectangle((540-bw//2,520-bh//2,540+bw//2,520+bh//2),radius=bh//2,fill=WHITE,outline=K,width=6)
            f=font(int(92*sc)); w=d.textlength("กดติดตาม",font=f); d.text((540-w/2,520-int(66*sc)),"กดติดตาม",font=f,fill=RED)
            fit(d,660,"บ่าวอ้น อินดี้",100,fill=YEL,stroke=10,sc=DK)
    fr=zoom(fr,z,fx,fy); d=ImageDraw.Draw(fr); tag(d); subtitle(d,t)
    return fr
def do_scene(i):
    a,b=scenes[i]; n=round((b-a)*FPS); tmp=f"{B}/m{i}.tmp.mp4"; fin=f"{B}/m{i}.mp4"
    p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
        "-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p",tmp],stdin=subprocess.PIPE)
    for k in range(n):
        lt=k/FPS; p.stdin.write(render(i,a+lt,lt).convert("RGB").tobytes())
    p.stdin.close(); assert p.wait()==0; os.rename(tmp,fin); return fin
if __name__=="__main__":
    os.makedirs(B,exist_ok=True)
    mode=sys.argv[3] if len(sys.argv)>3 else "video"
    if mode=="stills":
        pts=[(0,0.5),(0,3.2),(1,2.0),(2,1.8),(3,2.2),(3,3.2),(4,1.0),(5,2.2),(6,1.8),(7,2.0),(8,1.0),(8,4.0),(9,2.4),(10,3.5),(11,1.8),(12,1.6),(13,1.8),(14,2.0)]
        for n,(i,lt) in enumerate(pts):
            a,b=scenes[i]; render(i,a+lt,lt).save(f"{B}/ms{n:02d}.jpg",quality=80)
        sys.exit()
    with Pool(min(os.cpu_count(),len(scenes))) as pl: parts=pl.map(do_scene,range(len(scenes)))
    with open(f"{B}/mlist.txt","w") as f:
        for x in parts: f.write(f"file '{x}'\n")
    subprocess.run(["ffmpeg","-y","-loglevel","error","-f","concat","-safe","0","-i",f"{B}/mlist.txt","-i",AUDIO,
        "-map","0:v","-map","1:a","-c:v","copy","-c:a","aac","-b:a","160k","-shortest","-movflags","+faststart",OUT],check=True)
