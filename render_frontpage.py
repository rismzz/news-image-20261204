#!/usr/bin/env python3
"""Render the 4 December 2026 world-news broadsheet (1024x1024 PNG).

Reads stories.json next to this file and draws a dense front page:
masthead with a giant date, lead story, UTC timeline strip, three
section grids (World / Business & Tech / Sport & Culture), a markets
ticker and a DATE CHECK line. Stdlib + PIL only.
"""
import json
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
W, H = 1024, 1024
INK = (18, 18, 18)
PAPER = (250, 247, 238)
RED = (158, 24, 24)
GREY = (110, 108, 100)
RULE = (180, 175, 160)


def font(size, bold=False):
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    for base in ("/usr/share/fonts/truetype/dejavu/", "/usr/share/fonts/"):
        p = Path(base) / name
        if p.exists():
            return ImageFont.truetype(str(p), size)
    return ImageFont.load_default()


def wrap(draw, text, fnt, width):
    """Wrap text to pixel width; returns list of lines."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_section(draw, x, y, w, title, items, max_h):
    draw.text((x, y), title, font=font(17, True), fill=RED)
    draw.line([(x, y + 24), (x + w, y + 24)], fill=RULE, width=2)
    yy = y + 34
    for it in items:
        head_lines = wrap(draw, it["headline"], font(13, True), w)
        for ln in head_lines[:2]:
            draw.text((x, yy), ln, font=font(13, True), fill=INK)
            yy += 16
        sum_lines = wrap(draw, it["summary"], font(11), w)
        for ln in sum_lines[:2]:
            draw.text((x, yy), ln, font=font(11), fill=(60, 58, 52))
            yy += 14
        yy += 6
        if yy > y + max_h:
            break
    return yy


def main():
    data = json.loads((HERE / "stories.json").read_text())
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    mx = 28  # margin

    # Masthead
    d.text((mx, 14), "THE WORLD IN ONE PAGE", font=font(15, True), fill=GREY)
    d.text((W - mx - d.textlength("FRIDAY", font=font(15, True)), 14),
           "FRIDAY", font=font(15, True), fill=GREY)
    d.text((mx, 34), "4 DECEMBER 2026", font=font(58, True), fill=INK)
    d.text((mx, 100), "World news of the day - verified stories, one image",
           font=font(14), fill=GREY)
    d.line([(mx, 126), (W - mx, 126)], fill=INK, width=3)

    # Lead story
    lead = data["lead"]
    y = 138
    d.text((mx, y), "LEAD", font=font(13, True), fill=RED)
    y += 20
    for ln in wrap(d, lead["headline"], font(30, True), W - 2 * mx):
        d.text((mx, y), ln, font=font(30, True), fill=INK)
        y += 36
    for ln in wrap(d, lead["summary"], font(14), W - 2 * mx):
        d.text((mx, y), ln, font=font(14), fill=(60, 58, 52))
        y += 19
    y += 6
    d.line([(mx, y), (W - mx, y)], fill=RULE, width=1)

    # UTC timeline strip
    y += 10
    d.text((mx, y), "UTC TIMELINE - FIRST REPORTS, 4 DEC", font=font(12, True),
           fill=RED)
    y += 20
    tx = mx
    for item in data["timeline"]:
        label = f"{item['time']}  {item['text']}"
        tw = d.textlength(label, font=font(11, True))
        if tx + tw > W - mx:
            tx = mx
            y += 17
        d.text((tx, y), item["time"], font=font(11, True), fill=RED)
        d.text((tx + d.textlength(item["time"] + "  ", font=font(11, True)), y),
               item["text"], font=font(11), fill=INK)
        tx += tw + 22
    y += 24
    d.line([(mx, y), (W - mx, y)], fill=RULE, width=1)

    # Three section columns
    y += 12
    col_w = (W - 2 * mx - 2 * 18) // 3
    cols = [("WORLD", data["sections"]["WORLD"]),
            ("BUSINESS & TECH", data["sections"]["BUSINESS & TECH"]),
            ("SPORT & CULTURE", data["sections"]["SPORT & CULTURE"])]
    bottom = y
    for i, (title, items) in enumerate(cols):
        cx = mx + i * (col_w + 18)
        end = draw_section(d, cx, y, col_w, title, items, 560)
        bottom = max(bottom, end)
        if i < 2:
            d.line([(cx + col_w + 9, y), (cx + col_w + 9, bottom)],
                   fill=RULE, width=1)

    # Markets ticker
    ty = bottom + 8
    d.line([(mx, ty), (W - mx, ty)], fill=INK, width=2)
    ty += 8
    d.text((mx, ty), data["ticker_label"], font=font(11, True), fill=RED)
    ty += 17
    ticker = "  |  ".join(data["ticker"])
    for ln in wrap(d, ticker, font(11), W - 2 * mx):
        d.text((mx, ty), ln, font=font(11), fill=INK)
        ty += 15

    # DATE CHECK + footer
    ty += 6
    d.line([(mx, ty), (W - mx, ty)], fill=RULE, width=1)
    ty += 8
    dc = data["date_check"]
    for ln in wrap(d, dc, font(10, True), W - 2 * mx):
        d.text((mx, ty), ln, font=font(10, True), fill=RED)
        ty += 14
    ty += 2
    d.text((mx, ty), "Sources: Reuters, AP, BBC, Jagran Josh, NewKerala, AiCoin, Ainance, news-world.net - 4 Dec 2026 news cycle.",
           font=font(10), fill=GREY)

    out = HERE / "entry.png"
    img.save(out, "PNG", optimize=True)
    n = 1 + sum(len(v) for v in data["sections"].values())
    print(f"wrote {out} {img.size} {out.stat().st_size} bytes, "
          f"{n} stories, footer at y={ty}")
    assert ty < H - 4, f"footer overflow: y={ty} >= {H}"


if __name__ == "__main__":
    main()
