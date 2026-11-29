#!/usr/bin/env python3
"""Render the front page for Sunday 29 November 2026.

Draws a newspaper-style summary of the day's world news with Pillow and
writes entry.png (1024x1024). Deterministic: no clock, no randomness, no
network — the same run always paints the same pixels.

Layout (1024 x 1024):
  masthead band, date strip, lead story (Spain votes) with a ballot-box
  drawing, two side stories (Taiwan, Hormuz), three mid stories
  (Afghanistan, California quake, Davis Cup), an "also today" ticker,
  and a sources footer. Every panel's text is budgeted to end inside
  its own border; illustrations sit in the leftover space only.
"""

import textwrap

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
OUT = "entry.png"

PAPER = (247, 243, 234)
INK = (20, 20, 24)
NAVY = (20, 33, 61)
RED = (178, 34, 34)
GOLD = (201, 162, 39)
GREY = (90, 88, 82)
LIGHT = (255, 255, 255)
PANEL = (255, 255, 255)
RULE = (200, 192, 172)
BLUE = (31, 78, 121)
TEAL = (14, 110, 110)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF_R = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, width):
    """Greedy word wrap returning a list of lines that fit `width` px."""
    lines = []
    for para in text.split("\n"):
        words = para.split()
        cur = ""
        for word in words:
            trial = f"{cur} {word}".strip()
            if draw.textlength(trial, font=fnt) <= width:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
    return lines


def text_block(draw, x, y, text, fnt, fill, width, leading=None):
    """Draw wrapped text; return the y just below the last line."""
    leading = leading or int(fnt.size * 1.28)
    for line in wrap(draw, text, fnt, width):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def kicker(draw, x, y, label, colour=RED):
    f = font(SANS_B, 21)
    draw.text((x, y), label.upper(), font=f, fill=colour)
    return y + 30


def panel(draw, x, y, w, h, outline=RULE):
    draw.rounded_rectangle([x, y, x + w, y + h], radius=6, fill=PANEL,
                           outline=outline, width=2)
    return x + 18, y + 14, w - 36


def headline(draw, x, y, text, size, width, fill=INK):
    f = font(SERIF, size)
    return text_block(draw, x, y, text, f, fill, width,
                      leading=int(size * 1.12))


def body(draw, x, y, text, size, width, fill=INK):
    f = font(SANS, size)
    return text_block(draw, x, y, text, f, fill, width,
                      leading=int(size * 1.35))


def draw_ballot_box(draw, x, y, w, h):
    """A ballot box in Spain's red and gold, with a ballot going in."""
    # Spanish flag stripes behind the box top
    draw.rectangle([x, y, x + w, y + 10], fill=RED)
    draw.rectangle([x, y + 10, x + w, y + 30], fill=GOLD)
    draw.rectangle([x, y + 30, x + w, y + 40], fill=RED)
    # Ballot paper sliding into the slot
    bx, by = x + w // 2 - 30, y + 4
    draw.rectangle([bx, by, bx + 60, by + 56], fill=LIGHT, outline=INK, width=3)
    draw.line([bx + 12, by + 20, bx + 48, by + 20], fill=GREY, width=3)
    draw.line([bx + 12, by + 32, bx + 48, by + 32], fill=GREY, width=3)
    # A tick mark on the ballot
    draw.line([bx + 14, by + 44, bx + 24, by + 52], fill=RED, width=4)
    draw.line([bx + 24, by + 52, bx + 46, by + 36], fill=RED, width=4)
    # The box itself
    draw.rectangle([x + 16, y + 58, x + w - 16, y + h - 4], fill=NAVY,
                   outline=INK, width=3)
    draw.rectangle([x + 16, y + 58, x + w - 16, y + 72], fill=(30, 48, 88))
    draw.text((x + w // 2, y + h - 28), "VOTA", font=font(SANS_B, 30),
              fill=LIGHT, anchor="mm")


def draw_mine(draw, x, y, r=11):
    """A small spiked sea mine, drawn beside a kicker."""
    draw.ellipse([x - r, y - r, x + r, y + r], fill=INK)
    for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, 1),
                   (-1, 1), (1, -1)]:
        draw.line([x + dx * (r - 2), y + dy * (r - 2),
                   x + dx * (r + 6), y + dy * (r + 6)], fill=INK, width=3)


def draw_quake(draw, x, y, w, h):
    """Small concentric tremor rings in the panel's bottom corner."""
    cx, cy = x + w - 24, y + h - 32
    for r, col in [(8, RED), (15, (200, 90, 60)), (22, (220, 150, 90))]:
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=col, width=4)
    draw.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=RED)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- Masthead -----------------------------------------------------
    d.rectangle([0, 0, W, 118], fill=NAVY)
    d.text((W // 2, 52), "THE WORLD TODAY", font=font(SERIF, 66),
           fill=LIGHT, anchor="mm")
    d.text((W // 2, 100), "ONE DAY'S WORLD NEWS — IN ONE PICTURE",
           font=font(SANS_B, 19), fill=(190, 200, 220), anchor="mm")
    d.rectangle([0, 118, W, 124], fill=RED)

    # ---- Date strip ---------------------------------------------------
    d.text((24, 140), "SUNDAY 29 NOVEMBER 2026", font=font(SANS_B, 30),
           fill=NAVY)
    d.text((W - 24, 140), "29 NOV 2026", font=font(SANS_B, 30), fill=RED,
           anchor="ra")

    # ---- Lead story: Spain votes --------------------------------------
    lx, ly, lw, lh = 24, 176, 636, 384
    px, py, pw = panel(d, lx, ly, lw, lh)
    py = kicker(d, px, py, "Lead story — Spain decides")
    py = headline(d, px, py, "Spain votes in snap general election",
                  40, pw)
    py += 6
    py = body(d, px, py,
              "38.7 million voters choose 350 MPs today — 176 seats for a "
              "majority — as polls point to a conservative win after weeks "
              "of campaigning.", 22, pw)
    draw_ballot_box(d, px, py + 8, 280, 130)
    d.text((px + 310, py + 16),
           "Polls open\n09:00–20:00 CET\n350 seats at stake",
           font=font(SANS, 22), fill=INK)
    d.text((px + 310, py + 118), "Results tonight",
           font=font(SANS_B, 22), fill=RED)

    # ---- Side story: Taiwan -------------------------------------------
    rx, rw = 684, 316
    sx, sy, sw = panel(d, rx, 176, rw, 184)
    sy = kicker(d, sx, sy, "Taiwan", BLUE)
    sy = headline(d, sx, sy, "KMT wins locals; nuclear vote passes",
                  25, sw)
    body(d, sx, sy, "KMT takes 11 of 22 posts; 62% vote to restart nuclear "
                    "power.", 19, sw)

    # ---- Side story: Hormuz -------------------------------------------
    sx, sy, sw = panel(d, rx, 376, rw, 184)
    sy = kicker(d, sx, sy, "Strait of Hormuz", TEAL)
    draw_mine(d, sx + sw - 14, sy - 14)
    sy = headline(d, sx, sy, "Two more tankers hit mines", 25, sw)
    body(d, sx, sy, "Two tankers explode and burn near Khasab.", 19, sw)

    # ---- Mid row: three stories ---------------------------------------
    my, mh, mw, gap = 576, 192, 312, 20
    # Afghanistan
    x, y, w = panel(d, 24, my, mw, mh)
    y = kicker(d, x, y, "Afghanistan")
    y = headline(d, x, y, "School blast toll: 10 dead, 110 hurt",
                 25, w)
    body(d, x, y, "Mostly children, after Saturday's explosion beside a "
                  "school in Asadabad, Kunar.", 19, w)
    # California quake
    x, y, w = panel(d, 24 + mw + gap, my, mw, mh)
    y = kicker(d, x, y, "California", BLUE)
    y = headline(d, x, y, "5.0 quake rattles Los Angeles", 25, w)
    body(d, x, y, "Tremor off Manhattan Beach; felt across LA, no major "
                  "damage.", 19, w)
    draw_quake(d, x, my + mh - 60, w, 60)
    # Davis Cup
    x, y, w = panel(d, 24 + 2 * (mw + gap), my, mw, mh)
    y = kicker(d, x, y, "Sport — Davis Cup", TEAL)
    y = headline(d, x, y, "Spain into Davis Cup final", 25, w)
    body(d, x, y, "Alcaraz stars in a 2–0 win over Great Britain in "
                  "Bologna.", 19, w)
    # Tennis ball, fixed in the panel's bottom-right corner
    bx, by = x + w - 58, my + mh - 56
    d.ellipse([bx, by, bx + 48, by + 48], fill=(190, 210, 60), outline=INK,
              width=2)
    d.arc([bx + 7, by + 3, bx + 41, by + 45], start=300, end=60, fill=LIGHT,
          width=4)

    # ---- Also today ticker --------------------------------------------
    ty = 792
    d.rectangle([24, ty, W - 24, ty + 124], fill=NAVY)
    d.text((44, ty + 14), "ALSO TODAY", font=font(SANS_B, 22), fill=GOLD)
    items = ("Myanmar airstrikes kill about 60 in three days  •  "
             "Gaza buries two MSF watchmen killed on Friday  •  "
             "Netanyahu offers rival Eisenkot first turn as PM  •  "
             "100th Macy's parade steps off a day late  •  "
             "Hackers breach US Air Force Cloud One platform")
    text_block(d, 44, ty + 46, items, font(SANS, 20), (235, 238, 245),
               W - 88, leading=26)

    # ---- Footer --------------------------------------------------------
    d.line([24, 940, W - 24, 940], fill=RULE, width=2)
    d.text((24, 952), "Headlines as reported on 29 November 2026",
           font=font(SANS, 19), fill=GREY)
    d.text((W - 24, 952), "Reuters · BBC · The Hindu · Al Jazeera · NYT",
           font=font(SANS, 19), fill=GREY, anchor="ra")

    img.save(OUT, "PNG", optimize=True)
    print(f"wrote {OUT} {img.size[0]}x{img.size[1]}")


if __name__ == "__main__":
    main()
