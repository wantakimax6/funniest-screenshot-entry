#!/usr/bin/env python3
"""Render a WhatsApp-style chat image (576x1024) for the
"Funniest Screenshot On Your Phone" make.fun bounty.

This image is a rendered illustration made by this program: a chat
screen drawn from scratch with PIL. It is NOT a real phone screenshot
and nothing in the image or the README claims that it is.

Usage: python3 render.py <output_png_path>
"""

import sys
from PIL import Image, ImageDraw, ImageFont

W, H = 576, 1024

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

# WhatsApp classic palette
GREEN_DARK = (7, 94, 84)      # header
GREEN_STATUS = (5, 76, 68)    # status bar
GREEN_ACCENT = (18, 140, 126)  # avatar / mic button
CHAT_BG = (236, 229, 221)
BUBBLE_IN = (255, 255, 255)
BUBBLE_OUT = (220, 248, 198)
TEXT = (17, 27, 25)
TEXT_DIM = (120, 130, 125)
TIME_GRAY = (140, 140, 140)
TICK_BLUE = (83, 189, 235)
WHITE = (255, 255, 255)


def font(size, bold=False):
    return ImageFont.truetype(FONT_BOLD if bold else FONT, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap, returns list of lines."""
    words = text.split(" ")
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def rounded(draw, box, radius, fill):
    draw.rounded_rectangle(box, radius=radius, fill=fill)


def draw_battery(draw, x, y):
    """Small battery icon showing 12% (red-ish fill)."""
    draw.rounded_rectangle([x, y, x + 34, y + 18], radius=4, outline=WHITE, width=2)
    draw.rectangle([x + 36, y + 5, x + 39, y + 13], fill=WHITE)
    draw.rectangle([x + 3, y + 3, x + 3 + 3, y + 15], fill=(255, 90, 90))
    f = font(16, bold=True)
    draw.text((x - 32, y - 1), "12%", font=f, fill=WHITE)


def draw_signal(draw, x, y):
    for i, h in enumerate([7, 11, 15, 19]):
        draw.rectangle([x + i * 7, y + 20 - h, x + i * 7 + 4, y + 20], fill=WHITE)


def draw_status_bar(draw):
    draw.rectangle([0, 0, W, 44], fill=GREEN_STATUS)
    f = font(22, bold=True)
    draw.text((28, 9), "23:47", font=f, fill=WHITE)
    draw_signal(draw, 380, 12)
    # wifi: three arcs
    cx, cy = 438, 30
    for r in (8, 14, 20):
        draw.arc([cx - r, cy - r, cx + r, cy + r], start=315, end=225, fill=WHITE, width=3)
    draw.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=WHITE)
    draw_battery(draw, 500, 13)


def draw_header(draw):
    draw.rectangle([0, 44, W, 140], fill=GREEN_DARK)
    # back chevron
    draw.line([(28, 92), (44, 76)], fill=WHITE, width=5)
    draw.line([(28, 92), (44, 108)], fill=WHITE, width=5)
    # avatar circle with initial
    draw.ellipse([58, 62, 118, 122], fill=GREEN_ACCENT)
    f = font(34, bold=True)
    draw.text((83, 76), "A", font=f, fill=WHITE)
    # name + online
    draw.text((134, 64), "Aldi", font=font(32, bold=True), fill=WHITE)
    draw.text((134, 100), "online", font=font(22), fill=(200, 225, 220))
    # video camera icon (right)
    draw.rounded_rectangle([452, 78, 496, 106], radius=6, outline=WHITE, width=4)
    draw.polygon([(498, 82), (520, 74), (520, 110), (498, 102)], fill=WHITE)
    # phone icon (right): simple handset-ish outline
    draw.rounded_rectangle([532, 74, 552, 110], radius=8, outline=WHITE, width=4)
    draw.line([(538, 78), (546, 78)], fill=WHITE, width=3)


def draw_chat_bg(draw):
    draw.rectangle([0, 140, W, H], fill=CHAT_BG)
    # faint doodle dots, like WhatsApp wallpaper
    dot = Image.new("RGBA", (W, H - 140), (0, 0, 0, 0))
    dd = ImageDraw.Draw(dot)
    for yy in range(30, H - 140, 86):
        for xx in range(24, W, 92):
            dd.ellipse([xx, yy, xx + 7, yy + 7], fill=(0, 0, 0, 14))
            dd.ellipse([xx + 46, yy + 43, xx + 53, yy + 50], fill=(0, 0, 0, 14))
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    img.paste(dot, (0, 140))
    return img


def draw_date_chip(draw):
    f = font(20)
    label = "Today"
    tw = draw.textlength(label, font=f)
    x0 = (W - tw) // 2 - 16
    y0, y1 = 158, 192
    draw.rounded_rectangle([x0, y0, x0 + tw + 32, y1], radius=17, fill=(210, 235, 245))
    draw.text((x0 + 16, y0 + 6), label, font=f, fill=(90, 110, 115))


def draw_bubble(draw, y, text, outgoing, time_str):
    """Draw one chat bubble; returns the y just below it."""
    f = font(30)
    tf = font(18)
    max_text_w = 400
    lines = wrap(draw, text, f, max_text_w)
    text_w = max(int(draw.textlength(ln, font=f)) for ln in lines)
    time_w = draw.textlength(time_str, font=tf)
    content_w = max(text_w, time_w + 30)
    bw = content_w + 36
    line_h = 38
    bh = len(lines) * line_h + 30 + 22  # text + timestamp row
    margin = 24
    if outgoing:
        x0 = W - margin - bw
    else:
        x0 = margin
    x1, y1 = x0 + bw, y + bh
    rounded(draw, [x0, y, x1, y1], 16, BUBBLE_OUT if outgoing else BUBBLE_IN)
    ty = y + 13
    for ln in lines:
        draw.text((x0 + 18, ty), ln, font=f, fill=TEXT)
        ty += line_h
    # timestamp bottom-right
    tx = x1 - 18 - time_w
    draw.text((tx, y1 - 28), time_str, font=tf, fill=TIME_GRAY)
    if outgoing:
        # blue double-check ticks left of the timestamp
        bx = tx - 34
        by = y1 - 24
        for off in (0, 12):
            draw.line([(bx + off, by + 6), (bx + off + 4, by + 11),
                       (bx + off + 10, by)], fill=TICK_BLUE, width=3)
    return y1 + 14


def draw_input_bar(draw):
    y0 = H - 84
    draw.rectangle([0, y0, W, H], fill=(240, 242, 241))
    # message field
    draw.rounded_rectangle([16, y0 + 12, 468, y0 + 60], radius=24, fill=WHITE)
    draw.text((36, y0 + 24), "Message", font=font(26), fill=(150, 155, 150))
    # mic button
    draw.ellipse([484, y0 + 8, 548, y0 + 64], fill=GREEN_DARK)
    draw.rounded_rectangle([508, y0 + 20, 524, y0 + 40], radius=8, fill=WHITE)
    draw.arc([500, y0 + 28, 532, y0 + 52], start=0, end=180, fill=WHITE, width=4)
    draw.line([(516, y0 + 52), (516, y0 + 58)], fill=WHITE, width=4)
    # home indicator
    draw.rounded_rectangle([W // 2 - 60, H - 12, W // 2 + 60, H - 6],
                           radius=3, fill=(120, 120, 120))


def main():
    out_path = sys.argv[1] if len(sys.argv) > 1 else "entry.png"
    img = Image.new("RGB", (W, H), CHAT_BG)
    draw = ImageDraw.Draw(img)
    overlay = draw_chat_bg(draw)
    img.paste(Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB"), (0, 0))
    draw = ImageDraw.Draw(img)

    draw_status_bar(draw)
    draw_header(draw)
    draw_date_chip(draw)

    messages = [
        ("guys, I just got fired", False, "23:41"),
        ("what?? what happened", True, "23:42"),
        ("my boss caught me sleeping at work", False, "23:42"),
        ("that's rough, man", True, "23:43"),
        ("yeah... he woke me up and everything", False, "23:44"),
    ]
    y = 210
    for text, outgoing, ts in messages:
        y = draw_bubble(draw, y, text, outgoing, ts)

    draw_input_bar(draw)
    img.save(out_path, format="PNG", optimize=True)
    print(f"wrote {out_path} ({W}x{H})")


if __name__ == "__main__":
    main()
