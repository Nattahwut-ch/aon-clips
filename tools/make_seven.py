# Cartoon-story clip: ทำไมร้านสะดวกซื้อเปิด 24 ชม. แต่ชื่อ "7-11" (น้องอ้น + ลุงเจ้าของร้านสมัยก่อน + น้องนาฬิกา)
# palette: midnight navy / neon lime / sun yellow, night street + sepia 1946 + 24h bar graphics
# usage: make_seven.py OUT.mp4 voice_cut.mp3 [stills|video]
import sys, os, math, subprocess, random
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_mama import *   # helpers: rays, sticker, qmarks, hearts, tag, paste_c, lw, sc01, dots + patongko (aon, uncle, bubble, popfit, zoom...)
NAVY2=(16,24,66); NAVY3=(34,48,120); LIME=(170,255,90); LIMED=(90,170,40); SUN=(255,214,10); ORG=(255,150,40); CRM=(255,244,214)
DK2=(12,16,48)

# ---------------- timeline (voice has the wrong "สี่ทุ่ม" phrase cut out: orig t>=36.66 -> t-4.10) ----------------
def nt(t): return t if t<=32.6 else t-4.10
scenes=[(0,6.0),(6.0,10.3),(10.3,14.5),(14.5,18.0),(18.0,20.5),(20.5,24.5),(24.5,27.0),(27.0,30.2),(30.2,32.56),(32.56,35.2),(35.2,39.0),(39.0,41.2),(41.2,44.9),(44.9,48.01)]
SUBS_O=[(0.0,0.9,"น้องอ้นครับ!"),(1.04,2.62,"รู้ไหม ทำไมร้านสะดวกซื้อ"),(2.64,4.25,"ที่เปิดตลอด 24 ชั่วโมง"),(4.32,4.94,"ถึงชื่อ"),(4.96,6.0,'"เซเว่น อีเลฟเว่น"?'),
(6.96,8.0,"เรื่องมีอยู่ว่า"),(8.16,8.8,"คืนหนึ่ง"),(8.88,10.3,"น้องอ้นหิวตอนตีสอง"),(10.4,12.4,"เดินเข้าร้านเซเว่นแบบงัวเงีย"),(12.48,13.95,"แล้วก็สงสัยขึ้นมา..."),(14.04,14.55,"เอ๊ะ!"),
(14.64,16.0,"เซเว่น แปลว่าเจ็ด"),(16.24,17.8,"อีเลฟเว่น แปลว่าสิบเอ็ด"),(17.92,18.65,"หรือว่าร้านนี้"),(18.72,20.45,"เปิดแค่เจ็ดโมงถึงสิบเอ็ดโมง?!"),
(20.63,22.45,"แต่ร้านก็เปิดอยู่ตอนตีสองนี่นา!"),(22.72,24.4,"งั้นชื่อนี้มาจากไหนกันแน่?"),(24.56,25.95,"เรื่องจริงคือ ร้านแรกๆ"),(26.0,26.9,"ในอเมริกา"),(26.96,29.7,"ตั้งชื่อนี้ในปี ค.ศ. 1946"),
(30.32,31.1,"เพราะตอนนั้น"),(31.12,32.57,"ร้านเปิดตั้งแต่เจ็ดโมงเช้า"),
(36.72,39.1,"ซึ่งสมัยนั้น ถือว่าเปิดนานมากเลยนะ"),(39.76,41.3,"ต่อมาร้านก็ขยายเวลา"),(41.36,43.1,"จนเปิดตลอด 24 ชั่วโมง"),(43.2,44.28,"แต่ชื่อเดิมก็ยังอยู่"),(44.32,45.3,"ไม่เปลี่ยนเลย!"),
(45.36,46.2,"สรุปคือ"),(46.24,48.9,"ชื่อมาจากเวลาเปิดร้านสมัยก่อนนั่นเอง"),(49.04,49.95,"ชอบคลิปแบบนี้"),(50.08,52.2,"กดติดตาม บ่าวอ้น อินดี้ ไว้เลยครับ!")]
SUBS=[(nt(a),nt(b),s) for a,b,s in SUBS_O]
def subtitle(d,t):
    for a,b,s in SUBS:
        if a<=t<b:
            size=66; f=font(size)
            while d.textlength(s,font=f)>960: size-=2; f=font(size)
            w=d.textlength(s,font=f)
            d.rounded_rectangle(((W-w)/2-30,1630,(W+w)/2+30,1630+size+50),radius=24,fill=(0,0,0))
            d.text(((W-w)/2,1645),s,font=f,fill=WHITE,stroke_width=4,stroke_fill=(0,0,0)); return

# ---------------- helpers ----------------
_rnd=random.Random(11)
STARS=[(_rnd.randint(0,W),_rnd.randint(0,900),_rnd.random()*6) for _ in range(70)]
def bld_list(seed,n,wmin,wmax,hmin,hmax):
    r=random.Random(seed); out=[]; x=0
    for _ in range(n):
        w=r.randint(wmin,wmax); h=r.randint(hmin,hmax); out.append((x,w,h,[(r.random()<0.4) for _ in range(40)])); x+=w+r.randint(0,14)
    return out,x
BL1=bld_list(3,16,90,170,200,520); BL2=bld_list(5,12,120,220,120,330)
def skyline(d,bl,off,base,col,win):
    lst,pw=bl
    for rep in (-1,0,1,2):
        for x,w,h,wins in lst:
            xx=x+rep*pw-off%pw
            if xx>W or xx+w<0: continue
            d.rectangle((xx,base-h,xx+w,base),fill=col)
            k=0
            for wy in range(base-h+30,base-40,60):
                for wx in range(int(xx)+18,int(xx+w)-30,46):
                    if wins[k%40]: d.rectangle((wx,wy,wx+20,wy+30),fill=win)
                    k+=1
def night_sky(fr,t,ground=1450):
    fr.paste(grad((12,18,58),(92,48,128)),(0,0)); d=ImageDraw.Draw(fr)
    for x,y,ph in STARS:
        r=2+((math.sin(t*3+ph)+1)*1.6); d.ellipse((x-r,y-r,x+r,y+r),fill=(255,250,215))
    d.ellipse((760,230,920,390),fill=(255,244,200)); d.ellipse((820,215,960,365),fill=(24,30,80))
    skyline(d,BL1,t*14,ground,(36,40,100),(255,225,120)); skyline(d,BL2,t*34,ground,(24,28,76),(255,200,90))
    d.rectangle((0,ground,W,H),fill=(58,52,104)); d.line((0,ground,W,ground),fill=K,width=6)
    for k in range(-1,12):
        x=k*120-(t*90)%120; d.rectangle((x,ground+150,x+70,ground+166),fill=(130,125,190))
    return d
def shop_inside(fr,t,ground=1450):
    fr.paste(grad((38,82,120),(24,52,92)),(0,0)); d=ImageDraw.Draw(fr)
    for k in range(3):
        x=60+k*340; d.rounded_rectangle((x,70,x+280,100),radius=14,fill=(255,250,225));
    rr=random.Random(4)
    for row,sy in enumerate((520,780,1040)):
        d.rectangle((0,sy,W-260,sy+14),fill=(200,200,215),outline=K,width=3)
        x=24
        while x<W-300:
            w=rr.choice((60,80,100)); h=rr.choice((90,120,150)); c=rr.choice([LIME,SUN,ORG,(120,200,255),(255,130,170),WHITE])
            d.rectangle((x,sy-h,x+w,sy),fill=c,outline=K,width=3); d.rectangle((x+8,sy-h//2-14,x+w-8,sy-h//2+14),fill=(255,255,255)); x+=w+8
    d.rounded_rectangle((W-250,380,W-20,1360),radius=20,fill=(170,225,250),outline=K,width=6)
    for k in range(4):
        d.rectangle((W-232,440+k*220,W-38,640+k*220-20),outline=(90,150,190),width=4)
    d.rectangle((0,ground,W,H),fill=(205,212,238)); d.line((0,ground,W,ground),fill=K,width=6)
    for r in range(0,6):
        for c in range(0,14):
            if (r+c)%2==0: d.rectangle((c*80,ground+r*70,c*80+80,ground+r*70+70),fill=(172,182,222))
    return d
def sepia(fr,t,ground=1450):
    fr.paste(grad((250,232,190),(232,196,142)),(0,0)); d=ImageDraw.Draw(fr)
    for k in range(14):
        a0=math.radians(k*360/14+t*2); a1=math.radians((k+0.5)*360/14+t*2)
        d.polygon([(540,720),(540+math.cos(a0)*2200,720+math.sin(a0)*2200),(540+math.cos(a1)*2200,720+math.sin(a1)*2200)],fill=(255,244,208))
    dots(d,0,0,W,ground,64,4,(214,176,126),off=int(t*6)%64)
    d.rectangle((0,ground,W,H),fill=(150,104,68)); d.line((0,ground,W,ground),fill=K,width=6)
    for k in range(0,W,170): d.line((k,ground,k-70,H),fill=(118,80,50),width=4)
    return d
def vignette(fr,a=110):
    v=Image.new("RGBA",(W//8,H//8),(0,0,0,0)); g=ImageDraw.Draw(v)
    for r in range(0,40):
        al=int(a*(r/40)**2); g.rectangle((r,r,W//8-r,H//8-r),outline=(60,30,10,0))
    return v
def clock(d,cx,cy,r,hh,mm=0,rim=K,face=WHITE,hand=K,nums=True):
    d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=face,outline=rim,width=lw(r*0.07,4))
    for k in range(12):
        a=math.radians(k*30-90); l=0.12 if k%3==0 else 0.07
        d.line((cx+math.cos(a)*r*(0.9-l),cy+math.sin(a)*r*(0.9-l),cx+math.cos(a)*r*0.88,cy+math.sin(a)*r*0.88),fill=hand,width=lw(r*0.04,3))
    if nums:
        f=font(int(r*0.34))
        for n,(ox,oy) in ((12,(0,-0.62)),(3,(0.62,0)),(6,(0,0.62)),(9,(-0.62,0))):
            s=str(n); w=d.textlength(s,font=f); d.text((cx+ox*r-w/2,cy+oy*r-r*0.24),s,font=f,fill=hand)
    ha=math.radians((hh%12+mm/60)*30-90); ma=math.radians(mm*6-90)
    d.line((cx,cy,cx+math.cos(ha)*r*0.5,cy+math.sin(ha)*r*0.5),fill=hand,width=lw(r*0.09,5))
    d.line((cx,cy,cx+math.cos(ma)*r*0.75,cy+math.sin(ma)*r*0.75),fill=hand,width=lw(r*0.05,4))
    d.ellipse((cx-r*0.07,cy-r*0.07,cx+r*0.07,cy+r*0.07),fill=RED,outline=K,width=2)
def clock_char(fr,cx,cy,s,t,mood="smile",rot=0):
    S=int(620*s); im=Image.new("RGBA",(S,S),(0,0,0,0)); g=ImageDraw.Draw(im); c=S/2; r=190*s
    for sx in (-1,1):   # bells
        g.ellipse((c+sx*120*s-62*s,c-r-70*s,c+sx*120*s+62*s,c-r+40*s),fill=SUN,outline=K,width=lw(5*s))
    g.line((c-120*s,c-r+30*s,c-160*s,c-r+10*s),fill=K,width=lw(5*s))
    for sx in (-1,1):   # feet + arms
        g.rounded_rectangle((c+sx*95*s-20*s,c+r-20*s,c+sx*95*s+20*s,c+r+60*s),radius=int(14*s),fill=K)
        g.ellipse((c+sx*95*s-40*s,c+r+36*s,c+sx*95*s+44*s,c+r+78*s),fill=(70,50,40),outline=K,width=lw(4*s))
        sw=math.sin(t*6+sx)*14*s
        g.line((c+sx*r*0.95,c+10*s,c+sx*(r+70*s),c+50*s+sw),fill=K,width=lw(9*s)); g.ellipse((c+sx*(r+70*s)-16*s,c+34*s+sw,c+sx*(r+70*s)+16*s,c+66*s+sw),fill=WHITE,outline=K,width=lw(4*s))
    g.ellipse((c-r,c-r,c+r,c+r),fill=CRM,outline=K,width=lw(10*s)); g.ellipse((c-r*0.86,c-r*0.86,c+r*0.86,c+r*0.86),outline=LIMED,width=lw(8*s))
    for k in range(12):
        a=math.radians(k*30-90); g.line((c+math.cos(a)*r*0.72,c+math.sin(a)*r*0.72,c+math.cos(a)*r*0.8,c+math.sin(a)*r*0.8),fill=K,width=lw(5*s))
    eyes(g,c,c-40*s,s*1.3,t,gap=48,off=0.3,r=17,shock=(mood=="shock")); brows(g,c,c-95*s,s*1.2,mood if mood in("shock","laugh") else "smile")
    mouth(g,c,c+30*s,s*1.4,mood,t)
    for sx in (-1,1): g.ellipse((c+sx*105*s-18*s,c-14*s,c+sx*105*s+18*s,c+14*s),fill=(255,150,150))
    im=im.rotate(rot,resample=Image.BICUBIC); paste_c(fr,im,cx,cy)
def digi(fr,cx,cy,txt,size,lt,start=0.0,col=LIME,rot=0,bg=DK2):
    p=pop(lt,start,0.35)
    if p<=0: return
    f=font(size); tmp=ImageDraw.Draw(Image.new("RGB",(8,8))); w=int(tmp.textlength(txt,font=f))+90; h=int(size*1.6)
    im=Image.new("RGBA",(w+40,h+40),(0,0,0,0)); g=ImageDraw.Draw(im)
    g.rounded_rectangle((20,20,w+20,h+20),radius=34,fill=bg,outline=K,width=8); g.rounded_rectangle((34,34,w+6,h+6),radius=26,outline=col,width=4)
    g.text((20+45,20+(h-size)//2-size*0.1),txt,font=f,fill=col,stroke_width=0)
    im=im.rotate(rot,resample=Image.BICUBIC,expand=True); q=max(0.08,min(p,1.08)); im=im.resize((int(im.width*q),int(im.height*q)))
    paste_c(fr,im,cx,cy)
def thought(fr,cx,cy,w,h,txt,size,scale,fill=WHITE,tail=(-1,1),tc=K):
    if scale<=0: return
    d=ImageDraw.Draw(fr); sc=min(scale,1.1); w=int(w*sc); h=int(h*sc)
    for k,r in enumerate((32,22,14)):
        px=cx+tail[0]*(w*0.22+(2-k)*0)+tail[0]*(k*-1)*0+tail[0]*(2-k)*34; py=cy+h//2+10+(2-k)*0+ (k*0)+ (2-k)*32
        px=cx+tail[0]*(w*0.15)+tail[0]*k*30; py=cy+h//2+18+k*32
        d.ellipse((px-r,py-r,px+r,py+r),fill=fill,outline=K,width=4)
    d.ellipse((cx-w//2,cy-h//2,cx+w//2,cy+h//2),fill=fill,outline=K,width=6)
    f=font(max(10,int(size*sc)))
    while d.textlength(txt,font=f)>w*0.82 and size>24: size-=4; f=font(max(10,int(size*sc)))
    tw=d.textlength(txt,font=f); d.text((cx-tw/2,cy-size*sc*0.62),txt,font=f,fill=tc)
def bar24(d,x0,y,w,h,s0,s1,p,col=LIME,empty=(60,70,130)):
    cw=w/24
    for k in range(24):
        on=s0<=k<s0+(s1-s0)*p
        d.rectangle((x0+k*cw+2,y,x0+(k+1)*cw-2,y+h),fill=col if on else empty,outline=K,width=3)
    f=font(38)
    for n in (0,6,12,18,24):
        s=str(n); wd=d.textlength(s,font=f); d.text((x0+n*cw-wd/2,y+h+10),s,font=f,fill=WHITE,stroke_width=4,stroke_fill=K)
def storefront(fr,t,openp=0.0,sign="7-11"):
    d=night_sky(fr,t)
    d.rectangle((50,640,1030,1450),fill=(214,226,252),outline=K,width=8)
    d.rectangle((50,520,1030,690),fill=NAVY2,outline=K,width=8)
    f=font(210); w=d.textlength(sign,font=f)
    for off in (14,9,4): d.text(((W-w)/2,500+(0 if off else 0)),sign,font=f,fill=(60,120,40) if off>5 else (110,190,60),stroke_width=off)
    d.text(((W-w)/2,500),sign,font=f,fill=LIME,stroke_width=2,stroke_fill=LIMED)
    d.rectangle((50,700,1030,740),fill=LIME);
    for xx in range(50,1030,90): d.rectangle((xx,700,xx+45,740),fill=WHITE)
    for wx in (90,690):
        d.rectangle((wx,780,wx+300,1200),fill=(255,238,170),outline=K,width=6)
        for k in range(3):
            for j in range(3): d.rectangle((wx+16+j*92,810+k*130,wx+84+j*92,900+k*130),fill=[LIME,SUN,ORG,(120,200,255),(255,130,170)][(k*3+j)%5],outline=K,width=3)
        d.line((wx+150,780,wx+150,1200),fill=K,width=4)
    d.rectangle((420,780,660,1450),fill=(255,244,185),outline=K,width=6)
    pw=int(120*(1-openp))+8
    d.rectangle((420,780,420+pw,1450),fill=(170,215,245),outline=K,width=6); d.rectangle((660-pw,780,660,1450),fill=(170,215,245),outline=K,width=6)
    return d

# ---------------- scenes ----------------
def render(i,t,lt):
    fr=Image.new("RGB",(W,H)); z=1.0; fx=.5; fy=.5; a,b=scenes[i]; dur=b-a
    if i==0:
        rays(fr,540,700,t,NAVY3,NAVY2,20); d=ImageDraw.Draw(fr)
        sticker(fr,540,470,"7-11?!",270,lt,0.0,rot=-4,fill=LIME,bg=NAVY2); d=ImageDraw.Draw(fr)
        sl=min(1,lt/0.6); x=-220+(300+220)*(1-(1-sl)**3)
        aon(d,x,1560,1.45,t,"think" if 2.0<lt<4.0 else ("shock" if lt>=4.0 else "smile"),arm=(-55 if lt<2.0 else None),look=1); d=ImageDraw.Draw(fr)
        clock_char(fr,800,1215-abs(math.sin(lt*3.2))*40,1.0*sc01(pop(lt,0.4,0.35)),t,"shock" if lt>4.0 else "smile",rot=math.sin(t*4)*6); d=ImageDraw.Draw(fr)
        popfit(d,700,"เปิดตลอด 24 ชม.",100,2.6,lt,fill=WHITE,stroke=12,sc=NAVY2,maxw=1000)
        if lt>4.3: popfit(d,810,"แต่ชื่อ 7-11?!",110,4.3,lt,fill=SUN,stroke=14,sc=NAVY2,maxw=1000)
        z=1+0.05*lt/dur
    elif i==1:
        d=night_sky(fr,t)
        sl=min(1,lt/2.2); x=1250-(1250-420)*(1-(1-sl)**2)
        aon(d,x,1560,1.4,t,"think",look=-1); d=ImageDraw.Draw(fr)
        popfit(d,200,"คืนหนึ่ง...",150,0.9,lt,fill=WHITE,stroke=14,sc=NAVY2)
        digi(fr,300,520,"02:00",140,lt,2.0,rot=-5)
        if lt>2.7:
            p=pop(lt,2.7,0.3); thought(fr,720,880,560,230,"หิวจัง~",100,p,tail=(-1,1)); d=ImageDraw.Draw(fr)
        if lt>3.0:
            for k in range(3):
                zz=font(60+k*20); ph=(t*0.8+k*0.3)%1; d.text((300+k*60,1200-ph*140),"Z",font=zz,fill=(200,210,255),stroke_width=4,stroke_fill=K)
        z=1+0.06*lt/dur; fx=0.55
    elif i==2:
        op=min(1,max(0,(lt-0.5)/0.8)); storefront(fr,t,op); d=ImageDraw.Draw(fr)
        sl=min(1,lt/2.8); x=-200+(540+200)*sl
        gy=1560+ (0 if lt<3.0 else 0)
        aon(d,x,gy,1.3*(1-0.1*max(0,sl-0.5)),t,"think" if lt<3.5 else "shock",look=1); d=ImageDraw.Draw(fr)
        popfit(d,200,"เข้าร้านแบบงัวเงีย",100,0.2,lt,fill=WHITE,stroke=12,sc=NAVY2,maxw=1000)
        if 2.2<lt<3.6: thought(fr,780,1020,360,200,"?",120,pop(lt,2.2,0.3),tail=(-1,1)); d=ImageDraw.Draw(fr)
        if lt>3.55: popfit(d,300,"เอ๊ะ!",190,3.55,lt,fill=SUN,stroke=14,sc=NAVY2)
        z=1+0.04*lt/dur
    elif i==3:
        rays(fr,540,860,t,(44,60,140),NAVY2,16); d=ImageDraw.Draw(fr)
        for (cx0,num,word,st,rot,col) in ((300,"7","= เจ็ด",0.14,-6,LIME),(790,"11","= สิบเอ็ด",1.74,6,SUN)):
            p=pop(lt,st,0.35)
            if p<=0: continue
            q=sc01(p); w0,h0=int(440*q),int(520*q)
            tile=Image.new("RGBA",(480,560),(0,0,0,0)); g=ImageDraw.Draw(tile)
            g.rounded_rectangle((20,20,460,540),radius=70,fill=col,outline=K,width=10)
            f=font(330 if len(num)==1 else 250); tw=g.textlength(num,font=f); g.text((240-tw/2,40),num,font=f,fill=NAVY2,stroke_width=6,stroke_fill=WHITE)
            f=font(80); tw=g.textlength(word,font=f); g.text((240-tw/2,400),word,font=f,fill=NAVY2)
            tile=tile.rotate(rot+math.sin(t*3+cx0)*2,resample=Image.BICUBIC,expand=True); tile=tile.resize((int(tile.width*q),int(tile.height*q)))
            paste_c(fr,tile,cx0,760)
        aon(d,540,1560,1.35,t,"think",look=0); d=ImageDraw.Draw(fr)
        popfit(d,200,"ชื่อร้านคือตัวเลข!",100,0.1,lt,fill=WHITE,stroke=12,sc=NAVY2,maxw=1000)
        z=1+0.04*lt/dur
    elif i==4:
        shop_inside(fr,t); d=ImageDraw.Draw(fr)
        hh=7+4*min(1,max(0,(lt-0.5)/1.5))
        clock(d,540,640,250,hh,0,rim=K,face=CRM)
        popfit(d,200,"เปิดแค่ 7 โมง ถึง 11 โมง?!",84,0.2,lt,fill=SUN,stroke=12,sc=NAVY2,maxw=1000)
        aon(d,300,1560,1.4,t,"shock" if lt>1.5 else "think",look=1); d=ImageDraw.Draw(fr)
        qmarks(d,830,1000,t,lt,1.6,size=130)
        z=1+0.05*lt/dur
    elif i==5:
        shop_inside(fr,t); d=ImageDraw.Draw(fr)
        clock(d,540,640,250,2,0,rim=K,face=CRM)
        digi(fr,540,1000,"02:00 น.",120,lt,0.2,rot=0)
        aon(d,250,1560,1.4,t,"shock" if lt<2.0 else "think",arm=-60 if lt>0.2 else None,look=1); d=ImageDraw.Draw(fr)
        popfit(d,200,"แต่นี่ตี 2!",150,0.15,lt,fill=SUN,stroke=14,sc=NAVY2)
        if lt>2.2:
            popfit(d,1180,"ชื่อนี้มาจากไหน?",90,2.2,lt,fill=WHITE,stroke=12,sc=NAVY2,maxw=700,cx=700)
            qmarks(d,830,1380,t,lt,2.4,size=110)
        z=1+0.05*lt/dur; fy=0.4
    elif i==6:
        d=sepia(fr,t)
        # vintage shop in the back
        d.rectangle((120,760,960,1450),fill=(214,158,104),outline=K,width=8)
        for xx in range(120,960,105):
            c=RED if (xx//105)%2 else WHITE; d.polygon([(xx,620),(xx+105,620),(xx+105,760),(xx,760)],fill=c,outline=K)
            d.pieslice((xx,720,xx+105,800),0,180,fill=c,outline=K)
        d.rectangle((200,900,520,1250),fill=(255,236,170),outline=K,width=6); d.rectangle((600,900,880,1450),fill=(120,80,50),outline=K,width=6)
        sl=min(1,lt/0.8)
        uncle(d,830,1570,1.5,t,"smile"); aon(d,300,1580,1.35,t,"smile",look=1); d=ImageDraw.Draw(fr)
        popfit(d,200,"เรื่องจริงคือ...",140,0.1,lt,fill=NAVY2,stroke=0,sc=CRM)
        popfit(d,330,"ร้านแรกๆ",130,0.5,lt,fill=RED,stroke=0,sc=CRM)
        if lt>1.4: sticker(fr,540,640,"อเมริกา",120,lt,1.4,rot=-5,fill=WHITE,bg=NAVY3); d=ImageDraw.Draw(fr)
        z=1+0.05*lt/dur
    elif i==7:
        d=sepia(fr,t)
        yr=1940+min(6,int(max(0,lt-0.9)/0.18))
        p=sc01(pop(lt,0.5,0.4)); cal=Image.new("RGBA",(760,820),(0,0,0,0)); g=ImageDraw.Draw(cal)
        g.rounded_rectangle((20,50,740,790),radius=44,fill=CRM,outline=K,width=10); g.rounded_rectangle((20,50,740,270),radius=44,fill=NAVY2,outline=K,width=10); g.rectangle((20,170,740,270),fill=NAVY2); g.line((20,270,740,270),fill=K,width=8)
        for rx in (170,590): g.ellipse((rx-26,0,rx+26,86),fill=(200,200,210),outline=K,width=6)
        f=font(120); tw=g.textlength("ค.ศ.",font=f); g.text((380-tw/2,100),"ค.ศ.",font=f,fill=LIME)
        f=font(250); s2=str(yr); tw=g.textlength(s2,font=f); g.text((380-tw/2,380),s2,font=f,fill=NAVY2 if yr<1946 else RED)
        cal=cal.rotate(math.sin(t*2.5)*3,resample=Image.BICUBIC,expand=True); cal=cal.resize((int(cal.width*p),int(cal.height*p))); paste_c(fr,cal,540,820)
        d=ImageDraw.Draw(fr)
        uncle(d,830,1570,1.4,t,"laugh" if lt>2.4 else "smile"); aon(d,230,1580,1.3,t,"smile",look=1); d=ImageDraw.Draw(fr)
        popfit(d,200,"ตั้งชื่อนี้ในปี",110,0.0,lt,fill=NAVY2,stroke=0,sc=CRM)
        z=1+0.04*lt/dur
    elif i==8:
        d=sepia(fr,t)
        # sunrise behind old shop
        sunp=min(1,lt/1.2); sy=1000-sunp*300
        d.ellipse((540-220,sy-220,540+220,sy+220),fill=SUN,outline=K,width=8)
        d.rectangle((0,1000,W,1450),fill=(150,104,68))
        d.rectangle((140,980,940,1450),fill=(214,158,104),outline=K,width=8)
        for xx in range(140,940,100):
            c=RED if (xx//100)%2 else WHITE; d.polygon([(xx,840),(xx+100,840),(xx+100,980),(xx,980)],fill=c,outline=K)
        d.rectangle((420,1100,660,1450),fill=(120,80,50),outline=K,width=6)
        for k in range(8):
            ang=math.radians(k*45+t*20); d.line((540+math.cos(ang)*260,sy+math.sin(ang)*260,540+math.cos(ang)*340,sy+math.sin(ang)*340),fill=SUN,width=12)
        digi(fr,540,400,"เปิด 07:00",150,lt,0.1,col=SUN,rot=-3)
        if lt>1.9: digi(fr,540,610,"ถึง 23:00 น.",120,lt,1.9,col=LIME,rot=2)
        d=ImageDraw.Draw(fr)
        uncle(d,830,1580,1.3,t,"smile"); aon(d,230,1580,1.3,t,"smile",look=1); d=ImageDraw.Draw(fr)
        z=1+0.05*lt/dur
    elif i==9:
        rays(fr,540,820,t,(255,236,150),(255,206,70),16); d=ImageDraw.Draw(fr)
        bar24(d,60,640,960,150,7,23,min(1,lt/1.2))
        popfit(d,260,"สมัยนั้น นานมาก!",120,0.0,lt,fill=NAVY2,stroke=12,sc=CRM,maxw=1000)
        if lt>1.2: sticker(fr,540,930,"16 ชั่วโมง",120,lt,1.2,rot=-4,fill=LIME,bg=NAVY2); d=ImageDraw.Draw(fr)
        uncle(d,850,1580,1.15,t,"laugh"); aon(d,200,1580,1.15,t,"proud" if lt>1.5 else "smile"); d=ImageDraw.Draw(fr)
        z=1+0.04*lt/dur
    elif i==10:
        rays(fr,540,860,t,NAVY3,NAVY2,18); d=ImageDraw.Draw(fr)
        pr=min(1,max(0,(lt-0.4)/1.3)); bar24(d,60,520,960,150,0,24,pr)
        popfit(d,260,"ต่อมา ขยายเวลา",120,0.1,lt,fill=WHITE,stroke=12,sc=NAVY2)
        hh=(lt*14)%12
        clock(d,540,1020,230,hh,(lt*180)%60,rim=K,face=CRM)
        if lt>2.2: sticker(fr,540,1330,"24 ชั่วโมง!",170,lt,2.2,rot=-4,fill=LIME,bg=NAVY2); d=ImageDraw.Draw(fr)
        z=1+0.04*lt/dur
    elif i==11:
        d=storefront(fr,t,1.0,"7-11")
        digi(fr,830,1060,"24 ชม.",100,lt,0.3,col=SUN,rot=-6)
        uncle(d,860,1580,1.15,t,"laugh") ; aon(d,200,1580,1.3,t,"laugh" if lt>1.2 else "smile",look=1); d=ImageDraw.Draw(fr)
        popfit(d,200,"ชื่อเดิมยังอยู่!",130,0.15,lt,fill=SUN,stroke=14,sc=NAVY2)
        if lt>1.2: popfit(d,350,"ไม่เปลี่ยนเลย!",110,1.2,lt,fill=WHITE,stroke=12,sc=NAVY2)
        z=1+0.04*lt/dur
    elif i==12:
        rays(fr,540,800,t,(44,60,140),NAVY2,18); d=ImageDraw.Draw(fr)
        popfit(d,200,"สรุป!",170,0.05,lt,fill=SUN,stroke=14,sc=NAVY2)
        clock(d,290,720,210,7,0,rim=K,face=CRM)
        if lt>0.7:
            u=min(1,(lt-0.7)/0.3); d.line((520,720,520+170*u,720),fill=WHITE,width=24); d.polygon([(690*u+(520*(1-u)),680),(690*u+(520*(1-u))+50,720),(690*u+(520*(1-u)),760)],fill=WHITE) if u>0.9 else None
        if lt>1.0: sticker(fr,830,720,"7-11",150,lt,1.0,rot=5,fill=LIME,bg=NAVY2); d=ImageDraw.Draw(fr)
        if lt>1.3: popfit(d,960,"ชื่อ = เวลาเปิดร้านสมัยก่อน",76,1.3,lt,fill=WHITE,stroke=12,sc=NAVY2,maxw=1020)
        aon(d,540,1560,1.2,t,"proud",arm=-60); d=ImageDraw.Draw(fr)
        z=1+0.04*lt/dur
    else:
        rays(fr,540,800,t,(54,70,150),NAVY2,20); d=ImageDraw.Draw(fr)
        aon(d,280,1560,1.45,t,"laugh"); clock_char(fr,800,1180,1.05,t,"laugh",rot=math.sin(t*6)*7); d=ImageDraw.Draw(fr)
        if lt<1.05: popfit(d,330,"ชอบคลิปแบบนี้?",120,0.0,lt,fill=WHITE,stroke=12,sc=NAVY2)
        else:
            p=pop(lt,1.05); s=max(0.05,min(p,1.1)); bw,bh=int(760*s),int(190*s)
            d.rounded_rectangle((540-bw//2,520-bh//2,540+bw//2,520+bh//2),radius=bh//2,fill=LIME,outline=K,width=6)
            f=font(int(92*s)); w=d.textlength("กดติดตาม",font=f); d.text((540-w/2,520-int(66*s)),"กดติดตาม",font=f,fill=NAVY2)
            fit(d,660,"บ่าวอ้น อินดี้",100,fill=SUN,stroke=10,sc=NAVY2)
    fr=zoom(fr,z,fx,fy); d=ImageDraw.Draw(fr); tag(d); subtitle(d,t)
    return fr
def do_scene(i):
    a,b=scenes[i]; n=round((b-a)*FPS); tmp=f"{B}/v{i}.tmp.mp4"; fin=f"{B}/v{i}.mp4"
    p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
        "-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p",tmp],stdin=subprocess.PIPE)
    for k in range(n):
        lt=k/FPS; p.stdin.write(render(i,a+lt,lt).convert("RGB").tobytes())
    p.stdin.close(); assert p.wait()==0; os.rename(tmp,fin); return fin
if __name__=="__main__":
    os.makedirs(B,exist_ok=True)
    mode=sys.argv[3] if len(sys.argv)>3 else "video"
    if mode=="stills":
        pts=[(0,0.6),(0,5.0),(1,3.4),(2,3.8),(3,2.4),(4,2.0),(5,0.9),(5,3.0),(6,2.0),(7,2.2),(8,2.2),(9,1.8),(10,2.6),(11,1.8),(12,2.0),(13,2.0)]
        for n,(i,lt) in enumerate(pts):
            a,b=scenes[i]; render(i,a+lt,lt).save(f"{B}/vs{n:02d}.jpg",quality=80)
        sys.exit()
    with Pool(2) as pl: parts=pl.map(do_scene,range(len(scenes)))
    with open(f"{B}/vlist.txt","w") as f:
        for x in parts: f.write(f"file '{x}'\n")
    subprocess.run(["ffmpeg","-y","-loglevel","error","-f","concat","-safe","0","-i",f"{B}/vlist.txt","-i",AUDIO,
        "-map","0:v","-map","1:a","-c:v","copy","-c:a","aac","-b:a","160k","-shortest","-movflags","+faststart",OUT],check=True)
