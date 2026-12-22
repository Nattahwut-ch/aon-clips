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
scenes=[(0,4.17),(4.17,9.57),(9.57,14.54),(14.54,19.51),(19.51,24.1),(24.1,27.64)]
BG=[grad((255,150,40),(200,40,60)),grad((60,100,170),(15,30,70)),grad((60,150,200),(20,70,120)),
    grad((60,150,90),(20,70,60)),grad((120,40,160),(40,10,80)),grad((220,30,40),(120,10,20))]
SUBS=[(0.0,0.87,"รู้ไหมครับ"),(0.87,2.6,"สามล้อถีบที่เห็นในกรุงเทพ"),(2.6,4.17,"คิดค้นโดยคนไทย!"),
(4.17,5.98,"ชื่อ คุณเลื่อน พงษ์โสภณ"),(5.98,9.57,"ประมาณปี พ.ศ. 2475"),
(9.57,12.0,"ได้ไอเดียมาจากรถสามล้อ"),(12.0,14.54,"ในเมืองไมอามี สหรัฐอเมริกา"),
(14.54,16.4,"แบบแรกๆ ไม่ผ่านอนุญาต"),(16.4,19.51,"จนได้แบบล้อหน้า 1 ล้อหลัง 2"),
(19.51,21.0,"ช่วงแรกไม่มีใครเช่า"),(21.0,24.1,"เลยจ้างเด็กมานั่งโชว์ จนคนสนใจ"),
(24.1,25.2,"ชอบคลิปแบบนี้?"),(25.2,27.7,"กดติดตาม บ่าวอ้น อินดี้ ไว้เลยครับ!")]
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
    text_c(d,92,"ประวัติสามล้อถีบ",64,fill=YEL,stroke=0)
    f=font(42); s="บ่าวอ้น อินดี้"; w=d.textlength(s,font=f)
    d.text((W-w-50,H-110),s,font=f,fill=WHITE,stroke_width=4,stroke_fill=(0,0,0))
def render(i,t,lt):
    fr=BG[i].copy().convert("RGBA"); d=ImageDraw.Draw(fr)
    if i==0:
        fit(d,290,"สามล้อถีบ",170,fill=YEL)
        road(d,t); x=int(-560+min(lt/2.2,1)*600); trike(d,x+300,1330,t)
        if lt>2.6: fit(d,520,"คิดค้นโดยคนไทย!",90)
        bubble(fr,170,780,95,"?",140,RED,pop(lt,0.9))
    elif i==1:
        fit(d,280,"คุณเลื่อน พงษ์โสภณ",100,fill=YEL)
        s=pop(lt,0.3)
        if s:
            d.rounded_rectangle((200,620,880,1100),radius=40,fill=(250,245,225),outline=(0,0,0),width=6)
            d.ellipse((470,680,610,820),fill=(240,200,160),outline=(0,0,0),width=5)
            d.rounded_rectangle((440,820,640,1000),radius=30,fill=(40,60,110),outline=(0,0,0),width=5)
            text_c(d,1010,"ผู้ประดิษฐ์",60,fill=NAVY,stroke=0)
        if lt>1.9:
            q=pop(lt,1.9); text_c(d,1180,"พ.ศ. 2475",int(150*min(q,1.1)),fill=YEL)
    elif i==2:
        fit(d,280,"ไอเดียจากไมอามี",110,fill=YEL)
        fit(d,430,"สหรัฐอเมริกา",84)
        road(d,t,1330); trike(d,260,1330,t,rear2=True,col=(60,130,220))
        bubble(fr,820,800,170,"ไอเดีย!",76,(240,150,20),pop(lt,1.2))
        # palm tree
        d.rectangle((90,820,120,1260),fill=(120,80,40))
        for a in (-40,10,60,110,160):
            d.line((105,820,105+int(200*math.cos(math.radians(a))),820-int(120*math.sin(math.radians(a)))+60),fill=(40,150,60),width=26)
    elif i==3:
        fit(d,280,"ปรับแบบจนผ่าน",110,fill=YEL)
        # first design (rejected) then final
        if lt<1.9:
            fit(d,430,"แบบแรกๆ",90)
            trike(d,260,1250,t,spin=False,rear2=False,col=(150,150,160))
            bubble(fr,860,760,120,"ไม่ผ่าน",60,RED,pop(lt,0.5))
        else:
            fit(d,430,"ล้อหน้า 1 ล้อหลัง 2",90)
            road(d,t); trike(d,260,1330,t)
            bubble(fr,860,760,120,"ผ่าน!",72,GRN,pop(lt,2.1))
    elif i==4:
        fit(d,280,"ช่วงแรกไม่มีคนเช่า",100,fill=YEL)
        road(d,t); trike(d,260,1330,t,spin=False,col=(220,60,50),kid=lt>1.6)
        if lt>1.6:
            fit(d,470,"จ้างเด็กมานั่งโชว์",90)
            bubble(fr,860,820,100,"โชว์!",72,(240,150,20),pop(lt,1.8))
    elif i==5:
        fit(d,420,"ชอบคลิปแบบนี้?",110,fill=YEL)
        s=pop(lt,1.1)
        if s:
            bw,bh=int(760*min(s,1.1)),int(200*min(s,1.1))
            d.rounded_rectangle((540-bw//2,800-bh//2,540+bw//2,800+bh//2),radius=bh//2,fill=WHITE)
            f=font(int(96*min(s,1.1))); w=d.textlength("กดติดตาม",font=f); d.text((540-w/2,800-int(70*min(s,1.1))),"กดติดตาม",font=f,fill=RED)
        text_c(d,1000,"บ่าวอ้น อินดี้",130)
        trike(d,260,1560,t)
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
