#!/usr/bin/env python3
"""THE WORLD IN ONE PICTURE - one day's world news on a single 1024x1024 page.

Renders entry.png for the make.fun news-image-20261203 competition:
masthead + date block, one lead story with a drawn globe, six story
cards and six one-line briefs, footer with UTC strip and sources.
All artwork is drawn in code with PIL; no photographs.
"""
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

FONT_DIR = "/usr/share/fonts/truetype/liberation"
SERIF_B = os.path.join(FONT_DIR, "LiberationSerif-Bold.ttf")
SERIF_I = os.path.join(FONT_DIR, "LiberationSerif-Italic.ttf")
SANS_B = os.path.join(FONT_DIR, "LiberationSans-Bold.ttf")
SANS_I = os.path.join(FONT_DIR, "LiberationSans-Italic.ttf")

PAGE = (246, 241, 231)
PAPER = (255, 253, 245)
INK = (23, 30, 40)
RED = (172, 30, 38)
NAVY = (29, 54, 86)
SLATE = (86, 103, 121)
PANEL = (216, 229, 239)
SHADOW = (182, 194, 204)
CHIP_RED = (138, 22, 30)
TAN = (198, 178, 130)
GREEN = (122, 158, 104)
ORBIT = (226, 156, 42)
WHITE = (255, 255, 255)

MARGIN = 36
RIGHT = 988


def font(path, size):
    return ImageFont.truetype(path, size)


def tracked_width(draw, text, fnt, tracking):
    w = 0.0
    for ch in text:
        w += draw.textlength(ch, font=fnt)
    if text:
        w += tracking * (len(text) - 1)
    return w


def draw_tracked(draw, xy, text, fnt, fill, tracking):
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += draw.textlength(ch, font=fnt) + tracking
    return x - tracking


def fit_lines(draw, text, fnt, max_width, max_lines):
    """Word-wrap text; raise if it needs more than max_lines lines."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=fnt) <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    if len(lines) > max_lines:
        raise ValueError(f"{len(lines)} lines, slot allows {max_lines}: {text!r}")
    return lines


# ---------------------------------------------------------------- stories
LEAD = {
    "kicker": "UNITED KINGDOM - BUSINESS",
    "headline": "UK ELECTRIC CARS TAKE RECORD 34.3% SHARE",
    "chips": [("13", "verified stories"), ("7", "regions covered")],
}
CARDS = [
    ("AUSTRALIA - ECONOMY", "TRADE SURPLUS NARROWS TO A$1.54BN IN OCTOBER"),
    ("CHINA - ECONOMY", "SERVICES PMI RISES TO 51.4 AS GROWTH QUICKENS"),
    ("JAPAN - ECONOMY", "SERVICES GROWTH SLOWS TO SIX-MONTH LOW"),
    ("SOUTH KOREA - BUSINESS", "HYUNDAI OPENS $2BN EV PLANT IN ULSAN"),
    ("MYANMAR - INVESTIGATION", "144 STRIKES HIT SCHOOLS AND HOSPITALS"),
    ("ASIA - MARKETS", "ASIAN STOCKS STRETCH RALLY TO SIXTH DAY"),
]
BRIEFS = [
    "GOLD EASES AFTER 2% RALLY",
    "WIFE SEEKS PROOF OF LIFE FOR MENG",
    "TRUMP PARDONS BOXER JOE LOUIS",
    "FED HIKE ODDS AT 91% FOR DECEMBER 9",
    "YEN TALKS SET AS CURRENCY NEARS 161",
    "UK PETROL FALLS RECORD 16P A LITRE",
]
DECK = "UK EVs hit a record share; Asia's factories diverge; markets rally on."
UTC_LINE = "UTC 00  ·  06  ·  12  ·  18  ·  24   -   THE DAY MOVES WEST TO EAST"
SOURCES_LINE = ("Sources: Reuters, AP, WSJ, FXStreet, S&P Global, SEDaily, BBC, "
                "RAC, 3 Dec 2026. Artwork drawn in code; no photographs.")

# continent outlines for the globe, as (x, y) vertex lists
TAN_POLYS = [
    [(900,309), (903,309), (903,310), (906,313), (906,314), (908,316), (908,318), (909,319), (909,321), (910,322), (910,323), (911,324), (911,326), (912,327), (912,329), (913,330), (913,332), (914,333), (914,335), (915,336), (915,337), (914,338), (914,339), (913,340), (913,341), (912,342), (912,343), (911,344), (911,345), (909,347), (909,348), (908,349), (908,350), (907,351), (907,352), (905,354), (905,355), (904,356), (904,357), (903,358), (903,359), (902,360), (902,361), (900,363), (900,364), (899,365), (899,366), (898,367), (898,368), (897,369), (897,370), (896,371), (895,370), (891,370), (890,369), (886,369), (885,368), (881,368), (880,367), (876,367), (875,366), (871,366), (870,365), (870,364), (869,363), (869,362), (868,361), (868,360), (866,358), (866,357), (865,356), (865,355), (863,353), (863,352), (862,351), (862,350), (861,349), (861,348), (859,346), (859,345), (858,344), (858,343), (857,342), (857,318), (861,318), (862,317), (866,317), (867,316), (870,316), (871,315), (875,315), (876,314), (880,314), (881,313), (885,313), (886,312), (890,312), (891,311), (894,311), (895,310), (899,310)],
    [(823,322), (824,323), (828,323), (829,324), (833,324), (834,325), (837,325), (838,326), (842,326), (843,327), (847,327), (847,328), (848,329), (848,331), (849,332), (849,334), (850,335), (850,337), (851,338), (851,340), (852,341), (852,342), (853,343), (853,345), (854,346), (854,348), (855,349), (855,351), (856,352), (856,354), (857,355), (857,357), (856,358), (856,359), (855,360), (855,361), (854,362), (854,363), (853,364), (853,366), (852,367), (852,368), (852,364), (851,363), (851,360), (850,359), (850,355), (849,354), (849,350), (848,349), (848,347), (847,346), (828,346), (827,347), (827,349), (826,350), (826,355), (825,356), (825,361), (824,362), (824,367), (823,368), (823,373), (822,374), (822,376), (823,377), (824,377), (826,379), (827,379), (828,380), (829,380), (831,382), (832,382), (833,383), (834,383), (836,385), (837,385), (838,386), (849,375), (848,376), (848,377), (847,378), (847,379), (846,380), (846,382), (845,383), (845,384), (844,385), (844,386), (843,387), (843,388), (842,389), (842,390), (841,391), (841,392), (838,395), (838,396), (835,399), (835,400), (832,403), (832,404), (829,407), (829,408), (828,409), (814,395), (814,392), (813,391), (813,384), (812,383), (812,376), (811,375), (811,368), (810,367), (810,360), (809,359), (809,355), (810,354), (810,353), (811,352), (811,350), (812,349), (812,348), (813,347), (813,346), (814,345), (814,343), (815,342), (815,341), (816,340), (816,338), (817,337), (817,336), (818,335), (818,333), (819,332), (819,331), (820,330), (820,329), (821,328), (821,326), (822,325), (822,324), (823,323)],
    [(756,303), (756,304), (757,305), (757,306), (758,307), (758,308), (759,309), (759,310), (760,311), (760,312), (761,313), (761,314), (762,315), (762,316), (763,317), (763,319), (764,320), (763,319), (762,320), (761,320), (760,321), (758,321), (757,322), (757,323), (758,324), (757,323), (756,323), (755,324), (754,324), (753,325), (752,325), (751,326), (752,327), (753,327), (750,327), (749,328), (748,328), (747,329), (748,330), (746,330), (744,332), (745,333), (744,332), (743,333), (743,334), (744,335), (743,334), (742,335), (741,334), (740,335), (739,335), (738,336), (738,337), (739,338), (738,337), (737,337), (735,339), (736,340), (735,339), (734,340), (733,340), (732,341), (732,342), (731,342), (730,343), (730,344), (729,344), (728,345), (729,346), (727,346), (726,347), (726,348), (725,348), (724,349), (725,350), (727,350), (728,351), (729,351), (730,350), (728,348), (729,348), (729,349), (730,350), (732,348), (731,347), (733,347), (734,346), (732,344), (733,345), (735,345), (736,344), (734,342), (736,344), (739,341), (738,340), (739,341), (740,340), (741,340), (742,339), (741,338), (743,338), (744,337), (744,341), (745,342), (745,343), (746,344), (746,345), (748,347), (749,347), (750,348), (751,348), (752,349), (753,349), (746,356), (745,355), (739,355), (738,354), (732,354), (731,353), (727,353), (728,352), (726,350), (724,350), (723,351), (724,352), (725,352), (724,352), (723,351), (722,352), (719,352), (718,351), (712,351), (712,349), (711,348), (711,344), (710,343), (710,336), (711,335), (711,334), (712,333), (712,331), (713,330), (713,329), (714,328), (714,327), (715,326), (715,325), (716,324), (716,323), (717,322), (717,321), (718,321), (720,319), (721,319), (722,318), (723,318), (724,317), (726,317), (727,316), (728,316), (729,315), (730,315), (731,314), (732,314), (733,313), (735,313), (736,312), (737,312), (738,311), (739,311), (740,310), (741,310), (742,309), (744,309), (745,308), (746,308), (747,307), (748,307), (749,306), (750,306), (751,305), (753,305), (754,304), (755,304)],
    [(760,385), (762,387), (763,387), (766,390), (767,390), (770,393), (771,393), (774,396), (775,396), (778,399), (779,399), (780,400), (780,401), (779,402), (779,404), (778,405), (778,408), (777,407), (776,407), (775,406), (771,406), (770,407), (769,407), (768,408), (767,408), (765,410), (765,411), (764,412), (764,413), (763,414), (763,418), (764,419), (764,420), (765,421), (765,422), (767,424), (768,424), (769,425), (770,425), (771,426), (772,426), (772,428), (771,429), (771,431), (770,432), (770,433), (769,434), (768,434), (764,438), (763,438), (759,442), (758,442), (754,446), (753,446), (751,448), (751,445), (750,444), (750,438), (749,437), (749,431), (748,430), (748,425), (747,424), (747,418), (746,417), (746,413), (747,412), (747,411), (748,410), (748,409), (749,408), (749,407), (750,406), (750,405), (751,404), (751,403), (752,402), (752,401), (753,400), (753,399), (754,398), (754,397), (755,396), (755,395), (756,394), (756,393), (757,392), (757,391), (758,390), (758,389), (759,388), (759,387), (760,386)],
    [(896,419), (897,420), (901,420), (902,421), (906,421), (907,422), (910,422), (911,423), (915,423), (914,424), (914,425), (913,426), (913,427), (912,428), (912,429), (911,430), (911,431), (909,433), (909,434), (908,435), (908,436), (906,438), (906,439), (903,442), (901,442), (900,443), (900,440), (899,439), (899,434), (898,433), (898,428), (897,427), (897,422), (896,421)],
    [(918,424), (920,424), (920,425), (921,426), (921,428), (922,429), (922,431), (923,432), (923,433), (924,434), (924,436), (925,437), (925,438), (921,438), (920,439), (916,439), (915,440), (911,440), (910,441), (909,441), (909,440), (911,438), (911,437), (913,435), (913,434), (914,433), (914,432), (915,431), (915,430), (916,429), (916,428), (917,427), (917,426), (918,425)],
    [(763,323), (766,323), (766,324), (767,325), (767,326), (768,327), (768,328), (769,329), (769,330), (770,331), (770,332), (764,338), (764,337), (763,336), (763,335), (762,334), (762,333), (760,331), (759,331), (758,330), (757,330), (756,329), (755,329), (756,329), (759,326), (760,326), (761,325), (763,325), (764,324)],
    [(712,324), (711,325), (711,326), (710,327), (710,328), (709,329), (709,330), (708,331), (708,332), (708,330), (707,329), (707,327), (708,327), (710,325), (711,325)],
]
GREEN_POLYS = [
    [(828,347), (847,347), (847,349), (848,350), (848,354), (849,355), (849,359), (850,360), (850,363), (851,364), (851,368), (852,369), (852,371), (838,385), (837,384), (836,384), (834,382), (833,382), (832,381), (831,381), (829,379), (828,379), (827,378), (826,378), (824,376), (823,376), (823,374), (824,373), (824,368), (825,367), (825,362), (826,361), (826,356), (827,355), (827,350), (828,349)],
]

# ------------------------------------------------------------------ globe
GLOBE_C = (814, 376)
OCEAN_DEEP = (24, 58, 96)
OCEAN_LITE = (43, 92, 140)


def ocean_palette():
    pal = []
    for i in range(24):
        t = (i + 1) / 24
        pal.append(tuple(int(s + (e - s) * t) for s, e in zip(OCEAN_DEEP, OCEAN_LITE)))
    return pal


def draw_globe(img):
    d = ImageDraw.Draw(img)
    cx, cy = GLOBE_C
    # soft ground shadow under the sphere
    d.ellipse([692, 474, 936, 490], fill=SHADOW)
    # radial ocean: 24 nested discs, deep centre to light rim
    pal = ocean_palette()
    for i in range(23, -1, -1):
        r = 114 * (i + 1) / 24
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=pal[i])
    # graticule in translucent white, each stroke composited as its own
    # layer so the meridian/equator crossings blend only once
    def overlay(draw_fn):
        layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
        draw_fn(ImageDraw.Draw(layer))
        img.paste(Image.alpha_composite(img.convert("RGBA"), layer).convert("RGB"), (0, 0))
    overlay(lambda ld: ld.ellipse([762.5, 262, 865.5, 490], outline=(255, 255, 255, 70), width=2))
    overlay(lambda ld: ld.line([703, 376, 925, 376], fill=(255, 255, 255, 70), width=2))
    # a second, fainter meridian ellipse offset to the west
    overlay(lambda ld: ld.ellipse([717.5, 262, 910.5, 490], outline=(255, 255, 255, 45), width=1))
    d = ImageDraw.Draw(img)
    # continents
    for poly in TAN_POLYS:
        d.polygon(poly, fill=TAN)
    for poly in GREEN_POLYS:
        d.polygon(poly, fill=GREEN)
    # orbit ring: tilted ellipse stroke, rotated as its own layer
    ring = Image.new("RGBA", img.size, (0, 0, 0, 0))
    rd = ImageDraw.Draw(ring)
    rd.ellipse([cx - 124, cy - 74, cx + 124, cy + 74], outline=ORBIT + (255,), width=5)
    ring = ring.rotate(24, resample=Image.BICUBIC, center=GLOBE_C)
    img.paste(Image.alpha_composite(img.convert("RGBA"), ring).convert("RGB"), (0, 0))
    d = ImageDraw.Draw(img)
    # location pins: white halo disc + red core; the core is stamped as a
    # true circle (pixel-centre distance) rather than a PIL ellipse, whose
    # rasteriser leaves the diagonal corners of the core unfilled
    yy, xx = np.mgrid[0:img.size[1], 0:img.size[0]]
    for px, py in [(754, 339), (889, 358), (841, 368), (773, 416)]:
        d.ellipse([px - 9, py - 9, px + 9, py + 9], fill=WHITE)
        arr = np.array(img)
        core = (xx - px) ** 2 + (yy - py) ** 2 <= 42.25
        arr[core] = RED
        img.paste(Image.fromarray(arr), (0, 0))
        d = ImageDraw.Draw(img)
    # rim
    d.ellipse([700, 262, 928, 490], outline=INK, width=3)
    return img


# ------------------------------------------------------------------- page
def build():
    img = Image.new("RGB", (W, H), PAGE)
    d = ImageDraw.Draw(img)

    # top rules
    d.rectangle([MARGIN, 18, RIGHT, 21], fill=INK)
    d.rectangle([MARGIN, 24, RIGHT, 25], fill=INK)

    # masthead + tagline
    f_mast = font(SANS_B, 22)
    draw_tracked(d, (MARGIN, 34), "THE WORLD IN ONE PICTURE", f_mast, INK, 3)
    f_tag = font(SANS_B, 13)
    tag = "ONE DAY · EVERY CONTINENT · ONE PAGE"
    tw = tracked_width(d, tag, f_tag, 2.0)
    draw_tracked(d, (RIGHT - tw, 38), tag, f_tag, SLATE, 2.0)

    # weekday + date chip
    f_thu = font(SANS_B, 40)
    draw_tracked(d, (MARGIN, 62), "THURSDAY", f_thu, RED, 10)
    d.rectangle([742, 62, 988, 100], fill=INK)
    d.rectangle([744, 64, 986, 98], fill=NAVY)
    d.line([(754, 80), (760, 86), (770, 73)], fill=WHITE, width=4)
    f_chip = font(SANS_B, 16)
    d.text((778, 71), "DATE CHECK: 3 DEC 2026", font=f_chip, fill=WHITE)

    # big date + deck + rule
    f_date = font(SERIF_B, 96)
    d.text((34, 102), "3 DECEMBER 2026", font=f_date, fill=INK)
    f_deck = font(SANS_I, 24)
    d.text((36, 196), DECK, font=f_deck, fill=NAVY)
    d.rectangle([MARGIN, 226, RIGHT, 229], fill=INK)

    # lead box
    d.rectangle([MARGIN, 240, RIGHT, 512], fill=PAPER)
    d.rectangle([MARGIN, 240, RIGHT, 512], outline=INK, width=2)
    d.rectangle([656, 256, 972, 496], fill=PANEL)
    img = draw_globe(img)
    d = ImageDraw.Draw(img)

    f_kick = font(SANS_B, 22)
    d.text((52, 254), LEAD["kicker"], font=f_kick, fill=RED)
    f_head = font(SERIF_B, 58)
    lines = fit_lines(d, LEAD["headline"], f_head, 588, 3)
    for i, line in enumerate(lines):
        d.text((52, 288 + i * 64), line, font=f_head, fill=INK)
    f_num = font(SANS_B, 30)
    f_lab = font(SANS_B, 17)
    for j, (num, label) in enumerate(LEAD["chips"]):
        x = 53 + j * 300
        d.text((x - 1, 470), num, font=f_num, fill=CHIP_RED)
        nw = d.textlength(num, font=f_num)
        d.text((x - 1 + nw + 10, 478), label, font=f_lab, fill=SLATE)

    # cards
    f_tag2 = font(SANS_B, 20)
    f_card = font(SERIF_B, 27)
    for idx, (tag, head) in enumerate(CARDS):
        x0 = 36 + (idx % 2) * 482
        y0 = 524 + (idx // 2) * 116
        d.rectangle([x0, y0, x0 + 470, y0 + 108], fill=PAPER)
        d.rectangle([x0, y0, x0 + 470, y0 + 108], outline=INK, width=2)
        d.rectangle([x0, y0, x0 + 6, y0 + 108], fill=RED)
        d.ellipse([x0 + 16, y0 + 12, x0 + 44, y0 + 40], fill=RED)
        num = str(idx + 1)
        f_disc = font(SANS_B, 16)
        nw = d.textlength(num, font=f_disc)
        d.text((x0 + 30 - round(nw / 2), y0 + 17), num, font=f_disc, fill=WHITE)
        draw_tracked(d, (x0 + 54, y0 + 15), tag, f_tag2, RED, 1.0)
        lines = fit_lines(d, head, f_card, 442, 2)
        for i, line in enumerate(lines):
            d.text((x0 + 16, y0 + 40 + i * 31), line, font=f_card, fill=INK)

    # briefs
    f_bhead = font(SANS_B, 18)
    draw_tracked(d, (MARGIN, 876), "ALSO THURSDAY - IN BRIEF", f_bhead, RED, 2.0)
    f_brief = font(SANS_B, 20)
    for i, brief in enumerate(BRIEFS):
        col = i % 2
        row = i // 2
        x0 = 36 + col * 482
        y0 = 902 + row * 22
        d.rectangle([x0, y0 + 4, x0 + 10, y0 + 14], fill=RED)
        d.text((x0 + 20, y0), brief, font=f_brief, fill=INK)

    # footer
    d.rectangle([MARGIN, 972, RIGHT, 974], fill=INK)
    f_utc = font(SANS_B, 16)
    d.text((MARGIN, 982), UTC_LINE, font=f_utc, fill=NAVY)
    f_src = font(SANS_I, 13)
    d.text((MARGIN, 1006), SOURCES_LINE, font=f_src, fill=SLATE)

    save_png(OUT, img)
    print("wrote", OUT, os.path.getsize(OUT), "bytes")


# ------------------------------------------------------------- PNG output
def _filtered_rows(arr):
    """Yield (filter_type, bytes) per row, choosing the filter with the
    lowest sum of absolute signed byte values (the libpng heuristic)."""
    h, w, _ = arr.shape
    prev = np.zeros((w * 3,), dtype=np.int32)
    for y in range(h):
        cur = arr[y].reshape(-1).astype(np.int32)
        left = np.zeros_like(cur)
        left[3:] = cur[:-3]
        upleft = np.zeros_like(prev)
        upleft[3:] = prev[:-3]
        cand = {
            0: cur,
            1: cur - left,
            2: cur - prev,
            3: cur - ((left + prev) // 2),
        }
        p = left + prev - upleft
        pa, pb, pc = np.abs(p - left), np.abs(p - prev), np.abs(p - upleft)
        pred = np.where((pa <= pb) & (pa <= pc), left,
                        np.where(pb <= pc, prev, upleft))
        cand[4] = cur - pred
        best_k, best_cost, best_bytes = 0, None, None
        for k in range(5):
            b = (cand[k] % 256).astype(np.uint8)
            signed = b.astype(np.int16)
            signed[signed > 127] -= 256
            cost = int(np.abs(signed).sum())
            if best_cost is None or cost < best_cost:
                best_k, best_cost, best_bytes = k, cost, b.tobytes()
        yield best_k, best_bytes
        prev = cur


def save_png(path, img):
    """Write an RGB PNG: per-row adaptive filtering + zlib level 9,
    IDAT split into 64 KiB chunks."""
    import struct
    import zlib

    arr = np.asarray(img).astype(np.int32)
    raw = bytearray()
    for k, row in _filtered_rows(arr):
        raw.append(k)
        raw += row
    # filtered data compresses best with the filtered-data strategy and a
    # full-size deflate memory window (the libpng settings)
    co = zlib.compressobj(9, zlib.DEFLATED, 15, 9, zlib.Z_FILTERED)
    comp = co.compress(bytes(raw)) + co.flush()

    def chunk(typ, payload):
        c = struct.pack(">I", len(payload)) + typ + payload
        return c + struct.pack(">I", zlib.crc32(typ + payload) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", img.size[0], img.size[1], 8, 2, 0, 0, 0)
    out = bytearray(b"\x89PNG\r\n\x1a\n")
    out += chunk(b"IHDR", ihdr)
    for i in range(0, len(comp), 65536):
        out += chunk(b"IDAT", comp[i:i + 65536])
    out += chunk(b"IEND", b"")
    with open(path, "wb") as fh:
        fh.write(bytes(out))


if __name__ == "__main__":
    build()
