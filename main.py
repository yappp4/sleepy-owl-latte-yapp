#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Sleepy owl barista's first latte art: one deterministic 1024x1024 picture.

A tiny ruffled owl in a cafe apron, one eye half-shut, leans over a big
ceramic mug and pours steamed milk from a steel pitcher; the foam heart
that forms is hilariously crooked - one lobe swollen, the tip bent sideways.
Drawn entirely with Pillow primitives, no assets, no randomness.
"""
import math
import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W = H = 1024
SS = 2  # supersample, then downscale for clean edges

INK = (74, 47, 35)
CREAM = (255, 244, 224)


def bez(p0, p1, p2, p3, n=48):
    pts = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        x = u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0]
        y = u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1]
        pts.append((x, y))
    return pts


class Canvas:
    def __init__(self):
        self.img = Image.new("RGB", (W * SS, H * SS), (250, 226, 196))
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def s(self, pts):
        return [(x * SS, y * SS) for x, y in pts]

    def poly(self, pts, fill, outline=None, width=1):
        self.d.polygon(self.s(pts), fill=fill)
        if outline:
            self.d.line(self.s(pts + [pts[0]]), fill=outline, width=width * SS, joint="curve")

    def ellipse(self, box, fill, outline=None, width=1):
        b = [v * SS for v in box]
        self.d.ellipse(b, fill=fill, outline=outline, width=width * SS if outline else 1)

    def rrect(self, box, r, fill, outline=None, width=1):
        b = [v * SS for v in box]
        self.d.rounded_rectangle(b, r * SS, fill=fill, outline=outline,
                                 width=width * SS if outline else 1)

    def line(self, pts, fill, width=4):
        self.d.line(self.s(pts), fill=fill, width=width * SS, joint="curve")
        for x, y in (pts[0], pts[-1]):
            r = width / 2
            self.ellipse([x - r, y - r, x + r, y + r], fill)

    def curve(self, p0, p1, p2, p3, fill, width=4):
        self.line(bez(p0, p1, p2, p3), fill, width)

    def text(self, xy, txt, size, fill, bold=True, anchor="mm"):
        name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
        for base in ("/usr/share/fonts/truetype/dejavu/", "/usr/share/fonts/"):
            try:
                font = ImageFont.truetype(base + name, size * SS)
                break
            except OSError:
                font = ImageFont.load_default()
        self.d.text((xy[0] * SS, xy[1] * SS), txt, font=font, fill=fill, anchor=anchor)


def background(c):
    # warm morning wall gradient
    for y in range(H):
        t = y / H
        col = (int(252 - 26 * t), int(231 - 44 * t), int(199 - 52 * t))
        c.d.line([(0, y * SS), (W * SS, y * SS)], fill=col, width=SS)
    # arched window with sunrise, left
    c.rrect([56, 84, 330, 470], 120, (255, 214, 150), INK, 6)
    c.rrect([76, 104, 310, 450], 105, (255, 226, 170))
    c.ellipse([120, 250, 266, 396], (255, 183, 92))
    c.ellipse([140, 270, 246, 376], (255, 205, 118))
    for x in (193,):
        c.line([(x, 110), (x, 446)], INK, 7)
    c.line([(82, 300), (304, 300)], INK, 7)
    c.poly([(76, 450), (150, 392), (226, 434), (310, 386), (310, 450)], (214, 140, 96))
    # hanging lamps
    for x, drop in ((452, 128), (700, 96), (918, 150)):
        c.line([(x, 0), (x, drop)], INK, 5)
        glow = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow)
        gd.ellipse([(x - 110) * SS, (drop - 40) * SS, (x + 110) * SS, (drop + 180) * SS],
                   fill=(255, 205, 110, 70))
        c.img.paste(Image.alpha_composite(c.img.convert("RGBA"), glow).convert("RGB"), (0, 0))
        c.d = ImageDraw.Draw(c.img, "RGBA")
        c.poly([(x - 62, drop + 62), (x + 62, drop + 62), (x + 26, drop), (x - 26, drop)],
               (178, 84, 60), INK, 5)
        c.ellipse([x - 22, drop + 48, x + 22, drop + 92], (255, 224, 140), INK, 4)
    # shelf with cups and jars, right
    c.rrect([716, 300, 986, 324], 8, (140, 90, 58), INK, 5)
    for i, col in enumerate([(214, 96, 80), (96, 150, 140), (240, 190, 90), (150, 120, 190)]):
        x = 742 + i * 62
        c.rrect([x, 252, x + 44, 300], 8, col, INK, 4)
        c.ellipse([x + 36, 262, x + 56, 290], None, INK, 5)
    for i in range(3):
        x = 756 + i * 74
        c.rrect([x, 196, x + 52, 252], 10, (238, 226, 205), INK, 4)
        c.rrect([x - 4, 186, x + 56, 202], 7, (140, 90, 58), INK, 4)
        c.ellipse([x + 14, 216, x + 38, 240], (120, 74, 44))
    # chalk menu board
    c.rrect([404, 118, 588, 292], 14, (66, 78, 72), (110, 72, 44), 10)
    c.text((496, 154), "MENU", 32, (255, 240, 205))
    c.line([(440, 178), (552, 178)], (255, 240, 205, 160), 3)
    for i, row in enumerate(("latte  4", "cocoa  3", "zzz...  0")):
        c.text((496, 206 + i * 32), row, 24, (240, 246, 235), bold=False)
    # bunting
    cols = [(214, 96, 80), (240, 190, 90), (96, 150, 140), (238, 150, 170)]
    pts = bez((330, 60), (520, 130), (760, 130), (1000, 48), 60)
    c.line(pts, INK, 3)
    for i in range(9):
        x, y = pts[4 + i * 6]
        c.poly([(x - 24, y), (x + 24, y + 2), (x, y + 52)], cols[i % 4], INK, 3)


def counter(c):
    c.rrect([-20, 792, 1044, 1044], 18, (150, 96, 60), INK, 6)
    c.rrect([-20, 792, 1044, 852], 18, (176, 118, 74), INK, 5)
    for x in range(40, 1024, 128):
        c.line([(x, 868), (x - 26, 1024)], (122, 76, 46), 5)
    # scattered coffee beans
    for x, y, a in ((120, 884, 20), (196, 930, -30), (880, 906, 40), (940, 958, -15),
                    (800, 968, 25), (86, 972, 55)):
        c.ellipse([x - 17, y - 12, x + 17, y + 12], (104, 62, 38), INK, 3)
        dx, dy = 13 * math.cos(math.radians(a)), 13 * math.sin(math.radians(a))
        c.curve((x - dx, y - dy), (x - dy * 0.4, y + dx * 0.4),
                (x + dy * 0.4, y - dx * 0.4), (x + dx, y + dy), (70, 40, 24), 4)


def mug_and_heart(c):
    # saucer
    c.ellipse([512, 856, 952, 950], (246, 236, 218), INK, 6)
    c.ellipse([572, 874, 892, 930], (226, 208, 182))
    # mug body, big and foreground right
    body = bez((566, 618), (566, 800), (620, 888), (732, 888), 40) + \
        bez((732, 888), (844, 888), (898, 800), (898, 618), 40)
    c.poly(body, (92, 156, 148), INK, 7)
    c.poly(bez((566, 700), (700, 742), (800, 742), (898, 700), 40) +
           bez((898, 756), (790, 800), (660, 800), (566, 756), 40), (74, 134, 126))
    # handle
    c.curve((892, 668), (1002, 668), (1006, 812), (884, 822), INK, 34)
    c.curve((892, 668), (1002, 668), (1006, 812), (884, 822), (92, 156, 148), 20)
    # coffee surface, tipped toward the viewer so the latte art reads
    c.ellipse([552, 516, 912, 700], (122, 74, 44), INK, 7)
    c.ellipse([578, 534, 886, 684], (146, 92, 54))
    c.ellipse([604, 550, 860, 668], (164, 108, 64))
    # THE crooked heart: one fat high lobe, one small low lobe, tip bent right.
    # Silhouette stays unmistakably a heart; the lopsidedness is the joke.
    heart = []
    heart += bez((712, 592), (668, 540), (592, 552), (594, 604), 36)   # big left lobe
    heart += bez((594, 604), (596, 644), (672, 660), (758, 682), 36)  # long sagging side
    heart += bez((758, 682), (810, 690), (836, 674), (816, 650), 24)  # bent tip flick
    heart += bez((816, 650), (856, 640), (856, 598), (820, 594), 30)  # small right lobe
    heart += bez((820, 594), (788, 592), (746, 566), (712, 592), 24)  # deep lopsided notch
    c.poly(heart, (255, 240, 214), (186, 128, 76), 7)
    # inner echo line, equally crooked, so the heart reads at a glance
    echo = []
    echo += bez((714, 600), (684, 568), (632, 574), (634, 604), 28)
    echo += bez((634, 604), (638, 630), (692, 642), (752, 658), 28)
    echo += bez((752, 658), (788, 664), (800, 652), (788, 638), 18)
    echo += bez((788, 638), (816, 630), (816, 606), (792, 604), 22)
    echo += bez((792, 604), (766, 602), (738, 584), (714, 600), 18)
    c.line(echo + [echo[0]], (222, 178, 128), 5)
    # foam drips escaping the heart
    for x, y, r in ((648, 640, 13), (846, 624, 10), (700, 586, 9), (788, 652, 8)):
        c.ellipse([x - r, y - r * 0.7, x + r, y + r * 0.7], (255, 240, 214))
    # steam curls
    for x, ph in ((626, 0), (706, 2)):
        pts = [(x + 20 * math.sin((y + ph * 40) / 46), y) for y in range(548, 408, -8)]
        c.line(pts, (255, 252, 246, 215), 11)


def owl(c):
    cx, cy = 392, 512
    # tail feathers peeking left
    for i, dy in enumerate((-8, 34, 76)):
        c.poly([(cx - 150, cy + 150 + dy), (cx - 268, cy + 196 + dy),
                (cx - 146, cy + 214 + dy)], (122, 84, 58), INK, 5)
    # feet on the counter
    for fx in (cx - 78, cx + 66):
        for toe in (-26, 0, 26):
            c.line([(fx, 806), (fx + toe, 838)], (232, 158, 64), 13)
    # body: round and tiny against the huge mug
    c.ellipse([cx - 186, cy - 216, cx + 186, cy + 300], (166, 116, 78), INK, 7)
    # belly
    c.ellipse([cx - 128, cy + 6, cx + 128, cy + 292], (246, 226, 192))
    for row in range(4):
        for col in range(3):
            x = cx - 72 + col * 72 + (18 if row % 2 else -6)
            y = cy + 66 + row * 54
            c.curve((x - 24, y), (x - 8, y + 18), (x + 8, y + 18), (x + 24, y),
                    (206, 172, 128), 6)
    # ruffled head tufts, sticking every which way
    # ruffled feather clumps: rounded lobes leaning every way, not spikes
    clumps = [(-150, -150, -196, -214, -40), (-96, -192, -124, -268, -18),
              (-30, -210, -38, -288, 6), (40, -206, 66, -280, 22),
              (104, -184, 150, -248, 34), (148, -138, 204, -182, 44)]
    for x0, y0, x1, y1, lean in clumps:
        shape = bez((cx + x0 - 36, cy + y0 + 30), (cx + x1 - 30, cy + y1 + 44),
                    (cx + x1 - 6, cy + y1 - 8), (cx + x1 + lean // 3, cy + y1), 22)
        shape += bez((cx + x1 + lean // 3, cy + y1), (cx + x1 + 30, cy + y1 + 40),
                     (cx + x0 + 44, cy + y0 + 6), (cx + x0 + 38, cy + y0 + 32), 22)
        c.poly(shape, (146, 102, 66), INK, 5)
    # two stray wisps curling off the crown
    c.curve((cx - 60, cy - 238), (cx - 96, cy - 282), (cx - 140, cy - 282),
            (cx - 152, cy - 248), INK, 7)
    c.curve((cx + 84, cy - 230), (cx + 124, cy - 262), (cx + 160, cy - 250),
            (cx + 156, cy - 216), INK, 7)
    # face disc
    c.ellipse([cx - 156, cy - 196, cx + 156, cy + 66], (250, 234, 204), INK, 5)
    # left eye: wide with effort; right eye: half-shut, fighting sleep
    c.ellipse([cx - 118, cy - 132, cx - 26, cy - 40], (255, 255, 255), INK, 5)
    c.ellipse([cx - 96, cy - 112, cx - 48, cy - 62], (52, 36, 28))
    c.ellipse([cx - 88, cy - 106, cx - 68, cy - 86], (255, 255, 255))
    c.ellipse([cx + 30, cy - 126, cx + 120, cy - 44], (255, 255, 255), INK, 5)
    c.ellipse([cx + 58, cy - 104, cx + 98, cy - 66], (52, 36, 28))
    c.ellipse([cx + 66, cy - 100, cx + 80, cy - 86], (255, 255, 255))
    # heavy lid drooping over the right eye: bounded by the eye's own top arc
    lid = bez((cx + 28, cy - 96), (cx + 62, cy - 64), (cx + 96, cy - 64),
              (cx + 122, cy - 94), 30)
    top_arc = [(cx + 75 + 47 * math.cos(math.radians(a)),
                cy - 85 + 43 * math.sin(math.radians(a)))
               for a in range(180, 361, 10)]
    c.poly(top_arc + lid[::-1], (206, 164, 118))
    c.line(lid, INK, 8)
    for lx in (cx + 56, cx + 80, cx + 102):
        c.curve((lx, cy - 70), (lx - 1, cy - 63), (lx - 4, cy - 58),
                (lx - 8, cy - 57), INK, 4)
    # soft brow over the wide eye, lifted in concentration (not angry)
    c.curve((cx - 120, cy - 152), (cx - 88, cy - 176), (cx - 54, cy - 176),
            (cx - 24, cy - 150), INK, 8)
    # tiny beak, tongue tip out in concentration
    c.poly([(cx - 26, cy - 38), (cx + 28, cy - 38), (cx + 2, cy + 6)], (240, 168, 64), INK, 5)
    c.ellipse([cx + 8, cy - 2, cx + 40, cy + 22], (238, 128, 140), INK, 4)
    # blush
    for bx in (cx - 138, cx + 104):
        c.ellipse([bx, cy - 44, bx + 56, cy - 12], (244, 160, 140, 190))
    # apron: bib, skirt, straps, pocket, name tag
    apron = bez((cx - 104, cy + 40), (cx - 128, cy + 200), (cx - 116, cy + 286),
                (cx - 60, cy + 296), 30) + \
        bez((cx - 60, cy + 296), (cx + 40, cy + 306), (cx + 118, cy + 292),
            (cx + 122, cy + 210), 30) + \
        bez((cx + 122, cy + 210), (cx + 124, cy + 120), (cx + 112, cy + 62),
            (cx + 96, cy + 38), 30)
    c.poly(apron, (214, 96, 80), INK, 6)
    c.line([(cx - 96, cy + 44), (cx - 128, cy - 30)], (214, 96, 80), 20)
    c.line([(cx + 88, cy + 40), (cx + 124, cy - 34)], (214, 96, 80), 20)
    c.line([(cx - 128, cy + 150), (cx + 124, cy + 150)], (255, 226, 190), 10)
    c.rrect([cx - 52, cy + 196, cx + 52, cy + 272], 14, (196, 78, 64), INK, 5)
    c.line([(cx - 52, cy + 222), (cx + 52, cy + 222)], INK, 4)
    # spoon poking from the pocket
    c.line([(cx + 30, cy + 210), (cx + 62, cy + 140)], (190, 196, 204), 10)
    c.ellipse([cx + 46, cy + 106, cx + 82, cy + 148], (214, 220, 228), INK, 4)
    c.rrect([cx - 96, cy + 66, cx - 6, cy + 104], 9, (255, 244, 214), INK, 4)
    c.text((cx - 51, cy + 86), "HOOT", 24, (150, 70, 52))
    # left wing rests on the counter, drooping with tiredness
    c.poly(bez((cx - 168, cy + 40), (cx - 252, cy + 130), (cx - 238, cy + 250),
               (cx - 168, cy + 292), 30) +
           bez((cx - 168, cy + 292), (cx - 128, cy + 210), (cx - 128, cy + 110),
               (cx - 140, cy + 44), 30), (140, 96, 62), INK, 6)
    for i in range(3):
        c.curve((cx - 196 + i * 8, cy + 120 + i * 44), (cx - 168, cy + 150 + i * 44),
                (cx - 150, cy + 180 + i * 40), (cx - 156, cy + 214 + i * 36),
                (110, 74, 48), 6)


def pitcher_and_pour(c):
    # right wing stretched out, gripping the pitcher handle
    c.poly(bez((520, 520), (612, 470), (664, 452), (700, 470), 28) +
           bez((700, 470), (668, 520), (596, 566), (528, 584), 28), (140, 96, 62), INK, 6)
    # steel milk pitcher, tilted hard over the mug
    jug = [(668, 408), (792, 372), (818, 470), (776, 548), (692, 548), (652, 470)]
    c.poly(jug, (206, 214, 222), INK, 7)
    c.poly([(668, 408), (792, 372), (800, 420), (676, 452)], (232, 238, 244))
    c.ellipse([664, 386, 798, 424], (255, 248, 232), INK, 5)  # milk surface
    # spout lip
    c.poly([(780, 382), (834, 398), (798, 430)], (206, 214, 222), INK, 6)
    # handle with feather fingers wrapped round it
    c.curve((664, 430), (596, 446), (592, 522), (668, 534), INK, 26)
    c.curve((664, 430), (596, 446), (592, 522), (668, 534), (176, 186, 196), 14)
    for i in range(3):
        c.ellipse([606 + i * 6, 452 + i * 26, 646 + i * 6, 482 + i * 26],
                  (140, 96, 62), INK, 4)
    # the pour: a wobbly milk stream landing off-centre (hence the crooked heart)
    stream = bez((826, 406), (838, 478), (806, 540), (790, 598), 40)
    c.line(stream, (255, 248, 232), 16)
    for x, y, r in ((820, 470, 9), (800, 534, 7), (848, 512, 6)):
        c.ellipse([x - r, y - r, x + r, y + r], (255, 248, 232))
    # splash crown where the stream lands
    for dx, dy in ((-34, -16), (-12, -30), (14, -28), (36, -12)):
        c.line([(788, 600), (788 + dx, 600 + dy)], (255, 240, 214), 9)
        c.ellipse([788 + dx - 7, 600 + dy - 7, 788 + dx + 7, 600 + dy + 7],
                  (255, 240, 214))


def extras(c):
    # sleepy Zzz drifting from the ruffled head
    for x, y, size, alpha in ((618, 300, 44, 200), (668, 238, 60, 235), (730, 162, 80, 255)):
        c.text((x, y), "Z", size, (110, 84, 150, alpha))
    # croissant on a plate, front left
    c.ellipse([64, 876, 330, 946], (246, 236, 218), INK, 6)
    c.ellipse([104, 890, 292, 932], (226, 208, 182))
    for i, (x, y, rx, ry) in enumerate(((140, 884, 44, 30), (196, 866, 52, 38),
                                        (254, 884, 44, 30))):
        c.ellipse([x - rx, y - ry, x + rx, y + ry], (222, 158, 84), INK, 5)
        c.curve((x - rx + 12, y - 6), (x - 10, y + 12), (x + 12, y + 12),
                (x + rx - 12, y - 6), (184, 116, 56), 6)
    # sugar cubes and a spoon by the mug
    for x, y in ((452, 902), (492, 924)):
        c.rrect([x, y, x + 40, y + 40], 8, (255, 252, 246), INK, 4)
    c.line([(420, 968), (540, 940)], (190, 196, 204), 11)
    c.ellipse([528, 918, 584, 952], (214, 220, 228), INK, 4)
    # soft vignette
    vig = Image.new("L", (W * SS, H * SS), 0)
    vd = ImageDraw.Draw(vig)
    vd.ellipse([-260 * SS, -200 * SS, (W + 260) * SS, (H + 240) * SS], fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(160 * SS))
    dark = Image.new("RGB", (W * SS, H * SS), (96, 58, 40))
    c.img = Image.composite(c.img, dark, vig)
    c.d = ImageDraw.Draw(c.img, "RGBA")


def main():
    c = Canvas()
    background(c)
    counter(c)
    mug_and_heart(c)
    owl(c)
    pitcher_and_pour(c)
    extras(c)
    img = c.img.resize((W, H), Image.LANCZOS)
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / "entry.png"
    img.save(out, optimize=True)
    os.chmod(out, 0o644)
    print(f"wrote {out} {img.size[0]}x{img.size[1]}")


if __name__ == "__main__":
    main()
