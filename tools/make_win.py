import math, subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H,FPS=1080,1920,30
F="/usr/share/fonts/opentype/tlwg/Loma-Bold.otf"
def font(s): return ImageFont.truetype(F,s,layout_engine=ImageFont.Layout.RAQM)
OUT=sys.argv[1]; AUDIO=sys.argv[2]
scenes=[(0,5.3),(5.3,11.9),(11.9,16.65),(16.65,23.45),(23.45,27.15),(27.15,30.95),(30.95,34.04)]
YEL=(255,204,0); NAVY=(18,24,48); RED=(230,40,50); WHITE=(255,255,255); GRN=(30,160,90)

def grad(c1,c2):
    im=Image.new("RGB",(W,H)); d=ImageDraw.Draw(im)
    for y in range(H):
        t=y/H; d.line([(0,y),(W,y)],fill=tuple(int(c1[i]*(1-t)+c2[i]*t) for i in range(3)))
    return im

def text_c(d,y,s,size,fill=WHITE,stroke=8,sc=(0,0,0)):
    f=font(size); w=d.textlength(s,font=f)
    d.text(((W-w)/2,y),s,font=f,fill=fill,stroke_width=stroke,stroke_fill=sc)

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


def wheel():
    S=2; r=70*S; im=Image.new("RGBA",(2*r,2*r)); d=ImageDraw.Draw(im)
    d.ellipse((0,0,2*r,2*r),fill=(15,15,15)); d.ellipse((r*0.45,r*0.45,r*1.55,r*1.55),fill=(190,190,190))
    for a in range(0,360,60):
        x=r+math.cos(math.radians(a))*r*0.5; y=r+math.sin(math.radians(a))*r*0.5
        d.line((r,r,x,y),fill=(60,60,60),width=8*S)
    return im.resize((140,140),Image.LANCZOS)
WHEEL=wheel()
ORANGE=(255,120,0)
def bike(frame,x,y,t,color=(200,30,40),vest=True,rider=True,spin=True):
    d=ImageDraw.Draw(frame); bob=int(4*math.sin(t*20)); y=y+bob
    ang=-t*500 if spin else 0
    wh=WHEEL.rotate(ang,resample=Image.BICUBIC)
    frame.alpha_composite(wh,(int(x),int(y+110))); frame.alpha_composite(wh,(int(x+300),int(y+110)))
    # body
    d.polygon([(x+90,y+170),(x+170,y+100),(x+300,y+100),(x+340,y+175),(x+250,y+190),(x+150,y+190)],fill=color,outline=(0,0,0))
    d.line((x+330,y+180,x+370,y+60),fill=(30,30,30),width=14)   # fork
    d.line((x+345,y+60,x+400,y+50),fill=(30,30,30),width=14)    # handle
    d.rounded_rectangle((x+110,y+85,x+260,y+115),radius=14,fill=(30,30,30)) # seat
    d.ellipse((x+365,y+90,x+405,y+130),fill=(255,250,200),outline=(0,0,0),width=3)
    if rider:
        d.ellipse((x+160,y-150,x+250,y-60),fill=(240,200,160),outline=(0,0,0),width=3)   # head
        d.pieslice((x+150,y-165,x+260,y-70),180,360,fill=(30,30,30))                       # helmet
        d.rounded_rectangle((x+150,y-60,x+270,y+90),radius=30,fill=ORANGE if vest else (60,80,160),outline=(0,0,0),width=3)
        d.line((x+260,y-30,x+400,y+50),fill=(240,200,160),width=22)
        d.line((x+230,y+80,x+300,y+150),fill=(40,40,90),width=26)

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
    return 1+0.25*math.sin(u*math.pi)
def coin(d,cx,cy,r,txt):
    d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=YEL,outline=(150,100,0),width=8)
    f=font(int(r*1.1)); w=d.textlength(txt,font=f); d.text((cx-w/2,cy-r*0.75),txt,font=f,fill=(120,70,0))

BG=[grad((255,150,40),(200,40,60)),grad((30,60,140),(10,20,50)),grad((70,90,120),(30,40,60)),
    grad((255,200,40),(240,110,30)),grad((120,40,160),(40,10,80)),grad((40,150,220),(20,60,140)),grad((220,30,40),(120,10,20))]

SUBS=[(0.0,0.9,"รู้ไหมครับ"),(0.9,2.95,"วินมอเตอร์ไซค์ที่เราขี่กันทุกวันนี้"),(3.0,5.3,"เริ่มจากซอยเล็กๆ ซอยเดียว!"),
(5.4,8.5,"คาดว่าเริ่มราวปี 2524"),(8.6,10.95,"แถวซอยงามดูพลี ทุ่งมหาเมฆ"),(11.0,12.3,"กรุงเทพฯ"),
(12.4,14.45,"คนในแฟลตต้องเดินเข้าซอย"),(14.5,16.65,"ไกลจากถนนใหญ่เกือบ 1 กม."),
(16.7,18.15,"เลยรวมกลุ่มกัน"),(18.2,20.55,"เอามอเตอร์ไซค์รับส่งเช้าเย็น"),(20.6,23.45,"ค่าโดยสารราว 2-3 บาท"),
(23.5,25.6,"คนชอบมาก จนกลายเป็นอาชีพ"),(25.7,27.15,"แล้วแพร่ไปทั่วเมือง"),(27.2,30.6,"วันนี้วินกระจายทั่วกรุงเทพฯ"),
(31.0,31.9,"ชอบคลิปแบบนี้?"),(32.0,34.1,"กดติดตาม บ่าวอ้น อินดี้ ไว้เลยครับ!")]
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
    text_c(d,92,"ประวัติวินมอเตอร์ไซค์",64,fill=YEL,stroke=0)
    f=font(42); s="บ่าวอ้น อินดี้"; w=d.textlength(s,font=f)
    d.text((W-w-50,H-110),s,font=f,fill=WHITE,stroke_width=4,stroke_fill=(0,0,0))

def flat(d,x,y,w,h):
    d.rectangle((x,y,x+w,y+h),fill=(170,170,190),outline=(0,0,0),width=5)
    for r in range(4):
        for c in range(3):
            d.rectangle((x+25+c*(w-50)//3,y+25+r*(h-40)//4,x+25+c*(w-50)//3+45,y+25+r*(h-40)//4+50),fill=(255,230,120))

def render(i,t,lt):
    fr=BG[i].copy().convert("RGBA"); d=ImageDraw.Draw(fr)
    if i==0:
        road(d,t); text_c(d,330,"วินมอไซค์",170,fill=YEL)
        if lt>3.0: text_c(d,540,"เริ่มจาก 1 ซอย?!",110)
        bike(fr,260,1010,t)
        bubble(fr,880,860,110,"?",150,RED,pop(lt,1.0))
    elif i==1:
        text_c(d,300,"ราวปี 2524",130,fill=YEL)
        text_c(d,470,"ซอยงามดูพลี",100)
        text_c(d,600,"ย่านทุ่งมหาเมฆ",90)
        # map pin
        s=pop(lt,2.4)
        if s:
            cx,cy=540,1000
            d.rounded_rectangle((200,780,880,1260),radius=30,fill=(230,235,220),outline=(0,0,0),width=6)
            d.line((200,1020,880,1020),fill=WHITE,width=40); d.line((500,780,500,1260),fill=WHITE,width=40)
            r=int(90*s); d.ellipse((cx-r,cy-3*r//2-r//2,cx+r,cy-3*r//2+r+r//2),fill=RED,outline=(0,0,0),width=6)
            d.polygon([(cx-r+10,cy-r//3),(cx+r-10,cy-r//3),(cx,cy+r)],fill=RED,outline=(0,0,0))
            d.ellipse((cx-r//3,cy-3*r//2+r//4,cx+r//3,cy-3*r//2+r//4+2*r//3),fill=WHITE)
    elif i==2:
        text_c(d,300,"แฟลตอยู่ลึกในซอย",100,fill=YEL)
        flat(d,100,700,330,520)
        # alley road
        d.rectangle((0,1260,W,1380),fill=(60,60,70))
        x=430+int(min(lt/3.0,1)*320)
        # walker
        wx=430+int(min(lt/4.0,1)*400)
        d.ellipse((wx-30,1060,wx+30,1120),fill=(240,200,160),outline=(0,0,0),width=3)
        d.rounded_rectangle((wx-35,1120,wx+35,1240),radius=14,fill=(60,80,160))
        d.line((wx-15,1240,wx-15+int(18*math.sin(t*10)),1330),fill=(30,30,80),width=18); d.line((wx+15,1240,wx+15-int(18*math.sin(t*10)),1330),fill=(30,30,80),width=18)
        if lt>2.2:
            d.line((130,1440,950,1440),fill=YEL,width=14); d.polygon([(950,1410),(990,1440),(950,1470)],fill=YEL); d.polygon([(130,1410),(90,1440),(130,1470)],fill=YEL)
            text_c(d,1470,"ไกลเกือบ 1 กม.",70,fill=YEL)
    elif i==3:
        text_c(d,300,"รวมกลุ่มคนมีมอไซค์",90,fill=NAVY,sc=WHITE)
        text_c(d,420,"รับส่งเช้า-เย็น",100,fill=NAVY,sc=WHITE)
        road(d,t)
        for k,(bx,by) in enumerate([(-30,1090),(330,1100)]):
            if lt>0.4+k*0.5: bike(fr,bx+int(40*math.sin(lt*2+k)),by,t,color=[(200,30,40),(30,90,200)][k],spin=True)
        s=pop(lt,3.9)
        if s:
            coin(d,540,660,int(110*s),"2-3")
            if lt>4.4: text_c(d,780,"บาทเท่านั้น!",100,fill=WHITE)
    elif i==4:
        text_c(d,300,"คนชอบมาก",120,fill=YEL)
        text_c(d,460,"กลายเป็นอาชีพ",100)
        cx,cy=540,1000
        d.ellipse((cx-40,cy-40,cx+40,cy+40),fill=ORANGE,outline=(0,0,0),width=5)
        R=min(lt/2.0,1)*420
        for k in range(14):
            a=k*math.pi*2/14; r=R*(0.4+0.6*((k*7)%5)/4)
            px=cx+r*math.cos(a); py=cy+r*0.8*math.sin(a)
            d.ellipse((px-22,py-22,px+22,py+22),fill=YEL if k%2 else WHITE,outline=(0,0,0),width=4)
    elif i==5:
        for k,(x,hh) in enumerate([(80,380),(260,520),(460,300),(640,460),(860,350)]):
            d.rectangle((x,1330-hh,x+150,1330),fill=(15,40,90))
        road(d,t); text_c(d,300,"วันนี้มีวินทั่วเมือง",100,fill=YEL)
        text_c(d,440,"ใส่เสื้อวินสีสด",90)
        x=-500+((lt*380)%(W+500)); bike(fr,x,1000,t,vest=True)
    elif i==6:
        text_c(d,420,"ชอบคลิปแบบนี้?",110,fill=YEL)
        s=pop(lt,0.3)
        if s:
            bw,bh=int(760*min(s,1.1)),int(200*min(s,1.1))
            d.rounded_rectangle((540-bw//2,800-bh//2,540+bw//2,800+bh//2),radius=bh//2,fill=WHITE)
            f=font(int(96*min(s,1.1))); w=d.textlength("กดติดตาม",font=f); d.text((540-w/2,800-int(70*min(s,1.1))),"กดติดตาม",font=f,fill=RED)
        text_c(d,1000,"บ่าวอ้น อินดี้",130)
        bike(fr,260,1380,t,spin=False)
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
