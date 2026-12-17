"""Episode 03: "Pip Finds Colors" - six colours in English, ending with a rainbow.
Usage: python3 render_pip_ep03.py <font.ttf> <output_dir> [preview]
"""
import math
import os
import sys

from PIL import ImageDraw

import pip_common as pc
from pip_common import INK, S, ellipse, sc

FONT, OUT = sys.argv[1], sys.argv[2]
FT = pc.Fonts(FONT)
NAME = "Pip_EP03_Find_Colors"
DUR, SEG0, SEG = 46.0, 4.0, 5.0
RECAP, BYE = 34.0, 41.0
OBJ_XY = (540, 640)


def leaf_poly(cx, cy, length, width, a):
    pts = []
    for i in range(30):
        u = i / 29
        pts.append((u * length, math.sin(u * math.pi) * width))
    for i in range(29, -1, -1):
        u = i / 29
        pts.append((u * length, -math.sin(u * math.pi) * width))
    out = []
    for x, y in pts:
        out += [(cx + x * math.cos(a) - y * math.sin(a)) * S, (cy + x * math.sin(a) + y * math.cos(a)) * S]
    return out


def face(d, x, y, k):
    for ex in (x - 35 * k, x + 35 * k):
        ellipse(d, ex, y, 12 * k, 15 * k, (40, 30, 30))
        ellipse(d, ex - 4 * k, y - 5 * k, 4 * k, 4 * k, (255, 255, 255))
    d.arc(sc(x - 22 * k, y + 5 * k, x + 22 * k, y + 35 * k), 20, 160, fill=(40, 30, 30), width=max(1, int(5 * S * k)))


def apple(d, x, y, k):
    c = (235, 64, 72)
    d.rectangle(sc(x - 8 * k, y - 175 * k, x + 8 * k, y - 110 * k), fill=(120, 80, 40))
    d.polygon(leaf_poly(x + 5 * k, y - 150 * k, 90 * k, 28 * k, -0.5), fill=(60, 186, 98), outline=INK)
    ellipse(d, x - 55 * k, y, 105 * k, 120 * k, c, outline=INK, width=5)
    ellipse(d, x + 55 * k, y, 105 * k, 120 * k, c, outline=INK, width=5)
    ellipse(d, x, y + 5 * k, 120 * k, 112 * k, c)
    ellipse(d, x - 80 * k, y - 50 * k, 22 * k, 35 * k, pc.lighter(c))
    face(d, x, y + 10 * k, k)


def orange(d, x, y, k):
    c = (255, 150, 40)
    ellipse(d, x, y, 145 * k, 140 * k, c, outline=INK, width=5)
    for a in range(10):
        ellipse(d, x + 95 * k * math.cos(a * 0.63), y + 90 * k * math.sin(a * 0.63), 5 * k, 5 * k, (235, 125, 30))
    d.polygon(leaf_poly(x, y - 135 * k, 80 * k, 25 * k, -0.4), fill=(60, 186, 98), outline=INK)
    ellipse(d, x - 75 * k, y - 60 * k, 22 * k, 32 * k, pc.lighter(c))
    face(d, x, y + 5 * k, k)


def star(d, x, y, k):
    pts = []
    for i in range(10):
        r = (165 if i % 2 == 0 else 72) * k
        a = -math.pi / 2 + i * math.pi / 5
        pts += [(x + r * math.cos(a)) * S, (y + 10 * k + r * math.sin(a)) * S]
    d.polygon(pts, fill=(250, 200, 40), outline=INK)
    face(d, x, y + 20 * k, k)


def leaf(d, x, y, k):
    d.polygon(leaf_poly(x - 170 * k, y + 60 * k, 340 * k, 115 * k, -0.35), fill=(60, 186, 98), outline=INK)
    d.line(sc(x - 170 * k, y + 60 * k, x + 150 * k, y - 55 * k), fill=(40, 140, 70), width=6 * S)
    for u in (0.3, 0.5, 0.7):
        bx, by = x - 170 * k + 320 * k * u, y + 60 * k - 115 * k * u
        d.line(sc(bx, by, bx + 30 * k, by - 55 * k), fill=(40, 140, 70), width=4 * S)
        d.line(sc(bx, by, bx + 50 * k, by + 35 * k), fill=(40, 140, 70), width=4 * S)


def fish(d, x, y, k):
    c = (52, 132, 235)
    d.polygon(sc(x + 100 * k, y, x + 190 * k, y - 80 * k, x + 190 * k, y + 80 * k), fill=pc.lighter(c, 40), outline=INK)
    ellipse(d, x - 20 * k, y, 140 * k, 95 * k, c, outline=INK, width=5)
    d.polygon(sc(x - 30 * k, y - 85 * k, x + 30 * k, y - 140 * k, x + 50 * k, y - 75 * k), fill=pc.lighter(c, 40), outline=INK)
    ellipse(d, x - 90 * k, y - 20 * k, 26 * k, 28 * k, (255, 255, 255), outline=INK, width=3)
    ellipse(d, x - 93 * k, y - 18 * k, 14 * k, 16 * k, (40, 30, 30))
    d.arc(sc(x - 140 * k, y + 5 * k, x - 100 * k, y + 40 * k), 300, 60, fill=(40, 30, 30), width=5 * S)
    for dx in (0, 40):
        d.arc(sc(x + dx * k - 20 * k, y - 40 * k, x + dx * k + 20 * k, y + 40 * k), 270, 90, fill=pc.lighter(c, 40),
              width=5 * S)


def grapes(d, x, y, k):
    c = (150, 90, 220)
    d.rectangle(sc(x - 6 * k, y - 175 * k, x + 6 * k, y - 120 * k), fill=(120, 80, 40))
    d.polygon(leaf_poly(x, y - 150 * k, 90 * k, 30 * k, -0.3), fill=(60, 186, 98), outline=INK)
    rows = [(-110, 4), (-30, 3), (50, 2), (125, 1)]
    for ry, n in rows:
        for j in range(n):
            gx = x + (j - (n - 1) / 2) * 72 * k
            ellipse(d, gx, y + ry * k, 40 * k, 40 * k, c, outline=INK, width=4)
            ellipse(d, gx - 12 * k, y + (ry - 12) * k, 8 * k, 10 * k, pc.lighter(c))


ITEMS = [  # colour word, object, draw, rgb
    ("RED", "apple", apple, (235, 64, 72)),
    ("ORANGE", "orange", orange, (255, 150, 40)),
    ("YELLOW", "star", star, (250, 200, 40)),
    ("GREEN", "leaf", leaf, (60, 186, 98)),
    ("BLUE", "fish", fish, (52, 132, 235)),
    ("PURPLE", "grapes", grapes, (150, 90, 220)),
]
GRID = [(230, 470), (540, 470), (850, 470), (230, 760), (540, 760), (850, 760)]


def article(word, obj):
    return "" if obj.endswith("s") else ("an " if word[0] in "AEIOU" else "a ")


BG = pc.sky_background(seed=9)


def rainbow(d, k):
    if k <= 0:
        return
    for j, c in enumerate(pc.RAINBOW):
        r = (600 - j * 45) * k
        d.arc(sc(540 - r, 1330 - r, 540 + r, 1330 + r), 180, 360, fill=c, width=45 * S)


def sparkle(d, x, y, r, c):
    d.polygon(sc(x, y - r, x + r * 0.25, y - r * 0.25, x + r, y, x + r * 0.25, y + r * 0.25, x, y + r,
                 x - r * 0.25, y + r * 0.25, x - r, y, x - r * 0.25, y - r * 0.25), fill=c)


def frame(t):
    img = BG.copy()
    d = ImageDraw.Draw(img)
    pc.sky_motion(d, t)
    blink = (t % 3.4) < 0.12
    wave = 1.0 if t < 3.6 or t > BYE else 0.0
    bounce = abs(math.sin(t * 4)) * 15
    if RECAP + 5.5 <= t < BYE:
        bounce, wave = abs(math.sin(t * 9)) * 50, 1.0

    if t < SEG0:
        pc.outlined_text(d, 540, 230, "Find Colors!", FT.title, (255, 255, 255), stroke=(150, 90, 220), sw=10)
        for j, c in enumerate(pc.RAINBOW):
            ellipse(d, 290 + j * 100, 400 + math.sin(t * 5 + j) * 15, 35, 35, c, outline=INK, width=4)
        pc.caption_box(d, FT, None, None, "Let's find colors!")
    elif t < RECAP:
        i = int((t - SEG0) // SEG)
        word, obj, draw, col = ITEMS[i]
        lt = t - (SEG0 + SEG * i)
        if lt < 0.6:
            pc.outlined_text(d, 540, 230, word, FT.big, col, stroke=(255, 255, 255), sw=10)
            pc.caption_box(d, FT, None, None, f"What is {word.lower()}?")
        else:
            k = pc.ease_pop((lt - 0.6) / 0.45)
            if lt > SEG - 0.35:
                k *= max(0.0, (SEG - lt) / 0.35)
            for j in range(6):
                a = j * math.pi / 3 + t * 1.5
                sparkle(d, OBJ_XY[0] + 230 * math.cos(a), OBJ_XY[1] + 210 * math.sin(a), 26 * k, pc.lighter(col, 60))
            draw(d, OBJ_XY[0], OBJ_XY[1] + math.sin(t * 3) * 10, k)
            pc.outlined_text(d, 540, 230, word, FT.big, col, stroke=(255, 255, 255), sw=10)
            if lt < 1.6:
                pc.caption_box(d, FT, None, None, f"What is {word.lower()}?")
            else:
                pc.caption_box(d, FT, word, col, f"{article(word, obj).capitalize()}{word.lower()} {obj}!")
    elif t < BYE:
        lt = t - RECAP
        n = min(6, max(0, int((lt - 0.6) / 0.8) + 1))
        if lt > 5.5:
            rainbow(d, pc.ease_pop((lt - 5.5) / 0.6))
        for j, (word, obj, draw, col) in enumerate(ITEMS):
            gx, gy = GRID[j]
            hop = abs(math.sin(t * 8 + j)) * 20 if j < n else 0
            draw(d, gx, gy - hop, 0.55 * (1.15 if j == n - 1 and lt < 5.5 else 1))
        if lt > 5.5:
            pc.outlined_text(d, 540, 230, "RAINBOW!", FT.title, (255, 255, 255), stroke=(150, 90, 220), sw=10)
            pc.caption_box(d, FT, None, None, "Yay! A rainbow!")
        elif n:
            word, _, _, col = ITEMS[n - 1]
            pc.outlined_text(d, 540, 230, word, FT.big, col, stroke=(255, 255, 255), sw=10)
            pc.caption_box(d, FT, word, col, ", ".join(w.capitalize() for w, _, _, _ in ITEMS[:n]))
        else:
            pc.caption_box(d, FT, None, None, "Say the colors!")
    else:
        rainbow(d, 1.0)
        for j, (_, _, draw, _) in enumerate(ITEMS):
            gx, gy = GRID[j]
            draw(d, gx, gy - abs(math.sin(t * 8 + j)) * 20, 0.55)
        pc.confetti(d, t, BYE)
        pc.outlined_text(d, 540, 230, "Bye bye!", FT.title, (255, 255, 255), stroke=(150, 90, 220), sw=10)
        pc.caption_box(d, FT, None, None, "See you soon!")

    pc.pip(d, 540, 1080 - bounce, t, wave, blink)
    return img.resize((pc.W, pc.H), pc.Image.LANCZOS)


VOICE = [(0.5, "Hi friends! I'm Pip! Let's find colors!")]
for i, (word, obj, _, _) in enumerate(ITEMS):
    s0 = SEG0 + SEG * i
    VOICE += [(s0 + 0.1, f"What is {word.lower()}?"),
              (s0 + 1.7, f"{word.capitalize()}! {article(word, obj).capitalize()}{word.lower()} {obj}!")]
VOICE.append((RECAP + 0.1, "Say the colors!"))
VOICE += [(RECAP + 1.0 + 0.8 * j, it[0].capitalize() + "!") for j, it in enumerate(ITEMS)]
VOICE.append((RECAP + 5.6, "Yay! A rainbow!"))
VOICE.append((BYE + 0.3, "Bye bye, friends! See you soon!"))

SFX = [(SEG0 + SEG * i + 0.6, pc.pop()) for i in range(6)] + [(RECAP + 5.5, pc.chime())]

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    if len(sys.argv) > 3:
        ims = [frame(t) for t in (1.0, 6.5, 16.5, 25.5, 37.0, 40.0)]
        sheet = pc.Image.new("RGB", (1080 * 6, 1920))
        for i, im in enumerate(ims):
            sheet.paste(im, (1080 * i, 0))
        sheet.resize((1080 * 3, 960)).save(os.path.join(OUT, "preview.png"))
        sys.exit()
    frame(40.0).save(os.path.join(OUT, "Pip_EP03_cover_9x16.png"))
    pc.thumbnail(FT, frame(40.0), os.path.join(OUT, "Pip_EP03_thumbnail_16x9.png"),
                 [("Learn", 110, (255, 255, 255), (235, 64, 72), 210),
                  ("COLORS", 105, (250, 200, 40), INK, 380),
                  ("for Kids!", 78, (255, 255, 255), (52, 132, 235), 540)],
                 panel=(230, 215, 255), crop=(0, 300, 1080, 1220))
    pc.build(OUT, NAME, DUR, frame, VOICE, SFX, music_kw=dict(bpm=108))
    print("done")
