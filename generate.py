"""Render the wordless proud-cat picture (entry.png) with Pillow.

Scene, told with no words at all: a ginger cat sits bolt upright and
serene in the middle of the mess -- an overturned flowerpot with its
soil and plant sprawled on one side, a tipped coffee mug with its
puddle on the other, muddy and coffee paw prints leading straight to
the cat, a leaf stuck on its head and soil on the paw it is calmly
grooming.  Drawn at 4x and downscaled for clean edges.
"""

import math
import random

from PIL import Image, ImageDraw

S = 4                      # supersample factor
W = H = 1024 * S
INK = (58, 36, 28)         # warm dark outline
WALL = (20, 92, 96)        # deep teal
WALL_D = (16, 76, 80)
HALO = (250, 230, 184)     # cream spotlight arch
FLOOR = (196, 138, 88)
FLOOR_D = (172, 116, 70)
RUG = (178, 62, 58)
RUG_D = (150, 48, 48)
CAT = (242, 140, 52)       # ginger
CAT_D = (214, 104, 34)
CAT_L = (255, 178, 96)
CREAM = (255, 240, 214)
PINK = (244, 130, 140)
POT = (196, 92, 56)
POT_D = (158, 68, 42)
SOIL = (84, 56, 36)
SOIL_D = (62, 40, 26)
LEAF = (62, 160, 84)
LEAF_D = (42, 124, 62)
MUG = (250, 248, 240)
COFFEE = (92, 54, 30)
COFFEE_L = (130, 82, 46)


def xy(points):
    return [(x * S, y * S) for x, y in points]


def ellipse(d, box, **kw):
    d.ellipse([v * S for v in box], **kw)


def line(d, points, fill, width):
    d.line(xy(points), fill=fill, width=width * S, joint="curve")


def paw_print(d, cx, cy, angle, scale, colour):
    """One paw print: a pad plus four toes, rotated by angle (degrees)."""
    a = math.radians(angle)
    ca, sa = math.cos(a), math.sin(a)

    def place(dx, dy, rx, ry):
        px = cx + (dx * ca - dy * sa) * scale
        py = cy + (dx * sa + dy * ca) * scale
        ellipse(d, (px - rx * scale, py - ry * scale,
                    px + rx * scale, py + ry * scale), fill=colour)

    place(0, 6, 13, 10)
    for dx, dy in ((-15, -6), (-5, -12), (6, -12), (15, -6)):
        place(dx, dy, 5.5, 7.5)


def leaf(d, cx, cy, length, width, angle, colour, dark):
    a = math.radians(angle)
    tip = (cx + length * math.cos(a), cy + length * math.sin(a))
    side = a + math.pi / 2
    pts = []
    for t in range(21):
        f = t / 20
        wdt = width * math.sin(math.pi * f) * 0.5
        mx = cx + (tip[0] - cx) * f
        my = cy + (tip[1] - cy) * f
        pts.append((mx + wdt * math.cos(side), my + wdt * math.sin(side)))
    for t in range(20, -1, -1):
        f = t / 20
        wdt = width * math.sin(math.pi * f) * 0.5
        mx = cx + (tip[0] - cx) * f
        my = cy + (tip[1] - cy) * f
        pts.append((mx - wdt * math.cos(side), my - wdt * math.sin(side)))
    d.polygon(xy(pts), fill=colour, outline=INK, width=4 * S)
    line(d, [(cx, cy), tip], dark, 4)


def blob(d, cx, cy, rx, ry, wobble, seed, **kw):
    rnd = random.Random(seed)
    pts = []
    for i in range(48):
        a = 2 * math.pi * i / 48
        r = 1 + wobble * math.sin(a * 3 + seed) + rnd.uniform(-0.03, 0.03)
        pts.append((cx + rx * r * math.cos(a), cy + ry * r * math.sin(a)))
    d.polygon(xy(pts), **kw)
    return pts


def draw():
    img = Image.new("RGB", (W, H), WALL)
    d = ImageDraw.Draw(img, "RGBA")
    rnd = random.Random(7)

    # --- room -------------------------------------------------------
    d.rectangle([0, 700 * S, W, H], fill=FLOOR)
    for i, y in enumerate(range(742, 1024, 56)):          # floor boards
        line(d, [(0, y), (1024, y)], FLOOR_D, 5)
        for x in (140 + 260 * (i % 3), 640 + 200 * (i % 2)):
            line(d, [(x, y), (x, y + 56)], FLOOR_D, 5)
    line(d, [(0, 700), (1024, 700)], INK, 7)
    # cream arch spotlight behind the cat
    d.pieslice([212 * S, 40 * S, 812 * S, 640 * S], 180, 360, fill=HALO)
    d.rectangle([212 * S, 340 * S, 812 * S, 712 * S], fill=HALO)
    d.arc([212 * S, 40 * S, 812 * S, 640 * S], 180, 360, fill=INK, width=7 * S)
    line(d, [(212, 340), (212, 700)], INK, 7)
    line(d, [(812, 340), (812, 700)], INK, 7)

    # crooked picture frame on the wall (knocked askew, of course)
    frame = Image.new("RGBA", (260 * S, 320 * S), (0, 0, 0, 0))
    fd = ImageDraw.Draw(frame)
    fd.rectangle([6 * S, 6 * S, 254 * S, 314 * S], fill=(120, 74, 40),
                 outline=INK, width=6 * S)
    fd.rectangle([34 * S, 34 * S, 226 * S, 286 * S], fill=(168, 216, 222),
                 outline=INK, width=5 * S)
    fd.ellipse([150 * S, 60 * S, 205 * S, 115 * S], fill=(250, 205, 80),
               outline=INK, width=4 * S)
    fd.polygon(xy([(34, 286), (120, 170), (180, 286)]), fill=LEAF_D)
    fd.polygon(xy([(110, 286), (190, 200), (226, 286)]), fill=LEAF)
    frame = frame.resize((190 * S, 234 * S), Image.LANCZOS)
    frame = frame.rotate(-13, resample=Image.BICUBIC, expand=True)
    img.paste(frame, (18 * S, 74 * S), frame)
    d = ImageDraw.Draw(img, "RGBA")

    # rug under the whole crime scene
    ellipse(d, (66, 726, 958, 986), fill=RUG, outline=INK, width=7 * S)
    ellipse(d, (116, 756, 908, 956), outline=RUG_D, width=10 * S)
    ellipse(d, (176, 788, 848, 924), outline=RUG_D, width=7 * S)

    # --- overturned flowerpot, left ---------------------------------
    blob(d, 238, 856, 196, 52, 0.10, 3, fill=SOIL, outline=INK, width=6 * S)
    blob(d, 300, 838, 120, 38, 0.12, 5, fill=SOIL_D)
    for _ in range(46):                                   # soil crumbs
        x, y = rnd.uniform(60, 430), rnd.uniform(800, 910)
        r = rnd.uniform(3, 9)
        ellipse(d, (x - r, y - r * 0.6, x + r, y + r * 0.6),
                fill=rnd.choice([SOIL, SOIL_D]))
    # pot lying on its side, mouth facing right toward the cat
    d.polygon(xy([(84, 716), (252, 724), (252, 852), (84, 872)]),
              fill=POT, outline=INK, width=7 * S)
    d.polygon(xy([(84, 716), (126, 720), (126, 868), (84, 872)]),
              fill=POT_D, outline=INK, width=6 * S)
    ellipse(d, (216, 712, 292, 864), fill=POT_D, outline=INK, width=7 * S)
    ellipse(d, (232, 732, 278, 844), fill=SOIL_D, outline=INK, width=5 * S)
    line(d, [(150, 716), (150, 868)], POT_D, 8)
    # broken shard
    d.polygon(xy([(330, 902), (402, 884), (388, 928), (338, 932)]),
              fill=POT, outline=INK, width=6 * S)
    line(d, [(352, 900), (380, 916)], POT_D, 5)
    # the plant itself, flopped out of the mouth across the floor
    for ang, ln in ((170, 165), (196, 150), (146, 145), (28, 118),
                    (-158, 138)):
        leaf(d, 262, 796, ln, 54, ang, LEAF, LEAF_D)
    leaf(d, 262, 796, 108, 44, 56, LEAF_D, LEAF)

    # --- tipped coffee mug, right -----------------------------------
    blob(d, 782, 880, 190, 48, 0.09, 11, fill=COFFEE, outline=INK, width=6 * S)
    blob(d, 720, 862, 110, 30, 0.10, 13, fill=COFFEE_L)
    line(d, [(690, 884), (772, 872)], (232, 196, 150), 8)  # glossy sheen
    line(d, [(806, 896), (884, 888)], (232, 196, 150), 7)
    for _ in range(16):                                   # splashes
        x, y = rnd.uniform(580, 980), rnd.uniform(820, 940)
        r = rnd.uniform(3, 10)
        ellipse(d, (x - r, y - r * 0.55, x + r, y + r * 0.55), fill=COFFEE)
    # mug on its side, mouth facing left toward the cat
    d.rounded_rectangle([796 * S, 726 * S, 946 * S, 852 * S], 26 * S,
                        fill=MUG, outline=INK, width=7 * S)
    d.arc([900 * S, 744 * S, 992 * S, 842 * S], -80, 80,
          fill=INK, width=19 * S)
    d.arc([900 * S, 744 * S, 992 * S, 842 * S], -80, 80,
          fill=MUG, width=9 * S)
    ellipse(d, (762, 722, 830, 856), fill=MUG, outline=INK, width=7 * S)
    ellipse(d, (778, 740, 816, 838), fill=COFFEE, outline=INK, width=5 * S)
    ellipse(d, (856, 758, 906, 820), fill=(214, 64, 64), outline=INK,
            width=5 * S)                                  # plain red dot
    line(d, [(828, 736), (828, 842)], (222, 216, 200), 7)

    # --- paw-print trail of evidence -------------------------------
    paw_print(d, 286, 966, 96, 1.2, SOIL_D)
    paw_print(d, 388, 982, 84, 1.2, SOIL_D)
    paw_print(d, 478, 964, 100, 1.15, SOIL_D)
    paw_print(d, 738, 966, -96, 1.2, COFFEE)
    paw_print(d, 636, 982, -84, 1.2, COFFEE)
    paw_print(d, 546, 964, -100, 1.15, COFFEE)

    # --- the cat, centre stage --------------------------------------
    # tail curling up beside the body, tip flicked in triumph
    tail = [(648, 848), (728, 830), (748, 738), (716, 646), (742, 566)]
    line(d, tail, INK, 60)
    line(d, tail, CAT, 44)
    for p in ((724, 800), (742, 712), (722, 628)):
        ellipse(d, (p[0] - 25, p[1] - 14, p[0] + 25, p[1] + 14), fill=CAT_D)
    line(d, [(724, 622), (742, 562)], INK, 60)
    line(d, [(724, 622), (742, 562)], CREAM, 44)

    # haunches and upright body, chest puffed out
    ellipse(d, (330, 640, 700, 918), fill=CAT, outline=INK, width=8 * S)
    d.polygon(xy([(392, 470), (632, 470), (688, 880), (336, 880)]),
              fill=CAT)
    ellipse(d, (392, 408, 632, 560), fill=CAT)            # shoulders
    line(d, [(392, 500), (340, 872)], INK, 8)
    line(d, [(632, 500), (684, 872)], INK, 8)
    ellipse(d, (428, 520, 596, 892), fill=CREAM, outline=INK, width=6 * S)
    # back stripes peeking at the sides
    for y in (560, 636, 712):
        line(d, [(368, y), (424, y + 16)], CAT_D, 15)
        line(d, [(656, y), (600, y + 16)], CAT_D, 15)
    # hind paws planted wide, one muddy, one coffee-stained
    ellipse(d, (316, 848, 468, 922), fill=CAT, outline=INK, width=7 * S)
    ellipse(d, (556, 848, 708, 922), fill=CAT, outline=INK, width=7 * S)
    for x in (372, 404):
        line(d, [(x, 874), (x, 908)], INK, 6)
    for x in (620, 652):
        line(d, [(x, 874), (x, 908)], INK, 6)
    ellipse(d, (336, 876, 414, 916), fill=(84, 56, 36, 130))
    ellipse(d, (610, 876, 688, 916), fill=(92, 54, 30, 120))

    # left front leg straight down, paw neat and innocent
    d.rounded_rectangle([434 * S, 640 * S, 498 * S, 884 * S], 30 * S,
                        fill=CAT, outline=INK, width=7 * S)
    ellipse(d, (426, 848, 510, 912), fill=CREAM, outline=INK, width=7 * S)
    for x in (456, 482):
        line(d, [(x, 872), (x, 900)], INK, 6)
    # right front leg bent up at the chest, grooming the muddy paw
    line(d, [(566, 700), (648, 640), (636, 548)], INK, 74)
    line(d, [(566, 700), (648, 640), (636, 548)], CAT, 56)
    d.rounded_rectangle([592 * S, 488 * S, 682 * S, 592 * S], 42 * S,
                        fill=CAT, outline=INK, width=7 * S)
    ellipse(d, (600, 536, 676, 588), fill=(84, 56, 36, 165))   # soil!
    for x in (618, 646):
        line(d, [(x, 498), (x, 530)], INK, 6)

    # ears, tall and unbothered
    d.polygon(xy([(392, 300), (368, 128), (506, 212)]), fill=CAT,
              outline=INK, width=8 * S)
    d.polygon(xy([(632, 300), (656, 128), (518, 212)]), fill=CAT,
              outline=INK, width=8 * S)
    d.polygon(xy([(404, 272), (392, 176), (470, 224)]), fill=PINK)
    d.polygon(xy([(620, 272), (632, 176), (554, 224)]), fill=PINK)
    # head held high
    ellipse(d, (356, 196, 668, 512), fill=CAT, outline=INK, width=8 * S)
    ellipse(d, (416, 372, 608, 512), fill=CREAM)          # muzzle
    for x, y, ln in ((470, 216, 44), (512, 206, 52), (554, 216, 44)):
        line(d, [(x, y), (x, y + ln)], CAT_D, 15)        # forehead stripes
    for y in (330, 378):                                  # cheek stripes
        line(d, [(366, y), (424, y + 10)], CAT_D, 14)
        line(d, [(658, y), (600, y + 10)], CAT_D, 14)
    # serene closed eyes: smug downward arcs, brows raised
    d.arc([408 * S, 300 * S, 492 * S, 372 * S], 15, 165, fill=INK, width=13 * S)
    d.arc([532 * S, 300 * S, 616 * S, 372 * S], 15, 165, fill=INK, width=13 * S)
    d.arc([416 * S, 268 * S, 484 * S, 316 * S], 200, 330, fill=CAT_D, width=9 * S)
    d.arc([540 * S, 268 * S, 608 * S, 316 * S], 210, 340, fill=CAT_D, width=9 * S)
    # nose and the smallest, smuggest smile
    d.polygon(xy([(488, 402), (536, 402), (512, 430)]), fill=PINK,
              outline=INK, width=5 * S)
    d.arc([456 * S, 408 * S, 514 * S, 466 * S], 300, 95, fill=INK, width=9 * S)
    d.arc([510 * S, 408 * S, 568 * S, 466 * S], 85, 240, fill=INK, width=9 * S)
    # whiskers, perfectly level
    for dy in (-16, 6, 28):
        line(d, [(440, 420 + dy), (316, 404 + dy * 2)], INK, 6)
        line(d, [(584, 420 + dy), (708, 404 + dy * 2)], INK, 6)
    # soil smudge on one cheek, leaf stuck on the head: evidence
    ellipse(d, (386, 392, 452, 446), fill=(84, 56, 36, 130))
    ellipse(d, (404, 404, 436, 432), fill=(62, 40, 26, 150))
    leaf(d, 596, 214, 118, 52, -38, LEAF, LEAF_D)

    return img.resize((1024, 1024), Image.LANCZOS)


if __name__ == "__main__":
    draw().save("entry.png", optimize=True)
    print("wrote entry.png 1024x1024")
