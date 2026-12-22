import math, subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H,FPS=1080,1920,30
F="/usr/share/fonts/opentype/tlwg/Loma-Bold.otf"
def font(s): return ImageFont.truetype(F,s,layout_engine=ImageFont.Layout.RAQM)
OUT=sys.argv[1]; AUDIO=sys.argv[2]
scenes=[(0,5.65),(5.65,7.65),(7.65,14.4),(14.4,20.8),(20.8,25.0),(25.0,28.3)]
YEL=(255,204,0); NAVY=(18,24,48); RED=(230,40,50); WHITE=(255,255,255); GRN=(30,160,90)

def grad(c1,c2):
    im=Image.new("RGB",(W,H)); d=ImageDraw.Draw(im)
    for y in range(H):
        t=y/H; d.line([(0,y),(W,y)],fill=tuple(int(c1[i]*(1-t)+c2[i]*t) for i in range(3)))
    return im

def text_c(d,y,s,size,fill=WHITE,stroke=8,sc=(0,0,0)):
    f=font(size); w=d.textlength(s,font=f)
    d.text(((W-w)/2,y),s,font=f,fill=fill,stroke_width=stroke,stroke_fill=sc)


def song(color=(200,40,40),roof=True,curtain=False):
    S=2; w,h=760*S,520*S
    im=Image.new("RGBA",(w,h)); d=ImageDraw.Draw(im); s=lambda *v:[x*S for x in v]
    # bed + body
    d.rounded_rectangle(s(60,280,740,420),radius=40*S,fill=color)
    # cab
    d.polygon(s(60,300,60,260,150,250,190,150,320,150,320,300),fill=color)
    d.polygon(s(195,170,305,170,305,260,170,260),fill=(190,230,250))
    d.rectangle(s(60,330,120,350),fill=(240,240,240))
    d.ellipse(s(46,285,96,335),fill=(255,250,200),outline=(0,0,0),width=4*S)
    # benches (side view): seat bars
    d.rectangle(s(340,250,730,272),fill=(120,70,30))
    d.rectangle(s(345,272,360,285),fill=(80,50,20))
    if roof:
        d.rounded_rectangle(s(330,70,745,105),radius=14*S,fill=(40,40,50))
        for x in (340,540,725): d.rectangle(s(x,100,x+14,255),fill=(40,40,40))
        if curtain:
            ov=Image.new("RGBA",(w,h)); od=ImageDraw.Draw(ov)
            od.rectangle(s(560,105,740,255),fill=(170,215,255,120),outline=(255,255,255,200),width=3*S)
            im=Image.alpha_composite(im,ov)
    return im.resize((760,520),Image.LANCZOS)

def sedan():
    S=2; w,h=700*S,520*S
    im=Image.new("RGBA",(w,h)); d=ImageDraw.Draw(im); s=lambda *v:[x*S for x in v]
    d.rounded_rectangle(s(50,280,650,420),radius=50*S,fill=(90,110,130))
    d.polygon(s(170,280,230,170,470,170,540,280),fill=(90,110,130))
    d.polygon(s(205,275,245,190,330,190,330,275),fill=(190,230,250))
    d.polygon(s(345,275,345,190,455,190,505,275),fill=(190,230,250))
    d.ellipse(s(40,310,95,360),fill=(255,250,200),outline=(0,0,0),width=4*S)
    return im.resize((700,520),Image.LANCZOS)

def wheel():
    S=2; r=70*S; im=Image.new("RGBA",(2*r,2*r)); d=ImageDraw.Draw(im)
    d.ellipse((0,0,2*r,2*r),fill=(15,15,15)); d.ellipse((r*0.45,r*0.45,r*1.55,r*1.55),fill=(190,190,190))
    for a in range(0,360,60):
        x=r+math.cos(math.radians(a))*r*0.5; y=r+math.sin(math.radians(a))*r*0.5
        d.line((r,r,x,y),fill=(60,60,60),width=8*S)
    return im.resize((140,140),Image.LANCZOS)
WHEEL=wheel()

def draw_veh(frame,spr,x,y,t,wx=(80,560),spin=True):
    bob=int(5*math.sin(t*18)); frame.alpha_composite(spr,(int(x),int(y+bob)))
    wh=WHEEL.rotate(-t*400 if spin else 0,resample=Image.BICUBIC)
    for w_ in wx: frame.alpha_composite(wh,(int(x+w_),int(y+bob+380)))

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
    return 1+0.25*math.sin(u*math.pi)

SONG=song(); SONG_ROOF=song(roof=True); SONG_NOROOF=song(roof=False); SONG_CUR=song(curtain=True)
SONG_RED=song((210,30,40),True,True); SEDAN=sedan()
BG=[grad((255,150,40),(200,40,60)),grad((30,60,140),(10,20,50)),grad((90,90,100),(40,40,50)),
    grad((90,170,230),(40,90,170)),grad((220,30,40),(120,10,20)),grad((120,40,160),(40,10,80))]

SUBS=[(0.0,0.5,"รู้ไหมครับ"),(0.82,2.8,"ทำไมถึงเรียกว่า รถสองแถว?"),(3.2,5.6,"เพราะท้ายรถมีม้านั่งยาวสองแถว"),
(5.7,7.4,"หันหน้าเข้าหากันนั่นเอง!"),(7.65,11.5,"รถสองแถวเริ่มมีในไทยราวปี 2490 กว่าๆ"),
(11.8,14.3,"ยุคแรกดัดแปลงมาจากรถเล็กในสมัยนั้น"),(14.5,17.0,"ต่อมาช่างไทยนิยมดัดแปลงรถกระบะ"),
(17.1,18.6,"ต่อหลังคาคลุมด้านหลัง"),(18.7,20.8,"ฝนตกก็มีม่านพลาสติกกันฝน"),
(20.9,23.3,"ที่เชียงใหม่ คนเรียกว่า รถแดง"),(23.4,25.0,"เพราะส่วนใหญ่ทาสีแดง"),
(25.1,26.1,"ชอบคลิปแบบนี้"),(26.1,28.3,"กดติดตาม บ่าวอ้น อินดี้ ไว้เลยครับ!")]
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
    text_c(d,92,"ประวัติรถสองแถว",64,fill=YEL,stroke=0)
    f=font(42); s="บ่าวอ้น อินดี้"; w=d.textlength(s,font=f)
    d.text((W-w-50,H-110),s,font=f,fill=WHITE,stroke_width=4,stroke_fill=(0,0,0))

def render(i,t,lt):
    fr=BG[i].copy().convert("RGBA"); d=ImageDraw.Draw(fr)
    if i==0:
        road(d,t); text_c(d,330,"รถสองแถว",170,fill=YEL)
        text_c(d,540,"ชื่อนี้มาจากอะไร?",100)
        draw_veh(fr,SONG,160,880,t)
        bubble(fr,900,820,110,"?",150,RED,pop(lt,1.2))
    elif i==1:
        text_c(d,280,"มองจากด้านบน",90,fill=YEL)
        # top-down truck bed
        d.rounded_rectangle((280,480,800,1380),radius=40,fill=(210,60,60),outline=(0,0,0),width=6)
        d.rounded_rectangle((330,540,750,1320),radius=20,fill=(60,60,70))
        for bx in (340,660):
            d.rounded_rectangle((bx,560,bx+80,1300),radius=14,fill=(140,85,40),outline=(0,0,0),width=4)
        for k in range(4):
            y=640+k*170
            d.ellipse((365,y,425,y+60),fill=(240,200,160),outline=(0,0,0),width=3)
            d.ellipse((685,y,745,y+60),fill=(240,200,160),outline=(0,0,0),width=3)
        if lt>0.2: text_c(d,1400,"สอง แถว",110,fill=YEL)
    elif i==2:
        text_c(d,280,"ปี 2490 กว่าๆ",120,fill=YEL)
        text_c(d,440,"ยุคแรก ดัดแปลงจากรถเล็ก",72)
        road(d,t); draw_veh(fr,SEDAN,190,880,t,wx=(80,490))
    elif i==3:
        road(d,t); text_c(d,280,"ช่างไทยดัดแปลง",110,fill=YEL)
        text_c(d,440,"รถกระบะ + หลังคา",90)
        sp=SONG_NOROOF if lt<2.0 else (SONG_ROOF if lt<4.0 else SONG_CUR)
        if 1.8<lt<2.2: d.ellipse((140,760,940,1260),fill=WHITE)
        draw_veh(fr,sp,160,880,t)
        if lt>4.0:
            import random
            rnd=random.Random(int(t*30))
            for k in range(40):
                x=rnd.randint(0,W); y=rnd.randint(520,1330)
                d.line((x,y,x-14,y+40),fill=(200,230,255),width=4)
            text_c(d,620,"ม่านกันฝน",80,fill=(200,230,255))
    elif i==4:
        for k,(x,hh) in enumerate([(80,380),(260,520),(460,300),(640,460),(860,350)]):
            d.rectangle((x,1330-hh,x+150,1330),fill=(120,15,25))
        road(d,t); text_c(d,280,"เชียงใหม่",120,fill=YEL)
        text_c(d,440,"“รถแดง”",150)
        x=-800+((lt*330)%(W+800)); draw_veh(fr,SONG_RED,x,880,t)
    elif i==5:
        text_c(d,420,"ชอบคลิปแบบนี้?",110,fill=YEL)
        s=pop(lt,0.9)
        if s:
            bw,bh=int(760*min(s,1.1)),int(200*min(s,1.1))
            d.rounded_rectangle((540-bw//2,800-bh//2,540+bw//2,800+bh//2),radius=bh//2,fill=WHITE)
            f=font(int(96*min(s,1.1))); w=d.textlength("กดติดตาม",font=f); d.text((540-w/2,800-int(70*min(s,1.1))),"กดติดตาม",font=f,fill=RED)
        text_c(d,1000,"บ่าวอ้น อินดี้",130)
        draw_veh(fr,SONG_RED,160,1090,t,spin=False)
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
