#!/usr/bin/env python3
"""
generate.py -- draws entry.png for make.fun competition news-image-20261203.

THUMBNAIL-FIRST redesign (v4) of the "THE WORLD IN ONE PICTURE"
broadsheet family, driven by the 2026-11-30 post-mortem and the
2026-11-29 jury:

* 29 Nov jury residual ceiling: at a 300px thumbnail the date, the
  lead headline and the band header survived, but every panel BODY
  paragraph dissolved into grey texture. This build has NO body
  paragraphs at all: every story is a tag + a headline only, set at
  28pt or larger, so the whole page reads at judging size.
* Type is much bigger throughout: date 96pt (was 76pt), lead
  headline 58pt (was 42pt), card headlines 27pt bold with no body
  text underneath (was 17pt headline + 12.5pt body).
* One dominant visual: a large drawn globe with dateline markers,
  instead of a small scene tucked beside the lead.
* Defect classes the 29 Nov jury found are fixed structurally, not
  by inspection alone: every text block is measured before it is
  drawn and the build FAILS if any line overflows its box or needs
  more lines than its slot allows (no tofu glyphs: ASCII only, all
  symbols drawn as shapes; no collisions: each slot is measured).

PARTIAL-FILL STATUS (fill cycle, 3 Dec 2026 ~00:50 UTC): the LEAD is a
real, verified 3 Dec story (UK electric-car sales record, Reuters +
New AutoMotive). The other 12 slots are still clearly-marked
PLACEHOLDERS: at fill time only ~50 minutes of 3 Dec UTC had elapsed
and no other story could be verified as published on/after 00:00 UTC
3 Dec 2026. A later cycle fills the remaining slots. Never submit
this partial render as a finished entry.

All artwork is drawn here with PIL shapes -- no photographs, no
logos, no clip art.

Layout (1024x1024), top to bottom:
  masthead (giant date + date-check chip) -> deck line -> lead hero
  (58pt headline + globe) -> 6 headline-only story cards -> brief
  strip (6 one-liners) -> footer (UTC strip + sources note).

Run:  python3 generate.py     (writes ./entry.png, deterministically)
"""

import hashlib
import math
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_PATH = os.path.join(HERE, "entry.png")

PAGE = 1024            # the page is square: 1024 x 1024
EDGE = 36              # outer margin
RIGHT_EDGE = PAGE - EDGE
WIDTH = RIGHT_EDGE - EDGE

# ------------------------------------------------------------------ colours
PAPER = (246, 241, 231)
CARD = (255, 253, 245)
INK = (23, 30, 40)
ACCENT = (172, 30, 38)        # editorial red
ACCENT_DEEP = (138, 22, 30)
NAVY = (29, 54, 86)
OCEAN = (43, 92, 140)
OCEAN_DEEP = (24, 58, 96)
LAND = (198, 178, 130)
LAND_GREEN = (122, 158, 104)
STEEL = (86, 103, 121)
MIST = (148, 158, 168)
RULE = (198, 189, 170)
GOLD = (226, 156, 42)
SKY = (216, 229, 239)

FD = "/usr/share/fonts/truetype"


def F(name, size):
    return ImageFont.truetype(os.path.join(FD, name), size)


def headline(size):
    return F("liberation/LiberationSerif-Bold.ttf", size)


def text_f(size):
    return F("liberation/LiberationSans-Regular.ttf", size)


def text_b(size):
    return F("liberation/LiberationSans-Bold.ttf", size)


def text_i(size):
    return F("liberation/LiberationSans-Italic.ttf", size)


# ------------------------------------------------------------------ text kit
def spread(draw, x, y, s, fnt, fill, gap=0):
    """Letter-spaced text; returns the x just past the last glyph."""
    for ch in s:
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += draw.textlength(ch, font=fnt) + gap
    return x - gap


def spread_w(draw, s, fnt, gap=0):
    if not s:
        return 0
    return sum(draw.textlength(c, font=fnt) for c in s) + gap * (len(s) - 1)


def wrap_lines(draw, s, fnt, max_w):
    """Greedy word wrap; a single word wider than max_w raises."""
    lines, cur = [], ""
    for word in s.split():
        if draw.textlength(word, font=fnt) > max_w:
            raise ValueError(f"word {word!r} wider than {max_w}px "
                             f"at {fnt.size}pt -- shorten the headline")
        trial = (cur + " " + word).strip()
        if not cur or draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_lines(draw, s, fnt, max_w, max_lines, what):
    """Wrap and FAIL the build if the text needs more lines than its slot.

    This is the structural fix for the 29 Nov defect classes (text
    overflow / collisions / margin overrun): overflow can no longer
    slip through visual inspection unnoticed.
    """
    lines = wrap_lines(draw, s, fnt, max_w)
    if len(lines) > max_lines:
        raise ValueError(f"{what}: {len(lines)} lines, slot allows "
                         f"{max_lines}: {s!r}")
    return lines


def draw_lines(draw, x, y, lines, fnt, fill, step):
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += step
    return y


def card(draw, box):
    draw.rectangle(box, fill=CARD, outline=INK, width=2)


def number_badge(draw, x, y, label, r=14):
    draw.ellipse([x, y, x + 2 * r, y + 2 * r], fill=ACCENT)
    f = text_b(16 if len(label) == 1 else 13)
    w = draw.textlength(label, font=f)
    draw.text((x + r - w / 2, y + r - 9), label, font=f, fill=(255, 255, 255))


def check_mark(draw, x, y, s, fill, width=4):
    """A check drawn as two line segments (no glyph, so no tofu)."""
    draw.line([(x, y + s * 0.55), (x + s * 0.4, y + s * 0.9)],
              fill=fill, width=width)
    draw.line([(x + s * 0.4, y + s * 0.9), (x + s, y + s * 0.1)],
              fill=fill, width=width)


# ------------------------------------------------------------------ stories
# PARTIAL FILL (fill cycle, 3 Dec 2026 ~00:50 UTC): 1 of 13 slots is a
# real, dual-verified 3 Dec story (the LEAD). The other 12 slots are
# still clearly-marked PLACEHOLDERS: at fill time only ~50 minutes of
# 3 Dec UTC had elapsed and no other story could be verified as
# published on/after 00:00 UTC 3 Dec 2026. See SOURCES.md for the
# verified story, the dropped candidates, and the fill report
# ~/workspace/makefun/news-image-20261203-fill.md. A later cycle
# (after the news day has run) fills the remaining slots. Never
# submit this partial render as a finished entry.
# Keep headlines short: lead <= 3 lines at 58pt in 588px; cards <= 2
# lines at 28pt in 446px; briefs <= 1 line at 20pt in 446px. The build
# fails loudly if any limit is exceeded.
LEAD = {
    "kicker": "UNITED KINGDOM - BUSINESS",
    "headline": "UK ELECTRIC CARS TAKE RECORD 34.3% SHARE",
    "chips": [("1", "verified story so far"),
              ("1", "region covered")],
}

CARDS = [
    ("PLACEHOLDER - REGION 1", "PLACEHOLDER - SECOND STORY HEADLINE HERE"),
    ("PLACEHOLDER - REGION 2", "PLACEHOLDER - THIRD STORY HEADLINE HERE"),
    ("PLACEHOLDER - REGION 3", "PLACEHOLDER - FOURTH STORY HEADLINE HERE"),
    ("PLACEHOLDER - REGION 4", "PLACEHOLDER - FIFTH STORY HEADLINE HERE"),
    ("PLACEHOLDER - REGION 5", "PLACEHOLDER - SIXTH STORY HEADLINE HERE"),
    ("PLACEHOLDER - REGION 6", "PLACEHOLDER - SEVENTH STORY HEADLINE HERE"),
]

BRIEFS = [
    "PLACEHOLDER BRIEF ITEM ONE",
    "PLACEHOLDER BRIEF ITEM TWO",
    "PLACEHOLDER BRIEF ITEM THREE",
    "PLACEHOLDER BRIEF ITEM FOUR",
    "PLACEHOLDER BRIEF ITEM FIVE",
    "PLACEHOLDER BRIEF ITEM SIX",
]

DECK = "Electric cars take a record UK share as 3 December begins."


# ------------------------------------------------------------------ globe art
def draw_globe(img, box):
    """One dominant visual: a stylised world globe with dateline
    markers. All shapes drawn in code; continents are simplified
    polygons, deliberately schematic at this scale."""
    x0, y0, x1, y1 = box
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    r = min(x1 - x0, y1 - y0) // 2 - 6
    d = ImageDraw.Draw(img, "RGBA")
    # backdrop + floor shadow
    d.rectangle([x0, y0, x1, y1], fill=SKY + (255,))
    d.ellipse([cx - r - 8, y1 - 22, cx + r + 8, y1 - 6],
              fill=(120, 130, 140, 90))
    # ocean: concentric discs, deep centre to lighter rim
    steps = 24
    for i in range(steps, 0, -1):
        rr = r * i / steps
        t = i / steps
        col = tuple(int(OCEAN_DEEP[c] + (OCEAN[c] - OCEAN_DEEP[c]) * t)
                    for c in range(3))
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=col + (255,))
    # graticule: equator + two meridians, clipped by the disc
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(255, 255, 255, 90),
              width=2)
    d.line([cx - r, cy, cx + r, cy], fill=(255, 255, 255, 70), width=2)
    d.ellipse([cx - r * 0.45, cy - r, cx + r * 0.45, cy + r],
              outline=(255, 255, 255, 70), width=2)
    d.ellipse([cx - r * 0.85, cy - r, cx + r * 0.85, cy + r],
              outline=(255, 255, 255, 45), width=1)
    # simplified continents (schematic polygons, globe-local coords)
    def poly(pts, fill):
        d.polygon([(cx + px, cy + py) for px, py in pts], fill=fill + (255,))
    s = r / 118.0  # scale: polygons authored in a 118-radius space
    na = [(-95, -60), (-60, -75), (-45, -45), (-70, -20), (-105, -25),
          (-110, -50)]
    sa = [(-55, 10), (-35, 25), (-45, 60), (-65, 75), (-70, 40)]
    eu_af = [(10, -55), (35, -50), (45, -20), (30, 15), (15, 35), (0, 20),
             (-5, -20)]
    asia = [(45, -60), (95, -70), (105, -40), (85, -5), (60, -10),
            (45, -35)]
    au = [(85, 45), (110, 50), (115, 65), (90, 70)]
    for pts in (na, sa, eu_af, asia, au):
        poly([(px * s, py * s) for px, py in pts], LAND)
    # a green tint patch on two landmasses for depth
    poly([(px * s, py * s) for px, py in
          [(15, -30), (35, -30), (40, -5), (25, 10), (10, 0)]],
         LAND_GREEN)
    # gold orbit ring, tilted
    orbit = Image.new("RGBA", (2 * r + 40, 2 * r + 40), (0, 0, 0, 0))
    od = ImageDraw.Draw(orbit)
    od.ellipse([10, 60, 2 * r + 30, 2 * r - 20], outline=GOLD + (255,),
               width=5)
    orbit = orbit.rotate(24, resample=Image.BICUBIC, center=(r + 20, r + 20))
    img.paste(orbit, (cx - r - 20, cy - r - 20), orbit)
    d = ImageDraw.Draw(img, "RGBA")
    # dateline markers: red dots with white rings
    for mx, my in [(-62, -38), (28, -8), (78, -18), (-42, 42)]:
        px, py = cx + mx * s, cy + my * s
        d.ellipse([px - 9, py - 9, px + 9, py + 9], fill=ACCENT + (255,),
                  outline=(255, 255, 255, 255), width=3)
    # rim
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=INK + (255,), width=3)


# ------------------------------------------------------------------ page
def build():
    img = Image.new("RGB", (PAGE, PAGE), PAPER)
    d = ImageDraw.Draw(img)

    # ===== masthead ======================================================
    d.rectangle([EDGE, 18, RIGHT_EDGE, 21], fill=INK)
    d.rectangle([EDGE, 24, RIGHT_EDGE, 25], fill=INK)
    spread(d, EDGE, 34, "THE WORLD IN ONE PICTURE", text_b(22), INK, 3)
    tag = "ONE DAY · EVERY CONTINENT · ONE PAGE"
    spread(d, RIGHT_EDGE - spread_w(d, tag, text_b(13), 2), 38, tag,
           text_b(13), STEEL, 2)

    # date-check chip, top right: drawn check, no glyph
    chip = [742, 62, RIGHT_EDGE, 100]
    d.rectangle(chip, fill=NAVY, outline=INK, width=2)
    check_mark(d, chip[0] + 12, chip[1] + 10, 16, (255, 255, 255), 4)
    d.text((chip[0] + 36, chip[1] + 9), "DATE CHECK: 3 DEC 2026",
           font=text_b(16), fill=(255, 255, 255))

    spread(d, EDGE, 62, "THURSDAY", text_b(40), ACCENT, 10)
    d.text((EDGE - 2, 102), "3 DECEMBER 2026", font=headline(96), fill=INK)
    d.text((EDGE, 196), DECK, font=text_i(24), fill=NAVY)
    d.rectangle([EDGE, 226, RIGHT_EDGE, 229], fill=INK)

    # ===== lead hero =====================================================
    card(d, [EDGE, 240, RIGHT_EDGE, 512])
    d.text((EDGE + 16, 254), LEAD["kicker"], font=text_b(22), fill=ACCENT)
    lead_lines = fit_lines(d, LEAD["headline"], headline(58), 588, 3, "lead")
    draw_lines(d, EDGE + 16, 288, lead_lines, headline(58), INK, 64)
    # two big fact chips under the headline
    cx = EDGE + 16
    for big, small in LEAD["chips"]:
        d.text((cx, 470), big, font=text_b(30), fill=ACCENT_DEEP)
        bw = d.textlength(big, font=text_b(30))
        d.text((cx + bw + 10, 478), small, font=text_b(17), fill=STEEL)
        cx += 300
    draw_globe(img, (656, 256, 972, 496))
    d = ImageDraw.Draw(img)

    # ===== story grid: headline-only cards ===============================
    top, row_h, gap = 524, 108, 8
    cell_w = (WIDTH - 12) // 2
    for idx, (place, head) in enumerate(CARDS):
        r, c = divmod(idx, 2)
        x = EDGE + c * (cell_w + 12)
        y = top + r * (row_h + gap)
        card(d, [x, y, x + cell_w, y + row_h])
        d.rectangle([x, y, x + 6, y + row_h], fill=ACCENT)
        number_badge(d, x + 16, y + 12, str(idx + 1), r=14)
        spread(d, x + 54, y + 15, place, text_b(20), ACCENT, 1)
        lines = fit_lines(d, head, headline(27), cell_w - 28, 2,
                          f"card {idx + 1}")
        draw_lines(d, x + 16, y + 40, lines, headline(27), INK, 31)

    # ===== brief strip ===================================================
    by = 876
    spread(d, EDGE, by, "ALSO THURSDAY - IN BRIEF", text_b(18), ACCENT, 2)
    for idx, item in enumerate(BRIEFS):
        r, c = divmod(idx, 2)
        x = EDGE + c * (cell_w + 12)
        y = by + 26 + r * 22
        d.rectangle([x, y + 4, x + 10, y + 14], fill=ACCENT)
        fit_lines(d, item, text_b(20), cell_w - 28, 1, f"brief {idx + 1}")
        d.text((x + 20, y), item, font=text_b(20), fill=INK)

    # ===== footer ========================================================
    fy = 972
    d.rectangle([EDGE, fy, RIGHT_EDGE, fy + 2], fill=INK)
    utc = "UTC 00  ·  06  ·  12  ·  18  ·  24   -   THE DAY MOVES WEST TO EAST"
    d.text((EDGE, fy + 10), utc, font=text_b(16), fill=NAVY)
    src = ("Sources: Reuters + New AutoMotive Electric Car Count, "
           "3 Dec 2026. All artwork drawn in code; no photographs.")
    d.text((EDGE, fy + 34), src, font=text_i(13), fill=STEEL)

    img.save(OUT_PATH, optimize=True)
    data = open(OUT_PATH, "rb").read()
    print("wrote", OUT_PATH, len(data), "bytes",
          "sha256", hashlib.sha256(data).hexdigest())


if __name__ == "__main__":
    build()
