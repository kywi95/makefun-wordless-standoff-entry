#!/usr/bin/env python3
"""Wordless Standoff: a robot vacuum faces one stubborn sock at high noon.

Draws one square, text-free visual-comedy scene entirely with Pillow shapes
and writes it to /output/entry.png (falling back to ./output/entry.png).
No network, no fonts, no words anywhere in the picture.
"""

import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter

S = 2  # supersampling factor; final image is 1024x1024
W = H = 1024


def sc(v):
    return int(round(v * S))


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def pts(points):
    return [(sc(x), sc(y)) for x, y in points]


def chaikin(points, iterations=3, closed=True):
    """Corner-cut a polygon into a smooth closed curve."""
    p = [(float(x), float(y)) for x, y in points]
    for _ in range(iterations):
        out = []
        n = len(p)
        rng = range(n) if closed else range(n - 1)
        if not closed:
            out.append(p[0])
        for i in rng:
            a = p[i]
            b = p[(i + 1) % n]
            out.append((a[0] * 0.75 + b[0] * 0.25, a[1] * 0.75 + b[1] * 0.25))
            out.append((a[0] * 0.25 + b[0] * 0.75, a[1] * 0.25 + b[1] * 0.75))
        if not closed:
            out.append(p[-1])
        p = out
    return p


def smooth_poly(d, points, fill=None, outline=None, width=1):
    d.polygon(pts(chaikin(points)), fill=fill)
    if outline:
        d.line(pts(chaikin(points)) + [pts(chaikin(points))[0]],
               fill=outline, width=sc(width), joint="curve")


def thick_line(d, points, fill, width):
    d.line(pts(points), fill=fill, width=sc(width), joint="curve")
    r = width / 2
    for x, y in (points[0], points[-1]):
        d.ellipse(box(x - r, y - r, x + r, y + r), fill=fill)


INK = (43, 32, 38)
CREAM = (250, 238, 214)


def draw_room(d, img):
    # Wall: warm plaster with a soft vertical gradient.
    for y in range(0, 640, 4):
        t = y / 640
        c = (int(243 - 18 * t), int(214 - 26 * t), int(164 - 30 * t))
        d.rectangle(box(0, y, W, y + 4), fill=c)
    # Floorboards in perspective.
    d.rectangle(box(0, 640, W, H), fill=(146, 86, 48))
    for i, y in enumerate(range(664, 1024, 52)):
        d.line([(0, sc(y)), (sc(W), sc(y))], fill=(112, 62, 34), width=sc(4))
    for x_top, x_bot in [(-260, -420), (60, -60), (330, 300), (512, 512),
                         (694, 724), (964, 1084), (1284, 1444)]:
        d.line(pts([(x_top, 640), (x_bot, 1024)]), fill=(118, 68, 38), width=sc(4))
    d.rectangle(box(0, 622, W, 646), fill=(196, 146, 96))  # baseboard
    d.line([(0, sc(622)), (sc(W), sc(622))], fill=(150, 104, 62), width=sc(4))


def draw_window(d):
    # Big window behind the duelists: desert sunset outside, living room inside.
    d.rounded_rectangle(box(306, 56, 718, 566), radius=sc(26),
                        fill=(94, 58, 40))
    # Sky gradient bands.
    bands = [(255, 176, 92), (252, 152, 84), (244, 124, 82),
             (226, 102, 92), (196, 92, 104)]
    for i, c in enumerate(bands):
        y0 = 76 + i * 94
        d.rectangle(box(326, y0, 698, min(y0 + 94, 546)), fill=c)
    # Low sun dead centre, right between the two rivals.
    d.ellipse(box(512 - 118, 372 - 118, 512 + 118, 372 + 118),
              fill=(255, 214, 120))
    d.ellipse(box(512 - 92, 372 - 92, 512 + 92, 372 + 92),
              fill=(255, 228, 150))
    # Mesas and a cactus silhouette on the horizon.
    d.polygon(pts([(326, 546), (326, 452), (392, 452), (420, 486),
                   (486, 486), (512, 546)]), fill=(150, 74, 72))
    d.polygon(pts([(698, 546), (698, 436), (632, 436), (604, 478),
                   (548, 478), (524, 546)]), fill=(138, 66, 70))
    thick_line(d, [(656, 512), (656, 448)], (110, 52, 58), 15)
    thick_line(d, [(656, 478), (632, 478), (632, 456)], (110, 52, 58), 11)
    thick_line(d, [(656, 492), (680, 492), (680, 470)], (110, 52, 58), 11)
    # Window cross frame.
    d.rectangle(box(500, 76, 524, 546), fill=(94, 58, 40))
    d.rectangle(box(326, 300, 698, 322), fill=(94, 58, 40))
    d.rounded_rectangle(box(306, 56, 718, 566), radius=sc(26),
                        outline=(70, 42, 30), width=sc(6))
    # Curtains pulled to the sides like theatre drapes for the showdown.
    for flip in (1, -1):
        cx = 512 + flip * 238
        curtain = [(cx - flip * 58, 40), (cx + flip * 66, 40),
                   (cx + flip * 40, 300), (cx + flip * 74, 560),
                   (cx - flip * 30, 560), (cx - flip * 6, 300)]
        smooth_poly(d, curtain, fill=(128, 52, 56), outline=(92, 36, 42), width=5)
        for k in range(3):
            off = -30 + k * 30
            thick_line(d, [(cx + flip * off, 60),
                           (cx + flip * (off * 0.5), 300),
                           (cx + flip * (off + 8), 540)],
                       (104, 40, 46), 7)
    d.line(pts([(196, 44), (828, 44)]), fill=(70, 42, 30), width=sc(10))
    for x in (196, 828):
        d.ellipse(box(x - 15, 29, x + 15, 59), fill=(70, 42, 30))


def draw_rug(d):
    rug = [(238, 664), (786, 664), (952, 992), (72, 992)]
    smooth_poly(d, rug, fill=(158, 56, 50), outline=(104, 34, 36), width=6)
    inner = [(272, 692), (752, 692), (884, 962), (140, 962)]
    d.line(pts(inner + [inner[0]]), fill=(238, 198, 138), width=sc(7),
           joint="curve")
    inner2 = [(306, 716), (718, 716), (818, 934), (206, 934)]
    d.line(pts(inner2 + [inner2[0]]), fill=(64, 110, 108), width=sc(6),
           joint="curve")
    # Diamond pattern down the middle of the rug, like a duelling ground.
    for cx, cy, r in [(512, 742, 26), (512, 822, 34), (512, 908, 40)]:
        d.polygon(pts([(cx, cy - r), (cx + r * 1.5, cy), (cx, cy + r),
                       (cx - r * 1.5, cy)]), outline=(238, 198, 138), width=sc(5))
    # Fringe along the near edge.
    for x in range(150, 886, 30):
        thick_line(d, [(x, 988), (x - 4, 1008)], (222, 192, 146), 5)


def draw_shadows(img):
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(sh)
    # Long evening shadows raking toward the viewer.
    d.polygon(pts([(150, 812), (470, 812), (640, 1010), (240, 1010)]),
              fill=(60, 28, 30, 96))
    d.polygon(pts([(620, 846), (820, 846), (980, 1010), (760, 1010)]),
              fill=(60, 28, 30, 96))
    d.ellipse(box(84, 786, 540, 884), fill=(60, 28, 30, 110))
    d.ellipse(box(566, 818, 856, 892), fill=(60, 28, 30, 110))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(sc(7))))


def cowboy_hat(d, cx, cy, w, tilt=0):
    """A little stetson, drawn tilted, sitting on (cx, cy)."""
    ang = math.radians(tilt)

    def rot(x, y):
        return (cx + x * math.cos(ang) - y * math.sin(ang),
                cy + x * math.sin(ang) + y * math.cos(ang))

    brim = [rot(-w, 0), rot(-w * 0.55, -w * 0.20), rot(0, -w * 0.10),
            rot(w * 0.55, -w * 0.20), rot(w, 0), rot(w * 0.55, w * 0.22),
            rot(0, w * 0.30), rot(-w * 0.55, w * 0.22)]
    smooth_poly(d, brim, fill=(122, 76, 44), outline=(84, 50, 30), width=5)
    crown = [rot(-w * 0.52, -w * 0.06), rot(-w * 0.46, -w * 0.62),
             rot(-w * 0.16, -w * 0.78), rot(0, -w * 0.62),
             rot(w * 0.16, -w * 0.78), rot(w * 0.46, -w * 0.62),
             rot(w * 0.52, -w * 0.06)]
    smooth_poly(d, crown, fill=(142, 90, 52), outline=(84, 50, 30), width=5)
    band = [rot(-w * 0.52, -w * 0.06), rot(w * 0.52, -w * 0.06),
            rot(w * 0.50, -w * 0.24), rot(-w * 0.50, -w * 0.24)]
    d.polygon(pts(band), fill=(70, 44, 34))


def angry_eyes(d, x1, x2, y, r, look):
    """Two glaring eyes; `look` is -1 (left) or +1 (right)."""
    for x in (x1, x2):
        d.ellipse(box(x - r, y - r * 1.15, x + r, y + r * 1.15),
                  fill=(255, 252, 244), outline=INK, width=sc(5))
        px, py = x + look * r * 0.42, y + r * 0.08
        d.ellipse(box(px - r * 0.42, py - r * 0.42, px + r * 0.42,
                      py + r * 0.42), fill=INK)
        d.ellipse(box(px - r * 0.16, py - r * 0.30, px + r * 0.02,
                      py - r * 0.12), fill=(255, 255, 255))
    # Brows slanting down toward the rival.
    inner = (x1 + x2) / 2
    for x in (x1, x2):
        side = 1 if x > inner else -1
        # Brow drops on the side facing the opponent.
        drop = look * side
        thick_line(d, [(x - side * r * 1.05, y - r * 1.55 - drop * r * 0.35),
                       (x + side * r * 1.05, y - r * 1.55 + drop * r * 0.35)],
                   INK, 10)


def draw_vacuum(d):
    # Round robot vacuum, left of frame, nose pointed at the sock.
    body = (38, 66, 78)
    # Side wall of the disc.
    d.pieslice(box(96, 612, 528, 852), start=0, end=180, fill=(28, 46, 56))
    d.rectangle(box(96, 732, 528, 800), fill=(28, 46, 56))
    d.ellipse(box(96, 700, 528, 866), fill=(28, 46, 56))
    # Top deck.
    d.ellipse(box(96, 612, 528, 852), fill=body, outline=INK, width=sc(6))
    d.ellipse(box(132, 640, 492, 824), fill=(52, 84, 96))
    d.ellipse(box(176, 664, 448, 800), fill=(66, 104, 116))
    # Orange racing stripe sweeping toward the front.
    d.arc(box(150, 648, 474, 816), start=300, end=78,
          fill=(240, 140, 52), width=sc(16))
    # Front bumper / sensor strip on the right flank.
    d.arc(box(112, 624, 512, 840), start=322, end=52,
          fill=(18, 30, 38), width=sc(30))
    d.arc(box(126, 636, 498, 828), start=330, end=44,
          fill=(96, 200, 210), width=sc(7))
    # Lidar turret wearing the stetson.
    d.ellipse(box(196, 596, 330, 692), fill=(24, 40, 48), outline=INK, width=sc(5))
    d.ellipse(box(214, 606, 312, 672), fill=(86, 140, 150))
    d.ellipse(box(248, 620, 278, 646), fill=(190, 235, 240))
    cowboy_hat(d, 262, 612, 96, tilt=-7)
    # Power button and a tiny status light (no symbols, just dots).
    d.ellipse(box(356, 672, 392, 700), fill=(240, 140, 52), outline=INK, width=sc(4))
    d.ellipse(box(410, 684, 428, 698), fill=(140, 230, 170))
    # Glaring eyes on the front, locked on the sock.
    angry_eyes(d, 404, 466, 748, 27, look=1)
    # Grim little grille mouth under the eyes.
    for i in range(4):
        x = 408 + i * 18
        thick_line(d, [(x, 800), (x, 822)], (150, 190, 196), 6)
    # Side brush: the gunslinger hand, hovering by its holster, bristles fanned.
    thick_line(d, [(478, 818), (548, 862)], (24, 40, 48), 20)
    hub = (556, 866)
    for ang in range(-66, 82, 15):
        a = math.radians(ang)
        tip = (hub[0] + 80 * math.cos(a), hub[1] + 80 * math.sin(a) * 0.72)
        thick_line(d, [hub, tip], (250, 196, 84), 10)
    d.ellipse(box(hub[0] - 17, hub[1] - 17, hub[0] + 17, hub[1] + 17),
              fill=(240, 140, 52), outline=INK, width=sc(5))
    # Motion arcs: the brush hand twitches.
    for r in (86, 112):
        d.arc(box(hub[0] - r, hub[1] - r * 0.72, hub[0] + r,
                  hub[1] + r * 0.72), start=300, end=64,
              fill=(250, 238, 214), width=sc(6))
    # Dust puffs kicked up behind it, ready to charge.
    for cx, cy, r in [(92, 842, 34), (52, 866, 26), (128, 872, 24)]:
        d.ellipse(box(cx - r, cy - r * 0.7, cx + r, cy + r * 0.7),
                  fill=(236, 214, 182), outline=(198, 168, 132), width=sc(4))
    # One nervous sweat drop.
    drop = [(486, 664), (506, 700), (486, 716), (466, 700)]
    smooth_poly(d, drop, fill=(150, 216, 238), outline=(84, 150, 180), width=4)


def draw_sock(d):
    # One stubborn sock standing its ground, right of frame.
    sock = [(662, 330), (798, 330), (800, 560), (806, 664), (838, 748),
            (822, 844), (760, 864), (624, 864), (582, 834), (584, 782),
            (632, 736), (676, 696), (680, 620), (668, 500)]
    smooth_poly(d, sock, fill=CREAM, outline=INK, width=7)
    # Stripes clipped by eye to the leg.
    for y, c in [(452, (196, 64, 58)), (484, (64, 128, 130)),
                 (516, (196, 64, 58))]:
        d.rectangle(box(672, y, 800, y + 20), fill=c)
    # Re-outline the leg so stripes stay inside the silhouette.
    d.line(pts(chaikin(sock)) + [pts(chaikin(sock))[0]], fill=INK,
           width=sc(7), joint="curve")
    # Folded cuff.
    cuff = [(650, 318), (810, 318), (806, 412), (654, 412)]
    smooth_poly(d, cuff, fill=(196, 64, 58), outline=INK, width=6)
    for x in range(676, 798, 24):
        thick_line(d, [(x, 330), (x - 2, 400)], (158, 46, 44), 6)
    # Heel patch and toe cap, planted like a boot.
    heel = [(806, 690), (838, 752), (822, 844), (772, 862), (782, 752)]
    smooth_poly(d, heel, fill=(64, 128, 130), outline=INK, width=5)
    toe = [(650, 864), (600, 860), (582, 826), (588, 782), (622, 748),
           (652, 792), (654, 840)]
    smooth_poly(d, toe, fill=(196, 64, 58), outline=INK, width=5)
    # Sole line: this foot is NOT moving.
    thick_line(d, [(596, 864), (816, 864)], INK, 8)
    # Defiant face.
    angry_eyes(d, 706, 766, 548, 24, look=-1)
    thick_line(d, [(712, 596), (762, 590)], INK, 8)  # flat, unimpressed mouth
    # Arms: one akimbo, one hovering over a lint-ball holster.
    thick_line(d, [(798, 560), (872, 622), (834, 690)], INK, 15)
    d.ellipse(box(820, 672, 856, 708), fill=CREAM, outline=INK, width=sc(5))
    thick_line(d, [(676, 570), (612, 636), (634, 700)], INK, 15)
    d.ellipse(box(622, 684, 658, 720), fill=CREAM, outline=INK, width=sc(5))
    # The lint ball it might draw, holstered at its hip.
    for cx, cy, r in [(640, 736, 26), (622, 722, 18), (660, 720, 18)]:
        d.ellipse(box(cx - r, cy - r, cx + r, cy + r),
                  fill=(206, 198, 190), outline=(150, 140, 132), width=sc(4))
    cowboy_hat(d, 730, 322, 104, tilt=6)
    # Its own sweat drop: brave, not calm.
    drop = [(628, 452), (646, 484), (628, 498), (610, 484)]
    smooth_poly(d, drop, fill=(150, 216, 238), outline=(84, 150, 180), width=4)


def draw_lint_tumbleweed(d):
    # A dust bunny rolls through the middle of the standoff, western-style.
    rng = random.Random(7)
    cx, cy = 512, 938
    for _ in range(46):
        a = rng.uniform(0, math.tau)
        r1 = rng.uniform(6, 30)
        r2 = rng.uniform(26, 42)
        p1 = (cx + r1 * math.cos(a), cy + r1 * math.sin(a) * 0.78)
        p2 = (cx + r2 * math.cos(a + 0.7), cy + r2 * math.sin(a + 0.7) * 0.78)
        d.line(pts([p1, p2]), fill=(214, 204, 192), width=sc(5))
    for r in (24, 36):
        d.ellipse(box(cx - r, cy - r * 0.78, cx + r, cy + r * 0.78),
                  outline=(188, 176, 162), width=sc(5))
    # Little motion ticks behind it.
    for dx, dy in [(-86, -8), (-104, 12), (-80, 26)]:
        thick_line(d, [(cx + dx, cy + dy), (cx + dx + 34, cy + dy)],
                   (250, 238, 214), 6)


def draw_dust_motes(d):
    rng = random.Random(11)
    for _ in range(26):
        x = rng.uniform(40, 984)
        y = rng.uniform(90, 760)
        r = rng.uniform(1.5, 3.2)
        d.ellipse(box(x - r, y - r, x + r, y + r), fill=(246, 220, 172))


def main():
    img = Image.new("RGBA", (sc(W), sc(H)), (243, 214, 164, 255))
    d = ImageDraw.Draw(img)
    draw_room(d, img)
    draw_window(d)
    draw_rug(d)
    beam = Image.new("RGBA", img.size, (0, 0, 0, 0))
    bd = ImageDraw.Draw(beam)
    bd.polygon(pts([(360, 546), (664, 546), (820, 952), (204, 952)]),
               fill=(255, 196, 110, 52))
    img.alpha_composite(beam.filter(ImageFilter.GaussianBlur(sc(18))))
    draw_shadows(img)
    d = ImageDraw.Draw(img)
    draw_vacuum(d)
    draw_sock(d)
    draw_lint_tumbleweed(d)
    draw_dust_motes(d)

    out = img.convert("RGB").resize((W, H), Image.LANCZOS)
    try:
        os.makedirs("/output", exist_ok=True)
        path = "/output/entry.png"
        out.save(path)
    except OSError:
        os.makedirs("output", exist_ok=True)
        path = os.path.join("output", "entry.png")
        out.save(path)
    print(path)


if __name__ == "__main__":
    main()
