import math, subprocess, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import template_make as T
from template_make import font, text_c, grad, bubble, pop, W, H, FPS, YEL, NAVY, RED, WHITE, GRN

OUT = sys.argv[1]
BUILD = "/home/claude/build"
scenes = [(0, 5.0), (5.0, 9.1), (9.1, 13.8), (13.8, 18.7), (18.7, 23.3), (23.3, 27.3), (27.3, 30.6)]
TITLE = "ประวัติเรือหางยาว"

SUBS = [(0.0, 0.9, "รู้ไหมครับ"), (0.9, 3.1, "เรือหางยาวที่วิ่งในคลองบ้านเรา"), (3.1, 5.0, "ใช้เครื่องยนต์รถยนต์!"),
        (5.0, 7.1, "เรือหางยาวเป็นเรือของไทยเรา"), (7.1, 9.1, "มีมาตั้งแต่หลายสิบปีก่อน"),
        (9.1, 12.1, "ช่างเอาเครื่องรถยนต์มือสอง หรือเครื่องรถบรรทุก"), (12.1, 13.8, "มาติดตั้งบนเรือได้เลย"),
        (13.8, 16.7, "แกนใบพัดยาวหลายเมตร ยื่นไปท้ายเรือ"), (16.7, 18.7, "จึงเรียกว่า หางยาว"),
        (18.7, 21.0, "คนขับแค่ขยับเครื่องทั้งชุดไปมา"), (21.0, 23.3, "ก็เลี้ยวเรือได้ ไม่ต้องมีหางเสือ"),
        (23.3, 26.0, "ถ้าน้ำตื้น ก็ยกใบพัดขึ้นพ้นน้ำได้"), (26.0, 27.3, "สะดวกมากครับ"),
        (27.3, 30.6, "กดติดตาม บ่าวอ้น อินดี้ ไว้เลยครับ!")]

def subtitle(d, t):
    for a, b, s in SUBS:
        if a <= t < b:
            size = 66; f = font(size)
            while d.textlength(s, font=f) > 960: size -= 2; f = font(size)
            w = d.textlength(s, font=f)
            d.rounded_rectangle(((W - w) / 2 - 30, 1630, (W + w) / 2 + 30, 1630 + size + 50), radius=24, fill=(0, 0, 0, 170))
            d.text(((W - w) / 2, 1645), s, font=f, fill=WHITE, stroke_width=4, stroke_fill=(0, 0, 0))
            return

def header(d):
    d.rounded_rectangle((60, 70, W - 60, 190), radius=40, fill=NAVY)
    text_c(d, 92, TITLE, 64, fill=YEL, stroke=0)
    f = font(42); s = "บ่าวอ้น อินดี้"; w = d.textlength(s, font=f)
    d.text((W - w - 50, H - 110), s, font=f, fill=WHITE, stroke_width=4, stroke_fill=(0, 0, 0))

def water(d, t, top, bottom=1920, col=(30, 120, 190)):
    pts = [(x, top + 8 * math.sin(x * 0.02 + t * 3)) for x in range(0, W + 21, 20)]
    d.polygon(pts + [(W, bottom), (0, bottom)], fill=col)
    d.line(pts, fill=(170, 220, 250), width=6)

def boat(d, ox, oy, t, ang=-30, L=260, prop=True):
    oy = oy + 5 * math.sin(t * 3)
    P = (ox + 620, oy + 65)
    a = math.radians(ang)
    E = (P[0] + L * math.cos(a), P[1] - L * math.sin(a))
    # canopy
    for x in (150, 450): d.rectangle((ox + x, oy - 70, ox + x + 14, oy + 55), fill=(60, 40, 20))
    d.rounded_rectangle((ox + 100, oy - 100, ox + 520, oy - 62), radius=14, fill=(30, 140, 80))
    # hull
    d.polygon([(ox, oy + 45), (ox + 70, oy + 115), (ox + 560, oy + 115), (ox + 610, oy + 75), (ox + 610, oy + 45)], fill=(200, 50, 50), outline=(0, 0, 0))
    d.line((ox + 20, oy + 62, ox + 600, oy + 62), fill=YEL, width=10)
    # engine
    d.rectangle((ox + 565, oy - 15, ox + 650, oy + 60), fill=(70, 75, 85), outline=(0, 0, 0), width=4)
    d.rectangle((ox + 600, oy - 55, ox + 616, oy - 15), fill=(40, 40, 40))
    # shaft
    d.line((P, E), fill=(150, 150, 160), width=16)
    d.line((P, E), fill=(220, 220, 230), width=6)
    if prop:
        sp = t * 14
        for k in (0, math.pi / 2 + 0.3):
            dx = 38 * math.cos(sp + k); dy = 38 * math.sin(sp + k)
            d.line((E[0] - dx * 0.4, E[1] - dy, E[0] + dx * 0.4, E[1] + dy), fill=(60, 60, 60), width=12)
    return P, E

def hills(d):
    for x, h in [(0, 160), (300, 220), (650, 180), (900, 240)]:
        d.ellipse((x - 150, 1000 - h, x + 350, 1100 + h), fill=(40, 120, 70))

def houses(d):
    for x in (80, 380, 720):
        d.rectangle((x, 760, x + 200, 900), fill=(150, 100, 60), outline=(0, 0, 0), width=4)
        d.polygon([(x - 20, 760), (x + 100, 660), (x + 220, 760)], fill=(120, 40, 40), outline=(0, 0, 0))
        for px in (x + 20, x + 170): d.rectangle((px, 900, px + 12, 1000), fill=(90, 60, 30))
        d.rectangle((x + 80, 800, x + 120, 900), fill=(40, 25, 10))

def engine_icon(d, cx, cy, t):
    d.rounded_rectangle((cx - 300, cy - 60, cx + 300, cy + 200), radius=30, fill=(80, 85, 100), outline=(0, 0, 0), width=6)
    for k in range(4):
        x = cx - 240 + k * 150
        lift = int(40 * math.sin(t * 9 + k * 1.6))
        d.rounded_rectangle((x, cy - 150 - lift, x + 100, cy - 60), radius=14, fill=(200, 200, 215), outline=(0, 0, 0), width=5)
    d.ellipse((cx + 180, cy + 20, cx + 300, cy + 140), fill=(30, 30, 40), outline=YEL, width=6)
    text_c(d, cy + 40, "เครื่องยนต์", 70, fill=WHITE, stroke=5)

def topboat(d, cx, cy, t):
    th = 0.35 * math.sin(t * 2.5 - 0.8); ph = 0.7 * math.sin(t * 2.5)
    def R(x, y, a=th):
        return (cx + x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a))
    hull = [(-340, 0), (-270, -60), (200, -60), (260, -38), (260, 38), (200, 60), (-270, 60)]
    # wake
    for k in range(5):
        a0 = R(300 + k * 90, -30 + 10 * k); a1 = R(380 + k * 90, -60 - 14 * k)
        d.line((a0, a1), fill=(200, 235, 255), width=6)
        b0 = R(300 + k * 90, 30 - 10 * k); b1 = R(380 + k * 90, 60 + 14 * k)
        d.line((b0, b1), fill=(200, 235, 255), width=6)
    d.polygon([R(*p) for p in hull], fill=(200, 50, 50), outline=(0, 0, 0))
    d.polygon([R(-200, -40), R(120, -40), R(120, 40), R(-200, 40)], fill=(30, 140, 80))
    d.rectangle([R(215, -30), R(275, 30)][0] + R(275, 30), fill=(70, 75, 85)) if False else None
    d.polygon([R(220, -28), R(280, -28), R(280, 28), R(220, 28)], fill=(70, 75, 85), outline=(0, 0, 0))
    pv = R(250, 0)
    ex = (pv[0] + 260 * math.cos(th + ph), pv[1] + 260 * math.sin(th + ph))
    d.line((pv, ex), fill=(230, 230, 240), width=14)
    d.ellipse((ex[0] - 22, ex[1] - 22, ex[0] + 22, ex[1] + 22), fill=YEL, outline=(0, 0, 0), width=4)

def render(i, t, lt):
    fr = BG[i].copy().convert("RGBA"); d = ImageDraw.Draw(fr)
    if i == 0:
        d.ellipse((90, 560, 250, 720), fill=(255, 235, 120))
        hills(d); water(d, t, 1000)
        text_c(d, 280, "เรือหางยาว", 160, fill=YEL)
        boat(d, 70, 880, t)
        if lt > 3.0: text_c(d, 480, "ใช้เครื่องรถยนต์?!", 100)
        bubble(fr, 900, 700, 100, "?", 140, RED, pop(lt, 3.2))
        d = ImageDraw.Draw(fr)
    elif i == 1:
        houses(d); water(d, t, 980)
        text_c(d, 300, "เรือของไทยเรา", 130, fill=YEL)
        if lt > 2.0: text_c(d, 480, "มาหลายสิบปีแล้ว", 100)
        boat(d, 60 + int(50 * math.sin(lt * 1.2)), 840, t)
    elif i == 2:
        text_c(d, 280, "เครื่องรถยนต์มือสอง", 100, fill=YEL)
        if lt > 1.6: text_c(d, 410, "เครื่องรถบรรทุกก็ได้", 90)
        engine_icon(d, 540, 760, t)
        if lt > 3.0:
            s = min(1, (lt - 3.0) / 0.4)
            d.polygon([(500, 1020), (580, 1020), (580, 1070 + int(30 * s)), (630, 1070 + int(30 * s)), (540, 1140 + int(30 * s)), (450, 1070 + int(30 * s)), (500, 1070 + int(30 * s))], fill=YEL, outline=(0, 0, 0))
        water(d, t, 1330)
        boat(d, 60, 1260, t)
    elif i == 3:
        water(d, t, 1130)
        text_c(d, 280, "แกนใบพัดยาว", 130, fill=YEL)
        text_c(d, 440, "หลายเมตร!", 130)
        P, E = boat(d, 60, 960, t)
        pulse = 14 + int(6 * math.sin(t * 8))
        d.line((P, E), fill=YEL, width=pulse)
        bubble(fr, 780, 1330, 120, "ยาว!", 80, RED, pop(lt, 1.0))
        d = ImageDraw.Draw(fr)
        if lt > 2.9: text_c(d, 600, "= หางยาว", 120, fill=YEL)
    elif i == 4:
        water(d, t, 0, 1920, col=(25, 105, 175))
        text_c(d, 280, "หมุนเครื่องทั้งชุด", 110, fill=YEL)
        if lt > 2.3: text_c(d, 430, "เลี้ยวได้เลย!", 120)
        topboat(d, 400, 1000, t)
    elif i == 5:
        text_c(d, 280, "น้ำตื้นก็ไม่ติด", 120, fill=YEL)
        if lt > 1.0: text_c(d, 440, "ยกใบพัดพ้นน้ำ", 100)
        u = max(0, min(1, (lt - 0.9) / 0.9))
        ang = -30 + 55 * u
        water(d, t, 1100)
        boat(d, 60, 930, t, ang=ang, prop=u < 0.5)
        d.polygon([(560, 1920), (640, 1180), (1080, 1150), (1080, 1920)], fill=(214, 184, 120), outline=(0, 0, 0))
        text_c(d, 1250, "น้ำตื้น", 60, fill=(90, 60, 20), stroke=0) if False else None
        bubble(fr, 880, 760, 100, "สบาย!", 56, GRN, pop(lt, 2.8))
        d = ImageDraw.Draw(fr)
    elif i == 6:
        text_c(d, 420, "ชอบคลิปแบบนี้?", 110, fill=YEL)
        s = pop(lt, 0.3)
        if s:
            bw, bh = int(760 * min(s, 1.1)), int(200 * min(s, 1.1))
            d.rounded_rectangle((540 - bw // 2, 800 - bh // 2, 540 + bw // 2, 800 + bh // 2), radius=bh // 2, fill=WHITE)
            f = font(int(96 * min(s, 1.1))); w = d.textlength("กดติดตาม", font=f)
            d.text((540 - w / 2, 800 - int(70 * min(s, 1.1))), "กดติดตาม", font=f, fill=RED)
        text_c(d, 1000, "บ่าวอ้น อินดี้", 130)
        water(d, t, 1440)
        boat(d, 60, 1330, t)
    header(d); subtitle(d, t)
    return fr.convert("RGB")

BG = [grad((120, 200, 255), (255, 235, 180)), grad((255, 190, 90), (240, 110, 70)), grad((30, 50, 110), (10, 20, 50)),
      grad((90, 170, 240), (200, 235, 255)), grad((25, 105, 175), (25, 105, 175)), grad((255, 210, 120), (255, 150, 80)),
      grad((220, 30, 40), (120, 10, 20))]

if __name__ == "__main__":
    mode = sys.argv[3] if len(sys.argv) > 3 else "video"
    if mode == "stills":
        for i, (a, b) in enumerate(scenes):
            lt = (b - a) * 0.8; render(i, a + lt, lt).save(f"{BUILD}/still{i}.jpg", quality=85)
        sys.exit()
    AUDIO = sys.argv[2]
    parts = []
    for i, (a, b) in enumerate(scenes):
        n = round((b - a) * FPS); tmp = f"{BUILD}/s{i}.tmp.mp4"; fin = f"{BUILD}/s{i}.mp4"
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
        for k in range(n):
            lt = k / FPS; p.stdin.write(render(i, a + lt, lt).tobytes())
        p.stdin.close(); assert p.wait() == 0; os.rename(tmp, fin); parts.append(fin)
    with open(f"{BUILD}/list.txt", "w") as f:
        for x in parts: f.write(f"file '{x}'\n")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{BUILD}/list.txt", "-i", AUDIO,
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", OUT], check=True)
