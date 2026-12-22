import math, subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont
W,H,FPS=1080,1920,30
F="/usr/share/fonts/opentype/tlwg/Loma-Bold.otf"
def font(s): return ImageFont.truetype(F,s,layout_engine=ImageFont.Layout.RAQM)
OUT=sys.argv[1]; AUDIO=sys.argv[2]; B=os.environ.get("BUILD","/home/claude/build")
YEL=(255,204,0); NAVY=(18,24,48); RED=(230,40,50); WHITE=(255,255,255); GRN=(30,160,90)
def grad(c1,c2):
    im=Image.new("RGB",(W,H)); d=ImageDraw.Draw(im)
    for y in range(H):
        t=y/H; d.line([(0,y),(W,y)],fill=tuple(int(c1[i]*(1-t)+c2[i]*t) for i in range(3)))
    return im
def text_c(d,y,s,size,fill=WHITE,stroke=8,sc=(0,0,0)):
    f=font(size); w=d.textlength(s,font=f)
    d.text(((W-w)/2,y),s,font=f,fill=fill,stroke_width=stroke,stroke_fill=sc)
def fit(d,y,s,size,fill=WHITE,stroke=8,sc=(0,0,0)):
    while d.textlength(s,font=font(size))>980: size-=4
    text_c(d,y,s,size,fill,stroke,sc)
def pop(t,start,dur=0.25):
    u=(t-start)/dur
    if u<=0: return 0
    if u>=1: return 1
    return 1+0.25*math.sin(u*math.pi)
def wheel(d,cx,cy,r,ang,col=(20,20,20)):
    d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=col,outline=(0,0,0),width=4)
    d.ellipse((cx-r*0.7,cy-r*0.7,cx+r*0.7,cy+r*0.7),fill=(200,200,205))
    for a in range(0,360,45):
        x=cx+math.cos(math.radians(a+ang))*r*0.7; y=cy+math.sin(math.radians(a+ang))*r*0.7
        d.line((cx,cy,x,y),fill=(90,90,95),width=3)
    d.ellipse((cx-8,cy-8,cx+8,cy+8),fill=(50,50,50))
def rider(d,x,y,t,col=(40,100,60)):
    d.ellipse((x-30,y-130,x+30,y-70),fill=(240,200,160),outline=(0,0,0),width=4)
    d.rounded_rectangle((x-35,y-70,x+35,y+30),radius=16,fill=col,outline=(0,0,0),width=4)
    p=math.sin(t*9)*28
    d.line((x,y+25,x+40,y+75+p),fill=(40,40,60),width=18); d.line((x,y+25,x+40,y+75-p),fill=(40,40,60),width=18)
def trike(d,x,y,t,spin=True,rear2=True,col=(220,60,50),kid=False):
    # x,y = left-bottom origin; front wheel at right (rider), two rear wheels left with seat box
    a=-t*300 if spin else 0
    r=70
    if rear2: wheel(d,x+110,y-60,r,a,(35,35,35))
    wheel(d,x+90,y-r+0,r,a)
    wheel(d,x+560,y-r,r,a)
    d.rounded_rectangle((x+20,y-260,x+330,y-110),radius=26,fill=col,outline=(0,0,0),width=5)   # seat box
    d.rounded_rectangle((x+20,y-330,x+330,y-250),radius=24,fill=(150,30,30),outline=(0,0,0),width=5) # backrest
    d.line((x+330,y-120,x+560,y-70),fill=(60,60,60),width=12); d.line((x+560,y-70,x+520,y-230),fill=(60,60,60),width=10)
    d.line((x+470,y-230,x+560,y-230),fill=(60,60,60),width=10)
    rider(d,x+430,y-160,t)
    if kid:
        d.ellipse((x+150,y-345,x+210,y-285),fill=(240,200,160),outline=(0,0,0),width=4)
        d.rounded_rectangle((x+140,y-290,x+220,y-220),radius=14,fill=(250,210,60),outline=(0,0,0),width=4)
def road(d,t,y=1330):
    d.rectangle((0,y,W,y+260),fill=(60,60,70))
    off=int(t*900)%240
    for i in range(-1,6): d.rectangle((i*240-off+40,y+120,i*240-off+180,y+140),fill=WHITE)
def bubble(fr,cx,cy,r,txt,size,col,scale):
    if scale<=0: return
    rr=int(r*scale); d=ImageDraw.Draw(fr)
    d.ellipse((cx-rr,cy-rr,cx+rr,cy+rr),fill=col,outline=(0,0,0),width=6)
    f=font(max(8,int(size*scale))); w=d.textlength(txt,font=f)
    d.text((cx-w/2,cy-size*scale*0.75),txt,font=f,fill=WHITE,stroke_width=5,stroke_fill=(0,0,0))
def tiffin(d,cx,by,w=300,tiers=3,sep=0,cols=((200,205,215),(220,225,235),(190,195,205)),lid=True,handle=True):
    th=120; y=by
    for k in range(tiers):
        yy=y-th-k*(th+sep)
        d.rounded_rectangle((cx-w//2,yy,cx+w//2,yy+th),radius=24,fill=cols[k%3],outline=(0,0,0),width=5)
        d.line((cx-w//2+20,yy+th//2,cx+w//2-20,yy+th//2),fill=(150,155,170),width=4)
    top=by-tiers*th-(tiers-1)*sep
    if lid:
        d.rounded_rectangle((cx-w//2+30,top-45,cx+w//2-30,top+5),radius=22,fill=(230,70,70),outline=(0,0,0),width=5)
    if handle:
        d.line((cx-w//2-8,by-30,cx-w//2-8,top-20),fill=(60,60,70),width=10)
        d.line((cx+w//2+8,by-30,cx+w//2+8,top-20),fill=(60,60,70),width=10)
        d.arc((cx-w//2-8,top-130,cx+w//2+8,top+10),180,360,fill=(60,60,70),width=12)
def food(d,cx,by,w,k):
    cols=[(250,250,245),(240,160,60),(90,170,80)]
    d.rounded_rectangle((cx-w//2+25,by-90,cx+w//2-25,by-30),radius=20,fill=cols[k%3],outline=(0,0,0),width=4)
def bento(d,cx,cy,w=520,h=300):
    d.rounded_rectangle((cx-w//2,cy-h//2,cx+w//2,cy+h//2),radius=30,fill=(120,50,40),outline=(0,0,0),width=6)
    d.rounded_rectangle((cx-w//2+25,cy-h//2+25,cx+w//2-25,cy+h//2-25),radius=20,fill=(250,235,200),outline=(0,0,0),width=4)
    d.line((cx,cy-h//2+25,cx,cy+h//2-25),fill=(120,50,40),width=8)
    d.ellipse((cx-w//2+60,cy-70,cx-w//2+200,cy+70),fill=WHITE,outline=(0,0,0),width=4)
    d.ellipse((cx-w//2+105,cy-25,cx-w//2+155,cy+25),fill=RED)
    d.rounded_rectangle((cx+30,cy-90,cx+210,cy-20),radius=16,fill=(240,150,50),outline=(0,0,0),width=4)
    d.rounded_rectangle((cx+30,cy+10,cx+210,cy+80),radius=16,fill=(90,170,80),outline=(0,0,0),width=4)
def basket(d,cx,cy,w=520):
    d.polygon([(cx-w//2,cy),(cx+w//2,cy),(cx+w//2-60,cy+260),(cx-w//2+60,cy+260)],fill=(200,150,70),outline=(0,0,0))
    for k in range(1,6):
        yy=cy+k*43; d.line((cx-w//2+k*10,yy,cx+w//2-k*10,yy),fill=(140,95,40),width=5)
    for k in range(-4,5): d.line((cx+k*55,cy,cx+k*45,cy+260),fill=(140,95,40),width=4)
    d.arc((cx-w//2,cy-220,cx+w//2,cy+60),180,360,fill=(120,80,30),width=16)
scenes=[(0,4.2),(4.2,9.1),(9.1,14.8),(14.8,18.6),(18.6,23.9),(23.9,27.3)]
BG=[grad((255,170,60),(210,70,70)),grad((60,150,200),(20,60,120)),grad((190,50,70),(70,15,50)),
    grad((150,110,50),(60,40,20)),grad((70,70,140),(20,20,60)),grad((220,30,40),(120,10,20))]
SUBS=[(0.0,0.9,"รู้ไหมครับ"),(0.9,2.6,"ปิ่นโตที่แม่ใช้ใส่ข้าว"),(2.6,4.2,"ชื่อนี้มาจากไหน?"),
(4.2,6.65,"ปิ่นโตคือกล่องข้าวซ้อนหลายชั้น"),(6.65,9.1,"แยกข้าวกับกับข้าว ไม่ให้ปนกัน"),
(9.1,10.3,"คำว่าปิ่นโต"),(10.3,12.45,"สันนิษฐานว่าเพี้ยนมาจาก เบนโตะ"),(12.45,13.2,"ของญี่ปุ่น"),
(13.2,14.8,"แต่ยังไม่มีหลักฐานแน่ชัด"),(14.8,16.2,"ในพจนานุกรมเก่า"),(16.2,18.6,"อธิบายว่าเป็นตะกร้าจีนสามชั้น"),
(18.6,20.4,"ปิ่นโตโลหะที่เห็นทุกวันนี้"),(20.4,22.0,"น่าจะได้อิทธิพลจาก"),(22.0,23.9,"กล่องข้าวโลหะของญี่ปุ่น"),
(23.9,25.0,"ชอบคลิปแบบนี้?"),(25.0,27.3,"กดติดตาม บ่าวอ้น อินดี้ ไว้เลยครับ!")]
def subtitle(d,t):
    for a,b,s in SUBS:
        if a<=t<b:
            size=66; f=font(size)
            while d.textlength(s,font=f)>960: size-=2; f=font(size)
            w=d.textlength(s,font=f)
            d.rounded_rectangle(((W-w)/2-30,1630,(W+w)/2+30,1630+size+50),radius=24,fill=(0,0,0))
            d.text(((W-w)/2,1645),s,font=f,fill=WHITE,stroke_width=4,stroke_fill=(0,0,0)); return
def header(d):
    d.rounded_rectangle((60,70,W-60,190),radius=40,fill=NAVY)
    text_c(d,92,"ประวัติปิ่นโต",64,fill=YEL,stroke=0)
    f=font(42); s="บ่าวอ้น อินดี้"; w=d.textlength(s,font=f)
    d.text((W-w-50,H-110),s,font=f,fill=WHITE,stroke_width=4,stroke_fill=(0,0,0))
def render(i,t,lt):
    fr=BG[i].copy().convert("RGBA"); d=ImageDraw.Draw(fr)
    if i==0:
        fit(d,290,"ปิ่นโต",200,fill=YEL)
        bob=int(math.sin(t*4)*10)
        tiffin(d,540,1250+bob,w=340)
        for k in range(3): food(d,540,1250+bob-k*120,340,k)
        bubble(fr,170,780,95,"?",140,RED,pop(lt,2.6))
        if lt>0.9: fit(d,520,"ชื่อนี้มาจากไหน?",90)
    elif i==1:
        fit(d,280,"กล่องข้าวซ้อนหลายชั้น",96,fill=YEL)
        n=1+min(2,int(lt/0.9)); sep=int(min(lt/2.0,1)*40)
        tiffin(d,540,1450,w=380,tiers=n,sep=sep)
        for k in range(n): food(d,540,1450-k*(120+sep),380,k)
        if lt>3.0:
            text_c(d,430,"ข้าวกับกับข้าว ไม่ปนกัน",70,fill=WHITE)
    elif i==2:
        fit(d,280,"ปิ่นโต เบนโตะ?",120,fill=YEL)
        tiffin(d,290,1250,w=300,tiers=2)
        bento(d,740,1110,w=500,h=300)
        text_c(d,1290,"เบนโตะ (ญี่ปุ่น)",60)
        bubble(fr,540,640,115,"?",150,RED,pop(lt,1.0))
        if lt>3.6: fit(d,430,"ยังไม่มีหลักฐานแน่ชัด",84,fill=WHITE)
    elif i==3:
        fit(d,280,"พจนานุกรมเก่า",110,fill=YEL)
        d.rounded_rectangle((170,500,910,1000),radius=30,fill=(240,225,190),outline=(0,0,0),width=6)
        d.line((540,500,540,1000),fill=(120,90,50),width=6)
        for k in range(7):
            d.line((210,560+k*60,510,560+k*60),fill=(150,120,80),width=6); d.line((570,560+k*60,870,560+k*60),fill=(150,120,80),width=6)
        if lt>1.0:
            s=pop(lt,1.0); basket(d,540,1120,w=int(480*min(s,1.05)))
            fit(d,1420,"ตะกร้าจีน 3 ชั้น",80,fill=YEL)
    elif i==4:
        fit(d,280,"ปิ่นโตโลหะสมัยนี้",104,fill=YEL)
        bob=int(math.sin(t*4)*8)
        tiffin(d,540,1300+bob,w=340,cols=((190,195,205),(215,220,230),(175,180,195)))
        if lt>2.2: fit(d,450,"ได้อิทธิพลจากกล่องโลหะญี่ปุ่น",72,fill=WHITE)
        bubble(fr,860,760,100,"อลูมิเนียม",44,(60,110,200),pop(lt,1.0))
    elif i==5:
        fit(d,420,"ชอบคลิปแบบนี้?",110,fill=YEL)
        s=pop(lt,1.1)
        if s:
            bw,bh=int(760*min(s,1.1)),int(200*min(s,1.1))
            d.rounded_rectangle((540-bw//2,800-bh//2,540+bw//2,800+bh//2),radius=bh//2,fill=WHITE)
            f=font(int(96*min(s,1.1))); w=d.textlength("กดติดตาม",font=f); d.text((540-w/2,800-int(70*min(s,1.1))),"กดติดตาม",font=f,fill=RED)
        text_c(d,1000,"บ่าวอ้น อินดี้",130)
        tiffin(d,540,1560,w=240,tiers=2)
    header(d); subtitle(d,t)
    return fr.convert("RGB")
if __name__=="__main__":
    mode=sys.argv[3] if len(sys.argv)>3 else "video"
    if mode=="stills":
        for i,(a,b) in enumerate(scenes):
            lt=(b-a)*0.85; render(i,a+lt,lt).save(f"{B}/still{i}.jpg",quality=85)
        sys.exit()
    parts=[]
    for i,(a,b) in enumerate(scenes):
        n=round((b-a)*FPS); tmp=f"{B}/s{i}.tmp.mp4"; fin=f"{B}/s{i}.mp4"
        p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
            "-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p",tmp],stdin=subprocess.PIPE)
        for k in range(n):
            lt=k/FPS; p.stdin.write(render(i,a+lt,lt).tobytes())
        p.stdin.close(); assert p.wait()==0; os.rename(tmp,fin); parts.append(fin)
    with open(f"{B}/list.txt","w") as f:
        for x in parts: f.write(f"file '{x}'\n")
    subprocess.run(["ffmpeg","-y","-loglevel","error","-f","concat","-safe","0","-i",f"{B}/list.txt","-i",AUDIO,
        "-map","0:v","-map","1:a","-c:v","copy","-c:a","aac","-b:a","160k","-shortest","-movflags","+faststart",OUT],check=True)
