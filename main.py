"""Chin up beside one toppled pot, soil pawprints, a flower on one ear.

Pure standard-library deterministic rasterizer, wordless by design: a
huge tuxedo cat sits proudly, chin lifted and eyes cast innocently
skyward, one paw resting on the rim of the flowerpot it has just
overturned. Soil fans across the tiles, the plant sprawls, pawprints
trail through the mess, and a single flower has landed on the cat's
ear. Drawn shape by shape at twice final size, box downsampled,
PNG-encoded with zlib. No text, no captions, no speech bubbles.
"""

import math
import os
import struct
import zlib

S = 2
W = H = 1024
SW, SH = W * S, H * S
buf = bytearray(SW * SH * 3)


def span(y, x0, x1, c):
    if y < 0 or y >= SH:
        return
    x0 = max(0, int(x0))
    x1 = min(SW - 1, int(x1))
    if x1 < x0:
        return
    i = (y * SW + x0) * 3
    buf[i:i + (x1 - x0 + 1) * 3] = bytes(c) * (x1 - x0 + 1)


def rect(x0, y0, x1, y1, c):
    for y in range(int(y0 * S), int((y1 + 1) * S)):
        span(y, x0 * S, (x1 + 1) * S - 1, c)


def ell(cx, cy, rx, ry, c, rot=0.0):
    if rot == 0.0:
        for yy in range(int((cy - ry) * S), int((cy + ry) * S) + 1):
            t = ((yy / S - cy) / ry) ** 2
            if t >= 1:
                continue
            dx = rx * math.sqrt(1 - t)
            span(yy, (cx - dx) * S, (cx + dx) * S, c)
    else:
        r = max(rx, ry)
        cs, sn = math.cos(rot), math.sin(rot)
        for yy in range(int((cy - r) * S), int((cy + r) * S) + 1):
            for xx in range(int((cx - r) * S), int((cx + r) * S) + 1):
                px, py = xx / S - cx, yy / S - cy
                u = (px * cs + py * sn) / rx
                v = (-px * sn + py * cs) / ry
                if u * u + v * v <= 1:
                    i = (yy * SW + xx) * 3
                    buf[i:i + 3] = bytes(c)


def poly(pts, c):
    ys = [p[1] for p in pts]
    for yy in range(int(min(ys) * S), int(max(ys) * S) + 1):
        y = yy / S
        xs = []
        for i in range(len(pts)):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % len(pts)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            span(yy, xs[i] * S, xs[i + 1] * S, c)


def line(x1, y1, x2, y2, w, c):
    n = max(2, int(math.hypot(x2 - x1, y2 - y1) / 3))
    for i in range(n + 1):
        t = i / n
        ell(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, w / 2, w / 2, c)


def arc(cx, cy, rx, ry, a0, a1, w, c):
    n = max(8, int(abs(a1 - a0) * max(rx, ry) / 3))
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n
        ell(cx + rx * math.cos(a), cy + ry * math.sin(a), w / 2, w / 2, c)


def blob(cx, cy, rx, ry, c, wob):
    pts = []
    for i in range(48):
        a = i / 48 * 2 * math.pi
        k = 1 + sum(wob[j] * math.sin(a * (j + 2) + j * 1.7) for j in range(len(wob)))
        pts.append((cx + rx * k * math.cos(a), cy + ry * k * math.sin(a)))
    poly(pts, c)


def pawprint(cx, cy, s, ang, c):
    cs, sn = math.cos(ang), math.sin(ang)
    def at(dx, dy, rx, ry):
        ell(cx + dx * cs - dy * sn, cy + dx * sn + dy * cs, rx, ry, c, ang)
    at(0, 6 * s, 17 * s, 13 * s)
    for dx, dy in ((-20, -8), (-7, -15), (7, -15), (20, -8)):
        at(dx * s, dy * s, 6.5 * s, 8.5 * s)


def flower(cx, cy, r, petal, centre):
    for i in range(6):
        a = i / 6 * 2 * math.pi
        ell(cx + r * 0.95 * math.cos(a), cy + r * 0.95 * math.sin(a),
            r * 0.72, r * 0.5, petal, a)
    ell(cx, cy, r * 0.55, r * 0.55, centre)


INK = (52, 42, 44)
BLACK = (56, 54, 68)
BLACK_L = (84, 82, 100)
WHITE = (255, 251, 242)
PINK = (244, 139, 152)
TERRA = (196, 96, 58)
TERRA_D = (158, 68, 40)
TERRA_L = (224, 134, 86)
SOIL = (96, 64, 40)
SOIL_D = (66, 42, 26)
SOIL_L = (140, 102, 66)
LEAF = (74, 160, 92)
LEAF_D = (48, 124, 70)


def background():
    for y in range(0, 648):
        t = y / 648
        c = tuple(int(a + (b - a) * t) for a, b in zip((196, 236, 220), (240, 244, 196)))
        rect(0, y, 1024, y, c)
    ell(906, 112, 58, 58, (255, 224, 120))           # sun
    ell(906, 112, 44, 44, (255, 238, 160))
    blob(150, 110, 120, 36, WHITE, [0.10, 0.06])     # clouds
    blob(560, 76, 96, 28, WHITE, [0.08, 0.05])
    # garden fence
    for x in range(-20, 1040, 118):
        rect(x, 330, x + 112, 648, (222, 188, 146))
        poly([(x, 330), (x + 56, 292), (x + 112, 330)], (222, 188, 146))
        rect(x, 330, x + 8, 648, (196, 160, 116))
    rect(0, 404, 1024, 428, (202, 166, 122))
    rect(0, 552, 1024, 576, (202, 166, 122))
    # bushes spilling over the fence
    for cx, cy, rx, ry in ((70, 330, 130, 74), (300, 306, 110, 62),
                            (760, 314, 120, 66), (980, 336, 110, 70)):
        blob(cx, cy, rx, ry, LEAF_D, [0.14, 0.08])
        blob(cx - 14, cy - 16, rx * 0.78, ry * 0.72, LEAF, [0.14, 0.08])
    for x, y in ((60, 312), (150, 344), (292, 292), (756, 300), (852, 332), (968, 318)):
        flower(x, y, 15, (248, 170, 190), (255, 214, 110))
    # patio tiles
    for y in range(648, 1024):
        t = (y - 648) / 376
        c = tuple(int(a + (b - a) * t) for a, b in zip((232, 176, 132), (198, 132, 92)))
        rect(0, y, 1024, y, c)
    rect(0, 640, 1024, 654, (170, 112, 74))
    for x in range(-160, 1240, 196):
        line(x, 1024, x + 110, 654, 6, (178, 120, 80))
    for y in (742, 848, 948):
        line(0, y, 1024, y, 5, (178, 120, 80))
    # butterflies
    for x, y, c in ((668, 132, (150, 110, 220)), (96, 196, (248, 150, 90))):
        ell(x - 27, y - 12, 30, 17, c, -0.6)
        ell(x + 27, y - 12, 30, 17, c, 0.6)
        ell(x - 20, y + 16, 21, 13, c, 0.5)
        ell(x + 20, y + 16, 21, 13, c, -0.5)
        ell(x - 30, y - 14, 8, 6, WHITE)
        ell(x + 30, y - 14, 8, 6, WHITE)
        line(x, y - 22, x, y + 26, 9, INK)


def mess():
    # soil fan bursting from the pot mouth across the foreground
    blob(772, 922, 340, 122, SOIL_D, [0.12, 0.08, 0.05])
    blob(762, 910, 318, 108, SOIL, [0.12, 0.08, 0.05])
    blob(680, 888, 180, 46, SOIL_L, [0.14, 0.07])
    for x, y, r in ((520, 856, 17), (468, 916, 12), (986, 836, 14), (936, 788, 10),
                    (612, 812, 9), (1006, 922, 11), (700, 972, 13), (862, 966, 10)):
        ell(x, y, r, r * 0.6, SOIL_D)
    for x, y in ((640, 902), (742, 946), (848, 896), (922, 944), (596, 948)):
        ell(x, y, 12, 7, SOIL_L)                     # pebbles in the soil
    # pawprints through the soil, trailing back to the cat
    for x, y, s, a in ((916, 962, 1.08, -0.6), (820, 926, 1.0, -1.0),
                       (730, 964, 0.94, -0.5), (648, 928, 0.88, -0.95)):
        pawprint(x, y, s, a, (196, 158, 110))
    # broken terracotta shards
    poly([(560, 884), (622, 862), (606, 906)], TERRA)
    poly([(968, 880), (1012, 902), (962, 916)], TERRA_D)
    poly([(648, 846), (688, 836), (672, 868)], TERRA_L)
    # overturned flowerpot on its side, mouth spilling right-down
    ell(788, 830, 158, 36, (150, 98, 64))            # shadow
    poly([(656, 692), (862, 652), (898, 812), (684, 854)], TERRA)
    ell(668, 772, 42, 80, TERRA_D)                   # base end
    ell(668, 772, 23, 48, (120, 54, 32))
    poly([(686, 722), (866, 684), (874, 722), (692, 762)], TERRA_L)
    poly([(694, 798), (882, 764), (890, 798), (700, 834)], TERRA_D)
    ell(882, 732, 56, 84, TERRA_L)                   # rim
    ell(882, 732, 45, 70, TERRA_D)
    ell(882, 732, 36, 59, SOIL_D)                    # soil in the mouth
    blob(890, 792, 52, 34, SOIL, [0.16, 0.08])       # soil pouring out
    # the plant, sprawled out of the pot across the tiles
    for x2, y2 in ((944, 852), (972, 786), (916, 900), (962, 896)):
        line(890, 758, x2, y2, 11, LEAF_D)
    for x, y, a in ((930, 834, -0.7), (962, 772, -1.1), (904, 886, -0.4),
                    (950, 884, 0.3), (978, 836, -0.9), (896, 812, -1.4)):
        ell(x, y, 19, 44, LEAF, a)
        ell(x, y, 8, 32, LEAF_D, a)
    flower(944, 852, 29, (248, 120, 160), (255, 214, 110))
    flower(974, 786, 23, (255, 190, 80), (248, 120, 90))
    flower(914, 906, 21, (248, 170, 190), (255, 214, 110))
    # leaves still falling through the air
    ell(648, 536, 13, 32, LEAF, 0.8)
    line(630, 512, 666, 560, 5, LEAF_D)
    ell(742, 452, 11, 25, LEAF_D, -0.7)
    line(728, 434, 756, 470, 4, LEAF)


def cat():
    # tail curled primly round the front, white tip tucked at the side
    arc(384, 884, 302, 98, 0.18, 3.02, 58, BLACK)
    ell(94, 908, 40, 30, WHITE, -0.4)
    # body, chest puffed out
    ell(384, 682, 248, 290, BLACK)
    ell(384, 700, 156, 238, WHITE)
    ell(384, 560, 120, 110, WHITE)
    # hind paws, soil-dusted
    ell(232, 940, 92, 42, BLACK)
    ell(540, 940, 92, 42, BLACK)
    ell(232, 950, 58, 26, WHITE)
    ell(540, 950, 58, 26, WHITE)
    for x in (202, 240, 510, 548):
        line(x, 926, x, 958, 6, (190, 180, 170))
    # left front leg planted like a statue
    line(312, 706, 308, 924, 90, BLACK_L)
    line(312, 706, 308, 924, 78, BLACK)
    ell(308, 936, 58, 34, WHITE)
    for x in (284, 312, 340):
        line(x, 918, x, 948, 6, (190, 180, 170))
    # ears
    poly([(232, 296), (192, 92), (352, 192)], BLACK)
    poly([(536, 296), (576, 92), (416, 192)], BLACK)
    poly([(242, 268), (224, 148), (318, 206)], PINK)
    poly([(526, 268), (544, 148), (450, 206)], PINK)
    # head held high, chin lifted
    ell(384, 356, 226, 206, BLACK)
    ell(384, 436, 138, 94, WHITE)                    # muzzle
    ell(384, 250, 90, 60, BLACK)                     # forehead sheen base
    arc(384, 330, 196, 176, 3.7, 5.7, 16, BLACK_L)   # sheen
    # serenely raised brows
    arc(294, 282, 60, 32, 3.5, 5.9, 12, WHITE)
    arc(474, 282, 60, 32, 3.5, 5.9, 12, WHITE)
    # wide amber eyes cast innocently skyward, away from the pot
    for cx in (294, 474):
        ell(cx, 356, 64, 74, WHITE)
        ell(cx - 22, 330, 29, 37, (240, 166, 60))
        ell(cx - 24, 330, 15, 26, (24, 24, 28))
        ell(cx - 34, 312, 10, 13, WHITE)
        ell(cx - 12, 350, 5, 6, WHITE)
        arc(cx, 356, 64, 74, 3.4, 6.0, 9, INK)
    # nose up, small smug smile
    poly([(362, 428), (406, 428), (384, 454)], PINK)
    line(384, 454, 384, 472, 7, INK)
    arc(362, 470, 24, 15, 0.3, 2.7, 7, INK)
    arc(406, 470, 24, 15, 0.4, 2.9, 7, INK)
    ell(276, 462, 32, 17, (250, 180, 170))
    ell(492, 462, 32, 17, (250, 180, 170))
    for dy in (-14, 4, 22):
        line(256, 446 + dy, 92, 428 + dy * 2, 6, WHITE)
        line(512, 446 + dy, 676, 428 + dy * 2, 6, WHITE)
    # the flower that landed on one ear
    flower(548, 150, 34, (248, 120, 160), (255, 214, 110))
    ell(516, 190, 13, 30, LEAF, 0.7)
    # soil evidence on the white chest
    for x, y, r in ((438, 618, 14), (478, 656, 10), (416, 668, 8), (458, 700, 9),
                    (498, 694, 7), (430, 728, 7), (520, 442, 9), (542, 472, 7),
                    (402, 622, 7), (486, 736, 8), (448, 764, 6)):
        ell(x, y, r, r * 0.8, SOIL)
    # right front leg resting proprietorially on the pot rim
    line(504, 688, 706, 692, 86, BLACK_L)
    line(504, 688, 706, 692, 74, BLACK)
    ell(722, 690, 58, 38, WHITE, -0.12)
    for dx in (-28, 0, 28):
        line(722 + dx, 668, 726 + dx, 702, 7, (190, 180, 170))
    pawprint(722, 686, 0.55, 0.4, SOIL)              # soil on the guilty paw


def main():
    background()
    mess()
    cat()
    # four more soil pawprints walking off toward the viewer
    pawprint(640, 990, 0.95, 2.7, (196, 158, 110))
    for x, y, s, a in ((486, 1002, 1.0, 3.1), (372, 986, 1.05, 2.75),
                       (252, 1004, 1.1, 3.05)):
        pawprint(x, y, s, a, SOIL_D)
    out = bytearray(W * H * 3)
    for y in range(H):
        for x in range(W):
            i = (y * W + x) * 3
            for ch in range(3):
                a = buf[((2 * y) * SW + 2 * x) * 3 + ch]
                b = buf[((2 * y) * SW + 2 * x + 1) * 3 + ch]
                c = buf[((2 * y + 1) * SW + 2 * x) * 3 + ch]
                d = buf[((2 * y + 1) * SW + 2 * x + 1) * 3 + ch]
                out[i + ch] = (a + b + c + d) // 4
    raw = b"".join(b"\x00" + bytes(out[y * W * 3:(y + 1) * W * 3]) for y in range(H))

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    dest = os.path.join(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"), "entry.png")
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    with open(dest, "wb") as f:
        f.write(png)
    print(dest, len(png))


if __name__ == "__main__":
    main()
