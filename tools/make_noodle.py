import math, subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H,FPS=1080,1920,30
F="/usr/share/fonts/opentype/tlwg/Loma-Bold.otf"
def font(s): return ImageFont.truetype(F,s,layout_engine=ImageFont.Layout.RAQM)
OUT=sys.argv[1]; AUDIO=sys.argv[2]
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

scenes=[(0,4.96),(4.96,10.9),(10.9,14.89),(14.89,20.69),(20.69,25.04),(25.04,26.5),(26.5,29.85)]
def fit(d,y,s,size,fill=WHITE,stroke=8,sc=(0,0,0)):
    while d.textlength(s,font=font(size))>980: size-=4
    text_c(d,y,s,size,fill,stroke,sc)
def bowl(fr,cx,cy,t,s=1.0,noodle=(255,225,150)):
    d=ImageDraw.Draw(fr); R=int(260*s)
    # noodles wavy
    for k in range(9):
        pts=[(cx-R*0.8+i*R*1.6/30, cy-40*s-k*9*s+14*math.sin(i*0.7+k+t*3)) for i in range(31)]
        d.line(pts,fill=noodle,width=int(12*s),joint="curve")
    d.ellipse((cx-R*0.55,cy-130*s,cx-R*0.05,cy-60*s),fill=(220,60,40))  # topping
    d.ellipse((cx+R*0.1,cy-125*s,cx+R*0.5,cy-70*s),fill=(90,170,60))
    d.pieslice((cx-R,cy-R*0.9,cx+R,cy+R*0.9),0,180,fill=(235,235,245),outline=(0,0,0),width=6)
    d.rectangle((cx-R*0.45,cy+R*0.85,cx+R*0.45,cy+R*0.95),fill=(200,200,215),outline=(0,0,0),width=4)
    d.line((cx+R*0.3,cy-R*0.9,cx+R*1.0,cy-R*1.5),fill=(120,70,30),width=int(14*s)); d.line((cx+R*0.45,cy-R*0.9,cx+R*1.15,cy-R*1.45),fill=(120,70,30),width=int(14*s))
    for k in range(3):
        sy=cy-R*0.9-60*s-((t*120+k*70)%210)*s; sx=cx-80*s+k*80*s+12*math.sin(t*4+k)
        d.ellipse((sx-16,sy-16,sx+16,sy+16),fill=(255,255,255,150) if False else (245,245,245))
def person(d,x,y,col=(40,80,160),hat=True):
    d.ellipse((x-34,y-150,x+34,y-82),fill=(240,200,160),outline=(0,0,0),width=4)
    if hat: d.polygon([(x-70,y-110),(x,y-190),(x+70,y-110)],fill=(210,170,70),outline=(0,0,0))
    d.rounded_rectangle((x-40,y-82,x+40,y+60),radius=18,fill=col,outline=(0,0,0),width=4)
def boat(d,x,y,t):
    yy=y+int(8*math.sin(t*3))
    d.polygon([(x,yy),(x+520,yy),(x+440,yy+90),(x+80,yy+90)],fill=(150,60,40),outline=(0,0,0))
def waves(d,t,y):
    d.rectangle((0,y,W,y+300),fill=(40,120,190))
    for i in range(0,W+80,80): d.arc((i-((t*80)%80),y-20,i-((t*80)%80)+80,y+20),180,360,fill=WHITE,width=5)

BG=[grad((255,150,40),(200,40,60)),grad((60,150,90),(20,70,60)),grad((60,100,170),(15,30,70)),
    grad((255,200,40),(240,110,30)),grad((120,40,160),(40,10,80)),grad((40,150,220),(20,60,140)),grad((220,30,40),(120,10,20))]
SUBS=[(0.0,0.87,"รู้ไหมครับ"),(0.87,2.49,"ก๋วยเตี๋ยวที่กินกันทุกวัน"),(2.49,4.96,"ไม่ใช่อาหารไทยดั้งเดิม!"),
(4.96,6.0,"ชื่อ \"ก๋วยเตี๋ยว\""),(6.0,7.89,"มาจากภาษาจีนแต้จิ๋ว"),(7.89,10.9,"แปลว่า เส้นแป้งข้าวเจ้า"),
(10.9,14.89,"คนจีนอพยพ นำวิธีทำเส้นมาด้วย"),(14.89,17.32,"พ่อค้าหาบเดินขาย"),(17.32,20.69,"หรือพายเรือขายริมคลอง"),
(20.69,22.5,"คนไทยปรับรสชาติจนมีหลายเส้น"),(22.5,25.04,"เส้นเล็ก เส้นใหญ่ เส้นหมี่"),(25.04,26.5,"เครื่องปรุงสี่อย่าง ปรุงเองตามใจ"),
(26.5,27.5,"ชอบคลิปแบบนี้?"),(27.5,30.0,"กดติดตาม บ่าวอ้น อินดี้ ไว้เลยครับ!")]
def subtitle(d,t):
    for a,b,s in SUBS:
        if a<=t<b:
            size=66; f=font(size)
            while d.textlength(s,font=f)>960: size-=2; f=font(size)
            w=d.textlength(s,font=f)
            d.rounded_rectangle(((W-w)/2-30,1630,(W+w)/2+30,1630+size+50),radius=24,fill=(0,0,0))
            d.text(((W-w)/2,1645),s,font=f,fill=WHITE,stroke_width=4,stroke_fill=(0,0,0))
            return
def header(d):
    d.rounded_rectangle((60,70,W-60,190),radius=40,fill=NAVY)
    text_c(d,92,"ประวัติก๋วยเตี๋ยว",64,fill=YEL,stroke=0)
    f=font(42); s="บ่าวอ้น อินดี้"; w=d.textlength(s,font=f)
    d.text((W-w-50,H-110),s,font=f,fill=WHITE,stroke_width=4,stroke_fill=(0,0,0))

def render(i,t,lt):
    fr=BG[i].copy().convert("RGBA"); d=ImageDraw.Draw(fr)
    if i==0:
        fit(d,290,"ก๋วยเตี๋ยว",170,fill=YEL)
        bowl(fr,540,1000,t,1.1)
        if lt>2.5: fit(d,540,"ไม่ใช่อาหารไทยดั้งเดิม?!",84)
        bubble(fr,160,760,95,"?",140,RED,pop(lt,2.6))
    elif i==1:
        fit(d,280,"ภาษาจีนแต้จิ๋ว",120,fill=YEL)
        if lt>2.9: fit(d,440,"แปลว่า เส้นแป้งข้าวเจ้า",84)
        # rice sack
        s=pop(lt,2.9)
        d.rounded_rectangle((120,800,460,1180),radius=50,fill=(215,185,130),outline=(0,0,0),width=6)
        fit_d=font(110); d.text((290-d.textlength("ข้าว",font=fit_d)/2,900),"ข้าว",font=fit_d,fill=(120,60,20),stroke_width=3,stroke_fill=WHITE)
        p=min(1,max(0,(lt-3.5)/1.2)); ax=490+int(90*p)
        d.line((490,990,ax,990),fill=YEL,width=18); d.polygon([(ax,960),(ax+34,990),(ax,1020)],fill=YEL)
        bowl(fr,790,1080,t,0.55)
    elif i==2:
        fit(d,280,"คนจีนอพยพเข้ามา",110,fill=YEL)
        fit(d,430,"นำวิธีทำเส้นมาด้วย",90)
        waves(d,t,1180)
        bx=-560+int(min(lt/3.5,1)*880); boat(d,bx,1100,t)
        d.polygon([(bx+260,1100),(bx+260,760),(bx+470,1050)],fill=(245,240,225),outline=(0,0,0))
        d.line((bx+260,1100,bx+260,740),fill=(60,40,20),width=10)
        bowl(fr,bx+150,1060,t,0.28)
    elif i==3:
        if lt<2.4:
            fit(d,290,"พ่อค้าหาบเดินขาย",110,fill=YEL)
            road(d,t)
            x=540; person(d,x,1150,(40,100,60))
            bob=int(10*math.sin(t*9))
            d.line((x-300,1010+bob,x+300,1010+bob),fill=(120,70,30),width=14)
            for sx in (x-300,x+300):
                d.line((sx,1010+bob,sx-60,1130+bob),fill=(80,50,20),width=6); d.line((sx,1010+bob,sx+60,1130+bob),fill=(80,50,20),width=6)
                d.ellipse((sx-80,1110+bob,sx+80,1190+bob),fill=(190,140,80),outline=(0,0,0),width=4)
        else:
            fit(d,290,"หรือพายเรือขายริมคลอง",100,fill=YEL)
            waves(d,t,1180); bx=200+int(40*math.sin(t*2)); boat(d,bx,1090,t)
            person(d,bx+260,1090,(40,100,60)); d.ellipse((bx+330,1020,bx+470,1100),fill=(190,140,80),outline=(0,0,0),width=4)
            for k in range(3):
                sy=1000-((t*100+k*60)%160); d.ellipse((bx+370+k*20,sy-12,bx+394+k*20,sy+12),fill=(245,245,245))
            d.line((bx+300,1010,bx+620,1180),fill=(120,70,30),width=12)
    elif i==4:
        fit(d,280,"คนไทยปรับรสชาติ",110,fill=YEL)
        items=[("เส้นเล็ก",14,1.7),("เส้นใหญ่",56,2.3),("เส้นหมี่",5,2.9)]
        for k,(n,th,st) in enumerate(items):
            s=pop(lt,st,0.3)
            if s<=0: continue
            y=600+k*300
            d.rounded_rectangle((100,y,980,y+230),radius=30,fill=(255,255,255),outline=(0,0,0),width=5)
            f=font(70); d.text((140,y+75),n,font=f,fill=NAVY)
            for j in range(4):
                yy=y+40+j*(150//3 if th<20 else 150//3)
                d.line((520,yy+int(5*math.sin(t*5+j)),920,yy+int(5*math.sin(t*5+j+1))),fill=(240,210,120),width=th if th<40 else 36)
    elif i==5:
        fit(d,290,"เครื่องปรุงสี่อย่าง",110,fill=YEL)
        for k,(n,c) in enumerate([("น้ำตาล",(240,240,240)),("น้ำปลา",(150,80,30)),("พริกป่น",(210,40,30)),("น้ำส้ม",(230,190,60))]):
            s=pop(lt,0.1+k*0.25,0.2)
            if s<=0: continue
            cx=190+k*233; r=int(95*min(s,1.1))
            d.rounded_rectangle((cx-r,1150-int(2.2*r),cx+r,1150),radius=30,fill=c,outline=(0,0,0),width=6)
            d.rectangle((cx-int(r*0.55),1150-int(2.2*r)-50,cx+int(r*0.55),1150-int(2.2*r)),fill=(60,60,60))
            f=font(44); d.text((cx-d.textlength(n,font=f)/2,1150-r*1.1),n,font=f,fill=NAVY if c!=(210,40,30) else WHITE,stroke_width=0)
    elif i==6:
        fit(d,420,"ชอบคลิปแบบนี้?",110,fill=YEL)
        s=pop(lt,1.1)
        if s:
            bw,bh=int(760*min(s,1.1)),int(200*min(s,1.1))
            d.rounded_rectangle((540-bw//2,800-bh//2,540+bw//2,800+bh//2),radius=bh//2,fill=WHITE)
            f=font(int(96*min(s,1.1))); w=d.textlength("กดติดตาม",font=f); d.text((540-w/2,800-int(70*min(s,1.1))),"กดติดตาม",font=f,fill=RED)
        text_c(d,1000,"บ่าวอ้น อินดี้",130)
        bowl(fr,540,1420,t,0.5)
    header(d); subtitle(d,t)
    return fr.convert("RGB")

if __name__=="__main__":
    mode=sys.argv[3] if len(sys.argv)>3 else "video"
    if mode=="stills":
        for i,(a,b) in enumerate(scenes):
            lt=(b-a)*0.85; render(i,a+lt,lt).save(f"/home/claude/build/still{i}.jpg",quality=85)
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
