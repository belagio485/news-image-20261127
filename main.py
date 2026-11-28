#!/usr/bin/env python3
"""news-image-20261127: one image summing up world news of Friday 27 Nov 2026.

Deterministic PIL drawing. No network, no randomness, no clock reads.
Writes /output/entry.png (1024x1024 PNG). Running twice gives identical bytes.
"""
import os
import textwrap

from PIL import Image, ImageDraw, ImageFont

W = 1024
H = 1024
OUT = "/output/entry.png"

PAPER = (247, 243, 233)
INK = (24, 26, 32)
MUTED = (92, 96, 108)
RULE = (196, 190, 174)
RED = (178, 34, 52)
NAVY = (27, 58, 95)
TEAL = (18, 110, 108)
GOLD = (184, 134, 11)
PLUM = (92, 58, 110)
SLATE = (52, 64, 80)
GREEN = (46, 110, 64)
PANEL_BG = (255, 255, 255)
CHIP_BG = (238, 233, 219)

FONT_CANDIDATES_BOLD = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf",
]
FONT_CANDIDATES_REG = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    "/usr/share/fonts/TTF/DejaVuSans.ttf",
]
FONT_CANDIDATES_SERIF_BOLD = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
]


def load_font(paths, size):
    for p in paths:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except OSError:
                continue
    return ImageFont.load_default()


def wrap(draw, text, font, max_width):
    words = text.split()
    lines = []
    cur = ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=font) <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_centered(draw, cx, y, text, font, fill):
    tw = draw.textlength(text, font=font)
    draw.text((cx - tw / 2, y), text, font=font, fill=fill)
    return y


def chip(draw, x, y, text, font, fg, bg):
    tw = draw.textlength(text, font=font)
    pad_x = 10
    pad_y = 5
    draw.rounded_rectangle([x, y, x + tw + pad_x * 2, y + 26], radius=8, fill=bg)
    draw.text((x + pad_x, y + pad_y - 1), text, font=font, fill=fg)
    return x + tw + pad_x * 2


def icon_ship(draw, cx, cy, s, color):
    # hull
    draw.polygon(
        [(cx - s, cy + s * 0.2), (cx + s, cy + s * 0.2), (cx + s * 0.7, cy + s * 0.7), (cx - s * 0.7, cy + s * 0.7)],
        fill=color,
    )
    draw.rectangle([cx - s * 0.55, cy - s * 0.35, cx + s * 0.35, cy + s * 0.2], fill=color)
    draw.rectangle([cx - s * 0.1, cy - s * 0.85, cx + s * 0.12, cy - s * 0.35], fill=color)
    # waves
    for i in range(3):
        yy = cy + s * 0.85 + i * 6
        draw.arc([cx - s * 0.9, yy - 6, cx - s * 0.2, yy + 6], 0, 180, fill=color, width=3)
        draw.arc([cx - s * 0.1, yy - 6, cx + s * 0.6, yy + 6], 0, 180, fill=color, width=3)


def icon_ballot(draw, cx, cy, s, color):
    draw.rectangle([cx - s * 0.75, cy - s * 0.1, cx + s * 0.75, cy + s * 0.85], outline=color, width=4)
    draw.line([(cx - s * 0.45, cy - s * 0.1), (cx + s * 0.45, cy - s * 0.1)], fill=color, width=4)
    draw.rectangle([cx - s * 0.4, cy - s * 0.95, cx + s * 0.4, cy - s * 0.1], fill=color)
    draw.line([(cx - s * 0.22, cy - s * 0.62), (cx - s * 0.02, cy - s * 0.42), (cx + s * 0.28, cy - s * 0.78)], fill=(255, 255, 255), width=5)


def icon_scale(draw, cx, cy, s, color):
    draw.line([(cx, cy - s * 0.9), (cx, cy + s * 0.55)], fill=color, width=5)
    draw.line([(cx - s * 0.85, cy - s * 0.62), (cx + s * 0.85, cy - s * 0.62)], fill=color, width=5)
    draw.ellipse([cx - 6, cy - s * 0.98, cx + 6, cy - s * 0.86], fill=color)
    for sx in (-1, 1):
        px = cx + sx * s * 0.85
        draw.line([(px, cy - s * 0.62), (px - s * 0.32, cy - s * 0.05)], fill=color, width=3)
        draw.line([(px, cy - s * 0.62), (px + s * 0.32, cy - s * 0.05)], fill=color, width=3)
        draw.arc([px - s * 0.38, cy - s * 0.18, px + s * 0.38, cy + s * 0.18], 0, 180, fill=color, width=4)
    draw.rectangle([cx - s * 0.4, cy + s * 0.55, cx + s * 0.4, cy + s * 0.72], fill=color)


def icon_bolt(draw, cx, cy, s, color):
    pts = [
        (cx + s * 0.25, cy - s * 1.0),
        (cx - s * 0.55, cy + s * 0.15),
        (cx - s * 0.05, cy + s * 0.15),
        (cx - s * 0.3, cy + s * 1.0),
        (cx + s * 0.6, cy - s * 0.25),
        (cx + s * 0.08, cy - s * 0.25),
    ]
    draw.polygon(pts, fill=color)


def icon_gavel(draw, cx, cy, s, color):
    draw.line([(cx - s * 0.7, cy + s * 0.7), (cx + s * 0.35, cy - s * 0.35)], fill=color, width=7)
    draw.rectangle([cx + s * 0.05, cy - s * 0.85, cx + s * 0.95, cy - s * 0.3], fill=color)
    draw.rectangle([cx - s * 0.85, cy + s * 0.78, cx + s * 0.55, cy + s * 0.95], fill=color)


def icon_chart(draw, cx, cy, s, color):
    draw.line([(cx - s * 0.85, cy + s * 0.8), (cx + s * 0.85, cy + s * 0.8)], fill=color, width=4)
    draw.line([(cx - s * 0.85, cy + s * 0.8), (cx - s * 0.85, cy - s * 0.85)], fill=color, width=4)
    pts = [
        (cx - s * 0.6, cy + s * 0.35),
        (cx - s * 0.2, cy - s * 0.1),
        (cx + s * 0.15, cy + s * 0.18),
        (cx + s * 0.6, cy - s * 0.55),
    ]
    draw.line(pts, fill=color, width=5)
    for px, py in pts:
        draw.ellipse([px - 5, py - 5, px + 5, py + 5], fill=color)


ICONS = {
    "ship": icon_ship,
    "ballot": icon_ballot,
    "scale": icon_scale,
    "bolt": icon_bolt,
    "gavel": icon_gavel,
    "chart": icon_chart,
}

PANELS = [
    {
        "kicker": "EUROPE AT WAR",
        "color": RED,
        "icon": "ship",
        "head": "Kyiv braces for winter as sea drones sink warship",
        "body": "Zelensky warns over Trump-Putin ties. Russian flotilla turns back from Libya.",
        "tag": "Reuters / BBC",
    },
    {
        "kicker": "SPAIN VOTES SUNDAY",
        "color": NAVY,
        "icon": "ballot",
        "head": "Sanchez's last push - right ahead, Vox kingmaker",
        "body": "Final rallies before Sunday's snap election. Housing and living costs decide the vote.",
        "tag": "Reuters / CNBC",
    },
    {
        "kicker": "NEW ZEALAND",
        "color": TEAL,
        "icon": "scale",
        "head": "One seat short: Luxon needs the centrists",
        "body": "Final count leaves ruling bloc without a majority. Opportunity party becomes the decider.",
        "tag": "AP",
    },
    {
        "kicker": "UNITED STATES",
        "color": GOLD,
        "icon": "bolt",
        "head": "Thanksgiving storms, then Black Friday rush",
        "body": "Hundreds of thousands without power after storms. Shoppers hunt discounts as inflation bites.",
        "tag": "BBC",
    },
    {
        "kicker": "COURTS",
        "color": PLUM,
        "icon": "gavel",
        "head": "Mushroom appeal, cult verdict, Quebec ban",
        "body": "Patterson to High Court. Kenya cult: 123 more deaths. Canada backs symbols ban.",
        "tag": "BBC",
    },
    {
        "kicker": "MARKETS & SEA",
        "color": SLATE,
        "icon": "chart",
        "head": "Oil $96.57 as Ibiza diesel tanker is towed",
        "body": "Tokyo inflation 2.9%, Korea hikes to 3.25%. Capsized tanker with 7,000t diesel moved off Ibiza.",
        "tag": "Reuters / BBC",
    },
]


def panel(draw, x, y, w, h, p, fonts):
    f_kick, f_head, f_body, f_tag = fonts
    draw.rounded_rectangle([x, y, x + w, y + h], radius=14, fill=PANEL_BG, outline=RULE, width=2)
    draw.rounded_rectangle([x, y, x + w, y + 40], radius=14, fill=p["color"])
    draw.rectangle([x, y + 26, x + w, y + 40], fill=p["color"])
    draw.text((x + 16, y + 10), p["kicker"], font=f_kick, fill=(255, 255, 255))
    tag_w = draw.textlength(p["tag"], font=f_tag)
    draw.text((x + w - 16 - tag_w, y + 11), p["tag"], font=f_tag, fill=(255, 255, 255))
    ICONS[p["icon"]](draw, x + 52, y + 98, 30, p["color"])
    tx = x + 104
    tw = w - 104 - 16
    yy = y + 54
    for line in wrap(draw, p["head"], f_head, tw):
        draw.text((tx, yy), line, font=f_head, fill=INK)
        yy += 26
    yy += 4
    for line in wrap(draw, p["body"], f_body, tw):
        draw.text((tx, yy), line, font=f_body, fill=MUTED)
        yy += 21


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    f_mast = load_font(FONT_CANDIDATES_SERIF_BOLD, 44)
    f_date = load_font(FONT_CANDIDATES_BOLD, 52)
    f_sub = load_font(FONT_CANDIDATES_REG, 20)
    f_kick = load_font(FONT_CANDIDATES_BOLD, 17)
    f_head = load_font(FONT_CANDIDATES_BOLD, 22)
    f_body = load_font(FONT_CANDIDATES_REG, 18)
    f_tag = load_font(FONT_CANDIDATES_BOLD, 15)
    f_ticker = load_font(FONT_CANDIDATES_BOLD, 18)
    f_foot = load_font(FONT_CANDIDATES_REG, 17)
    fonts = (f_kick, f_head, f_body, f_tag)

    # top rule + masthead
    d.rectangle([0, 0, W, 10], fill=RED)
    draw_centered(d, W // 2, 24, "THE WORLD IN ONE DAY", f_mast, INK)
    draw_centered(d, W // 2, 78, "FRIDAY  •  27 NOVEMBER 2026", f_date, RED)
    draw_centered(
        d,
        W // 2,
        142,
        "One picture of the day's world news — war, votes, storms, courts & markets",
        f_sub,
        MUTED,
    )
    d.line([(36, 176), (W - 36, 176)], fill=INK, width=3)
    d.line([(36, 182), (W - 36, 182)], fill=RULE, width=1)

    # date chips row
    y_chip = 194
    x = 36
    x = chip(d, x, y_chip, "27 NOV 2026", f_tag, INK, CHIP_BG) + 10
    x = chip(d, x, y_chip, "6 STORIES", f_tag, INK, CHIP_BG) + 10
    x = chip(d, x, y_chip, "REUTERS • BBC • AP", f_tag, INK, CHIP_BG) + 10
    chip(d, x, y_chip, "JUDGE THE PICTURE", f_tag, (255, 255, 255), NAVY)

    # panels grid 2 x 3
    margin = 36
    gap = 16
    pw = (W - margin * 2 - gap) // 2
    ph = 204
    y0 = 236
    for i, p in enumerate(PANELS):
        col = i % 2
        row = i // 2
        px = margin + col * (pw + gap)
        py = y0 + row * (ph + gap)
        panel(d, px, py, pw, ph, p, fonts)

    # ticker
    ty = y0 + 3 * ph + 2 * gap + 14
    d.rounded_rectangle([36, ty, W - 36, ty + 64], radius=12, fill=INK)
    ticker = "ALSO TODAY:  EU budget talks stall  •  Germany €556bn budget  •  Brent $96.57"
    draw_centered(d, W // 2, ty + 10, ticker, f_ticker, (255, 255, 255))
    draw_centered(
        d,
        W // 2,
        ty + 36,
        "Rupiah Rp18,390/$  •  Every headline happened or was first reported on Friday 27 Nov 2026.",
        f_foot,
        (210, 214, 224),
    )

    # footer
    fy = ty + 78
    d.line([(36, fy), (W - 36, fy)], fill=RULE, width=2)
    draw_centered(
        d,
        W // 2,
        fy + 10,
        "FRIDAY 27 NOVEMBER 2026  —  one day, one picture.  Drawn by program; runs twice, same bytes.",
        f_foot,
        MUTED,
    )

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    img.save(OUT, format="PNG", optimize=False)


if __name__ == "__main__":
    main()
