"""Shared drawing, audio and encoding helpers for "Count with Pip" episodes.

Each episode script defines frame(t) and a VOICE list, then calls build().
Needs: Pillow, numpy, ffmpeg, espeak-ng.
"""
import math
import os
import random
import subprocess
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, S, FPS, SR = 1080, 1920, 2, 30, 44100
INK = (40, 40, 70)
RAINBOW = [(235, 64, 72), (255, 150, 40), (250, 200, 40), (60, 186, 98), (52, 132, 235), (150, 90, 220)]


class Fonts:
    def __init__(self, path):
        self.path = path
        self.title, self.big, self.cap, self.small = (self.make(110), self.make(150), self.make(84),
                                                      self.make(52, b"SemiBold"))

    def make(self, size, weight=b"Bold", scale=S):
        f = ImageFont.truetype(self.path, size * scale)
        f.set_variation_by_name(weight)
        return f


def sc(*v):
    return [x * S for x in v]


def ease_pop(p):
    if p <= 0:
        return 0.0
    if p >= 1:
        return 1.0
    return 1 + 2.2 * (p - 1) ** 3 + 1.2 * (p - 1) ** 2


def lighter(c, k=80):
    return tuple(min(255, x + k) for x in c)


def ellipse(d, cx, cy, rx, ry, fill, outline=None, width=0):
    d.ellipse(sc(cx - rx, cy - ry, cx + rx, cy + ry), fill=fill, outline=outline, width=width * S)


def sky_background(top=(120, 200, 255), bot=(210, 240, 255), grass=((120, 205, 110), (100, 190, 95), (95, 180, 90)),
                   seed=3, extra=None):
    top, bot = np.array(top), np.array(bot)
    grad = (top + (bot - top) * np.linspace(0, 1, H * S)[:, None]).astype(np.uint8)
    bg = Image.fromarray(np.repeat(grad[:, None, :], W * S, axis=1))
    d = ImageDraw.Draw(bg)
    if extra:
        extra(d)
    d.ellipse(sc(-300, 1300, 700, 1900), fill=grass[0])
    d.ellipse(sc(400, 1250, 1400, 1950), fill=grass[1])
    d.rectangle(sc(0, 1560, W, H), fill=grass[2])
    rnd = random.Random(seed)
    for _ in range(40):
        x, y = rnd.randint(20, W - 20), rnd.randint(1600, H - 30)
        c = rnd.choice([(255, 255, 255), (255, 170, 200), (255, 230, 90)])
        for a in range(5):
            dx, dy = 10 * math.cos(a * 1.256), 10 * math.sin(a * 1.256)
            d.ellipse(sc(x + dx - 8, y + dy - 8, x + dx + 8, y + dy + 8), fill=c)
        d.ellipse(sc(x - 6, y - 6, x + 6, y + 6), fill=(255, 200, 40))
    return bg


def cloud(d, x, y, k=1.0):
    for dx, dy, r in [(0, 0, 60), (60, -25, 70), (125, 0, 55), (60, 20, 55)]:
        ellipse(d, x + dx * k, y + dy * k, r * k, r * k, (255, 255, 255))


def sun(d, t, cx=900, cy=230):
    for i in range(12):
        a = i * math.pi / 6 + t * 0.4
        d.line(sc(cx + 95 * math.cos(a), cy + 95 * math.sin(a), cx + 135 * math.cos(a), cy + 135 * math.sin(a)),
               fill=(255, 205, 60), width=14 * S)
    ellipse(d, cx, cy, 80, 80, (255, 215, 70))


def sky_motion(d, t):
    sun(d, t)
    cloud(d, (t * 25) % 1400 - 250, 300)
    cloud(d, (t * 15 + 700) % 1400 - 250, 420, 0.7)


def pip(d, x, y, t, wave_amt=0.0, blink=False, k=1.0):
    """Pip the chick. k scales the character around (x, y)."""
    def P(*v):  # scale points relative to centre
        return [((v[i] - x) * k + x) * S if i % 2 == 0 else ((v[i] - y) * k + y) * S for i in range(len(v))]
    r = 165
    d.ellipse(P(x - 75, y + r - 25, x - 15, y + r + 15), fill=(255, 150, 40))
    d.ellipse(P(x + 15, y + r - 25, x + 75, y + r + 15), fill=(255, 150, 40))
    d.ellipse(P(x - r, y - r, x + r, y + r), fill=(255, 214, 60))
    d.ellipse(P(x - r + 25, y - r + 15, x - 40, y - 60), fill=(255, 232, 130))
    d.polygon(P(x - 20, y - r + 5, x, y - r - 45, x + 8, y - r + 5), fill=(255, 190, 40))
    d.ellipse(P(x - r - 35, y - 10, x - r + 45, y + 90), fill=(245, 190, 40))
    a = -0.3 - wave_amt * (0.6 + 0.4 * math.sin(t * 12))
    wx, wy = x + r - 5, y + 30
    pts = []
    for i in range(24):
        th = i / 24 * 2 * math.pi
        px, py = 50 * math.cos(th) + 35, 38 * math.sin(th)
        pts += [wx + px * math.cos(a) - py * math.sin(a), wy + px * math.sin(a) + py * math.cos(a)]
    d.polygon(P(*pts), fill=(245, 190, 40))
    for ex in (x - 58, x + 58):
        if blink:
            d.line(P(ex - 22, y - 35, ex + 22, y - 35), fill=(40, 30, 30), width=int(8 * S * k))
        else:
            d.ellipse(P(ex - 26, y - 65, ex + 26, y - 5), fill=(40, 30, 30))
            d.ellipse(P(ex - 12, y - 55, ex + 4, y - 39), fill=(255, 255, 255))
    d.ellipse(P(x - 120, y + 5, x - 75, y + 40), fill=(255, 150, 150))
    d.ellipse(P(x + 75, y + 5, x + 120, y + 40), fill=(255, 150, 150))
    d.polygon(P(x - 28, y + 5, x + 28, y + 5, x, y + 45), fill=(255, 130, 30))


def outlined_text(d, cx, cy, text, f, fill, stroke=INK, sw=8):
    d.text((cx * S, cy * S), text, font=f, fill=fill, anchor="mm", stroke_width=sw * S, stroke_fill=stroke)


def caption_box(d, fonts, l1, l1col, l2):
    d.rounded_rectangle(sc(60, 1320, 1020, 1545), radius=50 * S, fill=(255, 255, 255), outline=INK, width=6 * S)
    if l1:
        outlined_text(d, 540, 1390, l1, fonts.cap, l1col, sw=5)
        outlined_text(d, 540, 1485, l2, fonts.small, INK, sw=0)
    else:
        outlined_text(d, 540, 1432, l2, fonts.cap, INK, sw=0)


def speech_bubble(d, fonts, x, y, text, k=1.0, col=(255, 255, 255)):
    if k <= 0:
        return
    w, h = 300 * k, 150 * k
    d.polygon(sc(x - 30 * k, y + h / 2 - 10, x + 20 * k, y + h / 2 - 10, x - 50 * k, y + h / 2 + 60 * k),
              fill=col, outline=INK)
    d.rounded_rectangle(sc(x - w / 2, y - h / 2, x + w / 2, y + h / 2), radius=60 * k * S, fill=col, outline=INK,
                        width=6 * S)
    f = fonts.make(max(10, int(80 * k)))
    outlined_text(d, x, y, text, f, INK, sw=0)


def confetti(d, t, t0, colors=RAINBOW, n=70):
    rnd = random.Random(7)
    for _ in range(n):
        x0, sp = rnd.uniform(0, W), rnd.uniform(300, 700)
        y = -50 + (t - t0) * sp
        x = x0 + 30 * math.sin(t * 3 + x0)
        d.rectangle(sc(x - 10, y - 6, x + 10, y + 6), fill=rnd.choice(colors))


# ---------------- audio ----------------
def hz(m):
    return 440 * 2 ** ((m - 69) / 12)


def tone(freq, dur, vol, kind="pluck"):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    w = np.sin(2 * np.pi * freq * tt) + 0.3 * np.sin(4 * np.pi * freq * tt)
    env = np.exp(-tt * (6 if kind == "pluck" else 2))
    env[: min(200, n)] *= np.linspace(0, 1, min(200, n))
    return w * env * vol


def music(dur, bpm=112, chords=None, melody=None):
    out = np.zeros(int(dur * SR) + SR)
    beat = 60 / bpm
    chords = chords or [[60, 64, 67], [67, 71, 74], [69, 72, 76], [65, 69, 72]]
    melody = melody or [72, 74, 76, 79, 76, 74, 72, 67, 74, 76, 77, 76, 74, 72, 71, 67]
    t, i = 0.0, 0
    while t < dur:
        ch = chords[int(t / (beat * 4)) % len(chords)]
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
        t += beat / 2
        i += 1
    return out


def pop():
    n = int(0.18 * SR)
    tt = np.arange(n) / SR
    f = 900 * np.exp(-tt * 18) + 200
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.5 + np.random.RandomState(1).randn(n) * 0.15) * np.exp(-tt * 25)


def whoosh():
    n = int(0.45 * SR)
    tt = np.arange(n) / SR
    noise = np.random.RandomState(2).randn(n)
    env = np.sin(np.pi * tt / tt[-1]) ** 2
    return np.convolve(noise, np.ones(30) / 30, "same") * env * 0.6


def chime():
    return sum(tone(hz(m), 1.2, 0.12, "pad") for m in (72, 76, 79, 84))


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


def _write_wav(path, mix):
    mix = np.int16(np.clip(mix / max(1e-9, np.abs(mix).max()) * 0.9, -1, 1) * 32767)
    with wave.open(path, "w") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(mix.tobytes())


def _srt(path, voice, dur):
    def ts(x):
        ms = int(round(x * 1000))
        return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"
    lines = []
    for k, (t, text) in enumerate(voice):
        end = voice[k + 1][0] - 0.05 if k + 1 < len(voice) else dur
        lines.append(f"{k + 1}\n{ts(t)} --> {ts(min(end, t + 4))}\n{text}\n")
    with open(path, "w") as f:
        f.write("\n".join(lines))


def build(out_dir, name, dur, frame, voice, sfx, music_kw=None):
    """Render <name>_Voice.mp4, <name>_MusicOnly.mp4 and <name>.en.srt into out_dir.
    sfx: list of (time, clip)."""
    os.makedirs(out_dir, exist_ok=True)
    base = music(dur, **(music_kw or {}))
    for t, clip in sfx:
        add(base, clip, t)
    vo = np.zeros_like(base)
    tmp = os.path.join(out_dir, "_v.wav")
    for t, text in voice:
        add(vo, speak(text, tmp), t, 0.9)
    os.remove(tmp)
    n = int(dur * SR)
    fade = np.ones(n)
    fade[-SR:] = np.linspace(1, 0, SR)
    _write_wav(os.path.join(out_dir, "_a_music.wav"), base[:n] * fade)
    _write_wav(os.path.join(out_dir, "_a_voice.wav"), (base[:n] * 0.6 + vo[:n]) * fade)
    _srt(os.path.join(out_dir, f"{name}.en.srt"), voice, dur)

    silent = os.path.join(out_dir, "_video.mp4")
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium",
                          "-crf", "20", "-pix_fmt", "yuv420p", silent], stdin=subprocess.PIPE)
    for f in range(int(dur * FPS)):
        p.stdin.write(frame(f / FPS).tobytes())
    p.stdin.close()
    p.wait()
    for a, label in [("voice", "Voice"), ("music", "MusicOnly")]:
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", silent, "-i",
                        os.path.join(out_dir, f"_a_{a}.wav"), "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
                        "-shortest", "-movflags", "+faststart", os.path.join(out_dir, f"{name}_{label}.mp4")],
                       check=True)
    for x in ("_video.mp4", "_a_voice.wav", "_a_music.wav"):
        os.remove(os.path.join(out_dir, x))


def thumbnail(fonts, cover, out_path, lines, panel=(255, 236, 150), crop=(0, 380, 1080, 1300)):
    """lines: list of (text, size, fill, stroke, y)."""
    th = Image.new("RGB", (1280, 720), panel)
    th.paste(cover.crop(crop).resize((900, int(900 * (crop[3] - crop[1]) / (crop[2] - crop[0])))), (380, -20))
    d = ImageDraw.Draw(th)
    for text, size, fill, stroke, y in lines:
        f = fonts.make(size, scale=1)
        d.text((200, y), text, font=f, fill=fill, anchor="mm", stroke_width=max(6, size // 12), stroke_fill=stroke)
    th.save(out_path)
