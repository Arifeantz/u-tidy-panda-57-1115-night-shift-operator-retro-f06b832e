#!/usr/bin/env python3
"""Night Shift Operator - retro-futuristic mission patch.

One huge embroidered-style circular patch on deep navy: an autonomous
robot operator with amber headlamp eyes, cradled by an orange crescent
moon, crossed by a teal orbit swoosh, ringed by bold arched lettering.
Flat mid-century screen-print shapes, five colours, readable at 128px.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

S = 3                 # supersample factor, downscaled at the end
W = 1024              # final card size
BG = (6, 20, 43)      # near-black navy ground
NAVY = (13, 43, 87)   # inner field
INK = (8, 28, 56)     # outlines and ring lettering
CREAM = (247, 232, 195)
ORANGE = (242, 118, 46)
AMBER = (255, 197, 61)
TEAL = (33, 184, 166)


def sc(v):
    return int(round(v * S))


def font(size):
    for name in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                 "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"):
        try:
            return ImageFont.truetype(name, sc(size))
        except OSError:
            continue
    return ImageFont.load_default()


def star(d, cx, cy, r, fill, outline=None, width=0):
    """Chunky four-point sparkle star."""
    pts = []
    for i in range(8):
        ang = math.radians(90 + i * 45)
        rad = r if i % 2 == 0 else r * 0.30
        pts.append((sc(cx + rad * math.cos(ang)), sc(cy - rad * math.sin(ang))))
    d.polygon(pts, fill=fill, outline=outline, width=sc(width) if width else 1)


def circle(d, cx, cy, r, **kw):
    d.ellipse([sc(cx - r), sc(cy - r), sc(cx + r), sc(cy + r)], **kw)


def arc_text(img, text, radius, size, centre_deg, flip, fill, tracking=10):
    """Letters set along a circular arc, tops pointing at the centre
    for the bottom arc (flip=True) and away from it for the top arc."""
    f = font(size)
    widths = []
    probe = ImageDraw.Draw(img)
    for ch in text:
        widths.append(probe.textlength(ch, font=f) / S if ch != " " else size * 0.42)
    total = sum(widths) + tracking * (len(text) - 1)
    # angular position of the first letter's centre
    travelled = -total / 2
    for ch, w in zip(text, widths):
        mid = travelled + w / 2
        travelled += w + tracking
        if ch == " ":
            continue
        offset = math.degrees(mid / radius)
        ang = centre_deg - offset if flip else centre_deg + offset
        tile = Image.new("RGBA", (sc(size * 1.6), sc(size * 1.6)), (0, 0, 0, 0))
        td = ImageDraw.Draw(tile)
        td.text((tile.width / 2, tile.height / 2), ch, font=f,
                anchor="mm", fill=fill + (255,))
        rot = -(ang + 90) if not flip else -(ang - 90)
        tile = tile.rotate(rot, resample=Image.BICUBIC, expand=False)
        x = 512 + radius * math.cos(math.radians(ang))
        y = 512 + radius * math.sin(math.radians(ang))
        img.paste(tile, (sc(x) - tile.width // 2, sc(y) - tile.height // 2), tile)


def orbit_arc(img, start, end, colour, width=20):
    """One arc of a tilted orbit ellipse around the emblem."""
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.arc([sc(512 - 372), sc(528 - 138), sc(512 + 372), sc(528 + 138)],
          start=start, end=end, fill=colour + (255,), width=sc(width))
    layer = layer.rotate(18, resample=Image.BICUBIC, center=(sc(512), sc(528)))
    img.paste(layer, (0, 0), layer)


def draw():
    img = Image.new("RGB", (sc(W), sc(W)), BG)
    d = ImageDraw.Draw(img)

    # --- the patch itself -------------------------------------------------
    circle(d, 512, 512, 474, fill=CREAM)
    circle(d, 512, 512, 474, outline=INK, width=sc(6))
    # dashed stitching just inside the rim
    for a in range(0, 360, 6):
        d.arc([sc(512 - 452), sc(512 - 452), sc(512 + 452), sc(512 + 452)],
              start=a, end=a + 3.2, fill=INK, width=sc(5))
    # inner field
    circle(d, 512, 512, 376, fill=NAVY)
    circle(d, 512, 512, 376, outline=ORANGE, width=sc(10))

    # --- inner emblem, clipped to the field -------------------------------
    inner = Image.new("RGB", img.size, NAVY)
    e = ImageDraw.Draw(inner)

    # chunky stars in the night field
    star(e, 268, 292, 34, CREAM)
    star(e, 768, 282, 38, AMBER)
    star(e, 800, 438, 24, CREAM)
    star(e, 232, 470, 20, TEAL)

    # orange crescent moon cradling the operator
    circle(e, 452, 512, 258, fill=ORANGE)
    circle(e, 548, 452, 232, fill=NAVY)

    # orbit swoosh, back half behind the head
    orbit_arc(inner, 180, 360, TEAL)
    e = ImageDraw.Draw(inner)

    # antenna with a star tip
    e.line([sc(545), sc(308), sc(545), sc(232)], fill=INK, width=sc(18))
    star(e, 545, 202, 40, AMBER, outline=INK, width=6)

    # ear caps
    for x0 in (348, 692):
        e.rounded_rectangle([sc(x0), sc(468), sc(x0 + 52), sc(592)],
                            radius=sc(24), fill=TEAL, outline=INK, width=sc(10))
    # head: big cream dome
    e.rounded_rectangle([sc(392), sc(302), sc(698), sc(646)],
                        radius=sc(118), fill=CREAM, outline=INK, width=sc(14))
    # teal brow band across the dome
    e.rounded_rectangle([sc(392), sc(302), sc(698), sc(392)],
                        radius=sc(118), fill=TEAL)
    e.rectangle([sc(392), sc(360), sc(698), sc(392)], fill=TEAL)
    e.line([sc(398), sc(392), sc(692), sc(392)], fill=INK, width=sc(10))
    for bx in (462, 545, 628):
        circle(e, bx, 350, 15, fill=AMBER, outline=INK, width=sc(6))

    # dark visor with two amber headlamp eyes
    e.rounded_rectangle([sc(436), sc(420), sc(654), sc(552)],
                        radius=sc(66), fill=INK)
    for ex in (498, 592):
        circle(e, ex, 486, 36, fill=AMBER)
        circle(e, ex - 12, 472, 11, fill=CREAM)
    # grille mouth: three ink slots
    for mx in (505, 545, 585):
        e.rounded_rectangle([sc(mx - 9), sc(578), sc(mx + 9), sc(616)],
                            radius=sc(9), fill=INK)
    # signal-orange cheeks
    circle(e, 446, 592, 17, fill=ORANGE)
    circle(e, 644, 592, 17, fill=ORANGE)

    # torso / uniform with console buttons
    e.rounded_rectangle([sc(428), sc(656), sc(662), sc(856)],
                        radius=sc(52), fill=TEAL, outline=INK, width=sc(12))
    e.polygon([(sc(488), sc(656)), (sc(602), sc(656)), (sc(545), sc(724))],
              fill=CREAM, outline=INK, width=sc(8))
    for bx, col in ((478, ORANGE), (545, AMBER), (612, CREAM)):
        circle(e, bx, 716, 19, fill=col, outline=INK, width=sc(6))

    # orbit swoosh, front half across the torso
    orbit_arc(inner, 8, 172, TEAL)
    e = ImageDraw.Draw(inner)
    circle(e, 838, 392, 26, fill=AMBER, outline=INK, width=sc(7))

    # AUTONOMOUS ribbon, kept well inside the field so no letter clips
    e.polygon([(sc(322), sc(752)), (sc(702), sc(752)), (sc(702), sc(818)),
               (sc(322), sc(818))], fill=ORANGE, outline=INK, width=sc(8))
    e.polygon([(sc(322), sc(752)), (sc(288), sc(732)), (sc(302), sc(785)),
               (sc(288), sc(838)), (sc(322), sc(818))], fill=AMBER, outline=INK, width=sc(8))
    e.polygon([(sc(702), sc(752)), (sc(736), sc(732)), (sc(722), sc(785)),
               (sc(736), sc(838)), (sc(702), sc(818))], fill=AMBER, outline=INK, width=sc(8))
    f = font(42)
    e.text((sc(512), sc(787)), "AUTONOMOUS", font=f, anchor="mm", fill=INK)

    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).ellipse(
        [sc(512 - 371), sc(512 - 371), sc(512 + 371), sc(512 + 371)], fill=255)
    img.paste(inner, (0, 0), mask)
    d = ImageDraw.Draw(img)
    circle(d, 512, 512, 376, outline=ORANGE, width=sc(10))

    # --- ring lettering ----------------------------------------------------
    arc_text(img, "NIGHT SHIFT", 424, 80, -90, False, INK, tracking=12)
    arc_text(img, "OPERATOR", 424, 80, 90, True, INK, tracking=16)
    d = ImageDraw.Draw(img)
    star(d, 88, 512, 34, ORANGE, outline=INK, width=5)
    star(d, 936, 512, 34, ORANGE, outline=INK, width=5)

    return img.resize((W, W), Image.LANCZOS)


def main():
    os.makedirs("/output", exist_ok=True)
    # flat colours quantise cleanly and keep the file small (tie-break)
    card = draw().quantize(colors=96, method=Image.MEDIANCUT,
                           dither=Image.Dither.NONE)
    card.save("/output/entry.png", optimize=True)


if __name__ == "__main__":
    main()
