"""Render episode 01 of "Count with Pip": a 1080x1920 animated counting video
with burned-in English captions, a music-only track and a voiced track.

Usage: python3 render_pip_ep01.py <font.ttf> <output_dir>
Needs: Pillow, numpy, ffmpeg, espeak-ng (voice track only).
"""
import math
import os
import random
import subprocess
import sys
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFont

FONT_PATH, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)

W, H, S, FPS = 1080, 1920, 2, 30          # final size, supersample factor, fps
DUR = 47.0
SR = 44100

BALLOONS = [  # (word, colour name, rgb)
    ("ONE", "red", (235, 64, 72)),
    ("TWO", "blue", (52, 132, 235)),
    ("THREE", "green", (60, 186, 98)),
    ("FOUR", "yellow", (250, 200, 40)),
    ("FIVE", "purple", (150, 90, 220)),
]
SLOTS = [(200, 640), (370, 520), (540, 470), (710, 520), (880, 640)]
PIP = (540, 1080)
SEG0, SEG = 4.0, 6.0                       # first balloon segment start, length
COUNT_T, YAY_T, BYE_T = 34.0, 40.0, 41.2
COUNT_TIMES = [35.8 + 0.8 * k for k in range(5)]


def font(size, weight=b"Bold"):
    f = ImageFont.truetype(FONT_PATH, size * S)
    f.set_variation_by_name(weight)
    return f


F_TITLE, F_BIG, F_CAP, F_SMALL = font(110), font(150), font(84), font(52, b"SemiBold")


def sc(*v):
    return [x * S for x in v]


def ease_pop(p):
    """0..1 -> scale with a little overshoot."""
    if p <= 0:
        return 0.0
    if p >= 1:
        return 1.0
    return 1 + 2.2 * (p - 1) ** 3 + 1.2 * (p - 1) ** 2


# ---------- static background ----------
def make_background():
    bg = Image.new("RGB", (W * S, H * S))
    top, bot = np.array([120, 200, 255]), np.array([210, 240, 255])
    grad = (top + (bot - top) * np.linspace(0, 1, H * S)[:, None]).astype(np.uint8)
    bg = Image.fromarray(np.repeat(grad[:, None, :], W * S, axis=1))
    d = ImageDraw.Draw(bg)
    d.ellipse(sc(-300, 1300, 700, 1900), fill=(120, 205, 110))
    d.ellipse(sc(400, 1250, 1400, 1950), fill=(100, 190, 95))
    d.rectangle(sc(0, 1560, W, H), fill=(95, 180, 90))
    rnd = random.Random(3)
    for _ in range(40):  # little flowers
        x, y = rnd.randint(20, W - 20), rnd.randint(1600, H - 30)
        c = rnd.choice([(255, 255, 255), (255, 170, 200), (255, 230, 90)])
        for a in range(5):
            dx, dy = 10 * math.cos(a * 1.256), 10 * math.sin(a * 1.256)
            d.ellipse(sc(x + dx - 8, y + dy - 8, x + dx + 8, y + dy + 8), fill=c)
        d.ellipse(sc(x - 6, y - 6, x + 6, y + 6), fill=(255, 200, 40))
    return bg


BG = make_background()


def cloud(d, x, y, k=1.0):
    for dx, dy, r in [(0, 0, 60), (60, -25, 70), (125, 0, 55), (60, 20, 55)]:
        d.ellipse(sc(x + dx * k - r * k, y + dy * k - r * k, x + dx * k + r * k, y + dy * k + r * k),
                  fill=(255, 255, 255))


def sun(d, t):
    cx, cy = 900, 230
    for i in range(12):
        a = i * math.pi / 6 + t * 0.4
        d.line(sc(cx + 95 * math.cos(a), cy + 95 * math.sin(a), cx + 135 * math.cos(a), cy + 135 * math.sin(a)),
               fill=(255, 205, 60), width=14 * S)
    d.ellipse(sc(cx - 80, cy - 80, cx + 80, cy + 80), fill=(255, 215, 70))


def balloon(d, x, y, col, k, anchor):
    if k <= 0:
        return
    rx, ry = 70 * k, 88 * k
    # string (gentle curve to Pip's wing)
    ax, ay = anchor
    pts = []
    for i in range(21):
        u = i / 20
        pts.append(((x + (ax - x) * u + 18 * math.sin(u * math.pi) * k) * S, ((y + ry) + (ay - y - ry) * u) * S))
    d.line(pts, fill=(90, 90, 110), width=3 * S)
    d.polygon(sc(x, y + ry - 4, x - 12 * k, y + ry + 16 * k, x + 12 * k, y + ry + 16 * k), fill=col)
    d.ellipse(sc(x - rx, y - ry, x + rx, y + ry), fill=col)
    d.ellipse(sc(x - rx * 0.55, y - ry * 0.65, x - rx * 0.15, y - ry * 0.15), fill=tuple(min(255, c + 80) for c in col))


def pip(d, x, y, t, wave_amt, blink):
    r = 165
    d.ellipse(sc(x - 75, y + r - 25, x - 15, y + r + 15), fill=(255, 150, 40))   # feet
    d.ellipse(sc(x + 15, y + r - 25, x + 75, y + r + 15), fill=(255, 150, 40))
    d.ellipse(sc(x - r, y - r, x + r, y + r), fill=(255, 214, 60))               # body
    d.ellipse(sc(x - r + 25, y - r + 15, x - 40, y - 60), fill=(255, 232, 130))  # shine
    d.polygon(sc(x - 20, y - r + 5, x, y - r - 45, x + 8, y - r + 5), fill=(255, 190, 40))  # tuft
    # left wing (still) and right wing (waves)
    d.ellipse(sc(x - r - 35, y - 10, x - r + 45, y + 90), fill=(245, 190, 40))
    a = -0.3 - wave_amt * (0.6 + 0.4 * math.sin(t * 12))
    wx, wy = x + r - 5, y + 30
    pts = []
    for i in range(24):
        th = i / 24 * 2 * math.pi
        px, py = 50 * math.cos(th) + 35, 38 * math.sin(th)
        pts.append(((wx + px * math.cos(a) - py * math.sin(a)) * S, (wy + px * math.sin(a) + py * math.cos(a)) * S))
    d.polygon(pts, fill=(245, 190, 40))
    # eyes
    for ex in (x - 58, x + 58):
        if blink:
            d.line(sc(ex - 22, y - 35, ex + 22, y - 35), fill=(40, 30, 30), width=8 * S)
        else:
            d.ellipse(sc(ex - 26, y - 65, ex + 26, y - 5), fill=(40, 30, 30))
            d.ellipse(sc(ex - 12, y - 55, ex + 4, y - 39), fill=(255, 255, 255))
    d.ellipse(sc(x - 120, y + 5, x - 75, y + 40), fill=(255, 150, 150))       # cheeks
    d.ellipse(sc(x + 75, y + 5, x + 120, y + 40), fill=(255, 150, 150))
    d.polygon(sc(x - 28, y + 5, x + 28, y + 5, x, y + 45), fill=(255, 130, 30))  # beak


def outlined_text(d, cx, cy, text, f, fill, stroke=(40, 40, 70), sw=8):
    d.text((cx * S, cy * S), text, font=f, fill=fill, anchor="mm", stroke_width=sw * S, stroke_fill=stroke)


def caption_box(d, l1, l1col, l2):
    d.rounded_rectangle(sc(60, 1320, 1020, 1545), radius=50 * S, fill=(255, 255, 255), outline=(40, 40, 70),
                        width=6 * S)
    if l1:
        outlined_text(d, 540, 1390, l1, F_CAP, l1col, sw=5)
        outlined_text(d, 540, 1485, l2, F_SMALL, (40, 40, 70), sw=0)
    else:
        outlined_text(d, 540, 1432, l2, F_CAP, (40, 40, 70), sw=0)


def frame(t):
    img = BG.copy()
    d = ImageDraw.Draw(img)
    sun(d, t)
    cloud(d, (t * 25) % 1400 - 250, 300)
    cloud(d, (t * 15 + 700) % 1400 - 250, 420, 0.7)

    # Pip bounce / wave
    bounce = abs(math.sin(t * 4)) * 18
    wave_amt = 1.0 if t < 3.5 or t > BYE_T else 0.0
    if YAY_T <= t < BYE_T:
        bounce = abs(math.sin(t * 9)) * 60
        wave_amt = 1.0
    px, py = PIP[0], PIP[1] - bounce
    anchor = (px + 185, py + 15)

    # balloons
    fly = max(0.0, t - (BYE_T + 0.6)) * 330
    for i, (_, _, col) in enumerate(BALLOONS):
        appear = SEG0 + SEG * i + 0.5
        k = ease_pop((t - appear) / 0.45)
        if COUNT_T + 1.8 <= t < YAY_T:
            ct = COUNT_TIMES[i]
            k *= 1 + 0.25 * max(0.0, 1 - abs(t - ct - 0.15) / 0.3)
        bx, by = SLOTS[i]
        bx += 10 * math.sin(t * 2 + i)
        by += 6 * math.sin(t * 2.6 + i) - fly
        balloon(d, bx, by, col, k, (anchor[0], anchor[1] - fly * 0.0) if fly == 0 else (bx, by + 400))

    blink = (t % 3.3) < 0.12
    pip(d, px, py, t, wave_amt, blink)

    # confetti
    if YAY_T <= t < BYE_T + 2:
        rnd = random.Random(7)
        for _ in range(70):
            x0, sp = rnd.uniform(0, W), rnd.uniform(300, 700)
            y = -50 + (t - YAY_T) * sp
            c = rnd.choice([b[2] for b in BALLOONS])
            x = x0 + 30 * math.sin(t * 3 + x0)
            d.rectangle(sc(x - 10, y - 6, x + 10, y + 6), fill=c)

    # title + captions
    if t < SEG0:
        outlined_text(d, 540, 230, "Count with Pip!", F_TITLE, (255, 255, 255), stroke=(235, 64, 72), sw=10)
        caption_box(d, None, None, "Hi friends! I'm Pip!")
    elif t < COUNT_T:
        i = int((t - SEG0) // SEG)
        word, cname, col = BALLOONS[i]
        if t - (SEG0 + SEG * i) >= 0.5:
            outlined_text(d, 540, 230, str(i + 1), F_BIG, col, stroke=(255, 255, 255), sw=10)
            caption_box(d, f"{i + 1}  {word}", col, f"A {cname} balloon!")
        else:
            caption_box(d, None, None, "What comes next?")
    elif t < COUNT_TIMES[0]:
        caption_box(d, None, None, "Let's count together!")
    elif t < YAY_T:
        n = sum(1 for ct in COUNT_TIMES if t >= ct)
        word, _, col = BALLOONS[n - 1]
        outlined_text(d, 540, 230, str(n), F_BIG, col, stroke=(255, 255, 255), sw=10)
        caption_box(d, word, col, ", ".join(w.capitalize() for w, _, _ in BALLOONS[:n]))
    elif t < BYE_T:
        outlined_text(d, 540, 230, "YAY!", F_BIG, (255, 255, 255), stroke=(150, 90, 220), sw=10)
        caption_box(d, None, None, "Yay! Five balloons!")
    else:
        caption_box(d, None, None, "Bye bye! See you soon!")
    return img.resize((W, H), Image.LANCZOS)


# ---------- audio ----------
def tone(freq, dur, vol, kind="pluck"):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    w = np.sin(2 * np.pi * freq * tt) + 0.3 * np.sin(4 * np.pi * freq * tt)
    env = np.exp(-tt * (6 if kind == "pluck" else 2))
    env[: min(200, n)] *= np.linspace(0, 1, min(200, n))
    return w * env * vol


def music():
    out = np.zeros(int(DUR * SR) + SR)
    beat = 60 / 112
    chords = [[60, 64, 67], [67, 71, 74], [69, 72, 76], [65, 69, 72]]   # C G Am F
    melody = [72, 74, 76, 79, 76, 74, 72, 67, 74, 76, 77, 76, 74, 72, 71, 67]
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    step, i = beat / 2, 0
    t = 0.0
    while t < DUR:
        bar = int(t / (beat * 4)) % 4
        ch = chords[bar]
        s = int(t * SR)
        note = ch[i % 3] - 12 if i % 2 == 0 else ch[(i // 2) % 3]
        seg = tone(hz(note), 0.4, 0.10)
        out[s:s + len(seg)] += seg
        if i % 2 == 0:
            m = tone(hz(melody[(i // 2) % len(melody)]), 0.35, 0.07)
            out[s:s + len(m)] += m
        if i % 8 == 0:
            b = tone(hz(ch[0] - 24), 0.9, 0.12, "pad")
            out[s:s + len(b)] += b
        t += step
        i += 1
    return out


def pop():
    n = int(0.18 * SR)
    tt = np.arange(n) / SR
    f = 900 * np.exp(-tt * 18) + 200
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.5 + np.random.RandomState(1).randn(n) * 0.15) * np.exp(-tt * 25)


def chime():
    return sum(tone(440 * 2 ** ((m - 69) / 12), 1.2, 0.12, "pad") for m in (72, 76, 79, 84))


def speak(text, path):
    subprocess.run(["espeak-ng", "-v", "en-us+f3", "-s", "135", "-p", "70", "-w", path, text], check=True)
    with wave.open(path) as wf:
        sr, raw = wf.getframerate(), wf.readframes(wf.getnframes())
    x = np.frombuffer(raw, dtype=np.int16).astype(float) / 32768
    return np.interp(np.arange(int(len(x) * SR / sr)) * sr / SR, np.arange(len(x)), x)


def add(buf, clip, t, vol=1.0):
    s = int(t * SR)
    e = min(len(buf), s + len(clip))
    buf[s:e] += clip[: e - s] * vol


VOICE = [(0.6, "Hi friends! I'm Pip! Let's count balloons!")]
for i, (word, cname, _) in enumerate(BALLOONS):
    VOICE.append((SEG0 + SEG * i + 0.9, f"{word.capitalize()}! A {cname} balloon!"))
VOICE.append((COUNT_T + 0.2, "Let's count together!"))
VOICE += [(ct, w.capitalize()) for ct, (w, _, _) in zip(COUNT_TIMES, BALLOONS)]
VOICE += [(YAY_T + 0.1, "Yay!"), (BYE_T + 0.3, "Bye bye, friends! See you soon!")]


def build_audio():
    base = music()
    for i in range(5):
        add(base, pop(), SEG0 + SEG * i + 0.5)
    add(base, chime(), YAY_T)
    voice = np.zeros_like(base)
    tmp = os.path.join(OUT, "_v.wav")
    for t, text in VOICE:
        add(voice, speak(text, tmp), t, 0.9)
    os.remove(tmp)
    n = int(DUR * SR)
    fade = np.ones(n)
    fade[-SR:] = np.linspace(1, 0, SR)
    for name, mix in [("music", base[:n]), ("voice", (base[:n] * 0.6 + voice[:n]))]:
        mix = mix * fade
        mix = np.int16(np.clip(mix / max(1e-9, np.abs(mix).max()) * 0.9, -1, 1) * 32767)
        with wave.open(os.path.join(OUT, f"_audio_{name}.wav"), "w") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(SR)
            wf.writeframes(mix.tobytes())


def srt():
    def ts(x):
        ms = int(round(x * 1000))
        return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"
    lines = []
    for k, (t, text) in enumerate(VOICE):
        end = VOICE[k + 1][0] - 0.05 if k + 1 < len(VOICE) else DUR
        lines.append(f"{k + 1}\n{ts(t)} --> {ts(min(end, t + 4))}\n{text}\n")
    with open(os.path.join(OUT, "Pip_EP01_Count_Balloons.en.srt"), "w") as f:
        f.write("\n".join(lines))


def render_video():
    silent = os.path.join(OUT, "_video.mp4")
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium",
                          "-crf", "20", "-pix_fmt", "yuv420p", silent], stdin=subprocess.PIPE)
    for f in range(int(DUR * FPS)):
        p.stdin.write(frame(f / FPS).tobytes())
    p.stdin.close()
    p.wait()
    for name, label in [("voice", "Voice"), ("music", "MusicOnly")]:
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", silent, "-i",
                        os.path.join(OUT, f"_audio_{name}.wav"), "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
                        "-shortest", "-movflags", "+faststart",
                        os.path.join(OUT, f"Pip_EP01_Count_Balloons_{label}.mp4")], check=True)
    for x in ("_video.mp4", "_audio_voice.wav", "_audio_music.wav"):
        os.remove(os.path.join(OUT, x))


def thumbnails():
    f = frame(38.0)
    f.save(os.path.join(OUT, "Pip_EP01_cover_9x16.png"))
    # 16:9 YouTube thumbnail
    th = Image.new("RGB", (1280, 720), (255, 236, 150))
    crop = f.crop((0, 380, 1080, 1300)).resize((900, 767))
    th.paste(crop, (380, -20))
    d = ImageDraw.Draw(th)
    big = ImageFont.truetype(FONT_PATH, 118)
    big.set_variation_by_name(b"Bold")
    mid = ImageFont.truetype(FONT_PATH, 78)
    mid.set_variation_by_name(b"Bold")
    d.text((200, 230), "COUNT", font=big, fill=(255, 255, 255), anchor="mm", stroke_width=12,
           stroke_fill=(235, 64, 72))
    d.text((200, 400), "1 - 5", font=big, fill=(250, 200, 40), anchor="mm", stroke_width=12,
           stroke_fill=(40, 40, 70))
    d.text((200, 560), "Balloons!", font=mid, fill=(255, 255, 255), anchor="mm", stroke_width=8,
           stroke_fill=(150, 90, 220))
    th.save(os.path.join(OUT, "Pip_EP01_thumbnail_16x9.png"))


if __name__ == "__main__":
    build_audio()
    srt()
    thumbnails()
    render_video()
    print("done")
