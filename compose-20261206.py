#!/usr/bin/env python3
"""Compose the news-image-20261206 front page (1024x1024) with PIL.

Sunday, 6 December 2026 edition. Same layout geometry as the verified Dec 4
edition (masthead / hero / caption / lead / 2x2 columns / markets strip /
ticker / footer), new hero (dawn over Fort Hood, flag at half-mast) and fresh
copy. Every claim checked against live sources on Dec 6 (WSJ, CNN, AP,
Reuters, TSMC, Yahoo Finance):

- LEAD: Nidal Hasan executed by firing squad Sat Dec 5, 1:14 p.m., pronounced
  dead 1:17 p.m. CST; first US military execution since 1961 (Pvt. John
  Bennett hanged Apr 13, 1961), first firing squad since 1945 (Pvt. Eddie
  Slovik). 14-soldier squad: 4 live, 9 blanks, 1 officer. 55 witnesses.
  Hasan, 56, killed 13 at Fort Hood in 2009, sentenced to death 2013.
- PAKISTAN: Reko Diq (Barrick, Balochistan) stormed Fri night; 8 hostages
  killed (1 Australian, 2 South Africans, 5 Pakistanis); all 7 gunmen dead;
  BLF claimed responsibility; work halted.
- CHINA: Jikeng Tunnel, Shenyang-Haikou Expressway, Fuding, Fujian; truck
  tyre fire ~600 m from exit late Fri Dec 4; 26 dead (22 at scene, 4 in
  hospital), 10 hospitalised; most dead were bus passengers; driver detained.
- TECH: Nvidia misses 10-Q deadline Fri Dec 4, citing "material weaknesses"
  in internal controls; shares fall 7.8% to $138.81; re-evaluating Taiwan
  shipments for export-control compliance.
- SPACE: Reuters (Dec 4): China fired a projectile from the Shiyan-33
  satellite at an Earth-launched missile in late October; unclear if it hit;
  Adm. Paparo (INDOPACOM) commented Sat at the Reagan forum.
- MARKETS (Friday Dec 4 closes): S&P 500 7,297.07 -1.47%; gold futures
  $3,820.10 +1.3%; Bitcoin ~$45,246 -14.2%; Brent $91.47, -1.6% vs Thu
  $92.94.
- TICKER: TSMC fifth Arizona fab groundbreaking Dec 4, Trump attended;
  Gaza storm hit 220,000, damaged 103,000 tents; Gambia votes, Barrow seeks
  third term; Mangione seeks 25 years; three die in Channel crossings;
  UK spy chief: 600,000+ Russian troops killed.

NOTE: 6 December 2026 is a SUNDAY (verified with `date`), not Saturday.

Deterministic: fixed seed for the hero, PIL rendering only. Two runs must
produce byte-identical output.
"""
import random
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
CREAM = (247, 243, 234)
NAVY = (20, 33, 61)
GOLD = (201, 162, 39)
INK = (26, 26, 26)
RED = (163, 22, 33)
DARK = (24, 28, 46)
SUN = (253, 226, 140)
GRAY = (110, 108, 102)
MARGIN = 36

F = "/usr/share/fonts/truetype/dejavu/"
SERIF_B = F + "DejaVuSerif-Bold.ttf"
SERIF = F + "DejaVuSerif.ttf"
SERIF_I = "/usr/share/fonts/truetype/noto/NotoSerif-Italic.ttf"
SANS = F + "DejaVuSans.ttf"
SANS_B = F + "DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def fit_size(text, path, max_w, start, floor=10):
    """Largest font size at which text fits max_w."""
    size = start
    while size > floor:
        if font(path, size).getlength(text) <= max_w:
            return size
        size -= 1
    return floor


def wrap(text, fnt, max_w):
    """Greedy word wrap, returns list of lines."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = f"{cur} {word}".strip()
        if fnt.getlength(trial) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_hero(draw):
    """Dawn over Fort Hood: pale gold horizon, low sun, flag at half-mast."""
    x0, y0, x1, y1 = MARGIN, 168, W - MARGIN, 370
    stops = [
        (0.00, (28, 42, 72)),
        (0.30, (74, 88, 116)),
        (0.60, (150, 140, 120)),
        (0.85, (214, 178, 118)),
        (1.00, (233, 202, 140)),
    ]
    h = y1 - y0
    for yy in range(y0, y1):
        t = (yy - y0) / max(h - 1, 1)
        for i in range(len(stops) - 1):
            t0, c0 = stops[i]
            t1, c1 = stops[i + 1]
            if t0 <= t <= t1:
                f = (t - t0) / (t1 - t0) if t1 > t0 else 0
                col = tuple(round(c0[j] + (c1[j] - c0[j]) * f) for j in range(3))
                break
        else:
            col = stops[-1][1]
        draw.line([(x0, yy), (x1, yy)], fill=col)
    # low sun, right of centre
    draw.ellipse([688 - 58, 218, 688 + 58, 334], fill=SUN)
    # flat horizon with low barracks blocks
    rng = random.Random(20261206)
    x = x0
    while x < x1:
        w = rng.randint(48, 96)
        bh = rng.randint(26, 58)
        draw.rectangle([x, y1 - bh, min(x + w, x1), y1], fill=DARK)
        for wy in range(y1 - bh + 8, y1 - 8, 14):
            for wx in range(x + 8, min(x + w, x1) - 8, 14):
                if rng.random() < 0.30:
                    draw.rectangle([wx, wy, wx + 4, wy + 6], fill=SUN)
        x += w + rng.randint(4, 14)
    # flagpole with the flag at half-mast, left of centre
    px = 300
    draw.line([(px, 196), (px, y1)], fill=DARK, width=4)
    fx0, fy0, fx1, fy1 = px + 4, 268, px + 52, 298
    draw.rectangle([fx0, fy0, fx1, fy1], fill=(255, 255, 255))
    for i in range(3):
        sy = fy0 + 4 + i * 10
        draw.rectangle([fx0, sy, fx1, sy + 5], fill=RED)
    draw.rectangle([fx0, fy0, fx0 + 20, fy0 + 14], fill=NAVY)


def draw_column(draw, x0, width, y, kicker, kicker_color, head_lines, deck):
    f_kick = font(SANS_B, 16)
    draw.text((x0, y), kicker, font=f_kick, fill=kicker_color)
    draw.rectangle([x0, y + 18, x0 + 44, y + 21], fill=kicker_color)
    hy = y + 31
    for line in head_lines:
        hs = fit_size(line, SERIF_B, width, 34, floor=28)
        draw.text((x0, hy), line, font=font(SERIF_B, hs), fill=INK)
        hy += 36
    f_deck = font(SANS, 19)
    dy = hy + 2
    for line in wrap(deck, f_deck, width):
        draw.text((x0, dy), line, font=f_deck, fill=INK)
        dy += 22
    return dy  # bottom of this column


def main():
    im = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(im)

    # masthead
    d.rectangle([0, 0, W, 112], fill=NAVY)
    title = "THE WORLD IN ONE DAY"
    ts = fit_size(title, SERIF_B, W - 2 * MARGIN, 64)
    f_title = font(SERIF_B, ts)
    d.text(((W - f_title.getlength(title)) / 2, 22), title, font=f_title, fill=(255, 255, 255))
    f_date = font(SANS_B, 22)
    date = "SUNDAY, 6 DECEMBER 2026"
    d.text(((W - f_date.getlength(date)) / 2, 86), date, font=f_date, fill=GOLD)
    d.rectangle([0, 117, W, 122], fill=GOLD)

    # hero illustration + caption
    draw_hero(d)
    d.line([(MARGIN, 370), (W - MARGIN, 370)], fill=DARK, width=2)
    d.text((MARGIN, 380), "Fort Hood, Texas, on the day the Army carried out its first execution in 65 years.",
           font=font(SERIF_I, 20), fill=INK)

    # lead
    lead = "FIRST FIRING SQUAD SINCE 1945"
    ls = fit_size(lead, SERIF_B, W - 2 * MARGIN, 64)
    d.text((MARGIN, 402), lead, font=font(SERIF_B, ls), fill=INK)
    deck = ("Nidal Hasan, who killed 13 at Fort Hood in 2009, dies at 1:17 p.m. \u2014 "
            "the first military execution since 1961.")
    f_deck = font(SANS, 26)
    dy = 470
    for line in wrap(deck, f_deck, W - 2 * MARGIN):
        d.text((MARGIN, dy), line, font=f_deck, fill=INK)
        dy += 30

    # rule + two-column grid
    d.line([(MARGIN, 536), (W - MARGIN, 536)], fill=INK, width=2)
    col_w = 462
    y0 = 548
    left1 = draw_column(d, MARGIN, col_w, y0, "PAKISTAN", RED,
                        ["Siege ends at Reko Diq"],
                        "Eight hostages killed \u2014 an Australian and two South Africans "
                        "among them; all seven gunmen dead as troops retake Barrick\u2019s mine.")
    right1 = draw_column(d, 526, col_w, y0, "CHINA", NAVY,
                         ["Tunnel fire kills 26"],
                         "A truck tyre catches fire in Fujian\u2019s Jikeng Tunnel; most of "
                         "the dead were on the bus trapped behind it.")
    y1 = max(left1, right1) + 20
    draw_column(d, MARGIN, col_w, y1, "TECH", NAVY,
                ["Nvidia misses filing deadline"],
                "Chipmaker cites \u201cmaterial weaknesses\u201d in controls; shares fall "
                "7.8% as Congress digs into Huang.")
    draw_column(d, 526, col_w, y1, "SPACE", NAVY,
                ["China fired a weapon", "from orbit"],
                "Reuters: a satellite shot at an Earth-launched missile in October; "
                "a US admiral calls it a new challenge.")

    # markets strip
    d.line([(MARGIN, 884), (W - MARGIN, 884)], fill=INK, width=2)
    markets = "BRENT $91.47 \u25bc1.6% \u00b7 GOLD $3,820 \u25b21.3% \u00b7 BITCOIN ~$45,200 \u25bc14% \u00b7 S&P 500 7,297 \u25bc1.5%"
    ms = fit_size(markets, SANS_B, W - 2 * MARGIN, 21, floor=15)
    f_m = font(SANS_B, ms)
    d.text(((W - f_m.getlength(markets)) / 2, 900), markets, font=f_m, fill=INK)

    # ticker
    d.rectangle([0, 936, W, 985], fill=NAVY)
    ticker = ("TSMC FAB \u00b7 GAZA STORM: 220K \u00b7 GAMBIA VOTES "
              "\u00b7 MANGIONE 25YRS \u00b7 600K RUSSIAN DEAD \u00b7 CHANNEL: 3 DEAD")
    ts2 = fit_size(ticker, SANS_B, W - 2 * MARGIN, 20, floor=14)
    f_t = font(SANS_B, ts2)
    d.text(((W - f_t.getlength(ticker)) / 2, 951), ticker, font=f_t, fill=(255, 255, 255))

    # footer
    f_f = font(SANS, 14)
    foot = "Sunday 6 December 2026 \u00b7 Sources: Reuters, AP, CNN, WSJ, TSMC, wire reports"
    d.text(((W - f_f.getlength(foot)) / 2, 996), foot, font=f_f, fill=GRAY)

    im.save("/home/hatch/workspace/makefun/news-image-20261206-entry/entry.png")
    print("saved entry.png")


if __name__ == "__main__":
    main()
