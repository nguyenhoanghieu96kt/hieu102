"""Episode 02: "Pip's Farm Friends" - animal sounds in English.
Usage: python3 render_pip_ep02.py <font.ttf> <output_dir> [preview]
"""
import math
import os
import sys

from PIL import ImageDraw

import pip_common as pc
from pip_common import INK, S, ellipse, sc

FONT, OUT = sys.argv[1], sys.argv[2]
FT = pc.Fonts(FONT)
NAME = "Pip_EP02_Farm_Friends"
DUR, SEG0, SEG = 46.0, 4.0, 6.0
RECAP, BYE = 34.0, 40.5
ANIMAL_XY, PIP_XY = (420, 720), (800, 1120)


def rot_ellipse(cx, cy, rx, ry, a, n=28):
    pts = []
    for i in range(n):
        th = i / n * 2 * math.pi
        x, y = rx * math.cos(th), ry * math.sin(th)
        pts += [(cx + x * math.cos(a) - y * math.sin(a)) * S, (cy + x * math.sin(a) + y * math.cos(a)) * S]
    return pts


def eyes(d, cx, cy, k, dx=55, dy=-30, blink=False, white=False):
    for ex in (cx - dx * k, cx + dx * k):
        if white:
            ellipse(d, ex, cy + dy * k, 30 * k, 32 * k, (255, 255, 255))
        if blink:
            d.line(sc(ex - 20 * k, cy + dy * k, ex + 20 * k, cy + dy * k), fill=(40, 30, 30), width=int(7 * S * k))
        else:
            ellipse(d, ex, cy + dy * k, 22 * k, 26 * k, (40, 30, 30))
            ellipse(d, ex - 7 * k, cy + (dy - 9) * k, 7 * k, 7 * k, (255, 255, 255))


def cow(d, x, y, k, blink):
    o = dict(outline=INK, width=5)
    d.polygon(sc(x - 95 * k, y - 110 * k, x - 130 * k, y - 175 * k, x - 65 * k, y - 125 * k), fill=(250, 235, 190), outline=INK)
    d.polygon(sc(x + 95 * k, y - 110 * k, x + 130 * k, y - 175 * k, x + 65 * k, y - 125 * k), fill=(250, 235, 190), outline=INK)
    d.polygon(rot_ellipse(x - 165 * k, y - 60 * k, 60 * k, 28 * k, 0.4), fill=(235, 235, 240), outline=INK)
    d.polygon(rot_ellipse(x + 165 * k, y - 60 * k, 60 * k, 28 * k, -0.4), fill=(235, 235, 240), outline=INK)
    ellipse(d, x, y, 150 * k, 145 * k, (255, 255, 255), **o)
    ellipse(d, x - 70 * k, y - 80 * k, 50 * k, 40 * k, (50, 45, 55))
    ellipse(d, x + 95 * k, y - 10 * k, 30 * k, 38 * k, (50, 45, 55))
    eyes(d, x, y, k, dy=-25, blink=blink)
    ellipse(d, x, y + 85 * k, 115 * k, 62 * k, (255, 175, 185), **o)
    ellipse(d, x - 40 * k, y + 85 * k, 14 * k, 18 * k, (190, 90, 110))
    ellipse(d, x + 40 * k, y + 85 * k, 14 * k, 18 * k, (190, 90, 110))


def duck(d, x, y, k, blink):
    o = dict(outline=INK, width=5)
    ellipse(d, x, y, 145 * k, 140 * k, (255, 255, 255), **o)
    ellipse(d, x - 10 * k, y - 150 * k, 25 * k, 35 * k, (255, 255, 255), **o)
    eyes(d, x, y, k, dy=-35, blink=blink)
    ellipse(d, x, y + 60 * k, 105 * k, 42 * k, (255, 150, 40), **o)
    d.line(sc(x - 80 * k, y + 60 * k, x + 80 * k, y + 60 * k), fill=(210, 110, 30), width=4 * S)
    ellipse(d, x - 95 * k, y + 5 * k, 22 * k, 16 * k, (255, 170, 170))
    ellipse(d, x + 95 * k, y + 5 * k, 22 * k, 16 * k, (255, 170, 170))


def pig(d, x, y, k, blink):
    o = dict(outline=INK, width=5)
    for s in (-1, 1):
        d.polygon(sc(x + s * 70 * k, y - 120 * k, x + s * 150 * k, y - 170 * k, x + s * 135 * k, y - 60 * k),
                  fill=(240, 140, 160), outline=INK)
    ellipse(d, x, y, 150 * k, 140 * k, (255, 180, 195), **o)
    eyes(d, x, y, k, dy=-40, blink=blink)
    ellipse(d, x, y + 45 * k, 70 * k, 50 * k, (240, 130, 155), **o)
    ellipse(d, x - 24 * k, y + 45 * k, 12 * k, 18 * k, (150, 60, 80))
    ellipse(d, x + 24 * k, y + 45 * k, 12 * k, 18 * k, (150, 60, 80))
    ellipse(d, x - 110 * k, y + 30 * k, 22 * k, 15 * k, (255, 130, 150))
    ellipse(d, x + 110 * k, y + 30 * k, 22 * k, 15 * k, (255, 130, 150))


def sheep(d, x, y, k, blink):
    for i in range(12):
        a = i / 12 * 2 * math.pi
        ellipse(d, x + 140 * k * math.cos(a), y + 130 * k * math.sin(a) - 10 * k, 55 * k, 55 * k,
                (250, 250, 250), outline=INK, width=4)
    ellipse(d, x, y - 10 * k, 140 * k, 130 * k, (250, 250, 250))
    d.polygon(rot_ellipse(x - 120 * k, y - 5 * k, 50 * k, 22 * k, 0.3), fill=(90, 80, 95), outline=INK)
    d.polygon(rot_ellipse(x + 120 * k, y - 5 * k, 50 * k, 22 * k, -0.3), fill=(90, 80, 95), outline=INK)
    ellipse(d, x, y + 15 * k, 92 * k, 112 * k, (90, 80, 95), outline=INK, width=5)
    for dx in (-45, 0, 45):
        ellipse(d, x + dx * k, y - 95 * k, 42 * k, 38 * k, (250, 250, 250))
    eyes(d, x, y, k, dx=38, dy=0, blink=blink, white=True)
    d.arc(sc(x - 30 * k, y + 40 * k, x + 30 * k, y + 85 * k), 20, 160, fill=(255, 255, 255), width=5 * S)


def dog(d, x, y, k, blink):
    o = dict(outline=INK, width=5)
    for s in (-1, 1):
        d.polygon(rot_ellipse(x + s * 135 * k, y + 10 * k, 45 * k, 100 * k, s * 0.25), fill=(140, 85, 50), outline=INK)
    ellipse(d, x, y, 140 * k, 140 * k, (210, 150, 95), **o)
    ellipse(d, x + 55 * k, y - 35 * k, 45 * k, 45 * k, (255, 230, 200))
    eyes(d, x, y, k, dy=-35, blink=blink)
    ellipse(d, x, y + 65 * k, 80 * k, 55 * k, (255, 230, 200), **o)
    ellipse(d, x, y + 40 * k, 26 * k, 18 * k, (40, 30, 30))
    ellipse(d, x, y + 105 * k, 18 * k, 22 * k, (255, 120, 140), **o)


ANIMALS = [  # name, sound, draw, caption colour
    ("COW", "Moo", cow, (60, 60, 80)),
    ("DUCK", "Quack", duck, (255, 140, 30)),
    ("PIG", "Oink", pig, (235, 90, 130)),
    ("SHEEP", "Baa", sheep, (120, 110, 130)),
    ("DOG", "Woof", dog, (160, 95, 50)),
]


def barn(d):
    x0, y0 = 70, 1010
    d.polygon(sc(x0 - 20, y0 + 90, x0 + 150, y0 - 40, x0 + 320, y0 + 90), fill=(170, 40, 45), outline=INK)
    d.rectangle(sc(x0, y0 + 90, x0 + 300, y0 + 340), fill=(205, 55, 60), outline=INK, width=5 * S)
    d.rectangle(sc(x0 + 95, y0 + 170, x0 + 205, y0 + 340), fill=(255, 255, 255), outline=INK, width=4 * S)
    d.line(sc(x0 + 95, y0 + 170, x0 + 205, y0 + 340), fill=(205, 55, 60), width=8 * S)
    d.line(sc(x0 + 205, y0 + 170, x0 + 95, y0 + 340), fill=(205, 55, 60), width=8 * S)
    for fx in range(420, 1080, 90):  # fence
        d.rectangle(sc(fx, 1170, fx + 24, 1300), fill=(255, 245, 225), outline=INK, width=3 * S)
    d.rectangle(sc(400, 1195, 1080, 1215), fill=(255, 245, 225), outline=INK, width=3 * S)
    d.rectangle(sc(400, 1245, 1080, 1265), fill=(255, 245, 225), outline=INK, width=3 * S)


BG = pc.sky_background(extra=barn, seed=5)


def frame(t):
    img = BG.copy()
    d = ImageDraw.Draw(img)
    pc.sky_motion(d, t)
    blink = (t % 3.1) < 0.12

    # Pip position: centre in intro, side during episode
    u = min(1.0, max(0.0, (t - 3.6) / 0.5))
    px = 540 + (PIP_XY[0] - 540) * u
    py = 1080 + (PIP_XY[1] - 1080) * u - abs(math.sin(t * 4)) * 15
    pk = 1.0 - 0.25 * u
    wave = 1.0 if t < 3.6 or t > BYE else 0.0

    if t < SEG0:
        pc.outlined_text(d, 540, 230, "Pip's Farm!", FT.title, (255, 255, 255), stroke=(205, 55, 60), sw=10)
        pc.caption_box(d, FT, None, None, "Let's visit the farm!")
    elif t < RECAP:
        i = int((t - SEG0) // SEG)
        name, sound, draw, col = ANIMALS[i]
        lt = t - (SEG0 + SEG * i)
        x = ANIMAL_XY[0]
        if lt < 0.6:
            x = -250 + (ANIMAL_XY[0] + 250) * (1 - (1 - lt / 0.6) ** 3)
        elif lt > SEG - 0.5:
            x = ANIMAL_XY[0] + (lt - (SEG - 0.5)) / 0.5 * 900
        bob = math.sin(t * 6) * 10 if 1.0 < lt < SEG - 0.5 else 0
        draw(d, x, ANIMAL_XY[1] + bob, 1.0, blink)
        bk = pc.ease_pop((lt - 1.0) / 0.35) if lt < SEG - 0.5 else 0
        pc.speech_bubble(d, FT, 760, 470, sound + "!", bk)
        pc.outlined_text(d, 540, 230, sound.upper() + "!", FT.big, col, stroke=(255, 255, 255), sw=10)
        if lt < 2.6:
            pc.caption_box(d, FT, None, None, f"Who says {sound.lower()}?")
        else:
            pc.caption_box(d, FT, name, col, f"The {name.lower()} says {sound.lower()}!")
    elif t < BYE:
        lt = t - RECAP
        n = min(5, max(0, int((lt - 0.4) / 0.9) + 1))
        for j, (name, sound, draw, col) in enumerate(ANIMALS):
            ax = 140 + j * 200
            hop = abs(math.sin(t * 8 + j)) * 25 if j < n else 0
            draw(d, ax, 640 - hop + (j % 2) * 90, 0.48, blink)
        if n:
            name, sound, _, col = ANIMALS[n - 1]
            pc.outlined_text(d, 540, 230, sound.upper() + "!", FT.big, col, stroke=(255, 255, 255), sw=10)
            pc.caption_box(d, FT, name, col, " ".join(a[1] + "!" for a in ANIMALS[:n]))
        else:
            pc.caption_box(d, FT, None, None, "All together now!")
    else:
        for j, (_, _, draw, _) in enumerate(ANIMALS):
            draw(d, 140 + j * 200, 640 + (j % 2) * 90 - abs(math.sin(t * 8 + j)) * 25, 0.48, blink)
        pc.confetti(d, t, BYE)
        pc.outlined_text(d, 540, 230, "Bye bye!", FT.title, (255, 255, 255), stroke=(205, 55, 60), sw=10)
        pc.caption_box(d, FT, None, None, "See you on the farm!")

    pc.pip(d, px, py, t, wave, blink, k=pk)
    return img.resize((pc.W, pc.H), pc.Image.LANCZOS)


VOICE = [(0.5, "Hi friends! I'm Pip! Let's visit the farm!")]
for i, (name, sound, _, _) in enumerate(ANIMALS):
    s0 = SEG0 + SEG * i
    VOICE += [(s0 + 0.9, f"{sound}! {sound}! Who says {sound.lower()}?"),
              (s0 + 2.9, f"The {name.lower()} says {sound.lower()}!")]
VOICE.append((RECAP + 0.1, "All together now!"))
VOICE += [(RECAP + 1.3 + 0.9 * j, a[1] + "!") for j, a in enumerate(ANIMALS)]
VOICE.append((BYE + 0.3, "Bye bye, friends! See you on the farm!"))

SFX = [(SEG0 + SEG * i, pc.whoosh()) for i in range(5)] + [(SEG0 + SEG * i + 1.0, pc.pop()) for i in range(5)]
SFX.append((BYE, pc.chime()))

if __name__ == "__main__":
    if len(sys.argv) > 3:
        os.makedirs(OUT, exist_ok=True)
        ims = [frame(t) for t in (1.0, 5.5, 8.5, 26.0, 38.0, 43.0)]
        sheet = pc.Image.new("RGB", (1080 * 6, 1920))
        for i, im in enumerate(ims):
            sheet.paste(im, (1080 * i, 0))
        sheet.resize((1080 * 3, 960)).save(os.path.join(OUT, "preview.png"))
        sys.exit()
    os.makedirs(OUT, exist_ok=True)
    cover = frame(38.9)
    cover.save(os.path.join(OUT, f"{NAME.split('_Farm')[0]}_cover_9x16.png"))
    pc.thumbnail(FT, frame(9.0), os.path.join(OUT, "Pip_EP02_thumbnail_16x9.png"),
                 [("MOO!", 130, (255, 255, 255), (60, 60, 80), 200),
                  ("Farm", 110, (255, 255, 255), (205, 55, 60), 380),
                  ("Animals!", 78, (250, 200, 40), INK, 540)],
                 panel=(200, 240, 190), crop=(0, 300, 1080, 1220))
    pc.build(OUT, NAME, DUR, frame, VOICE, SFX, music_kw=dict(bpm=118))
    print("done")
