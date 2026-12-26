#!/usr/bin/env python3
"""Wordless western standoff: robot vacuum vs one stubborn sock.
PIL only, deterministic, offline. Writes /output/entry.png (1024x1024).
No text is drawn anywhere in the image."""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter

S = 2  # supersample factor
W = H = 1024


def sc(v):
    return int(round(v * S))


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def pts(seq):
    return [(sc(x), sc(y)) for x, y in seq]


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def main():
    rng = random.Random(3859)
    img = Image.new("RGB", (W * S, H * S), (246, 205, 150))
    d = ImageDraw.Draw(img, "RGBA")

    # ---- wall: warm noon gradient ----
    top, mid, low = (255, 226, 170), (248, 196, 132), (232, 164, 104)
    for y in range(H):
        t = y / H
        c = lerp(top, mid, t * 1.6) if t < 0.62 else lerp(mid, low, (t - 0.62) / 0.38)
        d.line([(0, sc(y)), (sc(W), sc(y))], fill=c + (255,), width=S)

    # window light shafts from upper left
    for i, alpha in enumerate((70, 46, 30)):
        off = i * 90
        d.polygon(pts([(40 + off, 0), (300 + off, 0), (640 + off, 760), (300 + off, 760)]),
                  fill=(255, 244, 200, alpha))
    # bright window glow top-left
    d.rounded_rectangle(box(46, 40, 300, 330), radius=sc(14), fill=(255, 248, 214, 235))
    d.rounded_rectangle(box(46, 40, 300, 330), radius=sc(14), outline=(150, 96, 52, 255), width=sc(10))
    d.line(pts([(173, 40), (173, 330)]), fill=(150, 96, 52, 255), width=sc(9))
    d.line(pts([(46, 185), (300, 185)]), fill=(150, 96, 52, 255), width=sc(9))
    d.ellipse(box(205, 66, 282, 143), fill=(255, 214, 92, 255))  # noon sun

    # ---- background silhouettes: sofa centre-back, floor lamp right ----
    sofa = (146, 84, 66, 235)
    d.rounded_rectangle(box(330, 372, 760, 560), radius=sc(42), fill=sofa)          # back
    d.rounded_rectangle(box(306, 452, 408, 612), radius=sc(38), fill=(128, 70, 56, 240))  # arm L
    d.rounded_rectangle(box(688, 452, 790, 612), radius=sc(38), fill=(128, 70, 56, 240))  # arm R
    d.rounded_rectangle(box(392, 500, 700, 612), radius=sc(26), fill=(160, 94, 72, 240))  # seat
    d.line(pts([(546, 392), (546, 500)]), fill=(110, 58, 46, 200), width=sc(6))
    d.rounded_rectangle(box(428, 420, 522, 512), radius=sc(20), fill=(196, 128, 84, 235))  # cushion
    d.rounded_rectangle(box(572, 420, 666, 512), radius=sc(20), fill=(84, 116, 118, 235))
    # lamp, far right edge clear of the sock
    d.polygon(pts([(924, 238), (1004, 238), (1024, 338), (906, 338)]), fill=(255, 222, 158, 255))
    d.polygon(pts([(924, 238), (1004, 238), (1024, 338), (906, 338)]), outline=(146, 92, 50, 255), width=sc(6))
    d.line(pts([(966, 338), (966, 640)]), fill=(92, 58, 40, 255), width=sc(11))
    d.ellipse(box(916, 628, 1018, 656), fill=(92, 58, 40, 255))
    d.ellipse(box(922, 250, 1012, 338), fill=(255, 240, 190, 90))

    # skirting board
    d.rectangle(box(0, 596, W, 626), fill=(196, 128, 78, 255))
    d.rectangle(box(0, 596, W, 604), fill=(226, 164, 104, 255))

    # ---- wooden floor ----
    for y in range(626, H):
        t = (y - 626) / (H - 626)
        d.line([(0, sc(y)), (sc(W), sc(y))], fill=lerp((206, 142, 84), (158, 98, 54), t) + (255,), width=S)
    for i in range(9):  # plank seams converging
        x_top = 60 + i * 115
        x_bot = -140 + i * 165
        d.line(pts([(x_top, 626), (x_bot, H)]), fill=(128, 78, 42, 130), width=sc(4))
    for y in (700, 800, 918):
        d.line(pts([(0, y), (W, y)]), fill=(128, 78, 42, 90), width=sc(4))

    # ---- rug: dusty street, perspective trapezoid ----
    rug = [(96, 668), (928, 668), (1006, 968), (18, 968)]
    d.polygon(pts(rug), fill=(172, 66, 52, 255))
    inner = [(140, 692), (884, 692), (946, 940), (78, 940)]
    d.polygon(pts(inner), fill=(196, 88, 60, 255))
    d.polygon(pts(inner), outline=(240, 198, 128, 255), width=sc(7))
    core = [(196, 720), (828, 720), (872, 912), (152, 912)]
    d.polygon(pts(core), fill=(210, 112, 70, 255))
    d.polygon(pts(core), outline=(146, 62, 48, 200), width=sc(5))
    # rug diamond pattern
    for row, yy in enumerate((762, 828, 884)):
        for xx in range(250, 820, 95):
            cx = xx + (47 if row % 2 else 0)
            r = 20 - row * 2
            d.polygon(pts([(cx, yy - r), (cx + r, yy), (cx, yy + r), (cx - r, yy)]),
                      outline=(246, 206, 140, 170), width=sc(4))
    # worn dusty patches on rug
    for _ in range(46):
        x, y = rng.uniform(120, 900), rng.uniform(690, 945)
        r = rng.uniform(8, 34)
        d.ellipse(box(x - r, y - r * 0.32, x + r, y + r * 0.32), fill=(238, 196, 140, rng.randint(22, 55)))
    # fringe at near edge, like a dusty street edge
    for x in range(30, 1000, 17):
        sway = rng.uniform(-7, 7)
        d.line(pts([(x, 962), (x + sway, 1002)]), fill=(244, 214, 160, 255), width=sc(6))
    for x in range(104, 930, 23):
        d.line(pts([(x, 668), (x + rng.uniform(-4, 4), 652)]), fill=(244, 214, 160, 150), width=sc(4))

    # ---- long noon shadows reaching toward each other ----
    shadow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.polygon(pts([(120, 836), (470, 818), (720, 890), (250, 920)]), fill=(70, 34, 30, 155))   # vacuum -> right
    sd.polygon(pts([(900, 836), (700, 820), (390, 892), (760, 920)]), fill=(70, 34, 30, 155))   # sock -> left
    sd.ellipse(box(88, 800, 500, 884), fill=(70, 34, 30, 130))
    sd.ellipse(box(610, 800, 950, 884), fill=(70, 34, 30, 130))
    img.paste(Image.alpha_composite(img.convert("RGBA"), shadow.filter(ImageFilter.GaussianBlur(sc(7)))).convert("RGB"), (0, 0))
    d = ImageDraw.Draw(img, "RGBA")

    # dust puffs helper
    def puff(cx, cy, r, alpha=120):
        for dx, dy, rr in ((0, 0, r), (-r * 0.7, r * 0.25, r * 0.66), (r * 0.7, r * 0.22, r * 0.7), (0, -r * 0.4, r * 0.6)):
            d.ellipse(box(cx + dx - rr, cy + dy - rr * 0.72, cx + dx + rr, cy + dy + rr * 0.72),
                      fill=(250, 226, 184, alpha))

    # ============================================================
    # ROBOT VACUUM (left, large) — gunslinger
    # ============================================================
    vx, vy = 268, 738  # body centre
    # wheels tucked under the side band
    d.ellipse(box(150, 796, 212, 858), fill=(44, 40, 46, 255))
    d.ellipse(box(168, 814, 194, 840), fill=(120, 124, 132, 255))
    d.ellipse(box(330, 796, 392, 858), fill=(44, 40, 46, 255))
    d.ellipse(box(348, 814, 374, 840), fill=(120, 124, 132, 255))

    # main body, low side view: top deck ellipse over a deep side band
    d.ellipse(box(vx - 198, vy + 18, vx + 198, vy + 112), fill=(44, 50, 60, 255))             # underside
    d.rectangle(box(vx - 198, vy - 34, vx + 198, vy + 66), fill=(84, 94, 108, 255))            # side band
    d.ellipse(box(vx - 198, vy - 34, vx - 130, vy + 66), fill=(84, 94, 108, 255))
    d.ellipse(box(vx + 130, vy - 34, vx + 198, vy + 66), fill=(62, 70, 82, 255))
    d.ellipse(box(vx - 198, vy - 96, vx + 198, vy + 30), fill=(240, 242, 246, 255))           # top shell
    d.ellipse(box(vx - 198, vy - 96, vx + 198, vy + 30), outline=(40, 44, 54, 255), width=sc(7))
    d.arc(box(vx - 198, vy - 20, vx + 198, vy + 104), start=8, end=172, fill=(30, 34, 42, 255), width=sc(8))
    # side band detail: vents, seam, dustbin line
    for i in range(5):
        xx = vx - 150 + i * 34
        d.line(pts([(xx, vy + 34), (xx + 20, vy + 34)]), fill=(46, 52, 62, 255), width=sc(8))
    d.line(pts([(vx - 186, vy + 8), (vx + 120, vy + 8)]), fill=(150, 160, 172, 160), width=sc(4))
    d.line(pts([(vx + 44, vy - 30), (vx + 44, vy + 58)]), fill=(52, 60, 70, 200), width=sc(5))
    # front bumper (right, facing sock), vertical strip on the band
    d.rounded_rectangle(box(vx + 138, vy - 44, vx + 196, vy + 64), radius=sc(24), fill=(36, 40, 50, 255))
    for i in range(3):
        yy = vy + 6 + i * 22
        d.line(pts([(vx + 154, yy), (vx + 184, yy)]), fill=(150, 160, 172, 255), width=sc(7))
    # top deck panel + lidar turret
    d.ellipse(box(vx - 150, vy - 104, vx + 110, vy - 34), fill=(218, 224, 232, 255))
    d.ellipse(box(vx - 150, vy - 104, vx + 110, vy - 34), outline=(128, 138, 150, 255), width=sc(5))
    d.arc(box(vx - 120, vy - 92, vx + 80, vy - 40), start=190, end=340, fill=(255, 255, 255, 220), width=sc(8))
    d.rounded_rectangle(box(vx - 112, vy - 168, vx - 18, vy - 96), radius=sc(24), fill=(64, 72, 84, 255))
    d.rounded_rectangle(box(vx - 112, vy - 168, vx - 18, vy - 96), radius=sc(24), outline=(34, 38, 46, 255), width=sc(6))
    d.ellipse(box(vx - 112, vy - 182, vx - 18, vy - 140), fill=(88, 98, 112, 255))
    d.ellipse(box(vx - 112, vy - 182, vx - 18, vy - 140), outline=(34, 38, 46, 255), width=sc(5))
    d.rounded_rectangle(box(vx - 92, vy - 146, vx - 38, vy - 118), radius=sc(13), fill=(28, 32, 40, 255))
    d.ellipse(box(vx - 62, vy - 140, vx - 44, vy - 122), fill=(255, 92, 72, 255))  # lidar glow
    # deck buttons (plain dots, no symbols)
    for bx in (vx + 18, vx + 54, vx + 90):
        d.ellipse(box(bx - 10, vy - 84, bx + 10, vy - 64), fill=(150, 160, 172, 255))
        d.ellipse(box(bx - 10, vy - 84, bx + 10, vy - 64), outline=(110, 120, 132, 255), width=sc(3))

    # narrowed sensor eye set into the front bumper, glaring right
    ex, ey = vx + 166, vy - 22
    d.rounded_rectangle(box(ex - 34, ey - 20, ex + 30, ey + 20), radius=sc(19), fill=(16, 20, 26, 255))
    d.ellipse(box(ex - 24, ey - 12, ex + 22, ey + 13), fill=(255, 236, 190, 255))
    d.rectangle(box(ex - 26, ey - 22, ex + 24, ey - 2), fill=(36, 40, 50, 255))  # heavy half lid
    d.ellipse(box(ex + 2, ey - 8, ex + 20, ey + 12), fill=(20, 20, 24, 255))     # pupil, far right
    d.ellipse(box(ex + 11, ey - 4, ex + 17, ey + 2), fill=(255, 255, 255, 255))
    d.line(pts([(ex - 38, ey - 30), (ex + 30, ey - 18)]), fill=(24, 28, 36, 255), width=sc(11))  # angry brow

    # raised side brush = gunslinger hand hovering over its holster
    hx, hy = vx + 222, vy + 34  # hub clear of the body, fingers up
    # holster pouch strapped to the front of the body, under the brush hand
    d.line(pts([(vx + 172, vy + 66), (hx - 22, hy + 58)]), fill=(92, 52, 30, 255), width=sc(13))  # belt strap
    d.polygon(pts([(hx - 34, hy + 44), (hx + 20, hy + 40), (hx + 12, hy + 112), (hx - 26, hy + 114)]),
              fill=(122, 76, 42, 255))
    d.polygon(pts([(hx - 34, hy + 44), (hx + 20, hy + 40), (hx + 12, hy + 112), (hx - 26, hy + 114)]),
              outline=(78, 46, 24, 255), width=sc(6))
    d.line(pts([(hx - 32, hy + 60), (hx + 18, hy + 56)]), fill=(78, 46, 24, 255), width=sc(6))
    d.ellipse(box(hx - 18, hy + 72, hx + 4, hy + 94), fill=(240, 196, 96, 255))  # buckle dot
    # short arm from bumper to brush hub
    d.line(pts([(vx + 176, vy + 52), (hx, hy)]), fill=(90, 98, 110, 255), width=sc(17))
    for a in (-96, -72, -48, -24, 0, 24):  # bristle fingers fanned upward
        rad = math.radians(a)
        x2, y2 = hx + 66 * math.cos(rad), hy + 66 * math.sin(rad)
        d.line(pts([(hx, hy), (x2, y2)]), fill=(244, 200, 100, 255), width=sc(10))
        d.ellipse(box(x2 - 8, y2 - 8, x2 + 8, y2 + 8), fill=(250, 216, 130, 255))
    d.ellipse(box(hx - 20, hy - 20, hx + 20, hy + 20), fill=(64, 72, 84, 255))
    d.ellipse(box(hx - 20, hy - 20, hx + 20, hy + 20), outline=(34, 38, 46, 255), width=sc(5))
    d.ellipse(box(hx - 8, hy - 8, hx + 8, hy + 8), fill=(240, 196, 96, 255))

    # tiny tilted cowboy hat on the turret
    hat_cx, hat_cy, tilt = vx - 48, vy - 164, -13
    hat = Image.new("RGBA", (sc(340), sc(220)), (0, 0, 0, 0))
    hd = ImageDraw.Draw(hat)
    hd.ellipse([sc(8), sc(96), sc(332), sc(196)], fill=(146, 92, 48, 255))                 # brim
    hd.ellipse([sc(8), sc(96), sc(332), sc(196)], outline=(96, 58, 28, 255), width=sc(7))
    hd.pieslice([sc(88), sc(6), sc(252), sc(190)], start=180, end=360, fill=(168, 108, 58, 255))  # crown
    hd.rectangle([sc(88), sc(96), sc(252), sc(140)], fill=(168, 108, 58, 255))
    hd.rectangle([sc(88), sc(112), sc(252), sc(140)], fill=(92, 52, 30, 255))               # band
    hd.ellipse([sc(196), sc(114), sc(224), sc(138)], fill=(244, 200, 100, 255))             # badge dot
    hd.arc([sc(104), sc(22), sc(236), sc(150)], start=180, end=330, fill=(210, 150, 92, 255), width=sc(9))
    hat = hat.resize((sc(216), sc(140)), Image.LANCZOS)  # tiny hat, turret stays visible
    hat = hat.rotate(tilt, resample=Image.BICUBIC, expand=True)
    img.paste(hat, (sc(hat_cx) - hat.width // 2, sc(hat_cy) - hat.height // 2), hat)
    d = ImageDraw.Draw(img, "RGBA")

    puff(96, 848, 30, 70)

    # ============================================================
    # THE SOCK (right, large) — reared up, defiant
    # ============================================================
    # body outline: cuff top, leg leaning left, heel spur right, toe planted left
    sock = [(742, 300), (858, 286), (884, 330), (872, 520), (896, 640), (946, 742),
            (934, 806), (846, 828), (700, 830), (618, 824), (600, 782), (636, 742),
            (712, 716), (724, 560), (716, 400), (724, 330)]
    d.polygon(pts(sock), fill=(64, 140, 150, 255))
    d.polygon(pts(sock), outline=(30, 74, 84, 255), width=sc(9))
    # belly shading + highlight (lumpy)
    d.polygon(pts([(742, 330), (800, 320), (792, 700), (724, 716), (716, 420)]), fill=(96, 178, 186, 160))
    d.polygon(pts([(846, 320), (884, 340), (872, 540), (900, 660), (846, 640), (838, 420)]), fill=(44, 108, 120, 170))
    for lx, ly, lr in ((760, 470, 34), (820, 580, 40), (752, 640, 30)):  # lumps
        d.ellipse(box(lx - lr, ly - lr, lx + lr, ly + lr), fill=(110, 192, 198, 90))
    # knit rows
    for yy in range(430, 710, 34):
        d.arc(box(716, yy - 26, 884, yy + 30), start=15, end=165, fill=(40, 104, 116, 150), width=sc(5))
    # heel patch inside the right edge + spur cocked like a boot spur
    d.pieslice(box(832, 676, 940, 830), start=-58, end=78, fill=(238, 150, 74, 255))
    d.arc(box(832, 676, 940, 830), start=-58, end=78, fill=(30, 74, 84, 255), width=sc(6))
    sx, sy = 940, 790  # spur star
    star = []
    for i in range(12):
        a = math.radians(i * 30)
        r = 34 if i % 2 == 0 else 15
        star.append((sx + r * math.cos(a), sy + r * math.sin(a)))
    d.polygon(pts(star), fill=(244, 200, 100, 255))
    d.polygon(pts(star), outline=(146, 96, 36, 255), width=sc(5))
    d.ellipse(box(sx - 9, sy - 9, sx + 9, sy + 9), fill=(146, 96, 36, 255))
    # toe cap planted toward the vacuum, kept inside the foot outline
    d.pieslice(box(606, 738, 740, 844), start=98, end=266, fill=(238, 150, 74, 255))
    d.arc(box(606, 738, 740, 844), start=98, end=266, fill=(30, 74, 84, 255), width=sc(6))
    for i in range(3):  # toe grip lines
        d.arc(box(620 + i * 15, 750 + i * 6, 728, 834 - i * 6), start=112, end=248,
              fill=(196, 104, 48, 200), width=sc(5))
    # stitched patch and a loose thread: unmistakably a worn sock
    d.rounded_rectangle(box(788, 606, 852, 664), radius=sc(10), fill=(238, 196, 110, 255))
    d.rounded_rectangle(box(788, 606, 852, 664), radius=sc(10), outline=(30, 74, 84, 255), width=sc(5))
    for xx in range(798, 848, 14):
        d.line(pts([(xx, 614), (xx + 7, 614)]), fill=(160, 64, 52, 255), width=sc(4))
        d.line(pts([(xx, 656), (xx + 7, 656)]), fill=(160, 64, 52, 255), width=sc(4))
    d.line(pts([(724, 664), (692, 690), (700, 722), (676, 744)]), fill=(252, 232, 196, 255), width=sc(5))
    # striped cuff = bandana, with knot tails flying right
    d.polygon(pts([(714, 292), (884, 278), (894, 392), (722, 408)]), fill=(214, 64, 58, 255))
    d.polygon(pts([(714, 292), (884, 278), (894, 392), (722, 408)]), outline=(30, 74, 84, 255), width=sc(8))
    for i, yy in enumerate((318, 348, 378)):
        d.line(pts([(720, yy + 8), (890, yy - 6)]), fill=(252, 232, 196, 255), width=sc(13))
    d.polygon(pts([(880, 300), (950, 268), (930, 330), (888, 352)]), fill=(214, 64, 58, 255))  # tail 1
    d.polygon(pts([(880, 300), (950, 268), (930, 330), (888, 352)]), outline=(122, 32, 30, 255), width=sc(6))
    d.polygon(pts([(886, 348), (942, 358), (906, 416), (884, 392)]), fill=(196, 52, 48, 255))  # tail 2
    d.polygon(pts([(886, 348), (942, 358), (906, 416), (884, 392)]), outline=(122, 32, 30, 255), width=sc(6))
    d.ellipse(box(862, 306, 904, 350), fill=(160, 40, 38, 255))  # knot
    # cuff opening shadow
    d.ellipse(box(736, 272, 868, 312), fill=(34, 66, 74, 255))
    d.ellipse(box(752, 280, 852, 306), fill=(18, 40, 46, 255))

    # sock face: narrowed glare left, gritted mouth, raised brow ridge
    gx, gy = 762, 472
    d.line(pts([(716, gy - 58), (800, gy - 34)]), fill=(30, 74, 84, 255), width=sc(15))  # brow sloping down-left
    d.ellipse(box(gx - 42, gy - 26, gx + 30, gy + 26), fill=(252, 248, 238, 255))
    d.ellipse(box(gx - 42, gy - 26, gx + 30, gy + 26), outline=(30, 74, 84, 255), width=sc(6))
    d.pieslice(box(gx - 42, gy - 30, gx + 30, gy + 18), start=180, end=360, fill=(64, 140, 150, 255))  # heavy lid
    d.ellipse(box(gx - 38, gy - 12, gx - 8, gy + 20), fill=(20, 24, 28, 255))  # pupil hard left
    d.ellipse(box(gx - 30, gy - 8, gx - 20, gy + 2), fill=(255, 255, 255, 255))
    # second eye peeking, smaller
    d.ellipse(box(818, gy - 18, 862, gy + 16), fill=(252, 248, 238, 255))
    d.ellipse(box(818, gy - 18, 862, gy + 16), outline=(30, 74, 84, 255), width=sc(5))
    d.ellipse(box(820, gy - 8, 842, gy + 12), fill=(20, 24, 28, 255))
    # gritted zigzag mouth
    mouth = [(724, 560), (744, 546), (762, 562), (782, 548), (800, 562), (820, 550)]
    d.line(pts(mouth), fill=(26, 58, 66, 255), width=sc(10))
    # sweat drop of tension
    d.polygon(pts([(700, 430), (722, 478), (678, 478)]), fill=(150, 216, 240, 235))
    d.ellipse(box(678, 462, 722, 500), fill=(150, 216, 240, 235))
    d.ellipse(box(690, 470, 702, 486), fill=(255, 255, 255, 220))

    puff(640, 856, 26, 65)
    puff(936, 852, 30, 70)

    # ---- tumbleweed of dust and lint rolling between them ----
    tx, ty = 562, 822
    puff(tx, ty + 38, 38, 60)
    for i in range(26):
        a = rng.uniform(0, math.tau)
        r1, r2 = rng.uniform(5, 20), rng.uniform(28, 48)
        x1, y1 = tx + r1 * math.cos(a), ty + r1 * math.sin(a) * 0.82
        x2, y2 = tx + r2 * math.cos(a + rng.uniform(-0.5, 0.5)), ty + r2 * math.sin(a) * 0.82
        mx, my = (x1 + x2) / 2 + rng.uniform(-16, 16), (y1 + y2) / 2 + rng.uniform(-16, 16)
        d.line(pts([(x1, y1), (mx, my), (x2, y2)]), fill=(170, 128, 78, 240), width=sc(7))
    for i in range(8):  # lint fluffs
        a = rng.uniform(0, math.tau)
        r = rng.uniform(14, 42)
        cx, cy = tx + r * math.cos(a), ty + r * math.sin(a) * 0.8
        rr = rng.uniform(7, 15)
        d.ellipse(box(cx - rr, cy - rr, cx + rr, cy + rr), fill=(232, 206, 164, 140))
    # motion arcs behind tumbleweed
    for r in (78, 102):
        d.arc(box(tx - r, ty - r * 0.8, tx + r, ty + r * 0.8), start=140, end=225,
              fill=(150, 104, 62, 160), width=sc(6))

    # floating dust motes in the light
    for _ in range(70):
        x, y = rng.uniform(60, 960), rng.uniform(80, 700)
        r = rng.uniform(2, 5)
        d.ellipse(box(x - r, y - r, x + r, y + r), fill=(255, 246, 214, rng.randint(70, 160)))

    # warm vignette
    vig = Image.new("L", img.size, 0)
    vd = ImageDraw.Draw(vig)
    vd.ellipse(box(-260, -200, W + 260, H + 240), fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(sc(120)))
    dark = Image.new("RGB", img.size, (96, 48, 30))
    img = Image.composite(img, dark, vig)

    out = img.resize((W, H), Image.LANCZOS).convert("RGB")
    try:
        os.makedirs("/output", exist_ok=True)
        out.save("/output/entry.png", optimize=True)
    except OSError:
        out.save("./entry.png", optimize=True)


if __name__ == "__main__":
    main()
