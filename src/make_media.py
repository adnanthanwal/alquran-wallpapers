#!/usr/bin/env python3
"""Daily media maker for the Al-Quran (Kanzul-Iman) Instagram account.

Makes, for one day:
  slide1..slide5.jpg  (1080x1350, 4:5)  = 5 couplets of Ala Hazrat (public domain), Urdu + Roman Urdu when available
  slide6.jpg          (1080x1350)       = app promo card
  reel.mp4            (1080x1920, silent music-free slideshow of the same 6 pictures)
Which couplets: a fixed pool (data/dp_sher.json) walked 5 at a time, day by day (no state file needed).
Usage: make_media.py OUT_DIR [--offset N]   (offset = shift the day number, for tests)
"""
import json, os, subprocess, sys, datetime, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FONT_UR = os.path.join(ROOT, "fonts", "style_ur_noto_nastaliq_medium.ttf")
FONT_EN = os.path.join(ROOT, "fonts", "style_en_montserrat_medium.ttf")
FONT_EN_B = os.path.join(ROOT, "fonts", "style_en_montserrat.ttf")
APP_NAME = "Al-Quran (Kanzul-Iman)"
W = 1080
START_DAY = datetime.date(2026, 12, 20)

# (top, bottom, glow, text, accent, sub)
PALETTES = [
    ((0x10, 0x28, 0x5F), (0x07, 0x15, 0x33), (0x4A, 0x74, 0xD6), (0xFF, 0xF1, 0xC9), (0xE2, 0xBC, 0x5A), (0xC9, 0xD4, 0xF0)),  # navy
    ((0x0E, 0x4A, 0x3C), (0x05, 0x26, 0x1F), (0x42, 0xC9, 0xA2), (0xFF, 0xF6, 0xDC), (0xE2, 0xBC, 0x5A), (0xCD, 0xE8, 0xDF)),  # emerald
    ((0x6B, 0x10, 0x20), (0x33, 0x06, 0x0F), (0xE0, 0x50, 0x6A), (0xFF, 0xF1, 0xD6), (0xE8, 0xC2, 0x6A), (0xF0, 0xD2, 0xD6)),  # maroon
    ((0x0E, 0x5A, 0x63), (0x05, 0x2D, 0x33), (0x40, 0xD0, 0xD0), (0xFF, 0xF6, 0xDC), (0xF0, 0xCC, 0x6A), (0xCF, 0xEB, 0xEC)),  # teal
    ((0x4A, 0x1D, 0x7A), (0x22, 0x0A, 0x42), (0xB5, 0x8C, 0xFF), (0xFF, 0xF3, 0xD8), (0xEB, 0xC8, 0x62), (0xDC, 0xCB, 0xF2)),  # purple
]


def font(path, size):
    return ImageFont.truetype(path, size, layout_engine=ImageFont.Layout.RAQM)


def load_pool():
    """All couplets: (urdu_line1, urdu_line2, roman_line1, roman_line2). Roman '' when the naat has no Roman."""
    d = json.load(open(os.path.join(ROOT, "data", "dp_sher.json"), encoding="utf-8"))
    with_roman, urdu_only = [], []
    for n in d["naat"]:
        u = [l.strip() for l in n["urdu"].split("\n") if l.strip()]
        r = [l.strip() for l in n.get("roman", "").split("\n") if l.strip()]
        ok = bool(r) and len(r) == len(u)
        for i in range(0, len(u) - 1, 2):
            if ok:
                with_roman.append((u[i], u[i + 1], r[i], r[i + 1]))
            else:
                urdu_only.append((u[i], u[i + 1], "", ""))
    # Interleave so that most days have some Roman pictures: roman, urdu, urdu, roman, urdu ...
    pool, a, b = [], list(with_roman), list(urdu_only)
    while a or b:
        if a:
            pool.append(a.pop(0))
        for _ in range(2):
            if b:
                pool.append(b.pop(0))
    return pool


def background(h, pal, seed):
    top, bot, glow, _t, _a, _s = pal
    y = np.linspace(0, 1, h)[:, None, None]
    top = np.array(top, float)[None, None, :]
    bot = np.array(bot, float)[None, None, :]
    grad = (top * (1 - y) + bot * y) * np.ones((1, W, 1))
    # soft glow in the middle
    yy, xx = np.mgrid[0:h, 0:W]
    d = np.sqrt(((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - h * 0.45) / (h * 0.55)) ** 2)
    g = np.clip(1 - d, 0, 1) ** 2 * 0.22
    grad = grad * (1 - g[:, :, None]) + np.array(glow, float)[None, None, :] * g[:, :, None]
    # fine stars
    rng = np.random.default_rng(seed)
    for _ in range(90):
        sx, sy = rng.integers(60, W - 60), rng.integers(60, h - 60)
        grad[sy:sy + 2, sx:sx + 2, :] = np.clip(grad[sy:sy + 2, sx:sx + 2, :] + 70, 0, 255)
    return Image.fromarray(grad.astype("uint8"), "RGB")


def frame(img, pal):
    d = ImageDraw.Draw(img)
    acc = pal[4]
    h = img.height
    d.rectangle([34, 34, W - 35, h - 35], outline=acc, width=3)
    d.rectangle([48, 48, W - 49, h - 49], outline=tuple(int(c * 0.6) for c in acc), width=1)
    for cx, cy in [(48, 48), (W - 49, 48), (48, h - 49), (W - 49, h - 49)]:
        d.polygon([(cx, cy - 12), (cx + 12, cy), (cx, cy + 12), (cx - 12, cy)], fill=acc)


def diamond_line(d, y, acc):
    d.line([(W / 2 - 170, y), (W / 2 - 22, y)], fill=acc, width=2)
    d.line([(W / 2 + 22, y), (W / 2 + 170, y)], fill=acc, width=2)
    d.polygon([(W / 2, y - 10), (W / 2 + 10, y), (W / 2, y + 10), (W / 2 - 10, y)], fill=acc)


def fit(d, text, path, start, maxw, rtl=False, minsize=20):
    size = start
    while size > minsize:
        f = font(path, size)
        kw = dict(direction="rtl", language="ur") if rtl else {}
        b = d.textbbox((0, 0), text, font=f, **kw)
        if b[2] - b[0] <= maxw:
            return f
        size -= 2
    return font(path, minsize)


def center_text(d, text, f, cx, cy, fill, rtl=False):
    kw = dict(direction="rtl", language="ur") if rtl else {}
    d.text((cx, cy), text, font=f, fill=fill, anchor="mm", **kw)


def sher_picture(h, couplet, pal, seed):
    u1, u2, r1, r2 = couplet
    img = background(h, pal, seed)
    frame(img, pal)
    d = ImageDraw.Draw(img)
    text_c, acc, sub = pal[3], pal[4], pal[5]
    maxw = W - 200
    has_roman = bool(r1 and r2)
    # Urdu lines: same font size for both lines (the smaller of the two fits)
    f1 = fit(d, u1, FONT_UR, 66, maxw, rtl=True)
    f2 = fit(d, u2, FONT_UR, 66, maxw, rtl=True)
    fu = f1 if f1.size <= f2.size else f2
    gap = int(fu.size * 2.05)
    block = gap + (250 if has_roman else 60)
    cy = h * 0.48 - block / 2 + gap / 2
    diamond_line(d, int(cy - gap * 0.95), acc)
    center_text(d, u1, fu, W / 2, cy, text_c, rtl=True)
    center_text(d, u2, fu, W / 2, cy + gap, text_c, rtl=True)
    y = cy + gap + gap * 0.95
    diamond_line(d, int(y), acc)
    if has_roman:
        fr1 = fit(d, r1, FONT_EN, 34, maxw)
        fr2 = fit(d, r2, FONT_EN, 34, maxw)
        fr = fr1 if fr1.size <= fr2.size else fr2
        center_text(d, r1, fr, W / 2, y + 58, sub)
        center_text(d, r2, fr, W / 2, y + 58 + fr.size * 1.55, sub)
        y += 58 + fr.size * 1.55 + 40
    else:
        y += 20
    fp = font(FONT_EN, 26)
    center_text(d, "Ala Hazrat Imam Ahmad Raza Khan (Hadaiq-e-Bakhshish)", fp, W / 2, y + 40, acc)
    ff = font(FONT_EN_B, 30)
    center_text(d, APP_NAME, ff, W / 2, h - 96, acc)
    return img


def promo_picture(h, pal, seed):
    img = background(h, pal, seed)
    frame(img, pal)
    d = ImageDraw.Draw(img)
    text_c, acc, sub = pal[3], pal[4], pal[5]
    cy = h * 0.30
    fu = font(FONT_UR, 78)
    center_text(d, "قرآنِ کریم  ·  کنزالایمان", fu, W / 2, cy, text_c, rtl=True)
    diamond_line(d, int(cy + 120), acc)
    ft = fit(d, APP_NAME, FONT_EN_B, 70, W - 160)
    center_text(d, APP_NAME, ft, W / 2, cy + 200, acc)
    fl = font(FONT_EN, 36)
    lines = ["Quran with Kanzul-Iman translation", "Namaz guide  ·  Hifz  ·  Baby names", "Wallpapers  ·  Naat  ·  Arabic words"]
    for i, t in enumerate(lines):
        center_text(d, t, fl, W / 2, cy + 320 + i * 62, text_c)
    # "button" (drawn by us, not the Google Play badge)
    bw, bh = 700, 120
    bx, by = (W - bw) // 2, int(cy + 600)
    d.rounded_rectangle([bx, by, bx + bw, by + bh], radius=60, outline=acc, width=4, fill=tuple(int(c * 0.35) for c in pal[0]))
    center_text(d, "Download on Google Play", font(FONT_EN_B, 40), W / 2, by + bh / 2, text_c)
    center_text(d, "Search:  Al-Quran (Kanzul-Iman)", font(FONT_EN, 30), W / 2, by + bh + 70, sub)
    return img


def make(out_dir, offset=0):
    os.makedirs(out_dir, exist_ok=True)
    pool = load_pool()
    day = (datetime.date.today() - START_DAY).days + offset
    start = (day * 5) % len(pool)
    picks = [pool[(start + i) % len(pool)] for i in range(5)]
    pal_i = day % len(PALETTES)
    paths_feed, paths_reel = [], []
    for i in range(6):
        pal = PALETTES[(pal_i + (0 if i < 5 else 1)) % len(PALETTES)]
        for kind, h in (("feed", 1350), ("reel", 1920)):
            img = sher_picture(h, picks[i], pal, 100 + i) if i < 5 else promo_picture(h, pal, 200)
            p = os.path.join(out_dir, f"slide{i + 1}.jpg" if kind == "feed" else f"_r{i + 1}.png")
            if kind == "feed":
                img.save(p, quality=93)
                paths_feed.append(p)
            else:
                img.save(p)
                paths_reel.append(p)
    make_reel(paths_reel, os.path.join(out_dir, "reel.mp4"))
    for p in paths_reel:
        os.remove(p)
    print("day", day, "start", start, "pool", len(pool), "roman pictures:", sum(1 for c in picks if c[2]))
    return paths_feed


def make_reel(pngs, out):
    per, fade = 3.6, 0.6
    cmd = ["ffmpeg", "-y", "-loglevel", "error"]
    for p in pngs:
        cmd += ["-loop", "1", "-t", str(per + fade), "-framerate", "30", "-i", p]
    cmd += ["-f", "lavfi", "-t", "30", "-i", "anullsrc=r=44100:cl=stereo"]
    f, last = [], "[0:v]"
    for i in range(1, len(pngs)):
        off = i * (per)
        nxt = f"[v{i}]"
        f.append(f"{last}[{i}:v]xfade=transition=fade:duration={fade}:offset={off}{nxt}")
        last = nxt
    total = per * len(pngs) + fade
    f.append(f"{last}format=yuv420p,trim=duration={total:.2f}[vout]")
    cmd += ["-filter_complex", ";".join(f), "-map", "[vout]", "-map", f"{len(pngs)}:a", "-shortest",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-r", "30",
            "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", out + ".tmp.mp4"]
    subprocess.run(cmd, check=True)
    os.replace(out + ".tmp.mp4", out)


if __name__ == "__main__":
    out = sys.argv[1]
    off = int(sys.argv[sys.argv.index("--offset") + 1]) if "--offset" in sys.argv else 0
    make(out, off)
