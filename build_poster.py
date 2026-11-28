#!/usr/bin/env python3
"""Build entry.png: '28 November 2026: The World in One Image'.

A broadsheet-style poster summing up Saturday 28 November 2026 in five
verified stories. The hero illustration and panel icons are drawn with PIL
shapes only (no external images), so the build is fully deterministic:
running it twice produces byte-identical output.
"""

import math
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024

PAPER = (246, 241, 231)
INK = (20, 33, 61)
INK_SOFT = (58, 71, 99)
GOLD = (217, 164, 65)
RED = (176, 58, 46)
CARD = (255, 253, 248)
MUTED = (90, 100, 114)

SERIF_BOLD = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
SANS_IT = "/usr/share/fonts/truetype/liberation/LiberationSans-Italic.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_width):
    """Greedy word wrap using real glyph widths."""
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_text(draw, xy, text, fnt, fill, max_width, line_gap=6):
    x, y = xy
    for line in wrap(draw, text, fnt, max_width):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += fnt.size + line_gap
    return y


def centered(draw, cx, y, text, fnt, fill):
    w = draw.textlength(text, font=fnt)
    draw.text((cx - w / 2, y), text, font=fnt, fill=fill)


def starburst(cx, cy, r_out, r_in, spikes, rot=0.0):
    pts = []
    for i in range(spikes * 2):
        r = r_out if i % 2 == 0 else r_in
        a = rot + math.pi * i / spikes
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def draw_hero(draw, box):
    """Stylised scene: a school in the Kunar foothills, blast at a depot."""
    x0, y0, x1, y1 = box
    # sky: stacked bands from pale blue to warm haze
    top, bottom = (168, 200, 232), (240, 224, 188)
    for i in range(24):
        t = i / 23
        c = tuple(int(top[k] + (bottom[k] - top[k]) * t) for k in range(3))
        yy0 = y0 + (y1 - y0) * i // 24
        yy1 = y0 + (y1 - y0) * (i + 1) // 24
        draw.rectangle([x0, yy0, x1, yy1], fill=c)
    # sun
    sx, sy, sr = x1 - 78, y0 + 62, 30
    for a in range(0, 360, 30):
        rad = math.radians(a)
        draw.line([(sx + (sr + 6) * math.cos(rad), sy + (sr + 6) * math.sin(rad)),
                   (sx + (sr + 20) * math.cos(rad), sy + (sr + 20) * math.sin(rad))],
                  fill=(244, 201, 93), width=5)
    draw.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(244, 201, 93),
                 outline=(222, 166, 52), width=3)
    # mountains
    draw.polygon([(x0, y0 + 210), (x0 + 120, y0 + 96), (x0 + 250, y0 + 210)],
                 fill=(122, 118, 148))
    draw.polygon([(x0 + 150, y0 + 210), (x0 + 300, y0 + 76), (x0 + 440, y0 + 210)],
                 fill=(104, 100, 134))
    draw.polygon([(x0 + 360, y0 + 210), (x0 + 470, y0 + 120), (x1, y0 + 210)],
                 fill=(122, 118, 148))
    # snow caps
    draw.polygon([(x0 + 288, y0 + 92), (x0 + 300, y0 + 76), (x0 + 312, y0 + 92),
                  (x0 + 304, y0 + 98), (x0 + 296, y0 + 98)], fill=(250, 250, 250))
    # ground
    gy = y0 + 210
    draw.rectangle([x0, gy, x1, y1], fill=(196, 172, 120))
    draw.rectangle([x0, gy, x1, gy + 10], fill=(172, 146, 96))
    # school building
    bx0, by0, bx1, by1 = x0 + 52, gy + 16, x0 + 252, y1 - 18
    draw.rectangle([bx0, by0, bx1, by1], fill=(248, 240, 216), outline=(120, 96, 64), width=3)
    draw.polygon([(bx0 - 16, by0), (bx1 + 16, by0), ((bx0 + bx1) // 2, by0 - 44)],
                 fill=(176, 58, 46), outline=(120, 40, 32))
    # flag pole + flag
    fx = (bx0 + bx1) // 2
    draw.line([(fx, by0 - 44), (fx, by0 - 86)], fill=(70, 60, 50), width=4)
    draw.polygon([(fx, by0 - 86), (fx + 34, by0 - 78), (fx, by0 - 70)],
                 fill=(30, 120, 70), outline=(20, 90, 50))
    # sign board under the roof line
    draw.rectangle([bx0 + 40, by0 + 6, bx1 - 40, by0 + 26], fill=(20, 33, 61))
    centered(draw, (bx0 + bx1) // 2, by0 + 9, "SCHOOL", font(SANS_BOLD, 13), (246, 241, 231))
    # one row of windows, door below
    for c in range(3):
        wx = bx0 + 22 + c * 58
        wy = by0 + 36
        draw.rectangle([wx, wy, wx + 34, wy + 32], fill=(140, 180, 214),
                       outline=(90, 110, 130), width=2)
    dx = (bx0 + bx1) // 2 - 17
    draw.rectangle([dx, by1 - 44, dx + 34, by1], fill=(120, 84, 48), outline=(90, 60, 34), width=2)
    # explosion: layered starbursts right of the school
    ex, ey = x0 + 396, gy + 56
    draw.polygon(starburst(ex, ey, 78, 38, 11, 0.3), fill=(230, 110, 40))
    draw.polygon(starburst(ex, ey, 56, 27, 11, 0.9), fill=(244, 160, 52))
    draw.polygon(starburst(ex, ey, 33, 17, 10, 0.1), fill=(250, 214, 96))
    # smoke puffs drifting up
    for (px, py, pr) in [(ex - 10, ey - 96, 26), (ex + 22, ey - 130, 32),
                         (ex + 4, ey - 168, 24), (ex - 38, ey - 70, 18)]:
        draw.ellipse([px - pr, py - pr, px + pr, py + pr], fill=(96, 94, 100))
    # scattered schoolbooks on the ground
    for (px, py, col) in [(x0 + 286, y1 - 44, (52, 96, 168)), (x0 + 322, y1 - 34, (176, 58, 46)),
                          (x0 + 452, y1 - 40, (30, 120, 70)), (x0 + 496, y1 - 30, (217, 164, 65))]:
        draw.rectangle([px, py, px + 26, py + 8], fill=col, outline=(60, 55, 45))
        draw.rectangle([px + 3, py - 5, px + 23, py], fill=(250, 248, 240), outline=(120, 115, 100))
    # frame
    draw.rectangle(box, outline=INK, width=3)


def icon_plane(draw, cx, cy, scale, col):
    """Simple jet silhouette pointing right."""
    s = scale
    pts = [(cx - 30 * s, cy + 4 * s), (cx - 6 * s, cy - 2 * s), (cx + 26 * s, cy - 4 * s),
           (cx + 34 * s, cy), (cx + 26 * s, cy + 4 * s), (cx - 6 * s, cy + 6 * s),
           (cx - 30 * s, cy + 10 * s), (cx - 24 * s, cy + 6 * s)]
    draw.polygon(pts, fill=col)
    draw.polygon([(cx - 2 * s, cy - 2 * s), (cx + 8 * s, cy - 16 * s),
                  (cx + 14 * s, cy - 16 * s), (cx + 8 * s, cy - 2 * s)], fill=col)
    draw.polygon([(cx - 2 * s, cy + 5 * s), (cx + 8 * s, cy + 18 * s),
                  (cx + 14 * s, cy + 18 * s), (cx + 8 * s, cy + 5 * s)], fill=col)
    draw.polygon([(cx - 28 * s, cy + 2 * s), (cx - 34 * s, cy - 8 * s),
                  (cx - 28 * s, cy - 8 * s), (cx - 22 * s, cy + 2 * s)], fill=col)


def icon_ballot(draw, box):
    x0, y0, x1, y1 = box
    cx = (x0 + x1) // 2
    # paper going in
    draw.rectangle([cx - 16, y0 + 8, cx + 16, y0 + 40], fill=(250, 248, 240), outline=INK, width=2)
    draw.line([(cx - 9, y0 + 18), (cx + 9, y0 + 18)], fill=RED, width=3)
    # box
    draw.rectangle([x0 + 10, y0 + 38, x1 - 10, y1 - 8], fill=(52, 96, 168), outline=INK, width=2)
    draw.rectangle([cx - 22, y0 + 34, cx + 22, y0 + 42], fill=INK)
    centered(draw, cx, y0 + 56, "VOTE", font(SANS_BOLD, 15), (246, 241, 231))


def icon_drone(draw, box):
    x0, y0, x1, y1 = box
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    for (dx, dy) in [(-30, -24), (30, -24), (-30, 24), (30, 24)]:
        draw.line([(cx, cy), (cx + dx, cy + dy)], fill=INK, width=5)
        draw.ellipse([cx + dx - 13, cy + dy - 13, cx + dx + 13, cy + dy + 13],
                     outline=INK, width=3)
        draw.line([(cx + dx - 10, cy + dy), (cx + dx + 10, cy + dy)], fill=INK_SOFT, width=3)
    draw.rounded_rectangle([cx - 17, cy - 12, cx + 17, cy + 12], 5, fill=RED, outline=INK, width=2)
    draw.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=(250, 248, 240))


def icon_parliament(draw, box):
    x0, y0, x1, y1 = box
    cx = (x0 + x1) // 2
    draw.polygon([(x0 + 8, y0 + 30), (x1 - 8, y0 + 30), (cx, y0 + 8)],
                 fill=GOLD, outline=INK)
    for i in range(4):
        cxp = x0 + 20 + i * 20
        draw.rectangle([cxp, y0 + 36, cxp + 10, y1 - 22], fill=(52, 96, 168), outline=INK, width=2)
    draw.rectangle([x0 + 8, y1 - 20, x1 - 8, y1 - 10], fill=INK)


def icon_rings(draw, box):
    x0, y0, x1, y1 = box
    cy = (y0 + y1) // 2 + 12
    draw.ellipse([x0 + 12, cy - 22, x0 + 56, cy + 22], outline=GOLD, width=6)
    draw.ellipse([x0 + 42, cy - 22, x0 + 86, cy + 22], outline=(180, 140, 40), width=6)
    icon_plane(draw, (x0 + x1) // 2, y0 + 18, 0.55, INK_SOFT)


def chip(draw, x, y, text, fill):
    fnt = font(SANS_BOLD, 17)
    w = draw.textlength(text, font=fnt) + 26
    draw.rounded_rectangle([x, y, x + w, y + 34], 8, fill=fill)
    draw.text((x + 13, y + 7), text, font=fnt, fill=(246, 241, 231))
    return x + w + 12


def panel(draw, box, kicker, kicker_col, headline, body, icon_fn):
    x0, y0, x1, y1 = box
    draw.rounded_rectangle(box, 10, fill=CARD, outline=INK, width=2)
    icon_fn(draw, (x0 + 14, y0 + 14, x0 + 106, y0 + 106))
    tx = x0 + 120
    draw.text((tx, y0 + 14), kicker, font=font(SANS_BOLD, 14), fill=kicker_col)
    y = draw_text(draw, (tx, y0 + 36), headline, font(SERIF_BOLD, 21), INK, x1 - tx - 14, 3)
    draw_text(draw, (tx, y + 2), body, font(SANS, 14), INK_SOFT, x1 - tx - 14, 4)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead ----
    d.rectangle([0, 0, W, 148], fill=INK)
    centered(d, W // 2, 24, "THE WORLD IN ONE IMAGE", font(SERIF_BOLD, 47), PAPER)
    centered(d, W // 2, 88, "Saturday, 28 November 2026  ·  Five stories that shaped the day",
             font(SANS, 18), (201, 212, 232))
    d.rectangle([0, 148, W, 152], fill=GOLD)

    # ---- lead story ----
    d.rounded_rectangle([24, 168, 1000, 556], 12, fill=CARD, outline=INK, width=3)
    draw_hero(d, (40, 184, 600, 540))
    tx = 622
    d.text((tx, 192), "AFGHANISTAN · LEAD STORY", font=font(SANS_BOLD, 15), fill=RED)
    y = draw_text(d, (tx, 218), "School blast kills 10, wounds 110",
                  font(SERIF_BOLD, 34), INK, 362, 4)
    y = draw_text(d, (tx, y + 6),
                  "An explosion tore through a primary and middle school in Asadabad, "
                  "in Afghanistan's eastern Kunar province, on Saturday morning. "
                  "Officials said 10 people were killed and 110 wounded, most of them "
                  "children, and blamed negligence at a nearby depot storing "
                  "explosives for mining companies.",
                  font(SANS, 16), INK_SOFT, 362, 5)
    cx = chip(d, tx, y + 14, "10 DEAD", RED)
    chip(d, cx, y + 14, "110 WOUNDED", INK)
    d.text((tx, 508), "Source: AP", font=font(SANS_IT, 13), fill=MUTED)

    # ---- four story panels ----
    panel(d, (24, 572, 500, 752), "TAIWAN", (52, 96, 168),
          "Voting under warplanes",
          "Taiwan chose mayors and county chiefs as 33 Chinese warplanes and 8 "
          "warships circled the island. The ruling DPP made gains; the KMT held Taipei.",
          lambda dr, b: (icon_ballot(dr, b),
                         icon_plane(dr, b[0] + 82, b[1] + 12, 0.4, INK_SOFT)))
    panel(d, (524, 572, 1000, 752), "UKRAINE · RUSSIA", RED,
          "A night of 1,246 drones",
          "Russia said it downed a near-record 1,246 Ukrainian drones overnight; "
          "Russian strikes killed at least 10 civilians across Ukraine and hit "
          "Kyiv infrastructure.",
          icon_drone)
    panel(d, (24, 768, 500, 948), "AUSTRALIA", (30, 120, 70),
          "Victoria ends 12 years of Labor",
          "The conservative Coalition won at least 49 of 88 seats. Jess Wilson, "
          "36, will be Victoria's youngest and first elected female premier.",
          icon_parliament)
    panel(d, (524, 768, 1000, 948), "MYANMAR", (150, 96, 30),
          "Airstrike hits a wedding",
          "A military airstrike on a wedding venue in Moe Bye killed about 21 "
          "people, including five children, rescuers and witnesses said.",
          icon_rings)

    # ---- footer ----
    centered(d, W // 2, 966,
             "Sources: AP · Reuters · AFP — verified against primary reports, 28 November 2026",
             font(SANS, 14), MUTED)
    centered(d, W // 2, 990, "28 November 2026: The World in One Image",
             font(SANS_IT, 13), MUTED)

    img.save("entry.png", "PNG")
    print("wrote entry.png", img.size)


if __name__ == "__main__":
    main()
