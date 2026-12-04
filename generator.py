#!/usr/bin/env python3
"""Front page for the world news of Friday 4 December 2026.

One deterministic 1024x1024 PNG drawn with Pillow: no RNG, no clock, no network,
so every run writes the same bytes. The page is set like a newspaper front page
so its hierarchy survives the judge's thumbnail: the date band and the masthead
name the day at the top, the hero headline is the largest thing on the page, and
the day's other stories sit below it in two feature cards and six briefs.

Every string is registered with the panel it belongs to and audited before the
file is written: nothing may leave its panel, leave the canvas, or collide with
another string. The audit refuses the page rather than shipping a smudged one.
"""
import os

from PIL import Image, ImageDraw, ImageFont

W = H = 1024

PAPER = (246, 242, 232)
INK = (20, 23, 30)
CRIMSON = (150, 25, 32)
AMBER = (198, 146, 42)
GREY = (104, 110, 120)
HAIR = (152, 148, 138)

BOARD = (26, 33, 45)
TRACE = (150, 118, 52)
PIN = (224, 216, 196)      # package pins, near-cream so they read as metal
CHIP = (62, 70, 86)        # package body: lighter than the board, so it reads
CHIP_EDGE = (24, 28, 38)
DIE = (158, 168, 184)      # the exposed die, the brightest plane on the board
GOLD = (214, 176, 92)

FONT_DIR = "/usr/share/fonts/truetype/dejavu/"
FACES = {
    "display": "DejaVuSerif-Bold.ttf",
    "label": "DejaVuSans-Bold.ttf",
    "body": "DejaVuSans.ttf",
}
_pool = {}


def face(kind, size):
    key = (kind, size)
    if key not in _pool:
        _pool[key] = ImageFont.truetype(FONT_DIR + FACES[kind], size)
    return _pool[key]


img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)

boxes = []  # (text, panel, x0, y0, x1, y1) — the audit reads these


def measure(s, kind, size):
    return d.textlength(s, font=face(kind, size))


def text(panel, x, y, s, kind, size, fill, limit=None, align="left", box_h=None):
    """Draw one line, shrinking the face until it fits `limit` pixels."""
    font = face(kind, size)
    if limit is not None:
        while size > 8 and measure(s, kind, size) > limit:
            size -= 1
            font = face(kind, size)
    w = d.textlength(s, font=font)
    if align == "right":
        x -= w
    elif align == "center":
        x -= w / 2.0
    d.text((x, y), s, font=font, fill=fill)
    boxes.append((s, panel, x, y, x + w, y + (box_h if box_h else size * 1.22)))
    return size


def fit_block(lines, kind, size, limit):
    """One size for every line of a block, small enough for the widest line."""
    while size > 8 and any(measure(ln, kind, size) > limit for ln in lines):
        size -= 1
    return size


def wrap(s, kind, size, max_w):
    lines, line = [], ""
    for word in s.split():
        trial = (line + " " + word).strip()
        if not line or measure(trial, kind, size) <= max_w:
            line = trial
        else:
            lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines


def rule(x0, y0, x1, colour=HAIR, width=1):
    d.line([(x0, y0), (x1, y0)], fill=colour, width=width)


def frame(x0, y0, x1, y1, colour=INK, width=2):
    d.rectangle([x0, y0, x1, y1], outline=colour, width=width)


# ---------------------------------------------------------------- drawings


def chip_scene(x, y, w, h):
    """A board of AI accelerator packages: gold traces, pinned chips, open dies.

    The day's hero is a Senate hearing on chip exports, so the picture is the
    hardware itself rather than the room: one wide package between two smaller
    ones on a dark board whose traces and pads still read at thumbnail size.
    """
    d.rectangle([x, y, x + w, y + h], fill=BOARD)

    for fy in (0.16, 0.34, 0.66, 0.84):
        ty = y + int(h * fy)
        d.line([(x + 6, ty), (x + w - 6, ty)], fill=TRACE, width=2)
        for fx in (0.04, 0.11, 0.19, 0.81, 0.89, 0.96):
            px = x + int(w * fx)
            d.rectangle([px - 3, ty - 3, px + 3, ty + 3], fill=TRACE)
    for fx in (0.14, 0.86):
        px = x + int(w * fx)
        d.line([(px, y + 6), (px, y + h - 6)], fill=TRACE, width=2)

    def package(cx, cy, size, pins):
        half = size // 2
        for i in range(pins):
            t = -half + 8 + i * (size - 16) / (pins - 1)
            d.rectangle([cx + t - 3, cy - half - 11, cx + t + 3, cy - half],
                        fill=PIN)
            d.rectangle([cx + t - 3, cy + half, cx + t + 3, cy + half + 11],
                        fill=PIN)
            d.rectangle([cx - half - 11, cy + t - 3, cx - half, cy + t + 3],
                        fill=PIN)
            d.rectangle([cx + half, cy + t - 3, cx + half + 11, cy + t + 3],
                        fill=PIN)
        d.rectangle([cx - half, cy - half, cx + half, cy + half], fill=CHIP,
                    outline=CHIP_EDGE, width=3)
        m = int(size * 0.24)
        dx0, dy0, dx1, dy1 = (cx - half + m, cy - half + m,
                              cx + half - m, cy + half - m)
        d.rectangle([dx0, dy0, dx1, dy1], fill=DIE, outline=GOLD, width=2)
        for k in range(1, 4):
            gx = dx0 + (dx1 - dx0) * k // 4
            gy = dy0 + (dy1 - dy0) * k // 4
            d.line([(gx, dy0 + 4), (gx, dy1 - 4)], fill=CHIP_EDGE, width=1)
            d.line([(dx0 + 4, gy), (dx1 - 4, gy)], fill=CHIP_EDGE, width=1)
        d.ellipse([cx - half + 8, cy - half + 8, cx - half + 18, cy - half + 18],
                  fill=GOLD)

    package(x + w // 2, y + h // 2, 132, 14)
    package(x + int(w * 0.20), y + h // 2, 84, 10)
    package(x + int(w * 0.80), y + h // 2, 84, 10)


def dome_glyph(x, y, s):
    """A legislature under a dome: plinth, colonnade, drum, cupola."""
    d.rectangle([x + s * 0.04, y + s * 0.84, x + s * 0.96, y + s * 0.94], fill=INK)
    for k in range(5):
        px = x + s * (0.14 + 0.18 * k)
        d.line([(px, y + s * 0.62), (px, y + s * 0.84)], fill=INK, width=4)
    d.rectangle([x + s * 0.08, y + s * 0.56, x + s * 0.92, y + s * 0.64], fill=INK)
    d.pieslice([x + s * 0.16, y + s * 0.16, x + s * 0.84, y + s * 0.84],
               180, 360, fill=INK)
    d.rectangle([x + s * 0.34, y + s * 0.02, x + s * 0.66, y + s * 0.16], fill=INK)
    d.line([(x + s * 0.50, y - s * 0.06), (x + s * 0.50, y + s * 0.02)],
           fill=INK, width=3)
    d.ellipse([x + s * 0.465, y - s * 0.12, x + s * 0.535, y - s * 0.05],
              fill=CRIMSON)


def drone_glyph(x, y, s):
    """Strike drones over a roof line: the Kyiv card."""
    d.line([(x - s * 0.06, y + s * 1.00), (x + s * 1.04, y + s * 1.00)],
           fill=INK, width=4)
    for dx, dy, sc in ((0.08, 0.12, 1.0), (0.60, 0.32, 0.78), (0.30, 0.60, 0.60)):
        cx, cy, r = x + s * dx, y + s * dy, s * 0.20 * sc
        d.line([(cx - r, cy - r * 0.55), (cx + r, cy + r * 0.55)], fill=INK, width=4)
        d.line([(cx - r, cy + r * 0.55), (cx + r, cy - r * 0.55)], fill=INK, width=4)
        d.ellipse([cx - r * 0.34, cy - r * 0.26, cx + r * 0.34, cy + r * 0.26],
                  fill=INK)
        for rx, ry in ((-r, -r * 0.55), (r, r * 0.55), (-r, r * 0.55),
                       (r, -r * 0.55)):
            d.line([(cx + rx - 5, cy + ry), (cx + rx + 5, cy + ry)],
                   fill=CRIMSON, width=3)


# ---------------------------------------------------------------- layout

MAST = (28, 22, W - 28, 100)
DATE = (28, 104, W - 28, 166)
HERO = (28, 176, W - 28, 692)
CARD_L = (28, 704, 28 + 470, 840)
CARD_R = (W - 28 - 470, 704, W - 28, 840)
BRIEF = (28, 840, W - 28, 980)
FOOT = (28, 984, W - 28, 1020)

PANELS = {
    "masthead": MAST,
    "date band": DATE,
    "hero": HERO,
    "card south asia": CARD_L,
    "card europe": CARD_R,
    "briefs": BRIEF,
    "colophon": FOOT,
}

# masthead
text("masthead", 30, 20, "THE DAILY LEDGER", "display", 56, INK)
text("masthead", W - 30, 40, "WORLD EDITION", "label", 17, CRIMSON, align="right")
text("masthead", W - 30, 64, "ONE PAGE · ONE DAY", "label", 14, GREY,
     align="right")
rule(28, 96, W - 28, INK, 2)
rule(28, 100, W - 28, INK, 1)

# date band: the day this page sums up, stated flatly and large
d.rectangle(DATE, fill=CRIMSON)
text("date band", 48, 118, "FRIDAY 4 DECEMBER 2026", "label", 40, PAPER,
     limit=W - 96 - 220, box_h=48)
text("date band", W - 48, 128, "NO. 04.12.26", "label", 20, PAPER, align="right")

# hero: the chip picture on top, then the largest type on the page
hx0, hy0, hx1, hy1 = HERO
frame(hx0, hy0, hx1, hy1, INK, 2)
chip_scene(hx0 + 2, hy0 + 2, hx1 - hx0 - 4, 190)

banner_y = hy0 + 200
d.rectangle([48, banner_y, 48 + 452, banner_y + 32], fill=INK)
text("hero", 60, banner_y + 8, "SPIES, SEX AND AI", "label", 16,
     PAPER, limit=424, box_h=24)
text("hero", hx1 - 20, banner_y + 10, "CNN · AP · AFP", "body", 14, GREY,
     align="right", box_h=20)

text("hero", 48, hy0 + 240, "WASHINGTON · AI EXPORT CONTROLS", "label", 18,
     CRIMSON, box_h=22)

LEAD_Y = hy0 + 266
head = ["NVIDIA CEO ADMITS", "CHIPS SMUGGLED"]
hs = fit_block(head, "display", 74, 908)
lead = int(hs * 1.10)
text("hero", 48, LEAD_Y, head[0], "display", hs, INK, box_h=lead)
text("hero", 48, LEAD_Y + lead, head[1], "display", hs, INK, box_h=lead)

deck_y = LEAD_Y + 2 * lead + 6
DECK = ("Grilled for three hours by senators of both parties, Jensen Huang said "
        "computers carrying Nvidia chips are being smuggled; Trump called him "
        "the 'Babe Ruth' of chips.")
for ln in wrap(DECK, "body", 20, 700):
    text("hero", 48, deck_y, ln, "body", 20, (46, 50, 58), box_h=26)
    deck_y += 26


def card(panel, x0, y0, x1, y1, tag, lines, glyph, sub):
    frame(x0, y0, x1, y1, INK, 2)
    pill_w = measure(tag, "label", 16) + 22
    d.rectangle([x0 + 16, y0 + 14, x0 + 16 + pill_w, y0 + 44], fill=AMBER)
    text(panel, x0 + 27, y0 + 20, tag, "label", 16, INK, box_h=22)
    glyph(x1 - 74, y0 + 18, 46)
    block = fit_block(lines, "label", 26, x1 - x0 - 150)
    yy = y0 + 52
    for ln in lines:
        text(panel, x0 + 18, yy, ln, "label", block, INK, box_h=30)
        yy += 30
    text(panel, x0 + 18, yy + 4, sub, "body", 14, GREY, limit=x1 - x0 - 30,
         box_h=18)


card("card south asia", *CARD_L, "SOUTH ASIA",
     ["PARLIAMENT CLEARS", "33% WOMEN'S QUOTA"],
     dome_glyph, "Rajya Sabha 177-65 · an 850-seat Lok Sabha")
card("card europe", *CARD_R, "EUROPE",
     ["MISSILE HITS MALL", "FOUR KILLED IN KYIV"],
     drone_glyph, "Obolon district · German embassy hit")

# briefs: six more stories, two columns of three
text("briefs", 30, BRIEF[1], "ALSO ON THE DAY", "label", 18, CRIMSON)
rule(28, BRIEF[1] + 26, W - 28, INK, 2)
BRIEFS = [
    ("GENEVA", "El Niño strongest since 1950; November tops 2°C"),
    ("GAZA", "Storms flood 2,800 shelters; UN presses Israel"),
    ("CARACAS", "Quake recovery bill put at $21.95bn"),
    ("SINGAPORE", "Broker breach exposes 85,000 clients"),
    ("WARSAW", "Boy, 14, held over alleged bomb plot"),
    ("NEW YORK", "$31bn tariff-refund suit filed"),
]
col_w = (W - 28 * 2 - 34) // 2
for i, (label, line) in enumerate(BRIEFS):
    cx = 30 + (i % 2) * (col_w + 34)
    cy = BRIEF[1] + 34 + (i // 2) * 34
    text("briefs", cx, cy, label, "label", 13, AMBER, box_h=15)
    text("briefs", cx, cy + 15, line, "body", 17, INK, limit=col_w - 6,
         box_h=19)

# colophon
rule(28, FOOT[1] + 4, W - 28, HAIR, 1)
text("colophon", 30, FOOT[1] + 12,
     "SOURCES: CNN · AP · AFP · REUTERS · THE HINDU · LE MONDE",
     "body", 13, GREY, limit=700, box_h=16)
text("colophon", W - 30, FOOT[1] + 12, "make.fun · news-image-20261204", "body",
     13, GREY, align="right", box_h=16)

# ---------------------------------------------------------------- audit

problems = []
for label, panel, x0, y0, x1, y1 in boxes:
    px0, py0, px1, py1 = PANELS[panel]
    if x0 < 4 or y0 < 4 or x1 > W - 4 or y1 > H - 4:
        problems.append("off canvas: %r at (%.0f,%.0f)-(%.0f,%.0f)"
                        % (label, x0, y0, x1, y1))
    if not (x0 >= px0 - 2 and y0 >= py0 - 2 and x1 <= px1 + 2 and y1 <= py1 + 2):
        problems.append("outside %s: %r at (%.0f,%.0f)-(%.0f,%.0f)"
                        % (panel, label, x0, y0, x1, y1))
for i in range(len(boxes)):
    for j in range(i + 1, len(boxes)):
        a, b = boxes[i], boxes[j]
        if a[2] < b[4] and b[2] < a[4] and a[3] < b[5] and b[3] < a[5]:
            problems.append("overlap: %r / %r" % (a[0], b[0]))
if problems:
    raise SystemExit("LAYOUT REFUSED:\n  " + "\n  ".join(problems))

cap_px = hs * 0.66 * 300 / 1024  # headline cap height once the page is 300 px wide
if cap_px < 12:
    raise SystemExit("LEGIBILITY REFUSED: headline %.1f px at 300 px" % cap_px)

out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "output")
os.makedirs(out_dir, exist_ok=True)
img.save(os.path.join(out_dir, "entry.png"), "PNG", optimize=True)
img.save("entry.png", "PNG", optimize=True)
size = os.path.getsize("entry.png")
if size > 1048576:
    raise SystemExit("SIZE REFUSED: %d bytes" % size)
print("wrote entry.png %dx%d, %d bytes, %d strings, headline %d px (cap %.1f px at 300 px)"
      % (W, H, size, len(boxes), hs, cap_px))
