# Cartoon-story clip: ขนมจีน ไม่ได้มาจากจีน (น้องอ้น + ยายโรยเส้น + น้องเส้นขนมจีน) - temple-fair afternoon palette
import sys, os, math, subprocess
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_patongko import *
import make_patongko as P
TEAL=(20,140,150); ORG=(255,140,40); GRNL=(120,200,100); CREAM=(255,247,225)
def paste_c(fr,im,cx,cy): fr.paste(im,(int(cx-im.width/2),int(cy-im.height/2)),im)
def fair(fr,t):
    fr.paste(grad((120,205,250),(255,225,165)),(0,0)); d=ImageDraw.Draw(fr)
    for i in range(4):
        x=(i*400+t*18)%1700-300; y=330+i*90
        d.ellipse((x,y,x+300,y+80),fill=WHITE); d.ellipse((x+70,y-45,x+240,y+50),fill=WHITE)
    # temple chedi (right) parallax
    ox=-t*4%1; cx=860
    d.rectangle((cx-190,1000,cx+190,1200),fill=(250,240,210),outline=K,width=5)
    for k,(w,h) in enumerate(((150,150),(110,150),(70,150))):
        y=1000-(k+1)*150+150; d.polygon([(cx-w-40,y),(cx+w+40,y),(cx+w,y-130),(cx-w,y-130)],fill=(255,205,60),outline=K)
    d.polygon([(cx-30,520),(cx+30,520),(cx,380)],fill=(255,205,60),outline=K)
    d.rectangle((cx-8,330,cx+8,400),fill=K)
    # grass
    d.rectangle((0,1200,W,H),fill=(110,185,95)); d.line((0,1200,W,1200),fill=K,width=6)
    for x in range(0,W,90): d.polygon([(x,1200),(x+30,1160),(x+60,1200)],fill=(90,165,80))
    # bunting
    d.line((0,200,W,260),fill=K,width=4)
    cols=((255,90,90),(255,210,60),(70,190,120),(80,150,255),(255,140,200))
    for i in range(12):
        x=i*95+20; y=200+x*60/W+math.sin(t*3+i)*3
        d.polygon([(x,y),(x+70,y+6),(x+34,y+90+math.sin(t*4+i)*6)],fill=cols[i%5],outline=K)
def tree(fr,t):
    d=ImageDraw.Draw(fr)
    d.polygon([(40,1210),(150,1210),(120,640),(70,640)],fill=(135,90,55),outline=K)
    for dx,dy,r in((95,560,190),(-20,640,150),(230,640,150),(95,430,150)):
        d.ellipse((dx-r+math.sin(t*1.3)*4,dy-r,dx+r+math.sin(t*1.3)*4,dy+r),fill=(65,150,80),outline=(30,90,50),width=4)
def mat_table(fr,y=1400):
    d=ImageDraw.Draw(fr)
    d.rounded_rectangle((30,y,W-30,y+80),radius=16,fill=(210,160,90),outline=K,width=6)
    for x in range(60,W-30,60): d.line((x,y+6,x,y+74),fill=(160,110,55),width=3)
    d.rectangle((60,y+80,W-60,y+230),fill=(150,100,55),outline=K,width=6)
def nest(fr,cx,cy,s,t,mood="smile",rot=0):
    S=int(420*s); im=Image.new("RGBA",(S,S),(0,0,0,0)); g=ImageDraw.Draw(im); c=S//2
    g.ellipse((c-170*s,c+30*s,c+170*s,c+150*s),fill=(70,170,110),outline=K,width=max(2,int(5*s)))
    for k in range(5):
        r=(150-k*22)*s; yy=c+30*s-k*34*s
        g.ellipse((c-r,yy-60*s,c+r,yy+60*s),fill=(255,252,240),outline=(190,180,150),width=max(2,int(4*s)))
        g.arc((c-r*0.7,yy-40*s,c+r*0.7,yy+40*s),200,340,fill=(210,200,170),width=max(2,int(3*s)))
    eyes(g,c,c-90*s,s*0.95,t,gap=40,off=0.6,r=16); mouth(g,c,c-48*s,s*0.9,mood,t)
    for sx in (-1,1): g.ellipse((c+sx*86*s-12*s,c-66*s,c+sx*86*s+12*s,c-46*s),fill=(250,160,160))
    im=im.rotate(rot,resample=Image.BICUBIC); paste_c(fr,im,cx,cy)
def granny(d,cx,gy,s,t,mood="smile",press=False):
    bob=math.sin(t*2.5)*2*s; gy+=bob; sk=(238,196,160); k=K
    for sx in (-1,1):
        d.rounded_rectangle((cx+sx*28*s-18*s,gy-80*s,cx+sx*28*s+18*s,gy-8*s),radius=int(8*s),fill=(120,60,90),outline=k,width=max(2,int(4*s)))
        d.ellipse((cx+sx*28*s-27*s,gy-24*s,cx+sx*28*s+31*s,gy+4*s),fill=(70,50,45),outline=k,width=max(2,int(4*s)))
    for sx in (-1,1):
        sh=(cx+sx*66*s,gy-190*s)
        if mood=="laugh": a=math.radians((-60 if sx>0 else -120)+math.sin(t*12)*10)
        elif press: a=math.radians(65+math.sin(t*7+(0 if sx>0 else 2))*18)
        else: a=math.radians(80 if sx>0 else 100)
        e=(sh[0]+math.cos(a)*100*s,sh[1]+math.sin(a)*100*s)
        d.line((*sh,*e),fill=(90,170,120),width=int(32*s)); d.ellipse((e[0]-18*s,e[1]-18*s,e[0]+18*s,e[1]+18*s),fill=sk,outline=k,width=max(2,int(3*s)))
    d.rounded_rectangle((cx-72*s,gy-218*s,cx+72*s,gy-68*s),radius=int(30*s),fill=(90,170,120),outline=k,width=max(2,int(4*s)))
    d.polygon([(cx-30*s,gy-218*s),(cx+30*s,gy-218*s),(cx,gy-170*s)],fill=(255,255,255),outline=k)
    hy=gy-305*s
    d.ellipse((cx-92*s,hy-92*s,cx+92*s,hy+84*s),fill=sk,outline=k,width=max(2,int(4*s)))
    d.pieslice((cx-94*s,hy-98*s,cx+94*s,hy+10*s),180,360,fill=(240,240,245),outline=k)
    d.ellipse((cx-34*s,hy-150*s,cx+34*s,hy-90*s),fill=(240,240,245),outline=k,width=max(2,int(3*s)))
    eyes(d,cx,hy-6*s,s,t,gap=38,shock=False,off=1.3,r=14); brows(d,cx,hy-46*s,s,"smile")
    for sx in (-1,1):
        d.ellipse((cx+sx*38*s-26*s,hy-32*s,cx+sx*38*s+26*s,hy+20*s),outline=(120,70,30),width=max(2,int(4*s)))
        d.ellipse((cx+sx*62*s-14*s,hy+14*s,cx+sx*62*s+14*s,hy+34*s),fill=(250,160,150))
    d.line((cx-12*s,hy-6*s,cx+12*s,hy-6*s),fill=(120,70,30),width=max(2,int(3*s)))
    if mood=="laugh":
        o=int(abs(math.sin(t*14))*10*s); d.chord((cx-38*s,hy+36*s,cx+38*s,hy+78*s+o),0,180,fill=(120,20,35),outline=k,width=max(2,int(4*s)))
    else: d.arc((cx-32*s,hy+30*s,cx+32*s,hy+66*s),15,165,fill=k,width=max(3,int(6*s)))
def presser(fr,cx,cy,s,t,go=True):
    d=ImageDraw.Draw(fr)
    d.rounded_rectangle((cx-90*s,cy-170*s,cx+90*s,cy),radius=int(16*s),fill=(190,130,70),outline=K,width=5)
    d.rectangle((cx-70*s,cy-10*s,cx+70*s,cy+8*s),fill=(150,100,50),outline=K)
    if go:
        for k in range(7):
            x=cx-56*s+k*19*s; ln=(60+((t*90+k*37)%110))*s
            d.line((x,cy+8*s,x+math.sin(t*3+k)*5*s,cy+8*s+ln),fill=(255,252,240),width=max(3,int(7*s)))
    d.rectangle((cx-14*s,cy-240*s,cx+14*s,cy-170*s),fill=(150,100,50),outline=K)
def pot(fr,cx,cy,s,t):
    d=ImageDraw.Draw(fr)
    d.rectangle((cx-250*s,cy+160*s,cx+250*s,cy+230*s),fill=(70,60,60),outline=K,width=5)
    for k in range(7):
        fl=int(math.sin(t*12+k)*16)*s; x=cx-190*s+k*63*s
        d.polygon([(x-24*s,cy+230*s),(x+24*s,cy+230*s),(x,cy+150*s-fl)],fill=(255,150,30) if k%2 else YEL)
    d.rounded_rectangle((cx-240*s,cy-120*s,cx+240*s,cy+170*s),radius=int(60*s),fill=(175,175,185),outline=K,width=6)
    d.ellipse((cx-250*s,cy-170*s,cx+250*s,cy-70*s),fill=(215,215,225),outline=K,width=6)
    d.ellipse((cx-215*s,cy-155*s,cx+215*s,cy-85*s),fill=(130,200,230))
    for k in range(9):
        ph=(t*1.2+k*0.31)%1; x=cx-170*s+k*42*s
        d.ellipse((x-12*s,cy-135*s-ph*30*s,x+12*s,cy-111*s-ph*30*s),fill=(220,245,255),outline=(90,160,200))
    steam(d,cx,cy-160*s,t,4,1.2*s)
scenes=[(0,5.1),(5.1,9.9),(9.9,14.0),(14.0,18.6),(18.6,26.7),(26.7,30.6),(30.6,32.1),(32.1,35.5),(35.5,39.55)]
SUBS=[(0, 0.63, 'น้องอ้นครับ!'), (1.0, 3.3, 'รู้ไหม ขนมจีนที่เรากินกันทุกวัน'), (3.3, 5.0, 'ไม่ได้มาจากเมืองจีนนะ!'), (5.34, 7.05, 'วันนี้ไปงานบุญที่วัด'), (7.39, 9.8, 'เห็นยายนั่งโรยเส้นขนมจีนใต้ต้นไม้'), (10.14, 11.4, 'น้องอ้นเลยถามว่า'), (11.43, 12.1, 'ยายครับ'), (12.19, 13.8, 'ขนมจีนมาจากเมืองจีนใช่ไหม?'), (14.18, 16.1, 'ยายหัวเราะใหญ่เลย'), (16.38, 17.2, 'แล้วบอกว่า'), (17.28, 18.4, 'ไม่ใช่จ้ะหลาน!'), (18.73, 19.6, 'ความจริงคือ'), (19.73, 22.2, 'เชื่อกันว่าเพี้ยนมาจากภาษามอญ'), (22.54, 24.1, 'คำว่า คนอมจิน'), (24.4, 26.55, 'แปลว่า เส้นแป้งที่ทำให้สุกแล้ว'), (26.97, 30.5, 'คนไทยฟังแล้ว ก็เลยกลายเป็น ขนมจีน!'), (30.75, 31.9, 'น้องอ้นอึ้งไปเลย!'), (32.28, 35.4, 'ชื่อว่าจีน แต่ไม่ได้มาจากจีนซะงั้น!'), (35.67, 36.7, 'ชอบคลิปแบบนี้'), (36.7, 39.4, 'กดติดตาม บ่าวอ้น อินดี้ ไว้เลยครับ!')]
def subtitle(d,t):
    for a,b,s in SUBS:
        if a<=t<b:
            size=66; f=font(size)
            while d.textlength(s,font=f)>960: size-=2; f=font(size)
            w=d.textlength(s,font=f)
            d.rounded_rectangle(((W-w)/2-30,1630,(W+w)/2+30,1630+size+50),radius=24,fill=(0,0,0))
            d.text(((W-w)/2,1645),s,font=f,fill=WHITE,stroke_width=4,stroke_fill=(0,0,0)); return
def tag(d):
    f=font(40); s="บ่าวอ้น อินดี้"; w=d.textlength(s,font=f)
    d.rounded_rectangle((W-w-90,40,W-30,108),radius=30,fill=(0,0,0)); d.text((W-w-60,48),s,font=f,fill=YEL)
def stamp(fr,cx,cy,txt,sz,t,lt,start,col=TEAL,rot=-5):
    p=pop(lt,start)
    if p<=0: return
    w=900; h=sz+120; st=Image.new("RGBA",(w,h),(0,0,0,0)); g=ImageDraw.Draw(st)
    g.rounded_rectangle((8,8,w-8,h-8),radius=h//2,fill=col,outline=WHITE,width=12)
    fit(g,40,txt,sz,fill=WHITE,stroke=8,sc=(10,60,70),cx=w/2,maxw=w-120)
    st=st.rotate(rot+math.sin(t*3)*2,resample=Image.BICUBIC).resize((int(w*p),int(h*p))); paste_c(fr,st,cx,cy)
def render(i,t,lt):
    fr=Image.new("RGB",(W,H)); z=1.0; fx=.5; fy=.5
    if i==0:
        fair(fr,t); tree(fr,t); d=ImageDraw.Draw(fr)
        mat_table(fr)
        q=pop(lt,0.9); nest(fr,820,1260-abs(math.sin(lt*4))*30*(1 if lt>1.2 else 0),0.95*q if q else 0.01,t,"smile" if lt<3.5 else "shock",rot=math.sin(t*4)*5)
        sl=min(1,lt/0.5); x=-220+(330+220)*(1-(1-sl)**3)
        aon(d,x,1500,1.5,t,"smile" if lt<3.3 else "shock",arm=(-50 if 1.0<lt<3.3 else None),look=1)
        stamp(fr,540,500,"ขนมจีน",190,t,lt,1.6)
        if lt>3.6:
            sh=math.sin(lt*30)*5 if lt<4.6 else 0
            stamp(fr,540+sh,760,"มาจากจีน?!",150,t,lt,3.6,col=ORG,rot=4)
        z=1+0.05*lt/(scenes[0][1]-scenes[0][0])
    elif i==1:
        fair(fr,t); tree(fr,t); d=ImageDraw.Draw(fr)
        granny(d,780,1500,1.4,t,"smile",press=True); mat_table(fr); presser(fr,560,1400,1.1,t)
        sl=min(1,lt/0.6); x=-200+(250+200)*(1-(1-sl)**3); aon(d,x,1500,1.4,t,"smile",look=1)
        popfit(d,300,"งานบุญที่วัด",130,0.2,lt,fill=YEL,stroke=12,sc=(10,70,80))
        if lt>2.2: popfit(d,470,"ยายโรยเส้น!",110,2.3,lt,fill=WHITE,stroke=10,sc=(10,70,80))
        z=1+0.06*lt/(scenes[1][1]-scenes[1][0]); fx=0.65
    elif i==2:
        fair(fr,t); tree(fr,t); d=ImageDraw.Draw(fr)
        granny(d,790,1500,1.4,t,"smile"); aon(d,300,1500,1.4,t,"think" if lt>0.6 else "smile",arm=(-60 if lt>0.6 else None),look=1); mat_table(fr); presser(fr,600,1400,1.0,t,go=False); d=ImageDraw.Draw(fr)
        if lt>1.4: bubble(fr,380,700,680,200,"ยายครับ!",84,scale=pop(lt,1.4),tail=(-1,1))
        if lt>2.3: bubble(fr,540,930,900,200,"ขนมจีน มาจากเมืองจีนใช่ไหม?",62,fill=(255,245,200),scale=pop(lt,2.3),tail=(-1,1))
        z=1+0.04*lt/(scenes[2][1]-scenes[2][0])
    elif i==3:
        burst(fr,540,900,t,(255,225,130),(255,185,70)); d=ImageDraw.Draw(fr)
        s=pop(lt,0.0,0.3) or 0.01
        granny(d,540,1520,2.0*min(s,1.05),t,"laugh"); d=ImageDraw.Draw(fr)
        popfit(d,230,"ฮ่าๆๆ",200,0.3,lt,fill=WHITE,stroke=14,sc=(150,60,10))
        if lt>3.2: popfit(d,500,"ไม่ใช่จ้ะหลาน!",120,3.25,lt,fill=RED,stroke=12,sc=WHITE)
        z=1+0.10*lt/(scenes[3][1]-scenes[3][0])
    elif i==4:
        fr.paste(grad((250,235,200),(240,190,120)),(0,0)); d=ImageDraw.Draw(fr)
        for k in range(10):
            x=(k*113+t*12)%W; d.ellipse((x-14,200+(k*151)%700,x+14,228+(k*151)%700),fill=(255,250,235))
        popfit(d,200,"ภาษามอญ",130,0.0,lt,fill=(120,50,20),stroke=0)
        # scroll with Mon word
        p=pop(lt,0.6)
        if p>0:
            d.rounded_rectangle((540-420*p,360,540+420*p,600),radius=40,fill=(255,250,230),outline=K,width=6)
            if p>0.8: fit(d,400,"คนอมจิน",150,fill=(170,40,40),stroke=0,cx=540,maxw=760)
        if lt>3.9:
            pot(fr,540,930,0.95,t); d=ImageDraw.Draw(fr)
            popfit(d,660,"แป้ง = สุกแล้ว",90,4.2,lt,fill=(20,80,100),stroke=0,maxw=900)
        aon(d,200,1600,0.95,t,"smile",look=1)
        if True: granny(d,880,1600,0.95,t,"smile"); d=ImageDraw.Draw(fr)
        z=1+0.04*lt/(scenes[4][1]-scenes[4][0])
    elif i==5:
        fr.paste(grad((255,150,90),(255,215,120)),(0,0)); d=ImageDraw.Draw(fr)
        for k in range(12):
            a=t*0.6+k; d.ellipse((540+math.cos(a)*420-10,900+math.sin(a)*380-10,540+math.cos(a)*420+10,900+math.sin(a)*380+10),fill=(255,255,255))
        aon(d,300,1520,1.4,t,"smile",look=1); granny(d,800,1520,1.4,t,"smile"); d=ImageDraw.Draw(fr)
        popfit(d,260,"คนไทยฟังแล้ว...",110,0.0,lt,fill=WHITE,stroke=10,sc=(120,50,10))
        if lt>0.5: popfit(d,430,"คนอมจิน",140,0.6,lt,fill=(170,40,40),stroke=10,sc=WHITE)
        if lt>1.8:
            q=min(1,(lt-1.8)/0.3); d.polygon([(490,600),(590,600),(590,600+50*q),(640,600+50*q),(540,600+130*q),(440,600+50*q),(490,600+50*q)],fill=RED,outline=K)
        if lt>1.8: popfit(d,690,"ขนมจีน",190,2.3,lt,fill=YEL,stroke=14,sc=(150,50,10))
        z=1+0.04*lt/(scenes[5][1]-scenes[5][0])
    elif i==6:
        burst(fr,540,900,t,(120,200,200),(70,160,170)); d=ImageDraw.Draw(fr)
        s=pop(lt,0.0,0.3) or 0.01
        aon(d,540,1520,2.0*min(s,1.05),t,"shock",look=0); d=ImageDraw.Draw(fr)
        popfit(d,230,"!!",220,0.3,lt,fill=WHITE,stroke=14,sc=(10,80,90))
        popfit(d,520,"น้องอ้นอึ้ง",130,0.6,lt,fill=YEL,stroke=12,sc=(10,80,90))
        z=1+0.10*lt/(scenes[6][1]-scenes[6][0])
    elif i==7:
        fair(fr,t); tree(fr,t); d=ImageDraw.Draw(fr)
        aon(d,300,1500,1.45,t,"laugh"); granny(d,800,1500,1.45,t,"laugh"); mat_table(fr)
        nest(fr,545,1210,0.8,t,"laugh",rot=math.sin(t*5)*6); d=ImageDraw.Draw(fr)
        if lt>0.4: popfit(d,330,"ชื่อว่า จีน",140,0.4,lt,fill=WHITE,stroke=12,sc=(10,80,90))
        if lt>1.6: popfit(d,500,"แต่ไม่ได้มาจากจีน!",110,1.7,lt,fill=YEL,stroke=12,sc=(10,80,90))
        z=1+0.04*lt/(scenes[7][1]-scenes[7][0])
    else:
        burst(fr,540,800,t,(255,170,80),(255,215,110),n=20); d=ImageDraw.Draw(fr)
        aon(d,300,1520,1.45,t,"laugh"); nest(fr,800,1230,1.0,t,"laugh",rot=math.sin(t*6)*7); d=ImageDraw.Draw(fr)
        if lt<1.0: popfit(d,330,"ชอบคลิปแบบนี้?",120,0.0,lt,fill=WHITE,stroke=12,sc=(150,60,10))
        else:
            p=pop(lt,1.0); sc=max(0.05,min(p,1.1)); bw,bh=int(760*sc),int(190*sc)
            d.rounded_rectangle((540-bw//2,520-bh//2,540+bw//2,520+bh//2),radius=bh//2,fill=WHITE,outline=K,width=6)
            f=font(int(92*sc)); w=d.textlength("กดติดตาม",font=f); d.text((540-w/2,520-int(66*sc)),"กดติดตาม",font=f,fill=RED)
            fit(d,660,"บ่าวอ้น อินดี้",100,fill=YEL,stroke=10,sc=(150,60,10))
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
        pts=[(0,4.0),(4,1.0),(4,5.0),(5,2.5),(8,2.0),(8,3.5)]
        for n,(i,lt) in enumerate(pts):
            a,b=scenes[i]; render(i,a+lt,lt).save(f"{B}/cs{n}.jpg",quality=80)
        sys.exit()
    with Pool(min(os.cpu_count(),len(scenes))) as pl: parts=pl.map(do_scene,range(len(scenes)))
    with open(f"{B}/dlist.txt","w") as f:
        for x in parts: f.write(f"file '{x}'\n")
    subprocess.run(["ffmpeg","-y","-loglevel","error","-f","concat","-safe","0","-i",f"{B}/dlist.txt","-i",AUDIO,
        "-map","0:v","-map","1:a","-c:v","copy","-c:a","aac","-b:a","160k","-shortest","-movflags","+faststart",OUT],check=True)
