#!/usr/bin/env python3
"""Draw the news-image-20261126 entry: a 1024x1024 newspaper-style infographic
summing up Thursday 26 November 2026's world news. Pure Pillow, deterministic.

Stories checked 26 Nov 2026 (Beijing evening) against SCMP, Xinhua, OneTurn
day page and AP/Reuters wires. Only events that happened or were first
reported on 26 November 2026:
- Tariffs: the US proposes new country-specific tariffs on 14 trading
  partners, including China, the EU, Japan and India; partners protest.
- Cairo: a fuel tanker overturns and catches fire on the Cairo ring road,
  killing at least 30 people, Egypt's health ministry says.
- Gulf: Yemen's Houthis claim strikes on Saudi ports Jeddah and Jazan and
  the Ras Tanura refinery; the Saudi-led coalition says it intercepted
  missiles and drones.
- Ukraine: Ukraine says it hit five Russian jets at Savasleyka airbase;
  Russian ballistic missiles hit Kyiv.
- Markets: the AI stock sell-off deepens and the Nasdaq nears bear market.
- Space: Pakistan's Muhammad Zeeshan Ali becomes the first foreign
  astronaut to board China's Tiangong station, aboard Shenzhou-24.
Also: New York postpones the 100th Macy's Thanksgiving Day Parade over a
storm; a US federal court blocks a new birthright-citizenship order;
North Korea's Kim vows to build more nuclear weapons.
"""
import os

from PIL import Image, ImageDraw, ImageFont

CANVAS = (1024, 1024)
BG = (13, 32, 54)
ACCENT = (201, 162, 39)
PAPER = (250, 247, 240)
INK = (22, 34, 48)
MUTED = (84, 96, 110)
LIGHT = (214, 222, 231)

FONTS = "/usr/share/fonts/truetype/liberation"


def load(name, size):
    return ImageFont.truetype(os.path.join(FONTS, name), size)


KICKER = load("LiberationSans-Bold.ttf", 24)
TITLE = load("LiberationSans-Bold.ttf", 58)
TAG = load("LiberationSans-Bold.ttf", 19)
HEADLINE = load("LiberationSans-Bold.ttf", 29)
BODY = load("LiberationSans-Regular.ttf", 21)
SMALL = load("LiberationSans-Regular.ttf", 19)
SMALL_BOLD = load("LiberationSans-Bold.ttf", 19)

ITEMS = [
    ("TARIFFS", (166, 52, 40),
     "US proposes new tariffs on 14 partners",
     "Washington floats country-specific levies on China, the EU, Japan and "
     "India; trading partners push back."),
    ("CAIRO", (176, 92, 14),
     "Fuel tanker fire kills at least 30",
     "A tanker overturns and bursts into flames on Cairo's ring road; "
     "about 25 more are hurt, Egypt's health ministry says."),
    ("GULF", (26, 101, 138),
     "Houthis strike Saudi ports and refinery",
     "Yemen's Houthis claim attacks on Jeddah, Jazan and the Ras Tanura "
     "refinery; the coalition says it shot down missiles."),
    ("UKRAINE", (96, 54, 124),
     "Ukraine hits airbase; Kyiv struck",
     "Kyiv says its drones destroyed five Russian jets at Savasleyka "
     "airbase as ballistic missiles hit the capital."),
    ("MARKETS", (13, 116, 118),
     "AI sell-off deepens; Nasdaq nears bear",
     "Selling in AI-linked shares continues on Wall Street, dragging the "
     "Nasdaq toward bear-market territory."),
    ("SPACE", (31, 125, 71),
     "First Pakistani astronaut reaches Tiangong",
     "Muhammad Zeeshan Ali boards China's space station aboard Shenzhou-24, "
     "the first foreign astronaut to join it."),
]

EXTRA = ("Also today:  New York postpones the 100th Macy's Thanksgiving Day "
         "Parade as a storm bears down  •  A US federal court blocks a new "
         "birthright-citizenship order  •  North Korea's Kim vows to build "
         "more nuclear weapons")


def flow(draw, text, face, width):
    """Split text into lines that fit width in the given font."""
    out, current = [], ""
    for word in text.split():
        candidate = (current + " " + word).strip()
        if draw.textlength(candidate, font=face) <= width:
            current = candidate
        else:
            if current:
                out.append(current)
            current = word
    if current:
        out.append(current)
    return out


def card(draw, box, tag, colour, head, body):
    x, y, w, h = box
    draw.rounded_rectangle([x, y, x + w, y + h], radius=14, fill=PAPER)
    draw.rounded_rectangle([x, y, x + w, y + 7], radius=4, fill=colour)
    chip = draw.textlength(tag, font=TAG) + 22
    draw.rounded_rectangle([x + 16, y + 20, x + 16 + chip, y + 48],
                           radius=6, fill=colour)
    draw.text((x + 27, y + 24), tag, font=TAG, fill=(255, 255, 255))
    cursor = y + 60
    for line in flow(draw, head, HEADLINE, w - 32)[:2]:
        draw.text((x + 16, cursor), line, font=HEADLINE, fill=INK)
        cursor += 35
    cursor += 6
    for line in flow(draw, body, BODY, w - 32)[:3]:
        draw.text((x + 16, cursor), line, font=BODY, fill=MUTED)
        cursor += 26


def build():
    picture = Image.new("RGB", CANVAS, BG)
    pen = ImageDraw.Draw(picture)

    pen.text((28, 26), "THE WORLD IN ONE IMAGE", font=KICKER, fill=ACCENT)
    heading = "THURSDAY 26 NOVEMBER 2026"
    size = 58
    while size > 38:
        face = load("LiberationSans-Bold.ttf", size)
        if pen.textlength(heading, font=face) <= 968:
            break
        size -= 2
    pen.text((28, 56), heading, font=face, fill=(255, 255, 255))
    pen.line([(28, 146), (996, 146)], fill=ACCENT, width=3)

    col_w, row_h, gap = 476, 224, 16
    for pos, (tag, colour, head, body) in enumerate(ITEMS):
        col, row = pos % 2, pos // 2
        box = (28 + col * (col_w + gap), 168 + row * (row_h + gap),
               col_w, row_h)
        card(pen, box, tag, colour, head, body)

    foot_y = 168 + 3 * row_h + 2 * gap + 14
    pen.line([(28, foot_y), (996, foot_y)], fill=(64, 84, 106), width=2)
    cursor = foot_y + 12
    for line in flow(pen, EXTRA, SMALL, 968)[:2]:
        pen.text((28, cursor), line, font=SMALL, fill=LIGHT)
        cursor += 26
    pen.text((28, foot_y + 72),
             "Events of 26 November 2026  ·  Sources: AP, Reuters, SCMP, Xinhua",
             font=SMALL_BOLD, fill=ACCENT)
    return picture


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    target = os.path.join(here, "entry.png")
    build().save(target, "PNG", optimize=True)
    print("wrote", target, os.path.getsize(target), "bytes")
