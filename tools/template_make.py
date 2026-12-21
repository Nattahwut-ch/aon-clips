import math, subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H,FPS=1080,1920,30
F="/usr/share/fonts/opentype/tlwg/Loma-Bold.otf"
def font(s): return ImageFont.truetype(F,s,layout_engine=ImageFont.Layout.RAQM)
OUT=sys.argv[1]; AUDIO=sys.argv[2]
scenes=[ (0,5.4),(5.4,13.2),(13.2,16.1),(16.1,20.9),(20.9,26.7),(26.7,31.6),(31.6,35.0)]
YEL=(255,204,0); NAVY=(18,24,48); RED=(230,40,50); WHITE=(255,255,255); GRN=(30,160,90)

def grad(c1,c2):
    im=Image.new("RGB",(W,H)); d=ImageDraw.Draw(im)
    for y in range(H):
        t=y/H; d.line([(0,y),(W,y)],fill=tuple(int(c1[i]*(1-t)+c2[i]*t) for i in range(3)))
    return im

def text_c(d,y,s,size,fill=WHITE,stroke=8,sc=(0,0,0)):
    f=font(size); w=d.textlength(s,font=f)
    d.text(((W-w)/2,y),s,font=f,fill=fill,stroke_width=stroke,stroke_fill=sc)

# tuk-tuk sprite (no wheels), drawn at 2x then downscaled
def tuk(color=(30,90,200),fancy=False):
    S=2; w,h=700*S,520*S
    im=Image.new("RGBA",(w,h)); d=ImageDraw.Draw(im)
    s=lambda *v:[x*S for x in v]
    # roof
    d.rounded_rectangle(s(110,20,640,90),radius=30*S,fill=(20,20,20))
    if fancy:
        for i in range(8): d.ellipse(s(130+i*62,35,160+i*62,65),fill=YEL)
    # pillars
    for x in (130,330,600): d.rectangle(s(x,80,x+18,300),fill=(40,40,40))
    # body
    d.rounded_rectangle(s(60,260,660,420),radius=50*S,fill=color)
    d.polygon(s(60,300,120,180,200,180,200,300),fill=color)  # front nose
    d.rectangle(s(200,280,640,300),fill=WHITE)
    # seat
    d.rounded_rectangle(s(360,180,600,280),radius=20*S,fill=(150,30,30))
    # headlight
    d.ellipse(s(40,300,100,360),fill=(255,250,200),outline=(0,0,0),width=4*S)
    if fancy:
        d.rectangle(s(200,380,640,400),fill=(255,80,200))
        d.text((420*S,310*S),"TAXI",font=font(56*S),fill=YEL,stroke_width=3*S,stroke_fill=(0,0,0))
    return im.resize((700,520),Image.LANCZOS)

def wheel():
    S=2; r=70*S; im=Image.new("RGBA",(2*r,2*r)); d=ImageDraw.Draw(im)
    d.ellipse((0,0,2*r,2*r),fill=(15,15,15)); d.ellipse((r*0.45,r*0.45,r*1.55,r*1.55),fill=(190,190,190))
    for a in range(0,360,60):
        x=r+math.cos(math.radians(a))*r*0.5; y=r+math.sin(math.radians(a))*r*0.5
        d.line((r,r,x,y),fill=(60,60,60),width=8*S)
    return im.resize((140,140),Image.LANCZOS)
WHEEL=wheel()

def draw_tuk(frame,spr,x,y,t,spin=True):
    bob=int(6*math.sin(t*18))
    frame.alpha_composite(spr,(int(x),int(y+bob)))
    ang=-t*400 if spin else 0
    wh=WHEEL.rotate(ang,resample=Image.BICUBIC)
    for wx in (80,520): frame.alpha_composite(wh,(int(x+wx),int(y+380)))

def road(d,t,y=1330):
    d.rectangle((0,y,W,y+260),fill=(60,60,70))
    off=int(t*900)%240
    for i in range(-1,6): d.rectangle((i*240-off+40,y+120,i*240-off+180,y+140),fill=WHITE)

def bubble(frame,cx,cy,r,txt,size,col,scale):
    if scale<=0: return
    rr=int(r*scale); d=ImageDraw.Draw(frame)
    d.ellipse((cx-rr,cy-rr,cx+rr,cy+rr),fill=col,outline=(0,0,0),width=6)
    f=font(max(8,int(size*scale))); w=d.textlength(txt,font=f)
    d.text((cx-w/2,cy-size*scale*0.75),txt,font=f,fill=WHITE,stroke_width=5,stroke_fill=(0,0,0))

def pop(t,start,dur=0.25):
    u=(t-start)/dur
    if u<=0: return 0
    if u>=1: return 1
    return 1+0.25*math.sin(u*math.pi)  # overshoot

SPR=tuk(); SPR2=tuk((0,150,120),True)
BG=[grad((255,150,40),(200,40,60)),grad((30,60,140),(10,20,50)),grad((90,90,100),(40,40,50)),
    grad((255,200,40),(240,110,30)),grad((120,40,160),(40,10,80)),grad((40,150,220),(20,60,140)),grad((220,30,40),(120,10,20))]

SUBS=[(0.0,0.9,"รู้ไหมครับ"),(0.9,3.1,"ตุ๊กตุ๊กที่วิ่งเต็มกรุงเทพฯ"),(3.1,5.4,"จริงๆ แล้วไม่ได้เกิดที่ไทย!"),
(5.5,7.4,"ช่วงปี 2500 กว่าๆ"),(7.4,10.3,"ไทยนำเข้ารถสามล้อเครื่องจากญี่ปุ่น"),(10.3,13.2,"ยี่ห้อไดฮัทสุ รุ่นมิดเจ็ท"),
(13.2,14.7,"เข้ามาแทนสามล้อถีบ"),(14.7,16.1,"ที่ต่อมาถูกห้ามวิ่งในกรุงเทพฯ"),
(16.1,18.0,"คนไทยเรียกมันว่า \"ตุ๊กตุ๊ก\""),(18.0,20.9,"ตามเสียงเครื่องยนต์ ตุ๊ก ตุ๊ก ตุ๊ก"),
(20.9,23.7,"จากนั้นช่างไทยก็ดัดแปลง"),(23.7,26.7,"ต่อหลังคา แต่งไฟ จนเป็นสไตล์ไทยแท้"),
(26.7,29.2,"วันนี้ ตุ๊กตุ๊กกลายเป็นสัญลักษณ์"),(29.2,31.6,"ที่นักท่องเที่ยวทั่วโลกต้องลองนั่ง"),
(31.6,35.1,"กดติดตาม บ่าวอ้น อินดี้ ไว้เลยครับ!")]
def subtitle(d,t):
    for a,b,s in SUBS:
        if a<=t<b:
            size=66; f=font(size)
            while d.textlength(s,font=f)>960: size-=2; f=font(size)
            w=d.textlength(s,font=f)
            d.rounded_rectangle(((W-w)/2-30,1630,(W+w)/2+30,1630+size+50),radius=24,fill=(0,0,0,170))
            d.text(((W-w)/2,1645),s,font=f,fill=WHITE,stroke_width=4,stroke_fill=(0,0,0))
            return

def header(d):
    d.rounded_rectangle((60,70,W-60,190),radius=40,fill=NAVY)
    text_c(d,92,"ประวัติตุ๊กตุ๊ก",64,fill=YEL,stroke=0)
    f=font(42); s="บ่าวอ้น อินดี้"; w=d.textlength(s,font=f)
    d.text((W-w-50,H-110),s,font=f,fill=WHITE,stroke_width=4,stroke_fill=(0,0,0))

def render(i,t,lt):
    fr=BG[i].copy().convert("RGBA"); d=ImageDraw.Draw(fr)
    if i==0:
        road(d,t); text_c(d,330,"ตุ๊กตุ๊ก",170,fill=YEL)
        if lt>1.0: text_c(d,540,"ไม่ได้เกิดที่ไทย?!",110)
        x=W-((lt*260)%(W+900)) if False else 190; draw_tuk(fr,SPR,190,880,t)
        bubble(fr,880,860,110,"?",150,RED,pop(lt,1.2))
    elif i==1:
        text_c(d,300,"ปี 2500 กว่าๆ",120,fill=YEL)
        text_c(d,460,"นำเข้าจากญี่ปุ่น",100)
        # japan flag
        d.rounded_rectangle((120,700,480,940),radius=10,fill=WHITE,outline=(0,0,0),width=6); d.ellipse((240,760,360,880),fill=(200,20,40))
        # thai flag
        tx=600; cols=[RED,WHITE,(30,40,120),(30,40,120),WHITE,RED]
        for k,c in enumerate([RED,WHITE,(30,40,120),WHITE,RED]):
            hh=[40,40,80,40,40][k]; yy=700+sum([40,40,80,40,40][:k])
            d.rectangle((tx,yy,tx+360,yy+hh),fill=c)
        d.rectangle((tx,700,tx+360,940),outline=(0,0,0),width=6)
        p=min(1,lt/1.5); ax=480+int(110*p)
        d.line((490,820,ax,820),fill=YEL,width=18); d.polygon([(ax,790),(ax+30,820),(ax,850)],fill=YEL)
        road(d,t); draw_tuk(fr,SPR,190,1010,t)
    elif i==2:
        text_c(d,300,"มาแทน",110); text_c(d,450,"สามล้อถีบ",150,fill=YEL)
        # pedal trike
        cx,cy=540,1000
        for wx in (cx-220,cx+60,cx+200): d.ellipse((wx-80,cy+80,wx+80,cy+240),outline=(20,20,20),width=16)
        d.rectangle((cx-20,cy-120,cx+280,cy+60),fill=(180,40,40)); d.line((cx-220,cy+160,cx-20,cy),fill=(20,20,20),width=14)
        d.ellipse((cx-300,cy-180,cx-200,cy-80),fill=(240,200,160)); d.line((cx-250,cy-80,cx-220,cy+60),fill=(40,40,120),width=26)
        s=pop(lt,1.2)
        if s:
            L=int(380*s); d.line((cx+30-L,cy+50-L,cx+30+L,cy+50+L),fill=RED,width=40); d.line((cx+30-L,cy+50+L,cx+30+L,cy+50-L),fill=RED,width=40)
    elif i==3:
        road(d,t); text_c(d,300,"ชื่อมาจาก",100); text_c(d,430,"เสียงเครื่องยนต์",110,fill=NAVY,sc=WHITE)
        draw_tuk(fr,SPR,190,880,t)
        for k,(bx,by) in enumerate([(200,800),(540,710),(880,800)]):
            bubble(fr,bx,by,115,"ตุ๊ก!",72,RED,pop(lt,2.6+k*0.35))
    elif i==4:
        road(d,t); text_c(d,300,"ช่างไทยดัดแปลง",110,fill=YEL)
        text_c(d,460,"ต่อหลังคา • แต่งไฟ",80)
        sp=SPR if lt<1.6 else SPR2
        if 1.4<lt<1.8:
            d.ellipse((140,760,940,1260),fill=WHITE)
        draw_tuk(fr,sp,190,880,t)
        if lt>1.8:
            for k in range(6):
                a=t*3+k; sx=540+int(420*math.cos(a)); sy=1000+int(260*math.sin(a))
                d.regular_polygon((sx,sy,22),4,rotation=45,fill=YEL)
    elif i==5:
        # skyline/temple silhouette
        for k,(x,hh) in enumerate([(80,380),(260,520),(460,300),(640,460),(860,350)]):
            d.rectangle((x,1330-hh,x+150,1330),fill=(15,40,90))
        d.polygon([(450,1330),(540,820),(630,1330)],fill=(15,40,90))
        road(d,t); text_c(d,300,"สัญลักษณ์ของไทย",110,fill=YEL)
        text_c(d,460,"นักท่องเที่ยวต้องลอง!",90)
        x=-700+((lt*330)%(W+700)); draw_tuk(fr,SPR2,x,880,t)
    elif i==6:
        text_c(d,420,"ชอบคลิปแบบนี้?",110,fill=YEL)
        s=pop(lt,0.3)
        if s:
            bw,bh=int(760*min(s,1.1)),int(200*min(s,1.1))
            d.rounded_rectangle((540-bw//2,800-bh//2,540+bw//2,800+bh//2),radius=bh//2,fill=WHITE)
            f=font(int(96*min(s,1.1))); w=d.textlength("กดติดตาม",font=f); d.text((540-w/2,800-int(70*min(s,1.1))),"กดติดตาม",font=f,fill=RED)
        text_c(d,1000,"บ่าวอ้น อินดี้",130)
        draw_tuk(fr,SPR2,190,1180,t,spin=False)
    header(d); subtitle(d,t)
    return fr.convert("RGB")

if __name__=="__main__":
    mode=sys.argv[3] if len(sys.argv)>3 else "video"
    if mode=="stills":
        for i,(a,b) in enumerate(scenes):
            lt=(b-a)*0.75; render(i,a+lt,lt).save(f"/home/claude/build/still{i}.jpg",quality=85)
        sys.exit()
    parts=[]
    for i,(a,b) in enumerate(scenes):
        n=round((b-a)*FPS); tmp=f"/home/claude/build/s{i}.tmp.mp4"; fin=f"/home/claude/build/s{i}.mp4"
        p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
            "-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p",tmp],stdin=subprocess.PIPE)
        for k in range(n):
            lt=k/FPS; p.stdin.write(render(i,a+lt,lt).tobytes())
        p.stdin.close(); assert p.wait()==0; os.rename(tmp,fin); parts.append(fin)
    with open("/home/claude/build/list.txt","w") as f:
        for x in parts: f.write(f"file '{x}'\n")
    subprocess.run(["ffmpeg","-y","-loglevel","error","-f","concat","-safe","0","-i","/home/claude/build/list.txt","-i",AUDIO,
        "-map","0:v","-map","1:a","-c:v","copy","-c:a","aac","-b:a","160k","-shortest","-movflags","+faststart",OUT],check=True)
